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

    def test_collects_tatar_only(self):
        texts = m.collect()
        self.assertGreater(len(texts), 500)
        self.assertIn("Кол Шәриф", texts)
        self.assertFalse([t for t in texts if any("a" <= c.lower() <= "z" for c in t)][:1])


if __name__ == "__main__":
    unittest.main()
