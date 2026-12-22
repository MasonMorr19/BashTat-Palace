"""Local-only vocabulary discovery. No book text, examples, or automatic card imports."""
import argparse
from collections import defaultdict
from pathlib import Path
import json
import re

from check_rus_bash import normalize
from nature_walk import ROOT, load

DATA = ROOT / "app/data"
HEAD = re.compile(r"^([А-ЯЁ]{2,}(?:-[А-ЯЁ]+)*)(?=[ ,]|$)", re.M)
# Only take a whole first equivalent, never the first word of a longer expression.
NOUN = re.compile(r"^(?P<ru>[А-ЯЁ]{2,})(?: [IV]+)? [мжс] (?:1\. )?"
                  r"(?P<ba>[а-яёәғҡңөҫүһҙ]{2,})(?=[;,.(♦]|$)")
TOKEN = re.compile(r"[а-яёәғҡңөҫүһҙ]+")
COMPANIONS = {
    "Dialect dictionary": "Башҡорт теленең диалекттары",
    "Orthography": "Башҡорт әҙәби теленең алфавиты",
    "Pronunciation": "Башҡорт әҙәби теленең дөрөҫ әйтелеше",
    "Language history": "Башҡорт әҙәби теленең тарихы",
    "Lexicology": "Хәҙерге башҡорт теле_ Лексикология",
    "Word formation": "Хәҙерге башҡорт теле_ Ялғауҙар",
    "Geographic terms": "Башкирские географические термины",
    "Bashkir manual": "Poppe Nicholas. - Bashkir manual",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def extract(page):
    """Reject ambiguous layout, headings and broken lines instead of guessing."""
    for line in normalize(page).splitlines():
        match = NOUN.match(line.strip())
        if match:
            yield match["ru"].lower(), match["ba"]


def dictionary(folder):
    import pymupdf
    full = list(folder.glob("Русско-башкирский словарь*Том I_*pdf"))
    sources = [(1, 808, full[0])] if len(full) == 1 else [
        (a, b, folder / f"Rus-Bash Dictionary pg {a}-{b}.pdf")
        for a, b in [(1, 200), (201, 400), (401, 600), (601, 808)]]
    pairs, heads = defaultdict(set), set()
    for start, end, src in sources:
        with pymupdf.open(src) as doc:
            if len(doc) != end - start + 1:
                raise ValueError(f"Unexpected page count for {src.name}")
            for number, page in enumerate(doc, start):
                if number < 13:  # preface and sample entries
                    continue
                text = page.get_text()
                heads.update(HEAD.findall(normalize(text)))
                for pair in extract(text):
                    pairs[pair].add(number)
    return pairs, len(heads)


def evidence(folder, wanted):
    import pymupdf
    support = defaultdict(dict)
    counts = {}
    for label, prefix in COMPANIONS.items():
        matches = list(folder.rglob(prefix + "*.pdf"))
        if len(matches) != 1:
            continue
        with pymupdf.open(matches[0]) as doc:
            text_pages = 0
            for number, page in enumerate(doc, 1):
                text = normalize(page.get_text()).lower()
                tokens = set(TOKEN.findall(text))
                if len(tokens) >= 10:
                    text_pages += 1
                    for w in tokens & wanted:
                        support[w].setdefault(label, number)
            counts[label] = [text_pages, len(doc)]
    return support, counts


def twins(name):
    by_term = defaultdict(set)
    for target, source, pos in read(DATA / "net" / name)["pairs"]:
        if pos == "n" and target.islower():
            by_term[source].add(target)
    return by_term


def glosses(lang):
    result = defaultdict(set)
    for row in read(DATA / lang / "lexicon.json")["entries"]:
        if row.get("pos") not in ("", "noun", None):
            continue
        for part in re.split("[;,]", row["en"]):
            gloss = part.split("(")[0].strip().lower()
            if re.fullmatch("[a-z][a-z -]{1,24}", gloss):
                result[row["w"]].add(gloss)
    return result


def scan(folder):
    pairs, head_count = dictionary(folder)
    print(f"Volume I: {head_count} distinct potential headwords; {len(pairs)} simple noun pairs", flush=True)
    support, counts = evidence(folder, {ba for ru, ba in pairs})
    known = {lang: {x["bashkir"] for x in read(DATA / lang / "words.json")}
             for lang in ("bashkir", "tatar", "turkish")}
    known["russian"] = set()
    for row in load()[0].values():
        for lang in known:
            known[lang].add(row[lang])
    tt, tr = twins("twins.json"), twins("twins_tur_tat.json")
    ba_en, tt_en, tr_en = [glosses(l) for l in ("bashkir", "tatar", "turkish")]
    rows = []
    for (ru, ba), pages in sorted(pairs.items()):
        if ru in known["russian"] or ba in known["bashkir"] or not ba_en[ba]:
            continue
        # An Apertium link is only a lead. Require a shared gloss, and retain
        # the original page as a cue to check the Russian sense before use.
        for t in sorted(tt[ba]):
            for u in sorted(tr[t]):
                overlap = ba_en[ba] & tt_en[t] & tr_en[u]
                if not overlap:
                    continue
                rows.append(dict(ru=ru, ba=ba, tt=t, tr=u, en=sorted(overlap),
                                 pages=sorted(pages), support=support[ba],
                                 tt_new=t not in known["tatar"], tr_new=u not in known["turkish"]))
    return {"pages": 808, "heads": head_count, "pairs": len(pairs), "companions": counts,
            "outside": sum(ru not in known["russian"] and ba not in known["bashkir"] for ru, ba in pairs),
            "rows": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--out", type=Path, help="optional local candidate file, outside the public repo")
    args = parser.parse_args()
    if args.out and args.out.resolve().is_relative_to(ROOT):
        parser.error("Choose a local output outside the public checkout.")
    result = scan(args.directory)
    print(result["companions"])
    print(len(result["rows"]), "four-way leads (not verified translations)")
    if args.out:
        args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
