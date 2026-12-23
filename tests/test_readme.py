"""README.md and ARCHITECTURE.md: links lead somewhere, and the counts block can be made."""
import re
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import readme_counts  # noqa: E402

PAGES = ("README.md", "ARCHITECTURE.md")


def text(name: str) -> str:
    """The page without fenced code, where # and [] mean something else."""
    return re.sub(r"^```.*?^```", "", (ROOT / name).read_text(encoding="utf-8"), flags=re.S | re.M)


def anchors(name: str) -> set:
    """GitHub's heading ids: lower case, punctuation dropped, spaces to hyphens."""
    heads = re.findall(r"^#{1,6} (.+)$", text(name), flags=re.M)
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in heads}


class Links(unittest.TestCase):
    def test_every_local_link_leads_somewhere(self):
        for page in PAGES:
            for target in re.findall(r"\]\(([^)\s]+)\)", text(page)):
                if re.match(r"https?:", target):
                    continue
                path, _, anchor = unquote(target).partition("#")
                with self.subTest(page=page, target=target):
                    self.assertTrue((ROOT / (path or page)).exists())
                    if anchor and (path or page).endswith(".md"):
                        self.assertIn(anchor, anchors(path or page))

    def test_files_named_in_the_layout_exist(self):
        for name in re.findall(r"`((?:tools|tests|app|docs|net|web|palaces)/[\w./-]+\.\w+)`", text("README.md")):
            if name not in ("app/data/tatar/texts_private.json", "palaces/repaint.json", "palaces/painting_now.html",
                            "palaces/letter_test/index.html"):  # made on the PC, not committed
                with self.subTest(name=name):
                    self.assertTrue((ROOT / name).exists())


class Counts(unittest.TestCase):
    def test_block_has_all_four_minds(self):
        block = readme_counts.block()
        for mind in readme_counts.ICON.values():
            self.assertIn(mind, block)
        self.assertEqual((ROOT / "README.md").read_text(encoding="utf-8").count(readme_counts.START), 1)


if __name__ == "__main__":
    unittest.main()
