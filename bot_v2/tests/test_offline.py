"""Offline smoke test for bot_v2 (no network, no keys). Run:  python -m bot_v2.tests.test_offline
(also works under pytest)."""
from __future__ import annotations

import asyncio
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bot_v2 import calibrate  # noqa: E402

POST = {
    "id": 1, "title": "Will X happen by 2027-02-01?",
    "question": {"id": 1, "type": "binary", "title": "Will X happen by 2027-02-01?",
                 "description": "bg", "resolution_criteria": "Yes if X.", "fine_print": "",
                 "scheduled_close_time": "2027-01-20T00:00:00Z", "scheduled_resolve_time": "2027-02-01T00:00:00Z"},
}
AS_OF = datetime(2027, 1, 5, tzinfo=timezone.utc)


def test_parse():
    assert calibrate.parse_pct("blah Probability: 12%\n...Probability: **34.5%**") == 0.345
    assert calibrate.parse_pct("Prior: 20%", "Prior") == 0.2
    assert calibrate.parse_pct("no number") is None
    assert calibrate.parse_pct("Probability: 140%") is None


def test_aggregate_rules():
    # agreeing samples + good research: moves well toward the inside view
    a = calibrate.aggregate(0.3, [0.8, 0.85, 0.82, 0.78, 0.8], True, True)
    assert a["w_inside"] == 0.8 and 0.6 < a["p"] < 0.8
    # disagreeing samples: stays nearer the prior
    b = calibrate.aggregate(0.3, [0.1, 0.9, 0.5, 0.2, 0.85], True, False)
    assert b["w_inside"] < 0.6 and abs(b["p"] - 0.3) < abs(a["p"] - 0.3)
    # thin research: weaker move and tighter clamp
    c = calibrate.aggregate(0.02, [0.01, 0.01, 0.01], False, False)
    assert c["p"] >= calibrate.THIN_CLAMP[0]
    # no inside samples -> the prior
    d = calibrate.aggregate(0.4, [], True, False)
    assert math.isclose(d["p"], 0.4, rel_tol=1e-6)
    # prior is anchored toward the global rate
    assert calibrate.combine_prior([0.5]) < 0.5
    assert calibrate.combine_prior([]) == calibrate.GLOBAL_YES_RATE


def test_forecast_binary_with_fake_llm():
    from bot_v2 import forecast as f

    calls = []

    async def fake_ask(model, prompt):
        calls.append(model)
        if "OUTSIDE VIEW" in prompt:
            assert "Research gathered" not in prompt  # outside view must not see the news
            return "reference class ... Prior: 30%"
        assert "Today is 2027-01-05" in prompt
        return "evidence ... Probability: 40%"

    f._ask = fake_ask
    f._main = lambda: type("M", (), {"SOURCE_EXTRACT_MARKER": "=== RESOLUTION SOURCE PAGE EXTRACT"})
    out = asyncio.run(f.forecast_binary(POST, AS_OF, "x" * 1000))
    assert 0.03 <= out["p"] <= 0.97 and len(calls) == len(f.OUTSIDE_MODELS) + len(f.INSIDE_PLAN)
    json.dumps(out)  # must be JSON-serialisable for run_eval's cache


if __name__ == "__main__":
    test_parse()
    test_aggregate_rules()
    test_forecast_binary_with_fake_llm()
    print("bot_v2 offline tests passed")
