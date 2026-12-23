"""The Russian Grammar room's tables (tools/russian_grammar.py) and hand-kept notes."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G = json.loads((ROOT / "app/data/russian/grammar.json").read_text(encoding="utf-8"))


class RussianGrammar(unittest.TestCase):
    def test_tables_are_full(self):
        self.assertEqual(G["cases"], ["nominative", "genitive", "dative", "accusative", "instrumental", "prepositional"])
        for n in G["nouns"]:
            self.assertEqual(len(n["sg"]), 6, n["w"])
            self.assertTrue(n["sg"][0] or n["pl"][0], n["w"])
        for v in G["verbs"]:
            self.assertEqual(len(v["now"]), 6, v["w"])
        self.assertGreater(len(G["nouns"]), 250)
        self.assertGreater(len(G["verbs"]), 100)

    def test_known_forms(self):
        n = {x["w"]: x for x in G["nouns"]}
        v = {x["w"]: x for x in G["verbs"]}
        self.assertEqual(n["медведь"]["sg"][1], "медве́дя")
        self.assertTrue(n["медведь"]["anim"])
        self.assertEqual(v["идти"]["now"][0], "иду́")
        self.assertEqual(v["сказать"]["now_is"], "future")      # perfective: no present
        self.assertEqual(v["идти"]["partner"], "пойти́")

    def test_no_dated_spelling_or_latin(self):
        text = json.dumps([G["nouns"], G["adjs"], G["verbs"]], ensure_ascii=False)
        self.assertNotIn("ъ\"", text)          # pre-1918 hard sign at word end
        self.assertNotRegex(text, r"[A-Za-z]{3,}́")

    def test_notes_cover_every_case_and_the_motion_pairs(self):
        notes = G["notes"]
        self.assertEqual([c["key"] for c in notes["cases"]], G["cases"])
        self.assertEqual(len(notes["motion"]["pairs"]), 8)
        verbs = {x["w"] for x in G["verbs"]}
        self.assertTrue(all(a in verbs and b in verbs for a, b, _ in notes["motion"]["pairs"]))


if __name__ == "__main__":
    unittest.main()
