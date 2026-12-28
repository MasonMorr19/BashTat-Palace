"""The VR world (V58): every word it shows speaks, the palace rooms are complete, and it can be revealed where teleport lands."""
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
    def test_every_word_has_a_clip_and_every_room_a_picture(self):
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
        self.assertIn("importScripts('public-speech.js'", worker)
        self.assertIn("PUBLIC_SPEECH", worker.split("importScripts", 1)[1])
        cache = re.search(r"const CACHE=[\"']([^\"']+)", worker).group(1)
        self.assertIn(f"EXPECTED='{cache}'", (speech.VR / "offline-cache.js").read_text(encoding="utf-8"))

    def test_palace_rooms_are_complete_and_saved_offline(self):
        places = speech.rooms()
        self.assertEqual(len(places), 16)
        self.assertEqual(len(speech.pictures()), 84)
        for place in places:
            self.assertEqual(len(place["rooms"]), 7, place["station"])
            for room in place["rooms"]:
                self.assertEqual(len(room["words"]), 2 if place["language"] in speech.ROOM_LANGS else 0)
        worker = (speech.VR / "sw.js").read_text(encoding="utf-8")
        page = (speech.VR / "index.html").read_text(encoding="utf-8")
        for name in ("palace-rooms-data.js", "nature-sound.js", "palace-rooms.js"):
            self.assertIn(name, worker)
            self.assertIn(f'src="{name}"', page)
        self.assertLess(page.index('src="district-atlas.js"'), page.index('src="palace-rooms.js"'))
        self.assertLess(page.index('src="palace-rooms.js"'), page.index('src="street-walk.js"'))


if __name__ == "__main__":
    unittest.main()
