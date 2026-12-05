"""Turn an Anomaly into a short plain-English explanation.

Uses any OpenAI-compatible chat endpoint (Groq, OpenAI, a local llama.cpp server)
when PULSE_LLM_URL is set; otherwise falls back to a clear template sentence.
"""
from __future__ import annotations

import os

import httpx

from pulse.detect import Anomaly


def template(a: Anomaly) -> str:
    return (f"{a.metric} was {a.value:,.0f} on {a.date}, {abs(a.pct_change)}% "
            f"{'above' if a.direction == 'up' else 'below'} its usual {a.baseline:,.0f}. "
            f"That is well outside its normal day-to-day range.")


def explain(a: Anomaly) -> str:
    url = os.getenv("PULSE_LLM_URL")
    if not url:
        return template(a)
    prompt = (
        "You explain business metric changes to a non-technical founder. In 2 short sentences, "
        "say what changed and name 1-2 likely causes worth checking. No jargon.\n"
        f"Metric: {a.metric}\nDate: {a.date}\nValue: {a.value}\n"
        f"Usual value (28-day median): {a.baseline}\nChange: {a.pct_change}%"
    )
    headers = {"Content-Type": "application/json"}
    if key := os.getenv("PULSE_LLM_API_KEY"):
        headers["Authorization"] = f"Bearer {key}"
    try:
        r = httpx.post(url, headers=headers, timeout=20.0, json={
            "model": os.getenv("PULSE_LLM_MODEL", "llama-3.3-70b-versatile"),
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2, "max_tokens": 120,
        })
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:  # never let the LLM block an alert
        print(f"[pulse] LLM unavailable ({e}); using template text")
        return template(a)
