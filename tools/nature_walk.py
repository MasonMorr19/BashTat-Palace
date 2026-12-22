"""One illustrated route shared by four languages. No model or network needed to read it."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "palaces/russian"
AUDIO = {"bashkir": "palaces/bashkir/app/audio_bak/", "tatar": "palaces/tatar/audio_tat/",
         "turkish": "palaces/turkish/audio_tr/", "russian": "palaces/russian/audio_rus/"}
ZOOMS = ("eagle", "gate", "path", "heart", "close", "lookout")


def load():
    with (SOURCE / "words.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    words = {r["english"]: r for r in rows}
    places = json.loads((SOURCE / "perches.json").read_text(encoding="utf-8"))
    used = []
    for place in places:
        if len(place["rooms"]) != len(ZOOMS):
            raise ValueError(f"{place['id']} needs six views")
        for zoom, room in zip(ZOOMS, place["rooms"]):
            room["id"] = f"nature-{place['id']}-{zoom}"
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
