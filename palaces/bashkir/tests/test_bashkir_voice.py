"""Checks for the MMS Bashkir recorder that need no model download."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "bashkir_voice"))
import make_audio_bak as m  # noqa: E402


class Voice(unittest.TestCase):
    def test_swaps_letters_the_voice_lacks(self):
        self.assertEqual(m.speakable("Ёлка щи", None), "йолка ши")

    def test_unknown_characters_become_spaces_not_silence(self):
        vocab = set("абвгдеиклмнорстуыйҡәөүҙҫһғң -")
        self.assertEqual(m.speakable("Тау! «Ҡала»", vocab), "тау ҡала")

    def test_key_ignores_spacing(self):
        self.assertEqual(m.key(" тау  ҡала "), m.key("тау ҡала"))

    def test_collect_skips_russian_and_english(self):
        import json, tempfile
        with tempfile.TemporaryDirectory() as d:
            app = Path(d)
            (app / "data").mkdir()
            (app / "data" / "w.json").write_text(json.dumps([
                {"bashkir": "һыу", "russian": "вода", "english": "water", "rel": ["ил (country)"]},
                {"note": "'Бал' (bal) means honey."}], ensure_ascii=False), encoding="utf-8")
            self.assertEqual(m.collect(app), ["һыу", "ил"])


if __name__ == "__main__":
    unittest.main()
