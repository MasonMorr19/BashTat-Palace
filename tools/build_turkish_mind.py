"""Turkish Mind: build app/data/turkish/words.json and loci.json from the hand-kept sources.

Sources: the Türkiye Vault (palaces/turkish/Türkiye Vault/, edit it in Obsidian) is the master copy;
tools/turkish_vault.py build writes the two files read here. Never edit the generated JSON:
- palaces/turkish/words.tsv      one line per word: station ("Istanbul 2"), turkish, english, pos, [tatar twin], [mnemonic]
- palaces/turkish/stations.json  the loci in walk order (İstanbul … Sinop) and their stations; numbers follow this order

Tatar twins link Turkish Mind to Tatar Mind. A twin written by hand in words.tsv must be found in
our own Tatar data (Tatar Mind words, the open Tatar lexicon, the Tatar side of the Tatar–Bashkir
twins) or in Apertium's Turkish–Tatar dictionary (app/data/net/twins_tur_tat.json); otherwise the
build stops. A word with no hand twin borrows one from Apertium only when Apertium gives exactly one.

    python tools/build_turkish_mind.py           # write
    python tools/build_turkish_mind.py --check   # fail if the JSON is out of date

Same input, same output (no clocks, no randomness).
"""
from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "palaces" / "turkish"
OUT = ROOT / "app" / "data" / "turkish"
POS = {"noun", "verb", "adj", "adv", "num", "pron", "conj", "expr"}


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s.strip())


def read_tsv(path: Path = SRC / "words.tsv") -> list[dict]:
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        cols = [nfc(c) for c in line.split("\t")] + ["", ""]
        st, tr, en, pos, twin, note = cols[:6]
        key, _, idx = st.rpartition(" ")
        assert key and idx.isdigit(), f"words.tsv line {n}: station must look like 'Istanbul 2', got {st!r}"
        assert tr and en, f"words.tsv line {n}: Turkish word and English meaning are both needed"
        assert pos in POS, f"words.tsv line {n}: part of speech {pos!r} is not one of {sorted(POS)}"
        rows.append({"station": (key, int(idx)), "turkish": tr, "english": en, "pos": pos, "twin": twin, "note": note,
                     "line": n})
    seen = {}
    for r in rows:
        assert r["turkish"] not in seen, (f"words.tsv line {r['line']}: {r['turkish']!r} is already on line "
                                         f"{seen[r['turkish']]}")
        seen[r["turkish"]] = r["line"]
    return rows


def verb_stem(tr: str) -> str:
    """gitmek -> git, okumak -> oku (Turkish dictionary form minus -mek/-mak)."""
    return tr[:-3] if tr.endswith(("mek", "mak")) else tr


def tatar_known(root: Path = ROOT) -> set[str]:
    """Every Tatar word we already hold: Tatar Mind words, the open lexicon, Tatar side of the twins."""
    known = set()
    data = root / "app" / "data"
    for w in json.loads((data / "tatar" / "words.json").read_text(encoding="utf-8")):
        known.add(nfc(w["bashkir"]).lower())
    lex = data / "tatar" / "lexicon.json"
    if lex.is_file():
        known |= {nfc(e["w"]).lower() for e in json.loads(lex.read_text(encoding="utf-8")).get("entries", [])}
    tw = data / "net" / "twins.json"
    if tw.is_file():
        known |= {nfc(p[0]).lower() for p in json.loads(tw.read_text(encoding="utf-8"))["pairs"]}
    return known


def apertium(root: Path = ROOT) -> dict[str, list[str]]:
    path = root / "app" / "data" / "net" / "twins_tur_tat.json"
    out: dict[str, list[str]] = {}
    for tr, tt, _pos in json.loads(path.read_text(encoding="utf-8"))["pairs"]:
        out.setdefault(nfc(tr).lower(), []).append(nfc(tt))
    return out


def twin_for(r: dict, known: set[str], ap: dict) -> tuple[str, str]:
    """(tatar twin, where it was found) or ("", "")."""
    cands = ap.get(r["turkish"].lower(), []) + (ap.get(verb_stem(r["turkish"]).lower(), []) if r["pos"] == "verb" else [])
    if r["twin"] == "-":           # "-" in words.tsv: no twin (Apertium's guess was wrong)
        return "", ""
    if r["twin"]:
        t = r["twin"]
        if t in cands or t.lower() in {c.lower() for c in cands}:
            return t, "apertium"
        if t.lower() in known:
            return t, "tatar data"
        raise SystemExit(f"words.tsv line {r['line']}: Tatar twin {t!r} for {r['turkish']!r} is in neither our "
                         f"Tatar data nor Apertium (Apertium has: {cands or 'nothing'}). Check it or leave it out.")
    if len(set(cands)) == 1 and r["pos"] != "verb":
        return cands[0], "apertium"
    return "", ""


def build(root: Path = ROOT) -> dict[str, str]:
    rows = read_tsv(root / "palaces" / "turkish" / "words.tsv")
    st = json.loads((root / "palaces" / "turkish" / "stations.json").read_text(encoding="utf-8"))
    known, ap = tatar_known(root), apertium(root)
    stations, number = {}, 0
    for locus in st["loci"]:
        for j, s in enumerate(locus["stations"], 1):
            number += 1
            stations[(locus["key"], j)] = (locus, number)
    rows.sort(key=lambda r: (stations[r["station"]][1] if r["station"] in stations else 0, r["line"]))
    words, loci = [], {}
    for i, r in enumerate(rows, 1):
        assert r["station"] in stations, f"words.tsv line {r['line']}: no station {' '.join(map(str, r['station']))}"
        locus, num = stations[r["station"]]
        twin, where = twin_for(r, known, ap)
        mnemonic = r["note"]
        if twin:
            mnemonic = (mnemonic + " " if mnemonic else "") + f"In Tatar: {twin}."
        words.append({
            "id": f"tr_{i:03d}", "bashkir": r["turkish"], "ipa": "", "russian": "", "pos": r["pos"],
            "english": r["english"],
            "memory_palace": {"locus": locus["key"], "bird": locus["key"], "station": num, "mnemonic": mnemonic},
            "tatar_twin": twin, "twin_source": where,
            "cultural_context": {"ocm_codes": [], "significance": locus["key"], "sources": ["Turkish Mind word list"]},
        })
    number = 0
    for locus in st["loci"]:
        out_st = []
        for s in locus["stations"]:
            number += 1
            out_st.append({
                "id": f"st_tr_{number:02d}", "number": number, "name": s["name"], "display_name": s["display_name"],
                "words": [w["bashkir"] for w in words if w["memory_palace"]["station"] == number],
                "opening_meditation": s["opening"], "closing_meditation": s["closing"],
            })
        assert all(x["words"] for x in out_st), f"{locus['key']}: a station has no words"
        loci[locus["key"]] = {
            "id": f"locus_{locus['key'].lower()}", "name": locus["key"], "display_name": locus["display_name"],
            "bird": locus["key"], "symbol": locus["symbol"],
            "description": {"short": locus["short"], "long": "", "ibn_arabi_connection": ""},
            "stations": out_st,
        }
    dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"  # noqa: E731
    return {"words.json": dump(words), "loci.json": dump(loci)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    files = build()
    if a.check:
        stale = [n for n, t in files.items() if not (OUT / n).is_file() or (OUT / n).read_text(encoding="utf-8") != t]
        if stale:
            sys.exit(f"app/data/turkish/{', '.join(stale)} out of date (run tools/build_turkish_mind.py)")
        print("Turkish Mind data matches palaces/turkish")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for n, t in files.items():
        (OUT / n).write_text(t, encoding="utf-8", newline="\n")
    w = json.loads(files["words.json"])
    print(f"wrote app/data/turkish: {len(w)} words, {sum(1 for x in w if x['tatar_twin'])} with a Tatar twin")


if __name__ == "__main__":
    main()
