"""Verify G-G Hearth & Thread against the existing project corpus, not a new translation."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "G-G/06-EXPERIMENTS/hearth-thread"

class HearthThread(unittest.TestCase):
    def test_exact_source_words_and_room_ids(self):
        source = json.loads((ROOT / "app/data/bashkir/pook.json").read_text(encoding="utf-8"))
        rooms = next(p for p in source["pook"] if p["id"] == "ufa_salawat")["rooms"]
        text = (PILOT / "index.html").read_text(encoding="utf-8")
        match = re.search(r"const cards=(\[.*?\]);", text, re.S)
        self.assertIsNotNone(match)
        cards = json.loads(match.group(1))
        self.assertEqual(len(cards), 7)
        self.assertEqual([x["station_id"] for x in cards], ["ufa_salawat:" + r["zoom"] for r in rooms])
        self.assertEqual(len({c["id"] for c in cards}), 7)
        for c, room in zip(cards, rooms):
            self.assertEqual(c["room"], room["room_en"])
            self.assertTrue(any(w["w"] == c["word"] and w["en"] == c["meaning"] and w["src"] == c["source"] for w in room["words_en"]))
            self.assertEqual(c["review"], "project-source; fluent review not asserted")

    @unittest.skipUnless(shutil.which("node"), "Node required for rehearsal logic")
    def test_rehearsal_logic(self):
        result = subprocess.run(["node", "--test", str(PILOT / "test.mjs")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

if __name__ == "__main__":
    unittest.main()
