"""#216 B. Deterministic input only, independent of the browser replay."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from font_transfer import initial_transfer


class FontTransfer(unittest.TestCase):
    def test_integer_boundary(self):
        for size, expected in [(204800, "pass"), (204801, "over")]:
            with self.subTest(bytes=size):
                actual = initial_transfer([("network", size)])
                self.assertEqual(actual, (size, expected))

    def test_unsupported_or_partial_network_evidence_never_passes(self):
        for row in [("cache", 0), ("missing", None), ("network", 0),
                    ("network", -1), ("network", 204800.1), ("network", True)]:
            with self.subTest(row=row):
                self.assertEqual(initial_transfer([("network", 100), row]), (None, "unverified"))
        self.assertEqual(initial_transfer([]), (None, "unverified"))
        self.assertEqual(initial_transfer([("confirmed-zero", 0)]), (0, "pass"))
        self.assertEqual(initial_transfer([("network", 200000), ("network", 4801),
                                           ("unrequested", None)]), (204801, "over"))


if __name__ == "__main__":
    unittest.main()
