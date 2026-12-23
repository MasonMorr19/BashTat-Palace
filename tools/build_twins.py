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
# Turkish Mind: Turkish <-> Tatar twins from apertium-tur-tat (Turkish on the left, Latin script).
OUT_TUR = ROOT / "app" / "data" / "net" / "twins_tur_tat.json"
LAT = re.compile(r"[A-Za-zÇçĞğİıÖöŞşÜüÂâÎîÛû]")
SOURCE_TUR = {"name": "Apertium Turkish–Tatar dictionary (apertium-tur-tat)", "licence": "GPL-3.0",
              "url": "https://github.com/apertium/apertium-tur-tat"}


def text(side: str) -> str:
    return " ".join(re.sub(r'\s*n="\w*"|/>', "", TAG.sub("", side).replace("<b/>", " ")).split())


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


def pairs_tur(dix: str) -> list[list[str]]:
    """Turkish (Latin) -> Tatar (Cyrillic) pairs, same rules as pairs()."""
    out = set()
    for _attr, left, right in ENTRY.findall(dix):
        tags = TAG.findall(left)
        pos = tags[0] if tags else ""
        tr, tt = text(left), text(right)
        if not pos or pos in ("np", "abbr") or not LAT.search(tr) or CYR.search(tr) or not CYR.search(tt) \
                or "<" in tr + tt:
            continue
        out.add((tr, tt, pos))
    return [list(p) for p in sorted(out)]


def build(dix_path: Path, pair: str = "tat-bak") -> str:
    dix = dix_path.read_text(encoding="utf-8")
    if pair == "tur-tat":
        p = pairs_tur(dix)
        assert len(p) > 1000, f"only {len(p)} pairs: is {dix_path} the tur-tat dictionary?"
        body = {"about": "Turkish <-> Tatar word twins for Turkish Mind, from Apertium (made by tools/build_twins.py "
                         "--pair tur-tat). Columns: turkish, tatar, part of speech. Machine-translation data: a twin "
                         "is a likely equivalent, not a checked one.",
                "source": SOURCE_TUR, "pairs": p}
        return json.dumps(body, ensure_ascii=False, separators=(",", ":")).replace('],[', '],\n[') + "\n"
    p = pairs(dix)
    assert len(p) > 1000, f"only {len(p)} pairs: is {dix_path} the tat-bak dictionary?"
    body = {"about": "Tatar <-> Bashkir word twins for BashTat Net, from Apertium (made by tools/build_twins.py). "
                     "Columns: tatar, bashkir, part of speech. Machine-translation data: a twin is a likely "
                     "equivalent, not a checked one.",
            "source": SOURCE, "pairs": p}
    return json.dumps(body, ensure_ascii=False, separators=(",", ":")).replace('],[', '],\n[') + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dix", required=True)
    ap.add_argument("--pair", choices=["tat-bak", "tur-tat"], default="tat-bak")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    new = build(Path(a.dix), a.pair)
    out = OUT_TUR if a.pair == "tur-tat" else OUT
    if a.check:
        if not out.is_file() or out.read_text(encoding="utf-8") != new:
            sys.exit(f"{out.relative_to(ROOT)} is out of date (run tools/build_twins.py --pair {a.pair})")
        print(f"{out.name} matches the dictionary")
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(new, encoding="utf-8", newline="\n")
    print(f"wrote {out.relative_to(ROOT)}: {new.count(chr(10))} pairs")


if __name__ == "__main__":
    main()
