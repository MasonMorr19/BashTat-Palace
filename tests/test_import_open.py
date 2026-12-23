"""tools/import_open.py on a tiny fixture: sources, licences, filters, idempotence."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import import_open as io  # noqa: E402

FIX = ROOT / "tests" / "fixtures" / "open_data"


def load(files, palace, name):
    return json.loads(files[io.DATA / palace / name])


class ImportOpen(unittest.TestCase):
    def setUp(self):
        self.files = io.build(FIX)

    def test_bashkir_lexicon_from_smol(self):
        lex = load(self.files, "bashkir", "lexicon.json")
        words = [(e["w"], e["en"]) for e in lex["entries"]]
        self.assertIn(("рәхмәт", "thank you"), words)
        self.assertEqual(words.count(("рәхмәт", "thank you")), 1)      # duplicates dropped
        self.assertNotIn("Wi-Fi", [w for w, _ in words])                # Latin-only rows dropped
        self.assertEqual(lex["sources"]["smol"]["licence"], "CC BY 4.0")

    def test_tatar_lexicon_from_wiktionary_only_tatar(self):
        lex = load(self.files, "tatar", "lexicon.json")
        self.assertEqual([(e["w"], e["en"]) for e in lex["entries"]], [("алма", "apple"), ("бару", "to go; to walk")])
        self.assertIn("CC BY-SA", lex["sources"]["wiktionary"]["licence"])

    def test_russian_headwords_with_stress_gender_and_aspect(self):
        lex = load(self.files, "russian", "lexicon.json")["entries"]
        self.assertEqual([(e["w"], e["pos"]) for e in lex],
                         [("знать", "verb · зна́ть · impf ⇄ узна́ть"), ("рука", "noun · рука́ · f · gen. руки́")])
        ex = load(self.files, "russian", "examples.json")["sentences"]
        self.assertEqual([x["t"] for x in ex], ["Дай мне ру́ку, пожа́луйста."])   # book quotations left out

    def test_tatoeba_examples_need_english_and_no_latin(self):
        ex = load(self.files, "tatar", "examples.json")["sentences"]
        self.assertEqual([x["t"] for x in ex if x["src"] == "tatoeba"], ["Мин өйдә.", "Рәхмәт!"])
        self.assertEqual(ex[0]["url"], "https://tatoeba.org/sentences/show/10")
        self.assertFalse([x for x in load(self.files, "bashkir", "examples.json")["sentences"] if x["src"] == "tatoeba"])  # no bak file

    def test_flores_twins_in_both_palaces(self):
        ba = [x for x in load(self.files, "bashkir", "examples.json")["sentences"] if x["src"] == "flores"]
        tt = [x for x in load(self.files, "tatar", "examples.json")["sentences"] if x["src"] == "flores"]
        self.assertEqual(ba[0], {"t": "Бөгөн һауа матур.", "en": "The weather is nice today.", "src": "flores",
                                 "id": "dev-0", "twin": "Бүген һава матур.", "url": ""})
        self.assertEqual(tt[1]["twin"], "Был китап ҙур.")

    def test_peace_first_filter(self):
        for grim in ("Two soldiers were killed.", "A bomb exploded.", "the war ended", "They were executed."):
            self.assertFalse(io.calm(grim), grim)
        for ok in ("The weather is nice today.", "an executive said", "the stable door",
                   "explorers found a cave", "a warm wardrobe"):
            self.assertTrue(io.calm(ok), ok)

    def test_same_input_same_output(self):
        self.assertEqual(self.files, io.build(FIX))


class RepoOpenData(unittest.TestCase):
    def test_flores_sentences_in_repo_are_calm(self):
        for palace in io.PALACES:
            f = io.DATA / palace / "examples.json"
            if f.is_file():
                rows = json.loads(f.read_text(encoding="utf-8"))["sentences"]
                self.assertEqual([x["en"] for x in rows if x["src"] == "flores" and not io.calm(x["en"])], [])

    def test_files_in_repo_credit_every_source(self):
        for palace in io.PALACES:
            for name, key in (("lexicon.json", "entries"), ("examples.json", "sentences")):
                f = io.DATA / palace / name
                if not f.is_file():
                    continue
                d = json.loads(f.read_text(encoding="utf-8"))
                used = {r["src"] for r in d[key]}
                self.assertLessEqual(used, set(d["sources"]), f)
                for s in d["sources"].values():
                    self.assertTrue(s["licence"] and s["url"], f)


if __name__ == "__main__":
    unittest.main()
