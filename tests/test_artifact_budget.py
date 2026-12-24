import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build_artifact as ba


class ShareOut(unittest.TestCase):
    def test_small_needs_are_met_and_the_rest_is_shared_equally(self):
        fit = ba.share_out({"bashkir": [10] * 3, "tatar": [10] * 100, "turkish": [10] * 100, "russian": []}, 330)
        self.assertEqual(fit, {"bashkir": 3, "tatar": 15, "turkish": 15, "russian": 0})

    def test_never_over_the_room(self):
        sizes = {"a": [7, 5, 9, 3] * 20, "b": [4] * 50}
        fit = ba.share_out(sizes, 200)
        self.assertLessEqual(sum(sum(v[:fit[p]]) for p, v in sizes.items()), 200)


if __name__ == "__main__":
    unittest.main()
