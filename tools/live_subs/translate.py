"""English under each caption, worked out in the background so captions never wait.

Example first: the Bashkir caption "беҙгә бында мәғариф министрлығы ярҙам итә" appears at once;
a second later the grey line under it fills in: "The Ministry of Education helps us here."

Two translators, one question each: translate(text, lang) -> English.
  nllb    Meta's NLLB-200 (facebook/nllb-200-distilled-600M), OFFLINE on the CPU after a
          one-time 2.5 GB download (`--download-translator`). It knows Bashkir (bak_Cyrl),
          Tatar (tat_Cyrl), Russian, Tagalog and Turkish. Licence CC-BY-NC-4.0: study, not selling.
          About 1-3 s a line on a laptop CPU, so it runs in its own thread.
  google  Google Translate through deep-translator. Faster and often smoother, but every
          caption's text is sent to Google over the internet. Opt in with --translate google.
Machine translation of a low-resource language is a hint, not a gloss: treat it lightly.
"""
from __future__ import annotations

import queue
import threading

NLLB_MODEL = "facebook/nllb-200-distilled-600M"
NLLB_MODELS = {  # --translate choice -> model. 1.3B: better Bashkir English, ~2x slower, ~5.5 GB
    "nllb": NLLB_MODEL,
    "nllb-1.3b": "facebook/nllb-200-distilled-1.3B",
}
NLLB_CODES = {"ba": "bak_Cyrl", "tt": "tat_Cyrl", "ru": "rus_Cyrl", "tl": "tgl_Latn", "tr": "tur_Latn",
              "en": "eng_Latn"}
GOOGLE_CODES = {"ba": "ba", "tt": "tt", "ru": "ru", "tl": "tl", "tr": "tr", "en": "en"}


class NllbTranslator:
    name = "nllb (offline)"

    def __init__(self, model: str = NLLB_MODEL, threads: int = 0, local_only: bool = True):
        import torch  # noqa: PLC0415
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer  # noqa: PLC0415

        self.name = f"nllb {model.rsplit('-', 1)[-1]} (offline)"

        if threads:
            torch.set_num_threads(threads)
        self._torch = torch
        try:
            self._tok = AutoTokenizer.from_pretrained(model, local_files_only=local_only)
            self._m = AutoModelForSeq2SeqLM.from_pretrained(model, local_files_only=local_only).eval()
        except OSError as e:
            raise RuntimeError(f"The offline translator isn't downloaded yet ({model}). "
                               "Run: python tools/live_subs/live_subs.py --download-translator "
                               "(about 2.5 GB, once), or use --translate google, or --no-translate.") from e
        self._m.generation_config.max_length = None  # max_new_tokens alone sets the length (no warning)
        self._en = self._tok.convert_tokens_to_ids(NLLB_CODES["en"])

    def translate(self, text: str, lang: str) -> str:
        if lang == "en" or not text.strip():
            return text
        self._tok.src_lang = NLLB_CODES.get(lang, NLLB_CODES["ru"])
        x = self._tok(text, return_tensors="pt", truncation=True, max_length=200)
        with self._torch.inference_mode():
            out = self._m.generate(**x, forced_bos_token_id=self._en, max_new_tokens=120, num_beams=2)
        return self._tok.batch_decode(out, skip_special_tokens=True)[0].strip()


class GoogleTranslator:
    name = "google (online)"

    def __init__(self):
        try:
            from deep_translator import GoogleTranslator as G  # noqa: PLC0415, N814
        except ImportError as e:
            raise RuntimeError("pip install deep-translator (needed for --translate google)") from e
        self._G = G

    def translate(self, text: str, lang: str) -> str:
        if lang == "en" or not text.strip():
            return text
        try:
            return self._G(source=GOOGLE_CODES.get(lang, "auto"), target="en").translate(text) or ""
        except Exception:  # noqa: BLE001  an unknown or refused source code: let Google guess
            return self._G(source="auto", target="en").translate(text) or ""


class FakeTranslator:
    """For tests: a dictionary lookup, '' for unknown lines."""

    name = "fake"

    def __init__(self, table: dict | None = None):
        self.table = table or {}

    def translate(self, text: str, lang: str) -> str:
        return self.table.get(text, "")


def make_translator(kind: str, threads: int = 0):
    if kind in ("none", "off", ""):
        return None
    if kind == "google":
        return GoogleTranslator()
    return NllbTranslator(NLLB_MODELS[kind], threads=threads)


def download_nllb(model: str = NLLB_MODEL):
    model = NLLB_MODELS.get(model, model)
    NllbTranslator(model, local_only=False)
    print(f"Translator ready offline: {model}")


class Background:
    """One worker thread: submit(caption, lang, text); done(caption, english) is called when ready.

    If translation falls far behind (more than `keep` lines waiting), the oldest waiting lines
    are dropped so the English never trails the picture by minutes; they stay untranslated.
    """

    def __init__(self, translator, done, keep: int = 4):
        self.translator, self.done, self.keep = translator, done, keep
        self.q: queue.Queue = queue.Queue()
        self.skipped = 0
        self._t = threading.Thread(target=self._work, daemon=True)
        self._t.start()

    def submit(self, caption, lang: str, text: str):
        while self.q.qsize() >= self.keep:
            try:
                c, _, _ = self.q.get_nowait()
            except queue.Empty:
                break
            self.skipped += 1
            self.done(c, "")
        self.q.put((caption, lang, text))

    def _work(self):
        while True:
            c, lang, text = self.q.get()
            try:
                en = self.translator.translate(text, lang)
            except Exception as e:  # noqa: BLE001  a failed line must not stop the captions
                en = f"(no translation: {e.__class__.__name__})"
            self.done(c, en)
            self.q.task_done()

    def drain(self, timeout: float = 30.0):
        """Wait for waiting lines (used at the end of a file run and in tests)."""
        end = threading.Event()
        threading.Thread(target=lambda: (self.q.join(), end.set()), daemon=True).start()
        end.wait(timeout)
