"""Word inbox: tools/import_words.py and the /inbox endpoint of tools/serve.py."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import import_words as I  # noqa: E402
import serve  # noqa: E402

HEAD = "\t".join(I.COLS) + "\n"


class ImportWordsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.data, self.inbox = self.tmp / "data", self.tmp / "inbox"
        for p in I.PALACES:
            (self.data / p).mkdir(parents=True)
            shutil.copy(ROOT / "app" / "data" / p / "pook.json", self.data / p / "pook.json")
        (self.data / "net").mkdir()
        (self.data / "bashkir" / "lexicon.json").write_text(json.dumps(
            {"entries": [{"w": "китап", "en": "book", "src": "wiktionary"}, {"w": "тау", "en": "mountain", "src": "wiktionary"}]}), encoding="utf-8")
        (self.data / "turkish" / "lexicon.json").write_text(json.dumps(
            {"entries": [{"w": "kurai", "en": "a reed flute (kurai)", "src": "wiktionary"}]}), encoding="utf-8")
        (self.data / "net" / "twins.json").write_text(json.dumps({"pairs": [["курай", "ҡурай", "n"]]}), encoding="utf-8")
        self.inbox.mkdir()
        for p in I.PALACES:
            (self.inbox / f"{p}.tsv").write_text(HEAD, encoding="utf-8")
        self._old = (I.DATA, I.INBOX)
        I.DATA, I.INBOX = self.data, self.inbox

    def tearDown(self):
        I.DATA, I.INBOX = self._old
        shutil.rmtree(self.tmp)

    def test_import_skip_twin_and_archive(self):
        (self.inbox / "bashkir.tsv").write_text(
            HEAD + "ҡурай\treed flute\tUfa Arena\theart\tҠурай моңло.\tThe kurai is soulful.\ta concert in Ufa\n"
            "китап\tbook\t\t\t\t\t\n"
            "# a note\n"
            "\tno word here\t\t\t\t\t\n", encoding="utf-8")
        rep = I.run(today="2026-12-21")["bashkir"]
        self.assertEqual([e["w"] for e in rep["added"]], ["ҡурай"])
        self.assertEqual([r["word"] for r in rep["skipped"]], ["китап"])
        self.assertEqual(len(rep["bad"]), 1)
        e = json.loads((self.data / "bashkir" / "my_words.json").read_text(encoding="utf-8"))["entries"][0]
        self.assertEqual((e["place"], e["room"], e["src"], e["added"]), ("ufa_arena", "heart", "a concert in Ufa", "2026-12-21"))
        self.assertIn({"palace": "tatar", "w": "курай", "via": "Apertium twin list"}, e["twins"])
        self.assertIn({"palace": "turkish", "w": "kurai", "via": "same English"}, e["twins"])
        # the bad row stays in the inbox, the good ones are archived
        left = (self.inbox / "bashkir.tsv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(left), 2)
        self.assertIn("ҡурай", (self.inbox / "done" / "2026-12-21-bashkir.tsv").read_text(encoding="utf-8"))
        # running again adds nothing twice
        self.assertEqual(I.run(today="2026-12-21")["bashkir"]["added"], [])
        self.assertEqual(I.check(), [])

    def test_downloaded_file_is_used_up(self):
        dl = self.tmp / "Downloads"
        dl.mkdir()
        (dl / "bashtat-inbox-tatar-2026-12-21.tsv").write_text(HEAD + "өчпочмак\ttriangle pie\t\t\t\t\tTubatay menu\n", encoding="utf-8")
        self.assertEqual(I.fetch_downloads(dl), ["bashtat-inbox-tatar-2026-12-21.tsv"])
        rep = I.run(today="2026-12-21")["tatar"]
        self.assertEqual([e["w"] for e in rep["added"]], ["өчпочмак"])
        self.assertFalse(list(self.inbox.glob("bashtat-inbox-*")))
        self.assertEqual((self.inbox / "tatar.tsv").read_text(encoding="utf-8"), HEAD)

    def test_dry_run_changes_nothing(self):
        (self.inbox / "turkish.tsv").write_text(HEAD + "martı\tseagull\t\t\t\t\tferry\n", encoding="utf-8")
        self.assertEqual(len(I.run(dry=True)["turkish"]["added"]), 1)
        self.assertFalse((self.data / "turkish" / "my_words.json").exists())
        self.assertIn("martı", (self.inbox / "turkish.tsv").read_text(encoding="utf-8"))


class ServeInboxTest(unittest.TestCase):
    def test_save_inbox_appends_a_clean_row(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            out = serve.save_inbox({"rows": [{"palace": "tatar", "word": "чәк-чәк", "english": "honey\tsweet",
                                               "source": "Tubatay\nmenu"}]}, root)
            self.assertEqual(out, {"saved": 1})
            lines = (root / "inbox" / "tatar.tsv").read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines[0], "\t".join(I.COLS))
            self.assertEqual(lines[1].split("\t"), ["чәк-чәк", "honey sweet", "", "", "", "", "Tubatay menu"])
            with self.assertRaises(ValueError):
                serve.save_inbox({"rows": [{"palace": "../x", "word": "a", "english": "b"}]}, root)
            with self.assertRaises(ValueError):
                serve.save_inbox({"rows": [{"palace": "tatar", "word": "a"}]}, root)


class RepoInboxTest(unittest.TestCase):
    def test_repo_inbox_is_well_formed(self):
        self.assertEqual(I.check(), [])


if __name__ == "__main__":
    unittest.main()
