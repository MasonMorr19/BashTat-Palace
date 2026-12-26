"""The VR street walks: every word has a recording, and it can be revealed where teleport lands."""
import math
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_vr_street_audio as street  # noqa: E402


class VrStreets(unittest.TestCase):
    def test_word_audio_is_up_to_date(self):
        run = subprocess.run([sys.executable, str(ROOT / "tools/build_vr_street_audio.py"), "--check"],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_three_regions_of_seven_stops(self):
        self.assertEqual({k: len(v["landmarks"]) for k, v in street.walks().items()},
                         {"ufa": 7, "kazan": 7, "tahanan": 7})

    def test_words_can_be_revealed_from_every_landing(self):
        page = (street.VR / "street-walk.js").read_text(encoding="utf-8")
        reach = float(re.search(r"REVEAL_REACH=([\d.]+)", page).group(1))
        for region, walk in street.walks().items():
            for stop in walk["landmarks"]:
                with self.subTest(region=region, stop=stop["label"]):
                    self.assertLess(math.dist(stop["point"], stop["spawn"]), reach)

    def test_page_and_offline_copy_load_the_voice(self):
        page = (street.VR / "index.html").read_text(encoding="utf-8")
        worker = (street.VR / "sw.js").read_text(encoding="utf-8")
        for name in ("word-audio.js", "word-voice.js"):
            self.assertIn(f'src="{name}"', page)
            self.assertIn(f"'./{name}'", worker)
        self.assertIn("importScripts('word-audio.js')", worker)


if __name__ == "__main__":
    unittest.main()
