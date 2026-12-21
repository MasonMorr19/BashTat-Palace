"""Which Bashkir and Tatar texts in BashTat can be played but have no recorded clip yet.

    python tools/audio_gaps.py                     # table: area, texts, recorded, missing
    python tools/audio_gaps.py --list tatar verbs  # the missing texts of one area
    python tools/audio_gaps.py --md gaps.md        # the table as Markdown

An "area" is a place in the apps with 🔊 / ▶ buttons (browser page and Streamlit), and its texts
are exactly what those buttons say: the same key (md5 of the tidied text) the apps look up.
The recorders use missing() to fill the gaps:
    python tools/tatar_voice/make_audio_tat.py --gaps
    python tools/bashkir_voice/rerecord_bak.py --gaps
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_explorer as B  # noqa: E402
import tatar_verbs as T  # noqa: E402

DATA = ROOT / "app" / "data"
CYR = re.compile(r"[А-Яа-яЁёӘәӨөҮүҖҗҢңҺһҘҙҪҫҠҡҒғ]")
GLOSS = re.compile(r"\s*\([^)]*[A-Za-z][^)]*\)\s*$")
# areas that are big and live mostly in the Dictionary: listed, but not recorded unless asked
OPTIONAL = {"dictionary", "sentences", "my texts"}  # "my texts" = whole books: hunt.bat records them


def tidy(text: str) -> str:
    """What the apps hash: spaces tidied, NFC, a trailing English gloss "(country)" removed."""
    return GLOSS.sub("", B.norm(text)).strip(" -–—:;,")


def ok(text) -> bool:
    return isinstance(text, str) and bool(CYR.search(text)) and not re.search(r"[A-Za-z]{3}", text)


def load(palace: str, name: str):
    f = DATA / palace / name
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def walk_pick(obj, keys: set[str], out: list[str]):
    """Every string under one of these keys, anywhere in the file."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in keys and isinstance(v, str):
                out.append(v)
            else:
                walk_pick(v, keys, out)
    elif isinstance(obj, list):
        for v in obj:
            walk_pick(v, keys, out)


def palace_walk(palace: str) -> list[str]:
    """Browser walk + Streamlit loci: station words, more words, lines, listen/speak, pook."""
    p = B.bashkir() if palace == "bashkir" else B.tatar()
    out = []
    for w in p["wings"]:
        for st in w.get("stations", []):
            out += [x.get("w", "") for x in st.get("words", []) + st.get("more", [])]
            out += [x.get("tt", "") for x in st.get("lines", [])]
            out += [(st.get(k) or {}).get("tt", "") for k in ("listen", "speak")]
        for x in w.get("pook", []):
            out.append(x["name"])
            for r in x.get("rooms", []):
                out += [r.get("word", ""), r.get("sentence", "")]
                out += [w["w"] for w in r.get("words_en", [])]          # Perch rooms: every word
                out += [s["t"] for s in r.get("sentences", [])]       # and every sentence
    return out


def verb_texts() -> list[str]:
    """Verb Lab: every infinitive and every chart form (all tenses, persons, yes and no)."""
    out = []
    for v in T.load():
        out.append(v["inf"])
        for t in [x[0] for x in T.TENSES]:
            for neg in (False, True):
                for pn in ([1, 4] if t == "imp" else range(6)):
                    out.append(T.form(v, t, pn, neg)["form"])
    return out


def streamlit_texts(palace: str) -> list[str]:
    out = []
    if palace == "bashkir":
        walk_pick(load(palace, "words.json"), {"bashkir"}, out)
        walk_pick(load(palace, "ural_batyr_epic.json"), {"bashkir"}, out)
        g = load(palace, "golden_light_data.json")
        walk_pick(g, {"bashkir", "bashkir_term"}, out)
        out += [str(x.get("example", "")).split(" ")[0] for x in g.get("alphabet", g.get("letters", [])) if isinstance(x, dict)]
        walk_pick(load(palace, "patterns.json"), {"bashkir"}, out)
    else:
        walk_pick(load(palace, "words.json"), {"bashkir"}, out)
        walk_pick(load(palace, "selam.json"), {"tt"}, out)
        walk_pick(load(palace, "expressions.json"), {"tt"}, out)
        walk_pick(load(palace, "verblab.json"), {"p3", "tat"}, out)
    return out


def grammar_texts() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools" / "tatar_voice"))
    import make_audio_tat as M
    return M.guide_texts()


def areas(palace: str) -> dict[str, list[str]]:
    o = B.open_data(palace)
    a = {"palace walk": palace_walk(palace), "streamlit rooms": streamlit_texts(palace)}
    if palace == "tatar":
        a["verbs"] = verb_texts()
        a["grammar"] = grammar_texts()
    a["my words"] = [t for e in o.get("mine", []) for t in (e["w"], e.get("sentence", "")) if t]
    a["my texts"] = [s for name in ("texts.json", "texts_private.json")
                     for s, _ in B.read_opt(DATA / palace / name).get("sentences", [])]
    a["dictionary"] = [e[0] for e in o["entries"]]
    a["sentences"] = [s[0] for s in o["sentences"]]
    clean = {}
    for name, texts in a.items():
        seen, keep = set(), []
        for t in texts:
            t = tidy(t) if ok(t) else ""
            if t and t not in seen:
                seen.add(t)
                keep.append(t)
        clean[name] = keep
    return clean


def have(palace: str) -> set[str]:
    """Clips that play everywhere: the mp3 exists and index.json knows its text."""
    folder = ROOT / B.CLIP_INDEX[palace]
    idx = folder / "index.json"
    known = set(json.loads(idx.read_text(encoding="utf-8"))) if idx.is_file() else set()
    return {f.stem for f in folder.glob("*.mp3")} & known


def missing(palace: str, include=None) -> list[str]:
    """Texts with no clip, in area order, each once. include: area names (default: all but OPTIONAL;
    "all" = every area, the big optional ones too)."""
    got, out, seen = have(palace), [], set()
    every = areas(palace)
    if include is not None and "all" in include:
        include = set(every)
    for name, texts in every.items():
        if (include is None and name in OPTIONAL) or (include is not None and name not in include):
            continue
        for t in texts:
            k = B.clip_key(t)
            if k not in got and k not in seen:
                seen.add(k)
                out.append(t)
    return out


def table() -> list[tuple]:
    rows = []
    for palace in B.CLIP_INDEX:
        got = have(palace)
        for name, texts in areas(palace).items():
            n = sum(B.clip_key(t) in got for t in texts)
            rows.append((palace, name, len(texts), n, len(texts) - n))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", nargs=2, metavar=("PALACE", "AREA"))
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    if a.list:
        palace, area = a.list
        print("\n".join(missing(palace, {area})))
        return
    lines = ["| Palace | Area | Texts | Recorded | Missing |", "|---|---|---|---|---|"]
    lines += [f"| {p} | {n}{' (optional)' if n in OPTIONAL else ''} | {t:,} | {r:,} | {m:,} |" for p, n, t, r, m in table()]
    print("\n".join(lines))
    if a.md:
        Path(a.md).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
