# Connect Pulse to Slack

Pulse posts through a Slack **incoming webhook**: a private URL that drops a message into one channel. It takes about two minutes and needs no bot token or OAuth scopes in your code.

## 1. Create a Slack app

1. Open <https://api.slack.com/apps> and click **Create New App** → **From scratch**.
2. Name it `Pulse`, pick your workspace, and click **Create App**.

## 2. Turn on incoming webhooks

1. In the app's left menu, open **Incoming Webhooks** and switch **Activate Incoming Webhooks** on.
2. Click **Add New Webhook to Workspace** (on newer Slack pages: **Add New Webhook**).
3. Choose the channel for alerts, for example `#metrics`, and click **Allow**.
4. Copy the **Webhook URL**. It looks like `https://hooks.slack.com/services/T000/B000/XXXX`.

If your workspace requires admin approval for apps, Slack will ask an admin to approve it first.

## 3. Test the webhook

```bash
curl -X POST -H 'Content-type: application/json' \
  --data '{"text":"Hello from Pulse"}' \
  "$SLACK_WEBHOOK_URL"
```

Slack answers `ok` and the message appears in the channel.

## 4. Point Pulse at it

```bash
export SLACK_WEBHOOK_URL=https://hooks.slack.com/services/T000/B000/XXXX
python -m pulse metrics.csv
```

With Docker, pass it through: `docker run --rm -e SLACK_WEBHOOK_URL -v "$PWD:/data" pulse metrics.csv`.

## Keep the URL secret

Anyone with the URL can post to your channel. Keep it in an environment variable or a secrets manager, never in git. If it leaks, open the app's **Incoming Webhooks** page, remove that webhook, and add a new one.

## Troubleshooting

| Slack answers | Meaning |
|---|---|
| `invalid_token` / `no_service` | The webhook was removed or the URL is wrong. Create a new one. |
| `channel_is_archived` | The channel was archived. Add a webhook for another channel. |
| `action_prohibited` | A workspace admin restricted posting there. |

Pulse stops with an HTTP error and a non-zero exit code, so cron or your scheduler will report it.
