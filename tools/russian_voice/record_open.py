"""Record the most common words of the open Russian dictionary (sentences: make_audio_rus.py, batch recorder).

    python tools/russian_voice/record_open.py              # the 2,000 most common words
    python tools/russian_voice/record_open.py --list       # show the choice, record nothing
    python tools/russian_voice/record_open.py --words 4000
    python tools/russian_voice/record_open.py --all --push # every dictionary word, common ones first, pushed 600 at a time

"Common" means used most often in our own example sentences, counted by dictionary form: "книгу" counts for
"книга", using the inflection tables of Wiktionary. The list is common_words.txt beside this file, made with
    python tools/russian_voice/record_open.py --rank ../open_data
from kaikki/russian.jsonl there. A form of several words shares its count between them.
Same voice and file names as tools/nature_media.py, in several processes. Stop with Ctrl+C or a file named STOP in
palaces/russian/audio_rus; run it again to go on. Nothing is committed or pushed unless you add --push
(never to main; halfway batches carry [skip ci], and a failed push is tried again with the next batch).
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import re
import subprocess
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools")]
DATA = ROOT / "app" / "data" / "russian"
OUT = ROOT / "palaces" / "russian" / "audio_rus"
STOP = OUT / "STOP"
RUS = re.compile(r"[а-яё]+(?:-[а-яё]+)*")
RANK = Path(__file__).with_name("common_words.txt")
SHORT = set("я ты он мы вы не на и у с о к а в но да бы же ли то за от до из по об ни уж ну".split())
LEAVE_OUT = {"негр", "кака"}        # a slur to English ears; a nursery word that only shares its forms with какой
SKIP_TAGS = {"vulgar", "offensive", "derogatory", "slur", "obsolete", "archaic", "dated", "dialectal", "rare", "slang", "ethnic", "Internet"}
# The people in the sentences: without this, "Тома" would count for "томат" and "Мэри" for "мэрия".
NAMES = re.compile(r"\b(?:Том(?:а|у|ом|е)?|Мэри|Джон\w*|Мари\w*|Ник\w?)\b")


def load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def bare(text: str) -> str:
    return unicodedata.normalize("NFC", unicodedata.normalize("NFD", text).replace("\u0301", "").replace("\u0300", "")).lower()


def form_table(lines, heads: set[str]) -> dict[str, set[str]]:
    """Inflected form -> the dictionary words it belongs to, from kaikki.org lines."""
    table: dict[str, set[str]] = {}
    for line in lines:
        e = json.loads(line)
        w = bare(e.get("word", ""))
        if not e["word"].islower() or w not in heads or e.get("pos") in ("name", "character", "suffix", "prefix", "phrase", "proverb"):
            continue
        senses = [set(x.get("tags", [])) for x in e.get("senses", [])]
        if not senses or all({"form-of", "alt-of"} & t or SKIP_TAGS & t for t in senses):
            continue
        for f in [w] + [bare(x.get("form", "")) for x in e.get("forms", []) if "romanization" not in x.get("tags", [])]:
            if RUS.fullmatch(f):
                table.setdefault(f, set()).add(w)
    return table


def common_words(table: dict[str, set[str]], sentences: list[dict]) -> list[str]:
    """Dictionary words by how often the sentences use them, most used first."""
    n = Counter()
    for s in sentences:
        for form in RUS.findall(NAMES.sub(" ", s["t"]).lower()):
            found = table.get(form, ())
            if form in found:           # "как" is как, not also a rare word whose plural looks like it
                found = {form}
            for w in found:
                n[w] += 1 / len(found)
    return sorted((w for w in n if n[w] >= 1 and w not in LEAVE_OUT and (len(w) > 2 or w in SHORT)), key=lambda w: (-n[w], w))


def choose(words: int, everything: bool = False) -> list[str]:
    ranked = RANK.read_text(encoding="utf-8").split()
    if not everything:
        return ranked[:words]
    # endings and beginnings (-ся, авиа-) are not words anyone says alone
    rest = [e["w"] for e in load("lexicon.json")["entries"] if not (e["w"].startswith("-") or e["w"].endswith("-"))]
    return list(dict.fromkeys(ranked + rest))


def save_batch(done: int, total: int) -> None:
    """Commit the clips and push this branch. The recordings are safe on disk whatever happens here."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    branch = git("branch", "--show-current").stdout.strip()
    if branch in ("", "main"):
        raise SystemExit("--push needs a branch of its own, never main")
    git("add", "--", str(OUT), f":(exclude){STOP.relative_to(ROOT).as_posix()}")
    git("commit", "-q", "-m", f"Russian dictionary clips: {done:,} of {total:,} [skip ci]")
    r = git("push", "-q", "-u", "origin", branch)
    print("  saved and pushed" if r.returncode == 0 else "  saved here; push failed, trying again with the next batch: " + r.stderr[-200:], flush=True)


def worker(jobs, done):
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    import nature_media as N
    voice, idx = {}, {"russian": {}}
    import torch
    for text in iter(jobs.get, None):
        try:
            N.record("russian", text, voice, idx)
            torch.set_num_threads(1)
            done.put((text, *idx["russian"].popitem()))
        except Exception as exc:
            done.put((text, None, f"{type(exc).__name__}: {exc}"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--words", type=int, default=2000)
    ap.add_argument("--all", action="store_true", help="every dictionary word, the common ones first")
    ap.add_argument("--push", action="store_true", help="commit and push after every --batch words")
    ap.add_argument("--batch", type=int, default=600)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--rank", type=Path, metavar="FOLDER", help="make common_words.txt again from FOLDER/kaikki/russian.jsonl")
    a = ap.parse_args(argv)
    if a.rank:
        heads = {bare(e["w"]) for e in load("lexicon.json")["entries"]}
        with (a.rank / "kaikki" / "russian.jsonl").open(encoding="utf-8") as f:
            ranked = common_words(form_table(f, heads), load("examples.json")["sentences"])[:6000]
        RANK.write_text("\n".join(ranked) + "\n", encoding="utf-8", newline="\n")
        print(f"{len(ranked):,} words ranked")
        return
    from build_explorer import clip_key
    index = json.loads((OUT / "index.json").read_text(encoding="utf-8"))
    picked = choose(a.words, a.all)
    todo = [t for t in picked if clip_key(t) not in index or not (OUT / (clip_key(t) + ".mp3")).is_file()]
    print(f"{len(picked):,} chosen, {len(picked) - len(todo):,} already recorded, {len(todo):,} to do", flush=True)
    if a.list or not todo:
        print(" · ".join(picked[:60]), "...", " · ".join(picked[-15:]))
        return
    import nature_media as N
    STOP.unlink(missing_ok=True)
    jobs, done, t0, bad, made = mp.Queue(), mp.Queue(), time.time(), [], 0
    for t in todo + [None] * a.workers:
        jobs.put(t)
    ps = [mp.Process(target=worker, args=(jobs, done), daemon=True) for _ in range(a.workers)]
    for p in ps:
        p.start()
    try:
        for i in range(1, len(todo) + 1):
            text, key, e = done.get(timeout=300)
            if key is None:
                bad.append(f"{text}: {e}")
            else:
                index[key], made = e, made + 1
            if i % 50 == 0 or i == len(todo):
                N.checkpoint("russian", index)
                left = (time.time() - t0) / i * (len(todo) - i)
                print(f"{i:,}/{len(todo):,} · about {left / 60:.0f} min left · {text}", flush=True)
            if a.push and i % a.batch == 0:
                N.checkpoint("russian", index)
                save_batch(len(picked) - len(todo) + i, len(picked))
            if STOP.exists():
                break
    finally:
        jobs.cancel_join_thread()          # after STOP the queue still holds words: do not wait for them
        N.checkpoint("russian", index)
        for p in ps:
            p.terminate()
    if a.push:
        save_batch(len(picked) - len(todo) + made, len(picked))
    print(f"done: {made:,} recorded, {len(bad)} could not be said", *bad[:10], sep="\n  ")


if __name__ == "__main__":
    main()
