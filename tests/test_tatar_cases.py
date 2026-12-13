"""Tatar noun cases: the engine matches the user's own tables, and Python == browser."""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import tatar_cases as tc  # noqa: E402

G = json.loads((ROOT / "app" / "data" / "tatar" / "guide.json").read_text(encoding="utf-8"))
LOANS = set(G["russianLoans"])


class CasesTest(unittest.TestCase):
    def test_super_guide_tables(self):
        n = 0
        for r in G["caseWords"]:
            for k in ("loc", "abl", "dat"):
                self.assertEqual(tc.decline(r["w"], k, loan=r["w"] in LOANS), r[k], r["w"])
                n += 1
        for r in G["dative"]:
            if "★" in r["dat"]:  # pronouns are irregular (аңа)
                continue
            self.assertEqual(tc.decline(r["w"], "dat", loan=r["w"] in LOANS), r["dat"], r["w"])
            n += 1
        self.assertGreaterEqual(n, 60)

    def test_rules_from_burbiel(self):
        self.assertEqual(tc.decline("урам", "abl"), "урамнан")         # nasal
        self.assertEqual(tc.decline("китап", "loc"), "китапта")        # voiceless
        self.assertEqual(tc.decline("Германия", "dat"), "Германиягә")  # -ия front
        self.assertEqual(tc.decline("Кремль", "loc", loan=True), "Кремльдә")  # -ль front
        self.assertEqual(tc.decline("университет", "loc", loan=True), "университетта")
        self.assertEqual(tc.decline("табип", "dat", back=True), "табипка")    # explicit flag wins

    @unittest.skipUnless(shutil.which("node"), "node is not installed here (CI has it)")
    def test_browser_matches_python(self):
        words = sorted({r["w"] for r in G["caseWords"]} | {r["w"] for r in G["dative"]} | {s["s"] for s in G["caseStems"]})
        js = ("const C=require(process.argv[1]);const W=JSON.parse(process.argv[2]);const o={};"
              "for(const w of W)for(const l of [false,true])o[w+'|'+l]=C.CASES.map(k=>C.decline(w,k,null,l));"
              "process.stdout.write(JSON.stringify(o))")
        out = subprocess.run(["node", "-e", js, str(ROOT / "explorer" / "cases.js"), json.dumps(words)],
                             capture_output=True, text=True, encoding="utf-8", check=True).stdout
        got = json.loads(out)
        for w in words:
            for loan in (False, True):
                self.assertEqual(got[f"{w}|{str(loan).lower()}"], [tc.decline(w, k, loan=loan) for k in tc.CASES], w)


if __name__ == "__main__":
    unittest.main()
