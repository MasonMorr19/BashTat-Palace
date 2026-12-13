"""Smoke test: every room of the BashTat app opens, in both palaces, without an error.

Needs the packages in requirements.txt (streamlit and friends). The laptop and
Streamlit Cloud run this same app, so passing here covers both.
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent

try:
    from streamlit.testing.v1 import AppTest
except ImportError:  # pragma: no cover
    AppTest = None


@unittest.skipIf(AppTest is None, "streamlit not installed (pip install -r requirements.txt)")
class EveryRoom(unittest.TestCase):
    def open(self):
        at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=120)
        return at.run()

    def rooms(self, at):
        nav = [r for r in at.radio if r.label == "Navigate"][0]
        return nav, list(nav.options)

    def walk(self, palace):
        at = self.open()
        at.radio(key="palace_choice").set_value(palace).run()
        self.assertEqual(at.exception, [], f"{palace}: app start")
        _, rooms = self.rooms(at)
        for room in rooms:
            nav, _ = self.rooms(at)
            nav.set_value(room).run()
            self.assertEqual([e.message for e in at.exception], [], f"{palace} / {room}")
        return rooms

    def test_bashkort_mind(self):
        rooms = self.walk("bashkir")
        self.assertTrue(any("Golden Light" in r for r in rooms))
        self.assertFalse(any("Verb Lab" in r for r in rooms))

    def test_tatar_mind(self):
        rooms = self.walk("tatar")
        self.assertTrue(any("Verb Lab" in r for r in rooms))
        self.assertFalse(any("Golden Light" in r for r in rooms))

    def test_tatar_mind_tv_and_playlist(self):
        at = self.open()
        at.radio(key="palace_choice").set_value("tatar").run()
        nav, rooms = self.rooms(at)
        nav.set_value([r for r in rooms if "Tatar Mind TV" in r][0]).run()
        self.assertEqual(at.exception, [])
        at.radio(key="palace_choice").set_value("bashkir").run()
        nav, rooms = self.rooms(at)
        nav.set_value([r for r in rooms if "Bashkort Mind Media" in r][0]).run()
        self.assertEqual(at.exception, [])

    def test_world_tv_in_both_palaces(self):
        at = self.open()
        for palace in ("bashkir", "tatar"):
            at.radio(key="palace_choice").set_value(palace).run()
            nav, rooms = self.rooms(at)
            nav.set_value([r for r in rooms if "World TV" in r][0]).run()
            self.assertEqual(at.exception, [], palace)
            self.assertTrue(any("Cyprus" in e.label for e in at.expander), palace)

    def test_palace_titles(self):
        at = self.open()
        self.assertIn("Bashkortostan", at.title[0].value)
        at.radio(key="palace_choice").set_value("tatar").run()
        self.assertIn("Kazan", at.title[0].value)


if __name__ == "__main__":
    unittest.main()
