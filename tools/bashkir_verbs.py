"""Bashkort verb sheet: seven tenses, + and −, six persons, for the Bashkir twins of the Tatar Verb Lab.

Forms come from Apertium's Bashkir grammar (github.com/apertium/apertium-bak, GPL-3; we keep only
the forms it makes, not its code), so the sheet is as detailed as the Tatar one without hand typing.
One concrete example, барыу "to go": барам (I go), барҙым (I went), барғанмын (I have gone),
барасаҡмын (I will go), барырмын (I may go), барһам (if I go), бар! (go!); negatives бармайым... are
made the same way. Where the grammar knows two forms (барам / барамын) the sheet shows the first.
Which verbs: every Tatar Verb Lab verb whose Bashkir twin is in app/data/net/twins.json (the Apertium
Tatar-Bashkir list), its category and English carried over, plus the verbs in the Bashkir palace.
Compounds (ашап алыу "grab a bite") bend only their last verb, like the Tatar sheet.
The cells are machine-made: trust your ear and your teacher first, and correct a cell in
app/data/bashkir/verb_fixes.json ({"барыу|pres|0|+": "барам"}), which wins over the generator.

Setup (once, Linux, ~1 minute): apt-get install hfst; git clone https://github.com/apertium/apertium-bak;
in it: hfst-lexc apertium-bak.bak.lexc -o lex.hfst; hfst-twolc -R apertium-bak.bak.twol -o twol.hfst;
hfst-compose-intersect -1 lex.hfst -2 twol.hfst -o gen.hfst; hfst-fst2fst -O -i gen.hfst -o gen.hfstol

    python tools/bashkir_verbs.py --gen /path/to/gen.hfstol     # writes app/data/bashkir/verbs.json
    python tools/bashkir_verbs.py --check                       # fails if the file is malformed
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "data" / "bashkir" / "verbs.json"
FIXES = ROOT / "app" / "data" / "bashkir" / "verb_fixes.json"
PERSONS = [("мин", "<p1><sg>"), ("һин", "<p2><sg>"), ("ул", "<p3><sg>"), ("беҙ", "<p1><pl>"), ("һеҙ", "<p2><pl>"), ("улар", "<p3><pl>")]
# key, English, Bashkir name, ending, Apertium tag (imperative: "let me / you / let him" rows)
TENSES = [
    ("pres", "Present", "Хәҙерге заман", "-а/-ә/-й", "<pres>"),
    ("dpast", "Past", "Билдәле үткән заман", "-ды/-де", "<ifi>"),
    ("ipast", "Past (heard)", "Билдәһеҙ үткән заман", "-ған/-гән", "<past>"),
    ("catfut", "Future", "Билдәле киләсәк заман", "-асаҡ/-әсәк", "<fut2>"),
    ("auxfut", "Will / may", "Билдәһеҙ киләсәк заман", "-ыр/-ер", "<fut>"),
    ("cond", "If", "Шарт һөйкәлеше", "-һа/-һә", "<gna_cond>"),
    ("imp", "Command", "Бойороҡ һөйкәлеше", "—", "<imp>"),
]
VOWELS = "аәоөуүыеиэяюё"
SKIP = {"нисегеү"}  # twin-list slips: a Tatar word that is not a Bashkir verb (нисек = how)
BACK = set("аоуы")


def lookup(gen, tags):
    """{analysis: first surface form} for a list of analyses, in one hfst-lookup run."""
    out = subprocess.run(["hfst-lookup", "-q", str(gen)], input="\n".join(tags) + "\n", capture_output=True,
                         text=True, check=True).stdout
    got = {}
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and not parts[1].endswith("+?") and parts[0] not in got:
            got[parts[0]] = parts[1]
    return got


def back(stem):
    for ch in reversed(stem):
        if ch in VOWELS:
            return ch in BACK
    return True


TO_FRONT = str.maketrans("аыҡғ", "әекг")
TO_BACK = str.maketrans("әекг", "аыҡғ")


def first_person(form, is_back):
    """Present "I" forms: the generator writes эшләйм, бармайм; Bashkir texts write эшләйем, бармайым
    (our sentences: белмәйем 8 to белмәйм 1, эшләйем 5 to 1), so a vowel goes back in before м."""
    if form.endswith("йм"):
        return form[:-1] + ("ым" if is_back else "ем")
    return form


def corpus_words():
    """Every word in the Bashkir example sentences: a verb no sentence uses and no dictionary lists is left out."""
    ex = json.loads((ROOT / "app" / "data" / "bashkir" / "examples.json").read_text(encoding="utf-8"))
    words = set(re.findall(r"[а-яёәөүғҡңҙҫһ]+", " ".join(x["t"] for x in ex.get("sentences", [])).lower()))
    lex = json.loads((ROOT / "app" / "data" / "bashkir" / "lexicon.json").read_text(encoding="utf-8"))
    return words, {e["w"] for e in lex.get("entries", [])}


def harmonize(form, stem, is_back):
    """Apertium's generator sometimes keeps back endings on front verbs (килмәйәсаҡмын, киләйеҡ).
    Bashkir endings follow the stem's vowels, so the ending after the stem is put right:
    килмәйәсәкмен, киләйек. The stem itself is left as it is."""
    if not form.startswith(stem):
        return form
    end = form[len(stem):]
    return stem + end.translate(TO_BACK if is_back else TO_FRONT)


def tag_for(tense, person, neg):
    t = tense[4]
    if t == "<imp>" and person[1] in ("<p1><sg>", "<p3><sg>", "<p1><pl>", "<p3><pl>"):
        t = "<opt>"  # барайым, барһын, барайыҡ, барһындар
    return ("<neg>" if neg else "") + t + person[1]


def candidates():
    tv = json.loads((ROOT / "app" / "data" / "tatar" / "verbs.json").read_text(encoding="utf-8"))["verbs"]
    twins = json.loads((ROOT / "app" / "data" / "net" / "twins.json").read_text(encoding="utf-8"))["pairs"]
    tw = {}
    for t, b, pos in twins:
        if pos == "v":
            tw.setdefault(t, b)
    out, seen = [], set()
    for v in tv:
        stem = tw.get(v["stem"])
        if not stem:
            continue
        pre = ""
        if v.get("pre"):
            words = v["pre"].split()
            # the frozen part is a converb (ашап, килеп): its Tatar stem's twin + the same ending
            ok = []
            for w in words:
                m = re.match(r"^(.*?)(ып|еп|п)$", w)
                twin = m and tw.get(m.group(1))
                if not twin:
                    break
                ok.append((twin, w))
            if len(ok) != len(words):
                continue
            pre = ok  # converted to forms by the generator later
        key = (str(pre), stem)
        if key in seen:
            continue
        seen.add(key)
        out.append({"stem": stem, "pre": pre, "en": v.get("en", ""), "cat": "Compound" if pre else (v.get("cat") or "Other"),
                    "tatar": v["inf"]})
    return out


def build(gen):
    fixes = json.loads(FIXES.read_text(encoding="utf-8")) if FIXES.is_file() else {}
    verbs = []
    cands = candidates()
    want = []
    for c in cands:
        for vt in ("<v><iv>", "<v><tv>"):
            want.append(c["stem"] + vt + "<ger><nom>")
            for t in TENSES:
                for p in PERSONS:
                    for n in (False, True):
                        want.append(c["stem"] + vt + tag_for(t, p, n))
        for twin, _w in (c["pre"] or []):
            for vt in ("<v><iv>", "<v><tv>"):
                want.append(twin + vt + "<gna_perf>")
    got = lookup(gen, want)
    words, lexicon = corpus_words()
    for c in cands:
        vt = "<v><iv>" if c["stem"] + "<v><iv><pres><p3><sg>" in got else "<v><tv>"
        inf = got.get(c["stem"] + vt + "<ger><nom>")
        if not inf or inf in SKIP:
            continue
        pre = ""
        if c["pre"]:
            bits = [got.get(t + "<v><iv><gna_perf>") or got.get(t + "<v><tv><gna_perf>") for t, _w in c["pre"]]
            if not all(bits):
                continue
            pre = " ".join(bits) + " "
        tenses, full = [], True
        for t in TENSES:
            rows = []
            for i, p in enumerate(PERSONS):
                cell = []
                for n in (False, True):
                    f = got.get(c["stem"] + vt + tag_for(t, p, n))
                    f = f and harmonize(f, c["stem"], back(c["stem"]))
                    if f and t[0] == "pres" and i == 0:
                        f = first_person(f, back(c["stem"]))
                    f = fixes.get(f"{pre}{inf}|{t[0]}|{i}|{'-' if n else '+'}", f)
                    if not f:
                        full = False
                    cell.append(pre + f if f else "…")
                rows.append([p[0], cell[0], cell[1]])
            tenses.append({"key": t[0], "en": t[1], "tr": t[2], "native": t[2], "suffix": t[3], "rows": rows})
        if not full:
            continue
        seen_in_text = any(f.split()[-1] in words for t in tenses for r in t["rows"] for f in r[1:])
        if not pre and inf not in lexicon and not seen_in_text:
            continue  # the twin list guessed a stem no Bashkir source shows (e.g. курыгыу for ҡурҡыу)
        verbs.append({"infinitive": pre + inf, "english": "to " + c["en"] if c["en"] and not c["en"].startswith("to ") else c["en"],
                      "station": c["cat"], "cat": c["cat"], "back": back(c["stem"]), "pre": pre.strip(), "tatar": c["tatar"],
                      "tenses": tenses})
    verbs.sort(key=lambda v: (v["pre"] != "", v["infinitive"]))
    return {"about": "Made by tools/bashkir_verbs.py with Apertium's Bashkir grammar (apertium-bak). Machine-made forms: "
                     "correct a cell in app/data/bashkir/verb_fixes.json, then run it again.",
            "source": {"name": "Apertium Bashkir (apertium-bak)", "url": "https://github.com/apertium/apertium-bak", "licence": "GPL-3.0 (forms generated)"},
            "filled": sum(len(t["rows"]) * 2 for v in verbs for t in v["tenses"]), "verbs": verbs}


def check():
    d = json.loads(OUT.read_text(encoding="utf-8"))
    assert d["verbs"], "no verbs"
    for v in d["verbs"]:
        assert [t["key"] for t in v["tenses"]] == [t[0] for t in TENSES], v["infinitive"]
        assert all(len(t["rows"]) == 6 for t in v["tenses"]), v["infinitive"]
    bar = [v for v in d["verbs"] if v["infinitive"] == "барыу"]
    if bar:  # one known table, checked against a Bashkir grammar (барам, барҙым, барған, барасаҡ, барыр, барһа, бар)
        t = {x["key"]: x["rows"] for x in bar[0]["tenses"]}
        assert [t[k][0][1] for k in ("pres", "dpast", "ipast", "catfut", "auxfut", "cond")] == \
            ["барам", "барҙым", "барғанмын", "барасаҡмын", "барырмын", "барһам"], t
        assert t["imp"][1][1] == "бар" and t["imp"][1][2] == "барма"
    print(f"Bashkir verb sheet OK: {len(d['verbs'])} verbs, {d['filled']} forms")


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        gen = Path(sys.argv[sys.argv.index("--gen") + 1]) if "--gen" in sys.argv else Path.home() / ".cache" / "apertium-bak" / "gen.hfstol"
        OUT.write_text(json.dumps(build(gen), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        check()
