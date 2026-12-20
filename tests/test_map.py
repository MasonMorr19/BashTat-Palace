"""The offline map: outlines load, every place sits inside its own republic, and the pages
need no web tiles (Diwa-style offline map, works behind a VPN)."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_explorer  # noqa: E402

GEO_JS = (ROOT / "explorer" / "map" / "volga-map.js").read_text(encoding="utf-8")
GEO = json.loads(GEO_JS.split("window.BASHTAT_GEO = ", 1)[1].strip().rstrip(";"))


def in_ring(x, y, ring):
    hit = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def in_region(lon, lat, geom):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return any(in_ring(lon, lat, p[0]) and not any(in_ring(lon, lat, h) for h in p[1:]) for p in polys)


class MapTest(unittest.TestCase):
    def test_outlines(self):
        homes = {f["properties"]["home"] for f in GEO["regions"]}
        self.assertTrue({"bashkir", "tatar"} <= homes)
        self.assertGreaterEqual(len(GEO["regions"]), 10)
        self.assertIn("Volga", {r["properties"]["en"] for r in GEO["rivers"]})
        self.assertIn("Belaya", {r["properties"]["en"] for r in GEO["rivers"]})

    def test_places_inside_their_republic(self):
        """Counterexample hunt: a swapped lat/lon or a typo puts a town outside its republic."""
        home = {f["properties"]["home"]: f["geometry"] for f in GEO["regions"] if f["properties"]["home"]}
        places = build_explorer.places()
        self.assertGreaterEqual(len(places["tatar"]), 8)
        for pal, pts in places.items():
            for p in pts:
                if pal == "turkish":  # no Türkiye outline yet: a bounding box, or Tatarstan for the walk's Kazan locus
                    in_tr = 35.8 <= p["lat"] <= 42.2 and 25.6 <= p["lon"] <= 44.9
                    self.assertTrue(in_tr or in_region(p["lon"], p["lat"], home["tatar"]), f"{p['name']} is outside Türkiye and Tatarstan")
                    continue
                self.assertTrue(in_region(p["lon"], p["lat"], home[pal]), f"{p['name']} is outside {pal}")

    def test_no_web_tiles(self):
        for name, page in (("map_page", build_explorer.map_page("tatar")), ("bashtat.html", build_explorer.inline_page(False))):
            self.assertNotRegex(page, r"tile\.openstreetmap|\{s\}\.tile|basemaps\.cartocdn|api\.mapbox", name)
            self.assertIn("BASHTAT_GEO", page, name)
            self.assertIn("BashTatMap", page, name)
        self.assertIsNone(re.search(r"st\.map\(", (ROOT / "app" / "app.py").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
