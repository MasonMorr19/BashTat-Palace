"""🔄 Review and 🦅 Perches (explorer/app.js) need material in every Mind: enough words to listen to,
to find in a picture and in a real sentence, and Perches whose rooms all hold words."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = (ROOT / "explorer" / "data.js").read_text(encoding="utf-8")
DATA = json.JSONDecoder().raw_decode(RAW, RAW.index("=") + 1 + (len(RAW[RAW.index("=") + 1:]) - len(RAW[RAW.index("=") + 1:].lstrip())))[0]


class ReviewAndPerches(unittest.TestCase):
    def test_every_way_of_review_has_words(self):
        for p in DATA["palaces"]:
            words = {x["w"]: x for w in p["wings"] for s in w["stations"] for x in s["words"] if x.get("en")}
            in_pictures = {t for w in p["wings"] for s in w["stations"] for r in s.get("rooms") or [] for t in r["words"]}
            seen = {t for s in DATA["open"][p["id"]]["sentences"] for t in re.findall(r"[^\W\d_]+", s[0].lower())}
            counts = {"listen": sum(bool(x.get("clip")) for x in words.values()),
                      "picture": len(in_pictures & set(words)),
                      "gap": sum(w.lower() in seen for w in words)}
            for way, n in counts.items():
                self.assertGreaterEqual(n, 10, f"{p['id']}: too few words for {way}")

    def test_every_perch_room_holds_words(self):
        for p in DATA["palaces"]:
            for w in p["wings"]:
                for x in w.get("pook") or []:
                    for r in x["rooms"]:
                        if w.get("illustrated"):
                            self.assertTrue(all(DATA["nature"][en].get(p["id"]) for en in r["words"]), (p["id"], x["id"]))
                        else:
                            self.assertTrue(r.get("words_en") or r.get("word"), (p["id"], x["id"]))

    def test_verb_rounds_have_a_sheet(self):
        for key in ("baVerbs", "trVerbs"):
            self.assertGreater(len(DATA["rooms"][key]["verbs"]), 40, key)

    def test_every_verb_trio_has_its_three_sheets(self):
        trios = DATA["rooms"]["trios"]
        self.assertGreaterEqual(len(trios), 30)
        have = {"bashkir": {v["infinitive"]: v for v in DATA["rooms"]["baVerbs"]["verbs"]},
                "turkish": {v["infinitive"]: v for v in DATA["rooms"]["trVerbs"]["verbs"]},
                "tatar": {v["inf"]: v for v in DATA["verblab"]["conj"]}}
        for pid, sheet in have.items():
            self.assertEqual([t[pid] for t in trios if t[pid] not in sheet], [], pid)
        for pid in ("bashkir", "tatar"):
            self.assertEqual(len({t[pid] for t in trios}), len(trios), f"{pid}: one partner each")
        for t in trios:    # the same seven tenses, six persons each, + and -
            for pid in ("bashkir", "turkish"):
                tenses = have[pid][t[pid]]["tenses"]
                self.assertEqual(len(tenses), 7, t)
                self.assertTrue(all(len(x["rows"]) == 6 and all(r[1] and r[2] for r in x["rows"]) for x in tenses), t)
        # the pair a match by English meaning gets wrong: туҡтатыу is to stop something, durmak to stop oneself
        self.assertNotIn("туҡтатыу", [t["bashkir"] for t in trios])

    def test_four_language_cards(self):
        for p in DATA["palaces"]:
            words = {x["w"].lower() for w in p["wings"] for s in w["stations"] for x in s["words"] if x.get("en")}
            whole = [r for r in DATA["nature"].values() if r[p["id"]].lower() in words
                     and all(r[q["id"]] in DATA["clips"][q["id"]] for q in DATA["palaces"])]
            self.assertGreater(len(whole), 300, p["id"])


if __name__ == "__main__":
    unittest.main()
