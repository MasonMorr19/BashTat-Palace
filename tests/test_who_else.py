"""tools/who_else.py finds the unmerged branches that touch the same files."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import who_else as W  # noqa: E402


class WhoElse(unittest.TestCase):
    def test_only_unmerged_work_on_the_same_files_is_listed(self):
        old = os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            def run(*a):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=d, check=True, capture_output=True)

            def commit(name, text):
                p = Path(d, name)
                p.parent.mkdir(exist_ok=True)
                p.write_text(text)
                run("add", ".")
                run("commit", "-m", name)

            run("init", "-q")
            commit("game/a.js", "1")
            run("update-ref", "refs/remotes/origin/merged", "HEAD")
            commit("other/b.md", "1")
            run("update-ref", "refs/remotes/origin/main", "HEAD")
            commit("game/a.js", "2")
            run("update-ref", "refs/remotes/origin/clash", "HEAD")
            run("reset", "-q", "--hard", "refs/remotes/origin/main")
            commit("other/b.md", "2")
            run("update-ref", "refs/remotes/origin/elsewhere", "HEAD")
            try:
                os.chdir(d)
                found = W.overlaps(["game"])
                self.assertEqual([(b, f) for b, _, f in found], [("clash", ["game/a.js"])])
                self.assertEqual(W.overlaps(["game"], skip="origin/clash"), [])
            finally:
                os.chdir(old)


if __name__ == "__main__":
    unittest.main()
