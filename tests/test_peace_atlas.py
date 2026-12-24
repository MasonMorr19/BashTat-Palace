"""☮️ Peace atlas: every place's walks exist, every pin sits on the map, every language has a recorded peace word."""
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def data():
    s = (ROOT / "explorer" / "data.js").read_text(encoding="utf-8")
    return json.loads(s[s.index("{"):s.rindex(";")])


class PeaceAtlas(unittest.TestCase):
    def test_walks_and_pins(self):
        d = data()
        atlas = d["rooms"]["atlas"]
        s = (ROOT / "explorer" / "map" / "world-map.js").read_text(encoding="utf-8")
        world = json.loads(s[s.index("{"):s.rindex(";")])
        w, south, e, n = world["box"]
        wings = {(p["id"], wg["id"]): wg for p in d["palaces"] for wg in p["wings"]}
        for pl in atlas["places"]:
            self.assertTrue(w <= pl["lon"] <= e and south <= pl["lat"] <= n, pl["id"])
            self.assertTrue(pl["src"], pl["id"])
            for ref in pl["walks"]:
                if ref[0] == "*":  # the same real place in all four Minds
                    for p in d["palaces"]:
                        wg = wings[(p["id"], ref[1])]
                        self.assertTrue(any(st.get("nature") == ref[2] for st in wg["stations"]), (p["id"], ref))
                else:
                    self.assertIn((ref[0], ref[1]), wings, ref)
        crimea = [f for f in world["countries"] if f["properties"]["en"] == "Crimea"]
        self.assertEqual(len(crimea), 1)
        self.assertTrue(crimea[0]["properties"].get("disputed"))
        self.assertEqual(crimea[0]["properties"]["home"], "")  # inside neither country on the peace map
        ids = [pl["id"] for pl in atlas["places"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(atlas["peace"]), {p["id"] for p in d["palaces"]})
        self.assertTrue(all(x["clip"] for x in atlas["peace"].values()))
        fam = re.compile(atlas["family"], re.I)
        for word in ("peace", "friendship", "dove", "rose", "hope"):
            self.assertTrue(fam.search(word), word)
        for word in ("parliament", "society", "evening"):  # not peace words
            self.assertFalse(fam.search(word), word)

    def test_room_everywhere(self):
        js = (ROOT / "explorer" / "app.js").read_text(encoding="utf-8")
        self.assertIn('["atlas", "☮️ Peace atlas"]', js)
        self.assertIn('"peace","atlas"', js)  # the Russian Mind's room list
        self.assertIn('"☮️ Peace atlas": "atlas"', (ROOT / "app" / "app.py").read_text(encoding="utf-8"))
        self.assertIn('"map/world-map.js"', (ROOT / "tools" / "build_artifact.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
