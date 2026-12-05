# Pulse

Pulse watches your business metrics (revenue, signups, refunds, anything daily) and posts a plain-English note to Slack when one moves far outside its normal range. Self-hosted, one dependency, no database required.

## Quickstart

```bash
pip install -r pulse/requirements.txt
python -m pulse.sample metrics.csv      # 60 days of demo data with a refund spike
python -m pulse metrics.csv             # prints the alert (dry run)
```

Send it to Slack by creating an [incoming webhook](https://api.slack.com/messaging/webhooks):

```bash
export SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
python -m pulse metrics.csv
```

Run it daily with cron, e.g. `0 9 * * * cd /opt/pulse && python -m pulse metrics.csv`.

## Your data

A CSV with `date,metric,value` rows, one row per metric per day:

```csv
date,metric,value
2026-03-01,revenue,12450
2026-03-01,signups,151
2026-03-01,refunds,36
```

## How it decides

For each metric, Pulse compares the latest day with the previous 28 days using a robust z-score (median and MAD), so earlier one-off spikes don't hide a new one. A score beyond 3.5 triggers an alert.

## Plain-English explanations (optional)

Without an LLM, Pulse writes a clear template sentence. To get a short explanation with likely causes, point it at any OpenAI-compatible endpoint (Groq, OpenAI, or a local llama.cpp server):

```bash
export PULSE_LLM_URL=https://api.groq.com/openai/v1/chat/completions
export PULSE_LLM_API_KEY=...
export PULSE_LLM_MODEL=llama-3.3-70b-versatile
```

If the LLM call fails, the alert still goes out with the template text.

## Test

```bash
pip install pytest && python -m pytest tests
```
