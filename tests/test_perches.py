"""Perches: six zoom rooms, words with glosses, sentences with sources, peace at the Lookout."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_perches  # noqa: E402


class PerchTest(unittest.TestCase):
    def places(self, palace):
        return json.loads((ROOT / "app/data" / palace / "pook.json").read_text(encoding="utf-8"))["pook"]

    def test_up_to_date(self):
        for p in build_perches.PALACES:
            path, text = build_perches.build(p)
            self.assertEqual(path.read_text(encoding="utf-8"), text, p)

    def test_new_perches_have_six_rooms(self):
        want = {"bashkir": ["ufa_arena", "ufa_bsu"], "tatar": ["kazan_tubatay"]}
        for p, ids in want.items():
            for x in self.places(p):
                if x["id"] in ids:
                    self.assertEqual([r["zoom"] for r in x["rooms"]], build_perches.ZOOM, x["id"])
                    self.assertEqual(x["rooms"][-1]["words"][-1], build_perches.PEACE[p])
                    for r in x["rooms"]:
                        self.assertGreaterEqual(len(r["words"]), 3)
                        self.assertTrue(all(w["en"] for w in r["words_en"]))
                        self.assertTrue(r["imago"] and r["statue"] and r["action"], r["zoom"])
                        for s in r["sentences"][1:]:
                            self.assertTrue(s["src"])
                    self.assertGreaterEqual(len(x["sources"]), 2)

    def test_short_words_are_not_prefixes(self):
        ex = [{"t": "Моңа сугыгыз.", "en": "Hit this.", "src": "tatoeba"}, {"t": "Су ага.", "en": "Water flows.", "src": "tatoeba"}]
        self.assertEqual(build_perches.real(ex, ["су"], set())["t"], "Су ага.")

    def test_no_rose_in_public_repo(self):
        for p in build_perches.PALACES:
            self.assertNotIn("Rose", (ROOT / "app/data" / p / "pook.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
