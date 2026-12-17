"""tools/letter_fix.py: which clips get re-recorded and how (no voices needed)."""
import ast
import hashlib
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import letter_fix as lf  # noqa: E402

TAT = {"a": {"text": "аңла", "said": "ањ-ла", "voice": "facebook/mms-tts-tat"},
       "b": {"text": "Миңа калса, сез ул сүзне язмагансыз.", "said": "миња калса", "voice": "facebook/mms-tts-tat"},
       "c": {"text": "ң", "said": "н", "voice": "facebook/mms-tts-rus"},
       "d": {"text": "бала", "said": "ба-ла", "voice": "facebook/mms-tts-tat"}}
BAK = {"e": {"text": "диңгеҙ", "said": "диң-геҙ", "voice": "facebook/mms-tts-bak"},
       "f": {"text": "үҙемде", "said": "ү-ҙем-де", "voice": "facebook/mms-tts-bak"},
       "g": {"text": "аңламайым", "said": "аң-ла-ма-йым", "voice": "facebook/mms-tts-bak"}}


class TestPlan(unittest.TestCase):
    def test_now_keeps_everything(self):
        self.assertEqual(lf.todo("tatar", TAT, {"tat-ng": "now"}), [])
        self.assertEqual(lf.todo("bashkir", BAK, {}), [])

    def test_tatar_fine_takes_native_ng_clips_words_first(self):
        keys = [k for k, _, _ in lf.todo("tatar", TAT, {"tat-ng": "fine"})]
        self.assertEqual(keys, ["a", "b"])          # not the Russian letter clip, not бала
        p = lf.plan("tatar", "аңла", {"tat-ng": "fine"})
        self.assertTrue(p["fine"])
        self.assertEqual(p["tag"], "ң:fine")

    def test_respellings(self):
        p = lf.plan("tatar", "аңла", {"tat-ng": "ng"})
        self.assertEqual(lf.apply_respell("ањ-ла", p["respell"]), "анг-ла")
        p = lf.plan("bashkir", "диңгеҙ", {"bak-ng": "ng", "bak-dh": "z"})
        self.assertEqual(p["tag"], "ң:ng+ҙ:z")
        self.assertEqual(lf.apply_respell("диң-геҙ", p["respell"]), "динг-гез")

    def test_slow_only_where_chosen(self):
        self.assertTrue(lf.plan("bashkir", "үҙемде", {"bak-dh": "slow", "bak-ng": "ng"})["slow"])
        self.assertFalse(lf.plan("bashkir", "аңламайым", {"bak-dh": "slow", "bak-ng": "ng"})["slow"])

    def test_resume_skips_clips_already_fixed_the_same_way(self):
        idx = {k: dict(v) for k, v in BAK.items()}
        idx["e"]["fix"] = "ң:ng+ҙ:z"
        idx["f"]["fix"] = "ҙ:slow"                   # fixed another way earlier: do again
        keys = {k for k, _, _ in lf.todo("bashkir", idx, {"bak-ng": "ng", "bak-dh": "z"})}
        self.assertEqual(keys, {"f", "g"})

    def test_letters_belong_to_their_palace(self):
        self.assertIsNone(lf.plan("tatar", "диңгеҙ", {"bak-ng": "ng", "bak-dh": "z"}))
        self.assertIsNone(lf.plan("bashkir", "аңла", {"tat-ng": "fine"}))

    def test_choose_saves_picks(self):
        with tempfile.TemporaryDirectory() as d:
            old = (lf.TEST_DIR, lf.CHOICE, lf.fine_available)
            lf.TEST_DIR, lf.CHOICE = Path(d), Path(d) / "choice.json"
            lf.fine_available = lambda: False
            try:
                lf.main(["choose", "--tat-ng", "slow", "--bak-ng", "ng", "--bak-dh", "now"])
                import json
                self.assertEqual(json.loads(lf.CHOICE.read_text()), {"tat-ng": "slow", "bak-ng": "ng", "bak-dh": "now"})
            finally:
                lf.TEST_DIR, lf.CHOICE, lf.fine_available = old

    def test_real_indexes_have_samples(self):
        tat = lf.read_index(lf.TAT_DIR)
        if not tat:
            self.skipTest("no clips here")
        self.assertGreaterEqual(len(lf.samples(tat, "ң")), 6)
        self.assertGreaterEqual(len(lf.samples(lf.read_index(lf.BAK_DIR), "ҙ")), 6)


class TestTurkishGoogleVoice(unittest.TestCase):
    """generate_audio_with_retry (Dictionary, Sentences, download buttons) must use the palace's
    gTTS language: Turkish Mind speaks Turkish, never the Russian default."""

    def run_fn(self, tts):
        src = (ROOT / "app" / "app.py").read_text(encoding="utf-8")
        fn = next(n for n in ast.parse(src).body
                  if isinstance(n, ast.FunctionDef) and n.name == "generate_audio_with_retry")
        used = []

        class FakeGTTS:
            def __init__(self, text, lang, slow):
                used.append(lang)

            def save(self, path):
                Path(path).write_bytes(b"mp3")

        with tempfile.TemporaryDirectory() as d:
            ns = {"mms_clip": lambda t: None, "AUDIO_AVAILABLE": True, "P": lambda: {"tts": tts},
                  "gTTS": FakeGTTS, "AUDIO_CACHE_DIR": Path(d), "hashlib": hashlib, "time": time,
                  "RetryConfig": lambda **k: type("C", (), k)}
            exec(compile(ast.Module([fn], []), "app.py", "exec"), ns)
            self.assertEqual(ns["generate_audio_with_retry"]("merhaba"), b"mp3")
        return used

    def test_turkish_palace_uses_turkish(self):
        self.assertEqual(self.run_fn("tr"), ["tr"])

    def test_tatar_palace_keeps_russian(self):
        self.assertEqual(self.run_fn("ru"), ["ru"])


if __name__ == "__main__":
    unittest.main()
