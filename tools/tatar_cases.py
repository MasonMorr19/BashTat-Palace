#!/usr/bin/env python3
"""Tatar noun cases for BashTat: one engine, Python here and explorer/cases.js in the browser.

Three steps, as on the user's Case Volvelle:
  1. harmony: the last vowel decides back (а о у ы я ю ё) or front (ә е и ө ү э);
     words ending in -ия/-ие/-ея take front endings (Германиягә, Венгриягә);
     loan=True (a recent Russian/European loan) takes BACK endings after a consonant
     whatever its vowels (университетта, принтерга), but front after -ль (Кремльгә);
     an explicit back=True/False wins (Arabic loans like табип lie about their vowel).
     Source for the loanword rules: Burbiel, Tatar Grammar (IBT 2018) §62-64, §119.
  2. the last sound: voiceless (п ф к т ш с ч щ х ц һ), nasal (м н ң) or other.
  3. the ending:
     gen -ның/-нең · acc -ны/-не · dat -га/-гә, -ка/-кә after voiceless
     loc -да/-дә, -та/-тә after voiceless · abl -дан/-дән, -тан/-тән after voiceless,
     -нан/-нән after a nasal.
Checked against the user's Super Guide tables and the Case Volvelle (tests/test_tatar_cases.py).
"""
from __future__ import annotations

BACK, FRONT = set("аоуыяюё"), set("әеиөүэ")
VOICELESS, NASAL = set("пфктшсчщхцһ"), set("мнң")
CASES = ["nom", "gen", "acc", "dat", "loc", "abl"]


def is_back(word: str, loan: bool = False) -> bool:
    w = word.lower()
    if w.endswith(("ия", "ие", "ея")) or w.endswith("ль"):
        return False
    if loan and w[-1] not in BACK | FRONT:
        return True
    for c in reversed(w):
        if c in BACK:
            return True
        if c in FRONT:
            return False
    return True


def sound(word: str) -> str:
    w = word.lower().rstrip("ьъ")
    c = w[-1]
    return "voiceless" if c in VOICELESS else "nasal" if c in NASAL else "voiced"


def ending(word: str, case: str, back: bool | None = None, loan: bool = False) -> str:
    b = is_back(word, loan) if back is None else back
    s = sound(word)
    h = (lambda x, y: x if b else y)
    return {
        "nom": "",
        "gen": h("ның", "нең"),
        "acc": h("ны", "не"),
        "dat": h("ка", "кә") if s == "voiceless" else h("га", "гә"),
        "loc": h("та", "тә") if s == "voiceless" else h("да", "дә"),
        "abl": h("нан", "нән") if s == "nasal" else h("тан", "тән") if s == "voiceless" else h("дан", "дән"),
    }[case]


def decline(word: str, case: str, back: bool | None = None, loan: bool = False) -> str:
    return word + ending(word, case, back, loan)
