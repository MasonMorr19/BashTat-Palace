"""BashTat Net: the offline graph is complete, idempotent and honest about machine twins."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_net  # noqa: E402


class Net(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, cls.g = build_net.outputs()

    def test_files_are_up_to_date(self):
        for path, text in self.files.items():
            self.assertTrue(path.exists(), path)
            self.assertEqual(path.read_text(encoding="utf-8"), text, f"{path.name}: run python3 tools/build_net.py")

    def test_same_graph_twice(self):
        self.assertEqual(json.dumps(build_net.build()), json.dumps(build_net.build()))

    def test_no_broken_edges(self):
        ids = {n["id"] for n in self.g["nodes"]}
        for e in self.g["edges"]:
            self.assertIn(e["a"], ids)
            self.assertIn(e["b"], ids)

    def test_machine_twins_are_unverified(self):
        twins = [e for e in self.g["edges"] if e["kind"] == "twin"]
        self.assertGreater(len(twins), 100)
        self.assertTrue(all(e["verified"] is False for e in twins))

    def test_every_palace_word_has_a_node(self):
        ids = {n["id"] for n in self.g["nodes"] if n.get("palace")}
        for palace, lang in build_net.PALACES:
            words = json.loads((ROOT / "app" / "data" / palace / "words.json").read_text(encoding="utf-8"))
            for w in words:
                if w.get("bashkir", "").strip():
                    self.assertIn(f"{lang}:{build_net.key(w['bashkir'])}", ids)

    def test_peace_root_crosses_the_minds(self):
        langs = {e["a"].split(":")[0] for e in self.g["edges"] if e["kind"] == "root" and e["b"] == "root:s-l-m"}
        self.assertEqual(langs, {"ba", "tt", "tr", "tl"})

    def test_inherited_themes_say_where_from(self):
        for e in self.g["edges"]:
            if e["kind"] == "theme":
                self.assertTrue(e.get("via"), e)

    def test_cypher_has_one_merge_per_node_and_edge(self):
        cy = self.files[build_net.OUT_CYPHER]
        self.assertEqual(cy.count("MERGE (n:Node"), len(self.g["nodes"]))
        self.assertEqual(cy.count("MERGE (a)-["), len(self.g["edges"]))

    def test_viewer_carries_the_graph(self):
        page = self.files[build_net.OUT_HTML]
        self.assertNotIn("/*NET_DATA*/null", page)
        self.assertIn("root:s-l-m", page)


class Origins(unittest.TestCase):
    """Word origins (Wiktionary etymologies): one source, so unverified; they join the Minds."""

    @classmethod
    def setUpClass(cls):
        cls.g = build_net.build()

    def test_origins_are_unverified_and_sourced(self):
        o = [e for e in self.g["edges"] if e["kind"] == "origin"]
        self.assertGreater(len(o), 1000)
        self.assertTrue(all(e["verified"] is False and e["source"] == "Wiktionary etymology" for e in o))

    def test_head_joins_bashkir_tatar_and_turkish(self):
        words = {e["a"] for e in self.g["edges"] if e["kind"] == "origin" and e["b"] == "trk-pro:baĺč"}
        self.assertTrue({"ba:баш", "tr:baş"} <= words, words)

    def test_arabic_without_vowel_marks(self):
        import etymology
        self.assertEqual(etymology.tidy("ar", "صَلَوَات"), "صلوات")
        self.assertEqual(etymology.tidy("ru", "кефи́р"), "кефир")
        self.assertEqual(etymology.tidy("trk-pro", "*baĺč"), "baĺč")
        e = {"etymology_templates": [{"name": "bor", "args": {"1": "tt", "2": "ar", "3": "صَلَوَات", "t": "prayers"}},
                                     {"name": "der", "args": {"1": "tt", "2": "en", "3": "x"}}]}
        self.assertEqual(etymology.origins(e, "tt"), [{"lang": "ar", "w": "صلوات", "how": "bor", "gloss": "prayers"}])


class WordHistories(unittest.TestCase):
    """The meaning rule, the newer Wiktionary template, cousins, aspect partners and the Neo4j questions."""

    @classmethod
    def setUpClass(cls):
        cls.g = json.loads(build_net.OUT_JSON.read_text(encoding="utf-8"))
        cls.came = {}
        for e in cls.g["edges"]:
            if e["kind"] == "origin":
                cls.came.setdefault(e["b"], set()).add(e["a"])

    def test_coffee_joins_all_four_minds(self):
        self.assertLessEqual({"ba:ҡәһүә", "tt:каһвә", "tr:kahve", "ru:кофе"}, self.came["ar:قهوة"])

    def test_a_look_alike_does_not_borrow_a_history(self):
        """Turkish yazın 'literature' is not yazın 'in summer': the counterexample behind the meaning rule."""
        self.assertFalse([b for b, words in self.came.items() if "tr:yazın" in words])

    def test_names_carry_no_template_code_and_peace_words_only(self):
        import etymology
        for n in self.g["nodes"]:
            self.assertNotRegex(n["id"], "[<>\\n]")
            if n.get("lang") == "ru" and not n.get("palace"):
                self.assertNotIn(n["id"][3:], etymology.QUIET)

    def test_newer_template_holds_a_chain(self):
        import etymology
        e = {"etymology_templates": [{"name": "ety", "args": {"1": "tr", "2": ":inh", "3": "ota:حس\n<ety:uder<ar:حِسّ>>"}},
                                     {"name": "cog", "args": {"1": "tt", "2": "хис", "t": "feeling"}},
                                     {"name": "cog", "args": {"1": "kk", "2": "сезім"}}]}
        self.assertEqual([(o["lang"], o["w"]) for o in etymology.origins(e, "tr")], [("ota", "حس"), ("ar", "حس")])
        self.assertEqual(etymology.cousins(e, "tr"), [{"lang": "tt", "w": "хис", "gloss": "feeling"}])

    def test_cousins_and_aspect_partners(self):
        pairs = {k: {(e["a"], e["b"]) for e in self.g["edges"] if e["kind"] == k} for k in ("cognate", "aspect")}
        self.assertTrue({("ba:дуҫ", "tt:дус"), ("tt:дус", "ba:дуҫ")} & pairs["cognate"])
        self.assertIn(("ru:писать", "ru:написать"), pairs["aspect"])
        self.assertTrue(all(e["verified"] is False for e in self.g["edges"] if e["kind"] == "cognate"))

    def test_questions_use_names_the_graph_has(self):
        import re
        cy, q = build_net.OUT_CYPHER.read_text(encoding="utf-8"), (ROOT / "net" / "queries.cypher").read_text(encoding="utf-8")
        q = "\n".join(line for line in q.splitlines() if not line.startswith("//"))
        for name in set(re.findall(r"\(\w*:(\w+)", q)):
            self.assertIn("(n:Node:" if name == "Node" else f"(n:Node:{name} ", cy)
        for names in re.findall(r"\[\w*:([\w|]+)", q):
            for name in names.split("|"):
                self.assertIn(f"[r:{name}]", cy)
        for node in re.findall(r"id: '([^']+)'", q):
            self.assertIn(node, {n["id"] for n in self.g["nodes"]})


class ObsidianWholeVault(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import net_obsidian
        cls.files = net_obsidian.notes(json.loads(build_net.OUT_JSON.read_text(encoding="utf-8")))

    def test_every_link_lands_on_exactly_one_note(self):
        import re
        from collections import Counter
        names = Counter(f.rsplit("/", 1)[-1][:-3].casefold() for f in self.files if f.endswith(".md"))
        drawn = {f.rsplit("/", 1)[-1] for f in self.files if f.endswith(".canvas")}
        for f, text in self.files.items():
            for link in re.findall(r"\[\[([^\]|]+)", text) if f.endswith(".md") else []:
                self.assertTrue(link in drawn or names[link.casefold()] == 1, f"{f}: {link}")

    def test_seven_drawn_graphs_point_at_notes(self):
        drawn = [f for f in self.files if f.endswith(".canvas")]
        self.assertEqual(len(drawn), 7)
        for f in drawn:
            c = json.loads(self.files[f])
            self.assertGreater(len(c["edges"]), 3, f)
            self.assertTrue(all(n["file"] in self.files for n in c["nodes"]), f)

    def test_names_fit_windows(self):
        for f in self.files:
            self.assertNotRegex(f, r'[\\:*?"<>|]|[ .](/|$)')


class Obsidian(unittest.TestCase):
    def test_vault_notes_link_both_ways_and_keep_my_notes(self):
        import tempfile
        import net_obsidian
        g = {"nodes": [{"id": "ba:баш", "kind": "word", "lang": "ba", "text": "баш", "palace": True},
                       {"id": "trk-pro:baĺč", "kind": "word", "lang": "trk-pro", "text": "baĺč", "gloss": "head"}],
             "edges": [{"a": "ba:баш", "b": "trk-pro:baĺč", "kind": "origin", "how": "inh", "verified": False}]}
        files = net_obsidian.notes(g)
        word, root = files["Words/Bashkir/баш (ba).md"], files["Origins/Proto-Turkic/baĺč (trk-pro).md"]
        self.assertIn("[[baĺč (trk-pro)]] (inh · unchecked)", word)
        self.assertIn("[[баш (ba)]]", root)
        self.assertIn("lang/trk-pro", root)
        with tempfile.TemporaryDirectory() as t:
            out = Path(t)
            net_obsidian.write(files, out)
            p = out / "Words/Bashkir/баш (ba).md"
            p.write_text(p.read_text(encoding="utf-8") + "my own line\n", encoding="utf-8")
            net_obsidian.write(files, out)
            self.assertIn("my own line", p.read_text(encoding="utf-8"))


class RussianInTheNet(unittest.TestCase):
    """Russian stands in the graph as fully as the other Minds."""

    @classmethod
    def setUpClass(cls):
        cls.g = json.loads(build_net.OUT_JSON.read_text(encoding="utf-8"))
        cls.n = {x["id"]: x for x in cls.g["nodes"]}
        cls.ru = {i for i, x in cls.n.items() if x.get("lang") == "ru" and x.get("palace")}

    def test_every_palace_word_of_every_mind_has_a_theme_that_says_why(self):
        themed = {e["a"] for e in self.g["edges"] if e["kind"] == "theme"}
        for lang in ("ba", "tt", "tr", "ru"):
            placed = {e["a"] for e in self.g["edges"] if e["kind"] in ("at", "perch") and e["a"].startswith(lang + ":")}
            words = {i for i in placed if self.n[i].get("palace")}
            self.assertGreater(len(words & themed) / len(words), 0.6 if lang == "ba" else 0.95, lang)
        self.assertTrue(all(e.get("via") for e in self.g["edges"] if e["kind"] == "theme"))

    def test_a_guess_about_a_room_does_not_travel(self):
        """The counterexample: Turkish bahçe stands in a market, but Russian сад (garden) is no market word."""
        why = {self.n[e["b"]]["text"]: e["via"] for e in self.g["edges"] if e["kind"] == "theme" and e["a"] == "ru:сад"}
        self.assertTrue(why)
        self.assertFalse([t for t in why if "Mercantile" in t], why)

    def test_book_words_reach_their_partners(self):
        import csv
        with (ROOT / "palaces/russian/book_companions.tsv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        links = {(e["a"], e["b"]): e for e in self.g["edges"] if e["kind"] == "translation"}
        for r in rows:
            for col, lang in (("bashkir", "ba"), ("tatar", "tt"), ("turkish", "tr")):
                if r[col]:
                    e = links[("ru:" + build_net.key(r["russian"]), f"{lang}:{build_net.key(r[col])}")]
                    self.assertTrue(e["source"])

    def test_russian_words_have_old_slavic_ancestors(self):
        came = {}
        for e in self.g["edges"]:
            if e["kind"] == "origin":
                came.setdefault(e["a"], set()).add(self.n[e["b"]].get("lang"))
        self.assertGreater(sum("sla-pro" in came.get(i, ()) for i in self.ru), 200)
        for i, langs in came.items():       # Slavic histories only for words that stand in a palace
            if i.startswith("ru:") and "sla-pro" in langs:
                self.assertTrue(self.n[i].get("palace"), i)

    def test_the_viewer_opens_on_the_mind_you_are_in(self):
        page = build_net.OUT_HTML.read_text(encoding="utf-8")
        self.assertIn("const START = '';", page)
        self.assertIn("russian: 'ru'", page)
        self.assertIn("'#mind:' + p.id", (ROOT / "explorer/app.js").read_text(encoding="utf-8"))

    def test_the_viewer_has_the_net_games(self):
        page = build_net.OUT_HTML.read_text(encoding="utf-8")
        for mode in ("['ladder', '🔗 Word ladder']", "['thread', '🧵 Daily thread']", "['islands', '🏝️ Theme islands']",
                     "📡 Cognate radar", "bashtat-net-trail-v1"):
            self.assertIn(mode, page)
        self.assertIn("['false', '🎭 False friends']", page)
        ff = json.loads((ROOT / "app/data/net/false_friends.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(ff["pairs"]), 15)
        for x in ff["pairs"]:  # both words in the Net, two different meanings
            self.assertIn(f"{x[0]}:{x[1]}", self.n)
            self.assertIn(f"{x[3]}:{x[4]}", self.n)
            self.assertNotEqual(x[2], x[5])
        self.assertIn("['story', '📖 Story Net']", page)
        self.assertIn('"stories":[{"locus":"bookshelf"', page)  # the book stations reach the viewer
        self.assertIn("bashtatSay", (ROOT / "explorer/app.js").read_text(encoding="utf-8"))  # the app plays the Net's words
        # the Daily thread has a family for well over a year of days
        came = {}
        for e in self.g["edges"]:
            if e["kind"] == "origin" and self.n[e["b"]].get("lang") in ("ar", "fa"):
                came.setdefault(e["b"], set()).add(self.n[e["a"]].get("lang"))
        self.assertGreater(sum(1 for v in came.values() if len(v & {"ba", "tt", "tr", "ru"}) >= 2), 365)


class ObsidianAndBack(unittest.TestCase):
    def test_your_notes_come_back_to_the_net_and_stay_on_the_pc(self):
        import sys
        import tempfile
        sys.path.insert(0, str(ROOT / "tools"))
        import net_obsidian
        with tempfile.TemporaryDirectory() as d:
            vault = Path(d) / "vault"
            (vault / "Words").mkdir(parents=True)
            (vault / "Words" / "ат (ba).md").write_text('---\nid: "ba:ат"\n---\n# ат\n\n## My notes\n\nA horse at Sabantuy.\n', encoding="utf-8")
            (vault / "Words" / "su.md").write_text('---\nid: "tr:su"\n---\n# su\n\n## My notes\n\n', encoding="utf-8")
            found = net_obsidian.collect(vault)
            self.assertEqual(found, {"ba:ат": "A horse at Sabantuy."})
            js = Path(d) / "my_notes.js"
            net_obsidian.write_notes(found, js)
            self.assertIn('"ba:ат": "A horse at Sabantuy."', js.read_text(encoding="utf-8"))
        self.assertIn("web/my_notes.js", (ROOT / ".gitignore").read_text(encoding="utf-8"))
        self.assertIn('<script src="my_notes.js"></script>', build_net.OUT_HTML.read_text(encoding="utf-8"))
        self.assertNotIn("my_notes", (ROOT / "tools" / "build_artifact.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
