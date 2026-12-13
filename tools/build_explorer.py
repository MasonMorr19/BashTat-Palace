"""Build the one data file BashTat Explorer reads, from both palaces.

    python tools/build_explorer.py           # write explorer/data.js
    python tools/build_explorer.py --check   # fail if explorer/data.js is out of date (CI)

Sources (read only, never edited here):
- Tatar:   palaces/tatar/tatar_db.json   (made from the Tatar Vault by palaces/tatar/tools/vault.py)
- Bashkir: palaces/bashkir/app/data/loci.json and words.json, palaces/bashkir/app/audio_bak/index.json

The same data.js feeds the page you open on your computer and the Streamlit app
(streamlit_app.py inlines it), so the two cannot drift apart. No dates, sorted
keys: running it twice gives the same bytes.
"""
import hashlib
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "explorer" / "data.js"
RAW = "https://raw.githubusercontent.com/MasonMorr19/BashTat-Palace/main/"
BAK_AUDIO = "palaces/bashkir/app/audio_bak/"
TAT_AUDIO = "palaces/tatar/audio_tat/"

VOWELS = set("аәеёиоөуүыэюяАӘЕЁИОӨУҮЫЭЮЯ")
SIGNS = set("ьъЬЪ")
GLIDES = set("уүУҮ")


def norm(text):
    return unicodedata.normalize("NFC", " ".join(str(text).split()))


def clip_key(text):
    """Same key as palaces/bashkir/tools/bashkir_voice/make_audio_bak.py."""
    return hashlib.md5(norm(text).encode("utf-8")).hexdigest()


def beats(word):
    """Split a Bashkir or Tatar word or line into spoken beats, e.g. рәхмәт -> рәх-мәт.

    Rule (Turkic syllables are V, CV, VC, CVC, CVCC): one consonant between two
    vowels starts the next beat; of two or more, the last one does. Soft and
    hard signs stay with the letter before them. у/ү right after a vowel is the
    glide w, a consonant (тау, һау, ауыл -> а-уыл); found by hunting counterexamples.
    Hyphens become spaces; punctuation stays where it is (Исәнме(сез)!).
    Automatic: you can correct any split by ear later.
    """
    out = []
    for part in norm(word).replace("-", " ").split(" "):
        if part:
            out.append(re.sub(r"[^\W\d_]+", lambda m: _beats_run(m.group(0)), part))
    return " ".join(out)


def _beats_run(run):
    """Beats for one run of letters."""
    idx = [i for i, ch in enumerate(run)
           if ch in VOWELS and not (ch in GLIDES and i and run[i - 1] in VOWELS)]
    if len(idx) < 2:
        return run
    cuts = []
    for a, b in zip(idx, idx[1:]):
        cons = [i for i in range(a + 1, b) if run[i] not in SIGNS]
        cuts.append(cons[-1] if cons else b)  # last consonant opens the next beat
    pieces, start = [], 0
    for c in cuts:
        pieces.append(run[start:c])
        start = c
    pieces.append(run[start:])
    return "-".join(pieces)


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def bashkir():
    loci = read("palaces/bashkir/app/data/loci.json")
    words = read("palaces/bashkir/app/data/words.json")
    clips = read(BAK_AUDIO + "index.json")
    known = {w["bashkir"]: w for w in words}

    def card(w):
        mp = w.get("memory_palace", {})
        k = clip_key(w["bashkir"])
        return {
            "w": w["bashkir"], "en": w.get("english", ""), "ipa": w.get("ipa", ""),
            "pos": w.get("pos", ""), "beats": beats(w["bashkir"]),
            "note": mp.get("mnemonic", ""), "clip": k if k in clips else "",
        }

    wings = []
    for name, loc in loci.items():
        stations = []
        for s in loc.get("stations", []):
            mine = [card(w) for w in words if w.get("memory_palace", {}).get("locus") == name]
            listed = [x for x in s.get("words", []) if x not in known]
            stations.append({
                "id": s["id"], "title": s.get("display_name") or s.get("name", ""),
                "intro": s.get("opening_meditation", ""), "outro": s.get("closing_meditation", ""),
                "words": mine,
                "more": [{"w": x, "beats": beats(x), "clip": clip_key(x) if clip_key(x) in clips else ""}
                         for x in listed],
            })
        desc = loc.get("description", {})
        wings.append({
            "id": loc["id"], "name": loc.get("display_name", name), "symbol": loc.get("symbol", ""),
            "about": desc.get("long") or desc.get("short", ""), "stations": stations,
        })
    return {
        "id": "bashkir", "name": "Bashkir palace", "native": "Башҡорт",
        "clipBase": BAK_AUDIO, "wings": wings,
    }


def tatar():
    db = read("palaces/tatar/tatar_db.json")
    nouns = {n["s"]: n for n in db["vocab"]["nouns"]}
    verbs = {v["inf"]: v for v in db["vocab"]["verbs"]}
    exprs = {e["tt"]: e for e in db["vocab"]["expressions"]}
    idx = ROOT / TAT_AUDIO / "index.json"
    clips = json.loads(idx.read_text(encoding="utf-8")) if idx.is_file() else {}

    def card(word):
        v = nouns.get(word) or verbs.get(word) or {}
        return {"w": word, "en": v.get("en", ""), "pos": "verb" if word in verbs else "noun",
                "beats": beats(word), "note": v.get("note", ""),
                "clip": clip_key(word) if clip_key(word) in clips else ""}

    wings, order = {}, []
    for s in db["palace"]["stations"]:
        zone = s.get("zone", "Other")
        if zone not in wings:
            wings[zone] = {"id": "zone_" + clip_key(zone)[:8], "name": zone, "symbol": "", "about": "",
                           "stations": []}
            order.append(zone)
        wings[zone]["stations"].append({
            "id": s["id"], "title": f'{s["locus"]} · {s.get("locus_en", "")}',
            "intro": s.get("note", ""), "outro": "",
            "words": [card(w) for w in s.get("vocab", [])],
            "lines": [{"tt": x, "en": exprs.get(x, {}).get("en", ""), "beats": beats(x)}
                      for x in s.get("expressions", [])],
            "listen": s.get("listen", {}), "speak": s.get("speak", {}),
            "seal": s.get("seal", {}), "more": [],
        })
    return {
        "id": "tatar", "name": "Tatar palace", "native": "Татар",
        "clipBase": TAT_AUDIO, "route": db["palace"].get("route", ""), "wings": [wings[z] for z in order],
    }


def build():
    data = {"app": "BashTat", "raw": RAW, "palaces": [bashkir(), tatar()]}
    body = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    body = body.replace("</", "<\\/")  # safe to inline in a <script> (Streamlit)
    return "// Made by tools/build_explorer.py from both palaces. Do not edit by hand.\n" \
           f"window.BASHTAT = {body};\n"


def inline_page():
    """explorer/index.html with style.css, data.js and app.js put inside it: one self-contained
    page for the app's "Offline view" room (and checked by tests/test_explorer.py)."""
    here = ROOT / "explorer"
    html = (here / "index.html").read_text(encoding="utf-8")
    parts = {
        '<link rel="stylesheet" href="style.css">': "<style>\n" + (here / "style.css").read_text(encoding="utf-8") + "\n</style>",
        '<script src="data.js"></script>': "<script>\nwindow.BASHTAT_HOSTED = true;\n"
                                           + (here / "data.js").read_text(encoding="utf-8") + "\n</script>",
        '<script src="app.js"></script>': "<script>\n" + (here / "app.js").read_text(encoding="utf-8") + "\n</script>",
    }
    for tag, inline in parts.items():
        if tag not in html:
            raise RuntimeError(f"explorer/index.html no longer has {tag!r}; update inline_page()")
        html = html.replace(tag, inline)
    return html


def main():
    text = build()
    if "--check" in sys.argv:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != text:
            sys.exit("explorer/data.js is out of date: run python tools/build_explorer.py")
        print("explorer/data.js matches both palaces")
        return
    OUT.write_text(text, encoding="utf-8")
    d = json.loads(text.split("=", 1)[1].rstrip(";\n"))
    for p in d["palaces"]:
        n = sum(len(s["words"]) for w in p["wings"] for s in w["stations"])
        c = sum(1 for w in p["wings"] for s in w["stations"] for x in s["words"] if x["clip"])
        print(f'{p["id"]}: {len(p["wings"])} wings, {n} word cards, {c} with a recorded clip')


if __name__ == "__main__":
    main()
