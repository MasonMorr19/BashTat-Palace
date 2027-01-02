"""Build the one data file BashTat Explorer reads, from all four palaces.

    python tools/build_explorer.py           # write explorer/data.js and web/bashtat.html
    python tools/build_explorer.py --check   # fail if explorer/data.js is out of date (CI)

Sources (read only, never edited here):
- Tatar:   palaces/tatar/tatar_db.json + app/data/tatar (build_tatar_mind.py)
- Bashkir: app/data/bashkir (build_bashkir_mind.py), palaces/bashkir/app/audio_bak/index.json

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

if __package__:
    from . import nature_walk, occasions, selam_gaps, station_rooms
else:
    import nature_walk
    import selam_gaps
    import station_rooms
    import occasions

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "explorer" / "data.js"
RAW = "https://raw.githubusercontent.com/MasonMorr19/BashTat-Palace/main/"
BAK_AUDIO = "palaces/bashkir/app/audio_bak/"
TAT_AUDIO = "palaces/tatar/audio_tat/"
TR_AUDIO = "palaces/turkish/audio_tr/"

VOWELS = set("аәеёиоөуүыэюяАӘЕЁИОӨУҮЫЭЮЯ" "aeıioöuüâîûAEIİOÖUÜÂÎÛ")  # Cyrillic + Turkish Latin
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
    return loci_palace("bashkir", "Bashkir palace", "Башҡорт", "app/data/bashkir/", BAK_AUDIO)


def turkish():
    """Turkish Mind (Gül): same loci/words format as the Bashkir app, kept in app/data/turkish."""
    return loci_palace("turkish", "Turkish palace", "Türkçe", "app/data/turkish/", TR_AUDIO)


def loci_palace(pid, title, native, data, audio):
    """A palace in the enhanced-app format: loci.json (stations) + words.json ("bashkir" = the word)."""
    loci = read(data + "loci.json")
    words = read(data + "words.json")
    clips = read(audio + "index.json")
    known = {w["bashkir"]: w for w in words}

    def card(w):
        mp = w.get("memory_palace", {})
        k = clip_key(w["bashkir"])
        return {
            "w": w["bashkir"], "en": w.get("english", ""), "ipa": w.get("ipa", ""),
            "pos": w.get("pos", ""), "beats": beats(w["bashkir"]),
            "note": mp.get("mnemonic", ""), "clip": k if k in clips else "",
        }

    places = pook(pid)
    wings = []
    for name, loc in loci.items():
        stations = []
        for s in loc.get("stations", []):
            # A word can belong to several stops even though it only has one home locus.
            mine = [card(known[x]) for x in s.get("words", []) if x in known]
            listed = [x for x in s.get("words", []) if x not in known]
            stations.append({
                "id": s["id"], "title": s.get("display_name") or s.get("name", ""),
                "intro": s.get("opening_meditation", ""), "outro": s.get("closing_meditation", ""),
                "words": mine,
                **({"story": {**s["story"], "clip": clip_key(s["story"]["tt"])
                              if clip_key(s["story"]["tt"]) in clips else ""}} if s.get("story") else {}),
                "more": [{"w": x, "beats": beats(x), "clip": clip_key(x) if clip_key(x) in clips else ""}
                         for x in listed],
            })
        desc = loc.get("description", {})
        wings.append({
            "id": loc["id"], "name": loc.get("display_name", name), "symbol": loc.get("symbol", ""),
            "about": desc.get("long") or desc.get("short", ""), "stations": stations,
            "pook": [x for x in places if x["locus"] in (loc["id"], name)],
        })
    return {"id": pid, "name": title, "native": native, "clipBase": audio, "wings": wings}


def pook(palace):
    """Pook (small real places inside a locus, three rooms each) from app/data/<palace>/pook.json."""
    clips = read_opt(ROOT / CLIP_INDEX[palace] / "index.json") if palace in CLIP_INDEX else {}
    out = []
    for x in read_opt(ROOT / "app" / "data" / palace / "pook.json").get("pook", []):
        has = lambda t: clip_key(t) if clip_key(t) in clips else ""  # noqa: E731
        rooms = [{**r, "beats": beats(r["word"]), "clip": has(r["word"]), "sclip": has(r["sentence"]),
                  "words_en": [{**w, "clip": has(w["w"])} for w in r.get("words_en", [])],
                  "sentences": [{**s, "clip": has(s["t"])} for s in r.get("sentences", [])]}
                 for r in x["rooms"]]
        out.append({**x, "rooms": rooms})
    return out


def tatar():
    db = read("palaces/tatar/tatar_db.json")
    loci = read("app/data/tatar/loci.json")
    vault = {s["id"]: s for s in db["palace"]["stations"]}
    words = {w["bashkir"]: w for w in read("app/data/tatar/words.json")}
    exprs = {e["tt"]: e for e in db["vocab"]["expressions"]}
    idx = ROOT / TAT_AUDIO / "index.json"
    clips = json.loads(idx.read_text(encoding="utf-8")) if idx.is_file() else {}

    def card(word):
        v = words[word]
        return {"w": word, "en": v["english"], "pos": v["pos"],
                "beats": beats(word), "note": v["memory_palace"]["mnemonic"],
                "clip": clip_key(word) if clip_key(word) in clips else ""}

    places = pook("tatar")
    wings = []
    for loc in loci.values():
        zone = loc["display_name"]
        stations = []
        for stop in loc["stations"]:
            # Extra scenes have a study cue but no invented Vault drills or seals.
            s = vault.get(stop["id"], {})
            title = f'{s["locus"]} · {s.get("locus_en", "")}' if s else stop["display_name"]
            stations.append({
                "id": stop["id"], "title": title,
                "intro": s.get("note", "") if s else stop["opening_meditation"], "outro": "",
                "words": [card(w) for w in stop["words"]],
                "lines": [{"tt": x, "en": exprs.get(x, {}).get("en", ""), "beats": beats(x),
                           "clip": recorded("tatar", x)} for x in s.get("expressions", [])],
                "listen": s.get("listen", {}), "speak": s.get("speak", {}),
                "seal": s.get("seal", {}), "more": [],
            })
        wings.append({"id": "zone_" + clip_key(zone)[:8], "name": zone, "symbol": "", "about": "",
                      "stations": stations, "pook": [x for x in places if x["locus"] == zone]})
    return {
        "id": "tatar", "name": "Tatar palace", "native": "Татар",
        "clipBase": TAT_AUDIO, "route": db["palace"].get("route", ""), "wings": wings,
    }


VERBLAB_KEEP = ("verbs", "chains", "rulesRef", "endingsRef", "qaBank", "verbPairs")
TV_KEEP = ("name", "group", "lang", "stream", "site", "status", "description")


def verblab():
    """The Tatar Verb Lab pieces the browser page shows (app/data/tatar/verblab.json)."""
    v = read(ROOT / "app" / "data" / "tatar" / "verblab.json")
    out = {k: v.get(k, []) for k in VERBLAB_KEEP}
    keep = ("id", "inf", "pre", "stem", "vstem", "pres", "back", "en", "aux", "kw", "sc", "cat", "bk", "bn", "gloss", "ctype")
    out["conj"] = [{k: x[k] for k in keep if x.get(k) not in (None, "")} | {"back": x["back"]}
                   for x in read(ROOT / "app" / "data" / "tatar" / "verbs.json")["verbs"]]
    g = read(ROOT / "app" / "data" / "tatar" / "guide.json")
    out["guide"] = {k: g[k] for k in ("pronounCases", "caseWords", "dative", "caseDrills", "conjunctions",
                                      "degrees", "cardinals", "ordinals", "days", "caseNames", "sentences")}
    return out


def media():
    """Radio stations and podcasts found and checked on the PC by tools/find_media.py
    (app/data/world/media_found.json), trimmed for the page: 3 newest episodes a podcast."""
    m = read_opt(ROOT / "app" / "data" / "world" / "media_found.json")
    radio = [{k: r.get(k, "") for k in ("name", "lang", "url", "homepage", "country", "codec", "bitrate", "tags", "flag")}
             for r in m.get("radio", [])]
    pods = [{"title": x.get("title", ""), "author": x.get("author", ""), "lang": x.get("lang", ""), "page": x.get("page", ""),
             "about": (x.get("about") or "")[:240], "flag": x.get("flag", ""),
             "episodes": [{k: e.get(k, "") for k in ("title", "date", "url")} for e in x.get("episodes", [])[:3]]}
            for x in m.get("podcasts", [])]
    return {"checked": m.get("checked", ""), "radio": radio, "podcasts": pods}


def rooms():
    """Data for rooms moved from the Streamlit app: the Turkish verb sheets and songs
    (app/data/turkish/verbs.json, songs.json) and the Bashkir alphabet (golden_light_data.json)."""
    tr_verbs = read_opt(ROOT / "app" / "data" / "turkish" / "verbs.json")
    songs = read_opt(ROOT / "app" / "data" / "turkish" / "songs.json")
    gl = read_opt(ROOT / "app" / "data" / "bashkir" / "golden_light_data.json")
    abc = gl.get("alphabet", {})
    epic = read_opt(ROOT / "app" / "data" / "bashkir" / "ural_batyr_epic.json")
    ba_verbs = read_opt(ROOT / "app" / "data" / "bashkir" / "verbs.json")  # tools/bashkir_verbs.py
    return {"trVerbs": {"filled": tr_verbs.get("filled", 0), "verbs": tr_verbs.get("verbs", [])},
            "baVerbs": {"filled": ba_verbs.get("filled", 0), "verbs": ba_verbs.get("verbs", [])},
            "trios": read_opt(ROOT / "app" / "data" / "shared" / "verb_trios.json").get("trios", []),  # ↔️ Side by side
            "routes": read_opt(ROOT / "app" / "data" / "shared" / "perch_routes.json").get("routes", []),  # 🥾 Walk-through
            "talks": read_opt(ROOT / "app" / "data" / "shared" / "talks.json").get("talks", []),  # 👥 Conversations
            "pins": {k: v for k, v in read_opt(ROOT / "app" / "data" / "shared" / "perch_pins.json").items() if k != "about"},  # 📍 Perch map
            "seasons": read_opt(ROOT / "app" / "data" / "shared" / "seasons.json").get("seasons", []),
            "songs": songs.get("songs", []),
            "alphabet": {k: abc.get(k) for k in ("description", "full_alphabet", "special_letters")},
            "golden": gl.get("golden_light", {}), "independence": gl.get("independence", {}),
            "birds": read_opt(ROOT / "app" / "data" / "bashkir" / "four_birds.json"),
            "epic": epic,
            "practice": read_opt(ROOT / "app" / "data" / "shared" / "practice.json"),
            "selam": selam(),
            "peace": peace_gate(),
            "atlas": peace_atlas(),
            "builder": builder(),
            "lectures": read_opt(ROOT / "app" / "data" / "tatar" / "media.json") or [],
            "culture": culture(),
            "truth": {"proverbs": gl.get("proverbs") or epic.get("proverbs", []),
                      "timeline": gl.get("timeline") or epic.get("timeline", []),
                      "facts": epic.get("cultural_facts", [])}}


def builder():
    """✍️ Sentence Builder (Bashkort Mind): the first 5 patterns and the word bank, sorted the way the
    Streamlit room sorts it (part of speech, then OCM code, then keywords). Each word carries its clip key."""
    pat = read_opt(ROOT / "app" / "data" / "bashkir" / "patterns.json") or {}
    words = read_opt(ROOT / "app" / "data" / "bashkir" / "words.json") or []
    clips = read_opt(ROOT / BAK_AUDIO / "index.json") or {}
    span = lambda *r: {str(c) for a, b in r for c in range(a, b + 1)}
    ocm = [("🌿 Nature", span((131, 139), (221, 259))), ("🎭 Culture", span((530, 587))),
           ("👨‍👩‍👧 People", span((591, 629))), ("🛕️ Places", span((361, 369), (481, 489)) | {"131", "784"})]
    kw = [("🌿 Nature", "тау ҡояш ай йондоҙ һыу йылға күл диңгеҙ урман ағас сәскә үлән ҡош айыу бүре ҡуй ат һыйыр балыҡ йылан ел ҡар боҙ ямғыр болот көн төн яҙ йәй көҙ ҡыш таш туфраҡ ер нур",
           "sun moon star water river lake tree forest bird animal wolf bear fish horse cow sheep snow rain wind day night spring summer autumn winter flower grass mountain stone earth sky"),
          ("🎭 Culture", "байрам сабантуй туй йола әкиәт риүәйәт йыр моң бейеү ҡурай думбыра ҡубыҙ бал ҡымыҙ буҙа икмәк ит аш сәй тирмә биҙәк ойма көрәш уйын дин мәсьет театр",
           "festival wedding song dance music honey kumis bread meat tea food tradition legend tale story holiday craft art ornament religion"),
          ("👨‍👩‍👧 People", "ата әсә бала ҡыҙ егет бабай өләсәй туғандар ғаилә халыҡ милләт дуҫ ҡунаҡ уҡытыусы эшсе оҫта батыр граждан президент",
           "father mother child girl boy grandfather grandmother family relative people nation friend guest teacher worker hero citizen president"),
          ("🛕️ Places", "Өфө Башҡортостан ҡала урам мәйҙан өй йорт мәктәп завод магазин банк почта ил дәүләт республика Ағиҙел Шүлгәнташ Ямантау Иремәл Бижбуляк Белорет",
           "city street square house home school factory shop bank post country state republic capital village ufa bashkortostan")]
    order = ["👥 Pronouns", "🌿 Nature", "🎭 Culture", "👨‍👩‍👧 People", "🛕️ Places", "💭 Concepts", "🎬 Verbs", "📍 Adjectives", "🔢 Numbers"]
    bank = {k: [] for k in order}
    for w in words:
        pos, ba, en = (w.get("pos") or "noun").lower(), w["bashkir"], (w.get("english") or "").lower()
        codes = (w.get("cultural_context") or {}).get("ocm_codes", [])
        pos_cat = {"pronoun": "👥 Pronouns", "verb": "🎬 Verbs", "adjective": "📍 Adjectives", "adj": "📍 Adjectives",
                   "number": "🔢 Numbers", "numeral": "🔢 Numbers"}.get(pos)
        cat = pos_cat
        if not cat and pos == "noun":
            cat = next((name for c in codes for name, s in ocm if c in s), None)
            if not cat:
                cat = next((name for name, b, e in kw if any(k in ba for k in b.split()) or any(k in en for k in e.split())), "💭 Concepts")
        cat = cat or "💭 Concepts"
        if all(x["w"] != ba for x in bank[cat]):
            k = clip_key(ba)
            bank[cat].append({"w": ba, "en": w.get("english", "?"), "clip": k if k in clips else ""})
    return {"patterns": pat.get("patterns", [])[:5], "bank": [[k, v] for k, v in bank.items() if v]}


def pics():
    """Every picture the painter knows (app/data/paint/prompts.json), with the kept versions on disk
    (palaces/<palace>/pictures/<id>.vN.jpg) and the one shown now, for Settings > Pictures."""
    items = read_opt(ROOT / "app" / "data" / "paint" / "prompts.json").get("items", [])
    out = []
    for it in items:
        d = ROOT / "palaces" / it["palace"] / "pictures"
        vs = sorted(int(m.group(1)) for f in d.glob(it["id"] + ".v*.jpg")
                    if (m := re.fullmatch(re.escape(it["id"]) + r"\.v(\d+)\.jpg", f.name)))
        shown = read_opt(d / "index.json").get(it["id"], {}).get("shown", 0)
        out.append({"id": it["id"], "palace": it["palace"], "title": it["title"], "locus": it.get("locus", ""),
                    "has": (d / (it["id"] + ".jpg")).is_file(), "versions": vs, "shown": shown})
    return out


def peace_gate():
    """The Peace Gate (app/data/shared/peace_gate.json): four doors, each with the clip key for
    its word and example when this palace has them recorded."""
    d = read_opt(ROOT / "app" / "data" / "shared" / "peace_gate.json")
    maps = {}
    for x in d.get("doors", []):
        p = x.get("palace")
        if p:
            m = maps.setdefault(p, clip_map(p))
            x["clip"] = m.get(norm(x["w"]), "")
            x["exclip"] = m.get(norm(x["ex"]), "")
            x["rootclip"] = m.get(norm(x["root"]), "")
    assert not d or len(d["doors"]) == 4, "the Peace Gate has four doors"
    return d


def peace_atlas():
    """☮️ Peace atlas (app/data/shared/peace_atlas.json): the places, the peace-word family and each
    language's word for peace with its clip (the Peace Gate's doors; Russian from the atlas file).
    The page finds each walk's closing word itself, from the walks in this file."""
    a = read_opt(ROOT / "app" / "data" / "shared" / "peace_atlas.json")
    if not a:
        return {}
    gate = {d["palace"]: d for d in peace_gate().get("doors", []) if d.get("palace")}
    words = {p: {"w": d["w"], "en": "peace", "clip": d.get("clip", "")} for p, d in gate.items()}
    ru = a["russian_peace"]
    words["russian"] = {"w": ru["w"], "en": ru["en"], "clip": clip_map("russian").get(norm(ru["w"]), "")}
    assert all(x["clip"] for x in words.values()), "every language's word for peace needs a recording"
    return {"about": a["about"], "family": a["family"], "peace": words, "places": a["places"]}


def selam():
    """📗 Сәлам course (Tatar Mind): our drills in the order of the school course (app/data/tatar/selam.json),
    with the beats of each word added, as the Streamlit room shows them."""
    sd = read_opt(ROOT / "app" / "data" / "tatar" / "selam.json") or {}
    for m in sd.get("modules", []):
        for les in m.get("lessons", []):
            for w in les.get("words", []):
                w["beats"] = beats(w["tt"])
            for f in les.get("frames", []):
                f["gap"], f["word"] = selam_gaps.gap(f["tt"])
    return sd


def culture():
    """📖 Cultural Context (Bashkort Mind): each word's OCM codes, significance, sources and any
    sensitivity note (palaces/bashkir words.json + ocm_mapping.json), as the Streamlit room reads them."""
    ocm = read_opt(ROOT / "app" / "data" / "bashkir" / "ocm_mapping.json")
    words = read_opt(ROOT / "app" / "data" / "bashkir" / "words.json") or []
    to_ocm = ocm.get("bashkir_to_ocm", {})
    out = []
    for w in words:
        c = w.get("cultural_context", {})
        codes = sorted({str(x) for x in to_ocm.get(w["bashkir"], []) + c.get("ocm_codes", [])})
        out.append({"w": w["bashkir"], "en": w.get("english", ""), "codes": codes, "own": [str(x) for x in c.get("ocm_codes", [])],
                    "sig": c.get("significance", ""), "src": c.get("sources", []), "sens": c.get("sensitivity", {})})
    return {"labels": ocm.get("ocm_labels", {}), "groups": ocm.get("thematic_groups", {}), "words": out}


def tv():
    """Channel cards: each palace's own, plus World TV (app/data/*/channels.json)."""
    out = {}
    for name in ("bashkir", "tatar", "turkish", "world"):
        cards = read_opt(ROOT / "app" / "data" / name / "channels.json") or []
        out[name] = [{k: c.get(k, "") for k in TV_KEEP} for c in cards]
    return out


CLIP_INDEX = nature_walk.AUDIO


def clip_map(palace):
    """{tidied text: clip key} for every clip recorded for this palace (its index.json), so the
    page can play a real recording wherever a text has one (verb forms, grammar, sentences...)."""
    idx = read_opt(ROOT / CLIP_INDEX[palace] / "index.json")
    have = {f.stem for f in (ROOT / CLIP_INDEX[palace]).glob("*.mp3")}
    out = {}
    for k, v in sorted(idx.items()):
        text = v.get("text") if isinstance(v, dict) else v
        if text and k in have:
            out[norm(text)] = k
    return out


def recorded(palace, text):
    k = clip_key(text)
    return k if (ROOT / CLIP_INDEX[palace] / f"{k}.mp3").is_file() else ""


def places():
    """Map points for each palace: Bashkir cities + landmarks from golden_light_data.json (the
    enhanced app's Geography room), Tatar towns from app/data/tatar/places.json."""
    geo = read(ROOT / "app" / "data" / "bashkir" / "golden_light_data.json")["geography"]
    bak = [{"name": c["name"], "native": c.get("bashkir", ""), "lat": c["lat"], "lon": c["lon"],
            "kind": "landmark" if c in geo.get("landmarks", []) else "city", "icon": c.get("icon", ""),
            "note": c.get("description") or c.get("type", "")}
           for c in geo.get("cities", []) + geo.get("landmarks", []) if "lat" in c and "lon" in c]
    tat = read(ROOT / "app" / "data" / "tatar" / "places.json")["places"]
    for pal, pts in (("bashkir", bak), ("tatar", tat)):
        pts += [{"name": x["en"], "native": x["name"], "lat": x["lat"], "lon": x["lon"], "kind": "pook",
                 "icon": "🏡", "note": " ".join(x["facts"][:1])} for x in pook(pal) if x.get("lat") is not None]
    tur = [{"name": x["en"], "native": x["name"], "lat": x["lat"], "lon": x["lon"], "kind": "pook",
            "icon": "🏡", "note": " ".join(x["facts"][:1])} for x in pook("turkish") if x.get("lat") is not None]
    return {"bashkir": bak, "tatar": tat, "turkish": tur}


OTHER = {"bashkir": "tatar", "tatar": "bashkir"}


def glosses(palace):
    """English meanings we already hold for a palace's words: open lexicon + the palace's own words."""
    out = {}
    for e in read_opt(ROOT / "app" / "data" / palace / "lexicon.json").get("entries", []):
        out.setdefault(e["w"].lower(), e["en"])
    for w in read_opt(ROOT / "app" / "data" / palace / "words.json") or []:
        if w.get("english"):
            out.setdefault(norm(w["bashkir"]).lower(), w["english"])
    for e in my_words(palace):
        out.setdefault(norm(e["w"]).lower(), e["en"])
    return out


MINE_SOURCE = {"name": "Your word inbox (inbox/<palace>.tsv or ➕ Add word, imported by tools/import_words.py)",
               "licence": "yours", "url": ""}


def my_words(palace):
    """Words you added yourself (app/data/<palace>/my_words.json)."""
    return read_opt(ROOT / "app" / "data" / palace / "my_words.json").get("entries", [])


def open_data(palace):
    """Open lexicon + example sentences (tools/import_open.py), compact for the page:
    entries [w, en, pos, src, via], sentences [t, en, url, src, twin], sources {key: {name, licence, url}}.
    Words that only the OTHER palace has a meaning for borrow it through their Apertium twin
    (src "twin", via = the twin word), marked unchecked on the page."""
    lex = read_opt(ROOT / "app" / "data" / palace / "lexicon.json")
    ex = read_opt(ROOT / "app" / "data" / palace / "examples.json")
    twins = read_opt(ROOT / "app" / "data" / "net" / "twins.json")
    sources = {**lex.get("sources", {}), **ex.get("sources", {})}
    yours = my_words(palace)
    texts = read_opt(ROOT / "app" / "data" / palace / "texts.json")   # open texts only (tools/corpus.py)
    title = {t["id"]: t["title"] for t in texts.get("texts", [])}
    if texts.get("texts"):
        sources["text"] = {"name": "Your open texts (corpus/open, 📚 Text hunt)", "licence": "see each text", "url": ""}
    entries = [[e["w"], e["en"], "", "mine", e["src"]] for e in yours]
    entries += [[e["w"], e["en"], e.get("pos", ""), e["src"], ""] for e in lex.get("entries", [])]
    if yours:
        sources["mine"] = MINE_SOURCE
    have = {e[0].lower() for e in entries} | set(glosses(palace))
    if palace not in OTHER:  # the Bashkir-Tatar twins file has no Turkish side
        twins = {}
    other = glosses(OTHER[palace]) if palace in OTHER else {}
    side = 0 if palace == "tatar" else 1
    for pair in twins.get("pairs", []):
        mine, theirs, pos = pair[side], pair[1 - side], pair[2]
        if mine.lower() not in have and theirs.lower() in other:
            entries.append([mine, other[theirs.lower()], pos, "twin", theirs])
            have.add(mine.lower())
    if twins and any(e[3] == "twin" for e in entries):
        sources["twin"] = twins["source"]
    sentences = ([[e["sentence"], e.get("sentence_en", ""), "", "mine", ""] for e in yours if e.get("sentence")] +
                 [[s, "", "", "text", title.get(tid, tid)] for s, tid in texts.get("sentences", [])] +
                 [[x["t"], x["en"], x.get("url", ""), x["src"], x.get("twin", "")] for x in ex.get("sentences", [])])
    return {"entries": entries,
            "sentences": sentences,
            "occasions": occasions.index(sentences),  # {occasion id: [sentence numbers]} (tools/occasions.py)
            "texts": texts.get("texts", []),
            "mine": [{k: e[k] for k in ("w", "en", "src", "added", "place", "room", "sentence", "sentence_en", "twins") if k in e}
                     for e in yours],
            "sources": sources}


def read_opt(path):
    return read(path) if path.is_file() else {}


def add_nature(palaces, clips):
    """Share the same visual route while keeping progress unique to each language."""
    words, places = nature_walk.load()
    own = loci_palace("russian", "Russian palace", "Русский", "app/data/russian/", CLIP_INDEX["russian"])
    partners = nature_walk.companions()
    for w in own["wings"]:           # Russian needs no syllable beats: the stressed spelling is on the card
        for s in w["stations"]:
            for x in s["words"]:
                x["beats"], x["ipa"] = x["ipa"], ""
                row = partners.get(x["w"], {})
                x["peers"] = [[o, row[o], clips[o].get(norm(row[o]), ""), int(nature_walk.sure(row, o))]
                              for o in ("bashkir", "tatar", "turkish") if row.get(o)]
    palaces.append(own)
    for palace in palaces:
        lang = palace["id"]
        wings = {}
        for route, (name, symbol) in nature_walk.ROUTES.items():
            wings[route] = {"id": route, "name": name, "symbol": symbol, "illustrated": True,
                            "about": f"{sum(p['walk'] == route for p in places)} {'real places' if route in nature_walk.REAL else 'imagined Perches'}, seven pictures each, two words a picture. "
                                     "Follow the same pictures in four languages.",
                            "stations": [], "pook": []}
            palace["wings"].append(wings[route])
        for place in places:
            wing = wings[place["walk"]]
            sid = f'{lang}_{place["walk"]}_{place["id"]}'
            cards = []
            for room in place["rooms"]:
                for concept in room["words"]:
                    entry = words[concept]
                    term = entry[lang]
                    cards.append({"w": term, "en": concept, "clip": clips[lang].get(term, ""),
                                  "beats": term if lang == "russian" else beats(term),
                                  "note": nature_walk.note(entry)})
            wing["stations"].append({"id": sid, "title": place["name"], "words": cards,
                                     "nature": place["id"], "more": []})
            wing["pook"].append({"id": place["id"], "name": place["name"], "station": sid,
                                 "rooms": place["rooms"]})
    return words


def build():
    palaces = [bashkir(), tatar(), turkish()]
    clips = {p: clip_map(p) for p in CLIP_INDEX}
    nature = add_nature(palaces, clips)
    for p in palaces:  # seven pictures at a station, two of its words each (tools/station_rooms.py)
        seven = station_rooms.load(p["id"])
        for w in p["wings"]:
            for s in w["stations"]:
                if s["id"] in seven:
                    s["rooms"] = [{"zoom": r["zoom"], "words": r["words"]} for r in seven[s["id"]]]
    data = {"app": "BashTat", "raw": RAW, "palaces": palaces, "verblab": verblab(), "tv": tv(), "media": media(), "rooms": rooms(), "pics": pics(),
            "places": places(), "clips": clips, "nature": nature,
            "comparisons": nature_walk.comparisons(),
            "practiceLines": {lang: {en: nature_walk.dialogue(lang, row[lang]) for en, row in nature.items()}
                              for lang in CLIP_INDEX},
            "open": {p: open_data(p) for p in CLIP_INDEX},
            "endings": read_opt(ROOT / "app" / "data" / "shared" / "endings.json"),
            "rugrammar": read_opt(ROOT / "app" / "data" / "russian" / "grammar.json"),
            "occasionNames": [list(x) for x in occasions.labels()],  # in display order
            "loudness": (read_opt(ROOT / "app" / "data" / "shared" / "loudness.json") or {}).get("gainDb", {})}
    body = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    body = body.replace("</", "<\\/")  # safe to inline in a <script> (Streamlit)
    return "// Made by tools/build_explorer.py from the palaces. Do not edit by hand.\n" \
           f"window.BASHTAT = {body};\n"


def inline_page(hosted=True):
    """explorer/index.html with style.css, data.js and app.js put inside it: ONE self-contained
    file. hosted=True: clips come from the public repo (Streamlit). hosted=False: the
    downloadable bashtat.html, which looks for clips next to itself (palaces/...) first,
    then online. Checked by tests/test_explorer.py."""
    here = ROOT / "explorer"
    html = (here / "index.html").read_text(encoding="utf-8")
    # The companion is a sibling file only in the local Explorer.
    html = html.replace('  <p class="small"><a href="field-notes.html" target="_blank" rel="noopener">Field notes</a> · Local media</p>\n', "")
    flag = "window.BASHTAT_HOSTED = true;" if hosted else 'window.BASHTAT_CLIPROOT = "";'
    parts = {
        '<link rel="stylesheet" href="style.css">': "<style>\n" + (here / "style.css").read_text(encoding="utf-8") + "\n</style>",
        '<script src="data.js"></script>': "<script>\n" + flag + "\n"
                                           + (here / "data.js").read_text(encoding="utf-8") + "\n</script>",
        '<script src="verbs.js"></script>': "<script>\n" + (here / "verbs.js").read_text(encoding="utf-8") + "\n</script>",
        '<script src="cases.js"></script>': "<script>\n" + (here / "cases.js").read_text(encoding="utf-8") + "\n</script>",
        '<link rel="stylesheet" href="vendor/leaflet/leaflet.css">': "<style>\n" + (here / "vendor" / "leaflet" / "leaflet.css").read_text(encoding="utf-8") + "\n</style>",
        '<script src="vendor/leaflet/leaflet.js"></script>': "<script>\n" + (here / "vendor" / "leaflet" / "leaflet.js").read_text(encoding="utf-8") + "\n</script>",
        '<script src="map/volga-map.js"></script>': "<script>\n" + (here / "map" / "volga-map.js").read_text(encoding="utf-8") + "\n</script>",
        '<script src="map/world-map.js"></script>': "<script>\n" + (here / "map" / "world-map.js").read_text(encoding="utf-8") + "\n</script>",
        '<script src="map.js"></script>': "<script>\n" + (here / "map.js").read_text(encoding="utf-8") + "\n</script>",
        '<script src="app.js"></script>': "<script>\n" + (here / "app.js").read_text(encoding="utf-8") + "\n</script>",
    }
    for tag, inline in parts.items():
        if tag not in html:
            raise RuntimeError(f"explorer/index.html no longer has {tag!r}; update inline_page()")
        html = html.replace(tag, inline)
    return html


def map_page(palace="bashkir"):
    """A small self-contained page with only the offline map (Leaflet + Natural Earth outlines +
    both palaces' places), for the Streamlit rooms. Same files as the browser app's Map tab."""
    here = ROOT / "explorer"
    pts = json.dumps(places(), ensure_ascii=False, sort_keys=True).replace("</", "<\\/")

    def text(*p):
        return (here.joinpath(*p)).read_text(encoding="utf-8")
    return ("<!doctype html><html><head><meta charset='utf-8'><style>\n" + text("vendor", "leaflet", "leaflet.css") +
            "\n" + text("style.css") + "\nbody{margin:0;background:transparent}#map{height:540px}</style></head><body>"
            "<div id='map'></div><div class='places' id='list'></div>"
            "<script>\n" + text("vendor", "leaflet", "leaflet.js") + "\n</script><script>\n" + text("map", "volga-map.js") +
            "\n</script><script>\n" + text("map.js") + "\n</script><script>\nvar P = " + pts + ", H = " + json.dumps(palace) + ";\n"
            "document.getElementById('list').innerHTML = P[H].map(function (pl, i) { var b = document.createElement('button');"
            " b.dataset.mplace = H + ':' + i; b.textContent = (pl.icon ? pl.icon + ' ' : '') + (pl.native || pl.name) + ' · ' + pl.name;"
            " return b.outerHTML; }).join('');\n"
            "BashTatMap.draw(document.getElementById('map'), {palace: H, places: P});\n"
            "document.addEventListener('click', function (e) { var t = e.target.closest('[data-say]'); if (!t || !window.speechSynthesis) return;"
            " var u = new SpeechSynthesisUtterance(t.dataset.say); u.lang = 'ru-RU'; speechSynthesis.cancel(); speechSynthesis.speak(u); });\n"
            "</script></body></html>")


WEB = ROOT / "web" / "bashtat.html"


def study_zip() -> bytes:
    """bashtat.html plus every recorded clip, in the folders the page looks in.
    Unzip anywhere and open bashtat.html: it plays clips with no internet."""
    import io
    import zipfile

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:  # mp3s don't shrink
        z.writestr("BashTat/bashtat.html", inline_page(hosted=False))
        z.write(ROOT / "web" / "net.html", "BashTat/net.html")  # the 🕸️ Net Explorer room opens it
        for base in CLIP_INDEX.values():
            for f in sorted((ROOT / base).glob("*.mp3")):
                z.write(f, "BashTat/" + base + f.name)
        for f in sorted((nature_walk.SOURCE / "pictures").glob("russian-*.jpg")):
            if ".v" not in f.name:
                z.write(f, "BashTat/palaces/russian/pictures/" + f.name)
    return buf.getvalue()


def main():
    text = build()
    if "--check" in sys.argv:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != text:
            sys.exit("explorer/data.js is out of date: run python tools/build_explorer.py")
        if not WEB.is_file() or WEB.read_text(encoding="utf-8") != inline_page(hosted=False):
            sys.exit("web/bashtat.html is out of date: run python tools/build_explorer.py")
        print("explorer/data.js and web/bashtat.html match the four palaces")
        return
    OUT.write_text(text, encoding="utf-8")
    WEB.parent.mkdir(exist_ok=True)
    WEB.write_text(inline_page(hosted=False), encoding="utf-8")
    d = json.loads(text.split("=", 1)[1].rstrip(";\n"))
    for p in d["palaces"]:
        n = sum(len(s["words"]) for w in p["wings"] for s in w["stations"])
        c = sum(1 for w in p["wings"] for s in w["stations"] for x in s["words"] if x["clip"])
        print(f'{p["id"]}: {len(p["wings"])} wings, {n} word cards, {c} with a recorded clip')


if __name__ == "__main__":
    main()
