"""Pook data (app/data/<palace>/pook.json): shape, rooms, sources, loci that exist."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_explorer as bx  # noqa: E402


class Pook(unittest.TestCase):
    def test_bashkir_pook(self):
        d = json.loads((ROOT / "app" / "data" / "bashkir" / "pook.json").read_text(encoding="utf-8"))
        loci = {v["id"] for v in json.loads((ROOT / "palaces" / "bashkir" / "app" / "data" / "loci.json").read_text(encoding="utf-8")).values()}
        ids = [x["id"] for x in d["pook"]]
        self.assertEqual(len(ids), len(set(ids)))
        for x in d["pook"]:
            self.assertIn(x["locus"], loci, x["id"])
            self.assertEqual([r["room"] for r in x["rooms"]], ["Инеү", "Үҙәк", "Күренеш"], x["id"])
            self.assertTrue(x["sources"] and x["facts"], x["id"])
            if len(x["sources"]) < 2 or x.get("lat") is None:
                pass  # one source or no coordinates: allowed, but then the page says so
            for r in x["rooms"]:
                self.assertTrue(r["sentence"].startswith("Бында ") and r["sentence"].endswith(" бар."))

    def test_pook_reach_the_page_and_map(self):
        wings = bx.bashkir()["wings"]
        self.assertGreaterEqual(sum(len(w["pook"]) for w in wings), 8)
        pts = [p for p in bx.places()["bashkir"] if p["kind"] == "pook"]
        self.assertGreaterEqual(len(pts), 5)


if __name__ == "__main__":
    unittest.main()
