"""Codes like H5N1 and 4x4 are read aloud, and every Turkish sentence has a recording."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "turkish_voice")]
import make_audio_tr as M  # noqa: E402
from say_numbers import misread  # noqa: E402


class TurkishCodes(unittest.TestCase):
    def test_codes_are_spoken(self):
        for text, said in (("Şüpheli H5N1 vakaları", "Şüpheli he beş ne bir vakaları."),
                           ("A(H5N1) virüsü", "a he beş ne bir virüsü."),
                           ("bir 4x4 ile", "bir dörde dört ile."),
                           ("(36x24 mm negatif)", "(otuz altı çarpı yirmi dört milimetre negatif)."),
                           ("15 dakika", "on beş dakika.")):
            self.assertEqual(M.crisp(text), said)

    def test_unknown_code_still_stops(self):
        with self.assertRaises(ValueError):
            M.crisp("Bir X5Y1 raporu")

    def test_every_sentence_is_recorded_with_its_numbers(self):
        index = json.loads((M.OUT / "index.json").read_text(encoding="utf-8"))
        rows = json.loads((M.DATA / "examples.json").read_text(encoding="utf-8"))["sentences"]
        self.assertEqual([r["t"] for r in rows if M.key(r["t"]) not in index], [])
        self.assertEqual([e["text"] for e in index.values() if misread(e)], [])


if __name__ == "__main__":
    unittest.main()
