"""Adapter: the CURRENT live bot (main.py) in leak-aware backtest mode, for spring_eval/run_eval.py.

forecast(post, as_of) -> {"p": float} or {"cdf": [...]}. Never posts. main.AS_OF = as_of makes the
prompt date and all research sources stop at as_of (news date filters, archive.org snapshots, no
prediction markets). Same models as tools/backtest_raw.py (free Gemini/Gemma; gemini-3.5-flash and
Groq are left to the live bot). Set SPRING_EVAL_LIVE_MODELS=1 to use the live ensemble instead.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
os.environ.setdefault("DISABLE_AIOHTTP_TRANSPORT", "True")

import main as bot_main  # noqa: E402
from forecasting_tools import BinaryQuestion, DiscreteQuestion, GeneralLlm, NumericQuestion  # noqa: E402

_BOT = None


def _bot():
    global _BOT
    if _BOT is None:
        b = bot_main.FallTemplateBot2026(
            research_reports_per_question=1, predictions_per_research_report=3,
            publish_reports_to_metaculus=False, folder_to_save_reports_to=None,
            skip_previously_forecasted_questions=False,
            llms={"default": GeneralLlm(model="gemini/gemma-4-31b-it", temperature=0.3, timeout=120, allowed_tries=8),
                  "summarizer": "gemini/gemini-3.1-flash-lite", "researcher": "free-sources",
                  "parser": "gemini/gemini-3.1-flash-lite"},
        )
        if os.environ.get("SPRING_EVAL_LIVE_MODELS") != "1":
            import llm_guard
            b.ENSEMBLE_MODELS = ("gemini/gemma-4-31b-it", "gemini/gemini-3.1-flash-lite", "gemini/gemma-4-31b-it")
            b._forecaster = llm_guard.GuardedForecaster(fallbacks=("gemini/gemini-3.1-flash-lite",))
            bot_main.HELPER_FALLBACK_MODEL = "gemini/gemma-4-31b-it"
        _BOT = b
    return _BOT


async def forecast(post: dict, as_of: datetime) -> dict:
    t = post["question"]["type"]
    cls = {"binary": BinaryQuestion, "numeric": NumericQuestion, "discrete": DiscreteQuestion}[t]
    q = cls.from_metaculus_api_json(post)
    bot_main.AS_OF = as_of
    try:
        rep = await _bot().forecast_question(q)
    finally:
        bot_main.AS_OF = None
    pred = rep.prediction
    if t == "binary":
        return {"p": float(pred)}
    return {"cdf": [float(pc.percentile) for pc in pred.cdf]}
