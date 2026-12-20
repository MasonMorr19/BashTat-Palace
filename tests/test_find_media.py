"""tools/find_media.py: language flags and filters, with the network stubbed out."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import find_media as fm  # noqa: E402


class TestFindMedia(unittest.TestCase):
    def test_letters(self):
        self.assertEqual(fm.guess_lang("Татар радиосы", "җыр"), "tatar")
        self.assertEqual(fm.guess_lang("Башҡорт радиоһы"), "bashkir")
        self.assertEqual(fm.guess_lang("Türkçe öğren"), "turkish")
        self.assertEqual(fm.guess_lang("Radio Rossii"), "")

    def test_radio_keeps_language_and_native_names(self):
        rows = [{"name": "Татар радиосы", "url": "http://a", "language": "tatar,russian", "lastcheckok": 1, "votes": 9},
                {"name": "Radio X", "url": "http://b", "language": "russian", "votes": 50},
                {"name": "Тәртип FM", "url": "http://c", "language": "", "votes": 1}]
        old = fm.get_json
        fm.get_json = lambda path: rows
        try:
            got = fm.radio("tatar", fm.LANGS["tatar"])
        finally:
            fm.get_json = old
        self.assertEqual([r["url"] for r in got], ["http://a", "http://c"])
        self.assertEqual(got[1]["flag"], "native-letters")

    def test_podcast_filter(self):
        p = {"ok": True, "flag": "native-letters", "lang": "tatar", "term": "татар"}
        self.assertTrue(fm.keep_podcast(p))
        self.assertFalse(fm.keep_podcast({**p, "flag": "other-language"}))
        self.assertFalse(fm.keep_podcast({**p, "flag": "", "term": "tatar"}))
        self.assertTrue(fm.keep_podcast({**p, "flag": "", "lang": "turkish", "term": "masal"}))

    def test_rss_parse(self):
        feed = b"""<rss><channel><title>T</title><description>&lt;p&gt;\xd0\xa2\xd0\xb0\xd1\x82\xd0\xb0\xd1\x80 \xd1\x82\xd0\xb5\xd0\xbb\xd0\xb5 \xd2\xbb\xd3\x99\xd0\xbc&lt;/p&gt;</description>
<item><title>1</title><pubDate>Mon, 01 Dec 2026</pubDate><enclosure url="http://e/1.mp3" type="audio/mpeg"/></item>
</channel></rss>"""
        old = fm.get
        fm.get = lambda url, timeout=20: feed
        try:
            p = fm.check_podcast({"title": "Ikenche", "feed": "x", "lang": "tatar"})
        finally:
            fm.get = old
        self.assertTrue(p["ok"])
        self.assertEqual(p["episodes"][0]["url"], "http://e/1.mp3")
        self.assertEqual(p["flag"], "native-letters")


if __name__ == "__main__":
    unittest.main()
