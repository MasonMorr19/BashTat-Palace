"""Offline, resumable painting and recording for the shared nature walk only."""
import json
import os
import re
import sys
import time
import traceback
import webbrowser

from nature_walk import AUDIO, ROOT, load, prompts, dialogue, comparisons, companions

sys.path.insert(0, str(ROOT / "tools/paint"))
import make_prompts
import paint
import paint_all
from build_explorer import clip_key
from turkish_voice import make_audio_tr as tr
from tatar_voice import make_audio_tat as tt
from bashkir_voice import rerecord_bak as ba

LOG = ROOT / "palaces/nature_media.log"
STOP = ROOT / "palaces/STOP_NATURE"
LIVE = "palaces/nature_now.html"
MODELS = {"russian": ba.RUS_MODEL, "turkish": tr.MODEL, "tatar": tt.MODEL, "bashkir": ba.bak.MODEL}


def log(line):
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        print(time.strftime("%Y-%m-%d %H:%M:%S"), line, file=f)


def index(folder):
    path = folder / "index.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def book_texts():
    """The Russian Mind's own loci: every word, and every station's short story."""
    data = ROOT / "app" / "data" / "russian"
    loci = json.loads((data / "loci.json").read_text(encoding="utf-8"))
    return [w["bashkir"] for w in json.loads((data / "words.json").read_text(encoding="utf-8"))] + \
           [s["story"]["tt"] for locus in loci.values() for s in locus["stations"]]


def pending(words):
    extra = comparisons()
    for lang, base in AUDIO.items():
        folder = ROOT / base
        idx = index(folder)
        texts = [r[lang] for r in words.values()]
        texts.extend(r[lang] for r in extra)
        if lang != "russian":
            texts += [r[lang] for r in companions().values() if r[lang]]
        texts += [line for row in words.values() for line in dialogue(lang, row[lang])]
        if lang == "russian":
            texts += book_texts()
        for text in dict.fromkeys(texts):
            key = clip_key(text)
            if key not in idx or not (folder / (key + ".mp3")).is_file():
                yield lang, text


def gallery_items(words, places):
    """Attach playable local tracks only to this job's gallery, not the public prompt file."""
    rooms = {"russian-" + r["id"]: r for place in places for r in place["rooms"]}
    items = list(prompts(make_prompts.seed))
    for item in items:
        item["tracks"] = {
            en: [(lang, words[en][lang], "../" + base + clip_key(words[en][lang]) + ".mp3")
                 for lang, base in AUDIO.items()]
            for en in rooms[item["id"]]["words"]
        }
    return items


def replace_file(tmp, target):
    # On Windows, another reader can briefly hold a file without delete sharing.
    for attempt in range(9):
        try:
            tmp.replace(target)
            return
        except PermissionError:
            if attempt == 8:
                raise
            time.sleep(min(0.1 * 2**attempt, 2))


def record(lang, text, voice, indexes):
    import av
    import numpy as np
    import torch
    from transformers import AutoTokenizer, VitsModel
    mid = MODELS[lang]
    if mid not in voice:
        torch.set_num_threads(min(2, os.cpu_count() or 1))
        voice.clear()
        voice[mid] = (AutoTokenizer.from_pretrained(mid), VitsModel.from_pretrained(mid).eval())
    tok, model = voice[mid]
    vocab = set(tok.get_vocab())
    if lang == "turkish":
        said = tr.speakable(tr.crisp(text), vocab)
    elif lang == "tatar":
        said = tt.speakable(tt.crisp(text), vocab)
    elif lang == "bashkir":
        said = ba.said(text, "bak", vocab)
    else:
        said = text.lower().rstrip("?.")
        if "ё" not in vocab:
            said = said.replace("ё", "е")
        # stories have punctuation this voice does not know; an unknown LETTER still stops the run
        said = " ".join("".join(c if c in vocab or c.isalnum() or c == "." else " " for c in said).split())
        if set(said) - vocab - {"."}:
            raise ValueError(f"Unsupported letters in {text}")
    if not said.strip():
        raise ValueError(text)
    torch.manual_seed(0)
    rate = model.config.sampling_rate
    parts = [x.strip() for x in re.split(r"\.", said) if x.strip()] if lang == "russian" else [said]
    with torch.inference_mode():
        waves = [model(**tok(x, return_tensors="pt")).waveform[0].numpy() for x in parts]
    gap = np.zeros(int(rate * .45), dtype=waves[0].dtype)      # a breath between a story's sentences
    samples = np.concatenate([y for w in waves for y in (w, gap)][:-1])
    if not np.isfinite(samples).all() or np.max(np.abs(samples)) < 0.001:
        raise ValueError(f"Invalid recording for {text}")
    pcm = (np.clip(np.pad(samples, (0, int(rate * .3))), -1, 1) * 32767).astype(np.int16)
    folder, key = ROOT / AUDIO[lang], clip_key(text)
    folder.mkdir(parents=True, exist_ok=True)
    tmp = folder / (key + ".tmp.mp3")
    with av.open(str(tmp), "w", format="mp3") as out:
        stream = out.add_stream("mp3", rate=rate)
        stream.layout = "mono"
        frame = av.AudioFrame.from_ndarray(pcm[None, :], format="s16", layout="mono")
        frame.sample_rate = rate
        for packet in stream.encode(frame) + stream.encode(None):
            out.mux(packet)
    replace_file(tmp, folder / (key + ".mp3"))
    if lang not in indexes:
        indexes[lang] = index(folder)
    idx = indexes[lang]
    idx[key] = {"voice": mid, "text": text, "said": said, "crisp": True}


def checkpoint(lang, idx):
    folder = ROOT / AUDIO[lang]
    tmp = folder / "index.nature.tmp"
    tmp.write_text(json.dumps(idx, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    replace_file(tmp, folder / "index.json")


def run():
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    words, places = load()
    pictures = gallery_items(words, places)
    clips = list(pending(words))
    missing = paint_all.todo(pictures, None)
    log(f"Illustrated walks: {len(clips)} recordings, {len(missing)} paintings missing")
    if "--list" in sys.argv:
        return
    STOP.unlink(missing_ok=True)
    voice, indexes = {}, {}
    jobs = [("Recording", {"palace": lang, "title": text, "kind": "audio",
                           "prompt": MODELS[lang]}) for lang, text in clips]
    jobs.extend(("Painting", item) for item in missing)
    times = {"Recording": [], "Painting": []}
    refreshed = 0.0
    for i, (action, item) in enumerate(jobs):
        if STOP.exists():
            for lang, idx in indexes.items():
                checkpoint(lang, idx)
            line = f"Paused at {i}/{len(jobs)}. Run again to resume."
            log(line)
            paint_all.live_page(pictures, None, line, output=LIVE)
            return
        avg = {k: sum(v[-8:]) / len(v[-8:]) if v else (45 if k == "Painting" else 2)
               for k, v in times.items()}
        left = sum(avg[k] for k, _ in jobs[i:])
        line = f"{i}/{len(jobs)} complete · about {int(left // 60)} min {int(left % 60)} s left, plus model loading"
        log(f"{line} · {action}: {item['title']}")
        if not i or action == "Painting" or time.monotonic() - refreshed >= 5:
            page = paint_all.live_page(pictures, item, line, action=action, output=LIVE)
            refreshed = time.monotonic()
            if not i and "--no-browser" not in sys.argv:
                webbrowser.open_new(page.as_uri())
        start = time.monotonic()
        loading = i == len(clips)
        if action == "Recording":
            lang = item["palace"]
            loading = MODELS[lang] not in voice
            record(lang, item["title"], voice, indexes)
            if (i + 1) % 10 == 0 or i + 1 == len(clips) or clips[i + 1][0] != lang:
                checkpoint(lang, indexes[lang])
        else:
            voice.clear()
            paint.paint(item, item["prompt"], "local", False, make_prompts.STYLE, make_prompts.NEGATIVE)
        if not loading:
            times[action].append(time.monotonic() - start)
    total = len(words) * len(AUDIO)
    line = (f"Complete · {total} walk words, {total + len(AUDIO)} dialogue lines, {len(pictures)} paintings "
            f"and {len(comparisons())} dictionary comparisons ready.")
    page = paint_all.live_page(pictures, None, line, output=LIVE)
    if not jobs and "--no-browser" not in sys.argv:
        webbrowser.open_new(page.as_uri())
    log(line)


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        log(traceback.format_exc())
        paint_all.live_page(list(prompts(make_prompts.seed)), None, f"Stopped: {exc}", output=LIVE)
        raise
