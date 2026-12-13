"""Speech-to-text engines, one per language, all offline on the CPU.

Every engine answers hear(audio) -> Heard(text, conf), where conf is the mean
log-probability of the tokens it wrote (0 = certain, -2 = guessing). The judge
compares those numbers between engines, so all default engines are the same
kind of model (GigaAM CTC, letters as tokens) to keep them comparable.

Default models (see models.json; downloaded once by `--download`):
  ru  gigaam-v3-ctc                       Russian, onnx-asr built-in, MIT
  ba  AigizK/GigaAM-Bashkir-CV25-ONNX     Bashkir, MIT, Common Voice 25 test
                                          WER 7.8% (INT8) on its card
  kk  gigaam-multilingual-ctc + the Turkic repo's Kazakh->Bashkir corrector,
      used for Bashkir only if the Bashkir model is missing
  tt  AigizK/wav2vec2-large-mms-1b-tatar-v2 (transformers + torch, 1B params,
      CC-BY-NC, card WER 10.3%); OFF unless --tatar, because it is slow on a
      laptop CPU. Without it, Tatar pieces show the Bashkir engine's text with
      a "≈" mark: the words are close, the spelling is Bashkir.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 16_000


@dataclass
class Heard:
    text: str
    conf: float  # mean token log-probability, <= 0


def _mean(xs) -> float:
    xs = [float(x) for x in (xs or [])]
    return sum(xs) / len(xs) if xs else -9.0


class OnnxAsrEngine:
    def __init__(self, lang: str, model: str, quantization: str | None = "int8", fix=None, threads: int = 0):
        import onnx_asr  # noqa: PLC0415
        import onnxruntime as ort  # noqa: PLC0415

        opts = ort.SessionOptions()
        if threads:
            opts.intra_op_num_threads = threads
        self.lang, self.name, self.fix = lang, model, fix
        self._m = onnx_asr.load_model(model, quantization=quantization, sess_options=opts).with_timestamps()

    def hear(self, audio: np.ndarray) -> Heard:
        r = self._m.recognize(np.asarray(audio, np.float32), sample_rate=SR)
        text = (r.text or "").strip()
        if self.fix and text:
            text = self.fix(text)
        return Heard(text, _mean(r.logprobs))


class HfCtcEngine:
    """Any transformers Wav2Vec2ForCTC model (used for Tatar)."""

    def __init__(self, lang: str, model: str, threads: int = 0):
        import torch  # noqa: PLC0415
        from transformers import AutoProcessor, Wav2Vec2ForCTC  # noqa: PLC0415

        if threads:
            torch.set_num_threads(threads)
        self.lang, self.name, self._torch = lang, model, torch
        self._proc = AutoProcessor.from_pretrained(model)
        self._m = Wav2Vec2ForCTC.from_pretrained(model).eval()

    def hear(self, audio: np.ndarray) -> Heard:
        torch = self._torch
        x = self._proc(np.asarray(audio, np.float32), sampling_rate=SR, return_tensors="pt")
        with torch.inference_mode():
            logits = self._m(**x).logits[0]
        logp = torch.log_softmax(logits, -1)
        best = logp.argmax(-1)
        blank = self._proc.tokenizer.pad_token_id
        keep = best != blank
        conf = float(logp.max(-1).values[keep].mean()) if bool(keep.any()) else -9.0
        text = self._proc.batch_decode(best[None])[0].strip()
        return Heard(text, conf)


class WhisperEngine:
    """faster-whisper with the language fixed (Tagalog, Turkish, ...): one language, no judge.

    The GigaAM engines know only Russian and Bashkir, so --lang tl / --lang tr use Whisper
    "small" (CTranslate2 int8, ~0.5 GB, MIT). conf is Whisper's mean log-probability, the same
    scale as the CTC engines; pieces Whisper thinks are not speech come back empty.
    """

    def __init__(self, lang: str, model: str = "small", threads: int = 0):
        from faster_whisper import WhisperModel  # noqa: PLC0415

        self.lang, self.name = lang, f"faster-whisper {model}"
        self._m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=threads)

    def hear(self, audio: np.ndarray) -> Heard:
        segs, _ = self._m.transcribe(np.asarray(audio, np.float32), language=self.lang, beam_size=1,
                                     vad_filter=False, condition_on_previous_text=False)
        segs = [s for s in segs if s.no_speech_prob < 0.6]
        text = " ".join(s.text.strip() for s in segs).strip()
        return Heard(text, _mean([s.avg_logprob for s in segs]))


class FakeEngine:
    """For tests: answers from a function of the audio."""

    def __init__(self, lang: str, answer):
        self.lang, self.name, self._answer = lang, f"fake-{lang}", answer

    def hear(self, audio):
        text, conf = self._answer(audio)
        return Heard(text, conf)


def kazakh_to_bashkir():
    sys.path.insert(0, str(HERE / "vendor"))
    from kazakh_to_bashkir_corrector import KazakhToBashkirCorrector  # noqa: PLC0415

    c = KazakhToBashkirCorrector()
    return c.correct_orthography


def load_models_config(path: Path | None = None) -> dict:
    return json.loads((path or HERE / "models.json").read_text(encoding="utf-8"))


def build_engines(cfg: dict, tatar: bool = False, threads: int = 0, log=print) -> dict:
    """Load the engines; a missing Bashkir model falls back to kk + corrector."""
    out = {}
    for lang, spec in cfg.items():
        if not isinstance(spec, dict) or "kind" not in spec or spec.get("fallback_for"):
            continue
        if lang == "tt" and not tatar:
            continue
        try:
            if spec["kind"] == "onnx-asr":
                out[lang] = OnnxAsrEngine(lang, spec["model"], spec.get("quantization", "int8"), threads=threads)
            elif spec["kind"] == "hf-ctc":
                out[lang] = HfCtcEngine(lang, spec["model"], threads=threads)
            log(f"  {lang}: {spec['model']}")
        except Exception as e:  # noqa: BLE001
            log(f"  {lang}: could not load {spec['model']} ({e})")
    for lang, spec in cfg.items():
        target = spec.get("fallback_for") if isinstance(spec, dict) else None
        if target and target not in out:
            try:
                out[target] = OnnxAsrEngine(target, spec["model"], spec.get("quantization", "int8"),
                                            fix=kazakh_to_bashkir(), threads=threads)
                log(f"  {target}: fallback {spec['model']} + Kazakh->Bashkir corrector")
            except Exception as e:  # noqa: BLE001
                log(f"  {target}: fallback failed too ({e})")
    if "ru" not in out or "ba" not in out:
        raise SystemExit("Need at least the Russian and Bashkir engines. Run with --download first.")
    return out
