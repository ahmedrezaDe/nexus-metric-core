# Pulse

Pulse watches your business metrics (revenue, signups, refunds, anything daily) and posts a plain-English note to Slack when one moves far outside its normal range. Self-hosted, one dependency, no database required.

## Demo

Real output on the bundled sample data (60 days, with a refund spike on the last day):

```console
$ python -m pulse.sample metrics.csv
$ python -m pulse metrics.csv
[pulse] (dry run, no SLACK_WEBHOOK_URL) :chart_with_upwards_trend: *refunds* up 308.9% on 2026-03-01
refunds was 36 on 2026-03-01, 308.9% above its usual 9. That is well outside its normal day-to-day range.
```

With a webhook set, the same text lands in your Slack channel as:

> :chart_with_upwards_trend: **refunds** up 308.9% on 2026-03-01
> refunds was 36 on 2026-03-01, 308.9% above its usual 9. That is well outside its normal day-to-day range.

## Quickstart

```bash
pip install -r pulse/requirements.txt
python -m pulse.sample metrics.csv      # 60 days of demo data with a refund spike
python -m pulse metrics.csv             # prints the alert (dry run)
```

Send it to Slack with an incoming webhook ([2-minute setup guide](SLACK_SETUP.md)):

```bash
export SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
python -m pulse metrics.csv
```

Run it daily with cron, e.g. `0 9 * * * cd /opt/pulse && python -m pulse metrics.csv`.

## Run with Docker

One build, then one command per run. Your CSV folder is mounted at `/data`:

```bash
docker build -f pulse/Dockerfile -t pulse .                               # from the repo root
docker run --rm -v "$PWD:/data" pulse metrics.csv                         # dry run
docker run --rm -v "$PWD:/data" -e SLACK_WEBHOOK_URL pulse metrics.csv    # post to Slack
```

No CSV yet? Make the sample one: `docker run --rm -v "$PWD:/data" --entrypoint python pulse -m pulse.sample metrics.csv`. The LLM variables below pass through the same way with `-e`.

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
