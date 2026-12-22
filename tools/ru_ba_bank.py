#!/usr/bin/env python3
"""Build a cross-checked Russian–Bashkir word bank (with Tatar, Turkish and English) from open data.

Why: new rooms for the illustrated walks need word pairs that are right in all four languages.
The learner's Russian–Bashkir dictionary is copyrighted, so it stays a local check only
(tools/check_rus_bash.py). This bank uses open, credited data instead, and keeps a pair only
when two independent sources agree:

  1. Russian Wiktionary (kaikki.org extraction of ru.wiktionary.org, CC BY-SA): a Russian
     headword's translation table gives Bashkir (ba), plus Tatar (tt), Turkish (tr), English (en).
  2. English Wiktionary (app/data/bashkir/lexicon.json, kaikki, CC BY-SA): the Bashkir word's
     English gloss must contain one of the Russian headword's English translations.
  The Tatar twin comes from Apertium tat-bak (app/data/net/twins.json, GPL-3.0) and must also be
  a Tatar translation in (1) or a Tatar lexicon word with the same English gloss. The Turkish word
  must be a Turkish translation in (1) and appear in the Turkish lexicon with the same English
  sense, or be the Apertium tur-tat twin of the Tatar word.

A row says which checks it passed (`checks`), so you can see why it is trusted. Nothing here is
a claim about the copyrighted volume.

    python tools/ru_ba_bank.py --kaikki path/to/kaikki.org-dictionary-Русский.jsonl
       (the file from https://kaikki.org/ruwiktionary/Русский/ ; 1.7 GB, read as a stream)
    -> app/data/russian/bank.tsv  (english, russian, bashkir, tatar, turkish, pos, checks)

Same input, same output (sorted, no randomness).
"""
import argparse
import csv
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "app/data/russian/bank.tsv"
CYR = re.compile(r"^[А-Яа-яЁёӘәӨөҮүҒғҠҡҢңҘҙҪҫҺһҖҗ\- ]+$")
LAT_TR = re.compile(r"^[A-Za-zÇçĞğİıÖöŞşÜüÂâÎîÛû\- ]+$")
WORD = re.compile(r"[a-z]+")


def lexicon(palace):
    """word -> set of English gloss words (lowercase), from the open lexicon."""
    out = {}
    for e in json.loads((ROOT / f"app/data/{palace}/lexicon.json").read_text(encoding="utf-8"))["entries"]:
        if e.get("pos") in ("suffix", "prefix"):
            continue
        out.setdefault(e["w"].lower(), set()).update(WORD.findall(e.get("en", "").lower()))
    return out


def twins(name, a, b):
    out = {}
    for row in json.loads((ROOT / f"app/data/net/{name}").read_text(encoding="utf-8"))["pairs"]:
        out.setdefault(row[b].lower(), set()).add(row[a].lower())
    return out


def stream(path):
    """Russian nouns, adjectives and verbs that have a Bashkir translation."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            if '"ba"' not in line:
                continue
            e = json.loads(line)
            if e.get("pos") not in ("noun", "adj", "verb", "adv") or " " in e["word"]:
                continue
            tr = {}
            for t in e.get("translations", []):
                w = (t.get("word") or "").strip()
                if w:
                    tr.setdefault(t.get("lang_code"), []).append(w)
            if "ba" in tr and "en" in tr:
                yield e["word"], e["pos"], tr


def build(path):
    ba_lex, tt_lex, tr_lex = lexicon("bashkir"), lexicon("tatar"), lexicon("turkish")
    tat_of_bak = twins("twins.json", 0, 1)          # bashkir -> {tatar}
    tur_of_tat = twins("twins_tur_tat.json", 0, 1)  # tatar -> {turkish}
    rows, seen = [], set()
    for ru, pos, tr in stream(path):
        english = [w.lower() for w in tr["en"] if re.fullmatch(r"[A-Za-z]+", w)]
        if not english:
            continue
        for ba in dict.fromkeys(w.lower() for w in tr["ba"] if CYR.match(w)):
            gloss = ba_lex.get(ba, set())
            en = next((w for w in english if w in gloss), None)
            if not en:
                continue  # check 2 failed: the Bashkir word's own English gloss doesn't match
            checks = ["ru.wikt ru→ba", "en.wikt ba→en"]
            tt_wikt = {w.lower() for w in tr.get("tt", []) if CYR.match(w)}
            tatar = ""
            for tt in sorted(tat_of_bak.get(ba, ())):
                if tt in tt_wikt or en in tt_lex.get(tt, ()):
                    tatar = tt
                    checks.append("apertium ba→tt + " + ("ru.wikt" if tt in tt_wikt else "en.wikt"))
                    break
            turkish = ""
            tr_wikt = [w.lower() for w in tr.get("tr", []) if LAT_TR.match(w)]
            for t in tr_wikt:
                if en in tr_lex.get(t, ()) or t in tur_of_tat.get(tatar, ()):
                    turkish = t
                    checks.append("ru.wikt ru→tr + " + ("en.wikt" if en in tr_lex.get(t, ()) else "apertium"))
                    break
            key = (en, ru, ba)
            if key in seen:
                continue
            seen.add(key)
            rows.append({"english": en, "russian": ru, "bashkir": ba, "tatar": tatar, "turkish": turkish,
                         "pos": pos, "checks": "; ".join(checks)})
    rows.sort(key=lambda r: (r["english"], r["russian"], r["bashkir"]))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kaikki", required=True, type=pathlib.Path)
    args = ap.parse_args()
    rows = build(args.kaikki)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    full = sum(bool(r["tatar"] and r["turkish"]) for r in rows)
    print(f"{len(rows)} Russian–Bashkir pairs checked twice; {full} also have a checked Tatar and Turkish word -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
