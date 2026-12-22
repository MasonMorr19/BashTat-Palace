#!/usr/bin/env python3
"""Word inbox: bring the words you collected offline into BashTat.

    python tools/import_words.py            # import every row waiting in inbox/<palace>.tsv
    python tools/import_words.py --dry-run  # show what would happen, change nothing
    python tools/import_words.py --check    # CI: inbox files and my_words.json are well formed

How words reach the inbox, with or without internet:
  * type them into inbox/bashkir.tsv, inbox/tatar.tsv or inbox/turkish.tsv (Excel or Notepad;
    one row per word, columns separated by TABs; lines starting with # are ignored), or
  * use the app's ➕ Add word room: on BashTat.bat (localhost) it writes the row straight into
    the inbox file; opened as a plain file it keeps the rows and offers them as a TSV download.

Columns: word, english, place, room, sentence, sentence_english, source.  Only `word` and
`english` are needed.  `place` is a Perch id or name, `room` one of eagle gate path heart
close listen lookout.  `source` says where the word came from (a book page, a sign, a video title, a friend).

For each row this script:
  1. skips it if the palace already knows the word (open lexicon, palace words, your words);
  2. looks for its twin in the other Minds: same English meaning, and for Bashkir-Tatar also the
     Apertium twin list (net/twins.json); twins found this way are marked "same English";
  3. adds it to app/data/<palace>/my_words.json with the date and your source;
  4. moves the imported rows to inbox/done/<date>-<palace>.tsv and leaves an empty inbox.
New words and sentences then show up in the Dictionary, Example Sentences, the Perch room you
named, and in tools/audio_gaps.py as the area "my words", so record_audio.bat records them next.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "app" / "data"
INBOX = ROOT / "inbox"
PALACES = ("bashkir", "tatar", "turkish")
COLS = ["word", "english", "place", "room", "sentence", "sentence_english", "source"]
ROOMS = ("eagle", "gate", "path", "heart", "close", "listen", "lookout")
LIMIT = 300  # characters per cell


def norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", str(text or "")).split())


def key(text: str) -> str:
    return norm(text).lower()


def read_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def mine_path(palace: str) -> Path:
    return DATA / palace / "my_words.json"


def mine(palace: str) -> dict:
    return read_json(mine_path(palace), {"about": "", "entries": []})


def known(palace: str) -> dict[str, str]:
    """Every word the palace already holds -> its English (lexicon, palace words, your words)."""
    out = {}
    for e in read_json(DATA / palace / "lexicon.json", {}).get("entries", []):
        out.setdefault(key(e["w"]), e.get("en", ""))
    for w in read_json(DATA / palace / "words.json", []) or []:
        for k in ("bashkir", "tatar", "turkish", "word"):
            if w.get(k):
                out.setdefault(key(w[k]), w.get("english", ""))
                break
    for e in mine(palace)["entries"]:
        out.setdefault(key(e["w"]), e["en"])
    return out


def meaning(en: str) -> str:
    """The first sense, lower case, without a leading 'to ' or 'a ', for matching twins."""
    s = key(str(en).split(";")[0].split(",")[0].split("(")[0]).strip(" .")
    for lead in ("to ", "a ", "an ", "the "):
        if s.startswith(lead):
            s = s[len(lead):]
    return s


def twins(palace: str, word: str, en: str, books: dict) -> list[dict]:
    out, m = [], meaning(en)
    pairs = read_json(DATA / "net" / "twins.json", {}).get("pairs", [])
    if palace in ("bashkir", "tatar"):
        side = 0 if palace == "tatar" else 1
        other = "bashkir" if palace == "tatar" else "tatar"
        for p in pairs:
            if key(p[side]) == key(word):
                out.append({"palace": other, "w": p[1 - side], "via": "Apertium twin list"})
                break
    for other, book in books.items():
        if other == palace or any(t["palace"] == other for t in out) or not m:
            continue
        hits = sorted(w for w, e in book.items() if meaning(e) == m and " " not in w)
        if hits:
            out.append({"palace": other, "w": hits[0], "via": "same English"})
    return out


def inbox_files(palace: str) -> list[Path]:
    """inbox/<palace>.tsv plus any file the app downloaded, e.g. inbox/bashtat-inbox-tatar-2026-12-21.tsv."""
    main = INBOX / f"{palace}.tsv"
    extra = sorted(INBOX.glob(f"bashtat-inbox-{palace}*.tsv"))
    return ([main] if main.is_file() else []) + extra


def fetch_downloads(folder: Path) -> list[str]:
    """Move the app's downloaded inbox files (bashtat-inbox-<palace>-*.tsv) from Downloads into inbox/."""
    moved = []
    if folder.is_dir():
        INBOX.mkdir(exist_ok=True)
        for f in sorted(folder.glob("bashtat-inbox-*.tsv")):
            dest = INBOX / f.name
            if not dest.exists():
                f.replace(dest)
                moved.append(f.name)
    return moved


def rows(palace: str) -> list[dict]:
    out = []
    for path in inbox_files(palace):
        out += read_rows(path)
    return out


def read_rows(path: Path) -> list[dict]:
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.reader(f, delimiter="\t"), 1):
            if not r or not "".join(r).strip() or r[0].lstrip().startswith("#"):
                continue
            if i == 1 and key(r[0]) == "word":
                continue
            row = {c: norm(r[n]) if n < len(r) else "" for n, c in enumerate(COLS)}
            row["line"] = f"{path.name}:{i}"
            out.append(row)
    return out


def problems(palace: str, row: dict) -> list[str]:
    bad = []
    if not row["word"]:
        bad.append("no word")
    if row["english"] in ("", "?"):
        bad.append("no English meaning yet (write it in the english column)")
    if row["room"] and row["room"].lower() not in ROOMS:
        bad.append(f"room must be one of {', '.join(ROOMS)}")
    if any(len(row[c]) > LIMIT for c in COLS):
        bad.append(f"a cell is longer than {LIMIT} characters")
    return bad


def perch(palace: str, place: str) -> str:
    """A place name or id -> the Perch id ('' if none matches)."""
    if not place:
        return ""
    if palace == "turkish":
        items = read_json(DATA / "turkish" / "pook.json", {}).get("pook", [])
    else:
        items = read_json(DATA / palace / "pook.json", {}).get("pook", [])
    def bare(t):
        t = key(t)
        return t[4:] if t.startswith("the ") else t
    k = bare(place)
    for x in items:
        if k in (bare(x.get("id", "")), bare(x.get("name", "")), bare(x.get("en", ""))):
            return x["id"]
    return ""


def run(dry: bool = False, today: str | None = None) -> dict:
    today = today or dt.date.today().isoformat()
    books = {p: known(p) for p in PALACES}
    report = {}
    for palace in PALACES:
        waiting = rows(palace)
        if not waiting:
            continue
        data, added, skipped, bad = mine(palace), [], [], []
        for r in waiting:
            why = problems(palace, r)
            if why:
                bad.append((r, why))
                continue
            if key(r["word"]) in books[palace]:
                skipped.append(r)
                continue
            e = {"w": r["word"], "en": r["english"], "src": r["source"] or "your word inbox", "added": today}
            pid = perch(palace, r["place"])
            if r["place"]:
                e["place"] = pid or r["place"]
                if not pid:
                    e["place_unknown"] = True
            if r["room"]:
                e["room"] = r["room"].lower()
            if r["sentence"]:
                e["sentence"] = r["sentence"]
                if r["sentence_english"]:
                    e["sentence_en"] = r["sentence_english"]
            tw = twins(palace, r["word"], r["english"], books)
            if tw:
                e["twins"] = tw
            data["entries"].append(e)
            books[palace][key(r["word"])] = r["english"]
            added.append(e)
        report[palace] = {"added": added, "skipped": skipped, "bad": bad}
        if dry:
            continue
        if added:
            mine_path(palace).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        done = [r for r in waiting if r not in [b[0] for b in bad]]
        if done:
            (INBOX / "done").mkdir(exist_ok=True)
            arch = INBOX / "done" / f"{today}-{palace}.tsv"
            new = not arch.is_file()
            with arch.open("a", encoding="utf-8", newline="") as f:
                w = csv.writer(f, delimiter="\t", lineterminator="\n")
                if new:
                    w.writerow(COLS)
                for r in done:
                    w.writerow([r[c] for c in COLS])
        # keep only the rows that need fixing, so nothing is lost; downloaded extra files are used up
        for extra in inbox_files(palace)[1:] if (INBOX / f"{palace}.tsv").is_file() else inbox_files(palace):
            extra.unlink()
        with (INBOX / f"{palace}.tsv").open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(COLS)
            for r, _ in bad:
                w.writerow([r[c] for c in COLS])
    return report


def check() -> list[str]:
    errs = []
    for palace in PALACES:
        path = INBOX / f"{palace}.tsv"
        if not path.is_file():
            errs.append(f"{path.relative_to(ROOT)} is missing")
        else:
            head = path.read_text(encoding="utf-8-sig").splitlines()[:1]
            if head != ["\t".join(COLS)]:
                errs.append(f"{path.relative_to(ROOT)}: first line must be the column names")
        seen = set()
        for e in mine(palace)["entries"]:
            if not e.get("w") or not e.get("en") or not e.get("src"):
                errs.append(f"{palace} my_words: entry without w/en/src: {e}")
            if key(e.get("w", "")) in seen:
                errs.append(f"{palace} my_words: {e['w']} twice")
            seen.add(key(e.get("w", "")))
            if e.get("room") and e["room"] not in ROOMS:
                errs.append(f"{palace} my_words: {e['w']} has room {e['room']}")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--downloads", type=Path, default=Path.home() / "Downloads",
                    help="also take bashtat-inbox-*.tsv files the app saved here (default: your Downloads)")
    a = ap.parse_args()
    if a.check:
        errs = check()
        for e in errs:
            print("✗", e)
        print("word inbox OK" if not errs else f"{len(errs)} problem(s)")
        return 1 if errs else 0
    if not a.dry_run:
        for name in fetch_downloads(a.downloads):
            print(f"took {name} from {a.downloads}")
    rep = run(dry=a.dry_run)
    if not rep:
        print("The inbox is empty: add rows to inbox/<palace>.tsv or use ➕ Add word in the app.")
        return 0
    for palace, r in rep.items():
        print(f"\n== {palace}: {len(r['added'])} new, {len(r['skipped'])} already known, {len(r['bad'])} to fix")
        for e in r["added"]:
            tw = ", ".join(f"{t['palace']} {t['w']} ({t['via']})" for t in e.get("twins", []))
            print(f"  + {e['w']} = {e['en']}" + (f"   twins: {tw}" if tw else "") +
                  ("   (place not found: kept as typed)" if e.get("place_unknown") else ""))
        for x in r["skipped"]:
            print(f"  = {x['word']} (already in the dictionary)")
        for x, why in r["bad"]:
            print(f"  ✗ {x['line']}: {x['word'] or '?'}: {'; '.join(why)} (left in the inbox)")
    if a.dry_run:
        print("\nDry run: nothing changed.")
    else:
        print("\nNext: python tools/build_explorer.py (done by import_words.bat), then record_audio.bat "
              "records the new words (area 'my words' in tools/audio_gaps.py).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
