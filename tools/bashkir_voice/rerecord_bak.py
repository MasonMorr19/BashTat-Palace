"""Re-record the Bashkir palace clips with your two voice rules (13 December 2026).

The 1,475 Bashkir clips (palaces/bashkir/app/audio_bak) were made before the rules, so:
  * CRISP ENDINGS: a single word is said in beats (һау-мы-һы-ғыҙ, the chunking rule), and every
    clip gets 0.3 s of silence after it, because MMS voices swallow the last sound.
  * RUSSIAN VOICE for what is not Bashkir: single letters, Russian loans listed in
    tools/bashkir_voice/russian_voice.txt, and texts with ц щ ё ъ and no Bashkir-only letter.

Same texts and the same file names (md5 key) as the palace's own recorder
(palaces/bashkir/tools/bashkir_voice/make_audio_bak.py, an imported copy we do not edit),
so the app, the browser page and the PDF play the new clips at once. Runs on the laptop:

    python tools/bashkir_voice/rerecord_bak.py --list         # count and show, record nothing
    python tools/bashkir_voice/rerecord_bak.py --limit 20     # a small batch to judge by ear
    python tools/bashkir_voice/rerecord_bak.py                # the full run (chunks of 250)

A clip whose index entry says "crisp": true is skipped, so a stopped run goes on where it
stopped. A file named STOP in the clip folder pauses it before the next chunk. --hours caps it.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "palaces" / "bashkir" / "app"
OUT = APP / "audio_bak"
RUS_MODEL = "facebook/mms-tts-rus"
RUSSIAN_LIST = Path(__file__).with_name("russian_voice.txt")
RUSSIAN_ONLY = re.compile(r"[ЦцЩщЁёЪъ]")

_spec = importlib.util.spec_from_file_location(
    "make_audio_bak", ROOT / "palaces" / "bashkir" / "tools" / "bashkir_voice" / "make_audio_bak.py")
bak = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bak)
sys.path.insert(0, str(ROOT / "tools"))
from build_explorer import beats  # noqa: E402
from say_numbers import misread, say_numbers  # noqa: E402

norm, key, collect, BASHKIR_ONLY = bak.norm, bak.key, bak.collect, bak.BASHKIR_ONLY


def russian_words() -> set[str]:
    if not RUSSIAN_LIST.is_file():
        return set()
    return {norm(l).lower() for l in RUSSIAN_LIST.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.lstrip().startswith("#")}


def voice_for(text: str, russian: set[str]) -> str:
    """'rus' for single letters, listed loans and Russian-only spelling; else 'bak'."""
    t = norm(text)
    if BASHKIR_ONLY.search(t):
        return "bak"
    letters = re.sub(r"[^\w]", "", t)
    if len(letters) == 1 or t.lower().strip(".!?,") in russian or RUSSIAN_ONLY.search(t):
        return "rus"
    return "bak"


def crisp(text: str) -> str:
    """One word -> its beats; the line closes with a stop (dropped later if the voice lacks '.')."""
    t = say_numbers(norm(text), "bak")      # the voice has no digits: "11 йыл" -> "ун бер йыл"
    if " " not in t:
        t = beats(t)
    return t.rstrip(".!?,") + "."


def said(text: str, voice: str, vocab: set[str]) -> str:
    src = crisp(text)
    if voice == "bak":
        return bak.speakable(src, vocab)
    return " ".join("".join(c if c in vocab else " " for c in norm(src).lower()).split())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--chunk", type=int, default=250)
    ap.add_argument("--hours", type=float, default=3.0)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--gaps", nargs="*", metavar="AREA",
                    help="also record every Bashkir text the apps can play that has no clip yet (tools/audio_gaps.py); "
                         "no AREA = palace walk and Streamlit rooms; or name areas, e.g. dictionary sentences")
    ap.add_argument("--numbers", action="store_true",
                    help="only re-record clips whose text has digits and was read before numbers were spelled out")
    a = ap.parse_args(argv)
    texts = collect(APP)
    if a.gaps is not None:
        import audio_gaps
        seen = {key(t) for t in texts}
        texts += [t for t in audio_gaps.missing("bashkir", set(a.gaps) or None) if key(t) not in seen]
    idx_f = OUT / "index.json"
    index = json.loads(idx_f.read_text(encoding="utf-8")) if idx_f.exists() else {}
    todo = [t for t in texts if not index.get(key(t), {}).get("crisp") or misread(index[key(t)])]
    if a.numbers:
        todo = [e["text"] for e in index.values() if misread(e)]
    russian = russian_words()
    rus = [t for t in texts if voice_for(t, russian) == "rus"]
    print(f"{len(texts)} Bashkir texts, {len(texts) - len(todo)} already crisp, {len(todo)} to (re)record; "
          f"{len(rus)} with the Russian voice")
    if a.list:
        print("Russian voice:", ", ".join(rus[:40]))
        for t in texts[:30]:
            print(" ", voice_for(t, russian), t, "->", crisp(t))
        return
    if a.limit:
        todo = todo[: a.limit]
    if not todo:
        return
    import av
    import numpy as np
    import torch
    from transformers import AutoTokenizer, VitsModel
    voices = {}

    def voice(name):
        if name not in voices:
            mid = bak.MODEL if name == "bak" else RUS_MODEL
            tok = AutoTokenizer.from_pretrained(mid)
            voices[name] = (tok, VitsModel.from_pretrained(mid).eval(), set(tok.get_vocab()))
        return voices[name]

    start, made, failed = time.time(), 0, []
    for n, t in enumerate(todo, 1):
        if (n - 1) % a.chunk == 0 and n > 1:
            idx_f.write_text(json.dumps(index, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
            print(f"  chunk saved: {made} made")
            if (OUT / "STOP").exists():
                print("STOP file found: paused; delete it and run again to go on")
                break
        if time.time() - start > a.hours * 3600:
            print(f"time cap of {a.hours} h reached; run again to go on")
            break
        v = voice_for(t, russian)
        tok, model, vocab = voice(v)
        s = said(t, v, vocab)
        if not s:
            failed.append(t)
            continue
        rate = model.config.sampling_rate
        torch.manual_seed(0)  # same text, same clip
        with torch.no_grad():
            wav = model(**tok(s, return_tensors="pt")).waveform[0].numpy()
        wav = np.concatenate([wav, np.zeros(int(rate * 0.3), dtype=wav.dtype)])
        pcm = (np.clip(wav, -1, 1) * 32767).astype(np.int16)
        tmp = OUT / f"{key(t)}.tmp.mp3"
        with av.open(str(tmp), "w", format="mp3") as c:
            st = c.add_stream("mp3", rate=rate)
            st.layout = "mono"
            fr = av.AudioFrame.from_ndarray(pcm[None, :], format="s16", layout="mono")
            fr.sample_rate = rate
            for p in st.encode(fr):
                c.mux(p)
            for p in st.encode(None):
                c.mux(p)
        tmp.replace(OUT / f"{key(t)}.mp3")
        index[key(t)] = {"text": t, "said": s, "voice": bak.MODEL if v == "bak" else RUS_MODEL, "crisp": True}
        if re.search(r"[\d½¼¾]", t):
            index[key(t)]["numbers"] = True
        made += 1
        if made % 50 == 0:
            print(f"  {made}/{len(todo)}  {t} -> {s}")
    idx_f.write_text(json.dumps(index, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    print(f"done: {made} re-recorded, {len(failed)} skipped (nothing speakable): {failed[:10]}")


if __name__ == "__main__":
    main()
