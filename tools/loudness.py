"""Even out how loud each language's clips play.

The four voices were recorded with different tools, so some languages come out quieter
than others (Tatar was about 9 dB under Bashkir and Russian). This measures a fixed sample
of clips per palace with ffmpeg's volumedetect and writes app/data/shared/loudness.json:
for each palace, how many dB to raise it so its typical clip matches the loudest palace.
The apps add that gain when they play a clip (and a limiter keeps peaks from clipping);
the recordings themselves are not changed.

    python tools/loudness.py           # measure and write
    python tools/loudness.py --check   # fail if the file is missing or malformed
"""
import json
import random
import re
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "data" / "shared" / "loudness.json"
DIRS = {"bashkir": "palaces/bashkir/app/audio_bak", "tatar": "palaces/tatar/audio_tat",
        "turkish": "palaces/turkish/audio_tr", "russian": "palaces/russian/audio_rus"}
SAMPLE = 200
QUIET = -45.0  # clips under this are near-silent oddities: leave them out of the median


def mean_db(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "volumedetect",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"mean_volume: (-?[\d.]+) dB", err)
    return float(m.group(1)) if m else None


def measure():
    rng = random.Random(1)
    level = {}
    for pid, d in DIRS.items():
        files = sorted((ROOT / d).glob("*.mp3"))
        if not files:
            continue
        got = [x for x in (mean_db(f) for f in rng.sample(files, min(SAMPLE, len(files)))) if x is not None and x > QUIET]
        level[pid] = round(statistics.median(got), 1)
        print(f"{pid}: median {level[pid]} dB over {len(got)} clips", flush=True)
    top = max(level.values())
    return {"note": "dB to add when a clip plays, so every language is as loud as the loudest (tools/loudness.py)",
            "measured": level, "gainDb": {p: round(top - v, 1) for p, v in level.items()}}


def check():
    d = json.loads(OUT.read_text(encoding="utf-8"))
    g = d["gainDb"]
    assert set(g) <= set(DIRS) and g, g
    assert all(0 <= v <= 24 for v in g.values()), g
    print("loudness.json OK:", ", ".join(f"{p} +{v} dB" for p, v in sorted(g.items())))


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        OUT.write_text(json.dumps(measure(), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        check()
