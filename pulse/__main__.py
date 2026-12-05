"""Usage: python -m pulse metrics.csv   (CSV columns: date,metric,value)"""
from __future__ import annotations

import sys

from pulse.detect import load_csv, scan
from pulse.explain import explain
from pulse.slack import post


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    anomalies = scan(load_csv(argv[0]))
    if not anomalies:
        print("[pulse] all metrics look normal")
    for a in anomalies:
        post(a, explain(a))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
