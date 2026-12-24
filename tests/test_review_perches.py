"""🔄 Review and 🦅 Perches (explorer/app.js) need material in every Mind: enough words to listen to,
to find in a picture and in a real sentence, and Perches whose rooms all hold words."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = (ROOT / "explorer" / "data.js").read_text(encoding="utf-8")
DATA = json.JSONDecoder().raw_decode(RAW, RAW.index("=") + 1 + (len(RAW[RAW.index("=") + 1:]) - len(RAW[RAW.index("=") + 1:].lstrip())))[0]



def clip(lang, text):
    """The recording the app finds for a line, if its mp3 is there."""
    sys.path.insert(0, str(ROOT / "tools"))
    from build_explorer import CLIP_INDEX, norm
    key = DATA["clips"][lang].get(norm(text))
    return key and (ROOT / CLIP_INDEX[lang] / f"{key}.mp3").is_file()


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


    def test_every_road_has_its_perches(self):
        """🥾 Walk-through: each stop must exist in every Mind the road is offered in."""
        roads = json.loads((ROOT / "app/data/shared/perch_routes.json").read_text(encoding="utf-8"))["routes"]
        self.assertEqual(DATA["rooms"]["routes"], roads)
        self.assertEqual(len({r["id"] for r in roads}), len(roads))
        rooms = {p["id"]: {("walk-" + w["id"] + "-" if w.get("illustrated") else "place-") + x["id"]: {r["zoom"] for r in x["rooms"]}
                           for w in p["wings"] for x in w.get("pook") or []} for p in DATA["palaces"]}
        for p in DATA["palaces"]:
            mine = [r for r in roads if p["id"] in r["minds"]]
            self.assertGreaterEqual(len(mine), 3, p["id"])
            for r in mine:
                for key, line, *there in r["stops"]:
                    self.assertTrue(line.strip(), (r["id"], key))
                    self.assertLessEqual({"gate", "heart", "lookout"}, rooms[there[0] if there else p["id"]].get(key, set()), (p["id"], r["id"], key))

    def test_the_river_road_changes_language(self):
        road = next(r for r in DATA["rooms"]["routes"] if r["id"] == "riverroad")
        spoken = [x[2] for x in road["stops"]]
        self.assertEqual(list(dict.fromkeys(spoken)), ["bashkir", "tatar", "russian"])  # each language once, in order
        for _, _, pid, bend in road["stops"]:
            self.assertEqual(len(bend), 3)
            for en in bend:
                for lang, text in ((q["id"], DATA["nature"][en][q["id"]]) for q in DATA["palaces"]):
                    self.assertTrue(clip(lang, text), f"{lang}: {text}")

    def test_conversations(self):
        talks = DATA["rooms"]["talks"]
        self.assertEqual(len(talks), 8)
        for t in talks:
            self.assertEqual({x["who"] for x in t["lines"]}, {"A", "B"}, t["id"])
            for x in t["lines"]:
                for q in DATA["palaces"]:
                    self.assertTrue(x["en"] and x[q["id"]].strip(), t["id"])
                    self.assertTrue(clip(q["id"], x[q["id"]]), f"no recording: {x[q['id']]}")
        self.assertIn("peace", talks[-1]["lines"][-1]["en"].lower())  # the last word is peace

    def test_every_pin_belongs_to_a_perch(self):
        """📍 Perch map: a pin for each Perch that stands somewhere, inside the map, and none left over."""
        pins = DATA["rooms"]["pins"]["pins"]
        own = {x["id"]: x for p in DATA["palaces"] for w in p["wings"] for x in w.get("pook") or []}
        self.assertEqual([k for k in pins if k not in own], [])
        self.assertEqual([k for k in pins if own[k].get("lat") is not None], [], "has its own lat/lon already")
        for k, at in pins.items():
            self.assertTrue(35 <= at[0] <= 62 and 24 <= at[1] <= 90, (k, at))
        real = {x["id"] for p in DATA["palaces"] for w in p["wings"] if not w.get("illustrated") for x in w.get("pook") or []}
        self.assertEqual(sorted(k for k in real if k not in pins and own[k].get("lat") is None), ["sabantuy_field", "yamantau_uraltau"])

    def test_seasons_have_perches_in_every_mind(self):
        def words(p):
            for w in p["wings"]:
                for x in w.get("pook") or []:
                    for r in x["rooms"]:
                        yield from (r["words"] if w.get("illustrated") else [y.get("en") or "" for y in r.get("words_en") or [r]])
                for s in w["stations"]:
                    by = {y["w"]: y.get("en") or "" for y in s["words"] + (s.get("more") or [])}
                    for r in s.get("rooms") or []:
                        yield from (by.get(t, "") for t in r["words"])
        head = lambda en: re.split(r"[,;(]", en.lower())[0].strip()
        self.assertEqual(sorted(m for s in DATA["rooms"]["seasons"] for m in s["months"]), list(range(1, 13)))
        for s in DATA["rooms"]["seasons"]:
            self.assertNotIn(head("spring/source/wellspring"), s["words"])   # шишмә is water, not a season
            self.assertNotIn(head("nut (for a bolt)"), s["words"])           # гайка does not grow on a tree
            for p in DATA["palaces"]:
                self.assertGreaterEqual(sum(head(e) in s["words"] for e in words(p)), 3, (s["id"], p["id"]))

    def test_your_own_perch_stays_in_the_browser(self):
        js = (ROOT / "explorer" / "app.js").read_text(encoding="utf-8")
        own = js[js.index("✍️ Your own Perch: kept"):js.index("🥾 Walk-through mode: Perches")]
        self.assertIn("localStorage", own)
        for way_out in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket"):
            self.assertNotIn(way_out, own)


if __name__ == "__main__":
    unittest.main()
