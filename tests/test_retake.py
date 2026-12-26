"""Finding and re-recording badly said clips (tools/listen_check.py, tools/retake.py): the parts that need no voice."""
import sys
import unittest
from pathlib import Path
from unittest import mock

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

    def test_one_failed_sentence_does_not_stop_a_word(self):
        import queue

        class Ear:
            def __init__(self, threads): pass
            def latin(self, text, lang): return text
            def score(self, w, latin): return 0.0, "esh"

        class Voice:
            rate = 16000
            def __init__(self, voice): pass
            def say(self, text, before, after, seed):
                if not after:
                    raise ValueError("letters and sounds do not line up")
                return None

        jobs, done = queue.Queue(), queue.Queue()
        jobs.put(("bashkir", "x", "эш", "bak", 0.0))        # nothing 0.7 better, so nothing is written
        jobs.put(None)
        with mock.patch.object(R.L, "Listener", Ear), mock.patch.object(R, "Voice", Voice):
            R.worker(jobs, done, 1)
        self.assertEqual(done.get()[2:5], (0.0, 0.0, "esh"))

    def test_words_are_spelled_for_their_voice(self):
        self.assertEqual(R.spell("ёж", "rus", set("ежзийк ")), "еж")
        self.assertEqual(R.spell("IŞIK", "tur", set("ışk ")), "ışık")


if __name__ == "__main__":
    unittest.main()
