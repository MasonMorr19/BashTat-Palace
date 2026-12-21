"""Find a word inside its endings (tools/forms.py, same rule as findForm in explorer/app.js)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import forms as F  # noqa: E402


class FormsTest(unittest.TestCase):
    def check(self, palace, known, word, stem, n):
        got = F.analyse(word, set(known), F.table(palace))
        self.assertIsNotNone(got, word)
        self.assertEqual((got[0], len(got[1])), (stem, n), f"{word}: {got}")

    def test_tatar(self):
        k = ["китап", "уку", "эшләү", "мин", "бар", "ук"]
        self.check("tatar", k, "китапларны", "китап", 2)
        self.check("tatar", k, "укыйм", "уку", 2)          # not ук "arrow": longer stem wins
        self.check("tatar", k, "эшләргә", "эшләү", 1)      # not эш + plural + dative: fewer endings win
        self.check("tatar", k, "миңа", "мин", 1)           # irregular

    def test_bashkir(self):
        k = ["йыл", "урынлашыу", "бар"]
        self.check("bashkir", k, "йылда", "йыл", 1)
        self.check("bashkir", k, "урынлашҡан", "урынлашыу", 1)

    def test_turkish(self):
        k = ["git", "ev", "kitap"]
        self.check("turkish", k, "gidiyorum", "git", 2)    # d softened from t
        self.check("turkish", k, "evlerde", "ev", 1)      # "lerde" = in the …s
        self.check("turkish", k, "kitabı", "kitap", 1)

    def test_unknown_stays_unknown(self):
        self.assertIsNone(F.analyse("томның", {"китап"}, F.table("tatar")))

    def test_endings_file_is_well_formed(self):
        for palace in ("bashkir", "tatar", "turkish"):
            t = F.table(palace)
            self.assertTrue(all(len(e) == 2 and e[0] and e[1] for e in t["endings"]), palace)
            self.assertTrue(all(len(v) == 2 for v in t["irregular"].values()), palace)


if __name__ == "__main__":
    unittest.main()
