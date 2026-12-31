"""Synthetic payment review. No bank or payment network is contacted."""

import math
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

LIMITS = {
    "amount": (1, 200000),
    "usual": (1, 200000),
    "attempts": (1, 100),
    "new_device": (0, 1),
    "hour": (0, 23),
}
LABELS = ["Amount relative to usual", "Recent attempts", "New device", "Night hours"]


def features(row):
    values = []
    for key, (low, high) in LIMITS.items():
        value = float(row[key])
        if not low <= value <= high or (
            key not in ("amount", "usual") and not value.is_integer()
        ):
            raise ValueError(f"{key} must be between {low} and {high}")
        values.append(value)
    amount, usual, attempts, device, hour = values
    return [math.log1p(amount / usual), math.log1p(attempts), device, int(hour < 6)]


def simulate(n=6000):
    rng = np.random.default_rng(42)
    ratio = rng.lognormal(0, 1.2, n)
    attempts = rng.poisson(1.4, n) + 1
    device = rng.binomial(1, 0.14, n)
    night = rng.binomial(1, 0.18, n)
    x = np.column_stack([np.log1p(ratio), np.log1p(attempts), device, night])
    logits = x @ [1.55, 1.8, 2.0, 0.9] - 7.3
    return x, rng.binomial(1, 1 / (1 + np.exp(-logits)))


X, y = simulate()
model = make_pipeline(StandardScaler(), LogisticRegression()).fit(X[:4500], y[:4500])
heldout = model.predict_proba(X[4500:])[:, 1]


def analyze(data):
    threshold = float(data["threshold"])
    if not 0.01 <= threshold <= 0.99:
        raise ValueError("Threshold must be between 0.01 and 0.99")
    rows = data["payments"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 200:
        raise ValueError("Supply 1 to 200 payments")
    matrix = [features(row) for row in rows]
    scores = model.predict_proba(matrix)[:, 1]
    impacts = model[0].transform(matrix) * model[1].coef_[0]
    queue = []
    for i, (score, weights) in enumerate(zip(scores, impacts)):
        reason = int(weights.argmax())
        label = (
            f"{LABELS[reason]} ({weights[reason]:+.2f})"
            if weights[reason] > 0
            else "No positive contribution"
        )
        queue.append(
            [
                i + 1,
                rows[i]["amount"],
                round(float(score) * 100, 2),
                "Review" if score >= threshold else "Monitor",
                label,
            ]
        )
    queue.sort(key=lambda r: -r[2])
    flags = heldout >= threshold
    truth = y[4500:]
    metrics = {
        "Review": int(sum(scores >= threshold)),
        "Test precision": f"{precision_score(truth, flags, zero_division=0):.1%}",
        "Test recall": f"{recall_score(truth, flags, zero_division=0):.1%}",
        "Average precision": round(float(average_precision_score(truth, heldout)), 3),
    }
    shift = abs(model[0].transform(matrix).mean(axis=0))
    note = (
        "Batch too small for a drift screen."
        if len(rows) < 30
        else (
            "Mean shift above 1 training SD: "
            + (", ".join(k for k, v in zip(LABELS, shift) if v > 1) or "none")
        )
    )
    return {
        "metrics": metrics,
        "columns": ["Row", "₹", "Score %", "Action", "Top log-odds contribution"],
        "rows": queue,
        "note": f"{note} Metrics use 1,500 synthetic holdout payments. Demo only.",
    }
