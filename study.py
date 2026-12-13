"""Paired Monte Carlo study. Run from this directory with Python 3.11+."""

import argparse
import csv
from pathlib import Path

import numpy as np
from tracking import trial

LEVELS = [0, 0.02, 0.08, 0.16]
RUNS = 96
OUTCOME = "rmse"


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def compare(rows, metric):
    """Paired bootstrap of the difference in means, resampling whole seeds."""
    groups = {}
    for r in rows:
        if r[metric] is not None:
            groups.setdefault(r["method"], {})[r["seed"]] = float(r[metric])
    if not groups:
        return
    baseline = next(iter(groups.values()))
    for name, values in groups.items():
        seeds = sorted(values.keys() & baseline.keys())
        x = np.array([values[s] for s in seeds])
        delta = x - np.array([baseline[s] for s in seeds])
        rng = np.random.default_rng(2026)
        sampled = np.concatenate(
            [rng.choice(delta, size=(100, len(x))).mean(axis=1) for _ in range(20)]
        )
        lo, hi = np.percentile(sampled, [2.5, 97.5])
        yield {
            "condition": rows[0]["condition"],
            "method": name,
            "metric": metric,
            "n": len(x),
            "mean": x.mean(),
            "median": np.median(x),
            "delta": delta.mean(),
            "low": lo,
            "high": hi,
        }


def run(count, out, first=0):
    if count < 1 or first < 0:
        raise ValueError("invalid seed range")
    out.mkdir(parents=True, exist_ok=True)
    full, summary = [], []
    for level in LEVELS:
        rows = [
            dict(condition=level, seed=i, method=name, **measurements)
            for i in range(first, first + count)
            for name, measurements in trial(i, level)
        ]
        full.extend(rows)
        for metric in list(rows[0])[3:]:
            summary.extend(compare(rows, metric))
    write_rows(out / "trials.csv", full)
    write_rows(out / "summary.csv", summary)
    print(f"{len(full)} evaluations written to {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=RUNS, help="seeds per condition")
    parser.add_argument("--first", type=int, default=0)
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    run(args.runs, args.out, args.first)
