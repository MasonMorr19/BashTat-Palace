import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import build_explorer as bx  # noqa: E402



def data():
    text = (ROOT / "explorer" / "data.js").read_text(encoding="utf-8")
    return json.loads(text.split("=", 1)[1].rstrip(";\n"))


class Beats(unittest.TestCase):
    CASES = {
        "рәхмәт": "рәх-мәт",
        "Башҡортостан": "Баш-ҡор-тос-тан",
        "сагыну": "са-гы-ну",
        "мәхәббәт": "мә-хәб-бәт",
        # counterexamples to the plain rule: у/ү after a vowel is the glide w
        "һаумыһығыҙ": "һау-мы-һы-ғыҙ",
        "ауыл": "а-уыл",
        "тыңлау": "тың-лау",
        "тау": "тау",
        # punctuation and hyphens
        "Исәнме(сез)!": "И-сән-ме(сез)!",
        "Урал-батыр": "У-рал ба-тыр",
    }

    def test_cases(self):
        for word, want in self.CASES.items():
            self.assertEqual(bx.beats(word), want, word)

    def test_beats_keep_every_letter(self):
        for p in data()["palaces"]:
            for w in p["wings"]:
                for s in w["stations"]:
                    for x in s["words"]:
                        self.assertEqual(x["beats"].replace("-", "").replace(" ", ""),
                                         bx.norm(x["w"]).replace("-", "").replace(" ", ""), x["w"])


class Explorer(unittest.TestCase):
    def test_data_is_up_to_date(self):
        self.assertEqual((ROOT / "explorer" / "data.js").read_text(encoding="utf-8"), bx.build())

    def test_every_clip_exists(self):
        for p in data()["palaces"]:
            for w in p["wings"]:
                for s in w["stations"]:
                    for x in s["words"] + s.get("more", []):
                        if x["clip"]:
                            self.assertTrue((ROOT / p["clipBase"] / f'{x["clip"]}.mp3').is_file(), x["w"])

    def test_web_file_is_the_same_page(self):
        """Parity: web/bashtat.html (and the app's download) is index.html with the same three files inside."""
        html = (ROOT / "web" / "bashtat.html").read_text(encoding="utf-8")
        self.assertEqual(html, bx.inline_page(hosted=False))
        self.assertIn('window.BASHTAT_CLIPROOT = "";', html)
        self.assertNotIn("BASHTAT_HOSTED", html.split("window.BASHTAT =")[0])
        for name in ("style.css", "data.js", "app.js"):
            body = (ROOT / "explorer" / name).read_text(encoding="utf-8")
            self.assertIn(body, html, name)
            self.assertNotIn(f'"{name}"', html, name)
        page = (ROOT / "explorer" / "index.html").read_text(encoding="utf-8")
        for line in page.splitlines():
            if "style.css" in line or ".js" in line:
                continue
            self.assertIn(line, html)

    def test_study_zip_has_page_and_every_clip(self):
        import io
        import zipfile
        z = zipfile.ZipFile(io.BytesIO(bx.study_zip()))
        names = set(z.namelist())
        self.assertIn("BashTat/bashtat.html", names)
        for p in data()["palaces"]:
            for w in p["wings"]:
                for s in w["stations"]:
                    for x in s["words"]:
                        if x["clip"]:
                            self.assertIn(f'BashTat/{p["clipBase"]}{x["clip"]}.mp3', names, x["w"])

    def test_verblab_and_tv_in_page_data(self):
        d = data()
        self.assertGreaterEqual(len(d["verblab"]["verbs"]), 80)
        self.assertTrue(d["tv"]["bashkir"] and d["tv"]["world"])
        self.assertEqual(set(d["tv"]["world"][0]), set(bx.TV_KEEP))

    def test_both_palaces_present(self):
        ids = [p["id"] for p in data()["palaces"]]
        self.assertEqual(ids, ["bashkir", "tatar"])


if __name__ == "__main__":
    unittest.main()
