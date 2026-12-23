"""The example sentences follow the import rules (tools/import_open.py, tools/example_rules.json)."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import import_open as io  # noqa: E402


class Examples(unittest.TestCase):
    def test_examples_match_the_import_rules(self):
        for palace in io.PALACES:
            rows = json.loads((io.DATA / palace / "examples.json").read_text(encoding="utf-8"))["sentences"]
            self.assertEqual([r["id"] for r in rows if r["src"] != "flores" and not io.keep_line(r["t"], r["en"])], [], palace)
            words = json.loads((io.DATA / palace / "lexicon.json").read_text(encoding="utf-8"))["entries"]
            self.assertTrue(all(io.keep_entry(r) for r in words), palace)

    def test_ordinary_lines_stay(self):
        for t, en in (("Петух поёт.", "The cock crows at dawn."), ("Школа в двух километрах.", "The school is two kilometers away.")):
            self.assertTrue(io.keep_line(t, en), en)


if __name__ == "__main__":
    unittest.main()
