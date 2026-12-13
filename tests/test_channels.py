import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_channels as bc  # noqa: E402

KEYS = {"name", "kind", "description", "site", "stream", "logo", "source", "status"}


def cards(palace):
    return json.loads((ROOT / "app" / "data" / palace / "channels.json").read_text(encoding="utf-8"))


class Channels(unittest.TestCase):
    def test_every_card_is_complete_and_sourced(self):
        for palace in ("bashkir", "tatar"):
            self.assertTrue(cards(palace), palace)
            for c in cards(palace):
                self.assertEqual(set(c), KEYS, c.get("name"))
                self.assertTrue(c["source"], c["name"])
                for k in ("site", "stream"):
                    self.assertTrue(c[k] == "" or c[k].startswith("https://"), f'{c["name"]} {k}')

    def test_world_cards_match_playlists(self):
        self.assertEqual(bc.main(["--check"]), 0)

    def test_world_cards(self):
        world = cards("world")
        self.assertGreaterEqual(len(world), 80)
        for c in world:
            self.assertEqual(set(c), KEYS | {"group", "lang"}, c["name"])
            self.assertTrue(c["group"] and c["lang"], c["name"])
            self.assertTrue(c["stream"] or c["site"], c["name"])
            if c["stream"].startswith("http://"):
                self.assertIn("plain http", c["status"], c["name"])  # never hidden
        by = {c["name"]: c for c in world}
        self.assertEqual(by["BRT 1"]["lang"], "tr")       # Turkish Cyprus, not Greek
        self.assertEqual(by["RIK HD"]["lang"], "el")
        self.assertEqual(by["Euronews România Ⓨ"]["kind"], "web page")
        self.assertIn("geo-blocked", by["TVR 1 Ⓖ"]["status"])
        self.assertIn("guessed", by["Смотрим live 01 ?"]["status"])

    def test_m3u_parse_counterexample(self):
        # A comma inside the attributes must not cut the name.
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "x.m3u"
            p.write_text('#EXTM3U\n#EXTINF:-1 tvg-name="A, B" group-title="Egypt",A, B\nhttps://e.example/a.m3u8\n',
                         encoding="utf-8")
            c = bc.parse(p)
        self.assertEqual(c[0]["name"], "A, B")


if __name__ == "__main__":
    unittest.main()
