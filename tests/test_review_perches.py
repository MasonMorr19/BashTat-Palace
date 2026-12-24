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


if __name__ == "__main__":
    unittest.main()
