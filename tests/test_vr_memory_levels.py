"""Words to touch, hear and taste: the words match the net, every file exists, and nothing claims to be real when it is not."""
import json
import re
import shutil
import subprocess
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VR = ROOT / "app" / "vr-expanding-world"
LEVELS = VR / "memory-levels"
NODE = shutil.which("node")


def from_node(code):
    run = subprocess.run([NODE, "-e", "globalThis.self=globalThis;" + code], cwd=LEVELS, capture_output=True, text=True, encoding="utf-8")
    if run.returncode:
        raise AssertionError(run.stderr[-2000:])
    return json.loads(run.stdout)


class MemoryLevels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        nodes = json.loads((ROOT / "net" / "bashtat_net.json").read_text(encoding="utf-8"))["nodes"]
        cls.net = {n["id"]: n.get("gloss", "") for n in nodes}

    @unittest.skipUnless(NODE, "Node is not installed")
    def test_table_words_files_and_sounds(self):
        data = from_node("require('./senses.js');require('./things.js');require('../public-speech.js');require('../real-speech.js');"
                         "const has=(l,w)=>!!(REAL_SPEECH[l]?.[w]||PUBLIC_SPEECH[l]?.[w]);"
                         "console.log(JSON.stringify({things:WORD_TABLE,kinds:Senses.kinds,surfaces:Senses.surfaces,voiced:WORD_TABLE.filter(x=>x.lang!=='tl'&&has(x.lang,x.word)).length}))")
        things = data["things"]
        self.assertEqual({x["lang"] for x in things} | {l for x in things for l, _ in x.get("also", [])}, {"ba", "tt", "tr", "ru", "tl"})
        self.assertEqual(data["voiced"], sum(x["lang"] != "tl" for x in things))  # only kulintang still waits for a voice
        for x in things:
            with self.subTest(x["id"]):
                self.assertTrue(unicodedata.is_normalized("NFC", x["word"]))
                head = re.split(r"[ (]", x["gloss"])[0]
                for lang, word in [(x["lang"], x["word"]), *x.get("also", [])]:
                    if lang != "tl":  # the net has no Tagalog yet
                        self.assertIn(head, self.net[f"{lang}:{word}"])
                if x["model"][0] != "@":
                    self.assertTrue((VR / "physical" / x["model"]).is_file())
                self.assertIn(x["feel"][0], data["surfaces"])
                self.assertTrue(x["real"])
                for kind in ("hear", "taste"):
                    if kind in x:
                        sound, words, film, credit = x[kind]
                        self.assertIn(sound, data["kinds"])
                        self.assertIn("Computer-made", credit)
                        for name in ([f"{film}.mp4", f"{film}.webm"] if film else [f"{x['id']}.jpg"]):
                            self.assertTrue((LEVELS / "media" / name).is_file(), name)

    def test_walks_are_drafts_with_checked_words(self):
        for name in ("ba-ufa-tree-study", "tl-market-water-jar"):
            with self.subTest(name):
                level = json.loads((LEVELS / name / "level-draft.json").read_text(encoding="utf-8"))
                anchor, page = level["anchors"][0], (LEVELS / name / "index.html").read_text(encoding="utf-8")
                self.assertEqual(level["gates"]["linguistic"], "pending")
                self.assertTrue(all(s["text"] and (s.get("credit") or not s.get("audio")) for s in level["lesson"]["inspect"]["senses"]))
                self.assertNotRegex(page, r'src="https?:')
                self.assertIn((LEVELS / "senses.js").read_text(encoding="utf-8").strip()[:400], page)
                if anchor.get("net_id"):
                    self.assertIn(anchor["target_sense"], self.net[anchor["net_id"]])

    def test_the_app_opens_it_and_saves_it_offline(self):
        page, worker = ((VR / f).read_text(encoding="utf-8") for f in ("index.html", "sw.js"))
        self.assertIn('src="memory-levels/senses.js"', page)
        self.assertIn('src="word-senses.js"', page)
        cache = re.search(r'CACHE="([^"]+)"', worker)[1]
        self.assertIn(f"EXPECTED='{cache}'", (VR / "offline-cache.js").read_text(encoding="utf-8"))
        if NODE:
            line = worker[worker.index("URLS.push('./word-senses.js'"):].split("\nself.", 1)[0]
            for url in from_node("const URLS=[];" + line + "console.log(JSON.stringify(URLS))"):
                self.assertTrue((VR / url).exists(), url)

    @unittest.skipUnless((ROOT / ".git").exists(), "Not a Git checkout")
    def test_small_media_is_really_in_the_repository(self):
        run = subprocess.run(["git", "ls-files", str(LEVELS)], cwd=ROOT, capture_output=True, text=True)
        kept = {Path(p).name for p in run.stdout.splitlines()}
        for path in [*LEVELS.glob("media/*"), *LEVELS.glob("voices/tl/*")]:
            self.assertIn(path.name, kept)


if __name__ == "__main__":
    unittest.main()
