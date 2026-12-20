"""tools/turkish_verbs.py against forms from standard Turkish tables (hand-checked counterexamples)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import turkish_verbs as tv  # noqa: E402

# (infinitive, tense, person index, yes, no)
CASES = [
    ("gelmek", "present", 0, "geliyorum", "gelmiyorum"),
    ("anlamak", "present", 2, "anlıyor", "anlamıyor"),
    ("söylemek", "present", 0, "söylüyorum", "söylemiyorum"),
    ("yemek", "present", 2, "yiyor", "yemiyor"),
    ("gitmek", "present", 0, "gidiyorum", "gitmiyorum"),
    ("uyumak", "present", 3, "uyuyoruz", "uyumuyoruz"),
    ("gitmek", "past", 0, "gittim", "gitmedim"),
    ("yapmak", "past", 4, "yaptınız", "yapmadınız"),
    ("görmek", "past", 5, "gördüler", "görmediler"),
    ("okumak", "heard", 1, "okumuşsun", "okumamışsın"),
    ("gelmek", "future", 0, "geleceğim", "gelmeyeceğim"),
    ("gelmek", "future", 1, "geleceksin", "gelmeyeceksin"),
    ("yemek", "future", 2, "yiyecek", "yemeyecek"),
    ("kaybetmek", "future", 3, "kaybedeceğiz", "kaybetmeyeceğiz"),
    ("almak", "aorist", 2, "alır", "almaz"),
    ("yapmak", "aorist", 2, "yapar", "yapmaz"),
    ("gitmek", "aorist", 2, "gider", "gitmez"),
    ("konuşmak", "aorist", 2, "konuşur", "konuşmaz"),
    ("okumak", "aorist", 0, "okurum", "okumam"),
    ("gelmek", "aorist", 3, "geliriz", "gelmeyiz"),
    ("bilmek", "aorist", 2, "bilir", "bilmez"),
    ("inşa etmek", "aorist", 2, "inşa eder", "inşa etmez"),
    ("gelmek", "if", 4, "gelseniz", "gelmeseniz"),
    ("anlamak", "if", 5, "anlasalar", "anlamasalar"),
    ("gelmek", "command", 1, "gel", "gelme"),
    ("okumak", "command", 3, "okuyalım", "okumayalım"),
    ("gitmek", "command", 4, "gidin", "gitmeyin"),
    ("yemek", "command", 0, "yiyeyim", "yemeyeyim"),
]


class TestTurkishVerbs(unittest.TestCase):
    def test_known_forms(self):
        for inf, tense, i, yes, no in CASES:
            with self.subTest(inf=inf, tense=tense, person=i):
                row = tv.conjugate(inf)[tense][i]
                self.assertEqual(row[1:], [yes, no])

    def test_every_palace_verb_fills_all_cells(self):
        sheets = sorted(tv.VERBS.glob("* (fiil).md"))
        self.assertGreaterEqual(len(sheets), 45)
        for f in sheets:
            self.assertNotIn("| … |", f.read_text(encoding="utf-8"), f.name)

    def test_your_cells_stay(self):
        text = ("## Şimdiki zaman · Present (-iyor)\n\n| | + yes | − no |\n|---|---|---|\n"
                "| ben | geliyorum! | … |\n\n## My notes\n| ben | … | … |\n")
        new, n = tv.fill_sheet(text, "gelmek")
        self.assertIn("| ben | geliyorum! | gelmiyorum |", new)
        self.assertEqual(n, 1)
        self.assertTrue(new.endswith("## My notes\n| ben | … | … |\n"))


if __name__ == "__main__":
    unittest.main()
