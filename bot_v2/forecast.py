"""bot_v2: alternative Metaculus forecaster for Spring 2027 (evaluated by spring_eval/run_eval.py).

    async def forecast(post: dict, as_of: datetime) -> {"p": float} | {"cdf": [...]}

Binary (the part that changed, see README):
  1. Research: the current bot's leak-aware research pipeline (main.py, imported, not copied), plus
     AskNews news search when ASKNEWS_* keys exist (date-filtered to before as_of).
  2. Outside view: 2 samples that see only the question (no news) and give a reference-class prior.
  3. Inside view: 5 samples, 3 framings x 2 models, each reads the research and the prior and must
     name the dated evidence that justifies moving away from the prior.
  4. bot_v2.calibrate.aggregate: median of the inside samples in log-odds, weighted against the prior;
     the weight grows only with agreement and substantive research.
Numeric / discrete: unchanged from the current bot (same pipeline, same models), so the comparison
isolates the binary changes.

Models: free Gemini tier only (gemma-4-31b-it, gemini-3.1-flash-lite). gemini-3.5-flash and Groq are
left to the live bot (tiny free caps). Nothing here posts to Metaculus.
"""
from __future__ import annotations

import asyncio
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DISABLE_AIOHTTP_TRANSPORT", "True")

from bot_v2 import calibrate  # noqa: E402

logger = logging.getLogger("bot_v2")

GEMMA = "gemini/gemma-4-31b-it"
LITE = "gemini/gemini-3.1-flash-lite"
OUTSIDE_MODELS = (GEMMA, LITE)
# (model, framing) for the inside-view samples
INSIDE_PLAN = (
    (GEMMA, "standard"),
    (LITE, "standard"),
    (GEMMA, "premortem"),
    (LITE, "premortem"),
    (GEMMA, "statusquo"),
)
LIVE_WINDOW_HOURS = 6  # as_of this close to now = live mode (may use prediction markets etc.)

_BOT = None
_LLM = None


def _main():
    import main as bot_main  # the current bot module (research pipeline, AS_OF switch)
    return bot_main


def _bot():
    """The current bot object, configured exactly like spring_eval/adapters/current.py (backtest-safe
    free models), used for research and for numeric/discrete questions."""
    global _BOT
    if _BOT is None:
        bot_main = _main()
        import llm_guard
        from forecasting_tools import GeneralLlm
        b = bot_main.FallTemplateBot2026(
            research_reports_per_question=1, predictions_per_research_report=3,
            publish_reports_to_metaculus=False, folder_to_save_reports_to=None,
            skip_previously_forecasted_questions=False,
            llms={"default": GeneralLlm(model=GEMMA, temperature=0.3, timeout=120, allowed_tries=8),
                  "summarizer": LITE, "researcher": "free-sources", "parser": LITE},
        )
        b.ENSEMBLE_MODELS = (GEMMA, LITE, GEMMA)
        b._forecaster = llm_guard.GuardedForecaster(fallbacks=(LITE,))
        bot_main.HELPER_FALLBACK_MODEL = GEMMA
        _BOT = b
    return _BOT


def _llm():
    """Sampling LLM for the binary samples: higher temperature for independent samples, same
    throttling / retry / daily-cap bookkeeping as the current bot (llm_guard)."""
    global _LLM
    if _LLM is None:
        import llm_guard
        _LLM = llm_guard.GuardedForecaster(primary=GEMMA, fallbacks=(LITE,), temperature=0.7)
    return _LLM


async def _ask(model: str, prompt: str) -> str:
    return await _llm().invoke_specific(model, prompt)


def _is_live(as_of: datetime) -> bool:
    return abs((datetime.now(timezone.utc) - as_of).total_seconds()) < LIVE_WINDOW_HOURS * 3600


def _parse_time(s) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def _question_block(post: dict, as_of: datetime) -> str:
    q = post["question"]
    close = _parse_time(q.get("scheduled_close_time") or post.get("scheduled_close_time"))
    res = _parse_time(q.get("scheduled_resolve_time") or post.get("scheduled_resolve_time"))
    days = lambda t: f"{(t - as_of).total_seconds() / 86400:.0f} days from today" if t else "unknown"
    return (
        f"Question: {q.get('title') or post.get('title')}\n\n"
        f"Background:\n{(q.get('description') or '')[:3000]}\n\n"
        f"Resolution criteria:\n{(q.get('resolution_criteria') or '')[:2500]}\n\n"
        f"Fine print:\n{(q.get('fine_print') or '')[:1500]}\n\n"
        f"Today is {as_of.strftime('%Y-%m-%d')}. Forecasting closes {close.strftime('%Y-%m-%d') if close else '?'} "
        f"({days(close)}); scheduled resolution {res.strftime('%Y-%m-%d') if res else '?'} ({days(res)})."
    )


def outside_prompt(post: dict, as_of: datetime) -> str:
    return f"""You are a superforecaster giving the OUTSIDE VIEW only. You have no news; do not guess current events.

{_question_block(post, as_of)}

Write briefly (under 200 words):
1. The reference class: what kind of event is this (e.g. "a scheduled release happens on time", "a
   price crosses a threshold within N weeks", "a bill passes", "a record is broken")?
2. How often do events of that class happen in a window this long? Give a rough base rate and why.
3. The status quo: if nothing changes between today and the resolution date, does this resolve Yes or No?
   Short windows strongly favour the status quo.
4. Note that question writers often pick thresholds near the current value or headline-grabbing
   possibilities; most such "will X happen by date" questions resolve No.
The last thing you write is: "Prior: ZZ%" (0-100)."""


_FRAMING = {
    "standard": "Weigh the evidence for and against, then give your probability.",
    "premortem": (
        "First imagine it is after the resolution date and the question resolved the OPPOSITE way to "
        "your first instinct. Write the most plausible story of why. Then give your probability."
    ),
    "statusquo": (
        "Start from the status quo outcome and list only the concrete, dated developments that could "
        "still change it in the time left. Then give your probability."
    ),
}


def inside_prompt(post: dict, as_of: datetime, research: str, prior: float, framing: str) -> str:
    return f"""You are a careful, well-calibrated professional forecaster.

{_question_block(post, as_of)}

Research gathered up to today (may be incomplete; items dated after today do not exist):
{research}

An outside-view analyst (no news) put the base rate for this kind of question at {prior:.0%}.

Instructions:
- Read the resolution criteria literally: exact source, threshold, units, deadline.
- Start from the {prior:.0%} base rate. Move away from it only for specific evidence in the research
  above; for each piece say its date, which way it points, and how strong it is. Vague or undated
  claims are weak evidence.
- Probabilities below 10% or above 90% need direct evidence (e.g. the outcome is already nearly
  certain from the source data, or the event is impossible in the time left). Without it stay moderate.
- {_FRAMING[framing]}
Keep it under 350 words. The last thing you write is: "Probability: ZZ%" (0-100)."""


async def _asknews(post: dict, as_of: datetime | None) -> str:
    try:
        from bot_v2.asknews_news import asknews_brief
        return await asknews_brief(post["question"].get("title") or post.get("title") or "", as_of)
    except Exception as e:
        logger.warning(f"AskNews skipped: {str(e)[:160]}")
        return ""


async def _research(q, post: dict, as_of: datetime | None) -> str:
    bot_main = _main()
    bot_main.AS_OF = as_of
    try:
        brief, extra = await asyncio.gather(_bot().run_research(q), _asknews(post, as_of))
    finally:
        bot_main.AS_OF = None
    if extra:
        brief = brief + "\n\n" + extra
    return brief


def _research_ok(research: str) -> bool:
    r = (research or "").lower()
    return len(r) > 600 and "research brief unavailable" not in r


async def forecast_binary(post: dict, as_of: datetime, research: str) -> dict:
    outs = await asyncio.gather(*[_ask(m, outside_prompt(post, as_of)) for m in OUTSIDE_MODELS],
                                return_exceptions=True)
    outside = [v for v in (calibrate.parse_pct(o, "Prior") for o in outs if isinstance(o, str)) if v is not None]
    prior = calibrate.combine_prior(outside)
    ins = await asyncio.gather(
        *[_ask(m, inside_prompt(post, as_of, research, prior, f)) for m, f in INSIDE_PLAN],
        return_exceptions=True,
    )
    inside = [v for v in (calibrate.parse_pct(t) for t in ins if isinstance(t, str)) if v is not None]
    if not inside and not outside:
        raise RuntimeError("no parsable binary sample (all model calls failed)")
    agg = calibrate.aggregate(prior, inside, _research_ok(research),
                              _main().SOURCE_EXTRACT_MARKER in (research or ""))
    logger.info(f"bot_v2 binary {post.get('id')}: outside {outside} -> prior {prior:.3f}; inside {inside}; "
                f"w {agg['w_inside']:.2f} -> {agg['p']:.3f}")
    return {"p": float(agg["p"]), "detail": {"outside": outside, "inside": inside,
                                             **{k: round(v, 4) for k, v in agg.items() if k != 'p'}}}


async def forecast(post: dict, as_of: datetime) -> dict:
    from forecasting_tools import BinaryQuestion, DiscreteQuestion, NumericQuestion
    t = post["question"]["type"]
    cls = {"binary": BinaryQuestion, "numeric": NumericQuestion, "discrete": DiscreteQuestion}[t]
    q = cls.from_metaculus_api_json(post)
    if as_of.tzinfo is None:
        as_of = as_of.replace(tzinfo=timezone.utc)
    leak_as_of = None if _is_live(as_of) else as_of
    if t == "binary":
        research = await _research(q, post, leak_as_of)
        return await forecast_binary(post, as_of, research)
    # numeric / discrete: the current bot, unchanged
    bot_main = _main()
    bot_main.AS_OF = leak_as_of
    try:
        rep = await _bot().forecast_question(q)
    finally:
        bot_main.AS_OF = None
    return {"cdf": [float(pc.percentile) for pc in rep.prediction.cdf]}
