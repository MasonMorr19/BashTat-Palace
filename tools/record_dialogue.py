"""Record the VR palace's dialogue takes with the offline MMS voices already on this PC.

    python tools/record_dialogue.py recordings/session-01-manifest.json          # make the missing takes
    python tools/record_dialogue.py recordings/session-01-manifest.json --redo   # make every take again

Lines come only from the manifest (our own writing). Takes go to recordings/dialogue/offline/<lang>/<filename>,
mono 24 kHz 16-bit WAV with 0.3 s of silence at each end. Later voices sit beside them in
recordings/dialogue/elevenlabs/<lang>/ and recordings/dialogue/own/<lang>/ with the same filenames;
each manifest entry's "voice" says which one the game should play. An entry may carry "say" (a spelling this voice
reads better) and "seed" (another try), both chosen by ear or by a speech recogniser, and "model" (another voice of that language). No internet: the voices load from the cache.
"""
import json
import datetime
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/tatar_voice"), str(ROOT / "tools/bashkir_voice"),
                str(ROOT / "tools/turkish_voice"), str(ROOT / "tools/russian_voice")]
MODELS = {"tt": "facebook/mms-tts-tat", "ba": "facebook/mms-tts-bak", "ru": "facebook/mms-tts-rus",
          "tr": "facebook/mms-tts-tur", "tl": "facebook/mms-tts-tgl"}
PACE = {1: 1.0, 2: 0.94, 3: 1.06}  # a little difference in pace between the three takes of a line


def prepare(lang, text, vocab):
    if lang == "tt":
        import make_audio_tat as tt
        return tt.speakable(tt.crisp(text), vocab)
    if lang == "ba":
        import rerecord_bak as ba
        return ba.said(text, "bak", vocab)
    if lang == "tr":
        import make_audio_tr as tr
        return tr.speakable(tr.crisp(text), vocab)
    if lang == "ru":  # this voice has no ё and expects е: "ещё" would otherwise be cut to "ещ"
        import make_audio_rus as ru
        return ru.speakable(ru.crisp(text), vocab)
    said = text.lower()
    return " ".join("".join(c if c in vocab else " " for c in said).split())


def main():
    import numpy as np
    import wave
    import torch
    from transformers import AutoTokenizer, VitsModel
    path, redo = Path(sys.argv[1]), "--redo" in sys.argv
    data = json.loads(path.read_text(encoding="utf-8"))
    voices, log = {}, ROOT / "recordings/record_dialogue.log"
    todo = [x for x in data["entries"]
            if redo or not (ROOT / "recordings/dialogue/offline" / x["lang"] / x["filename"]).is_file()]
    print(len(todo), "takes to make", flush=True)
    start = time.time()
    for n, x in enumerate(todo, 1):
        dst = ROOT / "recordings/dialogue/offline" / x["lang"] / x["filename"]
        mid = x.get("model", MODELS[x["lang"]])
        if mid not in voices:
            voices.clear()
            voices[mid] = (AutoTokenizer.from_pretrained(mid), VitsModel.from_pretrained(mid).eval())
        tok, model = voices[mid]
        said = prepare(x["lang"], x.get("say", x["line"]), set(tok.get_vocab()))
        torch.manual_seed(x.get("seed", x["take"]))
        model.speaking_rate = PACE.get(x["take"], 1.0)
        with torch.inference_mode():
            w = model(**tok(said, return_tensors="pt")).waveform[0].numpy()
        rate = model.config.sampling_rate
        pad = np.zeros(int(rate * .3), dtype=w.dtype)
        w = np.concatenate([pad, w, pad])
        w = w / max(1e-6, float(np.abs(w).max())) * 0.89
        dst.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            tmp = f.name
        with wave.open(tmp, "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate)
            f.writeframes((w * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-ac", "1", "-ar", "24000",
                        "-c:a", "pcm_s16le", str(dst)], check=True)
        os.unlink(tmp)
        x.update(status="recorded", voice="offline:" + mid.split("/")[1], said=said,
                 recorded_on=time.strftime("%Y-%m-%d"))
        left = (time.time() - start) / n * (len(todo) - n)
        line = f"{n} of {len(todo)}  {x['id']}  {len(w) / rate:.1f} s  about {left / 60:.0f} min left"
        print(line, flush=True)
        with log.open("a", encoding="utf-8") as f:
            print(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), line, file=f)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
