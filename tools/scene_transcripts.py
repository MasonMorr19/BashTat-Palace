"""Write recordings/TRANSCRIPTS.md: every finished scene in English, made from the session manifests.

    python tools/scene_transcripts.py            # write the file
    python tools/scene_transcripts.py --check    # fail if it is out of date
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "recordings/TRANSCRIPTS.md"
NAMES = {"welgista": "Woman worker (walk out)", "manong": "Old manong (wait)", "singil": "The one who collects",
         "patawad": "The one who forgives", "chakchak": "Chak-chak, the grandmother", "honey": "Honey, the beekeeper",
         "voice": "The made voice", "saksi": "The witness", "passerby": "Passer-by"}
GUIDE = {"story": "The traveller", "eytesh": "Lakandiwa", "balagtasan": "Lakandiwa", "trial": "Lakandiwa"}


def scenes():
    entries, out = {}, []
    for f in sorted((ROOT / "recordings").glob("session-*-manifest.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        entries.update({x["id"]: x for x in d["entries"]})
        out += [(d, s) for s in d.get("duets", [])]
    return entries, out


def text() -> str:
    entries, found = scenes()
    lines = ["# Transcripts in English", "",
             "Every finished scene, in the order it is spoken. Made by `tools/scene_transcripts.py` from the session "
             "manifests; the original lines are in the `session-*-script.md` files. The wording is still a draft: no "
             "native speaker has checked it yet.", ""]
    for d, s in found:
        guide = next((v for k, v in GUIDE.items() if s["id"].startswith(k)), "Guide")
        lines += [f"## {s['title']}", ""]
        if d.get("scene"):
            lines += [f"*{d['scene']}.*", ""]
        last = None
        for part in s["parts"]:
            if isinstance(part, dict):
                lines += ["*(the flute plays)*", ""]
                last = None
                continue
            together = isinstance(part, list)
            x = entries[part[0] if together else part]
            who = "All together" if together and len(part) > 2 else "Both together" if together else \
                guide if x["role"] == "guide" else NAMES.get(x["role"], x["role"].capitalize())
            who += "" if together else f" ({x['language']})"
            if who == last:
                lines[-2] += " " + x["english"]
            else:
                lines += [f"**{who}:** {x['english']}", ""]
            last = who
    return "\n".join(lines)


if __name__ == "__main__":
    if "--check" in sys.argv:
        ok = OUT.is_file() and OUT.read_text(encoding="utf-8") == text()
        print("transcripts are up to date" if ok else "run python tools/scene_transcripts.py")
        sys.exit(not ok)
    OUT.write_text(text(), encoding="utf-8", newline="\n")
    print("wrote", OUT.name)
