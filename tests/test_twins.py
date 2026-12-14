"""BashTat Net twins (tools/build_twins.py) and the meanings they lend across palaces."""
import json
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_explorer as bx  # noqa: E402
import build_twins as bt  # noqa: E402

DIX = """<dictionary><section>
<e><p><l>акча<s n="n"/></l><r>аҡса<s n="n"/></r></p></e>
<e><p><l>Казан<s n="np"/><s n="top"/></l><r>Ҡазан<s n="np"/><s n="top"/></r></p></e>
<e><p><l>BAE<s n="abbr"/></l><r>BAE<s n="abbr"/></r></p></e>
<e><p><l>микән<s n="qst"/></l><r>мы<b/>икән<s n="qst"/></r></p></e>
</section></dictionary>"""


class Twins(unittest.TestCase):
    def test_pairs_skip_names_and_latin(self):
        self.assertEqual(bt.pairs(DIX), [["акча", "аҡса", "n"], ["микән", "мы икән", "qst"]])

    def test_repo_file_credits_apertium(self):
        d = json.loads(bt.OUT.read_text(encoding="utf-8"))
        self.assertEqual(d["source"]["licence"], "GPL-3.0")
        self.assertGreater(len(d["pairs"]), 20000)
        cyr = re.compile(r"[А-Яа-яӘәӨөҮүҖҗҢңҺһҘҙҪҫҠҡҒғ]")
        self.assertTrue(all(cyr.search(t) and cyr.search(b) for t, b, _ in d["pairs"]))

    def test_tatar_borrows_meanings_through_twins(self):
        o = bx.open_data("tatar")
        twin = [e for e in o["entries"] if e[3] == "twin"]
        self.assertGreater(len(twin), 1000)
        self.assertIn("twin", o["sources"])
        own = {e[0].lower() for e in o["entries"] if e[3] != "twin"}
        self.assertFalse([e for e in twin if e[0].lower() in own])   # never shadows a real entry
        self.assertTrue(all(e[4] for e in twin))                      # always names the twin


if __name__ == "__main__":
    unittest.main()
