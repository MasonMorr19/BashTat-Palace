"""What the batch recorder needs to know about Russian (voice: facebook/mms-tts-rus, offline).

    python tools/turkish_voice/record_batches.py --lang russian            # record the example sentences
    python tools/turkish_voice/record_batches.py --lang russian --bench 40 # time it, keep nothing
    python tools/turkish_voice/record_batches.py --lang russian --what words   # record dictionary words

A clip is filed under the sentence as it is written, stress marks included (Я учу́сь), but the voice gets
plain letters: it was trained on text without stress marks, so it chooses the stress by itself and can be
wrong. Sentences with digits or "и т.п." are read from spoken.tsv, written by hand, because a Russian
number changes with its case (в 1956 году -> в тысяча девятьсот пятьдесят шестом году). A digit that is not
in spoken.tsv is an error, never a silent gap.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "app" / "data" / "russian"
OUT = ROOT / "palaces" / "russian" / "audio_rus"
MODEL = "facebook/mms-tts-rus"
WORDS = Path(__file__).resolve().parent / "dictionary_words.txt"      # chosen by pick_words.py
WHAT = os.environ.get("BASHTAT_RECORD_WHAT", "sentences")             # set by --what: sentences, words or phrases
PACE = 0.85 if WHAT == "words" else 0.94      # slower than the voice's own speed, single words most of all
SPOKEN = Path(__file__).resolve().parent / "spoken.tsv"
SAY = {"сша": "сэ шэ а", "дтп": "дэ тэ пэ", "нло": "эн эл о", "мчс": "эм чэ эс", "чп": "чэ пэ", "рф": "эр эф",
       "ссср": "эс эс эс эр", "ддт": "дэ дэ тэ", "сво": "эс вэ о", "кд": "ка дэ", "ека": "е ка а"}


def norm(text: str) -> str:
    return unicodedata.normalize("NFC", " ".join(str(text).split()))


tidy = norm


def key(text: str) -> str:
    """The same key as build_explorer.clip_key."""
    return hashlib.md5(norm(text).encode("utf-8")).hexdigest()


def plain(text: str) -> str:
    """Without stress marks (й and ё keep theirs) and invisible spaces."""
    t = "".join(c for c in unicodedata.normalize("NFD", text) if c not in "\u0300\u0301\u200b")
    return norm(t).replace("ë", "ё")


def spoken() -> dict[str, str]:
    with SPOKEN.open(encoding="utf-8", newline="") as f:
        return {a: b for a, b in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}


_SPOKEN = spoken()


def crisp(text: str) -> str:
    t = plain(text)
    t = _SPOKEN.get(t, t)
    if re.search(r"[\d%$°]", t):
        raise ValueError(f"write this one out in {SPOKEN.name}: {t}")
    return re.sub(r"[А-Яа-яЁё]+", lambda m: SAY.get(m[0].lower(), m[0]) if m[0].isupper() else m[0], t)


def speakable(text: str, vocab: set[str] | None) -> str:
    """Only letters the voice knows; any other sign becomes a space. A letter it does not know is an error."""
    t = re.sub(r"[’']", "", text.lower())
    if vocab is not None and "ё" not in vocab:
        t = t.replace("ё", "е")
    keep = "".join(c if c.isalpha() or (c in "-" and (vocab is None or c in vocab)) else " " for c in t)
    keep = re.sub(r"(?<!\S)-+|-+(?!\S)", " ", keep)
    odd = {c for c in keep if c.isalpha()} - (vocab if vocab is not None else set("абвгдеёжзийклмнопрстуфхцчшщъыьэюя"))
    if odd:
        raise ValueError(f"letters this voice does not know: {sorted(odd)}")
    return " ".join(keep.split())


def pieces(text: str) -> list[str]:
    """Said one at a time with a short breath between, because the voice runs over commas and full stops.
    A piece of one or two words is joined to its neighbour: alone it comes out mumbled. (Speech recognition
    understood 95% of the letters this way and 92% without the breaths; 32 sentences, 2026-12-23.)"""
    out: list[str] = []
    for p in re.split(r"[.!?…;:,‽]+|\s/\s|\s[—–―-]\s", crisp(text)):
        if not re.search(r"\w", p):
            continue
        if out and (len(p.split()) < 3 or len(out[-1].split()) < 3):
            out[-1] += " " + p.strip()
        else:
            out.append(p.strip())
    return out


def misread(entry: dict) -> bool:
    return False


def words() -> list[dict]:
    """The chosen dictionary words, most used first."""
    en = {}
    for e in json.loads((DATA / "lexicon.json").read_text(encoding="utf-8"))["entries"]:
        en.setdefault(e["w"], e["en"])
    return [{"t": w, "en": en.get(w, "")} for w in WORDS.read_text(encoding="utf-8").split("\n") if w]


def phrases() -> list[dict]:
    """Dictionary entries of several words (идиомы, "мужской род"), once each."""
    from import_open import keep_line
    once = {}
    for e in json.loads((DATA / "lexicon.json").read_text(encoding="utf-8"))["entries"]:
        if " " in e["w"].strip() and keep_line(e["w"], e["en"]):
            once.setdefault(key(e["w"]), {"t": tidy(e["w"]), "en": e["en"]})
    return sorted(once.values(), key=lambda r: (len(r["t"].split()), r["t"]))


def sentences() -> list[dict]:
    """Every example sentence once, longest first (the main PC starts from the short ones)."""
    rows = json.loads((DATA / "examples.json").read_text(encoding="utf-8"))["sentences"]
    once = {}
    for r in rows:
        t = tidy(r["t"])
        if t:
            once.setdefault(key(t), {"t": t, "en": r.get("en", "")})
    return sorted(once.values(), key=lambda r: -len(r["t"].split()))
