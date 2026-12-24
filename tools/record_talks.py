"""Record the lines of the 👥 Conversations room (app/data/shared/talks.json) that have no clip yet.

Usage: python tools/record_talks.py            record what is missing, in each Mind's own voice
       python tools/record_talks.py --check    list what is missing, record nothing
Same offline voices and clip names as every other sentence (tools/nature_media.py).
"""
import json
import sys

import nature_media as N
from nature_walk import AUDIO, ROOT

TALKS = ROOT / "app" / "data" / "shared" / "talks.json"


def missing():
    talks = json.loads(TALKS.read_text(encoding="utf-8"))["talks"]
    for lang, base in AUDIO.items():
        idx = N.index(ROOT / base)
        for text in dict.fromkeys(x[lang] for t in talks for x in t["lines"]):
            key = N.clip_key(text)
            if key not in idx or not (ROOT / base / f"{key}.mp3").is_file():
                yield lang, text


if __name__ == "__main__":
    todo, voice, indexes = list(missing()), {}, {}
    print(len(todo), "lines without a recording")
    if "--check" in sys.argv:
        sys.exit(1 if todo else 0)
    for n, (lang, text) in enumerate(todo, 1):
        N.record(lang, text, voice, indexes)
        if n == len(todo) or todo[n][0] != lang:
            N.checkpoint(lang, indexes[lang])
            print(lang, "done,", n, "of", len(todo), flush=True)
