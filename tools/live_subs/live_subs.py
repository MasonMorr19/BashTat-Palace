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

Every caption also goes to live_captions/<date>-<name>.srt and .tsv
(start, end, lang, conf, text), so new words can be studied later.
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

COLOURS = {"ba": "#7CFC9A", "tt": "#8EC5FF", "ru": "#F0F0F0"}
NAMES = {"ba": "BA", "tt": "TT", "ru": "RU"}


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
    With out_dir (--ahead) the audio is saved once to live_captions/youtube/ (git-ignored) and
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


class Log:
    def __init__(self, out_dir: Path, name: str):
        out_dir.mkdir(parents=True, exist_ok=True)
        slug = re.sub(r"[^\w-]+", "-", name, flags=re.UNICODE).strip("-")[:40] or "live"
        stem = out_dir / f"{dt.datetime.now():%Y-%m-%d_%H%M}-{slug}"
        self.srt = open(stem.with_suffix(".srt"), "w", encoding="utf-8")
        self.tsv = open(stem.with_suffix(".tsv"), "w", encoding="utf-8")
        self.tsv.write("start\tend\tlang\tsure\tconf\ttext\n")
        self.n = 0
        self.path = stem

    def add(self, c: Caption):
        self.n += 1
        self.srt.write(f"{self.n}\n{clock(c.start)} --> {clock(c.end)}\n{line(c)}\n\n")
        self.tsv.write(f"{c.start:.2f}\t{c.end:.2f}\t{c.lang}{c.mark}\t{int(c.sure)}\t{c.conf:.2f}\t{c.text}\n")
        self.srt.flush()
        self.tsv.flush()

    def close(self):
        self.srt.close()
        self.tsv.close()


class Window:
    """Always-on-top caption strip. Drag to move, +/- font, Esc to quit."""

    def __init__(self, font_size: int = 28, lines: int = 2):
        import tkinter as tk  # noqa: PLC0415

        self.tk = tk
        self.root = tk.Tk()
        self.root.title("BashTat live subtitles")
        self.root.attributes("-topmost", True)
        self.root.configure(bg="black")
        w = self.root.winfo_screenwidth()
        self.root.geometry(f"{int(w * 0.8)}x{font_size * 2 * lines + 40}+{int(w * 0.1)}+40")
        self.size = font_size
        self.labels = []
        for _ in range(lines):
            lab = tk.Label(self.root, text="", fg="white", bg="black", anchor="w", justify="left",
                           font=("Segoe UI", font_size), wraplength=int(w * 0.78))
            lab.pack(fill="x", padx=12)
            self.labels.append(lab)
        self.labels[-1].configure(text="… listening")
        self.root.bind("<Escape>", lambda e: self.root.destroy())
        self.root.bind("<plus>", lambda e: self._font(+2))
        self.root.bind("<equal>", lambda e: self._font(+2))
        self.root.bind("<minus>", lambda e: self._font(-2))
        self.root.bind("<ButtonPress-1>", self._grab)
        self.root.bind("<B1-Motion>", self._drag)

    def _font(self, d):
        self.size = max(12, self.size + d)
        for lab in self.labels:
            lab.configure(font=("Segoe UI", self.size))

    def _grab(self, e):
        self._dx, self._dy = e.x, e.y

    def _drag(self, e):
        self.root.geometry(f"+{e.x_root - self._dx}+{e.y_root - self._dy}")

    def show(self, c: Caption):
        for a, b in zip(self.labels, self.labels[1:]):
            a.configure(text=b.cget("text"), fg=b.cget("fg"))
        self.labels[-1].configure(text=line(c), fg=COLOURS[c.lang])

    def fail(self, message: str):
        """Show why captions stopped, in red, and stay open so it can be read."""
        self.labels[0].configure(text="⚠ Captions stopped", fg="#ff6b6b")
        self.labels[-1].configure(text=message, fg="#ff6b6b", font=("Segoe UI", max(12, self.size // 2)))

    def run(self, captions: queue.Queue, delay: float, failed: list | None = None):
        def poll():
            if failed:
                self.fail(str(failed[0]))
                return
            now = time.monotonic()
            while True:
                try:
                    due, c = captions.queue[0]
                except IndexError:
                    break
                if due > now:
                    break
                captions.get_nowait()
                self.show(c)
            self.root.after(100, poll)

        poll()
        self.root.mainloop()


# ---------------------------------------------------------------- run
def run_file(judge: Judge, path: str, log: Log | None, quiet: bool = False) -> dict:
    """Whole file as fast as the CPU allows; returns timing for the report."""
    seg, caps, t0, audio_s = Segmenter(), [], time.perf_counter(), 0.0
    for block in av_blocks(path):
        audio_s += len(block) / SR
        for piece in seg.feed(block):
            c = judge.decide(piece)
            if c:
                caps.append(c)
                if log:
                    log.add(c)
                if not quiet:
                    print(f"[{clock(c.start, '.')[3:8]}] {line(c)}", flush=True)
    for piece in seg.flush():
        c = judge.decide(piece)
        if c:
            caps.append(c)
            if log:
                log.add(c)
            if not quiet:
                print(f"[{clock(c.start, '.')[3:8]}] {line(c)}", flush=True)
    took = time.perf_counter() - t0
    return {"audio_s": round(audio_s, 1), "took_s": round(took, 1),
            "rtf": round(took / audio_s, 3) if audio_s else None, "captions": caps}


def run_live(judge: Judge, blocks, log: Log | None, window: Window | None, delay: float, sink=None):
    pieces: queue.Queue = queue.Queue(maxsize=6)
    captions: queue.Queue = queue.Queue()
    dropped = [0]
    failed: list = []  # the capture error, if the audio source dies

    def capture():
        seg = Segmenter()
        try:
            for block in blocks:
                for piece in seg.feed(block):
                    if pieces.full():  # CPU behind: drop the oldest, stay live
                        pieces.get_nowait()
                        dropped[0] += 1
                    pieces.put(piece)
        except Exception as e:  # noqa: BLE001  fail loudly, never keep running deaf
            failed.append(e if isinstance(e, CaptureError) else CaptureError(f"Audio stopped: {e}"))
            return
        failed.append(CaptureError("The audio source ended."))

    def think():
        while True:
            c = judge.decide(pieces.get())
            if c:
                if log:
                    log.add(c)
                if sink:
                    sink(c)
                captions.put((time.monotonic() + delay, c))
                if window is None:
                    print(line(c), flush=True)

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
    ap.add_argument("--out", default=str(ROOT / "live_captions"), help="folder for .srt/.tsv logs")
    ap.add_argument("--no-log", action="store_true")
    ap.add_argument("--download", action="store_true", help="fetch the models once, then exit")
    a = ap.parse_args(argv)

    from engines import build_engines, load_models_config  # noqa: PLC0415

    cfg = load_models_config()
    if a.download:
        return download(cfg, a.tatar)
    if a.devices:
        import soundcard as sc  # noqa: PLC0415
        for d in sc.all_microphones(include_loopback=True):
            print(f"  {d.name}{'  (loopback)' if getattr(d, 'isloopback', False) else ''}")
        return None
    title = None
    if a.youtube:
        title, where = youtube_audio(a.youtube, Path(a.out) / "youtube" if a.ahead else None)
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
    engines = build_engines(cfg, tatar=a.tatar, threads=a.threads)
    lid = load_lid(lid_dir(cfg))
    print(f"  text LID: {lid.name}")
    judge = Judge(engines, lid, prior=parse_prior(a.prior))
    log = None if a.no_log else Log(Path(a.out), name)

    if a.file:
        r = run_file(judge, a.file, log)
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
        window = None if a.no_window else Window(a.font)
        err = run_live(judge, blocks, log, window, a.delay, sink)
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
