#!/usr/bin/env python3
"""BashTat Net: one offline graph for every Mind (Bashkort, Tatar, Turkish).

Reads the palace data and writes, never by hand:
  net/bashtat_net.json   the graph (the offline master): nodes + edges
  net/bashtat_net.cypher the same graph as Cypher MERGE statements, for Neo4j (optional)
  web/net.html           a one-file offline viewer (no internet, no server)

Nodes (id = kind:...):
  word    "<lang>:<text>"             a word in one language; palace=True if a palace station holds it
  station "st:<palace>:<locus>:<n>"   a palace station
  locus   "locus:<palace>:<locus>"
  ocm     "ocm:<code>"                an Outline of Cultural Materials theme
  root    "root:<id>"                 a root shared across languages (net/roots.json)

Edges (a -> b, kind):
  at      word -> station    the word lives at this station
  in      station -> locus
  twin    tt <-> ba, tr <-> tt   Apertium equivalents: machine data, verified=False until two sources
  theme   word -> ocm        Bashkir codes come from the palace; Tatar and Turkish codes are
                             inherited from a twin, else an identical English gloss, else the
                             station's hand-kept theme (net/station_ocm.json), and say so in 'via'
  root    word -> root       hand-kept, sourced (net/roots.json)
  cognate word <-> word        the same old word alive in two Minds (Wiktionary, verified=False)
  aspect  ru verb -> ru verb   an imperfective verb and its perfective partner
  rel     ba word -> ba word BashkortNet relations (ISA, HAS_PART ...) from the Bashkir palace; 'rel' names the type
  translation ru word -> ba/tt/tr word  the shared walks' four-language scenes
  origin  word -> older word   Wiktionary etymologies (app/data/net/etymology.json, tools/etymology.py):
                             Arabic (ar), Persian (fa), Ottoman (ota), Proto-Turkic (trk-pro) words behind
                             our words, and loans between Russian and Bashkir/Tatar/Turkish; verified=False

python3 tools/build_net.py           build
python3 tools/build_net.py --check   fail if the files are not what the build would write
"""
if __package__:
    from . import nature_walk
else:
    import nature_walk

import argparse
import csv
import html
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "app" / "data"
PALACES = [("bashkir", "ba"), ("tatar", "tt"), ("turkish", "tr")]
ALL = PALACES + (("russian", "ru"),) if isinstance(PALACES, tuple) else PALACES + [("russian", "ru")]
LANG_NAME = {"ba": "Bashkir", "tt": "Tatar", "tr": "Turkish", "tl": "Tagalog", "ru": "Russian"}
OUT_JSON = ROOT / "net" / "bashtat_net.json"
OUT_CYPHER = ROOT / "net" / "bashtat_net.cypher"
OUT_HTML = ROOT / "web" / "net.html"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def key(text):
    """Match words the way a reader would: case and stress marks ignored."""
    return re.sub(r"\s+", " ", str(text).strip().lower().replace("\u0301", ""))


def gloss_key(text):
    return re.sub(r"^(to |a |an |the )", "", key(re.sub(r"\(.*?\)", "", str(text)))).strip(" .,;")


def build(root=ROOT, origins=True):
    data = root / "app" / "data"
    nodes, edges = {}, []
    seen_edges = set()

    def node(nid, **attrs):
        if nid not in nodes:
            nodes[nid] = {"id": nid, **attrs}
        else:
            for k, v in attrs.items():
                if v and not nodes[nid].get(k):
                    nodes[nid][k] = v
        return nid

    def edge(a, b, kind, **attrs):
        sig = (a, b, kind, attrs.get("rel", ""))
        if kind in ("twin", "cognate", "aspect"):
            sig = (min(a, b), max(a, b), kind, "")
        if sig in seen_edges or a == b:
            return
        seen_edges.add(sig)
        edges.append({"a": a, "b": b, "kind": kind, **attrs})

    def word(lang, text, gloss="", palace=False):
        return node(f"{lang}:{key(text)}", kind="word", lang=lang, text=str(text).strip(), gloss=gloss or "", palace=palace)

    labels = load(data / "bashkir" / "ocm_mapping.json").get("ocm_labels", {})

    # 1. palace words, stations, loci
    words = {}
    for palace, lang in PALACES:
        loci = load(data / palace / "loci.json")
        rows = load(data / palace / "words.json")
        words[palace] = rows
        for w in rows:
            text = w.get("bashkir") or ""
            if not text.strip():
                continue
            wid = word(lang, text, w.get("english", ""), palace=True)
            nodes[wid]["palace"] = True
            mp = w.get("memory_palace") or {}
            locus, n = mp.get("locus"), mp.get("station")
            if locus:
                lid = node(f"locus:{palace}:{locus}", kind="locus", palace_id=palace,
                           text=(loci.get(locus) or {}).get("display_name") or locus)
                if n is not None:
                    sname = ""
                    for st in (loci.get(locus) or {}).get("stations", []) or []:
                        if st.get("number") == n:
                            sname = st.get("name", "")
                    sid = node(f"st:{palace}:{locus}:{n}", kind="station", palace_id=palace,
                               text=f"{locus} {n}" + (f" · {sname}" if sname else ""))
                    edge(wid, sid, "at")
                    edge(sid, lid, "in")
            if lang == "ba":
                for code in (w.get("cultural_context") or {}).get("ocm_codes") or []:
                    oid = node(f"ocm:{code}", kind="ocm", text=f"{code} {labels.get(str(code), '')}".strip())
                    edge(wid, oid, "theme", via="Bashkir palace")
                for rel, targets in ((w.get("bashkortnet") or {}).get("relations") or {}).items():
                    for t in targets or []:
                        t = t.get("target", "") if isinstance(t, dict) else str(t)
                        m = re.match(r"^\s*(.+?)\s*(?:\((.+)\))?\s*$", t)
                        if not m or not m.group(1):
                            continue
                        tid = word("ba", m.group(1), m.group(2) or "")
                        edge(wid, tid, "rel", rel=rel)

    # 1b. Perches: each small place, its seven zoom rooms' words, and the words you added (my_words.json)
    for palace, lang in PALACES:
        loci = load(data / palace / "loci.json")
        pf = data / palace / "pook.json"
        for pk in (load(pf).get("pook", []) if pf.exists() else []):
            pid = node(f"perch:{palace}:{pk['id']}", kind="perch", palace_id=palace,
                       text=f"{pk['name']} · {pk.get('en', '')}".strip(" ·"))
            lk = pk.get("locus", "")
            if lk:
                lid = node(f"locus:{palace}:{lk}", kind="locus", palace_id=palace,
                           text=(loci.get(lk) or {}).get("display_name") or lk)
                edge(pid, lid, "in")
            for r in pk.get("rooms", []):
                for w in r.get("words_en", []):
                    wid = word(lang, w["w"], w.get("en", ""), palace=True)
                    nodes[wid]["palace"] = True
                    edge(wid, pid, "perch", room=r.get("zoom", ""))
        mf = data / palace / "my_words.json"
        for e in (load(mf).get("entries", []) if mf.exists() else []):
            wid = word(lang, e["w"], e.get("en", ""), palace=True)
            nodes[wid]["palace"] = True
            nodes[wid]["mine"] = True
            if e.get("place") and f"perch:{palace}:{e['place']}" in nodes:
                edge(wid, f"perch:{palace}:{e['place']}", "perch", room=e.get("room", ""))
            for t in e.get("twins", []):
                tl = dict(PALACES).get(t["palace"])
                if tl:
                    edge(wid, word(tl, t["w"]), "twin", source=t.get("via", ""), verified=False)

    # 2. twins (Apertium): only pairs that touch a palace word, so the graph stays readable
    def twins(path, la, lb):
        if not path.exists():
            return
        for a_text, b_text, *pos in load(path).get("pairs", []):
            ida, idb = f"{la}:{key(a_text)}", f"{lb}:{key(b_text)}"
            if (nodes.get(ida) or {}).get("palace") or (nodes.get(idb) or {}).get("palace"):
                word(la, a_text)
                word(lb, b_text)
                edge(ida, idb, "twin", source="Apertium", verified=False, pos=(pos[0] if pos else ""))

    twins(data / "net" / "twins.json", "tt", "ba")
    twins(data / "net" / "twins_tur_tat.json", "tr", "tt")
    for w in words["turkish"]:  # the Turkish word list's own Tatar twin column
        if w.get("tatar_twin") and w.get("bashkir"):
            a = word("tr", w["bashkir"], w.get("english", ""), palace=True)
            b = word("tt", w["tatar_twin"])
            edge(a, b, "twin", source=w.get("twin_source") or "Turkish Mind word list", verified=False)

    # 4. roots that cross the Minds (hand-kept, sourced)
    roots_file = root / "net" / "roots.json"
    if roots_file.exists():
        for r in load(roots_file).get("roots", []):
            rid = node(f"root:{r['id']}", kind="root", text=r["name"], gloss=r.get("gloss", ""))
            for w in r.get("words", []):
                wid = word(w["lang"], w["text"], w.get("gloss", ""))
                edge(wid, rid, "root", source=w.get("source", ""))

    # Shared scenes are translation links, not claims of common ancestry.
    if (root / "palaces/russian/words.tsv").is_file():
        concepts, scenes = nature_walk.load()
        for scene in scenes:
            perch = node(f"perch:{scene['walk']}:{scene['id']}", kind="perch", text=scene["name"])
            for room in scene["rooms"]:
                for en in room["words"]:
                    entry = concepts[en]
                    ru = word("ru", entry["russian"], en, palace=True)
                    edge(ru, perch, "perch", room=room["zoom"])
                    for palace, lang in PALACES:
                        wid = word(lang, entry[palace], en, palace=True)
                        edge(wid, perch, "perch", room=room["zoom"])
                        edge(ru, wid, "translation", via=en, source=nature_walk.ROUTES[scene["walk"]][0] + " · " + en)

    # The Russian Mind's own loci (palaces/russian/books.json): words at stations, stations in loci
    ru_loci = load(data / "russian" / "loci.json")
    for w in load(data / "russian" / "words.json") or []:
        mp = w["memory_palace"]
        locus, n = mp["locus"], mp["station"]
        lid = node(f"locus:russian:{locus}", kind="locus", palace_id="russian", text=ru_loci[locus]["display_name"])
        sid = node(f"st:russian:{locus}:{n}", kind="station", palace_id="russian",
                   text=ru_loci[locus]["stations"][n - 1]["display_name"])
        edge(word("ru", w["bashkir"], w["english"], palace=True), sid, "at")
        edge(sid, lid, "in")

    # The Bashkir, Tatar and Turkish partners of the book words, each with the dictionaries that name it
    companions = root / "palaces" / "russian" / "book_companions.tsv"
    if companions.is_file():
        with companions.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                for palace, lang in PALACES:
                    src = row[palace + "_src"]
                    if row[palace]:
                        edge(word("ru", row["russian"], row["english"], palace=True), word(lang, row[palace], row["english"]),
                             "translation", via=row["english"], source=src, verified=";" in src)

    # 3. OCM floor: every Mind inherits themes from a twin or a sourced partner, else from the
    # same English gloss, else from the station or perch (net/station_ocm.json)
    themes = defaultdict(set)
    for e in edges:
        if e["kind"] == "theme":
            themes[e["a"]].add(e["b"])
    by_gloss = defaultdict(set)
    for nid, n in nodes.items():
        if n.get("lang") == "ba" and themes.get(nid):
            by_gloss[gloss_key(n.get("gloss", ""))] |= themes[nid]
    so_file = root / "net" / "station_ocm.json"
    kept = load(so_file) if so_file.exists() else {}
    station_ocm, perch_ocm = kept.get("stations", {}), kept.get("perches", {})
    places = defaultdict(set)
    for e in edges:
        if e["kind"] in ("at", "perch"):
            places[e["a"]].add(e["b"])
    twin_of, pure, guessed = defaultdict(set), set(), set()
    for e in edges:
        if e["kind"] in ("twin", "translation"):
            twin_of[e["a"]].add(e["b"])
            twin_of[e["b"]].add(e["a"])
            if e["kind"] == "twin":
                pure |= {(e["a"], e["b"]), (e["b"], e["a"])}
    for lang in ("tt", "tr", "ru", "ba"):  # Tatar first, so Turkish can inherit through a Tatar twin
        for nid, n in sorted(nodes.items()):
            if n.get("kind") != "word" or n.get("lang") != lang or not n.get("palace"):
                continue
            if themes.get(nid):
                continue
            got = {}
            for t in sorted(twin_of[nid]):
                for o in sorted(themes.get(t, set()) - {o for w, o in guessed if w == t}):  # a guess about a room stays in its room
                    got.setdefault(o, ("twin " if (nid, t) in pure else "partner ") + f"{nodes[t]['lang']}:{nodes[t]['text']}")
            if not got and n.get("gloss") and gloss_key(n["gloss"]) in by_gloss:
                for o in sorted(by_gloss[gloss_key(n["gloss"])]):
                    got.setdefault(o, f"same English gloss '{gloss_key(n['gloss'])}'")
            if not got:  # last: the hand-kept theme of its station or perch
                for st in sorted(places[nid]):
                    if st.startswith("st:"):
                        _, pal, locus, num = st.split(":", 3)
                        codes, what = station_ocm.get(pal, {}).get(locus, {}).get(str(num), []), "station "
                    else:
                        _, pal, name = st.split(":", 2)
                        codes, what = perch_ocm.get(pal, {}).get(name, []), "perch "
                    for code in codes:
                        o = node(f"ocm:{code}", kind="ocm", text=f"{code} {labels.get(str(code), '')}".strip())
                        got.setdefault(o, what + nodes[st]["text"])
                        guessed.add((nid, o))
            for o, via in got.items():
                edge(nid, o, "theme", via=via)
                themes[nid].add(o)

    # 5. word origins (Wiktionary etymologies, tools/etymology.py): Arabic, Persian, Ottoman and
    # Proto-Turkic words behind our words, Russian loans into Bashkir and Tatar, Turkic loans into Russian.
    # Kept when the word is in a palace, or when the origin joins words from two of our languages.
    ety_file = data / "net" / "etymology.json"
    if origins and ety_file.exists():
        ety = load(ety_file)
        names = ety.get("names", {})
        ours = {"ba", "tt", "tr", "ru"}
        by_origin = defaultdict(set)
        for r in ety["words"]:
            for o in r["from"]:
                by_origin[(o["lang"], key(o["w"]))].add(r["lang"])
                if o["lang"] in ours:  # a loan from one of our languages joins that word too
                    by_origin[(o["lang"], key(o["w"]))].add(o["lang"])
        for r in ety["words"]:
            wid = f"{r['lang']}:{key(r['w'])}"
            in_palace = (nodes.get(wid) or {}).get("palace")
            for o in r["from"]:
                langs = by_origin[(o["lang"], key(o["w"]))]
                if not in_palace and len(langs & ours) < 2:
                    continue
                word(r["lang"], r["w"])
                oid = word(o["lang"], o["w"], o.get("gloss", ""))
                nodes[oid].setdefault("lang_name", names.get(o["lang"], o["lang"]))
                edge(wid, oid, "origin", how=o.get("how", ""), source="Wiktionary etymology", verified=False)
            for c in r.get("cousins", []) if in_palace else []:
                edge(wid, word(c["lang"], c["w"], c.get("gloss", "")), "cognate", source="Wiktionary etymology", verified=False)

    # 6. Russian aspect partners from the dictionary ("impf \u21c4 ..."), for the Russian verbs in the graph
    ru_dict = data / "russian" / "lexicon.json"
    if origins and ru_dict.exists():
        verbs = {i for i, n in nodes.items() if n.get("lang") == "ru" and n.get("palace")}
        for e in load(ru_dict)["entries"]:
            me, m = f"ru:{key(e['w'])}", re.search(r"\b(impf|pf) \u21c4 ([^\u00b7]+)", e.get("pos", ""))
            for other in re.split(r"[,;/]", m.group(2)) if m and me in verbs else []:
                other = key(other)
                if re.fullmatch(r"[\u0430-\u044f\u0451-]+", other):
                    a, b = me, word("ru", other)
                    edge(*((a, b) if m.group(1) == "impf" else (b, a)), "aspect", source="Wiktionary")

    nodes_out = sorted(nodes.values(), key=lambda n: n["id"])
    edges_out = sorted(edges, key=lambda e: (e["kind"], e["a"], e["b"], e.get("rel", "")))
    counts = defaultdict(int)
    for e in edges_out:
        counts[e["kind"]] += 1
    themed = {lang: sum(1 for n in nodes_out if n.get("lang") == lang and n.get("palace") and themes.get(n["id"]))
              for _, lang in ALL}
    total = {lang: sum(1 for n in nodes_out if n.get("lang") == lang and n.get("palace")) for _, lang in ALL}
    return {
        "about": "BashTat Net: one offline graph for every Mind, made by tools/build_net.py from the palace data. "
                 "Never edit by hand. Twin edges are machine data (Apertium) with verified=false.",
        "counts": {"nodes": len(nodes_out), "edges": len(edges_out), "by_kind": dict(sorted(counts.items())),
                   "ocm_floor": {LANG_NAME[l]: f"{themed[l]}/{total[l]}" for _, l in ALL}},
        "nodes": nodes_out,
        "edges": edges_out,
    }


def cypher(g):
    def lit(v):
        if isinstance(v, bool):
            return "true" if v else "false"
        return "'" + str(v).replace("\\", "\\\\").replace("'", "\\'") + "'"

    label = {"word": "Word", "station": "Station", "locus": "Locus", "ocm": "Theme", "root": "Root", "perch": "Perch"}
    out = ["// BashTat Net for Neo4j, made by tools/build_net.py. Paste into Neo4j Browser or run with cypher-shell.",
           "// The offline master is net/bashtat_net.json; this file is only a copy.",
           "// Questions ready to paste: net/queries.cypher",
           "CREATE CONSTRAINT node_id IF NOT EXISTS FOR (n:Node) REQUIRE n.id IS UNIQUE;"]
    for n in g["nodes"]:
        props = ", ".join(f"{k}: {lit(v)}" for k, v in n.items() if k != "id" and v not in ("", None))
        lab = "Etymon" if n["kind"] == "word" and n.get("lang") not in ("ba", "tt", "tr", "ru", "tl") else label.get(n["kind"], "Node")
        out.append(f"MERGE (n:Node:{lab} {{id: {lit(n['id'])}}})" + (f" SET n += {{{props}}};" if props else ";"))
    for e in g["edges"]:
        rel = re.sub(r"\W+", "_", (e.get("rel") or e["kind"]).upper())
        props = ", ".join(f"{k}: {lit(v)}" for k, v in e.items() if k not in ("a", "b", "kind") and v not in ("", None))
        out.append(f"MATCH (a:Node {{id: {lit(e['a'])}}}), (b:Node {{id: {lit(e['b'])}}}) MERGE (a)-[r:{rel}]->(b)"
                   + (f" SET r += {{{props}}};" if props else ";"))
    return "\n".join(out) + "\n"


def viewer(g):
    tpl = (ROOT / "net" / "viewer.html").read_text(encoding="utf-8")
    ff = load(ROOT / "app" / "data" / "net" / "false_friends.json")
    ids = {n["id"] for n in g["nodes"]}
    for x in ff["pairs"]:
        for k in (f"{x[0]}:{x[1]}", f"{x[3]}:{x[4]}"):
            assert k in ids, f"false friend {k} is not in the Net"
    stories = []  # 📖 Story Net: the book stations with their rooms (our own scenes) and words
    for loc in load(ROOT / "palaces" / "russian" / "books.json")["loci"]:
        for n, st in enumerate(loc["stations"], 1):
            sid = f"st:russian:{loc['id']}:{n}"
            assert sid in ids, f"book station {sid} is not in the Net"
            stories.append({"locus": loc["id"], "shelf": loc["en"], "sid": sid, "ru": st["ru"], "en": st["en"], "story": st["story_en"],
                            "rooms": [{"zoom": r["zoom"], "scene": r["scene"], "words": [f"ru:{w['ru']}" for w in r["words"]]} for r in st["rooms"]]})
            for r in stories[-1]["rooms"]:
                for w in r["words"]:
                    assert w in ids, f"book word {w} is not in the Net"
    payload = json.dumps({"nodes": g["nodes"], "edges": g["edges"], "counts": g["counts"], "falseFriends": ff, "stories": stories},
                         ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return tpl.replace("/*NET_DATA*/null", payload)


def outputs(root=ROOT):
    g = build(root)
    return {OUT_JSON: json.dumps(g, ensure_ascii=False, indent=1) + "\n", OUT_CYPHER: cypher(g), OUT_HTML: viewer(g)}, g


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    files, g = outputs()
    c = g["counts"]
    print(f"BashTat Net: {c['nodes']} nodes, {c['edges']} edges · " + ", ".join(f"{k} {v}" for k, v in c["by_kind"].items()))
    print("  OCM floor (palace words with a theme): " + ", ".join(f"{k} {v}" for k, v in c["ocm_floor"].items()))
    if a.check:
        stale = [p.relative_to(ROOT).as_posix() for p, text in files.items()
                 if not p.exists() or p.read_text(encoding="utf-8") != text]
        if stale:
            print("  out of date: " + ", ".join(stale) + " (run python3 tools/build_net.py)")
            return 1
        print("  files are up to date")
        return 0
    for p, text in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        print(f"  wrote {p.relative_to(ROOT).as_posix()} ({len(text.encode('utf-8')) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
