from pulse import sample
from pulse.__main__ import main
from pulse.detect import load_csv, scan
from pulse.slack import format_message
from pulse.explain import template


def test_catches_refund_spike_only(tmp_path, monkeypatch):
    monkeypatch.delenv("SLACK_WEBHOOK_URL", raising=False)
    monkeypatch.delenv("PULSE_LLM_URL", raising=False)
    path = tmp_path / "m.csv"
    sample.write(str(path))

    found = scan(load_csv(str(path)))
    assert [a.metric for a in found] == ["refunds"]
    a = found[0]
    assert a.direction == "up" and a.pct_change > 200

    msg = format_message(a, template(a))["text"]
    assert "refunds" in msg and "above its usual" in msg
    assert main([str(path)]) == 0
