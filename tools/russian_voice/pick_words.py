"""Choose which Russian dictionary words are recorded next, most used first -> dictionary_words.txt.

    pip install wordfreq
    python tools/russian_voice/pick_words.py [--count 17000]

Usage comes from wordfreq (Robyn Speer; Apache 2.0, data CC BY-SA 4.0). The most common words are left out:
the main PC records the first 2,000, and its order may differ a little from this one, so the first 2,500 of two
orders are skipped here (this one, and the most frequent in our example sentences). Left out as well: words
already recorded, abbreviations in capitals (this voice cannot spell them) and phrases.
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import import_open  # noqa: E402
from russian_voice import make_audio_rus as M  # noqa: E402

COMMON = 2500


def main():
    from wordfreq import zipf_frequency
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=17000)
    a = ap.parse_args()
    entries = json.loads((M.DATA / "lexicon.json").read_text(encoding="utf-8"))["entries"]
    rows = json.loads((M.DATA / "examples.json").read_text(encoding="utf-8"))["sentences"]
    seen = collections.Counter(t for r in rows for t in re.findall(r"[а-яё-]+", M.plain(r["t"]).lower()))
    skip = {e["w"] for e in entries if not import_open.keep_line(e["w"], e["en"])}
    words = sorted({e["w"] for e in entries if re.fullmatch(r"[А-ЯЁа-яё][а-яё]*(?:-[а-яё]+)*", e["w"]) and len(e["w"]) > 1})
    by_use = sorted(words, key=lambda w: (-zipf_frequency(w, "ru"), w))
    by_ours = sorted(words, key=lambda w: (-seen[w.lower()], len(w), w))
    common = set(by_use[:COMMON]) | set(by_ours[:COMMON])
    index = json.loads((M.OUT / "index.json").read_text(encoding="utf-8"))
    pick = [w for w in by_use if w not in common and w not in skip and M.key(w) not in index][: a.count]
    M.WORDS.write_text("\n".join(pick) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(pick):,} words, from {pick[0]} to {pick[-1]}; {len(common):,} common ones left to the main PC")


if __name__ == "__main__":
    main()
