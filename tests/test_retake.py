"""Finding and re-recording badly said clips (tools/listen_check.py, tools/retake.py): the parts that need no voice."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import listen_check as L  # noqa: E402
import retake as R  # noqa: E402


class Retake(unittest.TestCase):
    def test_numbers_are_checked_as_they_were_said(self):
        self.assertEqual(L.text_of({"text": "11 йыл", "said": "ун бер йыл"}), "ун бер йыл")
        self.assertEqual(L.text_of({"text": "ров", "said": "ров."}), "ров")

    def test_letters_of_a_word(self):
        self.assertEqual(L.letters("ц-ц"), 2)

    def test_every_voice_has_little_sentences_around_the_word(self):
        self.assertEqual(set(R.CARRY), {lang for lang, _ in L.CLIPS.values()})
        self.assertEqual(set(R.LEVEL), set(L.CLIPS))
        for lang, frames in R.CARRY.items():
            for before, after in frames:
                self.assertTrue(before or after)
                self.assertTrue(not before or before.endswith(" "), (lang, before))      # words must not run together
                self.assertTrue(not after or after.startswith(" "), (lang, after))

    def test_words_are_spelled_for_their_voice(self):
        self.assertEqual(R.spell("ёж", "rus", set("ежзийк ")), "еж")
        self.assertEqual(R.spell("IŞIK", "tur", set("ışk ")), "ışık")


if __name__ == "__main__":
    unittest.main()
