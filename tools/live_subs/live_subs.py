#!/usr/bin/env python3
"""BashTat live subtitles: Bashkir / Tatar / Russian captions beside VLC.

Runs on the laptop CPU, offline once the models are downloaded.

    py tools/live_subs/live_subs.py --download            # once, ~0.5 GB
    py tools/live_subs/live_subs.py --loopback --prior ba # caption what the speakers play
    py tools/live_subs/live_subs.py --mic --prior ba      # the microphone hears the speakers
    py tools/live_subs/live_subs.py --tab --prior ba      # a browser tab's sound (YouTube)
    py tools/live_subs/live_subs.py --mic --device "CABLE Output"   # all PC sound via VB-Cable
    py tools/live_subs/live_subs.py --youtube URL         # caption a YouTube video live
    py tools/live_subs/live_subs.py --youtube URL --ahead # save its audio, caption all at once
    py tools/live_subs/live_subs.py --channel "Башкортостан 24"   # open the stream itself
    py tools/live_subs/live_subs.py --playlist bashkir.m3u --pick 2
    py tools/live_subs/live_subs.py --file clip.mp3 --no-window   # test on a recording

Audio sources:
  --loopback   what Windows is playing (VLC's sound). Stays in step with the
               picture; captions trail the speech by the thinking time (1-3 s).
               Needs: pip install soundcard
  --tab        a Chrome/Edge tab's own sound (YouTube, a TV page): opens a page
               on http://127.0.0.1:8770 where you press "Share a tab". Nothing
               is downloaded; no Windows loopback needed.
  --mic        the default microphone. Works where Windows refuses speaker
               loopback (some audio drivers do); room echo lowers accuracy.
  --url/--channel/--playlist   the tool opens the same stream itself (PyAV).
               No extra install, but its copy of the stream can run a few
               seconds ahead of or behind VLC: use --delay to line them up.
  --file       a recording, for tests and for checking accuracy.

Every caption also goes to Desktop/BashTat Captions/<Language>/<date>-<name>.srt and .tsv
(start, end, lang, conf, text, en), and each language's sure lines pile up in
<Language>/<Language>-lines.tsv, so new words can be studied later.

The caption box: --lines 4 captions, each staying --hold 20 s, with its English underneath
in grey (--translate nllb offline | google online | none). --alpha 0.75 makes it a
see-through strip to drag over the bottom of the video: VLC can't show live subtitles
from another program, so the box sits on top instead.

Tagalog and Turkish: --lang tl / --lang tr use faster-whisper (one language, no judge).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import queue
import re
import sys
import threading
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from judge import Caption, Judge  # noqa: E402
from segmenter import SR, Segmenter  # noqa: E402
from textlid import load_lid  # noqa: E402

COLOURS = {"ba": "#7CFC9A", "tt": "#8EC5FF", "ru": "#F0F0F0", "tl": "#FFD27F", "tr": "#FF9F9F"}
NAMES = {"ba": "BA", "tt": "TT", "ru": "RU", "tl": "TL", "tr": "TR"}
FOLDERS = {"ba": "Bashkir", "tt": "Tatar", "ru": "Russian", "tl": "Tagalog", "tr": "Turkish"}
SINGLE = ("tl", "tr")  # languages with their own Whisper engine and no judge (--lang)


# ---------------------------------------------------------------- sources
def parse_m3u(text: str) -> list[tuple[str, str]]:
    """[(name, url)] from an IPTV / VLC playlist (#EXTINF lines)."""
    out, name = [], None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("#EXTINF"):
            bare = re.sub(r'[\w-]+="[^"]*"', "", line)  # commas inside attributes don't count
            name = bare.split(",", 1)[1].strip() if "," in bare else line
        elif line and not line.startswith("#"):
            out.append((name or line, line))
            name = None
    return out


def channel_url(name: str) -> str:
    """Stream URL of a channel card in app/data/<palace>/channels.json."""
    for f in sorted((ROOT / "app" / "data").glob("*/channels.json")):
        for card in json.loads(f.read_text(encoding="utf-8")):
            if card.get("name", "").casefold() == name.casefold():
                if not card.get("stream"):
                    raise SystemExit(f"{name}: no stream URL on its card yet ({f.relative_to(ROOT)})")
                return card["stream"]
    raise SystemExit(f"No channel card named {name!r}")


def av_blocks(src: str, realtime: bool = False):
    """Decode any file or stream URL to 16 kHz mono float32 blocks."""
    import av  # noqa: PLC0415

    # VGTRK/Smotrim streams take ~10 s just to open, so allow 30.
    with av.open(src, timeout=30) as c:
        rs = av.AudioResampler(format="flt", layout="mono", rate=SR)
        t0, sent = time.monotonic(), 0
        for frame in c.decode(c.streams.audio[0]):
            for f in rs.resample(frame):
                block = f.to_ndarray().reshape(-1).astype(np.float32)
                sent += len(block)
                if realtime:
                    ahead = sent / SR - (time.monotonic() - t0)
                    if ahead > 0:
                        time.sleep(ahead)
                yield block
        for f in rs.resample(None):
            yield f.to_ndarray().reshape(-1).astype(np.float32)


def url_blocks(url: str):
    """A live stream, reopened if it drops."""
    while True:
        try:
            yield from av_blocks(url)
        except Exception as e:  # noqa: BLE001
            print(f"stream dropped ({e}); reconnecting in 3 s", file=sys.stderr)
        time.sleep(3)


def paced(blocks, clock=time.monotonic, sleep=time.sleep):
    """Hand blocks on no faster than real time.

    A video file or a YouTube link can be read much faster than it plays; unpaced, the
    captioner falls behind and skips pieces. Live TV streams arrive in real time anyway."""
    start, audio_s = clock(), 0.0
    for block in blocks:
        audio_s += len(block) / SR
        ahead = audio_s - (clock() - start)
        if ahead > 0:
            sleep(ahead)
        yield block


class CaptureError(RuntimeError):
    """The audio source could not be opened or stopped delivering sound."""


LOOPBACK_HINT = ("Windows refused to let a program record the speakers (loopback). Some audio drivers "
                 "and sound tools block it. Try: make another output (a headset) the default and start "
                 "again, or use --mic so the microphone hears the speakers.")


def find_device(devices, name: str):
    """The one input whose name contains `name` (case-insensitive), e.g. "CABLE Output" for VB-Cable."""
    hits = [d for d in devices if name.lower() in str(d.name).lower()]
    if not hits:
        raise CaptureError(f"No sound input named like {name!r}. Inputs: " + "; ".join(str(d.name) for d in devices))
    if len(hits) > 1:
        exact = [d for d in hits if str(d.name).lower() == name.lower()]
        if len(exact) == 1:
            return exact[0]
        raise CaptureError(f"{name!r} matches several inputs: " + "; ".join(str(d.name) for d in hits))
    return hits[0]


def sound_blocks(loopback: bool, block_s: float = 0.5, device: str | None = None):
    """Blocks from the speakers (loopback), the default microphone, or a named input, via soundcard."""
    try:
        import soundcard as sc  # noqa: PLC0415
    except ImportError as e:
        raise CaptureError("pip install soundcard (needed for --loopback and --mic)") from e
    try:
        if device:
            dev = find_device(sc.all_microphones(include_loopback=True), device)
        elif loopback:
            dev = sc.get_microphone(id=str(sc.default_speaker().name), include_loopback=True)
        else:
            dev = sc.default_microphone()
        rec = dev.recorder(samplerate=SR, channels=1)
        rec.__enter__()
    except CaptureError:
        raise
    except Exception as e:  # noqa: BLE001  (soundcard raises plain RuntimeError with a Windows code)
        what = "the speakers" if loopback else "the microphone"
        hint = LOOPBACK_HINT if loopback else "Check that a microphone is connected and allowed in Windows privacy settings."
        raise CaptureError(f"Could not record {what}: {e}. {hint}") from e
    try:
        while True:
            yield rec.record(numframes=int(SR * block_s)).reshape(-1).astype(np.float32)
    finally:
        rec.__exit__(None, None, None)


def loopback_blocks(block_s: float = 0.5):
    return sound_blocks(True, block_s)


def mic_blocks(block_s: float = 0.5, device: str | None = None):
    return sound_blocks(False, block_s, device)


def youtube_audio(url: str, out_dir: Path | None = None) -> tuple[str, str]:
    """A YouTube video's audio via yt-dlp; returns (title, stream URL or saved file).

    Without out_dir nothing is saved: the audio link is played straight into the captioner.
    With out_dir (--ahead) the audio is saved once to BashTat Captions/YouTube audio/ (outside the code) and
    captioned as fast as the CPU allows. YouTube's terms don't allow downloading; the user
    chose this knowingly, for personal study."""
    try:
        import yt_dlp  # noqa: PLC0415
    except ImportError as e:
        raise SystemExit("pip install yt-dlp (needed for --youtube)") from e
    opts = {"format": "bestaudio/best", "noplaylist": True, "quiet": True, "no_warnings": True}
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        opts["outtmpl"] = str(out_dir / "%(id)s.%(ext)s")
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=bool(out_dir))
        title = info.get("title") or info["id"]
        return title, (ydl.prepare_filename(info) if out_dir else info["url"])


# ---------------------------------------------------------------- outputs
def clock(t: float, sep: str = ",") -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def line(c: Caption) -> str:
    return f"{NAMES[c.lang]}{c.mark}  {c.text}"


def captions_home() -> Path:
    """Where captions are saved: a "BashTat Captions" folder on the Desktop (outside the code),
    or ~/BashTat Captions where there is no Desktop folder."""
    desk = Path.home() / "Desktop"
    return (desk if desk.is_dir() else Path.home()) / "BashTat Captions"


def session_lang(lang: str | None, prior: str | None) -> str:
    """The language a session is filed under: --lang, else the first --prior, else ba."""
    if lang:
        return lang
    first = (prior or "").split(",")[0].partition("=")[0].strip()
    return first if first in FOLDERS else "ba"


class Log:
    """One session -> <out>/<Language>/<date>-<name>.srt and .tsv (with an English column).

    With collect=True every sure caption is also appended to <out>/<its language>/<Language>-lines.tsv,
    so the Russian lines heard on Bashkir TV pile up under Russian, ready for study.
    """

    def __init__(self, out_dir: Path, name: str, lang: str | None = None, collect: bool = False):
        self.root = out_dir
        folder = out_dir / FOLDERS[lang] if lang else out_dir
        folder.mkdir(parents=True, exist_ok=True)
        slug = re.sub(r"[^\w-]+", "-", name, flags=re.UNICODE).strip("-")[:40] or "live"
        stem = folder / f"{dt.datetime.now():%Y-%m-%d_%H%M}-{slug}"
        self.srt = open(stem.with_suffix(".srt"), "w", encoding="utf-8")
        self.tsv = open(stem.with_suffix(".tsv"), "w", encoding="utf-8")
        self.tsv.write("start\tend\tlang\tsure\tconf\ttext\ten\n")
        self.n = 0
        self.path = stem
        self.name, self.collect = slug, collect

    def add(self, c: Caption, en: str = ""):
        self.n += 1
        en = " ".join((en or "").split())
        self.srt.write(f"{self.n}\n{clock(c.start)} --> {clock(c.end)}\n{line(c)}\n" + (f"{en}\n" if en else "") + "\n")
        self.tsv.write(f"{c.start:.2f}\t{c.end:.2f}\t{c.lang}{c.mark}\t{int(c.sure)}\t{c.conf:.2f}\t{c.text}\t{en}\n")
        self.srt.flush()
        self.tsv.flush()
        if self.collect and c.sure and not c.approx:
            lang_dir = self.root / FOLDERS[c.lang]
            lang_dir.mkdir(parents=True, exist_ok=True)
            f = lang_dir / f"{FOLDERS[c.lang]}-lines.tsv"
            new = not f.exists()
            with open(f, "a", encoding="utf-8") as out:
                if new:
                    out.write("when\tsession\ttext\ten\n")
                out.write(f"{dt.datetime.now():%Y-%m-%d %H:%M}\t{self.name}\t{c.text}\t{en}\n")

    def close(self):
        self.srt.close()
        self.tsv.close()


class Rows:
    """What the caption box shows, without any drawing (so it can be tested).

    Up to `keep` captions, newest last. Each has its English (filled in later) and the time it
    appeared; a caption older than `hold` seconds fades out (hold 0 = stays until pushed out).
    """

    def __init__(self, keep: int = 4, hold: float = 20.0):
        self.keep, self.hold = max(1, keep), hold
        self.rows: list[dict] = []

    def add(self, c: Caption, now: float):
        self.rows.append({"c": c, "en": "", "t": now})
        del self.rows[:-self.keep]

    def english(self, c: Caption, en: str) -> bool:
        for r in self.rows:
            if r["c"] is c:
                r["en"] = en
                return True
        return False

    def expire(self, now: float) -> bool:
        if not self.hold:
            return False
        before = len(self.rows)
        self.rows = [r for r in self.rows if now - r["t"] <= self.hold]
        return len(self.rows) != before


class Window:
    """Always-on-top caption box: several captions, each with its English in grey underneath.

    Drag to move, +/- font, Esc (or right-click) to quit. With alpha < 1 the box is see-through
    and borderless, so it can sit over the bottom of the VLC picture like subtitles.
    """

    def __init__(self, font_size: int = 28, lines: int = 4, hold: float = 20.0, alpha: float = 1.0,
                 english: bool = True):
        import tkinter as tk  # noqa: PLC0415

        self.tk = tk
        self.root = tk.Tk()
        self.root.title("BashTat live subtitles")
        self.root.attributes("-topmost", True)
        self.root.configure(bg="black")
        if alpha < 1.0:
            self.root.overrideredirect(True)  # no title bar: drag the text, Esc or right-click closes
            self.root.attributes("-alpha", max(0.2, alpha))
        w, h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.size, self.english_on = font_size, english
        per = font_size * 1.9 + (font_size * 1.2 if english else 0)
        height = int(per * lines + 30)
        top = h - height - 90 if alpha < 1.0 else 40
        self.root.geometry(f"{int(w * 0.8)}x{height}+{int(w * 0.1)}+{top}")
        self.state = Rows(lines, hold)
        self.slots = []
        wrap = int(w * 0.78)
        for _ in range(lines):
            main = tk.Label(self.root, text="", fg="white", bg="black", anchor="w", justify="left",
                            font=("Segoe UI", font_size), wraplength=wrap)
            main.pack(fill="x", padx=12)
            sub = tk.Label(self.root, text="", fg="#9a9a9a", bg="black", anchor="w", justify="left",
                           font=("Segoe UI", max(10, int(font_size * 0.6))), wraplength=wrap)
            if english:
                sub.pack(fill="x", padx=36)
            self.slots.append((main, sub))
        self.slots[-1][0].configure(text="… listening")
        self.root.bind("<Escape>", lambda e: self.root.destroy())
        self.root.bind("<Button-3>", lambda e: self.root.destroy())
        self.root.bind("<plus>", lambda e: self._font(+2))
        self.root.bind("<equal>", lambda e: self._font(+2))
        self.root.bind("<minus>", lambda e: self._font(-2))
        self.root.bind("<ButtonPress-1>", self._grab)
        self.root.bind("<B1-Motion>", self._drag)

    def _font(self, d):
        self.size = max(12, self.size + d)
        for main, sub in self.slots:
            main.configure(font=("Segoe UI", self.size))
            sub.configure(font=("Segoe UI", max(10, int(self.size * 0.6))))

    def _grab(self, e):
        self._dx, self._dy = e.x, e.y

    def _drag(self, e):
        self.root.geometry(f"+{e.x_root - self._dx}+{e.y_root - self._dy}")

    def draw(self):
        rows = self.state.rows
        pad = len(self.slots) - len(rows)  # newest at the bottom
        for i, (main, sub) in enumerate(self.slots):
            r = rows[i - pad] if i >= pad else None
            main.configure(text=line(r["c"]) if r else "", fg=COLOURS[r["c"].lang] if r else "white")
            sub.configure(text=r["en"] if r else "")

    def show(self, c: Caption):
        self.state.add(c, time.monotonic())
        self.draw()

    def fail(self, message: str):
        """Show why captions stopped, in red, and stay open so it can be read."""
        self.slots[0][0].configure(text="⚠ Captions stopped", fg="#ff6b6b")
        self.slots[-1][0].configure(text=message, fg="#ff6b6b", font=("Segoe UI", max(12, self.size // 2)))

    def run(self, captions: queue.Queue, delay: float, failed: list | None = None):
        def poll():
            if failed:
                self.fail(str(failed[0]))
                return
            now = time.monotonic()
            changed = False
            while True:
                try:
                    due, item = captions.queue[0]
                except IndexError:
                    break
                if due > now:
                    break
                captions.get_nowait()
                if item[0] == "cap":
                    self.state.add(item[1], now)
                else:  # ("en", caption, english)
                    self.state.english(item[1], item[2])
                changed = True
            if self.state.expire(now) or changed:
                self.draw()
            self.root.after(100, poll)

        poll()
        self.root.mainloop()


# ---------------------------------------------------------------- run
def run_file(judge, path: str, log: Log | None, quiet: bool = False, translator=None) -> dict:
    """Whole file as fast as the CPU allows; returns timing for the report.

    With a translator each caption's English is worked out in line (there is no picture to keep up with)."""
    seg, caps, t0, audio_s = Segmenter(), [], time.perf_counter(), 0.0

    def emit(c):
        en = translator.translate(c.text, c.lang) if translator else ""
        caps.append(c)
        if log:
            log.add(c, en)
        if not quiet:
            print(f"[{clock(c.start, '.')[3:8]}] {line(c)}" + (f"\n        {en}" if en else ""), flush=True)

    for block in av_blocks(path):
        audio_s += len(block) / SR
        for piece in seg.feed(block):
            c = judge.decide(piece)
            if c:
                emit(c)
    for piece in seg.flush():
        c = judge.decide(piece)
        if c:
            emit(c)
    took = time.perf_counter() - t0
    return {"audio_s": round(audio_s, 1), "took_s": round(took, 1),
            "rtf": round(took / audio_s, 3) if audio_s else None, "captions": caps}


def run_live(judge, blocks, log: Log | None, window: Window | None, delay: float, sink=None, translator=None):
    """Captions go to the box at once; their English follows from a background thread, and a
    caption is written to the log when its English is ready (so the .srt has both lines)."""
    pieces: queue.Queue = queue.Queue(maxsize=6)
    captions: queue.Queue = queue.Queue()
    dropped = [0]
    failed: list = []  # the capture error, if the audio source dies

    def english_ready(c, en):
        if log:
            log.add(c, en)
        if en:
            captions.put((time.monotonic(), ("en", c, en)))
            if window is None:
                print(f"        {en}", flush=True)

    bg = None
    if translator:
        from translate import Background  # noqa: PLC0415
        bg = Background(translator, english_ready)

    def capture():
        seg = Segmenter()
        try:
            for block in blocks:
                for piece in seg.feed(block):
                    if pieces.full():  # CPU behind: drop the oldest, stay live
                        pieces.get_nowait()
                        pieces.task_done()
                        dropped[0] += 1
                    pieces.put(piece)
        except Exception as e:  # noqa: BLE001  fail loudly, never keep running deaf
            failed.append(e if isinstance(e, CaptureError) else CaptureError(f"Audio stopped: {e}"))
            return
        failed.append(CaptureError("The audio source ended."))

    def think():
        while True:
            piece = pieces.get()
            try:
                c = judge.decide(piece)
            finally:
                pieces.task_done()
            if c:
                if sink:
                    sink(c)
                captions.put((time.monotonic() + delay, ("cap", c)))
                if window is None:
                    print(line(c), flush=True)
                if bg:
                    bg.submit(c, c.lang, c.text)
                elif log:
                    log.add(c)

    threading.Thread(target=capture, daemon=True).start()
    threading.Thread(target=think, daemon=True).start()
    try:
        if window:
            window.run(captions, delay, failed)
        else:
            while not failed:
                time.sleep(0.2)
    except KeyboardInterrupt:
        pass
    if failed and window is None:  # the source ended: finish the pieces already heard (at most 10 s)
        done = threading.Event()
        threading.Thread(target=lambda: (pieces.join(), done.set()), daemon=True).start()
        done.wait(10)
    if bg:
        bg.drain(10)
        if bg.skipped:
            print(f"{bg.skipped} lines left untranslated because translation fell behind", file=sys.stderr)
    if dropped[0]:
        print(f"{dropped[0]} pieces skipped because the CPU fell behind", file=sys.stderr)
    if failed:
        print(f"Captions stopped: {failed[0]}", file=sys.stderr)
    return failed[0] if failed else None


def download(cfg: dict, tatar: bool):
    import onnx_asr  # noqa: PLC0415
    from huggingface_hub import snapshot_download  # noqa: PLC0415

    for lang in ("ru", "ba"):
        print(f"{lang}: {cfg[lang]['model']}")
        onnx_asr.load_model(cfg[lang]["model"], quantization=cfg[lang].get("quantization"))
    print(f"text LID: {cfg['lid']['repo']}")
    print(snapshot_download(cfg["lid"]["repo"], allow_patterns=cfg["lid"]["files"]))
    if tatar:
        from transformers import AutoProcessor, Wav2Vec2ForCTC  # noqa: PLC0415

        print(f"tt: {cfg['tt']['model']}")
        AutoProcessor.from_pretrained(cfg["tt"]["model"])
        Wav2Vec2ForCTC.from_pretrained(cfg["tt"]["model"])
    print("Done. Models are cached; later runs work offline.")


def lid_dir(cfg: dict) -> str | None:
    try:
        from huggingface_hub import snapshot_download  # noqa: PLC0415

        return snapshot_download(cfg["lid"]["repo"], allow_patterns=cfg["lid"]["files"], local_files_only=True)
    except Exception:  # noqa: BLE001
        return None


def parse_prior(text: str | None) -> dict:
    """'ba' -> {'ba': 0.3}; 'ba=0.5,ru=-0.2' -> as written."""
    out = {}
    for part in filter(None, (text or "").split(",")):
        k, _, v = part.partition("=")
        out[k.strip()] = float(v) if v else 0.3
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--loopback", action="store_true", help="caption what the speakers play")
    src.add_argument("--mic", action="store_true", help="caption what the default microphone hears")
    src.add_argument("--tab", action="store_true", help="caption a browser tab's sound (opens the share page)")
    src.add_argument("--url", help="stream or file URL (.m3u8, http, udp)")
    src.add_argument("--channel", help="name of a channel card in app/data/*/channels.json")
    src.add_argument("--playlist", help="an .m3u playlist; pick an entry with --pick")
    src.add_argument("--file", help="a recording (no window, runs as fast as it can)")
    src.add_argument("--youtube", help="a YouTube link: caption it live (nothing saved; add --ahead to save)")
    ap.add_argument("--ahead", action="store_true", help="with --youtube: save the audio, caption it all at once")
    src.add_argument("--devices", action="store_true", help="list sound inputs (for --device), then exit")
    ap.add_argument("--device", help="with --mic: record this input, e.g. \"CABLE Output\" (VB-Cable)")
    ap.add_argument("--pick", type=int, default=1, help="playlist entry number (from 1)")
    ap.add_argument("--prior", help="lean towards a language, e.g. ba or ba=0.5,ru=-0.2")
    ap.add_argument("--tatar", action="store_true", help="load the Tatar engine (slow: 1B params, torch)")
    ap.add_argument("--delay", type=float, default=0.0, help="hold captions N seconds (url mode)")
    ap.add_argument("--font", type=int, default=28)
    ap.add_argument("--threads", type=int, default=0, help="CPU threads per engine (0 = auto)")
    ap.add_argument("--no-window", action="store_true", help="print captions instead")
    ap.add_argument("--lang", choices=SINGLE, help="one language with its own engine: tl (Tagalog) or tr (Turkish)")
    ap.add_argument("--whisper-model", default="small",
                    help="faster-whisper model for --lang: small (default, keeps up live) or large-v3-turbo "
                         "(more accurate; ~6x slower than real time on the laptop, so for --file/--ahead)")
    ap.add_argument("--lines", type=int, default=4, help="captions shown at once (default 4)")
    ap.add_argument("--hold", type=float, default=20.0, help="seconds a caption stays (0 = until pushed out)")
    ap.add_argument("--alpha", type=float, default=1.0,
                    help="below 1: a see-through, borderless strip to lay over the video (e.g. 0.75)")
    ap.add_argument("--translate", choices=("nllb", "nllb-1.3b", "google", "none"), default="nllb",
                    help="English under each caption: nllb (offline, default), nllb-1.3b (offline, better Bashkir, ~2x slower), google (online), none")
    ap.add_argument("--no-translate", action="store_true", help="same as --translate none")
    ap.add_argument("--out", default=str(captions_home()),
                    help="captions folder; each session goes in its language's subfolder (Bashkir, Tatar...)")
    ap.add_argument("--no-log", action="store_true")
    ap.add_argument("--download", action="store_true", help="fetch the models once, then exit")
    ap.add_argument("--download-translator", action="store_true",
                    help="fetch the offline translator (~2.5 GB), then exit")
    a = ap.parse_args(argv)
    if a.no_translate:
        a.translate = "none"

    from engines import build_engines, load_models_config  # noqa: PLC0415

    cfg = load_models_config()
    if a.download:
        return download(cfg, a.tatar)
    if a.download_translator:
        from translate import download_nllb  # noqa: PLC0415
        return download_nllb(a.translate if a.translate.startswith("nllb") else "nllb")
    if a.devices:
        import soundcard as sc  # noqa: PLC0415
        for d in sc.all_microphones(include_loopback=True):
            print(f"  {d.name}{'  (loopback)' if getattr(d, 'isloopback', False) else ''}")
        return None
    title = None
    if a.youtube:
        title, where = youtube_audio(a.youtube, Path(a.out) / "YouTube audio" if a.ahead else None)
        print(f"YouTube: {title}" + (f" (audio saved: {where})" if a.ahead else " (live, nothing saved)"))
        if a.ahead:
            a.file = where
        else:
            a.url = where
    if a.playlist:
        entries = parse_m3u(Path(a.playlist).read_text(encoding="utf-8", errors="replace"))
        for i, (n, _) in enumerate(entries, 1):
            print(f"{'>' if i == a.pick else ' '} {i:2d}. {n}")
        name, url = entries[a.pick - 1]
    elif a.channel:
        name, url = a.channel, channel_url(a.channel)
    elif a.url:
        name, url = title or "stream", a.url
    elif a.file:
        name, url = title or Path(a.file).stem, a.file
    elif a.mic or a.device:
        name, url = a.device or "mic", None
        a.mic = True
    elif a.tab:
        name, url = "tab", None
    else:
        name, url = "loopback", None
        a.loopback = True

    print("Loading engines…")
    if a.lang:
        from engines import WhisperEngine  # noqa: PLC0415
        from judge import SingleJudge  # noqa: PLC0415
        engine = WhisperEngine(a.lang, a.whisper_model, threads=a.threads)
        judge = SingleJudge(engine, a.lang)
        print(f"  {a.lang}: {engine.name} ({FOLDERS[a.lang]} only)")
    else:
        engines = build_engines(cfg, tatar=a.tatar, threads=a.threads)
        lid = load_lid(lid_dir(cfg))
        print(f"  text LID: {lid.name}")
        judge = Judge(engines, lid, prior=parse_prior(a.prior))
    translator = None
    if a.translate != "none":
        from translate import make_translator  # noqa: PLC0415
        try:
            translator = make_translator(a.translate, threads=a.threads)
            print(f"  English: {translator.name}"
                  + ("; caption text is sent to Google" if a.translate == "google" else ""))
        except RuntimeError as e:
            print(f"  English: off ({e})", file=sys.stderr)
    log = None if a.no_log else Log(Path(a.out), name, lang=session_lang(a.lang, a.prior), collect=True)

    if a.file:
        r = run_file(judge, a.file, log, translator=translator)
        print(f"\n{r['audio_s']} s of audio in {r['took_s']} s (real-time factor {r['rtf']}); "
              f"{len(r['captions'])} captions")
    else:
        tab = sink = None
        if a.tab:
            import webbrowser  # noqa: PLC0415
            from tab_source import TabSource  # noqa: PLC0415
            tab = TabSource().start()
            blocks = tab.blocks_iter()
            sink = lambda c: tab.add_caption(c.lang, NAMES[c.lang] + c.mark, c.text)  # noqa: E731
            print(f"Open {tab.url} in Chrome or Edge and press Share a tab.")
            webbrowser.open(tab.url)
        else:
            blocks = loopback_blocks() if a.loopback else mic_blocks(device=a.device) if a.mic else paced(url_blocks(url))
        window = None if a.no_window else Window(a.font, a.lines, a.hold, a.alpha, english=translator is not None)
        err = run_live(judge, blocks, log, window, a.delay, sink, translator)
        if tab:
            tab.stop()
        if err:
            if log:
                log.close()
            sys.exit(1)
    if log:
        log.close()
        print(f"Saved {log.path}.srt and .tsv")


if __name__ == "__main__":
    main()
