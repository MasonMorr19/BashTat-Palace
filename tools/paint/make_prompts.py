"""Picture prompts for every station and pook room of the three Minds (Bashkir, Tatar, Turkish).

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


def glosses(palace: str) -> dict[str, str]:
    words = json.loads((DATA / palace / "words.json").read_text(encoding="utf-8"))
    return {w["bashkir"].lower(): clean(w.get("english", "")).split(";")[0] for w in words}


def build() -> dict:
    items = []
    for palace in PALACES:
        loci = json.loads((DATA / palace / "loci.json").read_text(encoding="utf-8"))
        gl = glosses(palace)
        for lk, locus in loci.items():
            place = clean(locus.get("display_name", lk).split("–")[-1]) or lk
            for st in locus.get("stations", []):
                things = [gl.get(w.lower(), "") for w in st.get("words", [])]
                things = [t for t in things if t and len(t) < 30][:3]
                name = clean(st.get("name", "")) or place
                pid = f"{palace}-{st.get('id', lk)}"
                items.append({"id": pid, "palace": palace, "kind": "station", "locus": lk,
                              "title": st.get("display_name", name),
                              "prompt": f"{name}, {place}" + (f", with {', '.join(things)}" if things else ""),
                              "seed": seed(pid)})
        pook = json.loads((DATA / palace / "pook.json").read_text(encoding="utf-8")).get("pook", [])
        for pk in pook:
            for r in pk.get("rooms", []):
                pid = f"{palace}-pk-{pk['id']}-{r.get('pic') or r.get('room_en', r['room']).lower()}"
                sent = clean(r.get("sentence_en", ""))
                scene = ", ".join(clean(r[k]) for k in ("imago", "statue", "action") if r.get(k))  # Diwa-style I-VII scene
                items.append({"id": pid, "palace": palace, "kind": "pook", "locus": pk.get("locus", ""),
                              "title": f"{pk['name']} · {r['room']}",
                              "prompt": f"{clean(pk['en'])}, " + (scene if scene else f"{r.get('room_en', '').lower()} view" + (f", {sent}" if sent else "")),
                              "seed": seed(pid)})
    return {"about": "Picture prompts for the paint app (tools/paint/paint.py), made by tools/paint/make_prompts.py "
                     "from loci.json, pook.json and words.json. Edit in the app; this file is regenerated.",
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
