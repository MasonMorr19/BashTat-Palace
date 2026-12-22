"""Illustrated routes shared by four languages. No model or network needed to read them."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "palaces/russian"
AUDIO = {"bashkir": "palaces/bashkir/app/audio_bak/", "tatar": "palaces/tatar/audio_tat/",
         "turkish": "palaces/turkish/audio_tr/", "russian": "palaces/russian/audio_rus/"}
ZOOMS = ("eagle", "gate", "path", "heart", "close", "lookout")
ROUTES = {"nature": ("Nature walk", "🌲"), "everyday": ("Everyday life", "🏠")}
PATTERNS = {"russian": ("Что это?", "Это"), "bashkir": ("Был нимә?", "Был"),
            "tatar": ("Бу нәрсә?", "Бу"), "turkish": ("Bu ne?", "Bu")}


def dialogue(lang, word):
    question, start = PATTERNS[lang]
    return question, f"{start} {word}."


def comparisons():
    """Hand-selected dictionary rows, separate from the Perch and review inventory."""
    with (SOURCE / "comparisons.tsv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def load():
    with (SOURCE / "words.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    words = {r["english"]: r for r in rows}
    places = json.loads((SOURCE / "perches.json").read_text(encoding="utf-8"))
    places.extend(json.loads((SOURCE / "everyday.json").read_text(encoding="utf-8")))
    if len({p["id"] for p in places}) != len(places):
        raise ValueError("Perch IDs must be unique across walks")
    used = []
    for place in places:
        route = place.setdefault("walk", "nature")
        if route not in ROUTES:
            raise ValueError(f"Unknown walk: {route}")
        if len(place["rooms"]) != len(ZOOMS):
            raise ValueError(f"{place['id']} needs six views")
        for zoom, room in zip(ZOOMS, place["rooms"]):
            if len(room["words"]) != 2:
                raise ValueError("Each illustrated room needs a pair of words")
            room["id"] = f"{route}-{place['id']}-{zoom}"
            room["zoom"] = zoom
            used.extend(room["words"])
    if sorted(used) != sorted(words) or len(words) != len(rows):
        raise ValueError("Every concept needs exactly one room")
    for row in rows:
        if not all(row[lang].strip() for lang in AUDIO) or not 1 <= int(row["page"]) <= 808:
            raise ValueError(f"Incomplete entry: {row['english']}")
    return words, places


def prompts(seed):
    _, places = load()
    for place in places:
        for room in place["rooms"]:
            pid = "russian-" + room["id"]
            yield {"id": pid, "palace": "russian", "kind": "pook", "locus": place["id"],
                   "title": place["name"] + " · " + " / ".join(room["words"]),
                   "prompt": room["prompt"], "seed": seed(pid)}
