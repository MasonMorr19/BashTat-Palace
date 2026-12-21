#!/usr/bin/env python3
"""Find a word inside its endings: томның -> Том + "of (genitive)".

    python tools/forms.py tatar томның эшләргә   # analyse words
    python tools/forms.py --coverage             # how many sentence words the dictionary now finds

The endings live in app/data/shared/endings.json (one list per language, plus whole irregular
forms such as миңа = мин "to me"). The browser app's Dictionary search uses the same file and
the same rule (explorer/app.js, findForm): try the longest ending first, up to three endings
deep, and accept a stem only if it is at least 2 letters and already in the dictionary.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENDINGS = ROOT / "app" / "data" / "shared" / "endings.json"
DEPTH, MIN_STEM = 3, 2


def table(palace: str) -> dict:
    return json.loads(ENDINGS.read_text(encoding="utf-8"))[palace]


def analyse(word: str, known: set[str], tab: dict) -> tuple[str, list[str]] | None:
    """(dictionary word, [meanings of the endings, innermost first]) or None. known: lower-case dictionary words.
    Every reading is tried; the one with the fewest endings wins, then the longest stem."""
    w = word.lower()
    if w in known:
        return w, []
    if w in tab["irregular"]:
        stem, means = tab["irregular"][w]
        return stem, [means]
    ends, lemma, soften = tab["endings"], tab.get("lemma", []), tab.get("soften", {})
    best = None

    def entry(stem: str):
        stems = [stem] + ([stem[:-1] + soften[stem[-1]]] if stem[-1] in soften else [])
        for s in stems:
            if s in known:
                return s
            bases = [s] + ([s[:-1]] if s[-1] in tab.get("lemma_drop", []) else [])
            for b in bases:
                for tail in lemma:
                    if b + tail in known:
                        return b + tail
        return None

    def go(rest: str, chain: list[str]):
        nonlocal best
        if chain:
            hit = entry(rest)
            if hit:
                cand = (len(chain), -len(rest), hit, list(reversed(chain)))
                if best is None or cand[:2] < best[:2]:
                    best = cand
        if len(chain) == DEPTH:
            return
        for suf, means in ends:
            if rest.endswith(suf) and len(rest) - len(suf) >= MIN_STEM:
                go(rest[: -len(suf)], chain + [means])

    go(w, [])
    return (best[2], best[3]) if best else None


def coverage() -> None:
    sys.path.insert(0, str(ROOT / "tools"))
    import build_explorer as B
    for palace in ("bashkir", "tatar", "turkish"):
        o = B.open_data(palace)
        known = {e[0].lower() for e in o["entries"]}
        tab = table(palace)
        missing, found = collections.Counter(), collections.Counter()
        for s in o["sentences"]:
            for w in re.findall(r"[^\W\d_]+", s[0].lower()):
                if w in known or len(w) < 3:
                    continue
                missing[w] += 1
                if analyse(w, known, tab):
                    found[w] += 1
        print(f"{palace}: {len(missing)} sentence words not in the dictionary as written; "
              f"{len(found)} of them found inside their endings ({sum(found.values())} of {sum(missing.values())} uses)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("palace", nargs="?")
    ap.add_argument("words", nargs="*")
    ap.add_argument("--coverage", action="store_true")
    a = ap.parse_args()
    if a.coverage:
        coverage()
        return 0
    sys.path.insert(0, str(ROOT / "tools"))
    import build_explorer as B
    o = B.open_data(a.palace)
    known = {e[0].lower() for e in o["entries"]}
    for w in a.words:
        r = analyse(w, known, table(a.palace))
        print(w, "=", (r[0] + " + " + " + ".join(r[1])) if r else "not found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
