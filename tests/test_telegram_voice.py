"""The Telegram bot's audio helper downloads from ElevenLabs only."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "telegram_bot" / "voice.py"


class TelegramVoice(unittest.TestCase):
    def save(self, link):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "link.txt"
            f.write_text(link, encoding="utf-8")
            return subprocess.run([sys.executable, str(SCRIPT), "save", str(f)],
                                  capture_output=True, text=True)

    def test_refuses_other_links(self):
        for link in ("https://example.com/a.mp3", "http://elevenlabsusercontent.com/a.mp3",
                     "https://elevenlabsusercontent.com.example.com/a.mp3", "file:///C:/secret.txt"):
            with self.subTest(link=link):
                r = self.save(link)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("Refused", r.stderr)

    def test_explains_itself_without_arguments(self):
        r = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("voice.py hear", r.stderr)


if __name__ == "__main__":
    unittest.main()
