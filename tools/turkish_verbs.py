"""Turkish verb engine: fills the Türkiye Vault verb sheets (verbs/<verb> (fiil).md).

Plain rules, one concrete example each (gelmek "to come", anlamak "to understand"):
  * stem = infinitive minus -mek/-mak: gel, anla. A compound (inşa etmek) bends its last word.
  * vowel harmony, from the stem's LAST vowel:
      2-way e/a:          e i ö ü -> e    a ı o u -> a          gel-ecek, anla-yacak
      4-way i/ı/u/ü:      e i -> i   a ı -> ı   o u -> u   ö ü -> ü    gel-di, anla-dı, oku-du, gör-dü
  * d -> t after a voiceless consonant (ç f h k p s ş t): yap-tı, but gel-di.
  * git- and et- soften t -> d before a vowel: gid-iyor, ed-ecek (kaybedecek, inşa edecek).
  * a vowel-final stem takes a buffer y before a vowel: anla-yacak; -iyor eats a final a/e: anl-ıyor.
  * yemek/demek: e -> i before y: yiyor, yiyecek, yiyelim (but yer, yesin).
  * aorist (Geniş zaman): vowel stem + r (okur); one-syllable stem + ar/er (yapar, gider), except
    al bil bul dur gel gör kal ol öl san var ver vur + ır/ir/ur/ür; longer stems + ır/ir/ur/ür
    (konuşur); et-compounds say eder. Negative: -mem, -mezsin, -mez, -meyiz, -mezsiniz, -mezler.
  * future -ecek/-acak: k -> ğ before a vowel ending: geleceğim, but geleceksin.
  * command row "ben" is the wish form (geleyim, "let me come").

Counterexamples hunted (tests/test_turkish_verbs.py): yemek (yiyor), gitmek (gidiyor, gitti, gider),
söylemek (söylüyor), uyumak (uyuyor), kaybetmek (kaybeder), almak (alır, not alar).
The forms are made by rule and marked engine-made: correct any cell by ear in Obsidian.

    python tools/turkish_verbs.py gelmek        # print one verb's seven tables
    python tools/turkish_verbs.py --fill        # write every "…" cell in the vault sheets (your cells stay)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

VOWELS = "aeıioöuü"
FRONT = "eiöü"
VOICELESS = "çfhkpsşt"
AORIST_IR = {"al", "bil", "bul", "dur", "gel", "gör", "kal", "ol", "öl", "san", "var", "ver", "vur"}
SOFT = {"git", "et"}
PERSONS = ["ben", "sen", "o", "biz", "siz", "onlar"]


def last_vowel(s: str) -> str:
    for c in reversed(s):
        if c in VOWELS:
            return c
    return "e"


def two(s: str) -> str:
    return "e" if last_vowel(s) in FRONT else "a"


def four(s: str) -> str:
    return {"e": "i", "i": "i", "a": "ı", "ı": "ı", "o": "u", "u": "u", "ö": "ü", "ü": "ü"}[last_vowel(s)]


def h(s: str, template: str) -> str:
    """Add a suffix written with E (2-way), I (4-way), D (d/t) and Y (buffer after a vowel)."""
    for ch in template:
        if ch == "E":
            s += two(s)
        elif ch == "I":
            s += four(s)
        elif ch == "D":
            s += "t" if s[-1] in VOICELESS else "d"
        elif ch == "Y":
            if s[-1] in VOWELS:
                s += "y"
        else:
            s += ch
    return s


def split(inf: str) -> tuple[str, str]:
    """'inşa etmek' -> ('inşa ', 'et'); 'gelmek' -> ('', 'gel')."""
    inf = inf.strip().lower()
    assert inf.endswith(("mek", "mak")), f"not an infinitive: {inf}"
    pre, _, word = inf.rpartition(" ")
    return (pre + " " if pre else ""), word[:-3]


def is_soft(root: str) -> bool:
    return root in SOFT or (root.endswith("et") and len(root) > 2 and root != "yet")


def soft_stem(root: str) -> str:
    return root[:-1] + "d" if is_soft(root) else root


def y_raise(root: str) -> str:
    """ye/de before a y-suffix: yi, di."""
    return root[:-1] + "i" if root in {"ye", "de"} else root


def present(root: str, neg: bool) -> list[str]:
    if neg:
        base = h(root, "m") + four(root) + "yor"
    elif root in {"ye", "de"}:
        base = root[0] + "iyor"
    elif root[-1] in "ae":
        cut = root[:-1]
        base = cut + four(cut) + "yor"
    elif root[-1] in VOWELS:
        base = root + "yor"
    else:
        s = soft_stem(root)
        base = s + four(root) + "yor"
    return [base + e for e in ("um", "sun", "", "uz", "sunuz", "lar")]


def past(root: str, neg: bool) -> list[str]:
    s = h(root, "mE") if neg else root
    d = h(s, "DI")
    return [d + "m", d + "n", d, d + "k", h(d, "nIz"), h(d, "lEr")]


def heard(root: str, neg: bool) -> list[str]:
    s = h(root, "mE") if neg else root
    m = h(s, "mIş")
    return [h(m, "Im"), h(m, "sIn"), m, h(m, "Iz"), h(m, "sInIz"), h(m, "lEr")]


def future(root: str, neg: bool) -> list[str]:
    if neg:
        s = h(root, "mE") + "y"
    elif root in {"ye", "de"}:
        s = y_raise(root) + "y"
    elif root[-1] in VOWELS:
        s = root + "y"
    else:
        s = soft_stem(root)
    f = s + ("ecek" if two(root if not neg else h(root, "mE")) == "e" else "acak")
    soft = f[:-1] + "ğ"
    return [h(soft, "Im"), h(f, "sIn"), f, h(soft, "Iz"), h(f, "sInIz"), h(f, "lEr")]


def aorist(root: str, neg: bool) -> list[str]:
    if neg:
        m = h(root, "mE")
        z = m + "z"
        return [m + "m", h(z, "sIn"), z, h(m, "yIz"), h(z, "sInIz"), h(z, "lEr")]
    if root[-1] in VOWELS:
        a = root + "r"
    elif is_soft(root):
        a = soft_stem(root) + "er"                       # gider, eder, kaybeder
    elif root in AORIST_IR or sum(c in VOWELS for c in root) > 1:
        a = root + four(root) + "r"
    else:
        a = root + two(root) + "r"
    return [h(a, "Im"), h(a, "sIn"), a, h(a, "Iz"), h(a, "sInIz"), h(a, "lEr")]


def cond(root: str, neg: bool) -> list[str]:
    s = h(root, "mE") if neg else root
    c = h(s, "sE")
    return [c + "m", c + "n", c, c + "k", h(c, "nIz"), h(c, "lEr")]


def command(root: str, neg: bool) -> list[str]:
    if neg:
        m = h(root, "mE")
        return [m + "y" + two(m) + "y" + four(m + "y" + two(m)) + "m", m, h(m, "sIn"),
                m + "y" + two(m) + "l" + four(m + "y" + two(m)) + "m", h(m, "yIn"), h(h(m, "sIn"), "lEr")]
    if root[-1] in VOWELS:
        v = y_raise(root) + "y"
    else:
        v = soft_stem(root)
    e = two(root)
    i4 = four(root)
    wish = v + e + "y" + four(v + e) + "m"
    lets = v + e + "l" + four(v + e) + "m"
    return [wish, root, h(root, "sIn"), lets, v + i4 + "n", h(h(root, "sIn"), "lEr")]


TENSE_FUNCS = {"present": present, "past": past, "heard": heard, "future": future,
               "aorist": aorist, "if": cond, "command": command}


def conjugate(inf: str) -> dict[str, list[list[str]]]:
    """{tense: [[person, yes, no], ...]} for one infinitive."""
    pre, root = split(inf)
    out = {}
    for key, fn in TENSE_FUNCS.items():
        yes, no = fn(root, False), fn(root, True)
        out[key] = [[p, pre + y, pre + n] for p, y, n in zip(PERSONS, yes, no)]
    return out


# ---------------------------------------------------------------- vault sheets
ROOT = Path(__file__).resolve().parents[1]
VERBS = ROOT / "palaces" / "turkish" / "Türkiye Vault" / "verbs"
EMPTY = "…"


def fill_sheet(text: str, inf: str) -> tuple[str, int]:
    """Write engine forms into every "…" cell; cells you typed stay. Returns (text, cells filled)."""
    sys.path.insert(0, str(ROOT / "tools"))
    from turkish_vault import TENSES, MINE
    heads = {f"## {tr} · {en} ({suf})": key for key, tr, en, suf in TENSES}
    forms = conjugate(inf)
    body, sep, mine = text.partition(MINE)
    out, cur, n = [], None, 0
    for line in body.split("\n"):
        if line.startswith("## "):
            cur = heads.get(line.strip())
        elif cur and line.startswith("|") and not line.startswith("|---") and "+ yes" not in line:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            row = next((r for r in forms[cur] if r[0] == cells[0]), None)
            if row:
                for i in (1, 2):
                    if cells[i] == EMPTY:
                        cells[i] = row[i]
                        n += 1
                line = "| " + " | ".join(cells) + " |"
        out.append(line)
    return "\n".join(out) + sep + mine, n


def fill_all() -> int:
    total = 0
    for f in sorted(VERBS.glob("* (fiil).md")):
        text = f.read_text(encoding="utf-8")
        m = re.search(r'^infinitive:\s*"?([^"\n]+)"?', text, re.M)
        new, n = fill_sheet(text, m.group(1))
        if n:
            f.write_text(new, encoding="utf-8")
            total += n
    return total


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--fill"]:
        print(f"filled {fill_all():,} cells in {VERBS}")
        return
    for inf in argv:
        for key, rows in conjugate(inf).items():
            print(f"{key}: " + " · ".join(f"{p} {y} / {n}" for p, y, n in rows))


if __name__ == "__main__":
    main()
