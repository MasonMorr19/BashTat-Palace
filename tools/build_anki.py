#!/usr/bin/env python3
"""An Anki deck of every palace word card, with its recorded clip.

    python tools/build_anki.py              # writes BashTat.apkg here (git-ignored)
    python tools/build_anki.py out.apkg

Four sub-decks for Bashkort, Tatar, Turkish and Russian Mind, in walk
order. Each note makes two cards: word -> meaning, and meaning -> word.
Fields: Word, Beats, Meaning, Note, Audio, Palace, Place (wing › station).
Ids are fixed, so importing a newer deck updates your cards instead of
duplicating them, and your Anki review history is kept.

Data: explorer/data.js (made by tools/build_explorer.py from four palaces).
Needs: pip install genanki
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DECK_IDS = {"bashkir": 1_734_100_001, "tatar": 1_734_100_002, "turkish": 1_734_100_003, "russian": 1_734_100_004}
MODEL_ID = 1_734_100_010
NAMES = {"bashkir": "Bashkort Mind", "tatar": "Tatar Mind", "turkish": "Turkish Mind", "russian": "Russian Mind"}

CSS = """.card { font-family: system-ui, "Segoe UI", "Noto Sans", sans-serif; font-size: 22px;
  text-align: center; color: #1f2328; background: #fbfaf7; }
.w { font-size: 46px; font-weight: 650; } .beats { font-size: 28px; color: #1f6f5c; }
.en { font-size: 28px; } .note, .place { font-size: 17px; color: #5b616b; margin-top: 10px; }"""


def data() -> dict:
    s = (ROOT / "explorer" / "data.js").read_text(encoding="utf-8")
    return json.loads(s.split("=", 1)[1].strip().rstrip(";"))


def guid(palace: str, word: str) -> str:
    return hashlib.sha1(f"bashtat:{palace}:{word}".encode("utf-8")).hexdigest()[:20]


def notes():
    """(palace, fields, clip path or None) in walk order; one note per word per palace."""
    seen = set()
    for p in data()["palaces"]:
        for w in p["wings"]:
            for s in w["stations"]:
                for x in s["words"]:
                    key = (p["id"], x["w"])
                    if key in seen or not x.get("en"):
                        continue
                    seen.add(key)
                    clip = ROOT / p["clipBase"] / f'{x["clip"]}.mp3' if x.get("clip") else None
                    clip = clip if clip and clip.is_file() else None
                    yield p["id"], [x["w"], x.get("beats") if x.get("beats") != x["w"] else "", x["en"],
                                    x.get("note", ""), f"[sound:{clip.name}]" if clip else "",
                                    NAMES[p["id"]], f'{w["name"]} › {s["title"]}'], clip


def build(out: Path) -> dict:
    import genanki  # noqa: PLC0415

    model = genanki.Model(
        MODEL_ID, "BashTat word",
        fields=[{"name": n} for n in ("Word", "Beats", "Meaning", "Note", "Audio", "Palace", "Place")],
        templates=[
            {"name": "Word → meaning",
             "qfmt": '<div class="w">{{Word}}</div><div class="beats">{{Beats}}</div>{{Audio}}',
             "afmt": '{{FrontSide}}<hr id="answer"><div class="en">{{Meaning}}</div>'
                     '<div class="note">{{Note}}</div><div class="place">{{Palace}} · {{Place}}</div>'},
            {"name": "Meaning → word",
             "qfmt": '<div class="en">{{Meaning}}</div><div class="place">{{Palace}}</div>',
             "afmt": '{{FrontSide}}<hr id="answer"><div class="w">{{Word}}</div><div class="beats">{{Beats}}</div>'
                     '{{Audio}}<div class="note">{{Note}}</div>'},
        ],
        css=CSS)
    decks = {k: genanki.Deck(v, f"BashTat::{NAMES[k]}") for k, v in DECK_IDS.items()}
    media, counts = [], {k: 0 for k in decks}
    for palace, fields, clip in notes():
        decks[palace].add_note(genanki.Note(model=model, fields=fields, guid=guid(palace, fields[0])))
        counts[palace] += 1
        if clip:
            media.append(str(clip))
    pkg = genanki.Package(list(decks.values()))
    pkg.media_files = sorted(set(media))
    pkg.write_to_file(str(out))
    return {"notes": counts, "clips": len(pkg.media_files)}


def apkg_bytes() -> bytes:
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "BashTat.apkg"
        build(out)
        return out.read_bytes()


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "BashTat.apkg"
    r = build(out)
    print(f"wrote {out} : {r['notes']} notes, {r['clips']} clips")
