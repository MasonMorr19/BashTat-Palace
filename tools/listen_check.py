"""Listen to every recorded clip and score how well it matches its text, to find the ones to record again.

    pip install uroman transformers torch av
    python tools/listen_check.py                       # every clip of the four palaces, words first
    python tools/listen_check.py --palace russian      # one palace
    python tools/listen_check.py --letters 3           # only words of up to three letters
    python tools/listen_check.py --worst 40            # show the lowest scores so far, listen to nothing

A speech model (MahmoudAshraf/mms-300m-1130-forced-aligner, about 1.2 GB, from the Hugging Face cache, offline)
writes what it hears in Latin letters. The score is how much less likely the real text is than the model's own best
guess, per letter: 0 is a perfect match, about -1 is usual, under -3 is suspicious. In a trial (40 clips a language,
2026-12-23) it told the right text from a wrong one in 98 to 100% of pairs. It cannot hear wrong stress, and it is
less sure about very short words, so a low score means "listen to this one", not "this is wrong".

Scores go to audio_check/<palace>.tsv (clip, score, heard, text). Stop with Ctrl+C or a file named STOP in that
folder; run again to go on. --push commits and pushes the scores to the current branch (never main) as it goes.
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
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audio_check"
STOP = OUT / "STOP"
MODEL = "MahmoudAshraf/mms-300m-1130-forced-aligner"
CLIPS = {"russian": ("rus", ROOT / "palaces/russian/audio_rus"), "bashkir": ("bak", ROOT / "palaces/bashkir/app/audio_bak"),
         "tatar": ("tat", ROOT / "palaces/tatar/audio_tat"), "turkish": ("tur", ROOT / "palaces/turkish/audio_tr")}


def letters(text: str) -> int:
    return len(re.sub(r"\W", "", text))


def text_of(entry: dict) -> str:
    """The words that were said: numbers as the recorder spelled them."""
    return entry.get("said") or entry["text"] if re.search(r"\d", entry["text"]) else entry["text"]


class Listener:
    def __init__(self, threads: int = 2):
        os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
        import torch
        import uroman
        from huggingface_hub import hf_hub_download
        from transformers import Wav2Vec2ForCTC
        torch.set_num_threads(threads)
        self.torch, self.uroman = torch, uroman.Uroman()
        self.vocab = json.loads(Path(hf_hub_download(MODEL, "vocab.json")).read_text(encoding="utf-8"))
        self.sign = {v: k for k, v in self.vocab.items()}
        self.model = torch.ao.quantization.quantize_dynamic(
            Wav2Vec2ForCTC.from_pretrained(MODEL, dtype=torch.float32).eval(), {torch.nn.Linear}, dtype=torch.qint8)

    def latin(self, text: str, lang: str) -> str:
        t = re.sub(r"[^\w\s]", " ", unicodedata.normalize("NFC", text).lower())
        return re.sub(r"[^a-z']", "", str(self.uroman.romanize_string(t, lcode=lang)).lower())

    def wave(self, path):
        import av
        import numpy as np
        parts, rs = [], av.AudioResampler("s16", "mono", 16000)
        with av.open(str(path)) as c:
            for f in c.decode(audio=0):
                parts += [g.to_ndarray().ravel() for g in rs.resample(f)]
        return np.concatenate(parts).astype(np.float32) / 32768

    def score(self, wave, latin: str) -> tuple[float, str]:
        torch = self.torch
        x = (wave - wave.mean()) / (wave.std() + 1e-7)
        with torch.inference_mode():
            lp = torch.log_softmax(self.model(torch.from_numpy(x)[None]).logits[0].float(), -1)
        best = lp.argmax(-1).tolist()
        heard = "".join(self.sign[c] for i, c in enumerate(best) if c and (i == 0 or best[i - 1] != c))
        y = torch.tensor([self.vocab[c] for c in latin if c in self.vocab])
        if not len(y) or len(y) > len(lp):
            return -99.0, heard
        nll = torch.nn.functional.ctc_loss(lp[:, None], y[None], torch.tensor([len(lp)]), torch.tensor([len(y)]),
                                           blank=0, reduction="sum").item()
        return round((-nll - lp.max(-1).values.sum().item()) / len(y), 3), heard


def worker(jobs, done, threads):
    ear = Listener(threads)
    done.put(None)
    while (job := jobs.get()) is not None:
        palace, clip, text = job
        lang, folder = CLIPS[palace]
        try:
            s, heard = ear.score(ear.wave(folder / f"{clip}.mp3"), ear.latin(text, lang))
        except Exception as exc:  # an unreadable clip is a finding, not a reason to stop
            s, heard = -99.0, f"{type(exc).__name__}"
        done.put((palace, clip, s, heard, text))


def scores(palace: str) -> dict[str, tuple[float, str, str]]:
    f = OUT / f"{palace}.tsv"
    if not f.is_file():
        return {}
    rows = (line.split("\t") for line in f.read_text(encoding="utf-8").splitlines() if line.count("\t") == 3)
    return {k: (float(s), h, t) for k, s, h, t in rows}


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")


def push(n: int, total: int) -> str:
    if git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip() in ("main", "HEAD"):
        return "not pushed: switch to a branch first"
    git("add", "-f", "--", *[str(f) for f in OUT.glob("*.tsv")])
    git("commit", "-q", "-m", f"Audio check: {n:,} of {total:,} clips heard [skip ci]\n\n"
                              "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>")
    p = git("push", "-q", "origin", "HEAD")
    return "scores pushed" if p.returncode == 0 else "push failed, will try again: " + p.stderr.strip()[-150:]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--palace", choices=list(CLIPS))
    ap.add_argument("--letters", type=int, default=0)
    ap.add_argument("--words", action="store_true", help="single words only, no sentences")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=2, help="each one needs about 2.5 GB of memory")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--push", action="store_true")
    ap.add_argument("--worst", type=int, default=0)
    a = ap.parse_args(argv)
    palaces = [a.palace] if a.palace else list(CLIPS)
    if a.worst:
        for p in palaces:
            for k, (s, h, t) in sorted(scores(p).items(), key=lambda x: x[1][0])[: a.worst]:
                print(f"{p}\t{s}\t{t}\theard: {h}")
        return
    OUT.mkdir(exist_ok=True)
    todo, had = [], 0
    for p in palaces:
        old = scores(p)
        for k, e in json.loads((CLIPS[p][1] / "index.json").read_text(encoding="utf-8")).items():
            word = " " not in e["text"].strip()
            if not (a.letters or a.words) or (word and letters(e["text"]) <= (a.letters or 999)):
                had += k in old
                if k not in old:
                    todo.append((p, k, " ".join(text_of(e).split())))
    todo.sort(key=lambda j: (" " in j[2], list(CLIPS).index(j[0]), len(j[2])))      # single words first
    if a.limit:
        todo = todo[: a.limit]
    total = had + len(todo)
    print(f"{total:,} clips, {had:,} heard already, {len(todo):,} to hear now", flush=True)
    if not todo:
        return
    ctx = mp.get_context("spawn")
    jobs, done = ctx.Queue(a.workers * 8), ctx.Queue()
    team = [ctx.Process(target=worker, args=(jobs, done, a.threads), daemon=True) for _ in range(a.workers)]
    for w in team:
        w.start()
    for _ in team:
        done.get(timeout=600)
    files = {p: (OUT / f"{p}.tsv").open("a", encoding="utf-8", newline="\n") for p in palaces}
    t0, n, sent, note, it, busy = time.time(), 0, time.time(), "", iter(todo), 0
    letters_left, letters_done, ended = sum(len(j[2]) + 6 for j in todo), 0, False
    try:
        while True:
            while not ended and busy < a.workers * 4:
                job = None if STOP.exists() else next(it, None)
                if job is None:
                    ended = True
                    break
                jobs.put(job)
                busy += 1
            if not busy:
                break
            palace, clip, s, heard, text = done.get(timeout=300)
            busy, n, letters_done = busy - 1, n + 1, letters_done + len(text) + 6
            files[palace].write(f"{clip}\t{s}\t{heard}\t{text}\n")
            if n % 50 == 0:
                for f in files.values():
                    f.flush()
                left = (time.time() - t0) / letters_done * (letters_left - letters_done)
                if a.push and time.time() - sent > 1200:
                    sent, note = time.time(), f" · {time.strftime('%H:%M')} {push(had + n, total)}"
                print(f"\r{had + n:,} of {total:,} heard · {(time.time() - t0) / n:.2f} s a clip · about "
                      f"{int(left // 3600)} h {int(left % 3600 // 60)} min left · last: {text[:24]} {s}{note}      ", end="", flush=True)
    finally:
        for f in files.values():
            f.close()
        for w in team:
            w.terminate()
    print(f"\nheard {n:,} clips in {(time.time() - t0) / 60:.0f} min" + (" · " + push(had + n, total) if a.push else ""), flush=True)


if __name__ == "__main__":
    main()
