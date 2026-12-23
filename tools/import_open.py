"""Bring OPEN dictionary entries and example sentences into BashTat (Bashkir, Tatar, Turkish and Russian).

Runs on the laptop (huggingface.co, tatoeba.org and kaikki.org are reachable there, not from
the cloud). Download the sources into one folder OUTSIDE the repo, then:

    python tools/import_open.py --src ..\\open_data          # writes app/data/<palace>/lexicon.json, examples.json
    python tools/import_open.py --src ..\\open_data --check  # fails if the files would change
    python tools/import_open.py --src ..\\open_data --only russian   # one palace; the others stay as they are

Only sources whose licence allows a public repo are read; each entry keeps its source and
licence so the app can credit it:

  open_data/smol/en_ba.jsonl         Google SMOL / GATITOS, English -> Bashkir lexicon (CC BY 4.0)
  open_data/kaikki/bashkir.jsonl     Wiktionary via kaikki.org, Bashkir words  (CC BY-SA 4.0)
  open_data/kaikki/tatar.jsonl       Wiktionary via kaikki.org, Tatar words    (CC BY-SA 4.0)
  open_data/kaikki/turkish.jsonl     Wiktionary via kaikki.org, Turkish words  (CC BY-SA 4.0)
  open_data/kaikki/russian.jsonl     Wiktionary via kaikki.org, Russian words  (CC BY-SA 4.0, ~950 MB): headwords
                                     with stress, aspect partner, gender and genitive, and Wiktionary's own
                                     usage examples with English (they become Russian example sentences)
  open_data/tatoeba/bak_sentences.tsv, tat_sentences.tsv, tur_sentences.tsv, eng_sentences.tsv, links.csv
                                     Tatoeba sentences + English translations  (CC BY 2.0 FR)
  open_data/tatoeba/rus_sentences.tsv, rus-eng_links.tsv
                                     the same for Russian, with its own (smaller) links file
  open_data/flores/{dev,devtest}/{bak_Cyrl,tat_Cyrl,tur_Latn,eng_Latn}.jsonl
                                     FLORES+ (gated: accept its terms on Hugging Face first):
                                     the same sentence in Bashkir, Tatar, Turkish and English (CC BY-SA 4.0)

A missing file is skipped with a note, so the import can grow source by source. Copyrighted
corpora (the Leipzig news collection, books, dictionaries) are NEVER read here: they stay on
the laptop, and at most give word counts (tools are separate).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "app" / "data"
PALACES = {"bashkir": ("bak", "ba", "bashkir.jsonl"), "tatar": ("tat", "tt", "tatar.jsonl"),
           "turkish": ("tur", "tr", "turkish.jsonl"), "russian": ("rus", "ru", "russian.jsonl")}
LANG = {"bashkir": "Bashkir", "tatar": "Tatar", "turkish": "Turkish", "russian": "Russian"}
RUSSIAN_CAP = 9000         # and ~1M Russian lines: palace words first
TURKISH_CAP = 12000        # Tatoeba has ~700k Turkish lines: keep the short ones with palace words first
CYR = re.compile(r"[А-Яа-яЁёӘәӨөҮүҖҗҢңҺһҘҙҪҫҠҡҒғ]")
LATIN = re.compile(r"[A-Za-z]")
TURK = re.compile(r"[A-Za-zÇçĞğİıÖöŞşÜü]")


def script_ok(t: str, palace: str = "") -> bool:
    """Turkish is written in Latin letters, Bashkir and Tatar in Cyrillic: never mixed."""
    if palace == "turkish":
        return bool(TURK.search(t)) and not CYR.search(t)
    return bool(CYR.search(t)) and not LATIN.search(t)
MAX_EXAMPLE = 120          # characters: learning sentences, not paragraphs

SOURCES = {
    "smol": {"name": "Google SMOL / GATITOS", "licence": "CC BY 4.0",
             "url": "https://huggingface.co/datasets/google/smol"},
    "wiktionary": {"name": "Wiktionary (via kaikki.org)", "licence": "CC BY-SA 4.0",
                   "url": "https://kaikki.org/"},
    "tatoeba": {"name": "Tatoeba", "licence": "CC BY 2.0 FR",
                "url": "https://tatoeba.org/"},
    "flores": {"name": "FLORES+ (Open Language Data Initiative)", "licence": "CC BY-SA 4.0",
               "url": "https://huggingface.co/datasets/openlanguagedata/flores_plus"},
}
FLORES = {"bashkir": "bak_Cyrl", "tatar": "tat_Cyrl", "turkish": "tur_Latn", "russian": "rus_Cyrl"}
TWIN_OF = {"bashkir": "tatar", "tatar": "bashkir", "turkish": "tatar", "russian": "tatar"}
MAX_FLORES = 220           # FLORES lines are longer (encyclopedia and news style)
# Peace first: FLORES+ holds news lines about killings, bombs and war. The palace keeps
# the calm ones; a line whose English matches this list is left out.
GRIM = re.compile(r"\b(kill\w*|murder\w*|blood|bloody|bloodshed|blood-stained|bomb\w*|shoot\w*|shot|guns?|gunm[ae]n|gunfire|gunshots?|weapon\w*|"
                  r"explod(?:e|ed|es|ing)|explosions?|explosives?|terror\w*|attack\w*|war|wars|warfare|massacre\w*|dead|death\w*|"
                  r"died|dies|corpse\w*|body of|injur\w*|wound\w*|victim\w*|rape\w*|suicide\w*|"
                  r"assault\w*|stab|stabb\w*|hostage\w*|militant\w*|insurgen\w*|troops?|soldier\w*|"
                  r"riot\w*|executed|execution\w*|torture\w*|genocide|casualt\w*|fatal\w*)\b", re.I)


def calm(en: str) -> bool:
    return not GRIM.search(en)


RULES = {k: set(v) for k, v in json.loads((Path(__file__).resolve().parent / "example_rules.json").read_text(encoding="utf-8")).items()
         if k != "about"}


def md5(t: str) -> str:
    return hashlib.md5(t.encode("utf-8")).hexdigest()


def keep_line(text: str, en: str) -> bool:
    """False for a Tatoeba or Wiktionary line that example_rules.json skips."""
    plain = unicodedata.normalize("NFC", unicodedata.normalize("NFD", f"{text} {en}").replace("\u0301", "")).lower()
    return md5(norm(text)) not in RULES["lines"] and not any(md5(w) in RULES["words"] for w in re.findall(r"[^\W\d_]+", plain))


def keep_entry(r: dict) -> bool:
    return md5(r["w"] + "|" + r["en"]) not in RULES["entries"]


def norm(t: str) -> str:
    return " ".join(unicodedata.normalize("NFC", str(t)).split())


def read_jsonl(path: Path, skip=None):
    """Rows of a .jsonl file; skip(line) may drop a line before the slower JSON reading."""
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not (skip and skip(line)):
                yield json.loads(line)


def smol_lexicon(src: Path) -> list[dict]:
    """GATITOS: {"src": English, "trgs": [Bashkir, ...], "sl": "en", "tl": "ba"}."""
    f = src / "smol" / "en_ba.jsonl"
    if not f.is_file():
        print(f"  (no {f}: SMOL skipped)")
        return []
    out = []
    for row in read_jsonl(f):
        assert row.get("tl") == "ba", f"{f} is not English->Bashkir: {row}"
        en = norm(row["src"])
        for w in row.get("trgs", []):
            w = norm(w)
            if w and CYR.search(w) and not LATIN.search(w):
                out.append({"w": w, "en": en, "pos": "", "src": "smol"})
    return out


def kaikki_lexicon(src: Path, fname: str, lang: str, palace: str = "") -> list[dict]:
    """kaikki.org lines: {"word", "pos", "lang", "senses": [{"glosses": [...]}, ...]}."""
    f = src / "kaikki" / fname
    if not f.is_file():
        print(f"  (no {f}: Wiktionary skipped)")
        return []
    out = []
    for row in read_jsonl(f):
        if row.get("lang") and row["lang"] != lang:
            continue
        w = norm(row.get("word", ""))
        gl = []
        for s in row.get("senses", []):
            for g in s.get("glosses", [])[:1]:
                if g not in gl:
                    gl.append(norm(g))
        if w and script_ok(w, palace) and gl:
            out.append({"w": w, "en": "; ".join(gl[:3]), "pos": row.get("pos", ""), "src": "wiktionary"})
    return out


RU_POS = {"noun", "verb", "adj", "adv", "num", "pron", "intj", "phrase", "prep", "conj", "particle", "det",
          "prep_phrase", "proverb"}
RU_WORD = re.compile(r"^[А-Яа-яЁё\u0301 -]+$")
# senses a learner's dictionary leaves out (the other palaces' sources hardly have them)
RU_SKIP_TAGS = {"vulgar", "offensive", "derogatory", "slur", "ethnic", "obsolete", "archaic", "rare", "nonstandard"}
GENDER = {"masculine": "m", "feminine": "f", "neuter": "n"}


def only_forms(line: str) -> bool:
    """A Wiktionary line whose every sense is "form of another word": seven lines in eight for Russian."""
    return '"form_of"' in line and line.count('"glosses"') == line.count('"form_of"')


def russian_lexicon(src: Path, examples: list | None = None, forms_of: dict | None = None) -> list[dict]:
    """Russian Wiktionary (kaikki.org, English glosses): lemmas only, not their inflected forms.
    pos carries what a learner needs at a glance: stress, gender and genitive (nouns), aspect
    and its partner (verbs), e.g. "verb · зна́ть · impf ⇄ узна́ть". Usage examples with English
    are added to `examples` (if given) as Russian example sentences; `forms_of` (if given)
    collects every palace word's inflected forms, so книгу can be found for книга."""
    f = src / "kaikki" / "russian.jsonl"
    if not f.is_file():
        print(f"  (no {f}: Russian Wiktionary skipped)")
        return []
    out = []
    for row in read_jsonl(f, only_forms):
        if row.get("lang") not in (None, "Russian") or row.get("pos") not in RU_POS:
            continue
        w = norm(row.get("word", ""))
        if not RU_WORD.match(w):
            continue
        senses = [s for s in row.get("senses", []) if s.get("glosses") and not s.get("form_of")
                  and not ({"form-of", "alt-of"} | RU_SKIP_TAGS) & set(s.get("tags", []))]
        if not senses:
            continue
        gl = []
        for s in senses:
            g = norm(s["glosses"][-1])
            if g not in gl:
                gl.append(g)
        forms = row.get("forms", [])
        if forms_of is not None and w.lower() in forms_of:
            forms_of[w.lower()] |= {bare(x["form"]) for x in forms
                                    if CYR.search(x.get("form", "")) and " " not in x["form"]
                                    and (x.get("source") or {"genitive", "plural"} & set(x.get("tags", [])))}
        def form(*tags):
            for x in forms:
                if set(tags) <= set(x.get("tags", [])) and "romanization" not in x.get("tags", []):
                    return norm(x["form"]).replace("^*", "")
            return ""
        stress = form("canonical") or (form("infinitive") if row["pos"] == "verb" else "") or w
        bits = [row["pos"], stress if stress != w else ""]
        tags = set(t for x in forms if "canonical" in x.get("tags", []) for t in x["tags"])
        if row["pos"] == "verb" and not tags & {"imperfective", "perfective"}:
            tags |= set(t for x in forms if "infinitive" in x.get("tags", []) for t in x["tags"])
        head = " ".join(h.get("expansion", "") for h in row.get("head_templates", []))
        if row["pos"] == "noun":
            g = next((GENDER[g] for g in GENDER if g in tags), "") or \
                (re.search(r"\)\s+(m|f|n)\b", head) or [None, ""])[1]
            bits += [g, ("gen. " + form("genitive")) if form("genitive") else ""]
        if row["pos"] == "verb":
            if "imperfective" in tags and "perfective" in tags:
                bits.append("impf/pf")
            elif "imperfective" in tags and form("perfective") not in ("", stress):
                bits.append("impf ⇄ " + form("perfective"))
            elif "perfective" in tags and form("imperfective") not in ("", stress):
                bits.append("pf ⇄ " + form("imperfective"))
            elif tags & {"imperfective", "perfective"}:
                bits.append("impf" if "imperfective" in tags else "pf")
        out.append({"w": w, "en": "; ".join(gl[:3]), "pos": " · ".join(b for b in bits if b), "src": "wiktionary"})
        if examples is not None:
            for s in senses:
                for e in s.get("examples", []):
                    t, en = norm(e.get("text", "")), norm(e.get("english") or e.get("translation") or "")
                    # made-up usage examples only: quotations from books stay on Wiktionary
                    if e.get("type") == "example" and en and len(t.split()) >= 4 and len(t) <= MAX_EXAMPLE and calm(en) and not LATIN.search(t):
                        examples.append({"t": t, "en": en, "src": "wiktionary", "id": f"wikt-{w}", "url": ""})
    return out


def bare(t: str) -> str:
    """Lower case, no stress marks (й and ё stay whole)."""
    return norm(t.replace("\u0301", "")).lower()


def palace_russian() -> set[str]:
    """Every word taught in the Russian Mind: the shared walks and its own loci."""
    base = ROOT / "palaces" / "russian"
    with (base / "words.tsv").open(encoding="utf-8") as h:
        words = {bare(r["russian"]) for r in csv.DictReader(h, delimiter="\t")}
    for locus in json.loads((base / "books.json").read_text(encoding="utf-8"))["loci"]:
        words |= {bare(w["ru"]) for s in locus["stations"] for room in s["rooms"] for w in room["words"]}
    return words


# Tatoeba has more kinds of grim or rude line than FLORES+; the Russian pick leaves these out too.
RU_GRIM = re.compile(r"\b(bullets?|pistols?|rifles?|knife|knives|prison\w*|jail\w*|arrest\w*|police|alive|hell|damn\w*|"
                     r"stupid|idiots?|hate\w*|drunk\w*|sex\w*|naked|drugs?|drown\w*|hang(?:ed|ing)|funeral\w*|cancer|enem(?:y|ies)|"
                     r"threat\w*|revenge|die|dying|army|battle\w*|fight\w*|fought|burn(?:ed|t)|hurt\w*|steal\w*|stole\w*)\b", re.I)


def russian_pick(rows: list[dict], forms_of: dict[str, set], cap: int = RUSSIAN_CAP) -> list[dict]:
    """Calm lines only: up to six for each palace word, in any of its forms, then others of a learner's length."""
    where = {}
    for w, forms in forms_of.items():
        for x in forms | {w}:
            where.setdefault(x, set()).add(w)
    count, first, rest = {}, [], []
    for r in sorted((r for r in rows if calm(r["en"]) and not RU_GRIM.search(r["en"])), key=lambda r: (abs(len(r["t"]) - 32), r["id"])):
        hit = {w for t in re.findall(r"[а-яё-]+", bare(r["t"])) for w in where.get(t, ())}
        if any(count.get(w, 0) < 6 for w in hit):
            first.append(r)
            for w in hit:
                count[w] = count.get(w, 0) + 1
        else:
            rest.append(r)
    return (first + rest)[:cap]


def tatoeba_examples(src: Path, code: str, palace: str = "") -> list[dict]:
    """Sentences in `code` that have an English translation (links.csv: id <tab> id)."""
    d = src / "tatoeba"
    own, eng, links = d / f"{code}_sentences.tsv", d / "eng_sentences.tsv", d / ("rus-eng_links.tsv" if code == "rus" else "links.csv")
    if not (own.is_file() and eng.is_file() and links.is_file()):
        print(f"  (Tatoeba {code}: needs {own.name}, eng_sentences.tsv and {links.name}; skipped)")
        return []
    mine = {}
    for line in own.open(encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 3 and p[1] == code:
            mine[p[0]] = norm(p[2])
    pairs = {}
    for line in links.open(encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) == 2 and p[0] in mine:
            pairs.setdefault(p[0], []).append(p[1])
    want = {e for v in pairs.values() for e in v}
    en = {}
    for line in eng.open(encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 3 and p[0] in want:
            en[p[0]] = norm(p[2])
    out = []
    for sid, text in mine.items():
        ens = [en[e] for e in pairs.get(sid, []) if e in en]
        if ens and len(text) <= MAX_EXAMPLE and script_ok(text, palace):
            out.append({"t": text, "en": ens[0], "src": "tatoeba", "id": int(sid),
                        "url": f"https://tatoeba.org/sentences/show/{sid}"})
    return out


def flores_examples(src: Path, palace: str) -> list[dict]:
    """FLORES+ jsonl rows {"id", "text", ...}; the same id is the same sentence in every language.
    Each row gets its English and its twin in the other palace's language."""
    d = src / "flores"
    other = FLORES[TWIN_OF[palace]]
    out = []
    for split in ("dev", "devtest"):
        files = {k: d / split / f"{k}.jsonl" for k in (FLORES[palace], other, "eng_Latn")}
        if not all(f.is_file() for f in files.values()):
            print(f"  (FLORES+ {split}: needs {', '.join(f.name for f in files.values())}; skipped)")
            continue
        rows = {k: {r["id"]: norm(r["text"]) for r in read_jsonl(f)} for k, f in files.items()}
        for i, t in rows[FLORES[palace]].items():
            en, tw = rows["eng_Latn"].get(i), rows[other].get(i, "")
            if en and calm(en) and len(t) <= MAX_FLORES and script_ok(t, palace):
                out.append({"t": t, "en": en, "src": "flores", "id": f"{split}-{i}", "twin": tw, "url": ""})
    return out


def turkish_pick(rows: list[dict], cap: int = TURKISH_CAP) -> list[dict]:
    """Keep the Turkish lines a learner meets first: those with a palace word, then the shortest."""
    f = DATA / "turkish" / "words.json"
    words = {w["bashkir"].lower() for w in json.loads(f.read_text(encoding="utf-8"))} if f.is_file() else set()
    def score(r):
        toks = set(re.findall(r"\w+", r["t"].lower()))
        return (not (toks & words), len(r["t"]), r["id"])
    return sorted(rows, key=score)[:cap]


def dedupe(rows: list[dict], key) -> list[dict]:
    seen, out = set(), []
    for r in rows:
        k = key(r)
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def build(src: Path, only: str = "") -> dict[Path, str]:
    files = {}
    for palace, (code, _iso, kfile) in PALACES.items():
        if only and palace != only:
            continue
        lang = LANG[palace]
        wikt_ex = []
        if palace == "russian":
            forms_of = {w: {w} for w in palace_russian()}
            lex = russian_lexicon(src, wikt_ex, forms_of)
        else:
            lex = (smol_lexicon(src) if palace == "bashkir" else []) + kaikki_lexicon(src, kfile, lang, palace)
        lex = [r for r in dedupe(lex, lambda r: (r["w"].lower(), r["en"].lower())) if keep_entry(r)]
        lex.sort(key=lambda r: (r["w"].lower(), r["src"], r["en"]))
        ex = [r for r in dedupe(tatoeba_examples(src, code, palace), lambda r: r["t"]) if keep_line(r["t"], r["en"])]
        wikt_ex = [r for r in wikt_ex if keep_line(r["t"], r["en"])]
        if palace == "turkish":
            ex = turkish_pick(ex)
        if palace == "russian":
            ex = russian_pick(ex, forms_of)
        ex.sort(key=lambda r: r["id"])
        ex += dedupe(wikt_ex, lambda r: r["t"]) if not ex else [r for r in dedupe(wikt_ex, lambda r: r["t"])
                                                               if r["t"] not in {x["t"] for x in ex}]
        ex += dedupe(flores_examples(src, palace), lambda r: r["t"])
        used = sorted({r["src"] for r in lex} | {r["src"] for r in ex})
        meta = {"about": f"Open {lang} entries and example sentences, made by tools/import_open.py. "
                         "Each row names its source; see 'sources' for licences and credits.",
                "sources": {k: SOURCES[k] for k in used}}
        print(f"{palace}: {len(lex)} lexicon entries, {len(ex)} example sentences")
        files[DATA / palace / "lexicon.json"] = dump({**meta, "entries": lex})
        files[DATA / palace / "examples.json"] = dump({**meta, "sentences": ex})
    return files


def dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=1) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="folder with the downloaded open sources")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--only", choices=sorted(PALACES), help="build one palace; leave the others' files as they are")
    a = ap.parse_args(argv)
    src = Path(a.src)
    if not src.is_dir():
        sys.exit(f"no folder {src}")
    files = build(src, a.only or "")
    if a.check:
        bad = [p for p, s in files.items() if not p.is_file() or p.read_text(encoding="utf-8") != s]
        if bad:
            sys.exit("out of date: " + ", ".join(str(p.relative_to(ROOT)) for p in bad))
        print("open lexicon and examples are up to date")
        return
    for p, s in files.items():
        p.write_text(s, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
