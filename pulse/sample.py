"""Write 60 days of synthetic revenue/signups/refunds with a refund spike on the last day."""
from __future__ import annotations

import csv
import random
import sys
from datetime import date, timedelta


def write(path: str, days: int = 60, seed: int = 7) -> None:
    rnd = random.Random(seed)
    start = date(2026, 1, 1)
    base = {"revenue": 12000, "signups": 140, "refunds": 9}
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "metric", "value"])
        for i in range(days):
            d = (start + timedelta(days=i)).isoformat()
            for m, b in base.items():
                v = b * rnd.uniform(0.9, 1.1)
                if m == "refunds" and i == days - 1:
                    v = b * 4  # the anomaly Pulse should catch
                w.writerow([d, m, round(v, 2)])


if __name__ == "__main__":
    write(sys.argv[1] if len(sys.argv) > 1 else "sample_metrics.csv")
