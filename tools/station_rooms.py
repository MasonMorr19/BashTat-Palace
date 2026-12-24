"""Seven pictures at every station, two of the station's words in each (app/data/<palace>/station_rooms.json).

    python tools/station_rooms.py          # health check: every room is well formed
    python tools/station_rooms.py --gaps   # stations that don't have their seven rooms yet

Rooms follow the Perch order (eagle, gate, path, heart, close, listen, lookout). Each room names two
different words that the station already lists, so the 7 pictures carry 14 of its words.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "app" / "data"
PALACES = ["bashkir", "tatar", "turkish", "russian"]
ZOOMS = ["eagle", "gate", "path", "heart", "close", "listen", "lookout"]


def stations(palace: str) -> dict[str, list[str]]:
    loci = json.loads((DATA / palace / "loci.json").read_text(encoding="utf-8"))
    return {s["id"]: list(s.get("words", [])) for loc in loci.values() for s in loc.get("stations", [])}


def load(palace: str) -> dict[str, list[dict]]:
    f = DATA / palace / "station_rooms.json"
    return json.loads(f.read_text(encoding="utf-8")).get("rooms", {}) if f.is_file() else {}


def problems(palace: str) -> list[str]:
    st, out = stations(palace), []
    for sid, rooms in load(palace).items():
        if sid not in st:
            out.append(f"{palace} {sid}: no such station in loci.json")
            continue
        if [r.get("zoom") for r in rooms] != ZOOMS:
            out.append(f"{palace} {sid}: rooms must be {', '.join(ZOOMS)} in that order")
        seen = []
        for r in rooms:
            ws = r.get("words", [])
            if len(ws) != 2 or ws[0] == ws[1]:
                out.append(f"{palace} {sid} {r.get('zoom')}: needs two different words")
            out += [f"{palace} {sid} {r.get('zoom')}: {w!r} is not a word of this station" for w in ws if w not in st[sid]]
            seen += ws
            if not str(r.get("scene", "")).strip():
                out.append(f"{palace} {sid} {r.get('zoom')}: no scene for the painter")
        dup = sorted({w for w in seen if seen.count(w) > 1})
        if dup:
            out.append(f"{palace} {sid}: a word sits in two pictures: {', '.join(dup)}")
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--gaps" in argv:
        for p in PALACES:
            have = load(p)
            left = [s for s in stations(p) if s not in have]
            print(f"{p}: {len(have)} of {len(have) + len(left)} stations have seven pictures")
        return
    bad = [x for p in PALACES for x in problems(p)]
    if bad:
        sys.exit("station rooms:\n  " + "\n  ".join(bad))
    print("station rooms: " + ", ".join(f"{p} {len(load(p))}" for p in PALACES))


if __name__ == "__main__":
    main()
