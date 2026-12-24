"""Record the Turkish words and lines of Turkish Mind with Meta's MMS Turkish voice (facebook/mms-tts-tur).

Offline, free, on the PC's processor. It ends the need for Google's Turkish voice wherever a clip exists
(the app plays a recorded clip first, then falls back to Google). Model licence: CC BY-NC 4.0 (study,
not selling).

Letters: the voice's vocab.json has every Turkish letter (a b c ç d e f g ğ h ı i j k l m n o ö p r s ş
t u ü v y z, and â î û), so no letter swap is needed, unlike Tatar. One trap: Python's lower() turns
"I" into "i" and "İ" into "i" + a combining dot. Turkish needs I -> ı and İ -> i, so tr_lower() does that
first ("IRMAK" must be read ırmak, not irmak).

Runs in CHUNKS, the standing rule for long PC jobs (like tools/tatar_voice/make_audio_tat.py):
  * a chunk of --chunk clips (default 500), then the index is saved, and with --push the chunk is
    committed and pushed to the current branch (never main);
  * a file named STOP in palaces/turkish/audio_tr/ (stop_recording.bat makes it) pauses before the next
    chunk; delete it and run again to go on (clips already made are skipped);
  * --hours caps the run (default 3).

    python tools/turkish_voice/make_audio_tr.py --list        # count and show texts, record nothing
    python tools/turkish_voice/make_audio_tr.py --limit 20    # a first small batch to judge by ear
    python tools/turkish_voice/make_audio_tr.py --push        # the full run, chunk by chunk
    python tools/turkish_voice/make_audio_tr.py --all         # also the open dictionary and sentences

CRISP ENDINGS (the user's rule for every voice): a single word is spoken in beats (te-şek-kür), the line
ends with a stop, and every clip gets 0.3 s of silence so players don't clip the end. --no-crisp to compare.

Texts come from app/data/turkish/*.json, read field by field (Turkish and English share letters, so a
letter test cannot tell them apart): words, station words and meditations, pook names, rooms, words and
sentences, song titles and words, and every verb sheet form. lexicon.json and examples.json (46k words,
13.8k sentences) only with --all. key = md5 of the tidied text, the same key as app.py mms_clip().
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from say_numbers import misread, say_numbers  # noqa: E402

DATA = ROOT / "app" / "data" / "turkish"
OUT = ROOT / "palaces" / "turkish" / "audio_tr"
MODEL = "facebook/mms-tts-tur"
VOWELS = set("aeıioöuüâîûAEIİOÖUÜÂÎÛ")
SPECIAL = "ç ğ ı ö ş ü".split()
LETTER_NOTES = {
    "ç": "'ch' as in English 'church'",
    "ğ": "soft g: no sound of its own, it lengthens the vowel before it (dağ = daa)",
    "ı": "dotless i, a back unrounded vowel, like the 'e' in 'roses' said further back",
    "ö": "rounded front vowel, like German ö (Tatar ө)",
    "ş": "'sh' as in English 'ship'",
    "ü": "rounded front vowel, like German ü (Tatar ү)",
}
GLOSS = re.compile(r"\s*\([^)]*[A-Za-z][^)]*\)\s*$")


def norm(text: str) -> str:
    return unicodedata.normalize("NFC", " ".join(str(text).split()))


def tidy(text: str) -> str:
    """What app.py mms_clip() hashes: NFC, spaces tidied, a trailing "(English gloss)" removed."""
    return GLOSS.sub("", norm(text)).strip(" -–—:;,")


def key(text: str) -> str:
    return hashlib.md5(tidy(text).encode("utf-8")).hexdigest()


def tr_lower(text: str) -> str:
    return norm(text).replace("I", "ı").replace("İ", "i").lower()


def speakable(text: str, vocab: set[str] | None) -> str:
    t = tr_lower(say_numbers(text, "tur"))
    if vocab:
        t = "".join(c if c in vocab else " " for c in t)
    return " ".join(t.split())


def _beats_word(w: str) -> str:
    """Turkish syllables: one consonant between vowels starts the next beat; of two or more, the last
    one does (mer-ha-ba, te-şek-kür, gü-ver-cin, sa-tı-yo-rum)."""
    idx = [i for i, c in enumerate(w) if c in VOWELS]
    if len(idx) < 2:
        return w
    cuts = []
    for a, b in zip(idx, idx[1:]):
        gap = b - a - 1
        cuts.append(b if gap == 0 else b - 1)
    out, last = [], 0
    for c in cuts:
        out.append(w[last:c])
        last = c
    out.append(w[last:])
    return "-".join(out)


def beats(text: str) -> str:
    return " ".join(re.sub(r"[^\W\d_]+", lambda m: _beats_word(m.group(0)), p) for p in norm(text).split())


# codes written as letters and numbers together, the way they are said aloud
CODES = [(r"\bA\(H5N1\)", "a he beş ne bir"), (r"\bH5N1\b", "he beş ne bir"), (r"\b4x4\b", "dörde dört"),
         (r"\b(\d+)\s*x\s*(\d+)\s*mm\b", r"\1 çarpı \2 milimetre")]


def say_codes(text: str) -> str:
    for pattern, words in CODES:
        text = re.sub(pattern, words, text)
    return text


def crisp(text: str) -> str:
    t = say_numbers(say_codes(norm(text)), "tur")      # the voice has no digits: "15 dakika" -> "on beş dakika"
    if " " not in t:
        t = beats(t)
    return t.rstrip(".!?,") + "."


def turkish_half(s: str) -> str:
    """'Galata Köprüsü – Galata Bridge' -> 'Galata Köprüsü'."""
    return norm(s).split(" – ")[0].strip()


def collect(data: Path = DATA, everything: bool = False, sentences: bool = True) -> list[str]:
    out: list[str] = []

    def load(name):
        f = data / name
        return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None

    for w in load("words.json") or []:
        out.append(w.get("bashkir", ""))             # the Turkish word (field name shared with Bashkir)
    for locus in (load("loci.json") or {}).values():
        if not isinstance(locus, dict):
            continue
        out.append(turkish_half(locus.get("display_name", "")))
        for st in locus.get("stations", []):
            out.append(turkish_half(st.get("display_name", "")))
            out += st.get("words", [])
            out += [st.get("opening_meditation", ""), st.get("closing_meditation", "")]
    for p in (load("pook.json") or {}).get("pook", []):
        out.append(p.get("name", ""))
        for r in p.get("rooms", []):
            out += [r.get("room", ""), r.get("word", ""), r.get("sentence", "")]
            out += [x["t"] for x in r.get("sentences", [])]
    for s in (load("songs.json") or {}).get("songs", []):
        out.append(s.get("title", ""))
        out += s.get("words", [])
    for v in (load("verbs.json") or {}).get("verbs", []):
        out.append(v.get("infinitive", ""))
        for t in v.get("tenses", []):
            for row in t.get("rows", []):
                out += [f for f in row[1:3] if f and "…" not in f]
    if everything:
        out += [e["w"] for e in (load("lexicon.json") or {}).get("entries", [])]
        if sentences:  # numbers are spelled out first (say_numbers), so sentences with digits are recorded too
            out += [x["t"] for x in (load("examples.json") or {}).get("sentences", [])]
    seen, texts = set(), []
    for t in out:
        t = tidy(t)
        if t and len(t) <= (400 if everything else 200) and not t.startswith("http") and key(t) not in seen:
            seen.add(key(t))
            texts.append(t)
    # the user's order: sentences longer than 25 words are recorded last
    return [x for x in texts if len(x.split()) <= 25] + [x for x in texts if len(x.split()) > 25]


def save_index(index):
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")


def letters_page(texts, done):
    words = [t for t in texts if " " not in t and key(t) in done]
    rows = []
    for L in SPECIAL:
        ex = [w for w in words if L in tr_lower(w)][:4]
        cells = "".join(f'<div class="w"><b>{w}</b><br><audio controls preload="none" src="{key(w)}.mp3"></audio></div>' for w in ex)
        rows.append(f'<section><h2>{L.upper() if L != "ı" else "I"} {L}</h2><p>{LETTER_NOTES[L]}</p>'
                    f'<div class="g">{cells or "<i>no word yet</i>"}</div></section>')
    (OUT / "letters.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>Turkish letters by ear</title>
<style>body{{font:18px system-ui;max-width:900px;margin:2em auto;padding:0 1em}}h2{{font-size:32px;margin:.2em 0}}
.g{{display:flex;flex-wrap:wrap;gap:12px}}.w{{border:1px solid #ccc;border-radius:8px;padding:8px}}b{{font-size:22px}}</style>
<h1>Turkish letters by ear</h1><p>Each word was read by the MMS Turkish voice (offline). Listen for the letter in
bold; note any word that sounds wrong.</p>{''.join(rows)}""", encoding="utf-8")


def push_chunk(n_done: int, total: int):
    branch = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True, check=True).stdout.strip()
    if branch in ("main", "master"):
        sys.exit("refusing to push clips to main: switch to the project branch first")
    subprocess.run(["git", "add", str(OUT)], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-q", "-m", f"Turkish MMS clips: {n_done} of {total} [skip ci]"], cwd=ROOT, check=False)
    for attempt in range(4):
        if subprocess.run(["git", "push", "-q", "-u", "origin", branch], cwd=ROOT).returncode == 0:
            print(f"  pushed {n_done}/{total} to {branch}")
            return
        time.sleep(2 ** (attempt + 1))
    print("  push failed 4 times; clips are safe on disk, push later")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--chunk", type=int, default=600)
    ap.add_argument("--hours", type=float, default=3.0)
    ap.add_argument("--push", action="store_true", help="commit and push each chunk")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--all", action="store_true", help="also the open dictionary and example sentences")
    ap.add_argument("--no-sentences", action="store_true", help="with --all: the dictionary only (sentences recorded elsewhere)")
    ap.add_argument("--from-end", action="store_true",
                    help="with --all: example sentences only, last first (long ones still last), to meet another machine in the middle")
    ap.add_argument("--no-crisp", action="store_true", help="turn off beats/stop/silence for endings")
    ap.add_argument("--numbers", action="store_true",
                    help="only re-record clips whose text has digits and was read before numbers were spelled out")
    a = ap.parse_args(argv)
    texts = collect(everything=a.all, sentences=not a.no_sentences)
    OUT.mkdir(parents=True, exist_ok=True)
    idx_f = OUT / "index.json"
    index = json.loads(idx_f.read_text(encoding="utf-8")) if idx_f.exists() else {}
    todo = [t for t in texts if not ((OUT / f"{key(t)}.mp3").exists() and key(t) in index) or misread(index[key(t)])]
    if a.numbers:
        todo = [e["text"] for e in index.values() if misread(e)]
    if a.from_end:
        sents = {tidy(x["t"]) for x in (json.loads((DATA / "examples.json").read_text(encoding="utf-8")).get("sentences", []))}
        todo = [t for t in todo if t in sents]
        todo = [t for t in reversed(todo) if len(t.split()) <= 25] + [t for t in todo if len(t.split()) > 25]
    print(f"{len(texts)} Turkish texts, {len(texts) - len(todo)} already recorded, {len(todo)} to go")
    if a.list:
        for t in texts[:40]:
            print(" ", t, "->", speakable(t if a.no_crisp else crisp(t), None))
        return
    if a.limit:
        todo = todo[: a.limit]
    if not todo:
        letters_page(texts, {p.stem for p in OUT.glob("*.mp3")})
        return
    import av
    import numpy as np
    import torch
    from transformers import AutoTokenizer, VitsModel
    tok = AutoTokenizer.from_pretrained(a.model)
    model = VitsModel.from_pretrained(a.model).eval()
    vocab = set(tok.get_vocab())
    lacking = [c for c in "abcçdefgğhıijklmnoöprsştuüvyz" if c not in vocab]
    if lacking:
        print(f"note: this voice's alphabet lacks {lacking}; those sounds will be dropped")
    rate = model.config.sampling_rate
    start, made = time.time(), 0
    for n, t in enumerate(todo, 1):
        if time.time() - start > a.hours * 3600:
            print(f"time cap of {a.hours} h reached; run again to go on")
            break
        try:
            say = speakable(t if a.no_crisp else crisp(t), vocab)
        except ValueError as e:  # e.g. "B2B": a code not in CODES stays with the browser voice
            print(f"  skipped: {e}", flush=True)
            continue
        if say:
            torch.manual_seed(0)  # same text, same clip
            with torch.no_grad():
                wav = model(**tok(say, return_tensors="pt")).waveform[0].numpy()
            if not a.no_crisp:
                wav = np.concatenate([wav, np.zeros(int(rate * 0.3), dtype=wav.dtype)])
            pcm = (np.clip(wav, -1, 1) * 32767).astype(np.int16)
            with av.open(str(OUT / f"{key(t)}.mp3"), "w", format="mp3") as c:
                s = c.add_stream("mp3", rate=rate)
                s.layout = "mono"
                fr = av.AudioFrame.from_ndarray(pcm[None, :], format="s16", layout="mono")
                fr.sample_rate = rate
                for p in s.encode(fr):
                    c.mux(p)
                for p in s.encode(None):
                    c.mux(p)
            index[key(t)] = {"text": t, "said": say, "voice": a.model, "crisp": not a.no_crisp}
            if re.search(r"[\d½¼¾]", t):
                index[key(t)]["numbers"] = True
            made += 1
        if n % 10 == 0 or n == len(todo):
            el = time.time() - start
            left = el / n * (len(todo) - n)
            print(f"  {len(texts) - len(todo) + n:,} of {len(texts):,} done ({n:,} this run) | "
                  f"{el / n:.1f} s a clip | about {int(left // 3600)} h {int(left % 3600 // 60)} min left | {t[:40]}",
                  flush=True)
        if n % a.chunk == 0 or n == len(todo):
            save_index(index)
            letters_page(texts, {p.stem for p in OUT.glob("*.mp3")})
            print(f"chunk done: {n}/{len(todo)} this run, {made} clips made, {time.time() - start:.0f} s")
            if a.push:
                push_chunk(len(index), len(texts))
            if (OUT / "STOP").exists():
                print("STOP file found: pausing. Delete it and run again to go on.")
                break
    save_index(index)
    print(f"done: {len(list(OUT.glob('*.mp3')))} clips in {OUT}; {made} made in {time.time() - start:.0f} s; "
          f"check by ear: {OUT / 'letters.html'}")


if __name__ == "__main__":
    main()
