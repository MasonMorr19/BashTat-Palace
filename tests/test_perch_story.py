"""The Rider at the Edge: runs the level's own tests, and keeps narrator recordings out of the public repository."""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / "app/perch-stories/ufa_salawat"


class PerchStoryTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_curator_and_story(self):
        run = subprocess.run(["node", "--test", "tests/test_curator.js"], cwd=LEVEL, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stdout[-3000:])

    def test_editing_app(self):
        run = subprocess.run([sys.executable, "-W", "ignore", "tests/test_studio.py"], cwd=LEVEL, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stderr[-3000:])

    def test_no_narrator_recordings_are_committed(self):
        run = subprocess.run(["git", "ls-files", "app/perch-stories"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        allowed = ("/audio/beds/", "-world.mp3", "/voices/ba/", "/music/")
        extra = [f for f in run.stdout.splitlines() if f.endswith((".mp3", ".wav", ".ogg")) and not any(a in f for a in allowed)]
        self.assertEqual(extra, [])

    def test_words_match_the_perch(self):
        perches = json.loads((ROOT / "app/data/bashkir/pook.json").read_text(encoding="utf-8"))["pook"]
        perches = perches.values() if isinstance(perches, dict) else perches
        rooms = next(p for p in perches if p["id"] == "ufa_salawat")["rooms"]
        words = json.loads((LEVEL / "voices/ba/words.json").read_text(encoding="utf-8"))
        self.assertEqual([w for r in rooms for w in r["words"] if w not in words.values()], [])


if __name__ == "__main__":
    unittest.main()
