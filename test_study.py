import tempfile
import unittest
from pathlib import Path

from inspect_trial import detail
from study import LEVELS, compare, run


class StudyTests(unittest.TestCase):
    def test_constant_difference(self):
        rows = [
            {"method": m, "seed": i, "condition": "demo", "score": i + j}
            for i in range(5)
            for j, m in enumerate(("A", "B"))
        ]
        a, b = list(compare(rows, "score"))
        self.assertEqual(a["delta"], 0)
        self.assertEqual((b["low"], b["high"]), (1, 1))

    def test_repeated_run(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            run(2, root)
            first = (root / "trials.csv").read_bytes()
            run(2, root)
            self.assertEqual(first, (root / "trials.csv").read_bytes())

    def test_trace(self):
        self.assertEqual(len({r["method"] for r in detail(0, str(LEVELS[0]))}), 4)
