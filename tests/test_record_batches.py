"""tools/turkish_voice/record_batches.py: order, safety on main, and the commit step (no voice needed)."""
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools" / "turkish_voice"), str(ROOT / "tools")]
import record_batches as R  # noqa: E402


class RecordBatches(unittest.TestCase):
    def test_every_sentence_once_palace_words_first_long_ones_last(self):
        rows = R.sentences()
        self.assertGreater(len(rows), 13000)
        self.assertEqual(len(rows), len({R.M.key(r["t"]) for r in rows}))
        long = [len(r["t"].split()) > 25 for r in rows]
        self.assertTrue(any(long))
        self.assertEqual(long, sorted(long))
        flags = [r["palace"] for r, x in zip(rows, long) if not x]
        self.assertEqual(flags, sorted(flags, reverse=True))

    def test_numbers_are_spelled_out(self):
        text = "15 dakika bekle."
        e = R.entry(text, R.M.speakable(R.M.crisp(text), None))
        self.assertIn("on beş", e["said"])
        self.assertFalse(R.M.misread(e))

    def test_commits_on_a_work_branch_and_refuses_main(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            out = root / "palaces" / "turkish" / "audio_tr"
            out.mkdir(parents=True)
            def git(*a):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=d, check=True, capture_output=True)
            git("init", "-q", "-b", "main")
            git("config", "user.name", "t")
            git("config", "user.email", "t@example.com")
            git("commit", "-q", "--allow-empty", "-m", "start")
            with mock.patch.object(R.M, "ROOT", root), mock.patch.object(R.M, "OUT", out):
                self.assertRaises(SystemExit, R.branch)
                git("switch", "-q", "-c", "work")
                self.assertEqual(R.branch(), "work")
                (out / "a.mp3").write_bytes(b"x")
                (out / "b.part").write_bytes(b"x")
                R.save({"a": {"text": "a"}})
                self.assertEqual(R.commit(1, 2, push=False), "committed")
                subject = subprocess.run(["git", "log", "-1", "--format=%s"], cwd=d, capture_output=True, text=True).stdout
                self.assertIn("[skip ci]", subject)
                self.assertEqual(R.commit(1, 2, push=False), "nothing new to commit")
                files = subprocess.run(["git", "ls-files"], cwd=d, capture_output=True, text=True).stdout.split()
            self.assertEqual(sorted(files), ["palaces/turkish/audio_tr/a.mp3", "palaces/turkish/audio_tr/index.json"])


if __name__ == "__main__":
    unittest.main()
