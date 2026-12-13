import unittest

import numpy as np
from tracking import Tracker, replay, scene


class TrackingTests(unittest.TestCase):
    def test_missing(self):
        t = Tracker()
        t.x[2] = 2
        self.assertEqual(t.step(None)[0], "missing")
        self.assertAlmostEqual(t.x[0], 0.4)

    def test_outlier(self):
        t = Tracker(gate=9.21)
        self.assertEqual(t.step([60, 0])[0], "rejected")
        np.testing.assert_allclose(t.x, 0)

    def test_reset(self):
        t = Tracker(gate=1, recovery=2)
        t.step([12, 12])
        t.step(None)
        self.assertEqual(t.step([11, 11])[0], "reset")
        self.assertEqual(t.streak, 0)
        np.testing.assert_allclose(t.x[:2], [11, 11])

    def test_covariance(self):
        t = Tracker(9.21, 4)
        for _, z, _ in scene(12, 0.15):
            t.step(z)
            np.testing.assert_allclose(t.P, t.P.T, atol=1e-12)
            self.assertGreater(np.linalg.eigvalsh(t.P).min(), 0)

    def test_coupling(self):
        for (p, z, _), (q, w, _) in zip(scene(1, 0), scene(1, 0.5)):
            np.testing.assert_equal(p, q)
            self.assertEqual(z is None, w is None)

    def test_replay(self):
        self.assertEqual(len(list(replay(scene(8, 0.1, 18), "Recover"))), 18)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Tracker().step([np.nan, 1])
