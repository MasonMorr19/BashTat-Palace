"""Make the tables for the Russian Grammar room from Wiktionary (kaikki.org, CC BY-SA 4.0).

    python tools/russian_grammar.py --src ..\\open_data     # writes app/data/russian/grammar.json

Reads open_data/kaikki/russian.jsonl (the same file as tools/import_open.py) and keeps the full
tables, with stress, for a chosen set of words: every Russian word in the walks
(palaces/russian/words.tsv), the motion verbs and their prefixed forms, and a core list of
everyday verbs and adjectives (CORE below). Nouns: six cases, singular and plural. Adjectives:
long forms by gender, short forms, comparative. Verbs: aspect and partner, present or perfective
future, past, imperative, participles and adverbial participles. Pre-1918 spellings ("dated")
are left out. The notes beside the tables are hand-kept in app/data/russian/grammar_notes.json.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "app" / "data" / "russian" / "grammar.json"
CASES = ["nominative", "genitive", "dative", "accusative", "instrumental", "prepositional"]
PERSONS = [("first-person", "singular"), ("second-person", "singular"), ("third-person", "singular"),
           ("first-person", "plural"), ("second-person", "plural"), ("third-person", "plural")]
MOTION = "идти ходить ехать ездить бежать бегать лететь летать плыть плавать нести носить вести водить везти возить".split()
PREFIXED = ("прийти приходить уйти уходить войти входить выйти выходить перейти переходить зайти заходить подойти "
            "подходить отойти отходить дойти доходить пройти проходить обойти обходить приехать приезжать уехать "
            "уезжать въехать въезжать выехать выезжать переехать переезжать съездить принести приносить привезти "
            "привозить прилететь прилетать улететь улетать").split()
CORE_VERBS = ("быть есть пить спать жить знать думать говорить сказать читать прочитать писать написать делать "
              "сделать видеть увидеть смотреть посмотреть слышать услышать слушать любить хотеть мочь давать дать "
              "брать взять стоять сидеть лежать сесть лечь встать работать учить учиться понимать понять помнить "
              "забыть начинать начать кончать кончить открывать открыть закрывать закрыть покупать купить "
              "петь спеть играть звонить позвонить ждать искать найти помогать помочь просить попросить "
              "отвечать ответить спрашивать спросить готовить приготовить мыть умываться одеваться").split()
CORE_ADJS = ("новый старый большой маленький хороший плохой молодой красивый тёплый холодный горячий "
             "длинный короткий высокий низкий широкий тихий громкий лёгкий тяжёлый синий русский "
             "добрый умный весёлый свежий светлый тёмный дорогой близкий").split()
KEEP_POS = {"noun", "verb", "adj"}


def norm(t: str) -> str:
    return unicodedata.normalize("NFC", " ".join(str(t).split()))


def plain(t: str) -> str:
    """Without the stress mark: the key the app searches by."""
    return unicodedata.normalize("NFC", unicodedata.normalize("NFD", t).replace("\u0301", "")).replace("^*", "")


def wanted() -> set[str]:
    words = set(MOTION + PREFIXED + CORE_VERBS + CORE_ADJS)
    f = ROOT / "palaces" / "russian" / "words.tsv"
    if f.is_file():
        for row in csv.DictReader(f.open(encoding="utf-8"), delimiter="\t"):
            w = norm(row.get("russian", "")).lower()
            if w and " " not in w:
                words.add(w)
    return words


def forms_by(row: dict) -> list[tuple[str, set]]:
    out = []
    for x in row.get("forms", []):
        tags = set(x.get("tags", []))
        form = norm(x["form"]).replace("^*", "")
        if tags & {"dated", "romanization", "class", "table-tags", "inflection-template"} or form in ("-", "—") \
                or re.search(r"[A-Za-z]", form):
            continue
        out.append((form, tags))
    return out


def pick(forms, *need, avoid=()) -> str:
    """All forms with these tags, joined (some cells have two: кни́гой / кни́гою)."""
    hits = []
    for f, tags in forms:
        if set(need) <= tags and not set(avoid) & tags and f not in hits:
            hits.append(f)
    return " / ".join(hits)


def noun(row, forms):
    canon = set(next((t for f, t in forms if "canonical" in t), set()))
    head = " ".join(h.get("expansion", "") for h in row.get("head_templates", []))
    g = next((k[0] for k in ("masculine", "feminine", "neuter") if k in canon), "") or \
        (re.search(r"\)\s+(m|f|n)\b", head) or [None, ""])[1]
    if not canon & {"animate", "inanimate"}:
        canon = canon | ({"animate"} if re.search(r"\)\s+[mfn]\s+anim\b", head) else set())
    t = {"sg": [pick(forms, c, "singular") for c in CASES], "pl": [pick(forms, c, "plural") for c in CASES]}
    if not t["sg"][0] and not t["pl"][0]:
        return None
    return {"g": g, "anim": "animate" in canon, **t}


def adjective(row, forms):
    def cell(case, *g):
        return pick(forms, case, *g)
    t = {"m": [cell(c, "masculine") if c != "accusative" else pick(forms, c, "inanimate", "masculine") for c in CASES],
         "n": [cell(c, "neuter") for c in CASES],
         "f": [cell(c, "feminine") for c in CASES],
         "pl": [cell(c, "plural") if c != "accusative" else pick(forms, c, "inanimate", "plural") for c in CASES],
         "short": [pick(forms, "short-form", g) for g in ("masculine", "feminine", "neuter", "plural")],
         "comp": pick(forms, "comparative")}
    return t if t["m"][0] else None


def verb(row, forms):
    canon = set(next((t for f, t in forms if "canonical" in t or "infinitive" in t), set()))
    aspect = "impf/pf" if {"imperfective", "perfective"} <= canon else \
        "impf" if "imperfective" in canon else "pf" if "perfective" in canon else ""
    partner = pick(forms, "perfective", avoid=("infinitive", "canonical")) if aspect == "impf" else \
        pick(forms, "imperfective", avoid=("infinitive", "canonical")) if aspect == "pf" else ""
    pres = [pick(forms, p, n, "present") for p, n in PERSONS]
    fut = [pick(forms, p, n, "future") for p, n in PERSONS]
    t = {"aspect": aspect, "partner": partner,
         "now": pres if any(pres) else fut, "now_is": "present" if any(pres) else "future",
         "past": [pick(forms, "past", "singular", g) for g in ("masculine", "feminine", "neuter")] + [pick(forms, "past", "plural", "masculine")],
         "imp": [pick(forms, "imperative", "singular"), pick(forms, "imperative", "plural")],
         "part": {"pres_act": pick(forms, "active", "participle", "present", avoid=("adverbial",)),
                  "past_act": pick(forms, "active", "participle", "past", avoid=("adverbial",)),
                  "pres_pass": pick(forms, "passive", "participle", "present"),
                  "past_pass": pick(forms, "passive", "participle", "past"),
                  "adv_pres": pick(forms, "adverbial", "participle", "present"),
                  "adv_past": pick(forms, "adverbial", "participle", "past")}}
    return t if any(t["now"]) or any(t["past"]) else None


def build(src: Path) -> dict:
    want = wanted()
    f = src / "kaikki" / "russian.jsonl"
    if not f.is_file():
        sys.exit(f"no {f}: download Wiktionary's Russian dictionary from kaikki.org first")
    seen, out = set(), {"noun": [], "adj": [], "verb": []}
    with f.open(encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            w, pos = row.get("word", ""), row.get("pos")
            if pos not in KEEP_POS or w not in want or (w, pos) in seen:
                continue
            senses = [s for s in row.get("senses", []) if s.get("glosses") and not s.get("form_of")
                      and "form-of" not in s.get("tags", [])]
            if not senses:
                continue
            forms = forms_by(row)
            stress = next((f for f, t in forms if "canonical" in t), "") or \
                next((f for f, t in forms if "infinitive" in t or ("nominative" in t and "singular" in t)), w)
            table = {"noun": noun, "adj": adjective, "verb": verb}[pos](row, forms)
            if not table:
                continue
            seen.add((w, pos))
            out[pos].append({"w": w, "s": stress, "en": norm(senses[0]["glosses"][-1]), **table})
    for k in out:
        out[k].sort(key=lambda e: e["w"])
    notes = json.loads((OUT.parent / "grammar_notes.json").read_text(encoding="utf-8"))
    return {"about": "Tables made by tools/russian_grammar.py from Wiktionary (kaikki.org); notes hand-kept in "
                     "app/data/russian/grammar_notes.json.",
            "source": {"name": "Wiktionary (via kaikki.org)", "licence": "CC BY-SA 4.0", "url": "https://kaikki.org/"},
            "cases": CASES, "nouns": out["noun"], "adjs": out["adj"], "verbs": out["verb"], "notes": notes}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="folder with kaikki/russian.jsonl")
    a = ap.parse_args(argv)
    g = build(Path(a.src))
    OUT.write_text(json.dumps(g, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(g['nouns'])} nouns, {len(g['adjs'])} adjectives, {len(g['verbs'])} verbs -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
