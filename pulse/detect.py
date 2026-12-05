"""Anomaly detection on daily business metrics (revenue, signups, refunds, ...).

Uses a robust z-score of the latest value against a trailing window
(median and MAD), so a few earlier spikes don't hide a new one.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from statistics import median


@dataclass
class Anomaly:
    metric: str
    date: str
    value: float
    baseline: float
    pct_change: float
    score: float

    @property
    def direction(self) -> str:
        return "up" if self.value > self.baseline else "down"


def load_csv(path: str) -> dict[str, list[tuple[str, float]]]:
    """Read a CSV with columns date,metric,value into {metric: [(date, value), ...]} sorted by date."""
    series: dict[str, list[tuple[str, float]]] = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            series.setdefault(row["metric"], []).append((row["date"], float(row["value"])))
    for points in series.values():
        points.sort(key=lambda p: p[0])
    return series


def check_latest(metric: str, points: list[tuple[str, float]], window: int = 28,
                 threshold: float = 3.5) -> Anomaly | None:
    """Return an Anomaly if the latest point is far from the trailing window, else None."""
    if len(points) < 8:
        return None
    history = [v for _, v in points[-(window + 1):-1]]
    date, value = points[-1]
    base = median(history)
    mad = median(abs(v - base) for v in history) or 1e-9
    score = 0.6745 * (value - base) / mad
    if abs(score) < threshold:
        return None
    pct = (value - base) / base * 100 if base else float("inf")
    return Anomaly(metric, date, value, base, round(pct, 1), round(score, 2))


def scan(series: dict[str, list[tuple[str, float]]], **kw) -> list[Anomaly]:
    found = [check_latest(m, pts, **kw) for m, pts in series.items()]
    return [a for a in found if a]
