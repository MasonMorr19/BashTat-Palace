"""Keep the imported Bashkir cards intact; add reviewed senses from the open lexicon."""
import csv
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "palaces/bashkir/app/data"
OUT = ROOT / "app/data/bashkir"

# Human-selected senses, not the first dictionary match (e.g. йәш also has 'tear').
# Each gloss must occur in BOTH supplied lexicons, not twice in one of them.
SENSES = {
    "әңгәмә": "conversation", "ҡала": "city", "юл": "road", "сәғәт": "clock",
    "ҡайҙа": "where", "тиҙ": "fast", "бар": "have",
    "уй": "thought", "ҡая": "cliff", "байлыҡ": "wealth", "ғалим": "scientist",
    "ҡыҙ": "girl", "хәтер": "memory", "тормош": "life", "яҙмыш": "fate",
    "ҡатын": "wife", "йәш": "age", "ҡайғы": "grief",
}
SOURCES = ("smol", "wiktionary")
NEW = Path(__file__).with_name("bashkir_new_stations.json")  # stations written here, not imported
BANKS = (ROOT / "app/data/russian/bank.tsv", ROOT / "palaces/russian/words.tsv")
CARDS = Path(__file__).with_name("bashkir_station_cards.tsv")
BOOKS = {"A": "Bashkir–Russian 2018", "B": "Bashkir–Russian 2017",
         "C": "Bashkir–Russian 2015", "D": "Bashkir–Russian 1958"}
REFERENCES = {"noon": "speak.tatar: полдень", "ecology": "speak.tatar: экология",
              "last": "Glosbe: последний, конечный, завершающий, заключительный",
              "minute": "Tarat 19462: ахырғы минутта", "hills": "IzvRGO 2023, 3–4, 011",
              "school54": "Bashkir grade 5, PDF p. 54"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def reviewed(lex):
    """Map each imported spelling to its reviewed study form. See README for the source key."""
    entries = {(e["src"], e["w"].casefold()) for e in lex["entries"]}
    cards = {}
    with CARDS.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            original, study = row["original"], row["study"]
            sources = {}
            for ref in (row["source1"], row["source2"]):
                if re.fullmatch(r"[A-D][1-9]\d*", ref):
                    sources[ref[0]] = f"{BOOKS[ref[0]]}, PDF p. {ref[1:]}"
                elif ref in ("S", "W"):
                    src = "smol" if ref == "S" else "wiktionary"
                    if (src, study.casefold().rstrip("?")) not in entries:
                        raise ValueError(f"{study}: missing {src} entry")
                    sources[src] = lex["sources"][src]["name"]
                else:
                    sources[ref] = REFERENCES[ref]
            if original in cards or not study or not row["meaning"] or len(sources) != 2:
                raise ValueError(f"Invalid reviewed card: {original}")
            cards[original] = (study, row["meaning"], list(sources.values()))
    return cards


def build():
    words = read(SRC / "words.json")
    # The import reuses nine IDs. Streamlit keys audio buttons by ID, so
    # disambiguate later occurrences only, without editing the source archive.
    ids = set()
    for row in words:
        if row["id"] in ids:
            row["id"] = "ba_" + row["bashkir"]
        ids.add(row["id"])
    lex = read(OUT / "lexicon.json")
    cards = reviewed(lex)
    loci = read(SRC / "loci.json")
    hills = loci["ThreeShihans"]
    hills["display_name"] = hills["display_name"].replace("Шиһан", "шихан")
    hills["description"]["long"] = hills["description"]["long"].replace("Шиһан", "шихан")
    known = {w["bashkir"] for w in words}
    for name, locus in loci.items():
        for station in locus["stations"]:
            for i, original in enumerate(station["words"]):
                if original in cards:
                    word, gloss, sources = cards[original]
                    station["words"][i] = word
                elif original in SENSES:
                    word, gloss = original, SENSES[original]
                    evidence = {e["src"] for e in lex["entries"] if e["w"] == word
                                and re.search(rf"\b{re.escape(gloss)}\b", e["en"])}
                    if not evidence.issuperset(SOURCES):
                        raise ValueError(f"{word}: check '{gloss}' against both dictionaries")
                    sources = [lex["sources"][s]["name"] for s in SOURCES]
                else:
                    continue
                if word in known:
                    continue
                words.append({
                    "id": "ba_" + word, "bashkir": word, "english": gloss,
                    "ipa": "", "russian": "", "pos": "",
                    "memory_palace": {"locus": name, "bird": locus["bird"],
                                      "station": station["number"], "mnemonic": ""},
                    "cultural_context": {"ocm_codes": [], "significance": "",
                                         "sources": sources},
                })
                known.add(word)
    missing = (SENSES.keys() | {card[0] for card in cards.values()}) - known
    if missing:
        raise ValueError(f"Missing station assignments: {sorted(missing)}")
    add_new_stations(words, loci, known)
    return words, loci


def add_new_stations(words, loci, known):
    """Append the stations in bashkir_new_stations.json; each word must be in a cross-checked bank."""
    new = read(NEW)
    bank = {}
    for path in BANKS:
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                bank.setdefault(row["bashkir"], row)
    for name, item in new["loci"].items():
        if name in loci or len(set(item["sources"])) < 2:
            raise ValueError(f"{name}: already a locus, or fewer than two sources")
        locus = loci[name] = item["locus"]
        for station in locus["stations"]:
            for word in station["words"]:
                if word in known:
                    raise ValueError(f"{word}: already in the Bashkort palace")
                if word not in bank:
                    raise ValueError(f"{word}: not in the cross-checked word bank")
                words.append({
                    "id": "ba_" + word, "bashkir": word, "english": new["words"][word],
                    "ipa": "", "russian": bank[word]["russian"], "pos": bank[word].get("pos", ""),
                    "memory_palace": {"locus": name, "bird": locus["bird"],
                                      "station": station["number"], "mnemonic": ""},
                    "cultural_context": {"ocm_codes": [], "significance": "",
                                         "sources": ["BashTat cross-checked word bank (Wiktionary, Apertium)"]},
                })
                known.add(word)


if __name__ == "__main__":
    words, loci = build()
    for name, data in [("words.json", words), ("loci.json", loci)]:
        path = OUT / name
        text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        if "--check" in sys.argv:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                sys.exit(f"Run python tools/build_bashkir_mind.py to refresh {name}")
        else:
            path.write_text(text, encoding="utf-8")
    print(f"Bashkort Mind: {len(words)} words")
