"""Illustrated routes shared by four languages. No model or network needed to read them."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "palaces/russian"
AUDIO = {"bashkir": "palaces/bashkir/app/audio_bak/", "tatar": "palaces/tatar/audio_tat/",
         "turkish": "palaces/turkish/audio_tr/", "russian": "palaces/russian/audio_rus/"}
ZOOMS = ("eagle", "gate", "path", "heart", "close", "listen", "lookout")
# Words come from the learner's Russian–Bashkir volume (source "book", with a page; checked locally by
# tools/check_rus_bash.py) or from the open word bank app/data/russian/bank.tsv (source "bank": Russian
# and English Wiktionary agree, with Apertium Tatar and checked Turkish; made by tools/ru_ba_bank.py).
BANK = ROOT / "app/data/russian/bank.tsv"
ROUTES = {"nature": ("Nature walk", "🌲"), "everyday": ("Everyday life", "🏠"),
          "russia": ("Journey across Russia", "🚂")}
REAL = {"russia"}  # walks of real places (sources in palaces/russian/README.md), not imagined scenes
PATTERNS = {"russian": ("Что это?", "Это"), "bashkir": ("Был нимә?", "Был"),
            "tatar": ("Бу нәрсә?", "Бу"), "turkish": ("Bu ne?", "Bu")}


def dialogue(lang, word):
    question, start = PATTERNS[lang]
    return question, f"{start} {word}."


def comparisons():
    """Hand-selected dictionary rows, separate from the Perch and review inventory."""
    with (SOURCE / "comparisons.tsv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def companions():
    """Bashkir, Tatar and Turkish partners of the Russian book words, by Russian word."""
    with (SOURCE / "book_companions.tsv").open(encoding="utf-8", newline="") as f:
        return {r["russian"]: r for r in csv.DictReader(f, delimiter="\t")}


def sure(row, lang):
    """Two or more sources give this partner."""
    return ";" in row[lang + "_src"]


def load():
    with (SOURCE / "words.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    words = {r["english"]: r for r in rows}
    places = json.loads((SOURCE / "perches.json").read_text(encoding="utf-8"))
    places.extend(json.loads((SOURCE / "everyday.json").read_text(encoding="utf-8")))
    places.extend(json.loads((SOURCE / "russia.json").read_text(encoding="utf-8")))
    if len({p["id"] for p in places}) != len(places):
        raise ValueError("Perch IDs must be unique across walks")
    used = []
    for place in places:
        route = place.setdefault("walk", "nature")
        if route not in ROUTES:
            raise ValueError(f"Unknown walk: {route}")
        if len(place["rooms"]) != len(ZOOMS):
            raise ValueError(f"{place['id']} needs seven views ({', '.join(ZOOMS)})")
        for zoom, room in zip(ZOOMS, place["rooms"]):
            if len(room["words"]) != 2:
                raise ValueError("Each illustrated room needs a pair of words")
            room["id"] = f"{route}-{place['id']}-{zoom}"
            room["zoom"] = zoom
            used.extend(room["words"])
    if sorted(used) != sorted(words) or len(words) != len(rows):
        raise ValueError("Every concept needs exactly one room")
    bank = set()
    if BANK.is_file():
        with BANK.open(encoding="utf-8", newline="") as f:
            bank = {(r["english"], r["russian"], r["bashkir"], r["tatar"], r["turkish"])
                    for r in csv.DictReader(f, delimiter="\t")}
    for row in rows:
        if not all(row[lang].strip() for lang in AUDIO):
            raise ValueError(f"Incomplete entry: {row['english']}")
        source = row.get("source") or "book"
        if source == "book" and not 1 <= int(row["page"] or 0) <= 808:
            raise ValueError(f"Book entry needs a page: {row['english']}")
        if source == "bank" and (row["english"], row["russian"], row["bashkir"], row["tatar"], row["turkish"]) not in bank:
            raise ValueError(f"Not in the checked word bank: {row['english']}")
        if source not in ("book", "bank"):
            raise ValueError(f"Unknown source for {row['english']}: {source}")
    return words, places


def prompts(seed):
    _, places = load()
    for place in places:
        for room in place["rooms"]:
            pid = "russian-" + room["id"]
            yield {"id": pid, "palace": "russian", "kind": "pook", "locus": place["id"],
                   "title": place["name"] + " · " + " / ".join(room["words"]),
                   "prompt": room["prompt"], "seed": seed(pid)}


def note(row):
    """Where a word comes from, shown on its card."""
    if (row.get("source") or "book") == "book":
        return "Rus–Bash I · p. " + row["page"]
    return "Wiktionary ru + en · Apertium"
