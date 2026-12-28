"""The VR dialogue recorder: every line reaches the voice whole, and every recorded take is there."""
import json
import sys
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import record_dialogue as R  # noqa: E402


def entries():
    for f in sorted((ROOT / "recordings").glob("session-*-manifest.json")):
        yield from json.loads(f.read_text(encoding="utf-8"))["entries"]


class RecordDialogue(unittest.TestCase):
    def test_russian_yo_is_not_dropped(self):
        vocab = set("абвгдежзийклмнопрстуфхцчшщъыьэюя -")  # the Russian voice has no ё
        self.assertEqual(R.prepare("ru", "До свидания! Приходите ещё.", vocab), "до свидания приходите еще")

    def test_ids_are_unique(self):
        ids = [x["id"] for x in entries()]
        self.assertGreaterEqual(len(ids), 126)
        self.assertEqual(len(ids), len(set(ids)))

    def test_recorded_takes_are_24k_mono_and_not_babble(self):
        for x in entries():
            if not (x["voice"] or "").startswith("offline:"):
                continue
            with self.subTest(x["id"]), wave.open(str(ROOT / "recordings/dialogue/offline" / x["lang"] / x["filename"])) as w:
                self.assertEqual((w.getnchannels(), w.getframerate(), w.getsampwidth()), (1, 24000, 2))
                self.assertTrue(1.2 < w.getnframes() / w.getframerate() < 3 + .075 * len(x["line"]))  # longer is babble

    def test_every_cast_character_has_their_own_voice(self):
        cast = json.loads((ROOT / "recordings/voices.json").read_text(encoding="utf-8"))
        for x in entries():
            if x["role"] in cast["cast"]:
                with self.subTest(x["id"]):
                    voice = cast["cast"][x["role"]]
                    self.assertEqual(x["timbre"], "openvoice-v2:" + cast["voices"][voice]["tone"])
                    self.assertTrue((ROOT / "recordings/dialogue/offline-timbre" / x["lang"] / x["filename"]).is_file())

    def test_every_scene_has_its_english_transcript(self):
        import scene_transcripts as T
        self.assertEqual(T.OUT.read_text(encoding="utf-8"), T.text(), "run python tools/scene_transcripts.py")
        self.assertTrue(all(x["english"].strip() for x in entries()))


if __name__ == "__main__":
    unittest.main()
