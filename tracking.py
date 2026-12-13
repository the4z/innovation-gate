"""Planar constant-velocity filtering with intermittent position measurements."""

from dataclasses import dataclass, field

import numpy as np

DT = 0.2
SIGMA = 0.65
H = np.eye(2, 4)
F = np.eye(4)
F[:2, 2:] = DT * np.eye(2)
G = np.vstack((np.eye(2) * DT**2 / 2, np.eye(2) * DT))
R = SIGMA**2 * np.eye(2)


@dataclass
class Tracker:
    gate: float = np.inf
    recovery: int = 0
    accel_std: float = 0.65
    x: np.ndarray = field(default_factory=lambda: np.zeros(4))
    P: np.ndarray = field(default_factory=lambda: np.diag([1.0, 1.0, 4.0, 4.0]))
    streak: int = 0

    def step(self, z):
        """Predict once. Missing fixes do not count toward a rejection streak."""
        self.x = F @ self.x
        self.P = F @ self.P @ F.T + self.accel_std**2 * (G @ G.T)
        if z is None:
            return "missing", np.nan
        z = np.asarray(z, dtype=float)
        if z.shape != (2,) or not np.isfinite(z).all():
            raise ValueError("expected a finite XY fix")
        innovation = z - H @ self.x
        S = H @ self.P @ H.T + R
        nis = float(innovation @ np.linalg.solve(S, innovation))
        if nis > self.gate:
            self.streak += 1
            if not self.recovery or self.streak < self.recovery:
                return "rejected", nis
            # Discard velocity confidence after sustained mismatch.
            self.x = np.r_[z, 0.0, 0.0]
            self.P = np.diag([SIGMA**2, SIGMA**2, 9.0, 9.0])
            self.streak = 0
            return "reset", nis
        self.streak = 0
        K = np.linalg.solve(S, H @ self.P).T
        self.x += K @ innovation
        residual = np.eye(4) - K @ H
        self.P = residual @ self.P @ residual.T + K @ R @ K.T
        return "used", nis


def scene(seed, rate, n=240):
    if not 0 <= rate <= 1 or n < 1:
        raise ValueError("invalid contamination rate or horizon")
    rng = np.random.default_rng(seed)
    state = np.array([0.0, 0.0, 1.2, 0.3])
    for i in range(n):
        accel = rng.normal(0, 0.32, 2)
        if 88 <= i < 98:
            accel += (-1.35, 1.1)
        if 155 <= i < 165:
            accel += (1.4, -1.25)
        state = F @ state + G @ accel
        fix = state[:2] + rng.normal(0, SIGMA, 2)
        bad = rng.random() < rate
        jump = rng.normal(0, 9, 2)
        missing = rng.random() < 0.1 or 82 <= i < 96
        yield (
            state[:2].copy(),
            None if missing else fix + bad * jump,
            bad and not missing,
        )


MODES = {
    "Plain": (np.inf, 0),
    "Strict": (5.99, 0),
    "Wide": (9.21, 0),
    "Recover": (9.21, 4),
}


def replay(data, mode):
    model = Tracker(*MODES[mode])
    for truth, z, bad in data:
        action, nis = model.step(z)
        yield truth, model.x[:2].copy(), action, nis, bad


def trial(seed, rate):
    data = list(scene(seed, rate))
    for name in MODES:
        records = list(replay(data, name))
        err = np.array([np.linalg.norm(t - x) for t, x, *_ in records])
        yield (
            name,
            {
                "rmse": np.sqrt(np.mean(err**2)),
                "p95": np.percentile(err, 95),
                "peak": max(err),
                "false_reject": sum(
                    a == "rejected" and not b for _, _, a, _, b in records
                ),
                "bad_used": sum(
                    a in ("used", "reset") and b for _, _, a, _, b in records
                ),
                "resets": sum(a == "reset" for _, _, a, *_ in records),
            },
        )
