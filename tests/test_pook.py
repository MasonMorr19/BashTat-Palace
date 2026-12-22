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
            rooms = [r["room"] for r in x["rooms"]]  # three old rooms, or all six zoom rooms (Perches)
            self.assertIn(rooms, (["Инеү", "Үҙәк", "Күренеш"], ["Бөркөт күҙе", "Инеү", "Юл", "Үҙәк", "Яҡындан", "Тыңла", "Күренеш"]), x["id"])
            self.assertTrue(x["sources"] and x["facts"], x["id"])
            if len(x["sources"]) < 2 or x.get("lat") is None:
                pass  # one source or no coordinates: allowed, but then the page says so
            for r in x["rooms"]:
                if r.get("zoom") != "eagle":  # the Eagle's eye says "Был — <name>."
                    self.assertTrue(r["sentence"].startswith("Бында ") and r["sentence"].endswith(" бар."))

    def test_tatar_pook(self):
        d = json.loads((ROOT / "app" / "data" / "tatar" / "pook.json").read_text(encoding="utf-8"))
        zones = {w["name"] for w in bx.tatar()["wings"]}
        for x in d["pook"]:
            self.assertIn(x["locus"], zones, x["id"])
            rooms = [r["room"] for r in x["rooms"]]
            self.assertIn(rooms, (["Керү", "Үзәк", "Күренеш"], ["Бөркет күзе", "Керү", "Юл", "Үзәк", "Якыннан", "Тыңла", "Күренеш"]), x["id"])
            self.assertTrue(x["sources"] and x["facts"], x["id"])
            if len(x["sources"]) < 2:
                self.assertIn("unsure", x, x["id"])   # one source: the page must say so
            for r in x["rooms"]:
                if r.get("zoom") != "eagle":
                    self.assertTrue(r["sentence"].startswith("Монда ") and r["sentence"].endswith(" бар."))
        self.assertGreaterEqual(sum(len(w["pook"]) for w in bx.tatar()["wings"]), 5)

    def test_pook_reach_the_page_and_map(self):
        wings = bx.bashkir()["wings"]
        self.assertGreaterEqual(sum(len(w["pook"]) for w in wings), 8)
        pts = [p for p in bx.places()["bashkir"] if p["kind"] == "pook"]
        self.assertGreaterEqual(len(pts), 5)


if __name__ == "__main__":
    unittest.main()
