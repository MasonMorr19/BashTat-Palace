"""Fix the two letters the offline voices say badly: ң (Tatar and Bashkir) and ҙ (Bashkir).

What you hear now: the Meta MMS voices often blur ң (the "ng" of English "sing") and ҙ
(the "th" of English "this"). The fine-tune's own model card says the same: in blind listening
a native speaker rarely heard the right Tatar sound from MMS (Kiraminev/mms-tts-tat-tatartts-120m).
Saying the same text again with the same voice gives the same clip (fixed seed), so a plain
re-record changes nothing. This tool tries a few real fixes, lets YOUR EAR pick one per letter,
and then re-records every clip that has that letter. Everything runs offline on the PC.

    python tools/letter_fix.py count              # how many clips have ң or ҙ
    python tools/letter_fix.py download           # once, online: the fine-tuned Tatar voice (145 MB)
    python tools/letter_fix.py test               # ~80 short test clips + a page to compare them
    python tools/letter_fix.py choose             # type your pick for each letter
    python tools/letter_fix.py record             # re-record (stop/resume safe; STOP file pauses)

The fixes ("now" keeps the clip as it is, nothing is re-recorded):
  Tatar ң    now | fine  (the fine-tuned Tatar voice) | ng  (spelled нг) | slow (said 25% slower)
  Bashkir ң  now | ng  (spelled нг) | slow
  Bashkir ҙ  now | z   (spelled з, the usual Russian-ear stand-in) | slow

Each re-recorded clip keeps its file name (md5 of the text), so every app plays it at once, and
its index.json entry gets "fix", e.g. "ң:fine". A clip whose "fix" already matches is skipped,
so a stopped run goes on where it stopped. Put the new clips on GitHub later with
push_recordings.bat (it takes changed clips too).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "tatar_voice"))
sys.path.insert(0, str(ROOT / "tools" / "bashkir_voice"))

TAT_DIR = ROOT / "palaces" / "tatar" / "audio_tat"
BAK_DIR = ROOT / "palaces" / "bashkir" / "app" / "audio_bak"
TEST_DIR = ROOT / "palaces" / "letter_test"          # local only (.gitignore)
CHOICE = TEST_DIR / "choice.json"
FINE_MODEL = "Kiraminev/mms-tts-tat-tatartts-120m"
SLOW = 0.75   # VITS speaking_rate: below 1 is slower

# letter group -> (palace, letter, choices); the first choice is always "now"
GROUPS = {
    "tat-ng": ("tatar", "ң", ["now", "fine", "ng", "slow"]),
    "bak-ng": ("bashkir", "ң", ["now", "ng", "slow"]),
    "bak-dh": ("bashkir", "ҙ", ["now", "z", "slow"]),
}
SOUND = {"ң": "the 'ng' of English 'sing' (Tagalog ng in 'ngayon'): no hard g after it",
         "ҙ": "the 'th' of English 'this': tongue between the teeth"}
CHOICE_NOTES = {"now": "as it is now", "fine": "fine-tuned Tatar voice", "ng": "spelled нг",
                "slow": "25% slower", "z": "spelled з"}
# the Tatar voice writes ң as њ (letter swap); the Bashkir voice knows ң and ҙ themselves
RESPELL = {("tatar", "ng"): ("њ", "нг"), ("bashkir", "ng"): ("ң", "нг"), ("bashkir", "z"): ("ҙ", "з")}


def plan(palace: str, text: str, choice: dict) -> dict | None:
    """What to do for one clip: {"tag", "respell": [(a, b)], "slow", "fine"}; None = keep it."""
    low = text.lower()
    parts, respell, slow, fine = [], [], False, False
    for g, (pal, letter, _) in GROUPS.items():
        pick = choice.get(g, "now")
        if pal != palace or letter not in low or pick == "now":
            continue
        parts.append(f"{letter}:{pick}")
        if (palace, pick) in RESPELL:
            respell.append(RESPELL[(palace, pick)])
        slow |= pick == "slow"
        fine |= pick == "fine"
    if not parts:
        return None
    return {"tag": "+".join(parts), "respell": respell, "slow": slow, "fine": fine}


def apply_respell(said: str, respell) -> str:
    for a, b in respell:
        said = said.replace(a, b)
    return said


def native_voice(entry: dict) -> bool:
    """Only clips the Tatar or Bashkir voice made (letters and loans read in Russian stay)."""
    return "mms-tts-rus" not in entry.get("voice", "") and "said" in entry


def todo(palace: str, index: dict, choice: dict) -> list[tuple[str, dict, dict]]:
    """(key, entry, plan) for every clip to re-record, single words first, then short lines."""
    out = []
    for k, e in index.items():
        p = plan(palace, e.get("text", ""), choice) if native_voice(e) else None
        if p and e.get("fix") != p["tag"]:
            out.append((k, e, p))
    out.sort(key=lambda r: (" " in r[1]["text"], len(r[1]["text"]), r[0]))
    return out


def count(index: dict, palace: str, letter: str) -> int:
    return sum(1 for e in index.values() if native_voice(e) and letter in e.get("text", "").lower())


def read_index(folder: Path) -> dict:
    f = folder / "index.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def save_index(folder: Path, index: dict):
    (folder / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1, sort_keys=True),
                                       encoding="utf-8")


def recorders():
    import make_audio_tat as tat
    spec = importlib.util.spec_from_file_location("rerecord_bak", ROOT / "tools" / "bashkir_voice" / "rerecord_bak.py")
    bak = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bak)
    return tat, bak


class Voices:
    """Loads each voice once, from this PC only (the .bat sets HF_HUB_OFFLINE)."""

    def __init__(self):
        self.cache = {}

    def get(self, mid: str):
        if mid not in self.cache:
            from transformers import AutoTokenizer, VitsModel
            tok = AutoTokenizer.from_pretrained(mid)
            self.cache[mid] = (tok, VitsModel.from_pretrained(mid).eval(), set(tok.get_vocab()))
        return self.cache[mid]


def said_for(palace: str, entry: dict, p: dict, vocab: set[str], tat, bak) -> str:
    text = entry["text"]
    if palace == "tatar":
        src = tat.crisp(text) if entry.get("crisp", True) else tat.norm(text)
        s = tat.speakable(src, vocab)
    else:
        s = bak.said(text, "bak", vocab)
    return apply_respell(s, p["respell"])


def speak(model, tok, said: str, slow: bool, out: Path):
    import av
    import numpy as np
    import torch
    rate = model.config.sampling_rate
    model.speaking_rate = SLOW if slow else 1.0
    torch.manual_seed(0)  # same text, same clip
    with torch.no_grad():
        wav = model(**tok(said, return_tensors="pt")).waveform[0].numpy()
    wav = np.concatenate([wav, np.zeros(int(rate * 0.3), dtype=wav.dtype)])
    pcm = (np.clip(wav, -1, 1) * 32767).astype(np.int16)
    tmp = out.with_name(out.stem + ".tmp.mp3")
    with av.open(str(tmp), "w", format="mp3") as c:
        st = c.add_stream("mp3", rate=rate)
        st.layout = "mono"
        fr = av.AudioFrame.from_ndarray(pcm[None, :], format="s16", layout="mono")
        fr.sample_rate = rate
        for pk in st.encode(fr):
            c.mux(pk)
        for pk in st.encode(None):
            c.mux(pk)
    tmp.replace(out)


def model_for(palace: str, p: dict, tat, bak) -> str:
    if palace == "tatar":
        return FINE_MODEL if p["fine"] else tat.MODEL
    return bak.bak.MODEL


def fine_available() -> bool:
    try:
        from huggingface_hub import snapshot_download
        snapshot_download(FINE_MODEL, local_files_only=True)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------- commands
def cmd_count(_a):
    tat_i, bak_i = read_index(TAT_DIR), read_index(BAK_DIR)
    n_t, n_bn, n_bd = count(tat_i, "tatar", "ң"), count(bak_i, "bashkir", "ң"), count(bak_i, "bashkir", "ҙ")
    both = sum(1 for e in bak_i.values() if native_voice(e) and "ң" in e["text"].lower() and "ҙ" in e["text"].lower())
    total = n_t + n_bn + n_bd - both
    print(f"Tatar clips with ң:   {n_t:6,}")
    print(f"Bashkir clips with ң: {n_bn:6,}")
    print(f"Bashkir clips with ҙ: {n_bd:6,}  ({both:,} have both letters)")
    print(f"All together:         {total:6,}  (about {total * 2.5 / 3600:.0f}-{total * 3.5 / 3600:.0f} hours on this PC)")


def cmd_download(a):
    from huggingface_hub import snapshot_download
    if a.ask:
        if fine_available():
            print("The fine-tuned Tatar voice is already on this PC.")
            return
        yes = input("Download the fine-tuned Tatar voice once, so the test can try it "
                    "(145 MB, needs internet)? y/N: ").strip().lower()
        if yes != "y":
            print("Skipped: the test will compare the other fixes.")
            return
    print(f"Downloading {FINE_MODEL} (about 145 MB, licence CC BY-NC 4.0: study, not selling)...")
    snapshot_download(FINE_MODEL)
    print("Done: the fine-tuned Tatar voice now works offline.")


def samples(index: dict, letter: str, n_words=6, n_lines=2) -> list[str]:
    ts = sorted({e["text"] for e in index.values() if native_voice(e) and letter in e["text"].lower()},
                key=lambda t: (len(t), t))
    words = [t for t in ts if " " not in t and 4 <= len(t) <= 10]
    lines = [t for t in ts if " " in t and 15 <= len(t) <= 45]
    step = max(1, len(words) // n_words)
    return words[::step][:n_words] + lines[:: max(1, len(lines) // n_lines)][:n_lines]


def cmd_test(_a):
    tat, bak = recorders()
    voices = Voices()
    fine_ok = fine_available()
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    sections = []
    for g, (palace, letter, picks) in GROUPS.items():
        index = read_index(TAT_DIR if palace == "tatar" else BAK_DIR)
        words = samples(index, letter)
        cols = [c for c in picks if c != "fine" or fine_ok]
        head = "".join(f"<th>{CHOICE_NOTES[c]}<br><code>{c}</code></th>" for c in cols)
        rows = []
        for t in words:
            entry = next(e for e in index.values() if e.get("text") == t)
            cells = []
            for c in cols:
                p = plan(palace, t, {g: c}) or {"tag": "now", "respell": [], "slow": False, "fine": False}
                mid = model_for(palace, p, tat, bak)
                tok, model, vocab = voices.get(mid)
                name = f"{g}-{c}-{tat.key(t)}.mp3"
                speak(model, tok, said_for(palace, entry, p, vocab, tat, bak), p["slow"], TEST_DIR / name)
                cells.append(f'<td><audio controls preload="none" src="{name}"></audio></td>')
            rows.append(f"<tr><th class=w>{t}</th>{''.join(cells)}</tr>")
            print(f"  {g}: {t}")
        note = "" if fine_ok or palace != "tatar" else ("<p><i>The fine-tuned Tatar voice is not on this PC yet, "
                                                         "so its column is missing. Say yes to the download to hear it.</i></p>")
        sections.append(f"<section><h2>{palace.title()} {letter.upper()} {letter}</h2><p>Should sound like {SOUND[letter]}.</p>"
                        f"{note}<table><tr><th></th>{head}</tr>{''.join(rows)}</table>"
                        f"<p class=pick>Your pick for {palace.title()} {letter}: one of <b>{' / '.join(cols)}</b></p></section>")
    page = TEST_DIR / "index.html"
    page.write_text(f"""<!doctype html><meta charset="utf-8"><title>ң and ҙ by ear</title>
<style>body{{font:18px system-ui;margin:1.5em auto;padding:0 1em;max-width:min(96vw,1900px)}}
h2{{font-size:30px;margin:.8em 0 .2em}}table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #ccc;padding:6px;text-align:left}}th.w{{font-size:22px;white-space:nowrap}}
audio{{width:100%}}.pick{{background:#fff4d6;padding:8px;border-radius:8px}}</style>
<h1>ң and ҙ by ear</h1><p>Each row is one word or line; each column is one way to fix the letter.
Play across a row and listen only for the letter. Then go back to the black window and type the
short code under the column you liked best (for example <code>fine</code>). <code>now</code> keeps the clips as they are.</p>
{''.join(sections)}""", encoding="utf-8")
    print(f"\nTest page: {page}")
    if not _a.no_browser:
        webbrowser.open(page.as_uri())


def cmd_choose(a):
    choice = json.loads(CHOICE.read_text(encoding="utf-8")) if CHOICE.is_file() else {}
    fine_ok = fine_available()
    for g, (palace, letter, picks) in GROUPS.items():
        ok = [c for c in picks if c != "fine" or fine_ok]
        given = getattr(a, g.replace("-", "_"), None)
        while given not in ok:
            given = input(f"Your pick for {palace.title()} {letter} ({' / '.join(ok)}): ").strip().lower() or "now"
            if given not in ok:
                print(f"  please type one of: {', '.join(ok)}")
        choice[g] = given
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    CHOICE.write_text(json.dumps(choice, indent=1), encoding="utf-8")
    print("Saved:", ", ".join(f"{GROUPS[g][0]} {GROUPS[g][1]} = {c}" for g, c in choice.items()))


def cmd_record(a):
    if not CHOICE.is_file():
        sys.exit("No pick yet: run the listen test and choose first.")
    choice = json.loads(CHOICE.read_text(encoding="utf-8"))
    tat, bak = recorders()
    voices = Voices()
    jobs = []
    for palace, folder in (("tatar", TAT_DIR), ("bashkir", BAK_DIR)):
        index = read_index(folder)
        jobs.append((palace, folder, index, todo(palace, index, choice)))
    total = sum(len(j[3]) for j in jobs)
    print(f"{total:,} clips to re-record " + ", ".join(f"{p}: {len(t):,}" for p, _, _, t in jobs))
    if a.limit:
        total = min(total, a.limit)
    start, made = time.time(), 0
    for palace, folder, index, work in jobs:
        for n, (k, entry, p) in enumerate(work, 1):
            if made >= total or time.time() - start > a.hours * 3600:
                break
            mid = model_for(palace, p, tat, bak)
            tok, model, vocab = voices.get(mid)
            s = said_for(palace, entry, p, vocab, tat, bak)
            if not s:
                continue
            speak(model, tok, s, p["slow"], folder / f"{k}.mp3")
            index[k] = {**entry, "said": s, "voice": mid, "fix": p["tag"]}
            made += 1
            if made % a.chunk == 0:
                save_index(folder, index)
                el = time.time() - start
                print(f"  {made:,}/{total:,}  ({el / made:.1f} s a clip, about {(total - made) * el / made / 3600:.1f} h left)  {entry['text'][:40]}")
                if (TAT_DIR / "STOP").exists() or (BAK_DIR / "STOP").exists():
                    print("STOP file found: paused. Run it again later to go on.")
                    return
        save_index(folder, index)
    print(f"done for now: {made:,} clips re-recorded in {(time.time() - start) / 60:.0f} min")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("count")
    d = sub.add_parser("download")
    d.add_argument("--ask", action="store_true", help="ask first, and only if it is not here yet")
    t = sub.add_parser("test")
    t.add_argument("--no-browser", action="store_true")
    c = sub.add_parser("choose")
    for g in GROUPS:
        c.add_argument("--" + g)
    r = sub.add_parser("record")
    r.add_argument("--chunk", type=int, default=50)
    r.add_argument("--hours", type=float, default=12)
    r.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    {"count": cmd_count, "download": cmd_download, "test": cmd_test,
     "choose": cmd_choose, "record": cmd_record}[a.cmd](a)


if __name__ == "__main__":
    main()
