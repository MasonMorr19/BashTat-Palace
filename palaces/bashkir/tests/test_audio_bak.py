"""BashTat check: the 1,475 MMS-bak clips and their index agree (no model needed)."""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "tools" / "bashkir_voice"))
import make_audio_bak as m  # noqa: E402

AUDIO = HERE / "app" / "audio_bak"


class AudioBak(unittest.TestCase):
    def setUp(self):
        self.index = json.loads((AUDIO / "index.json").read_text(encoding="utf-8"))

    def test_every_index_entry_has_its_clip(self):
        missing = [k for k in self.index if not (AUDIO / f"{k}.mp3").is_file()]
        self.assertEqual(missing, [])

    def test_every_clip_is_in_the_index(self):
        extra = [p.stem for p in AUDIO.glob("*.mp3") if p.stem not in self.index]
        self.assertEqual(extra, [])

    def test_file_name_is_the_key_of_its_text(self):
        wrong = [k for k, v in self.index.items() if m.key(v["text"]) != k]
        self.assertEqual(wrong, [])

    def test_clip_count(self):
        self.assertGreaterEqual(len(self.index), 1475)


if __name__ == "__main__":
    unittest.main()
