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
  aux    optional: the indefinite-future 3sg from a source (the -рга infinitive
         of the worksheet or volvelle). Without it the rule below decides.

Indefinite future ("will", future tense I): Burbiel, Tatar Grammar (Institute for
Bible Translation, 2018) §968-969. Vowel stems -р; one-syllable stems in
з й к м н ң п с ч ш (and у) take -ар/-әр; longer consonant stems take -ыр/-ер;
one-syllable stems in л р т follow a word list (AR_LRT / YR_LRT); anything else
is marked "check". Negative: бармам, бармассың, бармас, бармабыз, бармассыз, бармаслар.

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
# Burbiel §968: one-syllable stems in л, р, т (no rule; the book's list of common verbs)
AR_LRT = set("ат бат бет бүл ват ит йот кит көл көт сат сүт тит тот шыт эт ят өт үл үт җит".split())
YR_LRT = set("ал бар бел бир бор бул ер кайт кал кер кил кор кыл кыр күр ор сал сул сыр сөр тор тул ур чал әйт өр үр".split())
AR_END = set("зйкмнңпсчшщв")  # в: яу-/сау- stems written яв-, Burbiel: -au, -qu change u into v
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


def u_final(stem: str) -> bool:
    """Stems ending in the vowel у/ү/ю (ку-, ю-, ту-) or the diphthong ау."""
    return stem[-1] in "уүю"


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
        elif u_final(stem):  # Burbiel §971: ю- -> юачак, ку- -> куачак, сау- -> савачак
            s, t = (stem[:-1] + "в" if stem.endswith(("ау", "әү")) else stem), h(b, "ачак", "әчәк")
            parts = [("stem", s), ("tense", t), ("pers", pers_c(b)[person])]
        elif vowel_final(vstem):  # укы- -> укыячак; йөр(е)- -> йөреячәк
            parts = [("stem", vstem), ("tense", h(b, "ячак", "ячәк")), ("pers", pers_c(b)[person])]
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
        else:
            s, t, check = will_stem(stem, vstem, b)
            parts = [("stem", s), ("tense", t), ("pers", pers_c(b)[person])]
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
        elif vowel_final(vstem):
            parts = [("stem", vstem), ("pers", h(b, "гыз", "гез"))]
        else:
            s, t = fuse(vstem, h(b, "ыгыз", "егез"))
            parts = [("stem", s), ("pers", t)]
    else:
        raise ValueError(f"unknown tense {tense!r}")
    if verb.get("pre"):
        parts = [("pre", verb["pre"])] + parts  # сатып ал-, ял ит-: the first word never changes
    parts = [(k, t) for k, t in parts if t]
    return {"form": "".join(t for _, t in parts), "parts": parts, "check": check}


def will_stem(stem: str, vstem: str, b: bool) -> tuple[str, str, bool]:
    """(stem piece, marker, check) for the indefinite future by Burbiel's rule."""
    one = syllables(stem) == 1
    last = stem[-1]
    if not vowel_final(stem) and vowel_final(vstem):  # йөр(е)- -> йөрер
        return vstem, "р", False
    if vowel_final(stem):
        if one and last == "и":  # ки- -> кияр
            return stem, "яр", False
        if one and last in "уүю" and len(stem) <= 2:  # ку- -> куар, ю- -> юар
            return stem, h(b, "ар", "әр"), False
        if one and stem.endswith(("ау", "әү")):  # сау- -> савар
            return stem[:-1] + "в", h(b, "ар", "әр"), False
        return stem, "р", False
    if one and (last in AR_END or stem in AR_LRT):
        return (*fuse(vstem, h(b, "ар", "әр")), False)
    if one and stem not in YR_LRT and last in "лрт":
        return (*fuse(vstem, h(b, "ыр", "ер")), True)  # not in the book's list: check
    if one and last not in "лрт":
        return (*fuse(vstem, h(b, "ыр", "ер")), True)
    return (*fuse(vstem, h(b, "ыр", "ер")), False)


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
