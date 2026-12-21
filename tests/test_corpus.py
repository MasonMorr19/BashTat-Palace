"""📚 Text hunt: tools/corpus.py, the /corpus endpoint and the private-text guard in push_recordings."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import corpus as C  # noqa: E402
import push_recordings as P  # noqa: E402

TUKAY = """# Туган тел

И туган тел, и матур тел, әткәм-әнкәмнең теле! Дөньяда күп нәрсә белдем син туган тел аркасында. 12

Иң элек бу тел белән әнкәм бишектә көйләгән. This line is English and is dropped here.
"""


class CorpusTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.old = (C.CORPUS, C.DATA, C.HUNT)
        C.CORPUS, C.DATA, C.HUNT = self.tmp / "corpus", self.tmp / "data", self.tmp / "hunt"
        for p in C.PALACES:
            (C.DATA / p).mkdir(parents=True)

    def tearDown(self):
        C.CORPUS, C.DATA, C.HUNT = self.old
        shutil.rmtree(self.tmp)

    def test_sentences(self):
        s = C.sentences(TUKAY, "tatar")
        self.assertEqual(s[0], "И туган тел, и матур тел, әткәм-әнкәмнең теле!")
        self.assertEqual(len(s), 3)                      # heading, page number and English dropped
        self.assertFalse(any("English" in x for x in s))

    def test_open_and_private_go_to_different_files(self):
        C.add(None, "tatar", "Туган тел", "Тукай 1909, public domain", "open", "open", text=TUKAY)
        C.add(None, "tatar", "My book", "", "private", "private", text=TUKAY.replace("Туган", "Безнең"))
        with self.assertRaises(ValueError):
            C.add(None, "tatar", "No source", "", "open", "open", text=TUKAY)
        rep = C.build(quiet=True)
        self.assertEqual(rep[("tatar", "open")], (1, 3))
        self.assertEqual(rep[("tatar", "private")], (1, 3))
        pub = json.loads((C.DATA / "tatar" / "texts.json").read_text(encoding="utf-8"))
        self.assertTrue(all("Безнең" not in s for s, _ in pub["sentences"]))   # private text never in the public file
        self.assertTrue((C.HUNT / "tatar-unknown.tsv").is_file())
        self.assertEqual(C.check(), [])

    def test_private_clips_are_kept_back(self):
        mine, theirs = self.tmp / "mine", self.tmp / "theirs"
        mine.mkdir()
        theirs.mkdir()
        for k in ("aaa", "bbb"):
            (mine / f"{k}.mp3").write_bytes(k.encode())
        (mine / "index.json").write_text(json.dumps({"aaa": "x", "bbb": "y"}), encoding="utf-8")
        self.assertEqual(P.new_clips(mine, theirs, {"bbb"}), ["aaa.mp3"])


class RepoTextsTest(unittest.TestCase):
    def test_gitignore_keeps_private_texts_home(self):
        ign = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for line in ("corpus/private/", "app/data/*/texts_private.json", "hunt/"):
            self.assertIn(line, ign)

    def test_open_texts_match(self):
        self.assertEqual(C.check(), [])


if __name__ == "__main__":
    unittest.main()
