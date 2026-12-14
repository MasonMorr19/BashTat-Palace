"""Checks for the Tatar recorder that need no model download."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "tatar_voice"))
sys.path.insert(0, str(ROOT / "tools"))
import build_explorer as bx  # noqa: E402
import make_audio_tat as m  # noqa: E402


class TatarVoice(unittest.TestCase):
    def test_letter_swap(self):
        self.assertEqual(m.speakable("Өй һәм җир, таң", None), "μй ћәм ђир, тањ")

    def test_unknown_characters_become_spaces(self):
        vocab = set("абвгдеиклмнорстуыйәүμњђћ ")
        self.assertEqual(m.speakable("Таң! «Өй»", vocab), "тањ μй")

    def test_same_key_as_the_app_and_offline_page(self):
        for t in ("Рәхмәт!", " мәчет ", "Кол Шәриф"):
            self.assertEqual(m.key(t), bx.clip_key(t))

    def test_russian_voice_for_what_is_not_tatar(self):
        rus = m.russian_words()
        self.assertEqual(m.voice_for("ю", rus), "rus")          # a single letter
        self.assertEqual(m.voice_for("телефон", rus), "rus")    # a listed Russian loan
        self.assertEqual(m.voice_for("щётка", rus), "rus")      # Russian-only letters
        self.assertEqual(m.voice_for("юк", rus), "tat")         # short but Tatar
        self.assertEqual(m.voice_for("табип", rus), "tat")      # Arabic loan Tatar says its own way
        self.assertEqual(m.voice_for("өй", rus), "tat")         # Tatar letter wins

    def test_crisp_endings(self):
        self.assertEqual(m.crisp("Рәхмәт!"), "Рәх-мәт.")
        self.assertEqual(m.crisp("Мин сине сагынам"), "Мин сине сагынам.")
        # beats are cut on the real spelling, then the swap: ө stays a vowel for the split
        self.assertEqual(m.speakable(m.crisp("йөрәк"), None), "йμ-рәк.")

    def test_collects_tatar_only(self):
        texts = m.collect()
        self.assertGreater(len(texts), 500)
        self.assertIn("Кол Шәриф", texts)
        self.assertFalse([t for t in texts if any("a" <= c.lower() <= "z" for c in t)][:1])


if __name__ == "__main__":
    unittest.main()


class GuideAndVerbClips(unittest.TestCase):
    def test_guide_texts_are_tatar_only(self):
        import re
        g = m.guide_texts()
        self.assertGreater(len(g), 500)
        for s in g:
            self.assertIsNone(m.BASHKIR_ONLY.search(s), s)
            self.assertIsNone(re.search(r"[A-Za-z]{3}|→|=", s), s)
        self.assertIn("әмма", g)            # "ләкин / әмма" gives both words

    def test_guide_loans_use_the_russian_voice(self):
        self.assertIn("принтер", m.guide_loans())

    def test_verb_forms_are_what_the_worksheet_says(self):
        import tatar_verbs as T
        forms = m.verb_forms(2)
        v = [x for x in T.load() if "worksheet" in x["src"]][0]
        self.assertEqual(len(forms), 2 * len(m.VERB_TENSES) * 2 * 6)
        self.assertIn(T.form(v, "pres", 0)["form"], forms)
        self.assertIn(T.form(v, "dpast", 5, True)["form"], forms)
        self.assertEqual(m.verb_forms(0), [])
