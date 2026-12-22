import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import nature_walk as walk
import build_explorer as bx


class NatureWalk(unittest.TestCase):
    def test_rooms_are_parallel_and_progress_is_independent(self):
        data = json.loads((ROOT / "explorer/data.js").read_text(encoding="utf-8").split("=", 1)[1].rstrip(";\n"))
        concepts, places = walk.load()
        self.assertEqual(set(walk.AUDIO), {p["id"] for p in data["palaces"]})
        self.assertEqual(data["nature"], concepts)
        self.assertEqual(len(concepts), 36)
        ids = set()
        for p in data["palaces"]:
            wing, = [w for w in p["wings"] if w["id"] == "nature"]
            self.assertEqual(len(wing["stations"]), len(places))
            self.assertEqual(len(wing["pook"]), len(places))
            for place, perch, station in zip(places, wing["pook"], wing["stations"]):
                self.assertNotIn(station["id"], ids)
                ids.add(station["id"])
                self.assertEqual(station["id"], perch["station"])
                self.assertEqual(perch["rooms"], place["rooms"])
                self.assertEqual([r["zoom"] for r in perch["rooms"]], list(walk.ZOOMS))
                self.assertEqual(len(station["words"]), 12)
                for card in station["words"]:
                    self.assertEqual(card["w"], concepts[card["en"]][p["id"]])
                    self.assertEqual(card["clip"], bx.clip_key(card["w"]))
                    self.assertTrue((ROOT / p["clipBase"] / (card["clip"] + ".mp3")).is_file())

    def test_each_room_has_a_paint_job(self):
        prompts = bx.read("app/data/paint/prompts.json")["items"]
        ids = {x["id"] for x in prompts if x["palace"] == "russian"}
        self.assertEqual(ids, {"russian-" + r["id"] for p in walk.load()[1] for r in p["rooms"]})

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
