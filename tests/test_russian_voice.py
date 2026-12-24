"""The Russian sentence recorder (tools/russian_voice/make_audio_rus.py)."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_explorer as bx  # noqa: E402
from russian_voice import make_audio_rus as M  # noqa: E402


class RussianVoice(unittest.TestCase):
    def test_every_sentence_can_be_read_and_no_digit_is_dropped(self):
        rows = M.sentences()
        self.assertGreater(len(rows), 5000)
        for r in rows:
            said = M.speakable(M.crisp(r["t"]), None)     # raises on a digit or an unknown letter
            self.assertTrue(re.fullmatch(r"[а-яё\- ]+", said), r["t"])

    def test_stress_marks_go_but_the_letters_stay(self):
        self.assertEqual(M.plain("Я учу́сь, мой ёж"), "Я учусь, мой ёж")
        self.assertEqual(M.speakable(M.crisp("Джон Ле́ннон роди́лся в 1940 году."), None),
                         "джон леннон родился в тысяча девятьсот сороковом году")
        with self.assertRaises(ValueError):
            M.crisp("У меня 17 котов.")

    def test_breaths_come_between_pieces_of_three_words_or_more(self):
        self.assertEqual(M.pieces("Мы живём в большом доме, а они живут на даче."),
                         ["Мы живём в большом доме", "а они живут на даче"])
        self.assertEqual(M.pieces("Да, я всё понял."), ["Да я всё понял"])

    def test_the_chosen_dictionary_words_can_be_read(self):
        rows = M.words()
        self.assertEqual(len(rows), len({r["t"] for r in rows}))
        for r in rows:
            self.assertTrue(r["en"], r["t"])
            self.assertEqual(len(M.pieces(r["t"])), 1, r["t"])
            self.assertTrue(M.speakable(M.crisp(r["t"]), None), r["t"])

    def test_dictionary_phrases_can_be_read(self):
        rows = M.phrases()
        self.assertGreater(len(rows), 3000)
        self.assertEqual(len(rows), len({M.key(r["t"]) for r in rows}))
        for r in rows:
            self.assertTrue(M.speakable(M.crisp(r["t"]), None), r["t"])

    def test_clip_names_match_the_app(self):
        self.assertEqual(M.key("Я учу́сь."), bx.clip_key("Я учу́сь."))


if __name__ == "__main__":
    unittest.main()
