import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_bashkir_mind as B  # noqa: E402
import station_rooms as S  # noqa: E402


class StationRooms(unittest.TestCase):
    def test_every_room_is_well_formed(self):
        self.assertEqual([x for p in S.PALACES for x in S.problems(p)], [])

    def test_every_station_has_seven_pictures_and_fourteen_words(self):
        for p in S.PALACES:
            rooms = S.load(p)
            self.assertEqual(set(rooms), set(S.stations(p)), p)
            for sid, rs in rooms.items():
                self.assertEqual(len({w for r in rs for w in r["words"]}), 14, sid)

    def test_new_bashkort_stations_refuse_unchecked_words(self):
        new = B.read(B.NEW)
        words, loci = B.build()
        self.assertLessEqual(set(new["loci"]), set(loci))
        placed = [w for item in new["loci"].values() for s in item["locus"]["stations"] for w in s["words"]]
        self.assertEqual(len(placed), len(set(placed)))
        self.assertEqual(set(placed), set(new["words"]))
        name = next(iter(new["loci"]))
        for bad in ("notaword", "ҡала"):  # not in the bank; already in the palace
            broken = copy.deepcopy(new)
            broken["loci"] = {name: broken["loci"][name]}
            broken["loci"][name]["locus"]["stations"][0]["words"][0] = bad
            old, B.read = B.read, lambda _p, b=broken: b
            try:
                with self.assertRaises(ValueError):
                    B.add_new_stations([], {}, {"ҡала"})
            finally:
                B.read = old


if __name__ == "__main__":
    unittest.main()
