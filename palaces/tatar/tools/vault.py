"""Tatar Vault <-> tatar_db.json.

The Obsidian vault `Tatar Vault/` is the master copy (the database you edit), the same way the
TAHANAN Vault feeds Diwa ng Tahanan. Two commands:

    python tools/vault.py build    # vault -> tatar_db.json -> the `const DB = ...;` line in index.html
    python tools/vault.py check    # fails if tatar_db.json or index.html is out of date with the vault
    python tools/vault.py export   # tatar_db.json -> vault (first time, or to pull in JSON edits)

Each word, expression, media item and palace station is one note. Its fields sit in the note's
Properties (frontmatter), one field per line, written as JSON so lists and nested parts survive.
Everything under "## My notes" is yours: export never touches it, build ignores it.
The parts that are not one-record-per-thing (meta, hearth, knowledge decks, Verb Lab lists,
collocations) live in `_data/<name>.md` as a ```json block.
Zero dependencies; the same input always gives the same output.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT / "Tatar Vault"
DB = ROOT / "tatar_db.json"
APP = ROOT / "index.html"

# (path in the database, vault folder, field that names the note, label)
RECORDS = [
    (("vocab", "verbs"), "verbs", "inf", "verb"),
    (("vocab", "nouns"), "nouns", "s", "noun"),
    (("vocab", "expressions"), "expressions", "tt", "expression"),
    (("media",), "media", "title", "media"),
    (("palace", "stations"), "loci", "locus", "station"),
]
RESERVED = ("db", "db_order", "tags")  # vault-only properties, never written to the database
GEN_START, GEN_END = "<!-- generated: edit the Properties above, not this block -->", "<!-- /generated -->"
MINE = "## My notes"
BAD = re.compile(r'[*"\\/<>:|?#^\[\]]')


def get(d, path):
    for p in path:
        d = d[p]
    return d


def note_name(text, used):
    base = BAD.sub("", str(text)).strip(" .") or "untitled"
    name, n = base, 2
    while name.lower() in used:
        name, n = f"{base} ({n})", n + 1
    used.add(name.lower())
    return name


def front(meta: dict) -> str:
    return "---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in meta.items()) + "---\n"


def parse(text: str):
    """Frontmatter written by front() -> dict (values are JSON), plus the body."""
    if not text.startswith("---\n"):
        raise ValueError("no frontmatter")
    end = text.index("\n---\n", 4)
    meta = {}
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        k, _, v = line.partition(":")
        v = v.strip()
        try:
            meta[k.strip()] = json.loads(v) if v else None
        except json.JSONDecodeError:
            meta[k.strip()] = v  # a plain YAML string typed in Obsidian
    return meta, text[end + 5:]


def link_map(db):
    """surface form -> note name, so stations can link to their words."""
    m, used = {}, set()
    for path, folder, field, _ in RECORDS:
        for r in get(db, path):
            nm = note_name(r.get(field) or r.get("id") or "untitled", used)
            m.setdefault((folder, id(r)), nm)
            if folder != "loci":
                m.setdefault(("surface", str(r.get(field))), nm)
    return m


def body_for(label, r, links):
    L = lambda s: f"[[{links[('surface', s)]}]]" if ("surface", s) in links else s
    lines = []
    if label == "verb":
        lines += [f"**{r.get('inf')}** · {r.get('en', '')}", "",
                  f"- present: {r.get('pres', '')}", f"- future: {r.get('fut', '')}", f"- conditional: {r.get('cond', '')}"]
    elif label == "noun":
        lines += [f"**{r.get('s')}** · {r.get('en', '')}", "", f"- category: {r.get('cat', '')}",
                  f"- vowel harmony: {'back (hard)' if r.get('back') else 'front (soft)'}"]
    elif label == "expression":
        lines += [f"**{r.get('tt')}** · {r.get('en', '')}", "", f"- {r.get('translit', '')}", f"- kind: {r.get('kind', '')}"]
    elif label == "media":
        lines += [f"**{r.get('title')}**", "", f"- {r.get('type', '')} by {r.get('by', '')}"]
    elif label == "station":
        lines += [f"**{r.get('locus')}** · {r.get('locus_en', '')} ({r.get('zone', '')})", "",
                  "Words: " + ", ".join(L(v) for v in r.get("vocab", [])),
                  "Expressions: " + ", ".join(L(v) for v in r.get("expressions", [])), "",
                  f"- 👂 {(r.get('listen') or {}).get('tt', '')} = {(r.get('listen') or {}).get('en', '')}",
                  f"- 🗣️ {(r.get('speak') or {}).get('tt', '')} = {(r.get('speak') or {}).get('en', '')}",
                  "", "Back to the hearth: [[00 Учак]]"]
    if r.get("note"):
        lines += ["", "> " + str(r["note"]).replace("\n", "\n> ")]
    return "\n".join(lines)


def write_note(f: Path, meta: dict, gen: str):
    mine = f"\n{MINE}\n\n"
    if f.exists():
        old = f.read_text(encoding="utf-8")
        i = old.find(MINE)
        if i >= 0:
            mine = "\n" + old[i:]
    text = front(meta) + f"\n{GEN_START}\n{gen}\n{GEN_END}\n" + mine
    if not f.exists() or f.read_text(encoding="utf-8") != text:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")


def export(db=None):
    db = db or json.loads(DB.read_text(encoding="utf-8"))
    links, rest = link_map(db), json.loads(json.dumps(db))
    keep = set()
    for path, folder, field, label in RECORDS:
        for n, r in enumerate(get(db, path)):
            nm = links[(folder, id(r))]
            meta = {"db": ".".join(path), "db_order": n, "tags": [f"tt/{label}"], **r}
            f = VAULT / folder / f"{nm}.md"
            write_note(f, meta, body_for(label, r, links))
            keep.add(f)
        parent = get(rest, path[:-1]) if len(path) > 1 else rest
        parent[path[-1]] = []  # filled from the notes on build
    for k, v in rest.items():
        f = VAULT / "_data" / f"{k}.md"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"# {k}\n\nThe part of the database that is not one note per thing. Edit the JSON carefully;"
                     f" `python tools/vault.py build` checks it.\n\n```json\n{json.dumps(v, ensure_ascii=False, indent=1)}\n```\n",
                     encoding="utf-8")
        keep.add(f)
    hub(db, links)
    stale = [p for folder in ("verbs", "nouns", "expressions", "media", "loci")
             for p in (VAULT / folder).glob("*.md") if p not in keep]
    for p in stale:
        print("  no longer in the database (left in place, delete it by hand if you agree):", p.relative_to(ROOT))
    return len(keep)


def hub(db, links):
    st = db["palace"]["stations"]
    zones = {}
    for r in st:
        zones.setdefault(r.get("zone", ""), []).append(r)
    lines = ["# 00 Учак — the Hearth", "",
             "Start here. Every walk through the palace begins and ends at the hearth (учак).", "",
             f"{db['palace'].get('route', '')}", "",
             "## The walk", ""]
    for z, rs in zones.items():
        lines += [f"### {z}", ""] + [f"{n}. [[{links[('loci', id(r))]}]] · {r.get('locus_en', '')}"
                                    for n, r in enumerate(rs, 1)] + [""]
    lines += ["## Rooms of the vault", "",
              f"- verbs/ ({len(db['vocab']['verbs'])}), nouns/ ({len(db['vocab']['nouns'])}), "
              f"expressions/ ({len(db['vocab']['expressions'])}), media/ ({len(db['media'])}), loci/ ({len(st)})",
              "- _data/: hearth rings and cities, knowledge decks, Verb Lab lists, collocations, meta", "",
              "To change the app: edit a note's Properties, then run `python tools/vault.py build`."]
    f = VAULT / "00 Учак.md"
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build():
    """vault -> database dict (same key order as before)."""
    db = {}
    for f in sorted((VAULT / "_data").glob("*.md")):
        t = f.read_text(encoding="utf-8")
        m = re.search(r"```json\n(.*?)\n```", t, re.S)
        if not m:
            raise SystemExit(f"{f}: no ```json block")
        try:
            db[f.stem] = json.loads(m.group(1))
        except json.JSONDecodeError as e:
            raise SystemExit(f"{f}: JSON error {e}")
    for path, folder, field, label in RECORDS:
        rows = []
        for f in sorted((VAULT / folder).glob("*.md")):
            meta, _ = parse(f.read_text(encoding="utf-8"))
            if meta.get("db") != ".".join(path):
                raise SystemExit(f"{f}: db should be {'.'.join(path)}")
            rows.append((meta.get("db_order", 10**6), f.name, {k: v for k, v in meta.items() if k not in RESERVED}))
        rows.sort(key=lambda x: (x[0], x[1]))
        parent = get(db, path[:-1]) if len(path) > 1 else db
        parent[path[-1]] = [r for _, _, r in rows]
    order = ["meta", "vocab", "media", "palace", "verbLab", "hearth", "knowledge", "collocations"]
    return {k: db[k] for k in order if k in db} | {k: v for k, v in db.items() if k not in order}


def embed(db) -> str:
    t = APP.read_text(encoding="utf-8")
    i = t.index("const DB = ") + len("const DB = ")
    j = t.index(";\n", i)
    return t[:i] + json.dumps(db, ensure_ascii=False, separators=(",", ":")) + t[j:]


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd == "export":
        print(f"wrote {export()} notes into {VAULT.relative_to(ROOT)}/")
    elif cmd in ("build", "check"):
        db = build()
        js = json.dumps(db, ensure_ascii=False, indent=2)
        app = embed(db)
        if cmd == "check":
            bad = [p.name for p, new in ((DB, js), (APP, app)) if p.read_text(encoding="utf-8") != new]
            if bad:
                raise SystemExit("out of date with the vault: " + ", ".join(bad) + " (run python tools/vault.py build)")
            print("tatar_db.json and index.html match the vault")
        else:
            DB.write_text(js, encoding="utf-8")
            APP.write_text(app, encoding="utf-8")
            n = sum(len(get(db, p)) for p, *_ in RECORDS)
            print(f"built tatar_db.json and index.html from {n} notes")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
