#!/usr/bin/env python3
"""Word origins for BashTat Net, from Wiktionary etymologies (kaikki.org, CC BY-SA 4.0).

Reads the kaikki.org files (the same ones tools/import_open.py uses) and keeps, for each
Bashkir, Tatar, Turkish and Russian headword, the origins its etymology names:

  * Arabic (ar), Persian (fa, fa-cls) and Ottoman Turkish (ota) loans: shared by all three Turkic Minds
  * Proto-Turkic (trk-pro) and Proto-Common-Turkic roots: the old Turkic word behind ba/tt/tr cousins
  * Russian (ru) loans into Bashkir and Tatar, and Turkic, Arabic and Persian words behind Russian ones
  * for Russian palace words also the Slavic, Greek, Latin, French and German words behind them
  * cousins ("compare Tatar ..."): the same old word alive in two Minds, for palace words only

A spelling can hide several words. A palace word gets a history only when that history's meaning, or the
meaning of its older word, shares an English word with the palace's own meaning. Without that rule Turkish
yazin, "literature", would get the history of yazin, "in summer".

Writes app/data/net/etymology.json, which tools/build_net.py reads (no kaikki files in CI).
Each origin is one source (Wiktionary), so the Net marks it verified=false.

    python3 tools/etymology.py --src ~/open_data            (folder holding kaikki/<Language>.jsonl)
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_net  # noqa: E402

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
# Only for words that stand in the Russian Mind: nearly every Russian word has a Slavic ancestor.
PALACE_ONLY = {"ru": {"sla-pro", "orv", "cu", "grc", "la", "fr", "de"}}
HOW = {"bor": "bor", "lbor": "bor", "ubor": "bor", "slbor": "bor", "der": "der", "uder": "der", "inh": "inh"}
# Peace first: drug, prison and combat words get no place in the graph's extra Russian words.
QUIET = set("гашиш кат кумарить напас марафет кайф байрактар джихад моджахед душман интифада кобель ясырь зиндан талиб макар".split())
STOP = set("a an the to of or and in on for with be is as at by from one something someone somebody used not".split())
SAME = {"fa-cls": "fa", "trk-cmn-pro": "trk-pro"}  # one node for each origin language
NAME = {"ar": "Arabic", "fa": "Persian", "ota": "Ottoman Turkish", "trk-pro": "Proto-Turkic", "ru": "Russian",
        "tt": "Tatar", "ba": "Bashkir", "tr": "Turkish", "chg": "Chagatai", "trk": "Turkic", "trk-oat": "Old Anatolian Turkish",
        "xqt": "Karakhanid", "zkz": "Khazar",
        "sla-pro": "Proto-Slavic", "orv": "Old East Slavic", "cu": "Old Church Slavonic", "grc": "Ancient Greek",
        "la": "Latin", "fr": "French", "de": "German"}
HARAKAT = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
SKIP_TAGS = {"vulgar", "offensive", "derogatory", "slur", "ethnic"}


def tidy(lang: str, text: str) -> str:
    """One spelling per origin word: Arabic script without vowel marks, Russian without stress, no '*'."""
    t = unicodedata.normalize("NFC", re.split(r"[<\n]", str(text or ""))[0]).strip().strip("*").strip()
    if lang in ("ar", "fa", "ota", "chg"):
        t = HARAKAT.sub("", t)
    if lang == "ru":
        t = unicodedata.normalize("NFC", unicodedata.normalize("NFD", t).replace("\u0301", "").replace("\u0300", ""))
    t = re.sub(r"\s+", " ", t)
    return "" if (not t or t in ("-", "—") or len(t) > 40) else t


def origins(entry: dict, lang: str, more: bool = False) -> list[dict]:
    """Older words the entry names. more=True also keeps PALACE_ONLY languages."""
    out, keep = [], KEEP[lang] | (PALACE_ONLY.get(lang, set()) if more else set())
    for t in entry.get("etymology_templates") or []:
        a = t.get("args") or {}
        if t.get("name") == "ety" and a.get("1") == lang and a.get("2", "").lstrip(":") in HOW:
            # the newer template holds the whole chain: "ota:قهوه<ety:der<ar:قهوة>>"
            for src, text in re.findall(r"(?:^|[<\n'\[])([a-z]{2,3}(?:-[a-z]{3})*):([^<>\n]+)", str(a.get("3", ""))):
                word = tidy(SAME.get(src, src), text) if src in keep else ""
                o = {"lang": SAME.get(src, src), "w": word, "how": HOW[a["2"].lstrip(":")]}
                if word and not any(x["lang"] == o["lang"] and x["w"] == word for x in out):
                    out.append(o)
            continue
        if t.get("name") not in TEMPLATES or a.get("1") != lang:
            continue
        src = a.get("2", "")
        if src not in keep:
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


def cousins(entry: dict, lang: str) -> list[dict]:
    """Words of the other Minds that Wiktionary names as cognates."""
    out = []
    for t in entry.get("etymology_templates") or []:
        a = t.get("args") or {}
        if t.get("name") == "cog" and a.get("1") in FILES and a["1"] != lang:
            o = {"lang": a["1"], "w": tidy(a["1"], a.get("2", ""))}
            gloss = (a.get("t") or a.get("4") or "").strip()
            if gloss and len(gloss) < 60:
                o["gloss"] = gloss
            if o["w"] and not any((x["lang"], x["w"]) == (o["lang"], o["w"]) for x in out):
                out.append(o)
    return out


def meaning_words(text: str) -> set:
    return {w for w in re.findall(r"[a-z]{2,}", str(text).lower()) if w not in STOP}


def fits(entry: dict, found: list[dict], gloss: str) -> bool:
    """Does this Wiktionary entry mean what the palace word means?"""
    told = " ".join(g for s in entry.get("senses", []) for g in s.get("glosses", [])) + " " + " ".join(o.get("gloss", "") for o in found)
    return bool(meaning_words(gloss) & meaning_words(told))


def scan(src: Path) -> list[dict]:
    rows = {}
    palace = {n["id"]: n.get("gloss", "") for n in build_net.build(origins=False)["nodes"] if n.get("palace")}
    for lang, names in FILES.items():
        f = next((src / "kaikki" / n for n in names if (src / "kaikki" / n).is_file()), None)
        if f is None:
            print(f"  {lang}: no kaikki file in {src / 'kaikki'}, skipped")
            continue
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
                wid = f"{lang}:{build_net.key(e['word'])}"
                os_, cs = origins(e, lang, wid in palace), cousins(e, lang)
                if wid not in palace:
                    cs = []
                    if lang == "ru" and build_net.key(e["word"]) in QUIET:
                        continue
                elif not fits(e, os_, palace[wid]):
                    continue
                if not (os_ or cs):
                    continue
                word = tidy(lang, e["word"]) if lang == "ru" else unicodedata.normalize("NFC", e["word"]).strip()
                if lang in ("ba", "tt", "ru") and not re.search("[\u0400-\u04ff]", word):
                    continue  # Latin-script spellings (old Tatar Latin) would split one word in two
                k = (lang, word)
                cur = rows.setdefault(k, {"lang": lang, "w": word, "from": []})
                for o in os_:
                    if o not in cur["from"]:
                        cur["from"].append(o)
                for c in cs:
                    if c not in cur.setdefault("cousins", []):
                        cur["cousins"].append(c)
        print(f"  {lang}: {sum(1 for r in rows if r[0] == lang):,} words with a kept origin or cousin")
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
