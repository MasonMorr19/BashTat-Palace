"""Regression tests using disposable local paths. No network or personal files."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import bridge


class Packet(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.src = self.root / 'source'
        self.dst = self.root / 'target'
        self.src.mkdir()
        (self.src / 'demo.txt').write_bytes(b'G-G')
        bridge.write_receipt(self.src, bridge.inventory(self.src))
        out = contextlib.redirect_stdout(io.StringIO())
        out.__enter__()
        self.addCleanup(out.__exit__, None, None, None)

    def test_copy_and_refuse_replacement(self):
        bridge.transfer(self.src, self.dst)
        self.assertEqual(bridge.verify(self.src), bridge.verify(self.dst))
        with self.assertRaises(FileExistsError):
            bridge.transfer(self.src, self.dst)

    def test_tampering(self):
        (self.src / 'demo.txt').write_bytes(b'G-X')
        with self.assertRaises(ValueError):
            bridge.transfer(self.src, self.dst)
        self.assertFalse(self.dst.exists())

    def test_extra_files(self):
        (self.src / 'extra').touch()
        with self.assertRaises(ValueError):
            bridge.verify(self.src)

    def test_missing_files(self):
        (self.src / 'demo.txt').unlink()
        with self.assertRaises(ValueError):
            bridge.verify(self.src)

    def test_refuse_nested(self):
        with self.assertRaises(ValueError):
            bridge.transfer(self.src, self.src / 'copy')

    def test_refuse_link(self):
        file = self.src / 'demo.txt'
        try:
            (self.src / 'linked').symlink_to(file)
        except OSError:
            self.skipTest('Links unavailable')
        with self.assertRaises(ValueError):
            bridge.inventory(self.src)


if __name__ == '__main__':
    unittest.main()
