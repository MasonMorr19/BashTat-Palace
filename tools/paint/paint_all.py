"""Paint every missing picture of the three Minds, offline, one after another, with a progress line.

    python tools/paint/paint_all.py                 # all palaces, only pictures not made yet
    python tools/paint/paint_all.py --palace tatar  # one palace
    python tools/paint/paint_all.py --limit 5       # a short test

Double-click paint_all.bat for a window you can watch. It uses the same offline painter as the
paint app (stabilityai/sd-turbo on this PC's processor, from the Hugging Face cache; no internet)
and the same prompts (app/data/paint/prompts.json), so a picture made here and one made in the
paint app are the same. Pictures you already made (or repainted by hand) are never overwritten.

To pause: double-click stop_painting.bat (it stops after the current picture). Run again to carry
on; it starts where it stopped. Pictures go to palaces/<palace>/pictures/<id>.jpg, where the
palace walk (Streamlit and the browser page) shows them at each station and pook room.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paint  # noqa: E402

STOP = paint.ROOT / "palaces" / "STOP_PAINT"


def todo(items: list, palace: str | None) -> list:
    out = []
    for it in items:
        if palace and it["palace"] != palace:
            continue
        if not (paint.ROOT / "palaces" / it["palace"] / "pictures" / f"{it['id']}.jpg").is_file():
            out.append(it)
    return out


def hm(seconds: float) -> str:
    m = int(seconds // 60)
    return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--palace", choices=["bashkir", "tatar", "turkish"])
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    data = json.loads(paint.PROMPTS.read_text(encoding="utf-8"))
    total = [i for i in data["items"] if not a.palace or i["palace"] == a.palace]
    left = todo(data["items"], a.palace)
    if a.limit:
        left = left[:a.limit]
    print(f"BashTat paint: {len(total) - len(todo(data['items'], a.palace))} of {len(total)} pictures made; "
          f"painting {len(left)} now (offline, {paint.LOCAL}).")
    if not left:
        print("Nothing to paint. All pictures are made.")
        return
    STOP.unlink(missing_ok=True)
    print("Loading the painter (about a minute the first time)...")
    times = []
    for n, it in enumerate(left, 1):
        if STOP.is_file():
            STOP.unlink(missing_ok=True)
            print("Paused (stop_painting.bat). Run paint_all.bat again to carry on.")
            return
        idx = paint.read_index(it["palace"])
        prompt = idx.get(it["id"], {}).get("prompt", it["prompt"])
        t0 = time.time()
        paint.paint(it, prompt, "local", False, data["style"], data["negative"])
        times.append(time.time() - t0)
        avg = sum(times[-10:]) / len(times[-10:])
        print(f"{n:,} of {len(left):,} done | {avg:.0f} s a picture | about {hm(avg * (len(left) - n))} left"
              f" | {it['palace']}: {it['title']}", flush=True)
    print("done: every picture is painted. Open the palace walk to see them.")


if __name__ == "__main__":
    main()
