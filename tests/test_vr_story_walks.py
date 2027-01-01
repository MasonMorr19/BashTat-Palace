"""The story walks and the bus guide use finished recordings, word for word."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VR = ROOT / "app/vr-expanding-world"


class StoryWalks(unittest.TestCase):
    def test_clips_match_their_manifests(self):
        run = subprocess.run([sys.executable, ROOT / "tools/build_vr_story_walks.py", "--check"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_every_line_has_english_and_ends_well(self):
        text = (VR / "story-walks-data.js").read_text(encoding="utf-8")
        walks = json.loads(text[text.index("["):text.rindex("]") + 1])
        self.assertEqual(len(walks), 4)
        for walk in walks:
            for cue in (c for s in walk["stops"] for c in s["cues"]):
                with self.subTest(walk["id"], line=cue["text"]):
                    self.assertTrue(cue["text"].isascii() or cue.get("english"))
                    self.assertTrue(cue.get("url") or cue.get("wait"))
        lookout = next(s for s in walks[0]["stops"] if s["name"] == "The lookout")
        self.assertIn("peace", [c.get("english") for c in lookout["cues"]])

    def test_page_and_offline_copy_load_them(self):
        page, worker = ((VR / f).read_text(encoding="utf-8") for f in ("index.html", "sw.js"))
        for part in ("story-walks-data.js", "story-walks.js"):
            self.assertIn(part, page)
            self.assertIn(part, worker)
        self.assertIn("tour-guide/", worker)


if __name__ == "__main__":
    unittest.main()
