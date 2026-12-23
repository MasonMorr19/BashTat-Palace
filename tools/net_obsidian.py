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
        "chg": "Chagatai", "trk": "Turkic"}
OURS = {"ba", "tt", "tr", "ru", "tl"}
VERB = {"at": "lives at", "in": "is in", "twin": "twin", "theme": "theme", "root": "root", "rel": "related",
        "perch": "in the Perch", "translation": "translation", "origin": "comes from"}
MINE = "## My notes"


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


def notes(g: dict, only: str = "all") -> dict:
    """{relative path: text} for every note in the vault."""
    nodes = {n["id"]: n for n in g["nodes"]}
    keep = pick(g, only)
    names, used = {}, set()
    for nid in sorted(keep):
        folder, name = where(nodes[nid])
        base, i = name, 2
        while (folder + "/" + name).lower() in used:
            name, i = f"{base} {i}", i + 1
        used.add((folder + "/" + name).lower())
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
            old = p.read_text(encoding="utf-8")
            if MINE in old:
                text = text.split(MINE)[0] + old[old.index(MINE):]
        p.write_text(text, encoding="utf-8")
    return len(files)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--only", choices=("all", "palace", "origins"), default="all")
    a = ap.parse_args(argv)
    g = json.loads(NET.read_text(encoding="utf-8"))
    n = write(notes(g, a.only), a.out)
    print(f"wrote {n:,} notes to {a.out}  (Obsidian: Open folder as vault)")


if __name__ == "__main__":
    main()
