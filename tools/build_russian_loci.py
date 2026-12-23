"""The Russian Mind's own loci, made from palaces/russian/books.json (the master file, edit there).

    python tools/build_russian_loci.py          # writes app/data/russian/{loci,words,station_rooms}.json
    python tools/build_russian_loci.py --check  # fails if they are out of date

Every station is built on a book, retold in our own words: a short story in Russian and English and seven
Perches with two words each. The stress mark comes from the Russian lexicon; a word that is missing there, or
that has two stresses (про́пасть, пропа́сть), needs its own "say" in the master file, or the build stops.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "palaces" / "russian" / "books.json"
DATA = ROOT / "app" / "data" / "russian"
ZOOMS = ["eagle", "gate", "path", "heart", "close", "listen", "lookout"]
STRESS = "\u0301"
VOWELS = re.compile("[аеёиоуыэюя]", re.I)


def bare(t: str) -> str:
    return t.replace(STRESS, "")


def stresses() -> dict[str, set[str]]:
    """Word -> every stressed spelling the lexicon gives it."""
    out: dict[str, set[str]] = {}
    for e in json.loads((DATA / "lexicon.json").read_text(encoding="utf-8"))["entries"]:
        bits = e["pos"].split(" · ")
        said = next((b for b in bits[1:2] if STRESS in b), "")
        if not said and ("ё" in e["w"] or len(VOWELS.findall(e["w"])) == 1):
            said = e["w"]
        if said and bare(said) == e["w"]:  # Вселенная and вселенная are two entries
            out.setdefault(e["w"], set()).add(said)
    return out


def build() -> dict[str, dict | list]:
    master, known = json.loads(MASTER.read_text(encoding="utf-8")), stresses()
    loci, words, rooms, seen, bad = {}, [], {}, {}, []
    for locus in master["loci"]:
        stations = []
        for n, s in enumerate(locus["stations"], 1):
            sid = "book_" + s["id"]
            if [r["zoom"] for r in s["rooms"]] != ZOOMS:
                bad.append(f"{sid}: needs the seven Perches in order")
            for r in s["rooms"]:
                if len(r["words"]) != 2:
                    bad.append(f"{sid} {r['zoom']}: needs two words")
                for w in r["words"]:
                    if w["ru"] in seen:
                        bad.append(f"{sid}: {w['ru']} is already taught at {seen[w['ru']]}")
                    seen[w["ru"]] = sid
                    said = {w["say"]} if w.get("say") else known.get(w["ru"], set())
                    if len(said) != 1 or bare(next(iter(said), "")) != w["ru"]:
                        bad.append(f"{sid}: {w['ru']} needs one stressed spelling in \"say\" (found {sorted(said)})")
                        continue
                    words.append({"id": f"{sid}_{r['zoom']}_{w['ru']}", "bashkir": w["ru"], "russian": w["ru"],
                                  "english": w["en"], "ipa": next(iter(said)), "pos": "",
                                  "memory_palace": {"locus": locus["id"], "bird": "", "station": n,
                                                    "mnemonic": f"{s['ru']} · {s['en']}"},
                                  "cultural_context": {"ocm_codes": [], "significance": locus["en"]}})
            stations.append({"id": sid, "number": n, "name": s["en"], "display_name": f"{s['ru']} · {s['en']}",
                             "opening_meditation": f"{s['author']}. Our own retelling.",
                             "story": {"tt": s["story_ru"], "en": s["story_en"]}, "scene": s["main"],
                             "words": [w["ru"] for r in s["rooms"] for w in r["words"]]})
            rooms[sid] = [{"zoom": r["zoom"], "words": [w["ru"] for w in r["words"]], "scene": r["scene"]}
                          for r in s["rooms"]]
        loci[locus["id"]] = {"id": locus["id"], "display_name": f"{locus['ru']} · {locus['en']}",
                             "symbol": locus["symbol"], "bird": "", "description": {"short": locus["about"]},
                             "stations": stations}
    if bad:
        raise SystemExit("palaces/russian/books.json:\n  " + "\n  ".join(bad))
    about = "Made by tools/build_russian_loci.py from palaces/russian/books.json. Do not edit by hand."
    return {"loci.json": loci, "words.json": words, "station_rooms.json": {"about": about, "rooms": rooms}}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    files = {DATA / n: json.dumps(d, ensure_ascii=False, indent=1) + "\n" for n, d in build().items()}
    if "--check" in argv:
        old = [f.name for f, t in files.items() if not f.is_file() or f.read_text(encoding="utf-8") != t]
        if old:
            raise SystemExit("Run python tools/build_russian_loci.py: not up to date: " + ", ".join(old))
        print("Russian loci are up to date")
        return
    for f, t in files.items():
        f.write_text(t, encoding="utf-8", newline="\n")
    print("wrote", ", ".join(f.name for f in files))


if __name__ == "__main__":
    main()
