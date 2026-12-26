"""Record badly said words again: say each one inside a short sentence, cut it out, and keep the best take.

    python tools/retake.py --letters 3 --below -2      # words of up to three letters that scored under -2
    python tools/retake.py --palace russian --below -3 # every single word of one palace under -3
    python tools/retake.py --apply                     # put the takes that are waiting in the palaces

The voices were trained on whole sentences, so a word of two or three letters on its own often comes out as another
sound ("ров" was heard as "yakh"). Inside "слово ров говорят" the same voice says it well. The voice itself tells how
long every letter lasts, so the word is cut out exactly there. Eight takes (four little sentences, two tries) are
heard by tools/listen_check.py, which must have scored the clips first; the best one is kept only if it scores at
least 0.7 better than the clip we have. Takes wait in retakes/<palace>/ (not in git), with retakes/<palace>.tsv:
clip, old score, new score, what was heard, text. Only --apply changes a palace.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listen_check as L  # noqa: E402

OUT = L.ROOT / "retakes"
BETTER = 0.7
LEVEL = {"bashkir": 0.226, "tatar": 0.075, "turkish": 0.153, "russian": 0.191}   # how loud each palace's clips are
CARRY = {
    "rus": [("это ", ""), ("слово ", " говорят"), ("", " это слово"), ("слово ", "")],
    "tat": [("бу ", ""), ("ул ", " диде"), ("", " дигән сүз"), ("бу сүз ", "")],
    "bak": [("был ", ""), ("ул ", " тине"), ("", " тигән һүҙ"), ("был һүҙ ", "")],
    "tur": [("bu ", ""), ("o ", " dedi"), ("", " kelimesi"), ("bu kelime ", "")],
}


def spell(text: str, voice: str, vocab: set[str]) -> str:
    """The letters this voice knows, as the palace's own recorder writes them (without beats)."""
    if voice == "tat":
        from tatar_voice.make_audio_tat import speakable
    elif voice == "tur":
        from turkish_voice.make_audio_tr import speakable
    elif voice == "bak":
        from bashkir_voice.rerecord_bak import bak
        speakable = bak.speakable
    else:
        from russian_voice.make_audio_rus import speakable
    return speakable(text, vocab)


class Voice:
    def __init__(self, voice: str):
        from transformers import AutoTokenizer, VitsModel
        name = f"facebook/mms-tts-{voice}"
        self.voice, self.tok, self.model = voice, AutoTokenizer.from_pretrained(name), VitsModel.from_pretrained(name).eval()
        self.vocab, self.rate, self.last = set(self.tok.get_vocab()), self.model.config.sampling_rate, None
        self.model.duration_predictor.register_forward_hook(lambda m, i, out: setattr(self, "last", out))

    def say(self, text: str, before: str, after: str, seed: int, pace: float = 0.8):
        import numpy as np
        import torch
        word = spell(text, self.voice, self.vocab)
        pre = spell(before, self.voice, self.vocab) + " " if before else ""
        post = " " + spell(after, self.voice, self.vocab) if after else ""
        if not word:
            raise ValueError("nothing to say")
        whole = pre + word + post
        self.model.speaking_rate, self.model.noise_scale, self.model.noise_scale_duration = pace, 0.3, 0.3
        torch.manual_seed(seed)
        with torch.inference_mode():
            w = self.model(**self.tok(whole, return_tensors="pt")).waveform[0].numpy()
        frames = torch.ceil(torch.exp(self.last[0, 0]) / pace).numpy()      # blank, letter, blank, letter, ... blank
        if len(frames) != 2 * len(whole) + 1:
            raise ValueError("letters and sounds do not line up")
        edge = np.concatenate([[0], np.cumsum(frames)])
        hop = len(w) / edge[-1]
        start = int(edge[2 * len(pre)] * hop)
        end = int(edge[2 * (len(pre) + len(word)) + 1] * hop) if post else len(w)
        w = w[start:end].copy()
        n = min(int(self.rate * 0.01), len(w) // 4)                         # no clicks at the cuts
        w[:n] *= np.linspace(0, 1, n)
        w[len(w) - n:] *= np.linspace(1, 0, n)
        gap = np.zeros(int(self.rate * 0.05), dtype=w.dtype)
        return np.concatenate([gap, w, np.zeros(int(self.rate * 0.3), dtype=w.dtype)])


def loud(w) -> float:
    import numpy as np
    n = len(w) // 160
    return float(np.percentile(np.sqrt((w[: n * 160].reshape(n, 160) ** 2).mean(1)), 95))


def write(w, rate: int, path: Path):
    import av
    import numpy as np
    pcm = (np.clip(w, -1, 1) * 32767).astype(np.int16)
    tmp = path.with_suffix(".part")
    with av.open(str(tmp), "w", format="mp3") as c:
        s = c.add_stream("mp3", rate=rate)
        s.layout = "mono"
        f = av.AudioFrame.from_ndarray(pcm[None, :], format="s16", layout="mono")
        f.sample_rate = rate
        for p in s.encode(f) + s.encode(None):
            c.mux(p)
    tmp.replace(path)


def worker(jobs, done, threads):
    ear, voices = L.Listener(threads), {}
    while (job := jobs.get()) is not None:
        palace, clip, text, voice, old = job
        try:
            v = voices.get(voice) or voices.setdefault(voice, Voice(voice))
            latin, best = ear.latin(text, L.CLIPS[palace][0]), None
            for seed in (0, 1):
                for before, after in CARRY[voice]:
                    try:
                        w = v.say(text, before, after, seed)
                    except ValueError as exc:       # the Bashkir voice drops the last blank when a line ends in ш
                        problem = exc
                        continue
                    s, heard = ear.score(w, latin)
                    if best is None or s > best[0]:
                        best = (s, heard, w)
                if best is None:
                    raise problem
                if best[0] > -0.3:
                    break
            s, heard, w = best
            if s >= old + BETTER:
                w = w * min(LEVEL[palace] / max(loud(w), 1e-4), 0.95 / max(abs(w).max(), 1e-4))
                write(w, v.rate, OUT / palace / f"{clip}.mp3")
            done.put((palace, clip, old, s, heard, text))
        except Exception as exc:
            done.put((palace, clip, old, -99.0, f"{type(exc).__name__}: {exc}"[:80], text))


def waiting(palace: str) -> dict[str, list[str]]:
    f = OUT / f"{palace}.tsv"
    rows = [x.split("\t") for x in f.read_text(encoding="utf-8").splitlines()] if f.is_file() else []
    return {r[0]: r[1:] for r in rows if len(r) == 5}


def push(n: int) -> str:
    if L.git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip() in ("main", "HEAD"):
        return "not pushed: switch to a branch first"
    L.git("add", "-f", "--", "retakes")
    L.git("commit", "-q", "-m", f"Words said again: {n:,} [skip ci]\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>")
    p = L.git("push", "-q", "origin", "HEAD")
    return "takes pushed" if p.returncode == 0 else "push failed: " + p.stderr.strip()[-150:]


def apply():
    for palace, (_, folder) in L.CLIPS.items():
        rows, n = waiting(palace), 0
        index = json.loads((folder / "index.json").read_text(encoding="utf-8"))
        for clip, (_, new, *_rest) in rows.items():
            f = OUT / palace / f"{clip}.mp3"
            if f.is_file() and clip in index:
                shutil.move(str(f), folder / f"{clip}.mp3")
                index[clip]["retake"] = float(new)
                n += 1
        if n:
            (folder / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
        print(f"{palace}: {n:,} clips replaced")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--palace", choices=list(L.CLIPS))
    ap.add_argument("--letters", type=int, default=0)
    ap.add_argument("--below", type=float, default=-2.0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--minutes", type=float, default=0, help="stop after this long; run again to go on")
    ap.add_argument("--push", action="store_true", help="put the waiting takes on the current branch every 20 minutes and at the end")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    if a.apply:
        return apply()
    todo = []
    for p in [a.palace] if a.palace else L.CLIPS:
        (OUT / p).mkdir(parents=True, exist_ok=True)
        index, had = json.loads((L.CLIPS[p][1] / "index.json").read_text(encoding="utf-8")), waiting(p)
        for clip, (s, _, text) in L.scores(p).items():
            word = index.get(clip, {}).get("text", " ")
            n = L.letters(word)
            if s < a.below and clip not in had and "retake" not in index.get(clip, {}) and " " not in word.strip() and 1 < n <= (a.letters or 99) and not re.search(r"\d", word):
                todo.append((p, clip, word, index[clip]["voice"].rsplit("-", 1)[-1], s))
    todo.sort(key=lambda j: j[4])
    todo = todo[: a.limit or None]
    print(f"{len(todo):,} words to say again", flush=True)
    if not todo:
        return
    ctx = mp.get_context("spawn")
    jobs, done = ctx.Queue(), ctx.Queue()
    team = [ctx.Process(target=worker, args=(jobs, done, a.threads), daemon=True) for _ in range(a.workers)]
    for j in todo + [None] * a.workers:
        jobs.put(j)
    for w in team:
        w.start()
    t0, good, sent = time.time(), 0, time.time()
    for n in range(1, len(todo) + 1):
        palace, clip, old, new, heard, text = done.get(timeout=600)
        good += new >= old + BETTER
        with (OUT / f"{palace}.tsv").open("a", encoding="utf-8", newline="\n") as f:
            f.write(f"{clip}\t{old}\t{new}\t{heard}\t{text}\n")
        if n % 20 == 0 or n == len(todo):
            left = (time.time() - t0) / n * (len(todo) - n)
            if a.push and time.time() - sent > 1200:
                sent = time.time()
                print(push(n), flush=True)
            print(f"{n:,} of {len(todo):,} · {good:,} better · about {int(left // 60)} min left · last: {text} {old} -> {new}", flush=True)
        if a.minutes and time.time() - t0 > a.minutes * 60:
            print("time is up", flush=True)
            break
    for w in team:
        w.terminate()
    if a.push:
        print(push(n), flush=True)


if __name__ == "__main__":
    main()
