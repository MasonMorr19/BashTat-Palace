"""The Tatar verb engine: Python and browser copies agree with the answer table and each other."""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_verbs  # noqa: E402
import tatar_verbs as tv  # noqa: E402

FIX = json.loads((ROOT / "tests" / "fixtures" / "tatar_verbs.json").read_text(encoding="utf-8"))["verbs"]


def table(verb):
    return {("neg_" if n else "") + t: [tv.form(verb, t, p, n)["form"] for p in range(6)]
            for t, _, _ in tv.TENSES for n in (False, True)}


class EngineTest(unittest.TestCase):
    def setUp(self):
        self.verbs = {v["inf"]: v for v in tv.load()}

    def test_answer_table(self):
        for inf, want in FIX.items():
            with self.subTest(inf):
                self.assertEqual(table(self.verbs[inf]), want)

    def test_counterexamples_from_the_old_engines(self):
        f = lambda inf, t, p, n=False: tv.form(self.verbs[inf], t, p, n)["form"]  # noqa: E731
        self.assertEqual(f("табу", "catfut", 2), "табачак")      # not тапачак
        self.assertEqual(f("табу", "dpast", 2), "тапты")         # voiceless п keeps т
        self.assertEqual(f("чыгу", "catfut", 2), "чыгачак")      # not чыкачак
        self.assertEqual(f("китү", "auxfut", 2), "китәр")        # from китәргә, not китер
        self.assertEqual(f("бару", "auxfut", 0, True), "бармам")  # not бармасмын
        self.assertEqual(f("бару", "auxfut", 3, True), "бармабыз")
        self.assertEqual(f("кую", "catfut", 0), "куячакмын")     # й + а = я
        self.assertEqual(f("сатып алу", "pres", 0), "сатып алам")

    def test_every_verb_has_every_form(self):
        for v in self.verbs.values():
            for t, _, _ in tv.TENSES:
                for p in range(6):
                    for n in (False, True):
                        r = tv.form(v, t, p, n)
                        if t == "imp" and p not in (1, 4):
                            self.assertEqual(r["form"], "")
                        else:
                            self.assertTrue(r["form"], (v["inf"], t, p, n))
                            self.assertEqual("".join(x for _, x in r["parts"]), r["form"])

    def test_will_follows_burbiel(self):
        """Burbiel, Tatar Grammar §968-971 (two-source check for the 'will' and future forms)."""
        f = lambda inf, t, p=2, n=False: tv.form(self.verbs[inf], t, p, n)  # noqa: E731
        self.assertEqual(f("сөю", "auxfut")["form"], "сөяр")       # й-stem, one syllable: -ар
        self.assertEqual(f("язу", "auxfut")["form"], "язар")       # з: -ар
        self.assertEqual(f("утыру", "auxfut")["form"], "утырыр")   # two syllables: -ыр
        self.assertEqual(f("яту", "auxfut")["form"], "ятар")       # on the book's т-list
        self.assertEqual(f("йөрү", "catfut")["form"], "йөреячәк")  # hidden stem йөре-
        self.assertTrue(f("ару", "auxfut")["check"])                 # р-stem not in the list: check
        self.assertFalse(f("китү", "auxfut")["check"])

    def test_sources_agree_with_the_rule(self):
        """Every 'will' form a source gives (-рга infinitive) equals Burbiel's rule."""
        for v in self.verbs.values():
            if v.get("aux"):
                s, t, _ = tv.will_stem(v["stem"], v.get("vstem") or v["stem"], v["back"])
                self.assertEqual(v["aux"], s + t, v["inf"])

    def test_verbs_json_is_current(self):
        self.assertEqual((ROOT / "app" / "data" / "tatar" / "verbs.json").read_text(encoding="utf-8"), build_verbs.text())

    def test_agrees_with_the_users_own_charts(self):
        """Triangulation: the Super Guide and Present-Tense Studio tables (written separately) match."""
        g = json.loads((ROOT / "app" / "data" / "tatar" / "guide.json").read_text(encoding="utf-8"))
        plain = {}
        for v in self.verbs.values():
            plain.setdefault(v["pre"] + v["stem"], v)
        n = 0
        for v in g["studioVerbs"]:
            for pol in ("aff", "neg"):
                self.assertEqual([tv.form(plain[v["r"]], "pres", p, pol == "neg")["form"] for p in range(6)], v[pol], v["r"])
                n += 1
        for v in g["guidePresent"]:
            if v["stem"].split("(")[0] not in plain:  # бүл: only in the guide, no harmony flag yet
                continue
            self.assertEqual([tv.form(plain[v["stem"].split("(")[0]], "pres", p)["form"] for p in range(6)], v["forms"], v["stem"])
            n += 1
        for v in g["guideImperative"]:
            if v["stem"] not in plain:  # ашат, бас, бүл: no present form in any source yet
                continue
            w = plain[v["stem"]]
            self.assertEqual([tv.form(w, "imp", 1, True)["form"], tv.form(w, "imp", 4)["form"], tv.form(w, "imp", 4, True)["form"]],
                             [v["neg"], v["pl"], v["negpl"]], v["stem"])
            n += 1
        self.assertGreaterEqual(n, 89)

    @unittest.skipUnless(shutil.which("node"), "node is not installed here (CI has it)")
    def test_browser_engine_matches_python(self):
        js = (
            "const E=require(process.argv[1]);const V=JSON.parse(require('fs').readFileSync(process.argv[2],'utf8')).verbs;"
            "const out={};for(const v of V){const t={};for(const [k] of E.TENSES)for(const n of [false,true])"
            "t[(n?'neg_':'')+k]=[0,1,2,3,4,5].map(p=>{const r=E.form(v,k,p,n);return [r.form,r.check]});out[v.id]=t}"
            "process.stdout.write(JSON.stringify(out))"
        )
        res = subprocess.run(["node", "-e", js, str(ROOT / "explorer" / "verbs.js"),
                              str(ROOT / "app" / "data" / "tatar" / "verbs.json")],
                             capture_output=True, text=True, encoding="utf-8", check=True)
        got = json.loads(res.stdout)
        for v in tv.load():
            want = {("neg_" if n else "") + t: [[tv.form(v, t, p, n)["form"], tv.form(v, t, p, n)["check"]] for p in range(6)]
                    for t, _, _ in tv.TENSES for n in (False, True)}
            self.assertEqual(got[str(v["id"])], want, v["inf"])


if __name__ == "__main__":
    unittest.main()


class SentenceTrainerTest(unittest.TestCase):
    """The two-chunk sentences in guide.json: the verb chunk must be what the engine makes,
    so the 'say it with another person' quiz can trust the engine's answers."""

    def test_verb_chunk_matches_engine(self):
        g = json.loads((ROOT / "app" / "data" / "tatar" / "guide.json").read_text(encoding="utf-8"))
        verbs = {v["inf"]: v for v in json.loads((ROOT / "app" / "data" / "tatar" / "verbs.json").read_text(encoding="utf-8"))["verbs"]}
        self.assertGreaterEqual(len(g["sentences"]), 12)
        for s in g["sentences"]:
            self.assertIn(s["verb"], verbs, s["verb"])
            self.assertEqual(tv.form(verbs[s["verb"]], s["tense"], s["person"], s["neg"])["form"], s["c2"], s["c2"])
            if s["who"]:
                self.assertRegex(s["c1"], r"(^|\s)" + s["who"] + r"(\s|$)")
            self.assertNotRegex(s["c1"] + s["c2"], r"[A-Za-z]{2}", "Latin letters in Tatar text")
