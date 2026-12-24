"""Picture prompts for every station and pook room of all four Minds.

    python tools/paint/make_prompts.py          # writes app/data/paint/prompts.json
    python tools/paint/make_prompts.py --check  # health: fails if it would change

One prompt per station (the place + three of its words, in English) and one per pook room
(the place, the room, and its "There is ... here" sentence). House style first (the model
reads only the first 77 tokens). Peace first and no real faces: people become "a traveller"
or a statue; Rose appears only as a red rose. A fixed seed per picture makes a repaint identical
unless you press "again". You can edit any prompt in the paint app before painting.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import nature_walk  # noqa: E402
import station_rooms  # noqa: E402
DATA = ROOT / "app" / "data"
OUT = DATA / "paint" / "prompts.json"
PALACES = ["bashkir", "tatar", "turkish"]
STYLE = "soft watercolour storybook illustration, warm peaceful light, no text, no letters"
NEGATIVE = "text, letters, watermark, weapons, blood, violence, distorted faces, extra fingers"


def seed(pid: str) -> int:
    return int(hashlib.md5(pid.encode()).hexdigest()[:8], 16) % 2_000_000_000


def clean(t: str) -> str:
    t = re.sub(r"\([^)]*\)", "", str(t))
    return " ".join(t.replace("–", ",").split()).strip(" ,.")


# where each Mind's pictures are set: helps the painter pick the right land, light and dress
REGION = {"bashkir": "Bashkortostan, southern Ural mountains", "tatar": "Kazan, Tatarstan, on the Volga",
          "turkish": "Türkiye"}
WORDS = 55  # the offline painter reads about 77 tokens with the house style: keep prompts under this


def place_name(palace: str, key: str, locus: dict) -> str:
    """A real place name for a locus: Tatar loci are themes, so they sit in Kazan."""
    if palace == "tatar":
        return ""
    if palace == "turkish":
        return clean(locus.get("display_name", key).split("–")[0]) or key
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", key)


def fit(text: str, limit: int = WORDS) -> str:
    """Cut a prompt at the last whole phrase that fits, so the end is never chopped mid-word."""
    words = text.split()
    if len(words) <= limit:
        return text
    cut = " ".join(words[:limit])
    return cut[:cut.rfind(",")] if "," in cut else cut


def glosses(palace: str) -> dict[str, str]:
    words = json.loads((DATA / palace / "words.json").read_text(encoding="utf-8"))
    return {w["bashkir"].lower(): clean(w.get("english", "")).split(";")[0] for w in words}


def build() -> dict:
    items = []
    scenes = json.loads((DATA / "paint" / "station_scenes.json").read_text(encoding="utf-8"))["scenes"]
    for palace in PALACES:
        loci = json.loads((DATA / palace / "loci.json").read_text(encoding="utf-8"))
        gl = glosses(palace)
        for lk, locus in loci.items():
            place = ", ".join(x for x in (place_name(palace, lk, locus), REGION[palace]) if x)
            for st in locus.get("stations", []):
                pid = f"{palace}-{st.get('id', lk)}"
                if pid in scenes:  # hand-written scene (app/data/paint/station_scenes.json) beats the word list
                    items.append({"id": pid, "palace": palace, "kind": "station", "locus": lk,
                                  "title": st.get("display_name", st.get("name", "")),
                                  "prompt": fit(f"{clean(st.get('name', ''))}, {place}, {scenes[pid]}"), "seed": seed(pid)})
                    continue
                things = [gl.get(w.lower(), "") for w in st.get("words", [])]
                things = [t for t in things if t and len(t) < 30][:3]
                name = clean(st.get("name", "")) or place
                pid = f"{palace}-{st.get('id', lk)}"
                items.append({"id": pid, "palace": palace, "kind": "station", "locus": lk,
                              "title": st.get("display_name", name),
                              "prompt": fit(f"{name}, {place}" + (f", with {', '.join(things)}" if things else "")),
                              "seed": seed(pid)})
        pook = json.loads((DATA / palace / "pook.json").read_text(encoding="utf-8")).get("pook", [])
        for pk in pook:
            for r in pk.get("rooms", []):
                pid = f"{palace}-pk-{pk['id']}-{r.get('pic') or r.get('room_en', r['room']).lower()}"
                sent = clean(r.get("sentence_en", ""))
                scene = ", ".join(clean(r[k]) for k in ("imago", "statue", "action") if r.get(k))  # Diwa-style I-VII scene
                items.append({"id": pid, "palace": palace, "kind": "pook", "locus": pk.get("locus", ""),
                              "title": f"{pk['name']} · {r['room']}",
                              "prompt": fit(f"{clean(pk['en'])}, {REGION[palace]}, " + (scene if scene else f"{r.get('room_en', '').lower()} view" + (f", {sent}" if sent else ""))),
                              "seed": seed(pid)})
        # seven pictures at a station (app/data/<palace>/station_rooms.json, tools/station_rooms.py)
        names = {st["id"]: clean(st.get("name", "")) for lc in loci.values() for st in lc.get("stations", [])}
        lk_of = {st["id"]: lk for lk, lc in loci.items() for st in lc.get("stations", [])}
        for sid, rooms in station_rooms.load(palace).items():
            for r in rooms:
                pid = f"{palace}-{sid}-{r['zoom']}"
                items.append({"id": pid, "palace": palace, "kind": "station room", "locus": lk_of.get(sid, ""),
                              "title": f"{names.get(sid, sid)} · {r['zoom']}",
                              "prompt": fit(f"{REGION[palace]}, {clean(r['scene'])}"), "seed": seed(pid)})
    # The Russian Mind's own loci: the master file's scenes as they are (a book can be set anywhere)
    for lk, locus in json.loads((DATA / "russian" / "loci.json").read_text(encoding="utf-8")).items():
        rooms = station_rooms.load("russian")
        for st in locus["stations"]:
            for part, scene in [("", st["scene"])] + [("-" + r["zoom"], r["scene"]) for r in rooms[st["id"]]]:
                pid = f"russian-{st['id']}{part}"
                items.append({"id": pid, "palace": "russian", "kind": "station room" if part else "station", "locus": lk,
                              "title": st["name"] + (f" · {part[1:]}" if part else ""), "prompt": fit(scene), "seed": seed(pid)})
    items.extend(nature_walk.prompts(seed))
    return {"about": "Picture prompts for the paint app (tools/paint/paint.py), made by tools/paint/make_prompts.py "
                     "from loci.json, pook.json, words.json and station_scenes.json plus the shared nature walk. Edit in the app; this file is regenerated.",
            "style": STYLE, "negative": NEGATIVE, "items": items}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    text = json.dumps(build(), ensure_ascii=False, indent=1) + "\n"
    if "--check" in argv:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != text:
            sys.exit("app/data/paint/prompts.json is out of date: run python tools/paint/make_prompts.py")
        print("paint prompts match the palaces")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({text.count('\"id\"')} prompts)")


if __name__ == "__main__":
    main()
