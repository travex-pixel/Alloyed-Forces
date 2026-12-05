"""Fit a new policy to the rollout data (one reward-weighted update).

Usage:
    uv run python sim/fit_policy.py outputs/<sweep_run>/sweep.json

Reads every candidate's dials and score (half a point for lifting the pipe, one more for
delivering it) and prints the score-weighted mean of the dials: the fitted policy, as
flags for a verification run.
"""

import json
import sys
from pathlib import Path

import numpy as np


def fit(summary: dict) -> dict:
    """Reward-weighted mean of the dials: each rollout counts in proportion to its score."""
    dials = summary["dials"]
    rows = [r for r in summary["rows"] if r["score"] > 0]
    points = np.array([[r[d] for d in dials] for r in rows], dtype=float)
    weights = np.array([r["score"] for r in rows], dtype=float)
    weights = weights / weights.sum()
    mean = weights @ points
    std = np.sqrt(weights @ (points - mean) ** 2)
    return {
        "dials": dials,
        "used": [r["index"] for r in rows],
        "delivered": [r["index"] for r in rows if r["delivered"]],
        "mean": mean.round(4).tolist(),
        "std": std.round(4).tolist(),
    }


def main() -> None:
    path = Path(sys.argv[1])
    summary = json.loads(path.read_text())
    policy = fit(summary)
    path.with_name("policy.json").write_text(json.dumps(policy, indent=1))
    theta, deep, clamp, tilt = policy["mean"]
    print(json.dumps(policy))
    print(f"--set c_theta={theta} --set c_deep={deep} --set c_clamp={clamp} --set c_tilt={tilt}")


if __name__ == "__main__":
    main()
