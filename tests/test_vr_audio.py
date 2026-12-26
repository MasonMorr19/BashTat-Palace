"""The VR rooms: every word has a recording, and the page and its offline copy load it."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_vr_audio as vr  # noqa: E402


class VrAudio(unittest.TestCase):
    def test_word_audio_is_up_to_date(self):
        run = subprocess.run([sys.executable, str(ROOT / "tools/build_vr_audio.py"), "--check"],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_every_language_with_words_has_a_clip_folder(self):
        langs = {p["language"] for p in vr.rooms_data() if any(r["words"] for r in p["rooms"])}
        self.assertEqual(langs, set(vr.CLIPS))

    def test_page_and_offline_copy_load_the_voice(self):
        page = (vr.VR / "index.html").read_text(encoding="utf-8")
        worker = (vr.VR / "sw.js").read_text(encoding="utf-8")
        for name in ("word-audio.js", "word-voice.js"):
            self.assertIn(f'src="{name}"', page)
            self.assertIn(f'"./{name}"', worker)
        self.assertIn("importScripts('word-audio.js')", worker)


if __name__ == "__main__":
    unittest.main()
