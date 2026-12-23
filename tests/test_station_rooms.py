import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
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


if __name__ == "__main__":
    unittest.main()
