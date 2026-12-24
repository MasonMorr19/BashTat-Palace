"""Record every Turkish dictionary sentence (or Russian, with --lang russian), and commit and push after each batch of 600.

    python tools/turkish_voice/record_batches.py                  # go on until all are done
    python tools/turkish_voice/record_batches.py --bench 40       # time it, keep nothing
    python tools/turkish_voice/record_batches.py --limit 600 --no-push

Same voice, number rule and file names as make_audio_tr.py; the difference is speed and safety:
  * --workers separate copies of the voice, one processor thread each (faster than one copy with many);
  * after every --batch clips: index saved, clips committed, branch pushed (never main). A failed push
    keeps the commit and is tried again with the next batch;
  * stop any time: Ctrl+C, or a file named STOP in palaces/turkish/audio_tr. Run it again to go on.
    A clip is only counted once its finished file is on disk, so a crash loses at most what was not
    yet indexed, and those files are picked up again at the next start;
  * recording_now.html shows progress and the newest clips.
Sentences with a palace word come first; sentences of more than 25 words come last of all.
"""
from __future__ import annotations

import argparse
import html
import json
import multiprocessing as mp
import os
import queue
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
LANG = os.environ.get("BASHTAT_RECORD_LANG", "turkish")      # set by --lang; the worker processes inherit it
if LANG == "russian":
    from russian_voice import make_audio_rus as M  # noqa: E402
else:
    import make_audio_tr as M  # noqa: E402
NAME = LANG.capitalize()
WHAT = os.environ.get("BASHTAT_RECORD_WHAT", "sentences")    # set by --what: sentences, or Russian dictionary words or phrases

PAGE = M.ROOT / "recording_now.html"
STOP = M.OUT / "STOP"
LONG = 25      # words


def sentences() -> list[dict]:
    """Every example sentence once: palace words first, more than LONG words at the very end."""
    if WHAT == "words":
        return M.words()
    if WHAT == "phrases":
        return M.phrases()
    if hasattr(M, "sentences"):
        return M.sentences()
    rows = json.loads((M.DATA / "examples.json").read_text(encoding="utf-8"))["sentences"]
    words = {M.tr_lower(w["bashkir"]) for w in json.loads((M.DATA / "words.json").read_text(encoding="utf-8"))}
    seen, out = set(), []
    for r in rows:
        t = M.tidy(r["t"])
        if t and M.key(t) not in seen:
            seen.add(M.key(t))
            out.append({"t": t, "en": r.get("en", ""), "palace": bool(set(re.findall(r"\w+", M.tr_lower(t))) & words)})
    return sorted(out, key=lambda r: (len(r["t"].split()) > LONG, not r["palace"]))


def entry(text: str, said: str) -> dict:
    e = {"text": text, "said": said, "voice": M.MODEL, "crisp": True}
    if re.search(r"[\d½¼¾]", text):
        e["numbers"] = True
    return e


def fast_decoder(model) -> Path:
    """The last step (pattern -> sound) is 90% of the work and runs about 30% faster in ONNX Runtime, with
    the same sound. Exported once from the voice already on this PC, into the temp folder."""
    import tempfile
    import torch
    from torch.nn.utils import parametrize
    from torch.onnx._internal.torchscript_exporter import onnx_proto_utils
    f = Path(tempfile.gettempdir()) / ("bashtat_tur_decoder.onnx" if LANG == "turkish" else f"bashtat_{LANG}_decoder.onnx")
    if not f.is_file():
        for mod in model.modules():
            if parametrize.is_parametrized(mod, "weight"):
                parametrize.remove_parametrizations(mod, "weight")
        # only needed for custom operations, which this model has none of; it would ask for the onnx package
        onnx_proto_utils._add_onnxscript_fn = lambda proto, ops: proto
        tmp = f.with_suffix(".part")
        with torch.no_grad():
            torch.onnx.export(model.decoder, (torch.randn(1, model.config.flow_size, 60),), str(tmp), input_names=["z"],
                              output_names=["w"], dynamic_axes={"z": {2: "t"}, "w": {2: "n"}}, opset_version=17, dynamo=False)
        tmp.replace(f)
    return f


def prepare():
    """Make the fast decoder before the workers start; False if this PC cannot (they use the plain voice)."""
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    try:
        from transformers import VitsModel
        return str(fast_decoder(VitsModel.from_pretrained(M.MODEL).eval()))
    except Exception as exc:
        print(f"note: using the slower plain voice ({type(exc).__name__}: {exc})", flush=True)
        return ""


def worker(jobs, done, keep: bool, onnx: str, threads: int):
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    import av
    import numpy as np
    import torch
    from transformers import AutoTokenizer, VitsModel
    torch.set_num_threads(threads)
    tok, model = AutoTokenizer.from_pretrained(M.MODEL), VitsModel.from_pretrained(M.MODEL).eval()
    vocab, rate = set(tok.get_vocab()), model.config.sampling_rate
    model.speaking_rate = getattr(M, "PACE", model.speaking_rate)
    if onnx:
        import onnxruntime as ort
        so = ort.SessionOptions()
        so.intra_op_num_threads, so.inter_op_num_threads = threads, 1
        so.enable_cpu_mem_arena = False
        session = ort.InferenceSession(onnx, so, providers=["CPUExecutionProvider"])
        model.decoder.forward = lambda z, g=None: torch.from_numpy(session.run(None, {"z": z.numpy()})[0])
    done.put(("ready", "", ""))
    while (text := jobs.get()) is not None:
        try:
            parts = [M.speakable(x, vocab) for x in (M.pieces(text) if hasattr(M, "pieces") else [M.crisp(text)])]
            parts = [x for x in parts if x]
            if not parts:
                raise ValueError("nothing to say")
            said, waves = ", ".join(parts), []
            torch.manual_seed(0)  # same text, same clip
            with torch.inference_mode():
                for x in parts:
                    waves += [model(**tok(x, return_tensors="pt")).waveform[0].numpy(), np.zeros(int(rate * 0.35), dtype=np.float32)]
            wav = np.concatenate(waves[:-1])
            if not np.isfinite(wav).all() or np.abs(wav).max() < 0.001:
                raise ValueError("silent clip")
            wav = np.concatenate([wav, np.zeros(int(rate * 0.3), dtype=wav.dtype)])
            pcm = (np.clip(wav, -1, 1) * 32767).astype(np.int16)
            if keep:
                f = M.OUT / f"{M.key(text)}.mp3"
                tmp = f.with_suffix(".part")
                with av.open(str(tmp), "w", format="mp3") as c:
                    s = c.add_stream("mp3", rate=rate)
                    s.layout = "mono"
                    fr = av.AudioFrame.from_ndarray(pcm[None, :], format="s16", layout="mono")
                    fr.sample_rate = rate
                    for p in s.encode(fr) + s.encode(None):
                        c.mux(p)
                tmp.replace(f)
            done.put(("ok", text, said))
        except Exception as exc:  # one bad sentence must not stop the morning: it is listed at the end
            done.put(("bad", text, f"{type(exc).__name__}: {exc}"))
    done.put(("bye", "", ""))


def git(*args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=M.ROOT, capture_output=True, text=True, encoding="utf-8")


def branch() -> str:
    b = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if b in ("", "main", "master", "HEAD"):
        raise SystemExit(f"refusing to commit clips on {b or 'no branch'!r}: switch to a work branch first")
    return b


def save(index: dict):
    tmp = M.OUT / "index.part"
    tmp.write_text(json.dumps(index, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    tmp.replace(M.OUT / "index.json")


def commit(n: int, total: int, push: bool) -> str:
    folder = M.OUT.relative_to(M.ROOT).as_posix()
    git("add", "--", f"{folder}/*.mp3", f"{folder}/index.json")
    if git("diff", "--cached", "--quiet").returncode == 0:
        return "nothing new to commit"
    # "[skip ci]": half-way through, the built app data cannot match the clips yet, so GitHub's tests would only
    # fail. The last commit of the branch is made by hand after a rebuild, without this mark, and is tested in full.
    c = git("commit", "-q", "-m", f"{NAME} {WHAT[:-1]} clips: {n:,} of {total:,} [skip ci]\n\n"
            "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>")
    if c.returncode:
        return "COMMIT FAILED: " + (c.stderr or c.stdout).strip()[-300:]
    if not push:
        return "committed"
    for wait in (0, 3, 6, 12):
        time.sleep(wait)
        p = git("push", "-q", "-u", "origin", branch())
        if p.returncode == 0:
            return "committed and pushed"
    return "committed; PUSH FAILED, will try again with the next batch: " + p.stderr.strip()[-200:]


def draw(line: str, note: str, recent: list, n: int, total: int):
    rows = "".join(f'<div class="c"><b>{html.escape(r["t"])}</b><i>{html.escape(r["en"])}</i><audio controls preload="none" '
                   f'src="{M.OUT.relative_to(M.ROOT).as_posix()}/{M.key(r["t"])}.mp3"></audio></div>' for r in reversed(recent[-16:]))
    PAGE.write_text(
        f'<!doctype html><meta charset="utf-8"><title>{NAME} recordings</title>' '<style>body{font:18px system-ui;background:#14211c;'
        'color:#f3efe2;max-width:1000px;margin:1.5em auto;padding:0 1em}progress{width:100%;height:24px;accent-color:#ffd76a}'
        '.l{font-size:22px;color:#ffd76a}.c{border-bottom:1px solid #34483f;padding:10px 0}i{display:block;color:#b9c9bf}'
        'audio{height:34px;margin-top:6px}</style><script>setInterval(function(){for(var a of document.querySelectorAll("audio"))'
        'if(!a.paused)return;location.reload()},15000)</script>'
        f'<h1>🎙 {NAME} {WHAT}</h1><progress max="{total}" value="{n}"></progress><p class="l">{html.escape(line)}</p>'
        f'<p>{html.escape(note)}</p><p>Newest first. The page waits while you listen.</p>{rows}', encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=("turkish", "russian"), default=LANG)
    ap.add_argument("--what", choices=("sentences", "words", "phrases"), default=WHAT)
    ap.add_argument("--batch", type=int, default=600)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--threads", type=int, default=1, help="processor threads for each voice")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--bench", type=int, default=0, help="time this many sentences and keep nothing")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args(argv)
    if a.what != "sentences" and a.lang != "russian":
        ap.error("--what words and --what phrases are for Russian; the other dictionaries have their own recorders")
    if (a.lang, a.what) != (LANG, WHAT):       # start again with the other voice, so that every worker process loads it too
        raise SystemExit(subprocess.call([sys.executable, __file__, *(sys.argv[1:] if argv is None else argv)],
                                         env={**os.environ, "BASHTAT_RECORD_LANG": a.lang, "BASHTAT_RECORD_WHAT": a.what}))
    rows = sentences()
    by_text = {r["t"]: r for r in rows}
    f = M.OUT / "index.json"
    index = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    on_disk = {p.stem for p in M.OUT.glob("*.mp3")}
    have = {k for k, e in index.items() if k in on_disk and not M.misread(e)}
    todo = [r["t"] for r in rows if M.key(r["t"]) not in have]
    if a.bench:
        todo = todo[:: max(1, len(todo) // a.bench)][: a.bench]
    elif not a.limit or a.limit > len(todo):
        a.limit = len(todo)
    if a.limit:
        todo = todo[: a.limit]
    total, start_n = len(rows), len(rows) - len([r for r in rows if M.key(r["t"]) not in have])
    print(f"{total:,} {WHAT}, {start_n:,} recorded, {len(todo):,} to do now", flush=True)
    if not todo:
        return
    if not a.bench:
        branch()
        STOP.unlink(missing_ok=True)
    onnx = prepare()
    ctx = mp.get_context("spawn")
    jobs, done = ctx.Queue(), ctx.Queue()
    procs = [ctx.Process(target=worker, args=(jobs, done, not a.bench, onnx, a.threads), daemon=True) for _ in range(a.workers)]
    for p in procs:
        p.start()
    for _ in procs:
        done.get(timeout=300)
    print(f"{time.strftime('%H:%M:%S')} voices loaded", flush=True)
    feed, t0, made, since, bad, recent, note, waiting = iter(todo), time.time(), 0, 0, [], [], "", 0
    for text in [t for _, t in zip(range(a.workers * 3), feed)]:
        jobs.put(text)
        waiting += 1
    try:
        while waiting:
            try:
                kind, text, said = done.get(timeout=180)
            except queue.Empty:
                raise SystemExit("no clip for three minutes: a voice has stopped. Run again to go on.")
            waiting -= 1
            if kind == "bad":
                bad.append((text, said))
                print("  could not record:", text, "|", said, flush=True)
            else:
                made, since = made + 1, since + 1
                recent = (recent + [by_text[text]])[-16:]
                if not a.bench:
                    index[M.key(text)] = entry(text, said)
            if a.bench or not STOP.exists():
                nxt = next(feed, None)
                if nxt is not None:
                    jobs.put(nxt)
                    waiting += 1
            pace = (time.time() - t0) / max(made, 1)
            left = pace * (len(todo) - made - len(bad))
            line = f"{start_n + made:,} of {total:,} · {pace:.2f} s a clip · about {int(left // 3600)} h {int(left % 3600 // 60)} min left"
            if made % 20 == 0:
                print(f"  {time.strftime('%H:%M:%S')} {line}", flush=True)
            if not a.bench and made % 20 == 0:
                draw(line, note, recent, start_n + made, total)
            if not a.bench and (since >= a.batch or not waiting) and since:
                save(index)
                note = f"{time.strftime('%H:%M')} · {commit(start_n + made, total, not a.no_push)} at {start_n + made:,}"
                since = 0
                print(f"{line} | {note}", flush=True)
                draw(line, note, recent, start_n + made, total)
    finally:
        if not a.bench and since:
            save(index)      # whatever is finished stays known, even after Ctrl+C
        for _ in procs:
            jobs.put(None)
        for p in procs:
            p.join(20)
            if p.is_alive():
                p.terminate()
    el = time.time() - t0
    print(f"finished: {made:,} clips in {el / 60:.1f} min, {el / max(made, 1):.2f} s a clip, {len(bad)} could not be recorded", flush=True)


if __name__ == "__main__":
    main()
