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


if __name__ == "__main__":
    unittest.main()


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
