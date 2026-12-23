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
                        # Russian cards show the stressed spelling (пусты́рь) in place of beats
                        self.assertEqual(x["beats"].replace("\u0301", "").replace("-", "").replace(" ", ""),
                                         bx.norm(x["w"]).replace("-", "").replace(" ", ""), x["w"])


class Explorer(unittest.TestCase):
    def test_station_coverage(self):
        for p in data()["palaces"]:
            for wing in p["wings"]:
                self.assertTrue(wing["stations"], wing["id"])
                for s in wing["stations"]:
                    cards = s["words"]
                    self.assertTrue(cards, s["id"])
                    self.assertEqual(len({x["w"] for x in cards}), len(cards), s["id"])
                    for x in cards:
                        self.assertTrue(x["w"].strip() and x["en"].strip() and x["clip"], (s["id"], x["w"]))

    def test_bashkir_station_lists_are_preserved(self):
        import build_bashkir_mind as ba
        words, generated = ba.build()
        self.assertEqual(words, bx.read("app/data/bashkir/words.json"))
        self.assertEqual(generated, bx.read("app/data/bashkir/loci.json"))
        self.assertEqual(len({w["bashkir"] for w in words}), len(words))
        self.assertEqual(len({w["id"] for w in words}), len(words))
        loci = bx.read("palaces/bashkir/app/data/loci.json")
        listed = {s["id"]: s["words"] for loc in loci.values() for s in loc["stations"]}
        reviewed = ba.reviewed(bx.read("app/data/bashkir/lexicon.json"))
        self.assertTrue(set(reviewed) <= {term for terms in listed.values() for term in terms})
        by_word = {w["bashkir"]: w for w in words}
        for study, meaning, refs in reviewed.values():
            self.assertEqual(by_word[study]["english"], meaning)
            self.assertEqual(len(set(refs)), 2)
            self.assertEqual(by_word[study]["cultural_context"]["sources"], refs)
        new = bx.read("tools/bashkir_new_stations.json")["loci"].values()  # written here, not imported
        listed.update({s["id"]: s["words"] for x in new for s in x["locus"]["stations"]})
        for wing in bx.bashkir()["wings"]:
            for s in wing["stations"]:
                self.assertFalse(s["more"])
                expected = [reviewed[w][0] if w in reviewed else w for w in listed[s["id"]]]
                self.assertEqual([x["w"] for x in s["words"]], expected)

    def test_tatar_walk_includes_study_scenes_and_vault_stops(self):
        walk = [s for wing in bx.tatar()["wings"] for s in wing["stations"]]
        stops = {s["id"]: s for s in walk}
        self.assertEqual(len(stops), len(walk))
        for s in bx.read("palaces/tatar/tatar_db.json")["palace"]["stations"]:
            self.assertTrue(set(s["vocab"]) <= {x["w"] for x in stops[s["id"]]["words"]})
        for scene in bx.read("tools/tatar_study_stations.json"):
            stop = stops[scene["id"]]
            self.assertEqual(stop["intro"], scene["scene"])
            self.assertEqual([x["w"] for x in stop["words"]], scene["words"])
        self.assertEqual({x["w"] for s in walk for x in s["words"]},
                         {w["bashkir"] for w in bx.read("app/data/tatar/words.json")})

    def test_grammar_cards_reuse_vault_translations(self):
        grammar = next(w for w in bx.tatar()["wings"] if w["name"] == "Grammar")
        for s in grammar["stations"]:
            cards = {x["w"]: x for x in s["words"]}
            for line in s["lines"]:
                if line["tt"].startswith("-"):
                    self.assertNotIn(line["tt"], cards)
                else:
                    self.assertEqual(cards[line["tt"]]["en"], line["en"])
                    self.assertEqual(cards[line["tt"]]["pos"], "expression")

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
            if ".css" in line or ".js" in line:  # inlined files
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

    def test_anki_deck(self):
        try:
            import genanki  # noqa: F401
        except ImportError:
            self.skipTest("genanki not installed")
        import io
        import sqlite3
        import tempfile
        import zipfile
        import build_anki
        z = zipfile.ZipFile(io.BytesIO(build_anki.apkg_bytes()))
        with tempfile.TemporaryDirectory() as d:
            z.extract("collection.anki2", d)
            con = sqlite3.connect(f"{d}/collection.anki2")
            notes = con.execute("select count(*) from notes").fetchone()[0]
            cards = con.execute("select count(*) from cards").fetchone()[0]
            guids = {r[0] for r in con.execute("select guid from notes")}
            con.close()
        self.assertGreater(notes, 400)
        self.assertEqual(cards, 2 * notes)  # both directions
        self.assertEqual(len(guids), notes)
        self.assertEqual(build_anki.guid("tatar", "китап"), build_anki.guid("tatar", "китап"))  # stable ids

    def test_pdf_has_a_listen_link_per_clip(self):
        try:
            from reportlab.pdfbase.ttfonts import TTFont
        except ImportError:
            self.skipTest("reportlab not installed")
        import io
        import build_pdf
        cmap = TTFont("DV", str(build_pdf.FONTS / "DejaVuSans.ttf")).face.charToGlyph
        for ch in "әөүңһҙҫҡғҗӘӨҮҢҺҘҪҠҒҖ":
            self.assertIn(ord(ch), cmap, ch)
        buf = io.BytesIO()
        r = build_pdf.build(buf)
        pdf = buf.getvalue()
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertGreater(r["words"], 400)
        self.assertEqual(r["with_audio"], r["words"])
        self.assertGreaterEqual(pdf.count(b"/URI"), r["with_audio"])
        buf2 = io.BytesIO()
        build_pdf.build(buf2)
        self.assertEqual(pdf, buf2.getvalue())  # same input, same bytes

    def test_four_palaces_present(self):
        ids = [p["id"] for p in data()["palaces"]]
        self.assertEqual(ids, ["bashkir", "tatar", "turkish", "russian"])

    def test_peace_gate_four_doors(self):
        """Four peace words, two sources each, one counterexample, and the BashTat words have clips."""
        doors = data()["rooms"]["peace"]["doors"]
        self.assertEqual([d["w"] for d in doors], ["kapayapaan", "тынычлык", "тыныслыҡ", "barış"])
        for d in doors:
            self.assertGreaterEqual(len(d["src"].split(" · ")), 2, d["w"])
            if d["palace"]:
                self.assertTrue(d["clip"], d["w"] + " has no recording")
        self.assertEqual(sum(d["affix"] == "(none)" for d in doors), 1)
        self.assertNotIn("Rose", json.dumps(doors, ensure_ascii=False))  # public repo

    def test_moved_rooms_have_their_data(self):
        """Rooms moved from Streamlit carry the same data: Turkish verb sheets, songs, the Bashkir alphabet."""
        r = data()["rooms"]
        self.assertEqual(len(r["trVerbs"]["verbs"]), len(json.loads((ROOT / "app/data/turkish/verbs.json").read_text(encoding="utf-8"))["verbs"]))
        self.assertGreater(len(r["songs"]), 0)
        self.assertEqual(len(r["alphabet"]["full_alphabet"]), 42)
        self.assertEqual(len(r["alphabet"]["special_letters"]), 9)
        self.assertEqual(len(r["golden"]["memory_palace_stations"]), 10)
        self.assertEqual(len(r["independence"]["reasons"]), 12)
        self.assertEqual([b["name"] for b in r["birds"]["birds"]], ["Eagle", "Crow", "Anqa", "Ringdove"])
        for q in r["birds"]["quiz"]:
            self.assertIn(q["correct"], q["options"])
        self.assertEqual(len(r["epic"]["chapters"]), 10)
        self.assertEqual(len(r["culture"]["words"]), len(json.loads((ROOT / "app/data/bashkir/words.json").read_text(encoding="utf-8"))))
        for k in ("proverbs", "timeline", "facts"):
            self.assertTrue(r["truth"][k], k)
        self.assertEqual(len(r["practice"]["works"]), 11)
        self.assertEqual(len(r["practice"]["mystical"]), 3)
        self.assertTrue(all("{lang}" in x or "{" not in x for x in r["practice"]["prompts"]))
        selam = json.loads((ROOT / "app/data/tatar/selam.json").read_text(encoding="utf-8"))
        self.assertEqual([len(m["lessons"]) for m in r["selam"]["modules"]], [len(m["lessons"]) for m in selam["modules"]])
        self.assertTrue(all(w["beats"] for m in r["selam"]["modules"] for l in m["lessons"] for w in l["words"]))
        self.assertEqual(len(r["lectures"]), len(json.loads((ROOT / "app/data/tatar/media.json").read_text(encoding="utf-8"))))
        bank = [x for c in r["builder"]["bank"] for x in c[1]]
        self.assertEqual(len(bank), len(json.loads((ROOT / "app/data/bashkir/words.json").read_text(encoding="utf-8"))))
        self.assertTrue(all(x["clip"] for x in bank))
        self.assertEqual(len(r["builder"]["patterns"]), 5)

    def test_every_streamlit_room_is_in_the_browser_app(self):
        """The one app: each Streamlit room name has a browser room (Media became TV & World TV and Radio & podcasts)."""
        app = (ROOT / "explorer/app.js").read_text(encoding="utf-8")
        for name in ("Golden Light", "Independence", "Four Birds", "Ural-Batyr", "Geography", "Alphabet", "Sentence Builder",
                     "Audio Dictionary", "Review", "Net Explorer", "Cultural Context", "Truth Unveiled", "Sacred Practice",
                     "Your Journey", "Eleven Pillars", "Verb Lab", "Сәлам course", "Lectures & Books", "Verb Sheet",
                     "Şiir ve Şarkı", "Perches", "Example Sentences", "World TV", "Radio & podcasts", "Study files", "Settings"):
            self.assertIn(name, app)
        self.assertNotIn("LATER", app)

    def test_turkish_stations_keep_their_own_words(self):
        """Each Turkish station shows the words it lists, not the whole locus (530 words, not 2,710)."""
        tr = data()["palaces"][2]
        n = sum(len(s["words"]) for w in tr["wings"] if not w.get("illustrated") for s in w["stations"])
        self.assertEqual(n, len(json.loads((ROOT / "app/data/turkish/words.json").read_text(encoding="utf-8"))))
        self.assertTrue(all(x["clip"] for w in tr["wings"] for s in w["stations"] for x in s["words"]))
        self.assertEqual(data()["open"]["turkish"]["sentences"][0][0], "Bu kitap.")


if __name__ == "__main__":
    unittest.main()


class ClipMapTest(unittest.TestCase):
    """say() plays a real recording when one exists: every key in the clip map is a real file."""

    def test_clip_map_points_at_files(self):
        for pal, base in bx.CLIP_INDEX.items():
            m = bx.clip_map(pal)
            if pal == "russian":
                self.assertGreaterEqual(len(m), 36)
            else:
                self.assertGreater(len(m), 500, pal)
            for text, k in list(m.items())[:2000]:
                self.assertTrue((ROOT / base / f"{k}.mp3").is_file(), (pal, text))

    def test_recorded_lines_get_a_button(self):
        lines = [l for w in bx.tatar()["wings"] for s in w["stations"] for l in s["lines"]]
        self.assertGreaterEqual(sum(1 for l in lines if l["clip"]), 100)
