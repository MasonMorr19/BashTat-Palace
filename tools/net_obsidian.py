#!/usr/bin/env python3
"""BashTat Net as an Obsidian vault: one note per word, origin, station, Perch, locus and theme,
linked with [[wikilinks]], so Obsidian's graph view shows the same network as Neo4j.

Reads net/bashtat_net.json (made by tools/build_net.py) and writes a folder you open in Obsidian
("Open folder as vault"), or copy into a vault you already have. It is generated: rebuild it
rather than edit it. Your own notes go in a "## My notes" section, which a rebuild keeps.

    python3 tools/net_obsidian.py                      -> obsidian/BashTat Net/  (git-ignored)
    python3 tools/net_obsidian.py --out "D:/Vault/BashTat Net"
    python3 tools/net_obsidian.py --only origins       just the origin hubs and the words they join
    python3 tools/net_obsidian.py --only palace        just your palace words and what they touch

And back: each run first reads what you wrote under "## My notes" and puts it in web/my_notes.js
(git-ignored, PC only), so the Net shows a ✎ pen mark on those words and your note beside them.
Your notes never reach GitHub or the web copy.

Graphs/ holds seven graphs already drawn, as Obsidian canvases: peace, the Arabic bridge, the Persian bridge,
old Turkic cousins, Russian words from the East, Old Slavic roots, and one meaning in four Minds.

Folders: Words/<Language>, Origins/<Language>, Places (stations, Perches, loci), Themes (OCM), Roots.
Tags (lang/ba, kind/origin ...) let Obsidian's graph view colour each group: Graph view > Groups > tag:#lang/ar.
"""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NET = ROOT / "net" / "bashtat_net.json"
OUT = ROOT / "obsidian" / "BashTat Net"
LANG = {"ba": "Bashkir", "tt": "Tatar", "tr": "Turkish", "ru": "Russian", "tl": "Tagalog", "ar": "Arabic",
        "fa": "Persian", "ota": "Ottoman Turkish", "trk-pro": "Proto-Turkic", "trk-oat": "Old Anatolian Turkish",
        "chg": "Chagatai", "trk": "Turkic", "sla-pro": "Proto-Slavic", "orv": "Old East Slavic",
        "cu": "Old Church Slavonic", "grc": "Ancient Greek", "la": "Latin", "fr": "French", "de": "German"}
OURS = {"ba", "tt", "tr", "ru", "tl"}
VERB = {"at": "lives at", "in": "is in", "twin": "twin", "theme": "theme", "root": "root", "rel": "related",
        "perch": "in the Perch", "translation": "translation", "origin": "comes from",
        "cognate": "cousin", "aspect": "aspect partner"}
EAST = ("ar", "fa", "ota", "chg", "trk", "trk-pro", "tt", "ba", "tr")
COLOURS = {"Words/Bashkir": 0x5CC0A8, "Words/Tatar": 0xE08A5F, "Words/Turkish": 0xD06A8C, "Words/Russian": 0x89B5FF,
           "Origins": 0xFF9F5A, "Places": 0xE0C25F, "Themes": 0xB5C06A, "Roots": 0xFFFFFF}
MINE = "## My notes"
NOTES_JS = ROOT / "web" / "my_notes.js"  # git-ignored: your notes stay on this PC


def safe(text: str) -> str:
    t = re.sub(r'[\\/:*?"<>|#^\[\]]', " ", str(text)).strip()
    return re.sub(r"\s+", " ", t)[:80].strip(" .") or "_"


def where(n: dict) -> tuple[str, str]:
    """(folder, file name) of a node's note."""
    k = n["kind"]
    if k == "word":
        lang = n.get("lang", "")
        folder = ("Words/" if lang in OURS else "Origins/") + LANG.get(lang, lang)
        return folder, f"{safe(n['text'])} ({lang})"
    folder = {"station": "Places", "perch": "Places", "locus": "Places", "ocm": "Themes", "root": "Roots"}.get(k, "Other")
    return folder, safe(n.get("text") or n["id"])


def pick(g: dict, only: str) -> set:
    nodes = {n["id"]: n for n in g["nodes"]}
    if only == "all":
        return set(nodes)
    keep = set()
    for e in g["edges"]:
        a, b = nodes[e["a"]], nodes[e["b"]]
        if only == "origins" and e["kind"] == "origin":
            keep |= {e["a"], e["b"]}
        if only == "palace" and (a.get("palace") or b.get("palace")):
            keep |= {e["a"], e["b"]}
    return keep


def drawn(g: dict) -> dict:
    """The graphs worth opening first: name -> (one line about it, [(older word, [our words])])."""
    nodes = {n["id"]: n for n in g["nodes"]}
    came, root = defaultdict(set), defaultdict(set)
    for e in g["edges"]:
        if e["kind"] == "origin":
            came[e["b"]].add(e["a"])
        elif e["kind"] == "root" and nodes[e["a"]].get("lang") in OURS:
            root[e["b"]].add(e["a"])

    def minds(ids):
        return len({nodes[i]["lang"] for i in ids})

    def bridge(lang, least, most=60):
        rows = [(o, sorted(w for w in ws if nodes[w].get("palace"))) for o, ws in came.items() if nodes[o].get("lang") == lang]
        return sorted((r for r in rows if minds(r[1]) >= least), key=lambda r: (-minds(r[1]), -len(r[1]), r[0]))[:most]

    east = [(o, sorted(w for w in ws if nodes[w]["lang"] == "ru")) for o, ws in came.items() if nodes[o].get("lang") in EAST]
    slav = [(o, sorted(w for w in ws if nodes[w].get("palace"))) for o, ws in came.items() if nodes[o].get("lang") == "sla-pro"]
    book = defaultdict(set)     # a Russian book word and its partners in the other Minds
    for e in g["edges"]:
        if e["kind"] == "translation" and nodes[e["a"]].get("lang") == "ru":
            book[e["a"]].add(e["b"])
    peace = [(o, sorted(ws)) for o, ws in root.items()]
    peace += [(o, sorted(w for w in came[o])) for o in ("ar:سلام", "ar:سلامة", "ar:إسلام", "ar:تسليم") if came.get(o)]
    return {"1 Peace": ("the S-L-M root, the heart of the net", peace),
            "2 The Arabic bridge": ("Arabic words living in two or more of your palaces", bridge("ar", 2)),
            "3 The Persian bridge": ("Persian words living in two or more of your palaces", bridge("fa", 2)),
            "4 Old Turkic cousins": ("one Proto-Turkic word and its Bashkir, Tatar and Turkish children", bridge("trk-pro", 3)),
            "5 Russian words from the East": ("Russian words that came from Arabic, Persian or a Turkic language",
                                              sorted((r for r in east if r[1]), key=lambda r: (EAST.index(nodes[r[0]]["lang"]), r[0]))[:120]),
            "6 Old Slavic roots": ("Proto-Slavic words and the Russian palace words that grew from them",
                                   sorted((r for r in slav if r[1]), key=lambda r: (-len(r[1]), r[0]))[:120]),
            "7 One meaning, four Minds": ("a Russian word with its Bashkir, Tatar and Turkish partners",
                                          sorted(((o, sorted(ws)) for o, ws in book.items() if minds(ws) == 3), key=lambda r: r[0])[:120])}


def canvas(rows: list, names: dict, nodes: dict) -> str:
    """One line per older word: the older word on the left, then its Bashkir, Tatar, Turkish and Russian words."""
    boxes, lines, y = [], [], 0
    for i, (old, words) in enumerate(rows):
        by = defaultdict(list)
        for w in words:
            by[nodes[w]["lang"]].append(w)
        boxes.append({"id": f"o{i}", "type": "file", "file": "/".join(names[old]) + ".md", "x": 0, "y": y, "width": 300, "height": 120, "color": "3"})
        for c, (lang, colour) in enumerate((("ba", "4"), ("tt", "2"), ("tr", "1"), ("ru", "5"), ("tl", "6"))):
            for k, w in enumerate(by[lang][:3]):
                box = f"o{i}{lang}{k}"
                boxes.append({"id": box, "type": "file", "file": "/".join(names[w]) + ".md", "x": 420 + c * 340, "y": y + k * 140,
                              "width": 300, "height": 120, "color": colour})
                lines.append({"id": "e" + box, "fromNode": f"o{i}", "fromSide": "right", "toNode": box, "toSide": "left"})
        y += 160 + 140 * max(0, max(min(len(v), 3) for v in by.values()) - 1)
    return json.dumps({"nodes": boxes, "edges": lines}, ensure_ascii=False, indent=1)


def notes(g: dict, only: str = "all") -> dict:
    """{relative path: text} for every note in the vault."""
    nodes = {n["id"]: n for n in g["nodes"]}
    keep = pick(g, only)
    names, used = {}, set()
    for nid in sorted(keep):
        folder, name = where(nodes[nid])
        base, i = name, 2
        while name.casefold() in used:  # one name in the whole vault, so a [[link]] can mean only one note
            name, i = f"{base} {i}", i + 1
        used.add(name.casefold())
        names[nid] = (folder, name)
    links = defaultdict(lambda: defaultdict(list))
    for e in g["edges"]:
        if e["a"] in keep and e["b"] in keep:
            note = " · ".join(str(v) for k, v in e.items() if k in ("rel", "how", "via", "room") and v)
            if e.get("verified") is False:
                note = (note + " · " if note else "") + "unchecked"
            links[e["a"]][VERB.get(e["kind"], e["kind"])].append((e["b"], note))
            back = {"at": "words here", "in": "inside", "origin": "words from this", "theme": "words",
                    "root": "words", "perch": "words here"}.get(e["kind"], VERB.get(e["kind"], e["kind"]))
            links[e["b"]][back].append((e["a"], note))
    out = {}
    for nid in sorted(keep):
        n = nodes[nid]
        folder, name = names[nid]
        tags = [f"kind/{n['kind']}"] + ([f"lang/{n['lang']}"] if n.get("lang") else [])
        if n.get("palace"):
            tags.append("palace")
        lines = ["---", f"id: \"{nid}\"", "tags: [" + ", ".join(tags) + "]"]
        if n.get("gloss"):
            lines.append("gloss: \"" + str(n["gloss"]).replace('"', "'") + "\"")
        lines += ["---", f"# {n.get('text') or nid}", ""]
        if n.get("kind") == "word":
            lines.append(f"**{LANG.get(n.get('lang', ''), n.get('lang', ''))}**" + (f" · {n['gloss']}" if n.get("gloss") else "")
                         + (" · in your palace" if n.get("palace") else ""))
            lines.append("")
        for verb in sorted(links[nid]):
            lines.append(f"## {verb.capitalize()}")
            for other, note in sorted(set(links[nid][verb])):
                f2, n2 = names[other]
                lines.append(f"- [[{n2}]]" + (f" ({note})" if note else ""))
            lines.append("")
        lines += [MINE, ""]
        out[f"{folder}/{name}.md"] = "\n".join(lines)
    hub = ["# BashTat Net", "", "Made by tools/net_obsidian.py from net/bashtat_net.json. Rebuild it rather than edit it;",
           "write your own notes under \"## My notes\" in any note (a rebuild keeps them).", "",
           "Origin edges come from Wiktionary etymologies and twins from Apertium: both are marked unchecked.", ""]
    graphs = {k: v for k, v in drawn(g).items() if v[1] and all(i in names for o, ws in v[1] for i in (o, *ws))}
    if graphs:
        hub += ["## Graphs already drawn", *[f"- [[{k}.canvas|{k}]]: {about}" for k, (about, _) in graphs.items()], "",
                "For any word, *Open local graph* shows its neighbours; depth 2 shows the cousins of its cousins.", ""]
        for k, (_, rows) in graphs.items():
            out[f"Graphs/{k}.canvas"] = canvas(rows, names, nodes)
    out[".obsidian/graph.json"] = json.dumps({"showOrphans": False, "search": "tag:#palace -path:Places", "colorGroups": [
        {"query": f'path:"{k}"', "color": {"a": 1, "rgb": v}} for k, v in COLOURS.items()]}, indent=1)
    hub.append("## What is inside")
    for folder in sorted({f for f, _ in names.values()}):
        hub.append(f"- {folder}: {sum(1 for f, _ in names.values() if f == folder):,} notes")
    out["00 BashTat Net.md"] = "\n".join(hub) + "\n"
    return out


def write(files: dict, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    for rel, text in files.items():
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists():  # keep the owner's own notes
            if rel.startswith(".obsidian/"):
                continue  # your own graph settings win
            old = p.read_text(encoding="utf-8")
            if MINE in old:
                text = text.split(MINE)[0] + old[old.index(MINE):]
        p.write_text(text, encoding="utf-8")
    return len(files)


def collect(out: Path) -> dict:
    """{node id: your note} from every note with something written under "## My notes"."""
    found = {}
    if not out.is_dir():
        return found
    for p in sorted(out.rglob("*.md")):
        text = p.read_text(encoding="utf-8")
        m = re.search(r'^id: "(.+)"$', text, re.M)
        if not m or MINE not in text:
            continue
        mine = text.split(MINE, 1)[1].strip()
        if mine:
            found[m.group(1)] = mine[:2000]
    return found


def write_notes(found: dict, path: Path = NOTES_JS) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("// Your own notes from the Obsidian copy of BashTat Net (tools/net_obsidian.py). PC only: git-ignored.\n"
                    "window.BASHTAT_MY_NOTES = " + json.dumps(found, ensure_ascii=False, sort_keys=True, indent=0) + ";\n",
                    encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--only", choices=("all", "palace", "origins"), default="all")
    a = ap.parse_args(argv)
    g = json.loads(NET.read_text(encoding="utf-8"))
    found = collect(a.out)  # and back: your notes reach the Net viewer on this PC
    write_notes(found)
    n = write(notes(g, a.only), a.out)
    print(f"wrote {n:,} notes to {a.out}  (Obsidian: Open folder as vault)")
    print(f"{len(found)} of your notes now show in the Net with a ✎ pen mark ({NOTES_JS.relative_to(ROOT)}, stays on this PC)")


if __name__ == "__main__":
    main()
