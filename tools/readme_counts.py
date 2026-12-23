"""Refresh the "At a glance" numbers in README.md from the app's own data.

    python tools/readme_counts.py           # rewrite the block between the two markers
    python tools/readme_counts.py --check   # say whether the block is up to date (exit 1 if not)

Run it after tools/build_explorer.py. Everything outside the markers is written by hand.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
START, END = "<!-- counts:start -->", "<!-- counts:end -->"
ICON = {"bashkir": "🦅 Bashkort", "tatar": "🕌 Tatar", "turkish": "🌹 Turkish", "russian": "🌲 Russian"}
AUDIO = {"bashkir": "palaces/bashkir/app/audio_bak", "tatar": "palaces/tatar/audio_tat",
         "turkish": "palaces/turkish/audio_tr", "russian": "palaces/russian/audio_rus"}
SHARED = {"Nature walk", "Everyday life", "Journey across Russia"}


def read(path: str, default=None):
    f = ROOT / path
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else default


def data() -> dict:
    s = (ROOT / "explorer" / "data.js").read_text(encoding="utf-8")
    return json.loads(s[s.index("{"):s.rindex("}") + 1])


def row(p: dict) -> list[int]:
    own = [w for w in p["wings"] if w["name"] not in SHARED]
    stations = [s for w in own for s in w["stations"]]
    perches = [x for w in own for x in w["pook"]]
    words = {c["w"] for w in p["wings"] for s in w["stations"] for c in s["words"]}
    words |= {y["w"] for w in p["wings"] for x in w["pook"] for r in x["rooms"] for y in r.get("words_en", [])}
    pictures = [f for f in (ROOT / "palaces" / p["id"] / "pictures").glob("*.jpg") if not re.search(r"\.v\d+\.jpg$", f.name)]
    return [len(own), len(stations), len(perches), len(words),
            len((read(f"app/data/{p['id']}/lexicon.json", {}) or {}).get("entries", [])),
            len((read(f"app/data/{p['id']}/examples.json", {}) or {}).get("sentences", [])),
            len(list((ROOT / AUDIO[p["id"]]).glob("*.mp3"))), len(pictures)]


def block() -> str:
    d = data()
    rows = {p["id"]: row(p) for p in d["palaces"]}
    shared = [w for w in d["palaces"][-1]["wings"] if w["name"] in SHARED]
    places = sum(len(w["stations"]) for w in shared)
    concepts = len({c["w"] for w in shared for s in w["stations"] for c in s["words"]})
    net = read("net/bashtat_net.json")["counts"]
    head = ["Own loci", "Own stations", "Own Perches", "Different words in the walks", "Dictionary entries",
            "Example sentences", "Voice clips", "Pictures"]
    out = [START, "| | " + " | ".join(ICON[i] for i in rows) + " |", "|---|" + "---:|" * len(rows)]
    out += [f"| {h} | " + " | ".join(f"{rows[i][n]:,}" for i in rows) + " |" for n, h in enumerate(head)]
    out += ["", f"**Shared by all four:** {len(shared)} illustrated walks, {places} places, {concepts} words, each in four languages. "
            f"Their stations and Perches are counted here, not in the table; their words are counted in every Mind.",
            f"**BashTat Net:** {net['nodes']:,} nodes, {net['edges']:,} links. "
            f"**All together:** {sum(r[6] for r in rows.values()):,} voice clips and {sum(r[7] for r in rows.values()):,} pictures.", END]
    return "\n".join(out)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    raw = README.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    text = raw.replace("\r\n", "\n")
    if text.count(START) != 1 or text.count(END) != 1:
        raise SystemExit("README.md: the two counts markers must appear once each")
    new = text[:text.index(START)] + block() + text[text.index(END) + len(END):]
    if new == text:
        print("README counts are up to date")
        return 0
    if "--check" in argv:
        print("README counts are out of date: run python tools/readme_counts.py")
        return 1
    README.write_bytes(new.replace("\n", nl).encode("utf-8"))
    print("README counts refreshed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
