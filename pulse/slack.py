"""Post an alert to a Slack incoming webhook (prints instead when none is set)."""
from __future__ import annotations

import os

import httpx

from pulse.detect import Anomaly


def format_message(a: Anomaly, text: str) -> dict:
    arrow = ":chart_with_upwards_trend:" if a.direction == "up" else ":chart_with_downwards_trend:"
    return {"text": f"{arrow} *{a.metric}* {a.direction} {abs(a.pct_change)}% on {a.date}\n{text}"}


def post(a: Anomaly, text: str, webhook: str | None = None) -> dict:
    payload = format_message(a, text)
    webhook = webhook or os.getenv("SLACK_WEBHOOK_URL")
    if not webhook:
        print(f"[pulse] (dry run, no SLACK_WEBHOOK_URL) {payload['text']}")
        return payload
    httpx.post(webhook, json=payload, timeout=10.0).raise_for_status()
    return payload
