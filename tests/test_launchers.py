"""The Windows launchers point at files that exist, and .bat files keep Windows line endings."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Launchers(unittest.TestCase):
    def test_targets_exist(self):
        for name in ("run_app.bat", "run_app.ps1", "open_browser_app.bat", "run_captions.bat", "make_shortcuts.ps1"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for path in re.findall(r"(?:tools\\live_subs\\live_subs\.py|web\\bashtat\.html|streamlit_app\.py|requirements\.txt)", text):
                self.assertTrue((ROOT / path.replace("\\", "/")).is_file(), f"{name}: {path}")
            for target in re.findall(r"'([\w.]+\.bat)'", text):
                self.assertTrue((ROOT / target).is_file(), f"{name}: {target}")

    def test_bat_files_use_crlf(self):
        for f in ROOT.glob("*.bat"):
            data = f.read_bytes()
            self.assertNotIn(b"\n", data.replace(b"\r\n", b""), f"{f.name} has bare LF line ends")


if __name__ == "__main__":
    unittest.main()
