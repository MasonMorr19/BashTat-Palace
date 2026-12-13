#!/usr/bin/env python3
"""The ONE Tatar verb engine for BashTat (7 tenses x 6 persons, yes/no).

The browser copy is explorer/verbs.js. Both must give the same forms: the
answer table tests/fixtures/tatar_verbs.json is checked against both
(tests/test_tatar_verbs.py; the JS side runs under node).

Why a new engine: the older ones disagree (Verb Lab vlConj / grammar_rules.py,
memory_wheel.py, grammar_engine.py). The main gaps they had:
  * one stem only: табу has тап- before consonants but таб- before vowels
    (тапты, тапса, but таба, табачак, табар, табыгыз);
  * й-stems need spelling fusion: куй + ачак -> куячак, сөй + әчәк -> сөячәк;
  * negative "will" (indefinite future) is бармам / бармабыз in 1st person,
    not бармасмын / бармасбыз.

A verb is {stem, vstem, pres, back}:
  stem   used before consonant-initial endings (тап)
  vstem  used before vowel-initial endings (таб); equals stem for most verbs
  pres   present 3rd person (таба, укый, эшли)
  back   True for back-vowel harmony (-а, -ы, -лар), False for front (-ә, -е, -ләр)
  aux    optional: the indefinite-future 3sg when it is not the regular one
         (e.g. язар, not языр). Without it, a one-syllable consonant stem is
         marked "check" for that tense, because some take -ар/-әр.

Run it to print a chart:  python tools/tatar_verbs.py табу
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERBS = ROOT / "app" / "data" / "tatar" / "verbs.json"

VOWELS = set("аәоөуүыиеэяюё")
VOICELESS = set("пфктшсчщхцһ")
TENSES = [
    ("pres", "Present", "Хәзерге заман"),
    ("dpast", "Definite past", "Билгеле үткән заман"),
    ("ipast", "Indefinite past", "Билгесез үткән заман"),
    ("catfut", "Definite future", "Билгеле киләчәк заман"),
    ("auxfut", "Indefinite future (will, may)", "Билгесез киләчәк заман"),
    ("cond", "Conditional (if)", "Шарт фигыль"),
    ("imp", "Imperative (command)", "Боерык фигыль"),
]
PERSONS = [("Мин", "I"), ("Син", "you"), ("Ул", "he/she"),
           ("Без", "we"), ("Сез", "you all"), ("Алар", "they")]
FUSE = {"йа": "я", "йә": "я", "йу": "ю", "йү": "ю", "йы": "е", "йе": "е"}


def h(back: bool, b: str, f: str) -> str:
    return b if back else f


def fuse(left: str, right: str) -> tuple[str, str]:
    """Spelling: й + vowel is one letter (куй+а -> куя). Returns the two pieces as written."""
    if left.endswith("й") and right and ("й" + right[0]) in FUSE:
        return left[:-1], FUSE["й" + right[0]] + right[1:]
    return left, right


def vowel_final(stem: str) -> bool:
    return stem[-1] in VOWELS


def voiceless(stem: str) -> bool:
    return stem[-1] in VOICELESS


def syllables(stem: str) -> int:
    return sum(c in VOWELS for c in stem)


def pers_a(back):  # present, future, ipast-like: мын/сың/-/быз/сыз/лар
    return ["м", h(back, "сың", "сең"), "", h(back, "быз", "без"), h(back, "сыз", "сез"), h(back, "лар", "ләр")]


def pers_b(back):  # past, conditional: м/ң/-/к/гыз/лар
    return ["м", "ң", "", "к", h(back, "гыз", "гез"), h(back, "лар", "ләр")]


def pers_c(back):  # after a consonant tense marker: мын/сың/-/быз/сыз/лар
    return [h(back, "мын", "мен"), h(back, "сың", "сең"), "", h(back, "быз", "без"), h(back, "сыз", "сез"), h(back, "лар", "ләр")]


def form(verb: dict, tense: str, person: int, negative: bool = False) -> dict:
    """{'form': str, 'parts': [(kind, text)], 'check': bool}. kind: pre stem neg tense pers."""
    b, stem, vstem = verb["back"], verb["stem"], verb.get("vstem") or verb["stem"]
    check = False
    if tense == "pres":
        if negative:
            parts = [("stem", stem), ("neg", h(b, "мый", "ми")), ("pers", pers_a(b)[person])]
        else:
            parts = [("stem", verb["pres"]), ("pers", pers_a(b)[person])]
    elif tense == "dpast":
        t = h(b, "ты", "те") if voiceless(stem) else h(b, "ды", "де")
        neg = [("neg", h(b, "ма", "мә"))] if negative else []
        if negative:
            t = h(b, "ды", "де")
        parts = [("stem", stem)] + neg + [("tense", t), ("pers", pers_b(b)[person])]
    elif tense == "ipast":
        p = pers_c(b)
        p[5] = h(b, "нар", "нәр")
        if negative:
            parts = [("stem", stem), ("neg", h(b, "ма", "мә")), ("tense", h(b, "ган", "гән")), ("pers", p[person])]
        else:
            t = h(b, "кан", "кән") if voiceless(stem) else h(b, "ган", "гән")
            parts = [("stem", stem), ("tense", t), ("pers", p[person])]
    elif tense == "catfut":
        if negative:
            parts = [("stem", stem), ("neg", h(b, "ма", "мә")), ("tense", h(b, "ячак", "ячәк")), ("pers", pers_c(b)[person])]
        elif vowel_final(stem):
            parts = [("stem", stem), ("tense", h(b, "ячак", "ячәк")), ("pers", pers_c(b)[person])]
        else:
            s, t = fuse(vstem, h(b, "ачак", "әчәк"))
            parts = [("stem", s), ("tense", t), ("pers", pers_c(b)[person])]
    elif tense == "auxfut":
        if negative:
            # Мин бармам, Син бармассың, Ул бармас, Без бармабыз, Сез бармассыз, Алар бармаслар
            n = h(b, "ма", "мә")
            if person == 0:
                parts = [("stem", stem), ("neg", n), ("pers", "м")]
            elif person == 3:
                parts = [("stem", stem), ("neg", n), ("pers", h(b, "быз", "без"))]
            else:
                parts = [("stem", stem), ("neg", n), ("tense", "с"), ("pers", pers_a(b)[person])]
        elif verb.get("aux"):
            base = verb["aux"]  # e.g. язар: stem part + marker
            s = base[:len(vstem)] if base.startswith(vstem) else base[:-2]
            parts = [("stem", s), ("tense", base[len(s):]), ("pers", pers_c(b)[person])]
        elif vowel_final(stem):
            parts = [("stem", stem), ("tense", "р"), ("pers", pers_c(b)[person])]
        else:
            s, t = fuse(vstem, h(b, "ыр", "ер"))
            parts = [("stem", s), ("tense", t), ("pers", pers_c(b)[person])]
            check = syllables(stem) == 1
    elif tense == "cond":
        neg = [("neg", h(b, "ма", "мә"))] if negative else []
        parts = [("stem", stem)] + neg + [("tense", h(b, "са", "сә")), ("pers", pers_b(b)[person])]
    elif tense == "imp":
        plural = person >= 3
        if person not in (1, 4):
            return {"form": "", "parts": [], "check": False}  # commands are to "you" only here
        if negative:
            parts = [("stem", stem), ("neg", h(b, "ма", "мә"))] + ([("pers", h(b, "гыз", "гез"))] if plural else [])
        elif not plural:
            parts = [("stem", stem)]
        elif vowel_final(stem):
            parts = [("stem", stem), ("pers", h(b, "гыз", "гез"))]
        else:
            s, t = fuse(vstem, h(b, "ыгыз", "егез"))
            parts = [("stem", s), ("pers", t)]
    else:
        raise ValueError(f"unknown tense {tense!r}")
    if verb.get("pre"):
        parts = [("pre", verb["pre"])] + parts  # сатып ал-, ял ит-: the first word never changes
    parts = [(k, t) for k, t in parts if t]
    return {"form": "".join(t for _, t in parts), "parts": parts, "check": check}


def chart(verb: dict, negative: bool = False) -> dict:
    return {t: [form(verb, t, p, negative)["form"] for p in range(6)] for t, _, _ in TENSES}


def load(path: Path = VERBS) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))["verbs"]


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    verbs = load()
    want = argv[0] if argv else "бару"
    v = next((x for x in verbs if want in (x["inf"], x["stem"])), None)
    if not v:
        sys.exit(f"{want}: not in {VERBS.relative_to(ROOT)}")
    print(f"{v['inf']} ({v['en']})  stem {v['stem']}  vstem {v.get('vstem') or v['stem']}  pres {v['pres']}")
    for neg in (False, True):
        print("\nNEGATIVE" if neg else "")
        for t, name, _ in TENSES:
            print(f"  {name:32} " + "  ".join(form(v, t, p, neg)["form"] or "-" for p in range(6)))


if __name__ == "__main__":
    main()
