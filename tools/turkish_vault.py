"""Türkiye Vault: the Obsidian vault that is the master copy of Turkish Mind (Gül).

Open `palaces/turkish/Türkiye Vault/` in Obsidian. Start at "00 Gül". One note per word, per locus,
per pook place and per song. A note's Properties (frontmatter, one JSON value per line) hold its fields;
everything under "## My notes" is yours: export never touches it, build ignores it.

    python tools/turkish_vault.py build    # vault -> words.tsv, stations.json, verbs.json, pook.json, songs.json
    python tools/turkish_vault.py check    # fail if any of those is out of date with the vault
    python tools/turkish_vault.py export   # those files -> vault (first time, or to pull in edits)

After build, `python tools/build_turkish_mind.py` makes the app data as before.
Order: the walk order is each locus note's `walk` number; the word order inside a station is the
order of `words` in that station (in the locus note). Zero dependencies; same input, same output.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_perches  # noqa: E402  (Perch rooms: glosses, sentences, zoom order)

ROOT = Path(__file__).resolve().parents[1]
PAL = ROOT / "palaces" / "turkish"
VAULT = PAL / "Türkiye Vault"
TSV = PAL / "words.tsv"
STATIONS = PAL / "stations.json"
DATA = ROOT / "app" / "data" / "turkish"
POOK, SONGS, VERBS = DATA / "pook.json", DATA / "songs.json", DATA / "verbs.json"
# The verb sheet: one note per verb in verbs/, a table per tense that you fill in Obsidian.
TENSES = [("present", "Şimdiki zaman", "Present", "-iyor"), ("past", "Görülen geçmiş", "Past", "-di"),
          ("heard", "Duyulan geçmiş", "Past (heard)", "-miş"), ("future", "Gelecek zaman", "Future", "-ecek"),
          ("aorist", "Geniş zaman", "Will / may", "-ir / -er"), ("if", "Şart", "If", "-se"),
          ("command", "Emir", "Command", "—")]
PERSONS = ["ben", "sen", "o", "biz", "siz", "onlar"]
EMPTY = "…"
MINE = "## My notes"
GEN_START, GEN_END = "<!-- generated: edit the Properties above, not this block -->", "<!-- /generated -->"
BAD = re.compile(r'[*"\\/<>:|?#^\[\]]')
HUB = "00 Gül"
TSV_HEAD = """# Turkish Mind word list, GENERATED from the Türkiye Vault (palaces/turkish/Türkiye Vault/words/).
# Edit the word notes in Obsidian, then run: python tools/turkish_vault.py build
# Columns (tab-separated): station (locus key + number, e.g. "Istanbul 2")  turkish  english  pos  [tatar twin]  [mnemonic]
# A tatar twin must exist in our Tatar data or the Apertium Turkish-Tatar dictionary (build_turkish_mind.py checks).
# Write - for no twin (when Apertium's one guess is wrong).
"""


# ---------- note files ----------

def safe(name: str) -> str:
    out = BAD.sub("", str(name)).strip(" .")
    assert out, f"empty note name from {name!r}"
    return out


def front(meta: dict) -> str:
    return "---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in meta.items()) + "---\n"


def parse(text: str):
    if not text.startswith("---\n"):
        raise ValueError("no Properties block at the top")
    end = text.index("\n---\n", 4)
    meta = {}
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        k, _, v = line.partition(":")
        v = v.strip()
        try:
            meta[k.strip()] = json.loads(v) if v else ""
        except json.JSONDecodeError:
            meta[k.strip()] = v          # a plain string typed in Obsidian's Properties
    return meta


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
        f.write_text(text, encoding="utf-8", newline="\n")


def read_notes(folder: str):
    out = []
    for f in sorted((VAULT / folder).glob("*.md")):
        try:
            out.append((f, parse(f.read_text(encoding="utf-8"))))
        except ValueError as e:
            raise SystemExit(f"{f.relative_to(ROOT)}: {e}")
    return out


# ---------- export: files -> vault ----------

def read_tsv():
    rows = []
    for line in TSV.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        c = line.split("\t") + ["", ""]
        rows.append({"station": c[0], "turkish": c[1], "english": c[2], "pos": c[3], "tatar": c[4], "note": c[5]})
    return rows


def locus_name(n: int, locus: dict) -> str:
    return f"{n:02d} {safe(locus['display_name'].split(' – ')[0])}"


def export():
    st = json.loads(STATIONS.read_text(encoding="utf-8"))
    rows = read_tsv()
    pook = json.loads(POOK.read_text(encoding="utf-8"))
    songs = json.loads(SONGS.read_text(encoding="utf-8"))
    by_station = {}
    for r in rows:
        by_station.setdefault(r["station"], []).append(r["turkish"])
    used = {}
    for r in rows:
        k = safe(r["turkish"]).lower()
        assert k not in used, f"two words make the same note name: {r['turkish']!r} and {used[k]!r}"
        used[k] = r["turkish"]
    names = {}
    for n, locus in enumerate(st["loci"], 1):
        names[locus["key"]] = locus_name(n, locus)
    for n, locus in enumerate(st["loci"], 1):
        stations = [{**s, "words": by_station.get(f"{locus['key']} {j}", [])}
                    for j, s in enumerate(locus["stations"], 1)]
        meta = {"type": "locus", "walk": n, "key": locus["key"], "display_name": locus["display_name"],
                "symbol": locus["symbol"], "short": locus["short"], "stations": stations,
                "tags": ["tr/locus"]}
        write_note(VAULT / "loci" / f"{names[locus['key']]}.md", meta, locus_body(meta))
    for r in rows:
        key = r["station"].rpartition(" ")[0]
        meta = {"type": "word", "turkish": r["turkish"], "english": r["english"], "pos": r["pos"],
                "station": r["station"], "tatar": r["tatar"], "note": r["note"], "tags": [f"tr/{r['pos']}"]}
        write_note(VAULT / "words" / f"{safe(r['turkish'])}.md", meta, word_body(meta, names[key]))
    for n, x in enumerate(pook["pook"]):
        x = {**x, "rooms": [{k: v for k, v in r.items() if k not in build_perches.GENERATED} for r in x["rooms"]]}
        meta = {"type": "pook", "order": n, **x, "tags": ["tr/pook"]}
        write_note(VAULT / "pook" / f"{safe(x['en'])}.md", meta, pook_body(x, names.get(x["locus"], "")))
    for n, x in enumerate(songs["songs"]):
        meta = {"type": "song", "order": n, **x, "tags": ["tr/song"]}
        write_note(VAULT / "songs" / f"{safe(x['title'])} ({safe(x['singer'])}).md", meta,
                   song_body(x, names.get(x["locus"], "")))
    for r in rows:
        if r["pos"] == "verb":
            f = VAULT / "verbs" / f"{safe(r['turkish'])} (fiil).md"
            if not f.exists():                       # never overwrite a sheet you have filled in
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(verb_sheet(r), encoding="utf-8", newline="\n")
    about = {"stations": st["about"], "pook": pook["about"], "songs": songs["about"]}
    (VAULT / "_data").mkdir(parents=True, exist_ok=True)
    (VAULT / "_data" / "about.md").write_text(
        "# about\n\nThe short 'about' lines of the generated files. Edit the JSON carefully.\n\n```json\n"
        + json.dumps(about, ensure_ascii=False, indent=1) + "\n```\n", encoding="utf-8", newline="\n")
    hub(st["loci"], names)
    return len(rows)


# ---------- note bodies (generated, for reading and Obsidian's graph) ----------

def locus_body(m: dict) -> str:
    lines = [f"# {m['symbol']} {m['display_name']}", "", f"*{m['short']}*", ""]
    for j, s in enumerate(m["stations"], 1):
        lines += [f"### {j} · {s['display_name']}", "", f"- 🌅 {s['opening']}"]
        lines += ["- " + " · ".join(f"[[{safe(w)}]]" for w in s["words"])] if s["words"] else []
        lines += [f"- 🌙 {s['closing']}", ""]
    lines += [f"Back to the hearth: [[{HUB}]]"]
    return "\n".join(lines)


def word_body(m: dict, locus_note: str) -> str:
    lines = [f"**{m['turkish']}** · {m['english']}", "", f"- station: [[{locus_note}]] ({m['station']})"]
    if m["tatar"] and m["tatar"] != "-":
        lines.append(f"- in Tatar: {m['tatar']}")
    if m["note"]:
        lines += ["", "> " + m["note"]]
    return "\n".join(lines)


def pook_body(x: dict, locus_note: str) -> str:
    lines = [f"**{x['name']}** · {x['en']}" + (" · 🕊️ the special last place" if x.get("special") else ""),
             "", f"- locus: [[{locus_note}]]", ""] + [f"- {f}" for f in x["facts"]] + [""]
    for r in x["rooms"]:
        z = r.get("zoom", "")
        room = r.get("room") or build_perches.NATIVE["turkish"].get(z, z)
        room_en = build_perches.ZOOM_EN.get(z) or r.get("room_en", "")
        said = f" {r['sentence']} = {r['sentence_en']}" if r.get("sentence") else ""
        link = lambda w: f"[[{safe(w)}]]" if (VAULT / "words" / f"{safe(w)}.md").is_file() else w  # noqa: E731  (no broken links)
        lines.append(f"- {room} ({room_en}):{said} " + " · ".join(link(w) for w in (r.get("words") or [r["word"]])))
        if r.get("imago"):
            lines.append(f"  - 👁️ {r['imago']} · 🗿 {r.get('statue', '')} · 🎬 {r.get('action', '')}")
    if x.get("unsure"):
        lines += ["", f"> still to check: {x['unsure']}"]
    return "\n".join(lines)


def song_body(x: dict, locus_note: str) -> str:
    lines = [f"**{x['title']}** · {x['singer']}", "", f"- written by {x['writer']}", f"- {x['summary']}"]
    if locus_note:
        lines.append(f"- place: [[{locus_note}]]")
    lines.append("- palace words: " + " · ".join(f"[[{safe(w)}]]" for w in x["words"]))
    return "\n".join(lines)


def verb_sheet(r: dict) -> str:
    meta = {"type": "verb", "infinitive": r["turkish"], "english": r["english"], "station": r["station"],
            "tags": ["tr/verb-sheet"]}
    lines = [f"# {r['turkish']} · {r['english']}", "",
             f"Word note: [[{safe(r['turkish'])}]]. Fill each table: + is yes, − is no. "
             f"Leave {EMPTY} where you are not sure yet. Then run build_turkish.bat.", ""]
    for key, tr, en, suf in TENSES:
        lines += [f"## {tr} · {en} ({suf})", "", "| | + yes | − no |", "|---|---|---|"]
        lines += [f"| {p} | {EMPTY} | {EMPTY} |" for p in PERSONS] + [""]
    lines += [MINE, ""]
    return front(meta) + "\n" + "\n".join(lines)


def read_sheet(f: Path, meta: dict) -> dict:
    """A verb note -> {infinitive, english, station, tenses: [{key, tr, en, suffix, rows: [[person, yes, no]]}]}."""
    text = f.read_text(encoding="utf-8")
    text = text.split(MINE)[0]
    heads = {f"{tr} · {en} ({suf})": (key, tr, en, suf) for key, tr, en, suf in TENSES}
    tenses, cur = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            h = line[3:].strip()
            assert h in heads, f"{f.name}: unknown heading {h!r} (keep the tense headings as they are)"
            key, tr, en, suf = heads[h]
            cur = {"key": key, "tr": tr, "en": en, "suffix": suf, "rows": []}
            tenses.append(cur)
        elif cur is not None and line.startswith("|") and not line.startswith("|---") and "+ yes" not in line:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            assert len(cells) == 3, f"{f.name}: a row needs person | yes | no, got {line!r}"
            cur["rows"].append([c or EMPTY for c in cells])
    assert [t["key"] for t in tenses] == [t[0] for t in TENSES], f"{f.name}: the seven tense tables must stay in order"
    return {"infinitive": meta["infinitive"], "english": meta["english"], "station": meta["station"], "tenses": tenses}


def hub(loci, names):
    lines = [f"# {HUB} — the rose", "",
             "Start here. Turkish Mind's walk goes round Türkiye, crosses the Black Sea to Kazan (Tatar Mind) "
             "and comes home to Sinop, the harbour of peace, where it ends on *gül* (rose).", "", "## The walk", ""]
    lines += [f"{n}. [[{names[l['key']]}]] · {l['short']}" for n, l in enumerate(loci, 1)]
    lines += ["", "## Rooms of the vault", "", "- words/: one note per word", "- loci/: one note per locus, with its stations",
              "- pook/: one real place per locus, three rooms each", "- songs/: songs and poet-singers (never full lyrics)",
              "- verbs/: the verb sheet, one note per verb, a table per tense to fill in",
              "", "To change the app: edit a note's Properties, then run `python tools/turkish_vault.py build` "
              "and `python tools/build_turkish_mind.py`, or double-click build_turkish.bat (it does both and checks)."]
    (VAULT / f"{HUB}.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


# ---------- build: vault -> files ----------

def strip(meta: dict, *drop) -> dict:
    return {k: v for k, v in meta.items() if k not in ("type", "tags", "order") + drop}


def gloss() -> dict:
    """_data/gloss.md: the dictionary sense to show for a word in every Perch room (ateş 'fire', not the name)."""
    f = VAULT / "_data" / "gloss.md"
    if not f.is_file():
        return {}
    return json.loads(re.search(r"```json\n(.*?)\n```", f.read_text(encoding="utf-8"), re.S).group(1))


def build() -> dict[Path, str]:
    about_t = (VAULT / "_data" / "about.md").read_text(encoding="utf-8")
    about = json.loads(re.search(r"```json\n(.*?)\n```", about_t, re.S).group(1))
    loci = sorted((m for _, m in read_notes("loci")), key=lambda m: m["walk"])
    assert [m["walk"] for m in loci] == list(range(1, len(loci) + 1)), "locus walk numbers must be 1, 2, 3 …"
    words = {}
    for f, m in read_notes("words"):
        assert m.get("type") == "word", f"{f.name}: type should be word"
        assert m["turkish"] not in words, f"{f.name}: {m['turkish']!r} has two notes"
        words[m["turkish"]] = m
    lines, placed = [TSV_HEAD.rstrip("\n")], set()
    for l in loci:
        for j, s in enumerate(l["stations"], 1):
            for w in s["words"]:
                assert w in words, f"locus {l['key']} station {j}: no word note for {w!r}"
                m = words[w]
                assert m["station"] == f"{l['key']} {j}", f"{w!r}: note says {m['station']}, locus says {l['key']} {j}"
                assert w not in placed, f"{w!r} is listed in two stations"
                placed.add(w)
                lines.append("\t".join([m["station"], m["turkish"], m["english"], m["pos"], m["tatar"], m["note"]]).rstrip("\t"))
    orphans = sorted(set(words) - placed)
    assert not orphans, f"word notes not listed in any station: {orphans[:10]}"
    st = {"about": about["stations"],
          "loci": [{"key": l["key"], "display_name": l["display_name"], "symbol": l["symbol"], "short": l["short"],
                    "stations": [{k: v for k, v in s.items() if k != "words"} for s in l["stations"]]} for l in loci]}
    pook = [strip(m) for _, m in sorted(read_notes("pook"), key=lambda x: x[1]["order"])]
    songs = [strip(m) for _, m in sorted(read_notes("songs"), key=lambda x: x[1]["order"])]
    dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"  # noqa: E731
    sheets = [read_sheet(f, m) for f, m in read_notes("verbs")]
    order = {w: i for i, w in enumerate(l.split("\t")[1] for l in lines[1:])}
    sheets.sort(key=lambda v: order.get(v["infinitive"], 10**6))
    filled = sum(1 for v in sheets for t in v["tenses"] for r in t["rows"] for c in r[1:] if c != EMPTY)
    verbs = {"about": "Turkish verb sheet, built from Türkiye Vault/verbs/ (fill the tables in Obsidian). "
                      f"{EMPTY} = not filled in yet.", "filled": filled, "verbs": sheets}
    return {TSV: "\n".join(lines) + "\n", STATIONS: dump(st), VERBS: dump(verbs),
            POOK: dump(build_perches.enrich("turkish", {"about": about["pook"], **gloss(), "pook": pook})), SONGS: dump({"about": about["songs"], "songs": songs})}


def main(argv=None):
    cmd = (argv or sys.argv[1:] or ["build"])[0]
    if cmd == "export":
        print(f"exported {export()} words to {VAULT.relative_to(ROOT)}")
        return 0
    files = build()
    if cmd == "check":
        stale = [p.relative_to(ROOT).as_posix() for p, t in files.items()
                 if not p.is_file() or p.read_text(encoding="utf-8") != t]
        if stale:
            sys.exit("out of date with the Türkiye Vault (run tools/turkish_vault.py build): " + ", ".join(stale))
        n = sum(1 for _ in (VAULT / "words").glob("*.md"))
        v = sum(1 for _ in (VAULT / "verbs").glob("*.md"))
        print(f"words.tsv, stations.json, verbs.json, pook.json and songs.json match the Türkiye Vault "
              f"({n} word notes, {v} verb sheets)")
        return 0
    for p, t in files.items():
        p.write_text(t, encoding="utf-8", newline="\n")
    print("built from the Türkiye Vault: " + ", ".join(p.relative_to(ROOT).as_posix() for p in files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
