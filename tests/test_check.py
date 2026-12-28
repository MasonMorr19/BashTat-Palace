import json
import pathlib
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import check  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


class CheckTest(unittest.TestCase):
    def test_repo_is_healthy(self):
        self.assertEqual(check.problems(), [])

    def _copy(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        shutil.copy(ROOT / "palaces.json", tmp / "palaces.json")
        for p in ("palaces/bashkir", "palaces/tatar", "palaces/turkish", "palaces/russian"):
            (tmp / p).mkdir(parents=True)
            (tmp / p / "README.md").write_text("x", encoding="utf-8")
        return tmp

    def test_missing_folder_fails(self):
        tmp = self._copy()
        shutil.rmtree(tmp / "palaces/tatar")
        self.assertTrue(any("tatar" in p for p in check.problems(tmp)))

    def test_imported_needs_provenance(self):
        tmp = self._copy()
        man = json.loads((tmp / "palaces.json").read_text(encoding="utf-8"))
        man["palaces"][0]["imported"] = True
        (tmp / "palaces.json").write_text(json.dumps(man), encoding="utf-8")
        self.assertTrue(any("PROVENANCE" in p for p in check.problems(tmp)))

    def test_broken_net_edge_fails(self):
        tmp = self._copy()
        (tmp / "net").mkdir()
        (tmp / "net/bashtat_net.json").write_text(json.dumps(
            {"nodes": [{"id": "ba:һыу"}], "edges": [{"a": "ba:һыу", "b": "tt:су"}]}), encoding="utf-8")
        self.assertTrue(any("broken edge" in p for p in check.problems(tmp)))

    def test_committed_pyc_fails(self):
        tmp = self._copy()
        (tmp / "tools/__pycache__").mkdir(parents=True)
        (tmp / "tools/__pycache__/vault.cpython-313.pyc").write_bytes(b"x")
        import subprocess
        subprocess.run(["git", "init", "-q"], cwd=tmp, check=True)
        self.assertTrue(any("cache" in p for p in check.problems(tmp)))


class NarratorTest(unittest.TestCase):
    def test_narrator_manifest(self):
        folder = ROOT / "app/vr-expanding-world/narrator"
        self.assertEqual(check.narrator_problems(folder), [])

    def test_duplicate_missing_and_orphan(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            (folder / "clips").mkdir()
            (folder / "clips/orphan.mp3").touch()
            line = dict(id="welcome", file="welcome.mp3", ready=True)
            (folder / "lines.json").write_text(json.dumps({"lines": [line, line]}))
            errors = check.narrator_problems(folder)
            self.assertIn("duplicate narrator ID welcome", errors)
            self.assertIn("missing ready clip welcome.mp3", errors)
            self.assertIn("unlisted narrator clip orphan.mp3", errors)


if __name__ == "__main__":
    unittest.main()
