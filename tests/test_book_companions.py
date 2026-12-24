"""Bashkir, Tatar and Turkish partners for the Russian book words (palaces/russian/book_companions.tsv)."""
import csv
import json
import pathlib
import unittest

RUSSIAN = pathlib.Path(__file__).resolve().parent.parent / "palaces" / "russian"


class BookCompanions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(RUSSIAN / "book_companions.tsv", encoding="utf-8", newline="") as f:
            cls.rows = list(csv.DictReader(f, delimiter="\t"))

    def test_each_word_once_and_every_partner_names_its_source(self):
        self.assertEqual(len(self.rows), len({r["russian"] for r in self.rows}))
        for r in self.rows:
            for lang in ("bashkir", "tatar", "turkish"):
                self.assertEqual(bool(r[lang]), bool(r[lang + "_src"]), (r["russian"], lang))

    def test_partners_are_in_the_right_language_column(self):
        for r in self.rows:
            self.assertFalse(set(r["tatar"]) & set("ҙҫҡғ"), r["russian"])
            self.assertFalse(set(r["bashkir"]) & set("җ"), r["russian"])
            self.assertFalse(any("а" <= c <= "я" for c in r["turkish"]), r["russian"])

    def test_words_match_the_book_stations(self):
        master = RUSSIAN / "books.json"
        if not master.is_file():
            self.skipTest("books.json arrives with the Russian Mind branch")
        books = {w["ru"] for x in json.loads(master.read_text(encoding="utf-8"))["loci"]
                 for s in x["stations"] for r in s["rooms"] for w in r["words"]}
        self.assertEqual({r["russian"] for r in self.rows}, books)

    def test_book_cards_carry_their_partners_and_recordings(self):
        import sys
        sys.path.insert(0, str(RUSSIAN.parent.parent / "tools"))
        import build_explorer as bx
        text = (RUSSIAN.parent.parent / "explorer" / "data.js").read_text(encoding="utf-8")
        data = json.loads(text.split("=", 1)[1].rstrip(";\n"))
        cards = {x["w"]: x["peers"] for p in data["palaces"] if p["id"] == "russian" for w in p["wings"]
                 for s in w["stations"] for x in s["words"] if "peers" in x}
        for r in self.rows:
            want = [r[o] for o in ("bashkir", "tatar", "turkish") if r[o]]
            self.assertEqual([q[1] for q in cards[r["russian"]]], want)
            for lang, term, clip, _ in cards[r["russian"]]:
                self.assertEqual(clip, bx.clip_key(term), (lang, term))


if __name__ == "__main__":
    unittest.main()
