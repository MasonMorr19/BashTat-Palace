import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "tatar_voice"))
import audio_gaps as G  # noqa: E402
import build_explorer as B  # noqa: E402
import make_audio_tat as M  # noqa: E402
import tatar_verbs as T  # noqa: E402


class AudioGaps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tt, cls.ba = G.areas("tatar"), G.areas("bashkir")

    def test_tidy_is_what_the_apps_hash(self):
        self.assertEqual(G.tidy("ил  (country)"), "ил")
        self.assertEqual(B.clip_key(G.tidy(" Рәхмәт! ")), B.clip_key("Рәхмәт!"))

    def test_areas_cover_the_buttons(self):
        self.assertEqual(set(self.tt), {"palace walk", "streamlit rooms", "verbs", "grammar", "my words", "my texts", "dictionary", "sentences"})
        self.assertEqual(set(self.ba), {"palace walk", "streamlit rooms", "my words", "my texts", "dictionary", "sentences"})
        self.assertIn("Казан Кремле", self.tt["palace walk"])          # pook name
        self.assertIn("Бында тау бар.", self.ba["palace walk"])        # pook line

    def test_every_verb_form_is_listed(self):
        v = T.load()[0]
        forms = self.tt["verbs"]
        self.assertIn(v["inf"], forms)
        for t, *_ in T.TENSES:
            self.assertIn(T.form(v, t, 1, True)["form"], forms)

    def test_missing_skips_recorded_and_optional(self):
        got = G.have("tatar")
        gaps = G.missing("tatar")
        self.assertFalse([t for t in gaps if B.clip_key(t) in got])
        self.assertEqual(len(gaps), len({B.clip_key(t) for t in gaps}))
        sentences = set(self.tt["sentences"]) - set(self.tt["streamlit rooms"]) - set(self.tt["palace walk"])
        self.assertFalse(sentences & set(gaps))                      # optional unless named

    def test_all_takes_the_big_areas_too(self):
        default, every = G.missing("bashkir"), G.missing("bashkir", {"all"})
        self.assertTrue(set(default) <= set(every))
        self.assertGreater(len(every), len(default))

    def test_launchers_record_offline_and_can_pause(self):
        bat = (ROOT / "record_audio.bat").read_bytes()
        self.assertIn(b"\r\n", bat)                                  # Windows line ends
        for need in (b"HF_HUB_OFFLINE=1", b"--gaps", b"build_explorer.py", b"STOP"):
            self.assertIn(need, bat)
        self.assertIn(b"STOP", (ROOT / "stop_recording.bat").read_bytes())

    def test_tatar_recorder_leaves_open_data_to_gaps(self):
        self.assertIn("lexicon.json", M.SKIP_FILES)
        self.assertIn("examples.json", M.SKIP_FILES)


if __name__ == "__main__":
    unittest.main()
