"""Record Bashkir words and sentences with Meta's MMS Bashkir voice (facebook/mms-tts-bak).

Why: gTTS has no Bashkir, so the app used a Russian voice that cannot say ә ө ү ҙ ҫ һ ҡ ғ ң.
MMS-bak was trained on Bashkir and its alphabet has every one of those letters
(only ё and щ are missing; they appear in Russian loanwords and are swapped below).

Runs on the PC (CPU is fine, about 2-3 s a line). Made once: a clip that exists is skipped.

    py tools/bashkir_voice/make_audio_bak.py --app "C:\\...\\bashkir_memory_palace_enhanced_app"
    py tools/bashkir_voice/make_audio_bak.py --app ... --list      # only count and show the texts
    py tools/bashkir_voice/make_audio_bak.py --app ... --limit 20  # a first small batch

Writes <app>/audio_bak/<key>.mp3 (key = md5 of the normalised text, the same key the app uses),
<app>/audio_bak/index.json and <app>/audio_bak/letters.html, a page to check every
Bashkir vowel and consonant by ear.
Model licence: CC BY-NC 4.0 (fine for study, not for selling).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

MODEL = "facebook/mms-tts-bak"
CYR = re.compile(r"[А-Яа-яЁёӘәӨөҮүҘҙҪҫҺһҠҡҒғҢң]")
SPECIAL = "ә ө ү ы ҙ ҫ һ ҡ ғ ң".split()
BASHKIR_ONLY = re.compile(r"[ӘәӨөҮүҘҙҪҫҺһҠҡҒғҢң]")
RUSSIAN_KEY = re.compile(r"(^|_)(ru|rus|russian)($|_)", re.I)
# letters MMS-bak does not know -> what a Bashkir speaker says for them in loanwords
SWAP = {"ё": "йо", "щ": "ш"}
LETTER_NOTES = {
    "ә": "front a, like 'a' in English 'cat'",
    "ө": "rounded front vowel, like German ö",
    "ү": "rounded front vowel, like German ü",
    "ы": "back unrounded vowel, a dull 'i'",
    "ҙ": "voiced 'th' as in English 'this'",
    "ҫ": "voiceless 'th' as in English 'thin'",
    "һ": "an 'h' sound",
    "ҡ": "deep 'q', made further back than k",
    "ғ": "throaty voiced 'gh'",
    "ң": "the 'ng' of English 'sing' (the same sound as Tagalog ng in 'ngayon')",
}


def norm(text: str) -> str:
    return unicodedata.normalize("NFC", " ".join(str(text).split()))


def key(text: str) -> str:
    return hashlib.md5(norm(text).encode("utf-8")).hexdigest()


def speakable(text: str, vocab: set[str] | None) -> str:
    """Lower-case, swap ё/щ, drop characters the voice does not have (it would skip them silently)."""
    t = norm(text).lower()
    for a, b in SWAP.items():
        t = t.replace(a, b)
    if vocab:
        t = "".join(c if c in vocab else " " for c in t)
    return " ".join(t.split())


def walk(obj, out):
    if isinstance(obj, str):
        s = norm(obj)
        if CYR.search(s) and len(s) <= 160 and not s.startswith("http"):
            out.append(s)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if not RUSSIAN_KEY.search(str(k)):   # Russian glosses are not Bashkir
                walk(v, out)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, out)


def collect(app: Path) -> list[str]:
    """Every Bashkir (Cyrillic) text in the app's data files and the app's own string literals."""
    out: list[str] = []
    for f in sorted((app / "data").glob("*.json")):
        walk(json.loads(f.read_text(encoding="utf-8")), out)
    for f in [app / "app.py", *sorted((app / "modules").glob("*.py"))]:
        if f.exists():
            for m in re.finditer(r"""(['"])((?:(?!\1).){1,160}?)\1""", f.read_text(encoding="utf-8")):
                # code strings: only lines with a Bashkir-only letter, so Russian UI text is left out
                if BASHKIR_ONLY.search(m.group(2)) and "{" not in m.group(2):
                    out.append(norm(m.group(2)))
    seen, texts = set(), []
    for t in out:
        # strip a trailing English gloss in brackets, e.g. "ил (country)"
        t = re.sub(r"\s*\([^)]*[A-Za-z][^)]*\)\s*$", "", t).strip(" -–—:;,")
        if t and CYR.search(t) and not re.search(r"[A-Za-z]{3}", t) and key(t) not in seen:
            seen.add(key(t))
            texts.append(t)
    return texts


def letters_page(texts, done, out: Path):
    words = [t for t in texts if " " not in t and key(t) in done]
    rows = []
    for L in SPECIAL:
        ex = [w for w in words if L in w.lower()][:4]
        cells = "".join(f'<div class="w"><b>{w}</b><br><audio controls preload="none" src="{key(w)}.mp3"></audio></div>' for w in ex)
        rows.append(f'<section><h2>{L.upper()} {L}</h2><p>{LETTER_NOTES[L]}</p><div class="g">{cells or "<i>no word yet</i>"}</div></section>')
    out.write_text(f"""<!doctype html><meta charset="utf-8"><title>Bashkir letters by ear</title>
<style>body{{font:18px system-ui;max-width:900px;margin:2em auto;padding:0 1em}}h2{{font-size:32px;margin:.2em 0}}
.g{{display:flex;flex-wrap:wrap;gap:12px}}.w{{border:1px solid #ccc;border-radius:8px;padding:8px}}b{{font-size:22px}}</style>
<h1>Bashkir letters by ear</h1><p>Each word below was read by Meta's MMS Bashkir voice. Listen for the letter in bold
type; if it sounds wrong, note the word, so we can test a fix.</p>{''.join(rows)}""", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True, help="folder of bashkir_memory_palace_enhanced_app")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    app = Path(a.app)
    texts = collect(app)
    outdir = app / "audio_bak"
    outdir.mkdir(exist_ok=True)
    idx_f = outdir / "index.json"
    index = json.loads(idx_f.read_text(encoding="utf-8")) if idx_f.exists() else {}
    todo = [t for t in texts if not (outdir / f"{key(t)}.mp3").exists()]
    print(f"{len(texts)} Bashkir texts, {len(texts) - len(todo)} already recorded, {len(todo)} to go")
    if a.list:
        for t in texts[:60]:
            print(" ", t)
        return
    if a.limit:
        todo = todo[: a.limit]
    if todo:
        import av
        import numpy as np
        import torch
        from transformers import AutoTokenizer, VitsModel
        tok = AutoTokenizer.from_pretrained(MODEL)
        model = VitsModel.from_pretrained(MODEL).eval()
        vocab = set(tok.get_vocab())
        rate = model.config.sampling_rate
        for n, t in enumerate(todo, 1):
            say = speakable(t, vocab)
            if not say:
                continue
            torch.manual_seed(0)  # same text, same clip
            with torch.no_grad():
                wav = model(**tok(say, return_tensors="pt")).waveform[0].numpy()
            pcm = (np.clip(wav, -1, 1) * 32767).astype(np.int16)
            f = outdir / f"{key(t)}.mp3"
            with av.open(str(f), "w", format="mp3") as c:
                s = c.add_stream("mp3", rate=rate)
                s.layout = "mono"
                fr = av.AudioFrame.from_ndarray(pcm[None, :], format="s16", layout="mono")
                fr.sample_rate = rate
                for p in s.encode(fr):
                    c.mux(p)
                for p in s.encode(None):
                    c.mux(p)
            index[key(t)] = {"text": t, "said": say}
            if n % 25 == 0:
                print(f"  {n}/{len(todo)}  {t}")
                idx_f.write_text(json.dumps(index, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    idx_f.write_text(json.dumps(index, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    done = {p.stem for p in outdir.glob("*.mp3")}
    letters_page(texts, done, outdir / "letters.html")
    print(f"done: {len(done)} clips in {outdir}; letter check page: {outdir / 'letters.html'}")


if __name__ == "__main__":
    sys.exit(main())
