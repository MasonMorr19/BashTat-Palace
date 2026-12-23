"""The Russian Mind's own loci (tools/build_russian_loci.py, master palaces/russian/books.json)."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_explorer as bx  # noqa: E402
import build_russian_loci as rl  # noqa: E402
import import_open as io  # noqa: E402


class RussianLoci(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = rl.build()

    def test_repo_is_up_to_date(self):
        for name, d in self.files.items():
            self.assertEqual(json.loads((rl.DATA / name).read_text(encoding="utf-8")), d, name)

    def test_no_word_is_taught_twice_and_every_word_has_its_stress(self):
        words = self.files["words.json"]
        self.assertEqual(len(words), len({w["bashkir"] for w in words}))
        for w in words:
            self.assertEqual(rl.bare(w["ipa"]), w["bashkir"])
            for part in w["ipa"].split():
                self.assertTrue(rl.STRESS in part or "ё" in part or len(rl.VOWELS.findall(part)) < 2, w["ipa"])

    def test_a_word_with_two_stresses_must_be_chosen_by_hand(self):
        self.assertEqual(len(rl.stresses()["пропасть"]), 2)
        self.assertEqual([w["ipa"] for w in self.files["words.json"] if w["bashkir"] == "пропасть"], ["про́пасть"])

    def test_every_station_reaches_the_browser_app(self):
        palace = bx.loci_palace("russian", "", "", "app/data/russian/", bx.CLIP_INDEX["russian"])
        stations = [s for w in palace["wings"] for s in w["stations"]]
        self.assertEqual(len(stations), len(self.files["station_rooms.json"]["rooms"]))
        for s in stations:
            self.assertEqual(len(s["words"]), 14, s["id"])
            self.assertTrue(all(x["clip"] and x["en"] for x in s["words"]), s["id"])
            self.assertTrue(s["story"]["clip"], s["id"])

    def test_everyday_sentences_are_calm(self):
        ex = json.loads((rl.DATA / "examples.json").read_text(encoding="utf-8"))["sentences"]
        mine = [x for x in ex if x["src"] == "tatoeba"]
        self.assertGreater(len(mine), 5000)
        self.assertEqual([x["en"] for x in mine if not io.calm(x["en"]) or io.RU_GRIM.search(x["en"])], [])
        self.assertTrue(all(x["url"] for x in mine))


if __name__ == "__main__":
    unittest.main()
