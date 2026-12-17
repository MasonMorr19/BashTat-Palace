"""tools/bashkir_voice/rerecord_bak.py: same texts and keys as the palace recorder, the two voice rules."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "bashkir_voice"))
import rerecord_bak as r  # noqa: E402


class Rerecord(unittest.TestCase):
    def test_same_texts_as_the_existing_clips(self):
        index = json.loads((r.OUT / "index.json").read_text(encoding="utf-8"))
        # every palace text has a clip; the index may hold more (--gaps adds pook, Dictionary, sentences)
        self.assertLessEqual({r.key(t) for t in r.collect(r.APP)}, set(index))

    def test_russian_voice_rule(self):
        rus = r.russian_words()
        self.assertEqual(r.voice_for("Ж", rus), "rus")             # a single letter
        self.assertEqual(r.voice_for("автобус", rus), "rus")       # a listed loan
        self.assertEqual(r.voice_for("конституция", rus), "rus")   # ц, no Bashkir letter
        self.assertEqual(r.voice_for("батыр", rus), "bak")
        self.assertEqual(r.voice_for("аҡҡош", rus), "bak")         # Bashkir letter wins

    def test_crisp_beats_and_stop(self):
        self.assertEqual(r.crisp("батыр"), "ба-тыр.")
        self.assertEqual(r.crisp("ҡараңғы"), "ҡа-раң-ғы.")
        self.assertEqual(r.crisp("Батырҙарҙың тыуыуы!"), "Батырҙарҙың тыуыуы.")
        vocab = set("абтыр ")
        self.assertEqual(r.said("батыр", "bak", vocab), "ба тыр")  # '-' and '.' not in vocab -> space


if __name__ == "__main__":
    unittest.main()
