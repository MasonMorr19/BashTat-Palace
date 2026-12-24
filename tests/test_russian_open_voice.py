"""tools/russian_voice/record_open.py: which Russian words are worth a recording first."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "russian_voice")]
import record_open as R  # noqa: E402


class Choice(unittest.TestCase):
    def test_an_inflected_word_counts_for_its_dictionary_form(self):
        line = lambda w, forms, tags=(): json.dumps({"word": w, "pos": "noun", "senses": [{"tags": list(tags)}], "forms": [{"form": f} for f in forms]})
        table = R.form_table([line("книга", ["кни́гу", "кни́ги"]), line("вода", ["воды́"]), line("том", ["тома"]), line("фу", ["фу"], ["vulgar"])],
                             {"книга", "вода", "том", "фу"})
        s = [{"t": "Я читаю книгу."}, {"t": "Дай мне книги."}, {"t": "Нет воды. Фу!"}, {"t": "Я не видел Тома."}]
        self.assertEqual(R.common_words(table, s), ["книга", "вода"])      # Тома is Tom, not a volume

    def test_all_words_starts_with_the_common_ones(self):
        ranked, every = R.choose(6000), R.choose(0, everything=True)
        self.assertEqual(every[:len(ranked)], ranked)
        self.assertEqual(len(every), len(set(every)))
        self.assertGreater(len(every), 50000)
        self.assertFalse([w for w in every if w.startswith("-") or w.endswith("-")])

    def test_real_choice(self):
        picked = R.choose(300)
        self.assertEqual((len(picked), len(set(picked))), (300, 300))
        self.assertTrue({"думать", "книга", "работать"} <= set(picked[:300]))
        self.assertFalse({"томат", "мэрия", "ласт", "кака", "нии"} & set(picked[:300]))


if __name__ == "__main__":
    unittest.main()
