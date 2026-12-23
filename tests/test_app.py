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
        self.assertFalse(any("Verb Lab" in r or "Şiir ve Şarkı" in r for r in rooms))

    def test_tatar_mind(self):
        rooms = self.walk("tatar")
        self.assertTrue(any("Verb Lab" in r for r in rooms))
        self.assertFalse(any("Golden Light" in r for r in rooms))

    def test_turkish_mind(self):
        rooms = self.walk("turkish")
        self.assertTrue(any("TürkNet" in r for r in rooms))
        self.assertFalse(any("Verb Lab" in r or "Golden Light" in r or "Сәлам" in r for r in rooms))
        self.assertTrue(any("Şiir ve Şarkı" in r for r in rooms) and any("Perches" in r for r in rooms))
        self.assertTrue(any("Verb Sheet" in r for r in rooms))

    def test_rooms_shared_with_the_browser_app(self):
        """Streamlit has the same rooms as BashTat.bat: these five show the browser room itself."""
        for palace, names in (("tatar", ("Words in context", "Tatar Grammar", "Peace Gate", "Add word", "Text hunt")),
                              ("bashkir", ("Words in context", "Peace Gate", "Add word", "Text hunt")),
                              ("russian", ("Words in context", "Peace Gate", "Russian Grammar", "Example Sentences"))):
            at = self.open()
            at.radio(key="palace_choice").set_value(palace).run()
            _, rooms = self.rooms(at)
            for name in names:
                self.assertTrue(any(name in r for r in rooms), f"{palace}: {name}")
            self.assertFalse(any("Zır" in r for r in rooms), "Zır lives only in BashTat.bat on the PC")

    def test_russian_mind(self):
        rooms = self.walk("russian")
        for name in ("Perches", "Audio Dictionary", "Review"):
            self.assertTrue(any(name in room for room in rooms))
        self.assertFalse(any("Verb Lab" in room for room in rooms))

    def test_selam_course_room(self):
        at = self.open()
        at.radio(key="palace_choice").set_value("tatar").run()
        nav, rooms = self.rooms(at)
        nav.set_value([r for r in rooms if "Сәлам course" in r][0]).run()
        self.assertEqual(at.exception, [])
        for m in range(len(at.selectbox(key="selam_module").options)):
            at.selectbox(key="selam_module").set_value(m).run()
            mid = ["m1", "m2"][m]
            for i in range(len(at.selectbox(key=f"selam_lesson_{mid}").options)):
                at.selectbox(key=f"selam_lesson_{mid}").set_value(i).run()
                self.assertEqual([e.message for e in at.exception], [], f"{mid} lesson {i}")
        # answer one situation question: the score moves
        at.button(key=[b.key for b in at.button if b.key and b.key.startswith("selam_sit_m2_opt_")][0]).click().run()
        self.assertEqual(at.exception, [])
        self.assertTrue(any("of 1 right" in c.value for c in at.caption))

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
        for palace in ("bashkir", "tatar", "turkish"):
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
        at.radio(key="palace_choice").set_value("turkish").run()
        self.assertIn("İstanbul", at.title[0].value)


if __name__ == "__main__":
    unittest.main()
