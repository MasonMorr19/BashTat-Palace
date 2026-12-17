import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import push_recordings as P  # noqa: E402


class PushRecordings(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.mine, self.theirs = base / "mine" / P.CLIP_DIRS[0], base / "theirs" / P.CLIP_DIRS[0]
        for d in (self.mine, self.theirs):
            d.mkdir(parents=True)
        (self.mine / "a.mp3").write_bytes(b"same")
        (self.theirs / "a.mp3").write_bytes(b"same")
        (self.mine / "b.mp3").write_bytes(b"new")
        (self.mine / "c.mp3").write_bytes(b"half done")        # no index line: not ready
        (self.mine / "index.json").write_text(json.dumps({"a": {"text": "а"}, "b": {"text": "б"}}), encoding="utf-8")
        (self.theirs / "index.json").write_text(json.dumps({"a": {"text": "а"}, "z": {"text": "з"}}), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_only_new_indexed_clips(self):
        self.assertEqual(P.new_clips(self.mine, self.theirs), ["b.mp3"])

    def test_copy_keeps_main_entries_and_adds_mine(self):
        counts = P.copy_into(Path(self.tmp.name) / "mine", Path(self.tmp.name) / "theirs")
        self.assertEqual(counts[P.CLIP_DIRS[0]], 1)
        idx = json.loads((self.theirs / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(idx), ["a", "b", "z"])
        self.assertFalse((self.theirs / "c.mp3").exists())
        self.assertEqual(P.new_clips(self.mine, self.theirs), [])   # second run: nothing new

    def test_launcher_asks_before_pushing(self):
        bat = (ROOT / "push_recordings.bat").read_bytes()
        self.assertIn(b"\r\n", bat)
        self.assertIn(b"--dry", bat)
        self.assertIn(b"set /p OK=", bat)
        self.assertIn(b"push_recordings.bat", (ROOT / "make_shortcuts.ps1").read_bytes())


if __name__ == "__main__":
    unittest.main()
