"""Turkish Mind (third palace): word list -> app data, Tatar twins, pook rooms."""
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_turkish_mind as tm  # noqa: E402
import build_twins as bt  # noqa: E402

DATA = ROOT / "app" / "data" / "turkish"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


class TurkishMind(unittest.TestCase):
    def test_data_matches_word_list(self):
        files = tm.build()
        for name, text in files.items():
            self.assertEqual((DATA / name).read_text(encoding="utf-8"), text, name)
        self.assertEqual(tm.build(), files)          # same input, same output

    def test_shape_like_the_other_palaces(self):
        words, loci = load("words.json"), load("loci.json")
        self.assertGreaterEqual(len(words), 400)
        self.assertEqual(list(loci), ["Istanbul", "Kocaeli", "Duzce", "Bursa", "Troy", "Izmir", "Konya", "Ankara",
                                      "Batman", "Agri", "Trabzon", "Kazan", "Sinop"])
        self.assertEqual(words[-1]["bashkir"], "gül")            # the walk ends on rose, in Sinop
        self.assertEqual(words[-1]["memory_palace"]["locus"], "Sinop")
        tatar = json.loads((ROOT / "app" / "data" / "tatar" / "words.json").read_text(encoding="utf-8"))[0]
        self.assertTrue(set(tatar) <= set(words[0]))  # every field Tatar Mind has, Turkish Mind has too
        on_stations = [w for l in loci.values() for s in l["stations"] for w in s["words"]]
        self.assertEqual(sorted(on_stations), sorted(w["bashkir"] for w in words))
        numbers = [s["number"] for l in loci.values() for s in l["stations"]]
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)))

    def test_peace_word_and_its_tatar_twin(self):
        by = {w["bashkir"]: w for w in load("words.json")}
        self.assertEqual(by["barış"]["tatar_twin"], "тынычлык")
        self.assertEqual(by["kaç"]["tatar_twin"], "ничә")     # hand twin beats Apertium's wrong guess (кач)
        self.assertEqual(by["iki"]["twin_source"], "apertium")

    def test_unknown_twin_fails_loudly(self):
        row = {"turkish": "deneme", "pos": "noun", "twin": "ябырмыш", "line": 9}
        with self.assertRaises(SystemExit):
            tm.twin_for(row, {"су"}, {})
        self.assertEqual(tm.twin_for({**row, "twin": "-"}, set(), {"deneme": ["x"]}), ("", ""))

    def test_duplicate_word_fails(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "words.tsv"
            p.write_text("Istanbul 1\tsu\twater\tnoun\nBursa 2\tsu\twater\tnoun\n", encoding="utf-8")
            with self.assertRaises(AssertionError):
                tm.read_tsv(p)

    def test_station_must_name_a_locus(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "words.tsv"
            p.write_text("3\tsu\twater\tnoun\n", encoding="utf-8")
            with self.assertRaises(AssertionError):
                tm.read_tsv(p)

    def test_apertium_twins_file(self):
        d = json.loads(bt.OUT_TUR.read_text(encoding="utf-8"))
        self.assertEqual(d["source"]["licence"], "GPL-3.0")
        self.assertGreater(len(d["pairs"]), 3000)
        dix = '<e><p><l>su<s n="n"/></l><r>су<s n="n"/></r></p></e><e><p><l>Ankara<s n="np"/></l><r>Анкара<s n="np"/></r></p></e>'
        self.assertEqual(bt.pairs_tur(dix), [["su", "су", "n"]])

    def test_pook(self):
        d = load("pook.json")
        loci = set(load("loci.json"))
        self.assertGreaterEqual(len(d["pook"]), 23)
        self.assertEqual([x["id"] for x in d["pook"] if x.get("special")], ["sinop_harbour"])
        for x in d["pook"]:
            self.assertIn(x["locus"], loci, x["id"])
            self.assertEqual([r["room"] for r in x["rooms"]], ["Kartal gözü", "Giriş", "Yol", "Merkez", "Yakından", "Dinle", "Manzara"], x["id"])
            self.assertTrue(x["sources"] and x["facts"], x["id"])
            if len(x["sources"]) < 2 or x.get("lat") is None:
                self.assertIn("unsure", x, x["id"]) if len(x["sources"]) < 2 else None
            for r in x["rooms"]:
                if r["zoom"] == "eagle":  # the Eagle's eye names the place: "Bu — <name>."
                    self.assertTrue(r["sentence"].startswith("Bu — "))
                else:
                    self.assertTrue(r["sentence"].startswith("Burada ") and r["sentence"].endswith(" var."))
            self.assertIn("barış", x["rooms"][-1]["words"], x["id"])  # every Lookout ends on peace
        # places with a history of conquest end on a peace word
        for pid in ("istanbul_historic", "bursa_cumalikizik", "kazan_bridge", "troy", "sinop_harbour", "agri_dagi"):
            last = [x for x in d["pook"] if x["id"] == pid][0]["rooms"][-1]["word"]
            self.assertEqual(last, "barış", pid)


class Songs(unittest.TestCase):
    def test_songs_have_sources_and_no_lyrics(self):
        d = load("songs.json")
        loci = set(load("loci.json"))
        self.assertTrue(d["songs"])
        for s in d["songs"]:
            self.assertTrue(s["sources"] and s["summary"] and s["singer"], s["id"])
            self.assertTrue(s["locus"] == "" or s["locus"] in loci, s["id"])
            self.assertNotIn("lyrics", s)                      # titles and our own summary only
            self.assertLess(len(s["summary"]), 200, s["id"])
            if len(s["sources"]) < 2:
                self.assertIn("unsure", s, s["id"])
            words = {w["bashkir"] for w in load("words.json")}
            self.assertEqual([w for w in s["words"] if w not in words], [], s["id"])  # palace words only


if __name__ == "__main__":
    unittest.main()
