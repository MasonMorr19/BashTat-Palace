import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_tatar_mind as tm  # noqa: E402

DATA = ROOT / "app" / "data" / "tatar"


class TatarMind(unittest.TestCase):
    def test_up_to_date(self):
        for name, obj in tm.build().items():
            self.assertEqual((DATA / name).read_text(encoding="utf-8"), tm.dump(obj), name)

    def test_walk_order_is_kept(self):
        db = json.loads(tm.SRC.read_text(encoding="utf-8"))
        zones = []
        for s in db["palace"]["stations"]:
            if s["zone"] not in zones:
                zones.append(s["zone"])
        loci = json.loads((DATA / "loci.json").read_text(encoding="utf-8"))
        self.assertEqual([l["display_name"] for l in loci.values()], zones)

    def test_every_station_word_is_a_card(self):
        words = {w["bashkir"] for w in json.loads((DATA / "words.json").read_text(encoding="utf-8"))}
        loci = json.loads((DATA / "loci.json").read_text(encoding="utf-8"))
        missing = [w for l in loci.values() for s in l["stations"] for w in s["words"] if w not in words]
        self.assertEqual(missing, [])

    def test_all_cards_have_a_home_on_the_walk(self):
        data = tm.build()
        stops = {(wing, stop["number"]): stop["words"] for wing, loc in data["loci.json"].items()
                 for stop in loc["stations"]}
        for w in data["words.json"]:
            mp = w["memory_palace"]
            self.assertIn(w["bashkir"], stops.get((mp["locus"], mp["station"]), []))


if __name__ == "__main__":
    unittest.main()
