"""The VR world (V58): every word it shows speaks, the palace rooms are complete, and it can be revealed where teleport lands."""
import json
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
        self.assertEqual(len(places), 17)
        self.assertEqual(len(speech.pictures()), 91)
        for place in places:
            self.assertEqual(len(place["rooms"]), 7, place["station"])
            for room in place["rooms"]:
                if "layers" not in place:
                    self.assertEqual(len(room["words"]), 2 if place["language"] in speech.ROOM_LANGS else 0)
        worker = (speech.VR / "sw.js").read_text(encoding="utf-8")
        page = (speech.VR / "index.html").read_text(encoding="utf-8")
        for name in ("palace-rooms-data.js", "nature-sound.js", "palace-rooms.js"):
            self.assertIn(name, worker)
            self.assertIn(f'src="{name}"', page)
        self.assertLess(page.index('src="district-atlas.js"'), page.index('src="palace-rooms.js"'))
        self.assertLess(page.index('src="palace-rooms.js"'), page.index('src="street-walk.js"'))

    def test_a_village_evening_has_four_layers_and_ends_with_peace(self):
        village = next(p for p in speech.rooms() if p["station"] == "village_evening")
        self.assertEqual(len(village["layers"]), 4)
        words = [w for room in village["rooms"] for w in room["words"]]
        self.assertEqual([sum(w["layer"] <= n for w in words) for n in (1, 2, 3, 4)], [8, 14, 30, 33])
        for room in village["rooms"]:
            self.assertTrue(any(w["layer"] == 1 for w in room["words"]), room["zoom"])
            self.assertLessEqual(len(room["words"]), 6)  # the wall has six places
        self.assertEqual(words[-1]["word"], "тыныслыҡ")

    def test_real_speakers_are_credited_and_come_first(self):
        import build_vr_real_speech as real
        real.check()
        read = lambda name: (speech.VR / name).read_text(encoding="utf-8")  # noqa: E731
        page = read("index.html")
        order = [page.index(f'src="{n}"') for n in ("pronunciation-data.js", "real-speech.js", "public-speech.js")]
        self.assertEqual(order, sorted(order))
        self.assertIn("REAL_SPEECH", read("sw.js"))
        self.assertIn('id="roomsCredit"', page)
        readme = read("README.md")
        for e in real.sources():
            self.assertIn(e["speaker"], readme)
            self.assertIn(e["word"], readme)

    def test_no_common_voice_clip_is_published(self):
        # Common Voice does not allow its recordings to be shared again.
        self.assertEqual([str(p) for p in speech.VR.rglob("word_[0-9]*.mp3")], [])
        self.assertFalse((speech.VR / "real-voice").exists())


class VrCastVoices(unittest.TestCase):
    """Women speak with a woman's voice and men with a man's, in every city."""

    def test_every_character_has_a_fitting_clip(self):
        import build_vr_cast_voices as cast
        self.assertEqual(cast.OUT.read_text(encoding="utf-8"), cast.text(), "run tools/build_vr_cast_voices.py")
        needed = cast.needed()
        for (who, lang), words in needed.items():
            self.assertEqual(who == "man", lang == "tl", (who, lang))  # only where the ordinary clip is the wrong one
            for key in words:
                self.assertTrue((speech.VR / cast.clip(who, lang, key)).is_file(), (who, lang, key))
        for role, gender, stop in cast.people():
            if gender == "woman":
                self.assertIn(role, cast.CAST["vr"])

    def test_the_game_asks_for_the_character(self):
        read = lambda name: (speech.VR / name).read_text(encoding="utf-8")  # noqa: E731
        self.assertIn("castVoice(p.role,p.gender)", read("residents.js"))
        self.assertIn("castVoice(v.title,v.wardrobe.gender)", read("daily-life.js"))
        self.assertIn("castVoice('Barista','woman')", read("city-block.js"))
        self.assertIn("CAST_SPEECH", read("sw.js"))
        page = read("index.html")
        self.assertLess(page.index('src="cast-speech.js"'), page.index('src="quick-nav.js"'))


class VrDialogue(unittest.TestCase):
    """Every dialogue line speaks, in the voice of whoever says it."""

    def test_every_line_has_its_recordings(self):
        import build_vr_dialogue as dialogue
        self.assertEqual(dialogue.OUT.read_text(encoding="utf-8"), dialogue.text(), "run tools/build_vr_dialogue.py")
        self.assertEqual(dialogue.missing(), [])
        self.assertEqual(len(dialogue.voices()), len(dialogue.lines()))
        takes = {}
        for f in (ROOT / "recordings").glob("session-*-manifest.json"):
            takes.update({x["id"]: x["line"] for x in json.loads(f.read_text(encoding="utf-8"))["entries"]})
        for e in dialogue.lines():  # the caption on screen is the line that was recorded
            self.assertEqual(takes[e["id"]], e["line"])
        for i, line in dialogue.peace().items():
            self.assertEqual(takes[i], line["line"])

    def test_the_deck_plays_the_speakers_own_voice(self):
        read = lambda name: (speech.VR / name).read_text(encoding="utf-8")  # noqa: E731
        self.assertIn("e.voices?.[who]||e.recorded", read("dialogue-deck.js"))
        self.assertEqual(read("residents.js").count("castVoice(p.role,p.gender)"), 3)
        self.assertIn("DIALOGUE_AUDIO", read("sw.js"))
        page = read("index.html")
        self.assertLess(page.index('src="dialogue-data.js"'), page.index('src="dialogue-audio.js"'))
        self.assertIn('<script src="dialogue-audio.js">', page)          # runs while the page is read
        self.assertIn('<script defer src="living-dialogue.js">', page)   # runs after it


if __name__ == "__main__":
    unittest.main()
