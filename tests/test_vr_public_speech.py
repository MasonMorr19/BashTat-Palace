"""The VR world (V58): every memory-stop word speaks, and it can be revealed where teleport lands."""
import math
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_vr_public_speech as speech  # noqa: E402


class VrPublicSpeech(unittest.TestCase):
    def test_every_stop_word_has_a_clip(self):
        run = subprocess.run([sys.executable, str(ROOT / "tools/build_vr_public_speech.py"), "--check"],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_words_can_be_revealed_from_every_landing(self):
        page = (speech.VR / "street-walk.js").read_text(encoding="utf-8")
        reach = float(re.search(r"REVEAL_REACH=([\d.]+)", page).group(1))
        for region, walk in speech.walks().items():
            self.assertEqual(len(walk["landmarks"]), 7, region)
            for stop in walk["landmarks"]:
                with self.subTest(region=region, stop=stop["label"]):
                    self.assertLess(math.dist(stop["point"], stop["spawn"]), reach)

    def test_page_and_offline_copy_load_the_clips(self):
        page = (speech.VR / "index.html").read_text(encoding="utf-8")
        worker = (speech.VR / "sw.js").read_text(encoding="utf-8")
        self.assertLess(page.index('src="pronunciation-data.js"'), page.index('src="public-speech.js"'))
        self.assertIn("importScripts('public-speech.js')", worker)
        self.assertIn("PUBLIC_SPEECH", worker.split("importScripts", 1)[1])


if __name__ == "__main__":
    unittest.main()
