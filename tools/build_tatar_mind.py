"""Turn the Tatar palace into the enhanced app's data format (Tatar Mind).

    python tools/build_tatar_mind.py           # write app/data/tatar/*.json
    python tools/build_tatar_mind.py --check   # fail if they are out of date (CI)

Source (read only): palaces/tatar/tatar_db.json, which palaces/tatar/tools/vault.py
builds from the Tatar Vault. So the chain is: Tatar Vault -> tatar_db.json -> here.

The enhanced app (app/app.py) was written for Bashkir and keeps its field names:
in every palace's words.json the key "bashkir" holds the word in that palace's
language (for Tatar Mind, the Tatar word). Sorted keys, no dates: idempotent.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "palaces" / "tatar" / "tatar_db.json"
OUT = ROOT / "app" / "data" / "tatar"
STUDY_STATIONS = ROOT / "tools/tatar_study_stations.json"

ZONE_SYMBOL = {
    "Landmarks": "🕌", "Civic places": "🏛️", "Cities & water": "🌊", "Nature": "🌲", "Time": "⏳",
    "Grammar": "🧩", "Health": "🩺", "People": "👥", "Emotion": "💗", "Description": "🎨",
    "Body": "🫀", "Direction": "🧭", "Family": "🏠", "Use cases": "🗣️",
}


# Give already translated, unplaced Vault words a stop on the walk. No new
# dictionary senses here. Keep existing tt_ IDs stable by assigning after import.
PLACEMENTS = {
    "st_kul_sharif": ["шәһәр", "башкала"],
    "st_soyembika": ["тарих", "түбәтәй"],
    "st_bauman": ["парк", "бакча", "күрше"],
    "st_lecture_hall": ["дәреслек", "ручка", "такта", "язу"],
    "st_heart_room": ["җан", "көлү", "елау", "елмаю"],
    "st_head_room": ["уйлау", "хәтерләү", "оныту", "аңлау"],
    "st_ufa_gate": ["авыл", "ил", "сәяхәт"],
    "st_ufa_monument": ["елга", "тау", "күрү"],
    "st_body": ["чәч", "бит", "муен", "җилкә", "бармак", "тез", "арка"],
    "st_question_corner": ["җавап", "әйтү", "аңлату"],
    "st_pharmacy": ["табип", "сәламәтлек", "ярдәм"],
    "st_symptoms": ["авыру", "авырту"],
    "st_permission_room": ["ярау", "кирәк"],
    "st_forest_hiking": ["күл", "ял"],
    "st_chay_table": ["шикәр", "ипи", "каймак"],
    "st_market": ["яшелчә", "суган", "кишер", "кәбестә", "кыяр", "помидор"],
    "st_ashkhana": ["ашханә", "ризык", "дөге", "пешерү"],
    "st_train_ufa": ["көтү", "соңару", "туктау"],
    "st_conversation": ["туган тел", "чит тел", "тәрҗемә"],
}


def add_study_cards(loci, words, db):
    stops = {s["id"]: (key, s) for key, loc in loci.items() for s in loc["stations"]}
    by_word = {w["bashkir"]: w for w in words}
    for sid, terms in PLACEMENTS.items():
        key, stop = stops[sid]
        for term in terms:
            mp = by_word[term]["memory_palace"]
            if not mp["locus"]:
                mp.update(locus=key, bird=loci[key]["display_name"], station=stop["number"])
                stop["words"].append(term)

    # Grammar has expressions instead of nouns/verbs. Keep bound suffixes in
    # the phrase panel; the standalone items can also be reviewed with audio.
    expressions = {e["tt"]: e for e in db["vocab"]["expressions"]}
    for station in db["palace"]["stations"]:
        if station["zone"] != "Grammar":
            continue
        key, stop = stops[station["id"]]
        for term in station["expressions"]:
            if term.startswith("-") or term in stop["words"]:
                continue
            stop["words"].append(term)
            if term not in by_word:
                row = {
                    "id": f"tt_expr_{len(words) + 1:03d}", "bashkir": term,
                    "ipa": "", "russian": "", "pos": "expression", "english": expressions[term]["en"],
                    "memory_palace": {"locus": key, "bird": station["zone"],
                                      "station": stop["number"], "mnemonic": ""},
                    "cultural_context": {"ocm_codes": [], "significance": "Grammar",
                                         "sources": ["Tatar Vault · expressions"]},
                }
                by_word[term] = row
                words.append(row)

    # Append within the existing wings. Vault stops and card IDs keep their order.
    for scene in json.loads(STUDY_STATIONS.read_text(encoding="utf-8")):
        key, sid = scene["wing"], scene["id"]
        loc = loci[key]
        number = len(loc["stations"]) + 1
        if sid in stops or not scene["words"]:
            raise ValueError(f"Duplicate or empty station: {sid}")
        stop = {"id": sid, "number": number, "name": scene["title"],
                "display_name": scene["title"], "words": scene["words"],
                "opening_meditation": scene["scene"], "closing_meditation": ""}
        for term in stop["words"]:
            if term not in by_word or by_word[term]["memory_palace"]["locus"]:
                raise ValueError(f"{sid}: unknown or already assigned term: {term}")
            by_word[term]["memory_palace"].update(locus=key, bird=loc["display_name"], station=number)
        stops[sid] = key, stop
        loc["stations"].append(stop)


def slug(text):
    return re.sub(r"[^A-Za-z0-9]+", "", text.title()) or "Zone"


def build():
    db = json.loads(SRC.read_text(encoding="utf-8"))
    nouns = {n["s"]: n for n in db["vocab"]["nouns"]}
    verbs = {v["inf"]: v for v in db["vocab"]["verbs"]}
    stations = db["palace"]["stations"]

    # loci = the zones of the Nested Hearth, in walk order; stations = the Tatar stations
    loci, where = {}, {}
    for s in stations:
        zone = s.get("zone", "Other")
        key = slug(zone)
        if key not in loci:
            loci[key] = {
                "id": "locus_" + key.lower(), "name": key, "display_name": zone,
                "bird": zone, "symbol": ZONE_SYMBOL.get(zone, "📍"),
                "description": {"short": f"{zone}: stations of the Kazan walk.", "long": "", "ibn_arabi_connection": ""},
                "stations": [], "themes": [], "ocm_codes": [],
            }
        n = len(loci[key]["stations"]) + 1
        seal = s.get("seal") or {}
        opening = s.get("note", "")
        if s.get("listen", {}).get("tt"):
            opening += f' Listen: {s["listen"]["tt"]} ({s["listen"].get("en", "")})'
        closing = ""
        if seal.get("statue"):
            closing = f'Seal {seal.get("root", "")} ({seal.get("en", "")}): {seal["statue"]} {seal.get("action", "")} ' \
                      f'{seal.get("sentence_tt", "")} = {seal.get("sentence_en", "")}'
        loci[key]["stations"].append({
            "id": s["id"], "number": n, "name": s.get("locus_en", s["locus"]),
            "display_name": f'{s["locus"]} – {s.get("locus_en", "")}',
            "words": list(s.get("vocab", [])),
            "opening_meditation": opening.strip(), "closing_meditation": closing.strip(),
        })
        for w in s.get("vocab", []):
            where.setdefault(w, (key, n, seal))

    words = []
    for i, w in enumerate(where):
        v = nouns.get(w) or verbs.get(w) or {}
        key, n, seal = where[w]
        hint = v.get("note", "")
        if seal.get("root") and seal["root"] in w:
            hint = f'{seal.get("peg", "")}: {seal.get("statue", "")} {hint}'.strip()
        words.append({
            "id": f"tt_{i + 1:03d}", "bashkir": w, "ipa": "", "russian": "",
            "pos": "verb" if w in verbs else "noun", "english": v.get("en", ""),
            "memory_palace": {"locus": key, "bird": loci[key]["display_name"], "station": n, "mnemonic": hint},
            "cultural_context": {"ocm_codes": [], "significance": v.get("cat", ""), "sources": ["Tatar Vault"]},
        })
    # the rest of the Tatar vocabulary: in the dictionary and review, not yet at a station
    for w in list(nouns) + list(verbs):
        if w in where:
            continue
        v = nouns.get(w) or verbs.get(w)
        words.append({
            "id": f"tt_{len(words) + 1:03d}", "bashkir": w, "ipa": "", "russian": "",
            "pos": "verb" if w in verbs else "noun", "english": v.get("en", ""),
            "memory_palace": {"locus": "", "bird": "", "station": 0, "mnemonic": v.get("note", "")},
            "cultural_context": {"ocm_codes": [], "significance": v.get("cat", ""), "sources": ["Tatar Vault"]},
        })
    add_study_cards(loci, words, db)
    return {
        "words.json": words,
        "loci.json": loci,
        "verblab.json": db.get("verbLab", {}),
        "media.json": db.get("media", []),
        "expressions.json": db["vocab"]["expressions"],
    }


def dump(obj):
    # no sort_keys: loci must keep the walk order (Ricci's rule); the order itself is fixed by tatar_db.json
    return json.dumps(obj, ensure_ascii=False, indent=1) + "\n"


def main():
    files = build()
    if "--check" in sys.argv:
        stale = [n for n, o in files.items() if not (OUT / n).is_file() or (OUT / n).read_text(encoding="utf-8") != dump(o)]
        if stale:
            sys.exit(f"app/data/tatar out of date ({', '.join(stale)}): run python tools/build_tatar_mind.py")
        print("app/data/tatar matches the Tatar palace")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for name, obj in files.items():
        (OUT / name).write_text(dump(obj), encoding="utf-8")
    print(f"Tatar Mind: {len(files['loci.json'])} loci, "
          f"{sum(len(l['stations']) for l in files['loci.json'].values())} stations, {len(files['words.json'])} words, "
          f"{len(files['verblab.json'].get('verbs', []))} Verb Lab verbs")


if __name__ == "__main__":
    main()
