#!/usr/bin/env python3
"""Text hunt: books and texts you find, turned into sentences you can read, hear and record.

    python tools/corpus.py add book.txt --palace tatar --title "Тукай: шигырьләр" --source "tatar.wikisource.org" --licence open
    python tools/corpus.py add notes.md --palace bashkir --title "My copy of …" --licence private
    python tools/corpus.py build      # what hunt.bat runs: texts -> sentences -> app data
    python tools/corpus.py --check    # CI: open texts and app/data/<palace>/texts.json agree

Where texts live (one Markdown file each, with a small header):
  corpus/open/<palace>/      shared on GitHub. Only texts free to share: public domain, CC licences,
                             your own writing. Give the licence in --source/--licence-name.
  corpus/private/<palace>/   stays on this PC (git-ignored). A book you own, a copy from a library:
                             you can read and record it here, but it never goes to GitHub, and
                             push_recordings.py never uploads its clips.
build writes
  app/data/<palace>/texts.json          open texts' sentences (committed; in 💬 Example Sentences)
  app/data/<palace>/texts_private.json  private texts' sentences (git-ignored; shown only on BashTat.bat)
  hunt/<palace>-unknown.tsv             words of your texts the dictionary does not know yet, most
                                        frequent first, with an example: copy rows into inbox/<palace>.tsv
tools/audio_gaps.py lists all text sentences as the area "my texts"; hunt.bat records them.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "corpus"
DATA = ROOT / "app" / "data"
HUNT = ROOT / "hunt"
PALACES = ("bashkir", "tatar", "turkish")
KINDS = ("open", "private")
LETTERS = {"bashkir": "әөүҙҫһҡғңАӘӨҮҘҪҺҠҒҢабвгдеёжзийклмнопрстуфхцчшщъыьэюя",
           "tatar": "әөүҗңһабвгдеёжзийклмнопрстуфхцчшщъыьэюя",
           "turkish": "abcçdefgğhıijklmnoöprsştuüvyz"}
MIN_WORDS, MAX_WORDS = 3, 40
SPLIT = re.compile(r"(?<=[.!?…])[\"»”)]*\s+|\n\s*\n|\n(?=\s*[-–—•*]\s)")


def norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def slug(title: str) -> str:
    s = re.sub(r"[^\w]+", "-", norm(title).lower(), flags=re.U).strip("-")
    return s[:60] or "text"


def header(meta: dict) -> str:
    return "---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in meta.items()) + "---\n\n"


def read_text_file(path: Path) -> tuple[dict, str]:
    raw = path.read_text(encoding="utf-8-sig")
    meta = {}
    if raw.startswith("---\n"):
        end = raw.find("\n---", 4)
        if end > 0:
            for line in raw[4:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    try:
                        meta[k.strip()] = json.loads(v.strip())
                    except json.JSONDecodeError:
                        meta[k.strip()] = v.strip()
            raw = raw[end + 4:]
    return meta, raw


def clean_md(text: str) -> str:
    """Markdown and wiki clutter out, words in: headings, links, emphasis, footnote marks, page numbers."""
    t = re.sub(r"```.*?```", " ", text, flags=re.S)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", t)
    t = re.sub(r"^\s{0,3}#{1,6}\s*", "", t, flags=re.M)
    t = re.sub(r"[*_`~]+", "", t)
    t = re.sub(r"\[\d+\]", "", t)
    t = re.sub(r"^\s*\d+\s*$", "", t, flags=re.M)        # lone page numbers
    t = re.sub(r"(\w)-\n(\w)", r"\1\2", t)               # words broken across lines
    return t


def sentences(text: str, palace: str) -> list[str]:
    letters = set(LETTERS[palace])
    out, seen = [], set()
    for part in SPLIT.split(clean_md(text)):
        s = norm(part.replace("\n", " ")).strip(" -–—•*")
        words = s.split()
        if not (MIN_WORDS <= len(words) <= MAX_WORDS):
            continue
        if sum(ch.lower() in letters for ch in s) < 0.6 * sum(ch.isalpha() for ch in s):
            continue                                     # mostly another language or script
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def add(src: Path, palace: str, title: str, source: str, licence: str, kind: str, text: str | None = None) -> Path:
    if palace not in PALACES:
        raise ValueError(f"palace must be one of {PALACES}")
    if kind not in KINDS:
        raise ValueError("licence must be open or private")
    if kind == "open" and not source:
        raise ValueError("an open text needs its source and licence, e.g. 'Wikisource, public domain'")
    body = text if text is not None else src.read_text(encoding="utf-8-sig")
    if text is None and src.suffix.lower() in (".md", ".markdown"):
        body = read_text_file(src)[1]
    folder = CORPUS / kind / palace
    folder.mkdir(parents=True, exist_ok=True)
    name = slug(title or (src.stem if src else "text"))
    dest, n = folder / f"{name}.md", 2
    while dest.exists():
        dest, n = folder / f"{name}-{n}.md", n + 1
    meta = {"title": norm(title or name), "palace": palace, "source": norm(source), "licence": licence,
            "added": dt.date.today().isoformat()}
    dest.write_text(header(meta) + body.strip() + "\n", encoding="utf-8", newline="\n")
    return dest


def texts(kind: str, palace: str) -> list[dict]:
    out = []
    for f in sorted((CORPUS / kind / palace).glob("*.md")):
        meta, body = read_text_file(f)
        sents = sentences(body, palace)
        out.append({"id": f.stem, "title": meta.get("title", f.stem), "source": meta.get("source", ""),
                    "licence": meta.get("licence", kind), "added": meta.get("added", ""), "sentences": sents})
    return out


def payload(kind: str, palace: str) -> dict:
    ts = texts(kind, palace)
    return {"about": f"Sentences of your {kind} texts (corpus/{kind}/{palace}), made by tools/corpus.py build. Never edit by hand.",
            "texts": [{k: t[k] for k in ("id", "title", "source", "licence", "added")} | {"n": len(t["sentences"])} for t in ts],
            "sentences": [[s, t["id"]] for t in ts for s in t["sentences"]]}


def dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=1) + "\n"


def unknown_words(palace: str, sents: list[str]) -> list[tuple[str, int, str]]:
    sys.path.insert(0, str(ROOT / "tools"))
    import build_explorer as B
    import forms
    known = {e[0].lower() for e in B.open_data(palace)["entries"]}
    tab = forms.table(palace)
    count, example = collections.Counter(), {}
    for s in sents:
        for w in re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)?", s.lower()):
            if len(w) < 3 or w in known or forms.analyse(w, known, tab):
                continue
            count[w] += 1
            example.setdefault(w, s)
    return [(w, n, example[w]) for w, n in count.most_common()]


def build(quiet: bool = False) -> dict:
    report = {}
    for palace in PALACES:
        for kind, name in (("open", "texts.json"), ("private", "texts_private.json")):
            p = payload(kind, palace)
            f = DATA / palace / name
            if p["texts"] or f.exists():
                f.write_text(dump(p), encoding="utf-8", newline="\n")
            report[(palace, kind)] = (len(p["texts"]), len(p["sentences"]))
        sents = [s for kind in KINDS for s, _ in payload(kind, palace)["sentences"]]
        if sents:
            HUNT.mkdir(exist_ok=True)
            rows = unknown_words(palace, sents)
            with (HUNT / f"{palace}-unknown.tsv").open("w", encoding="utf-8", newline="\n") as fh:
                fh.write("word\tseen\texample\n")
                for w, n, ex in rows:
                    fh.write(f"{w}\t{n}\t{ex}\n")
            report[(palace, "unknown")] = (len(rows), 0)
    if not quiet:
        for (palace, kind), (a, b) in report.items():
            if a or b:
                print(f"{palace:8} {kind:8} {a:5} " + ("texts, " + f"{b} sentences" if kind != "unknown" else "words the dictionary doesn't know yet (hunt/" + palace + "-unknown.tsv)"))
    return report


def private_keys() -> set[str]:
    """Clip keys (md5 of the tidied text, as audio_gaps/build_explorer make them) of private sentences."""
    sys.path.insert(0, str(ROOT / "tools"))
    import build_explorer as B
    out = set()
    for palace in PALACES:
        f = DATA / palace / "texts_private.json"
        if f.is_file():
            for s, _ in json.loads(f.read_text(encoding="utf-8")).get("sentences", []):
                out.add(B.clip_key(s))
    return out


def check() -> list[str]:
    errs = []
    for palace in PALACES:
        f = DATA / palace / "texts.json"
        want = payload("open", palace)
        have = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None
        if want["texts"] and have != want:
            errs.append(f"app/data/{palace}/texts.json is out of date: run python tools/corpus.py build")
        for t in want["texts"]:
            if not t["source"]:
                errs.append(f"corpus/open/{palace}/{t['id']}.md has no source/licence")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", nargs="?", choices=["add", "build"])
    ap.add_argument("file", nargs="?", type=Path)
    ap.add_argument("--palace")
    ap.add_argument("--title", default="")
    ap.add_argument("--source", default="")
    ap.add_argument("--licence", choices=KINDS, default="private")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        errs = check()
        for e in errs:
            print("✗", e)
        print("texts OK" if not errs else f"{len(errs)} problem(s)")
        return 1 if errs else 0
    if a.cmd == "add":
        dest = add(a.file, a.palace, a.title, a.source, a.licence, a.licence)
        print(f"kept {dest.relative_to(ROOT)}")
        build()
        return 0
    build()
    return 0


if __name__ == "__main__":
    sys.exit(main())
