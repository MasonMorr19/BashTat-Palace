import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEYS = {"name", "kind", "description", "site", "stream", "logo", "source", "status"}


class Channels(unittest.TestCase):
    def test_every_card_is_complete_and_sourced(self):
        for palace in ("bashkir", "tatar"):
            cards = json.loads((ROOT / "app" / "data" / palace / "channels.json").read_text(encoding="utf-8"))
            self.assertTrue(cards, palace)
            for c in cards:
                self.assertEqual(set(c), KEYS, c.get("name"))
                self.assertTrue(c["source"], c["name"])
                for k in ("site", "stream"):
                    self.assertTrue(c[k] == "" or c[k].startswith("https://"), f'{c["name"]} {k}')


if __name__ == "__main__":
    unittest.main()
