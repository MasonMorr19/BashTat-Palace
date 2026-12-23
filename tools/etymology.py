#!/usr/bin/env python3
"""Word origins for BashTat Net, from Wiktionary etymologies (kaikki.org, CC BY-SA 4.0).

Reads the kaikki.org files (the same ones tools/import_open.py uses) and keeps, for each
Bashkir, Tatar, Turkish and Russian headword, the origins its etymology names:

  * Arabic (ar), Persian (fa, fa-cls) and Ottoman Turkish (ota) loans: shared by all three Turkic Minds
  * Proto-Turkic (trk-pro) and Proto-Common-Turkic roots: the old Turkic word behind ba/tt/tr cousins
  * Russian (ru) loans into Bashkir and Tatar, and Turkic loans into Russian (from tt, ba, tr, ota ...)

Writes app/data/net/etymology.json, which tools/build_net.py reads (no kaikki files in CI).
Each origin is one source (Wiktionary), so the Net marks it verified=false.

    python3 tools/etymology.py --src ~/open_data            (folder holding kaikki/<Language>.jsonl)
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "data" / "net" / "etymology.json"
FILES = {"ba": ("Bashkir.jsonl", "bashkir.jsonl"), "tt": ("Tatar.jsonl", "tatar.jsonl"),
         "tr": ("Turkish.jsonl", "turkish.jsonl"), "ru": ("Russian.jsonl", "russian.jsonl")}
TEMPLATES = {"bor", "bor+", "lbor", "ubor", "slbor", "der", "der+", "uder", "inh", "inh+"}
# which origins we keep, per language of the headword
KEEP = {
    "ba": {"ar", "fa", "fa-cls", "ota", "trk-pro", "trk-cmn-pro", "ru", "tt", "tr", "chg"},
    "tt": {"ar", "fa", "fa-cls", "ota", "trk-pro", "trk-cmn-pro", "ru", "ba", "tr", "chg"},
    "tr": {"ar", "fa", "fa-cls", "ota", "trk-pro", "trk-cmn-pro", "trk-oat"},
    "ru": {"tt", "ba", "tr", "ota", "trk", "trk-pro", "trk-cmn-pro", "xqt", "zkz", "chg", "ar", "fa"},
}
# Russian: Arabic and Persian only count when the word came through a Turkic language
RU_TURKIC = {"tt", "ba", "tr", "ota", "trk", "trk-pro", "trk-cmn-pro", "xqt", "zkz", "chg"}
SAME = {"fa-cls": "fa", "trk-cmn-pro": "trk-pro"}  # one node for each origin language
NAME = {"ar": "Arabic", "fa": "Persian", "ota": "Ottoman Turkish", "trk-pro": "Proto-Turkic", "ru": "Russian",
        "tt": "Tatar", "ba": "Bashkir", "tr": "Turkish", "chg": "Chagatai", "trk": "Turkic", "trk-oat": "Old Anatolian Turkish",
        "xqt": "Karakhanid", "zkz": "Khazar"}
HARAKAT = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
SKIP_TAGS = {"vulgar", "offensive", "derogatory", "slur", "ethnic"}


def tidy(lang: str, text: str) -> str:
    """One spelling per origin word: Arabic script without vowel marks, Russian without stress, no '*'."""
    t = unicodedata.normalize("NFC", str(text or "")).strip().strip("*").strip()
    if lang in ("ar", "fa", "ota", "chg"):
        t = HARAKAT.sub("", t)
    if lang == "ru":
        t = unicodedata.normalize("NFC", unicodedata.normalize("NFD", t).replace("\u0301", "").replace("\u0300", ""))
    t = re.sub(r"\s+", " ", t)
    return "" if (not t or t in ("-", "—") or len(t) > 40) else t


def origins(entry: dict, lang: str) -> list[dict]:
    out, chain = [], []
    for t in entry.get("etymology_templates") or []:
        a = t.get("args") or {}
        if t.get("name") not in TEMPLATES or a.get("1") != lang:
            continue
        src = a.get("2", "")
        chain.append(src)
        if src not in KEEP[lang]:
            continue
        if lang == "ru" and src in ("ar", "fa") and not RU_TURKIC & set(chain):
            continue
        word = tidy(SAME.get(src, src), a.get("3", ""))
        if not word:
            continue
        gloss = (a.get("t") or a.get("gloss") or a.get("5") or "").strip()
        o = {"lang": SAME.get(src, src), "w": word, "how": t["name"].rstrip("+").lstrip("ul").replace("sl", "")}
        if gloss and len(gloss) < 60:
            o["gloss"] = gloss
        if o not in out:
            out.append(o)
    return out


def scan(src: Path) -> list[dict]:
    rows = {}
    for lang, names in FILES.items():
        f = next((src / "kaikki" / n for n in names if (src / "kaikki" / n).is_file()), None)
        if f is None:
            print(f"  {lang}: no kaikki file in {src / 'kaikki'}, skipped")
            continue
        n = 0
        with f.open(encoding="utf-8") as fh:
            for line in fh:
                if '"etymology_templates"' not in line:
                    continue
                e = json.loads(line)
                if e.get("lang_code") not in (None, lang) or " " in e.get("word", "").strip() and lang == "ru":
                    continue
                senses = e.get("senses") or []
                if senses and all(SKIP_TAGS & set(s.get("tags", [])) or {"form-of", "alt-of"} & set(s.get("tags", [])) for s in senses):
                    continue
                os_ = origins(e, lang)
                if not os_:
                    continue
                word = tidy(lang, e["word"]) if lang == "ru" else unicodedata.normalize("NFC", e["word"]).strip()
                if lang in ("ba", "tt", "ru") and not re.search("[\u0400-\u04ff]", word):
                    continue  # Latin-script spellings (old Tatar Latin) would split one word in two
                k = (lang, word)
                cur = rows.setdefault(k, {"lang": lang, "w": word, "from": []})
                for o in os_:
                    if o not in cur["from"]:
                        cur["from"].append(o)
                n += 1
        print(f"  {lang}: {sum(1 for r in rows if r[0] == lang):,} words with a kept origin")
    return sorted(rows.values(), key=lambda r: (r["lang"], r["w"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--src", type=Path, default=Path.home() / "open_data")
    a = ap.parse_args(argv)
    rows = scan(a.src)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "about": "Word origins from Wiktionary etymologies (kaikki.org), made by tools/etymology.py. One source: verified=false in the Net.",
        "source": {"name": "Wiktionary (via kaikki.org)", "licence": "CC BY-SA 4.0", "url": "https://kaikki.org/"},
        "names": NAME,
        "words": rows,
    }, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows):,} words")


if __name__ == "__main__":
    main()
