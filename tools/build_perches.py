#!/usr/bin/env python3
"""Perches: fill in each small place's seven zoom rooms from the hand-kept app/data/<palace>/pook.json.

The recipe (docs/perch-recipe.md): a Perch is a small real place inside a locus (an arena, a
university, a cafe...). You zoom in like an eagle, room by room:

    🦅 eagle  Eagle's eye  the whole place from above
    🚪 gate   Gate         how you enter
    🛤️ path   Path         what you pass on the way in
    ❤️ heart  Heart        why people come
    ✋ close  Close-up     one small thing you can touch
    👂 listen Listen       stop and listen: the sounds of the place (added 2026-12-22, so 7 pictures)
    🔭 lookout Lookout     step back and see it whole; ends on a peace word

Each room = one thing you see + 2 sentences + 3-4 words. You write by hand: the room's `zoom`,
`words` (3-4 words in the language) and, if you like, `gloss` ({word: English}; a top-level
`gloss` in pook.json picks the right sense for every room, e.g. ҡул 'hand', not 'arm') and `says`
([{"t", "en"}], sentences of your own), and `avoid` (real sentences that only look like
they use a room word, e.g. өҫтәлгән 'added' is not өҫтәл 'desk'). This script adds, never by hand:

  - `words_en`: [{w, en, src}] from your gloss, the palace words or the open dictionary
    (lexicon.json); a word found nowhere fails the build unless you gloss it;
  - `sentences`: the room's pattern sentence ("Бында X, Y һәм Z бар." / "Монда ..." /
    "Burada ... var.", or "Был — <name>." in the Eagle's eye), then the shortest real sentence
    from examples.json (Tatoeba / FLORES+) that uses one of the room's words, with its link;
  - rooms sorted into zoom order. Old rooms keep `room_en` (Entrance/Centre/View) because the
    pictures are named after it; their zoom is gate/heart/lookout.

    python tools/build_perches.py          (rewrite pook.json in place)
    python tools/build_perches.py --check  (CI: fail if pook.json is not up to date)

Same input, same output (no randomness).
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Turkish pook.json is made from the Türkiye Vault: write its rooms in the vault's pook/ notes, and
# tools/turkish_vault.py build calls enrich("turkish", ...) itself. This script writes these two:
PALACES = ("bashkir", "tatar")
ZOOM = ["eagle", "gate", "path", "heart", "close", "listen", "lookout"]
# The zoom rooms walk Diwa ng Tahanan's stairs (I To Be ... VII To Intend), so a room's scene,
# figure and action can borrow the same way of seeing: imago (what you see), statue (who is there),
# action (what they do). Close-up reasons (V), Listen understands (VI); the Lookout intends (VII).
STAIR = {"eagle": "I · To Be", "gate": "II · To Live", "path": "III · To Think", "heart": "IV · To Imagine",
         "close": "V · To Reason", "listen": "VI · To Understand", "lookout": "VII · To Intend"}
ZOOM_EN = {"eagle": "Eagle's eye", "gate": "Gate", "path": "Path", "heart": "Heart", "close": "Close-up", "listen": "Listen", "lookout": "Lookout"}
OLD = {"Entrance": "gate", "Centre": "heart", "View": "lookout"}
# Native room names: the old three were already in pook.json; the new three are plain words from
# the dictionaries (бөркөт/бөркет 'eagle' + күҙ/күз 'eye', юл 'path', яҡындан/якыннан 'from close').
NATIVE = {"bashkir": {"eagle": "Бөркөт күҙе", "gate": "Инеү", "path": "Юл", "heart": "Үҙәк", "close": "Яҡындан", "listen": "Тыңла", "lookout": "Күренеш"},
          "tatar": {"eagle": "Бөркет күзе", "gate": "Керү", "path": "Юл", "heart": "Үзәк", "close": "Якыннан", "listen": "Тыңла", "lookout": "Күренеш"},
          "turkish": {"eagle": "Kartal gözü", "gate": "Giriş", "path": "Yol", "heart": "Merkez", "close": "Yakından", "listen": "Dinle", "lookout": "Manzara"}}
HERE = {"bashkir": ("Бында", "бар", "һәм", "Был"), "tatar": ("Монда", "бар", "һәм", "Бу"),
        "turkish": ("Burada", "var", "ve", "Bu")}
PEACE = {"bashkir": "тыныслыҡ", "tatar": "тынычлык", "turkish": "barış"}


def read(p):
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def norm(s):
    return s.lower().replace("ё", "е")


def glossary(palace):
    g = {}
    for e in read(ROOT / "app" / "data" / palace / "lexicon.json").get("entries", []):
        g.setdefault(norm(e["w"]), {"en": e["en"].split(";")[0].strip()[:60], "src": e.get("src", "")})
    for w in read(ROOT / "app" / "data" / palace / "words.json") or []:
        g[norm(w["bashkir"])] = {"en": w["english"], "src": "palace"}  # the palace's own words win
    return g


def and_list(ws, conj):
    return ws[0] if len(ws) == 1 else ", ".join(ws[:-1]) + f" {conj} " + ws[-1]


def pattern(palace, room, place, ens):
    here, be, conj, this = HERE[palace]
    if room["zoom"] == "eagle":
        en = place["en"][0].lower() + place["en"][1:] if place["en"].startswith(("The ", "A ")) else place["en"]
        return {"t": f"{this} — {place['name']}.", "en": f"This is {en}.", "src": "pattern"}
    ws = room["words"]
    t = f"{here} {and_list(ws, conj)} {be}."
    return {"t": t[0].upper() + t[1:], "en": f"Here you find: {and_list([short(e) for e in ens], 'and')}.", "src": "pattern"}


def short(en):
    """'viewer, spectator (of television...)' -> 'viewer': the first plain sense, for the pattern's English."""
    return re.split(r"[,;(/]", en)[0].strip()


def real(sentences, words, used, avoid=()):
    """The real sentence that uses the most of the room's words (then Tatoeba first, then the shortest).
    A word of 3 letters or fewer must stand alone (су is not сугыгыз); a longer one may take an
    ending of up to 6 letters (ҡала -> ҡалала), but not a hyphen (халыҡ-ара is 'international')."""
    pats = [re.compile(r"(?<![\w-])" + re.escape(norm(w)) + (r"(?![\w-])" if len(w) <= 3 else r"\w{0,6}(?![\w-])"))
            for w in words]
    best = None
    for s in sentences:
        t = norm(s["t"])
        n = len(s["t"].split())
        hits = sum(1 for p in pats if p.search(t))
        if s["t"] in used or s["t"] in avoid or n < 2 or n > 14 or not hits:
            continue
        key = (-hits, s["src"] != "tatoeba", n, s["t"])  # everyday Tatoeba lines before long FLORES news
        if best is None or key < best[0]:
            best = (key, s)
    if not best:
        return None
    s = best[1]
    return {"t": s["t"], "en": s["en"], "src": s["src"], "url": s.get("url", "")}


GENERATED = ("words_en", "sentences", "stair", "pic")  # never kept in a vault note


def build(palace):
    path = ROOT / "app" / "data" / palace / "pook.json"
    data = read(path)
    if not data:
        return None, None
    return path, json.dumps(enrich(palace, data), ensure_ascii=False, indent=2) + "\n"


def enrich(palace, data):
    """Fill in one palace's places ({"pook": [...], "gloss": {...}}) in place and return it.
    tools/turkish_vault.py calls this too, so Turkish rooms written in the Türkiye Vault get the same."""
    gl = glossary(palace)
    ex = read(ROOT / "app" / "data" / palace / "examples.json").get("sentences", [])
    for place in data["pook"]:
        used = set()
        for r in place["rooms"]:
            r.setdefault("zoom", OLD.get(r.get("room_en"), ""))
            assert r["zoom"] in ZOOM, f"{palace} {place['id']}: room {r.get('room')} has no zoom"
        place["rooms"].sort(key=lambda r: ZOOM.index(r["zoom"]))  # zoom order first, so a rerun picks the same sentences
        for r in place["rooms"]:
            if r["zoom"] in NATIVE[palace] and not r.get("room"):
                r["room"] = NATIVE[palace][r["zoom"]]
            r.setdefault("room_en", ZOOM_EN[r["zoom"]])
            r["stair"] = STAIR[r["zoom"]]
            # pictures are named palaces/<p>/pictures/<p>-pk-<id>-<pic>.jpg: old rooms keep entrance/centre/view
            r["pic"] = r["room_en"].lower() if r["room_en"] in OLD else r["zoom"]
            r.setdefault("words", [r["word"]] if r.get("word") else [])
            assert r["words"], f"{palace} {place['id']} {r['zoom']}: no words"
            r["word"] = r["words"][0]
            out = []
            for w in r["words"]:
                g = (r.get("gloss") or {}).get(w) or data.get("gloss", {}).get(w)
                hit = {"en": g, "src": r.get("gloss_src") or data.get("gloss_src", "our gloss")} if g else gl.get(norm(w))
                if not hit and r.get("en") and w == r["words"][0] and r["zoom"] in OLD.values():
                    hit = {"en": r["en"], "src": "pook.json"}  # an old room's own hand-kept gloss
                assert hit, f"{palace} {place['id']} {r['zoom']}: '{w}' is in no dictionary; add it to gloss"
                out.append({"w": w, "en": hit["en"], "src": hit["src"]})
            r["words_en"] = out
            if r.get("en") is None or r["zoom"] not in OLD.values():
                r["en"] = out[0]["en"]
            says = [dict(s, src=s.get("src", "ours")) for s in r.get("says", [])]
            pat = {"t": r["sentence"], "en": r["sentence_en"], "src": "pattern"} if r.get("sentence") and r["zoom"] in OLD.values() and len(r["words"]) == 1 \
                else pattern(palace, r, place, [x["en"] for x in out])
            r["sentence"], r["sentence_en"] = pat["t"], pat["en"]
            sents = [pat] + says
            used.update(s["t"] for s in sents)
            found = real(ex, r["words"], used, r.get("avoid", []))
            if found:
                sents.append(found)
                used.add(found["t"])
            r["sentences"] = sents
        place["rooms"].sort(key=lambda r: ZOOM.index(r["zoom"]))
        zs = [r["zoom"] for r in place["rooms"]]
        assert len(zs) == len(set(zs)), f"{palace} {place['id']}: a zoom room twice"
        if zs[-1] == "lookout":
            last = place["rooms"][-1]
            assert PEACE[palace] in [norm(w) for w in last["words"]], f"{palace} {place['id']}: the Lookout must end on {PEACE[palace]}"
    return data


def main(argv=None):
    check = "--check" in (argv or sys.argv[1:])
    stale = []
    for p in PALACES:
        path, text = build(p)
        if path is None or p not in PALACES:
            continue
        if check:
            if path.read_text(encoding="utf-8") != text:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.write_text(text, encoding="utf-8")
    if stale:
        raise SystemExit("Run python tools/build_perches.py: not up to date: " + ", ".join(stale))
    print("Perches " + ("match" if check else "written") + ": " + ", ".join(
        f"{p} {sum(len(x['rooms']) for x in read(ROOT / 'app/data' / p / 'pook.json').get('pook', []))} rooms" for p in PALACES))


if __name__ == "__main__":
    main()
