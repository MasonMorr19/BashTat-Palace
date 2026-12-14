"""BashTat Net, first real edges: Tatar <-> Bashkir word twins from Apertium's tat-bak dictionary.

Source: https://github.com/apertium/apertium-tat-bak (apertium-tat-bak.tat-bak.dix, GPL-3.0),
a hand-made bilingual dictionary for machine translation. Download that one file anywhere
(raw.githubusercontent.com works from the cloud and the laptop), then:

    python tools/build_twins.py --dix path/to/apertium-tat-bak.tat-bak.dix
    python tools/build_twins.py --dix ... --check

Writes app/data/net/twins.json: [tatar, bashkir, part of speech]. Proper names (np) and abbreviations are left
out (places and surnames are mostly spelled the same). The page uses the twins to lend an
English meaning across: a Tatar word without one borrows its Bashkir twin's, marked "via twin"
and NOT checked by a person. The file keeps Apertium's licence (GPL-3.0) and credit.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "app" / "data" / "net" / "twins.json"
ENTRY = re.compile(r"<e([^>]*)>\s*<p>\s*<l>(.*?)</l>\s*<r>(.*?)</r>", re.S)
CYR = re.compile(r"[А-Яа-яЁёӘәӨөҮүҖҗҢңҺһҘҙҪҫҠҡҒғ]")
TAG = re.compile(r'<s n="([^"]+)"/>')
SOURCE = {"name": "Apertium Tatar–Bashkir dictionary (apertium-tat-bak)", "licence": "GPL-3.0",
          "url": "https://github.com/apertium/apertium-tat-bak"}


def text(side: str) -> str:
    return " ".join(TAG.sub("", side).replace("<b/>", " ").split())


def pairs(dix: str) -> list[list[str]]:
    out = set()
    for _attr, left, right in ENTRY.findall(dix):
        tags = TAG.findall(left)
        pos = tags[0] if tags else ""
        tt, ba = text(left), text(right)
        if not pos or pos in ("np", "abbr") or not CYR.search(tt) or not CYR.search(ba) or "<" in tt + ba:
            continue
        out.add((tt, ba, pos))
    return [list(p) for p in sorted(out)]


def build(dix_path: Path) -> str:
    p = pairs(dix_path.read_text(encoding="utf-8"))
    assert len(p) > 1000, f"only {len(p)} pairs: is {dix_path} the tat-bak dictionary?"
    body = {"about": "Tatar <-> Bashkir word twins for BashTat Net, from Apertium (made by tools/build_twins.py). "
                     "Columns: tatar, bashkir, part of speech. Machine-translation data: a twin is a likely "
                     "equivalent, not a checked one.",
            "source": SOURCE, "pairs": p}
    return json.dumps(body, ensure_ascii=False, separators=(",", ":")).replace('],[', '],\n[') + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dix", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    new = build(Path(a.dix))
    if a.check:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != new:
            sys.exit("app/data/net/twins.json is out of date (run tools/build_twins.py)")
        print("twins.json matches the dictionary")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(new, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)}: {new.count(chr(10))} pairs")


if __name__ == "__main__":
    main()
