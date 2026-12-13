#!/usr/bin/env python3
"""Merge every Tatar verb list into ONE: app/data/tatar/verbs.json.

Sources (all already in this repo):
  palaces/tatar/tatar_db.json  vocab.verbs   principal parts: inf, stem, vstem, pres, back
  palaces/tatar/tatar_db.json  verbLab.verbs mnemonic pegs: kw, sc, pron (one stem only)
  app/data/tatar/worksheet_verbs.json        the worksheet's 58 verbs with -рга infinitives
  app/data/tatar/guide.json studioVerbs      the Present-Tense Studio's 35 verbs (+ Bashkir bridge notes)
  app/data/tatar/guide.json volvelleVerbs    the Verb Volvelle's 31 verbs (-рга infinitive = 'will' stem)
  app/data/tatar/guide.json worksheetVerbs   the newer worksheet's 66 verbs
  app/data/tatar/guide.json compounds        its 30 compound verbs (converb + кит-/кил-/җибәр-..., with gloss)

The -рга infinitive gives the 'will' (indefinite future) stem: табарга -> табар,
булырга -> булыр. That settles the -ар/-ыр question for those verbs.

Fails loudly when two sources disagree on a verb's present form or harmony.
`--check` (health workflow) fails if verbs.json is out of date.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from tatar_verbs import VOWELS  # noqa: E402

DB = ROOT / "palaces" / "tatar" / "tatar_db.json"
WS = ROOT / "app" / "data" / "tatar" / "worksheet_verbs.json"
GUIDE = ROOT / "app" / "data" / "tatar" / "guide.json"
OUT = ROOT / "app" / "data" / "tatar" / "verbs.json"
# Known slips in the sources, fixed here so the source files stay byte-for-byte imports.
FIXES = {"онытa": "оныта"}
# 'Will' stems where a source disagrees with Burbiel, Tatar Grammar §968 (the book's list wins):
AUX_FIXES = {"ятыр": "ятар"}  # worksheet ятырга; Burbiel lists ят- -> ятар  # Latin "a" typed inside a Cyrillic word (vocab.verbs оныту)


def clean(s: str) -> str:
    s = FIXES.get(s, s)
    bad = [c for c in s if "a" <= c.lower() <= "z"]
    if bad:
        raise SystemExit(f"Latin letters {bad} inside Tatar word {s!r}")
    return s


def vstem_from(stem: str, pres: str) -> str:
    if stem[-1] in VOWELS:
        return stem
    if pres == stem + "и":  # йөр- / йөри: the hidden stem is йөре- (Burbiel §971: йөреячәк)
        return stem + "е"
    if pres == stem + "ый":
        return stem + "ы"
    if pres.endswith("я"):
        return pres[:-1] + "й"
    return pres[:-1]


def infinitive(stem: str, back: bool) -> str:
    if stem[-1] in "ые" and len(stem) > 2:
        stem = stem[:-1]
    return stem + ("у" if back else "ү")


def build() -> dict:
    db = json.loads(DB.read_text(encoding="utf-8"))
    out: dict[str, dict] = {}

    def key(pre, stem):
        return (pre or "").strip() + "|" + stem

    for v in db["vocab"]["verbs"]:
        inf = v["inf"]
        pre = inf.rsplit(" ", 1)[0] + " " if " " in inf else ""
        stem, pres = clean(v["stem"]), clean(v["pres"])
        vst = clean(v["vstem"])
        if stem.endswith("й") and vst == stem[:-1]:
            vst = stem  # the engine writes й+а as я itself
        if vst == stem:
            vst = vstem_from(stem, pres)
        out[key(pre, stem)] = {"inf": inf, "pre": pre, "stem": stem, "vstem": vst, "pres": pres,
                               "back": bool(v["back"]), "en": v["en"], "note": v.get("note", ""),
                               "src": ["vocab"]}
    for v in db["verbLab"]["verbs"]:
        pre = v.get("pre", "") or ""
        stem, pres, back = clean(v["stem"]), clean(v["p3"]), not v["soft"]
        k = key(pre, stem)
        x = out.get(k)
        if x:
            if x["pres"] != pres or x["back"] != back:
                raise SystemExit(f"verbLab and vocab disagree on {stem}: {pres}/{back} vs {x['pres']}/{x['back']}")
        else:
            x = out[k] = {"inf": pre + infinitive(stem, back), "pre": pre, "stem": stem,
                          "vstem": vstem_from(stem, pres), "pres": pres, "back": back,
                          "en": v["en"], "note": "", "src": []}
        x["src"].append("verblab")
        x.update({"kw": v.get("kw", ""), "sc": v.get("sc", ""), "pron": v.get("pron", "")})
    for v in json.loads(WS.read_text(encoding="utf-8"))["verbs"]:
        pre, stem, pres, back = v.get("pre", ""), clean(v["s"]), clean(v["u"]), v["h"] == "b"
        k = key(pre, stem)
        x = out.get(k)
        if x:
            if x["pres"] != pres or x["back"] != back:
                raise SystemExit(f"worksheet disagrees on {stem}: {pres}/{back} vs {x['pres']}/{x['back']}")
        else:
            x = out[k] = {"inf": pre + infinitive(stem, back), "pre": pre, "stem": stem,
                          "vstem": vstem_from(stem, pres), "pres": pres, "back": back,
                          "en": v["en"], "note": v.get("note", ""), "src": []}
        x["src"].append("worksheet")
        x["cat"] = v.get("cat", "")
        rga = v["inf"][len(pre):]
        if not rga.endswith(("га", "гә")):
            raise SystemExit(f"worksheet infinitive {v['inf']!r} does not end in -га/-гә")
        x["aux"] = AUX_FIXES.get(rga[:-2], rga[:-2])
    for v in json.loads(GUIDE.read_text(encoding="utf-8"))["studioVerbs"]:
        words = v["r"].split(" ")
        pre = " ".join(words[:-1]) + " " if len(words) > 1 else ""
        stem, pres, back = clean(words[-1]), clean(v["aff"][2][len(pre):]), v["h"] == "back"
        k = key(pre, stem)
        x = out.get(k)
        if x:
            if x["pres"] != pres or x["back"] != back:
                raise SystemExit(f"studio disagrees on {stem}: {pres}/{back} vs {x['pres']}/{x['back']}")
        else:
            x = out[k] = {"inf": v["inf"], "pre": pre, "stem": stem, "vstem": vstem_from(stem, pres),
                          "pres": pres, "back": back, "en": v["g"], "note": "", "src": []}
        x["src"].append("studio")
        if v.get("bk"):
            x["bk"], x["bn"] = v["bk"], v.get("bn", "")
    g = json.loads(GUIDE.read_text(encoding="utf-8"))

    def merge(src, pre, stem, pres, back, en, extra):
        k = key(pre, stem)
        x = out.get(k)
        if x:
            if x["pres"] != pres or x["back"] != back:
                raise SystemExit(f"{src} disagrees on {pre}{stem}: {pres}/{back} vs {x['pres']}/{x['back']}")
        else:
            x = out[k] = {"inf": pre + infinitive(stem, back), "pre": pre, "stem": stem,
                          "vstem": vstem_from(stem, pres), "pres": pres, "back": back, "en": en, "note": "", "src": []}
        if src not in x["src"]:
            x["src"].append(src)
        for kk, vv in extra.items():
            x.setdefault(kk, vv)
        return x

    for v in g["volvelleVerbs"]:
        pre = v.get("pre", "")
        x = merge("volvelle", pre, clean(v["stem"]), clean(v["pres"]), v["back"], v["en"], {})
        if x["inf"] != v["inf"] and "vocab" not in x["src"]:
            x["inf"] = v["inf"]
        rga = v["inf2"][len(pre):]
        aux = AUX_FIXES.get(rga[:-2], rga[:-2])
        if x.get("aux") and x["aux"] != aux:
            raise SystemExit(f"volvelle and worksheet disagree on the 'will' stem of {stem}: {aux} vs {x['aux']}")
        x["aux"] = aux
    for v in g["worksheetVerbs"]:
        merge("worksheet", v.get("pre", ""), clean(v["s"]), clean(v["u"]), v["h"] == "b", v["en"], {"cat": v.get("cat", "")})
    for v in g["compounds"]:
        merge("worksheet", v["pre"], clean(v["s"]), clean(v["u"]), v["h"] == "b", v["en"],
              {"cat": v.get("cat", ""), "gloss": v.get("gloss", ""), "ctype": v.get("ctype", "")})
    verbs = sorted(out.values(), key=lambda x: (x["stem"], x["pre"]))
    for i, x in enumerate(verbs, 1):
        x["id"] = i
    return {"about": "Made by tools/build_verbs.py from vocab.verbs, verbLab.verbs, the worksheets, the studio and the volvelle. "
                     "Do not edit by hand; fix the sources.", "verbs": verbs}


def text() -> str:
    return json.dumps(build(), ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def main():
    t = text()
    if "--check" in sys.argv:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != t:
            sys.exit("app/data/tatar/verbs.json is out of date: run python tools/build_verbs.py")
        print(f"app/data/tatar/verbs.json matches its sources ({len(json.loads(t)['verbs'])} verbs)")
        return
    OUT.write_text(t, encoding="utf-8")
    print(f"{len(json.loads(t)['verbs'])} verbs -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
