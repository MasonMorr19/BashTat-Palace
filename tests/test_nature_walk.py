import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import nature_walk as walk
import build_explorer as bx


class NatureWalk(unittest.TestCase):
    def test_comparison_voices_and_local_only_examples(self):
        import build_usage
        data = json.loads((ROOT / "explorer/data.js").read_text(encoding="utf-8").split("=", 1)[1].rstrip(";\n"))
        self.assertEqual(data["comparisons"], walk.comparisons())
        self.assertEqual(len({r["english"] for r in data["comparisons"]}), 24)
        for row in data["comparisons"]:
            for lang in walk.AUDIO:
                self.assertEqual(data["clips"][lang][row[lang]], bx.clip_key(row[lang]))
        self.assertNotIn("usage", data)
        concepts = set(data["nature"]) | {r["english"] for r in data["comparisons"]}
        for concept, _, _, *forms in build_usage.CASES:
            self.assertIn(concept, concepts)
            self.assertEqual(len(forms), 4)

    def test_lexical_scan_skips_phrases_and_normalizes_legacy_font(self):
        import scan_rus_bash as scout
        self.assertEqual(list(scout.extract("КНИ†ГА ж китап;\nЛЕС м 1. урман;")), [("книга", "китап"), ("лес", "урман")])
        self.assertEqual(list(scout.extract("ЛИСТ м япраљ;")), [("лист", "япраҡ")])
        self.assertEqual(list(scout.extract("БЕЛЬЧОНОК м тейен балаһы")), [])

    def test_rooms_are_parallel_and_progress_is_independent(self):
        data = json.loads((ROOT / "explorer/data.js").read_text(encoding="utf-8").split("=", 1)[1].rstrip(";\n"))
        concepts, places = walk.load()
        self.assertEqual(set(walk.AUDIO), {p["id"] for p in data["palaces"]})
        self.assertEqual(data["nature"], concepts)
        self.assertGreaterEqual(len(concepts), 154)
        self.assertEqual(sum(len(r["words"]) for p in places for r in p["rooms"]), len(concepts))
        ids = set()
        for p in data["palaces"]:
            wings = [w for w in p["wings"] if w.get("illustrated")]
            self.assertEqual([w["id"] for w in wings], list(walk.ROUTES))
            stations = [s for w in wings for s in w["stations"]]
            perches = [x for w in wings for x in w["pook"]]
            self.assertEqual(len(stations), len(places))
            self.assertEqual(len(perches), len(places))
            for place, perch, station in zip(places, perches, stations):
                self.assertEqual(station["id"], f"{p['id']}_{place['walk']}_{place['id']}")
                self.assertNotIn(station["id"], ids)
                ids.add(station["id"])
                self.assertEqual(station["id"], perch["station"])
                self.assertEqual(perch["rooms"], place["rooms"])
                self.assertEqual([r["zoom"] for r in perch["rooms"]], list(walk.ZOOMS))
                self.assertEqual(len(station["words"]), 2 * len(walk.ZOOMS))
                for card in station["words"]:
                    self.assertEqual(card["w"], concepts[card["en"]][p["id"]])
                    lines = data["practiceLines"][p["id"]][card["en"]]
                    self.assertEqual(tuple(lines), walk.dialogue(p["id"], card["w"]))
                    for line in lines:
                        self.assertEqual(data["clips"][p["id"]][line], bx.clip_key(line))
                    self.assertEqual(card["clip"], bx.clip_key(card["w"]))
                    self.assertTrue((ROOT / p["clipBase"] / (card["clip"] + ".mp3")).is_file())

    def test_each_room_has_a_paint_job(self):
        prompts = bx.read("app/data/paint/prompts.json")["items"]
        ids = {x["id"] for x in prompts if x["palace"] == "russian"}
        books = {i for i in ids if i.startswith("russian-book_")}
        self.assertEqual(ids - books, {"russian-" + r["id"] for p in walk.load()[1] for r in p["rooms"]})
        loci = bx.read("app/data/russian/loci.json")
        self.assertEqual(len(books), 8 * sum(len(x["stations"]) for x in loci.values()))

    def test_media_gallery_has_all_tracks_and_resume_skips_finished_work(self):
        import nature_media as media
        words, places = walk.load()
        self.assertEqual(list(media.pending(words)), [])
        items = media.gallery_items(words, places)
        self.assertEqual(media.paint_all.todo(items, None), [])
        for item in items:
            image = walk.SOURCE / "pictures" / (item["id"] + ".jpg")
            self.assertTrue(image.read_bytes().startswith(b"\xff\xd8"), image.name)
            self.assertEqual(len(item["tracks"]), 2)
            for group in item["tracks"].values():
                self.assertEqual({lang for lang, _, _ in group}, set(walk.AUDIO))
                for lang, text, src in group:
                    self.assertEqual(src, "../" + walk.AUDIO[lang] + bx.clip_key(text) + ".mp3")

    def test_graph_connects_each_concept_to_three_other_languages(self):
        graph = bx.read("net/bashtat_net.json")
        links = [e for e in graph["edges"] if e["kind"] == "translation"]
        for en, entry in walk.load()[0].items():
            self.assertEqual({e["b"].split(":")[0] for e in links if e["via"] == en}, {"tt", "tr", "ba"})
