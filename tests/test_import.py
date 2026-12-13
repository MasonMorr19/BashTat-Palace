import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import import_palace  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, check=True,
                   capture_output=True)


class ImportTest(unittest.TestCase):
    def setUp(self):
        self.src = pathlib.Path(tempfile.mkdtemp())
        (self.src / "Tatar Vault").mkdir()
        (self.src / "Tatar Vault" / "су.md").write_text("water", encoding="utf-8")
        (self.src / "tools" / "__pycache__").mkdir(parents=True)
        (self.src / "tools" / "__pycache__" / "x.pyc").write_bytes(b"x")
        (self.src / "README.md").write_text("# Tatar", encoding="utf-8")
        git(self.src, "init", "-q")
        git(self.src, "add", "-A")
        git(self.src, "commit", "-qm", "x")
        self.root = pathlib.Path(tempfile.mkdtemp())
        shutil.copy(ROOT / "palaces.json", self.root / "palaces.json")
        self.old = import_palace.ROOT
        import_palace.ROOT = self.root

    def tearDown(self):
        import_palace.ROOT = self.old

    def test_copies_skips_caches_and_is_idempotent(self):
        import_palace.import_palace("tatar", [str(self.src)])
        dest = self.root / "palaces" / "tatar"
        self.assertTrue((dest / "Tatar Vault" / "су.md").is_file())
        self.assertFalse((dest / "tools" / "__pycache__").exists())
        first = (dest / "PROVENANCE.json").read_text(encoding="utf-8")
        import_palace.import_palace("tatar", [str(self.src)])
        self.assertEqual(first, (dest / "PROVENANCE.json").read_text(encoding="utf-8"))
        prov = json.loads(first)
        self.assertEqual(sorted(prov["files"]), ["README.md", "Tatar Vault/су.md"])
        man = json.loads((self.root / "palaces.json").read_text(encoding="utf-8"))
        self.assertTrue(next(p for p in man["palaces"] if p["id"] == "tatar")["imported"])

    def test_wrong_number_of_sources_fails(self):
        with self.assertRaises(SystemExit):
            import_palace.import_palace("bashkir", [str(self.src)])


if __name__ == "__main__":
    unittest.main()
