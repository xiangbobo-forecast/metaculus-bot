"""
Backtest: does the forecaster do better reading RAW research material than the summarizer's brief?
Never posts anything. Resolved binary questions only.

    uv run python tools/backtest_raw.py --out backtest_raw_out --batch 6

Per question (fixed list, built once and cached in <out>/cache/posts.json):
  * main.AS_OF = the question's open time; research runs ONCE with sources dated before it
    (Google News, GDELT, old Wikipedia revision, archive.org snapshots of resolution pages and of the
    Keenable result pages; Keenable results published+indexed before as_of; no prediction markets).
  * From that single run both briefs are built (bot.keep_both_briefs): "summary" = live behaviour,
    "raw" = RESEARCH_MODE=raw (same material, trimmed to main.RAW_FORECAST_CHARS, no summary).
  * The same 3-sample ensemble (Gemma, flash-lite, Gemma; same settings) forecasts on each brief.
    gemini-3.5-flash is never called: its free daily cap is tiny and the live bot needs it.
  * Final per variant = current live math: median of samples, shrink 50% toward 35%, clamp 2-98%.
    tools/backtest_raw_score.py scores the paired results.

Free-tier safety (quota is shared with the live Metaculus bot and the Delphi bot):
  * small batches (--batch), several nights; results accumulate in <out>/cache (one file per question)
  * before each question, waits while a live "Forecast on new AI tournament questions" run is queued
    or in progress (GitHub API, needs GITHUB_TOKEN + GITHUB_REPOSITORY), so live runs go first
  * stops the batch on any daily-quota 429 (that question is not saved and is retried another night)
    or after --max-429 per-minute rate-limit retries
  * a question that fails twice is skipped for good (failures.json), so nothing loops
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault("DISABLE_AIOHTTP_TRANSPORT", "True")

import main as bot_main  # noqa: E402
import llm_guard  # noqa: E402
from backtest import live_forecast, make_bot, resolved_binary_posts  # noqa: E402
from forecasting_tools import BinaryQuestion  # noqa: E402

logger = logging.getLogger("backtest_raw")
DEFAULT_TOURNAMENTS = "33204,33121,33108,33022"  # MiniBench, Fall FutureEval, Cup, Summer FutureEval
LIVE_WORKFLOW = "run_bot_on_tournament.yaml"
BACKTEST_RAW_ENSEMBLE = ("gemini/gemma-4-31b-it", "gemini/gemini-3.1-flash-lite", "gemini/gemma-4-31b-it")


class RateLimitCounter(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.n = 0
        self.daily = False

    def emit(self, record):
        m = record.getMessage().lower()
        if any(k in m for k in ("429", "resource_exhausted", "rate limit", "ratelimit", "quota")):
            self.n += 1
        # Gemini's daily free cap reads e.g. "...RequestsPerDayPerProjectPerModel-FreeTier"
        if "perday" in m or "per day" in m or "(rpd)" in m or "(tpd)" in m or "daily quota" in m:
            self.daily = True


def final_prob(ps: list[float]) -> float:
    """Current live binary math: median, shrink 50% toward 35%, clamp 2-98%."""
    p = statistics.median(ps)
    p = 0.5 * p + 0.5 * 0.35
    return max(0.02, min(0.98, p))


def live_run_active() -> bool:
    tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not tok or not repo:
        return False
    try:
        h = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}
        for st in ("in_progress", "queued"):
            r = requests.get(
                f"https://api.github.com/repos/{repo}/actions/workflows/{LIVE_WORKFLOW}/runs",
                params={"status": st, "per_page": 5}, headers=h, timeout=20,
            )
            if r.ok and r.json().get("total_count", 0) > 0:
                return True
    except Exception as e:
        logger.warning(f"live-run check failed ({str(e)[:100]}); continuing")
    return False


async def wait_for_live(max_wait_s: int = 1500) -> None:
    t0 = time.time()
    while live_run_active() and time.time() - t0 < max_wait_s:
        logger.info("live forecasting run active; waiting 60s so it gets the model quota first")
        await asyncio.sleep(60)


async def run_variant(bot, q: BinaryQuestion, brief: str) -> list[dict]:
    key = bot._qkey(q)
    bot._binary_sample_counter[key] = 0
    out = []
    for i in range(len(bot.ENSEMBLE_MODELS)):
        planned = bot.ENSEMBLE_MODELS[i % len(bot.ENSEMBLE_MODELS)]
        bot._forecaster.last_model_used = None
        try:
            rp = await bot._run_forecast_on_binary(q, brief)
            out.append({
                "planned": planned,
                "model": bot._forecaster.last_model_used,
                "p": float(rp.prediction_value),
                "reasoning": (rp.reasoning or "")[-1500:],
            })
        except Exception as e:
            logger.warning(f"sample {planned} failed: {str(e)[:200]}")
            out.append({"planned": planned, "model": None, "p": None, "error": str(e)[:300]})
    return out


async def process(bot, post: dict) -> dict:
    q = BinaryQuestion.from_metaculus_api_json(post)
    if q.open_time is None:
        raise ValueError("no open_time")
    bot_main.AS_OF = datetime.fromtimestamp(q.open_time.timestamp(), tz=timezone.utc)
    try:
        key = bot._qkey(q)
        t0 = time.time()
        await bot.run_research(q)
        briefs = bot._briefs_by_q.get(key) or {}
        if "summary" not in briefs or "raw" not in briefs:
            raise RuntimeError("research did not produce both briefs")
        summ = await run_variant(bot, q, briefs["summary"])
        raw = await run_variant(bot, q, briefs["raw"])
        rec = {
            "post_id": post["id"],
            "title": post["title"],
            "tournament": [p.get("id") for p in (post.get("projects") or {}).get("tournament", [])],
            "open_time": bot_main.AS_OF.isoformat(),
            "outcome": 1 if post["question"]["resolution"] == "yes" else 0,
            "live": live_forecast(post),
            "brief_chars": {k: len(v) for k, v in briefs.items()},
            "brief_summary": briefs["summary"],
            "brief_raw": briefs["raw"],
            "summary": summ,
            "raw": raw,
            "seconds": round(time.time() - t0),
        }
    finally:
        bot_main.AS_OF = None
    ok = lambda s: [x["p"] for x in s if x.get("p") is not None]
    if len(ok(rec["summary"])) < 2 or len(ok(rec["raw"])) < 2:
        raise RuntimeError(f"too few samples (summary {len(ok(rec['summary']))}, raw {len(ok(rec['raw']))})")
    rec["final_summary"] = final_prob(ok(rec["summary"]))
    rec["final_raw"] = final_prob(ok(rec["raw"]))
    rec["same_models"] = [x["model"] for x in rec["summary"]] == [x["model"] for x in rec["raw"]]
    return rec


async def amain(args) -> int:
    out = Path(args.out)
    cache = out / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    fails_f = out / "failures.json"
    fails = json.loads(fails_f.read_text()) if fails_f.exists() else {}
    tournaments = tuple(int(t) for t in args.tournaments.split(",") if t.strip())
    posts = resolved_binary_posts(args.target, cache, tournaments)  # cached after the first run
    done = {int(f.stem) for f in cache.glob("*.json") if f.stem.isdigit()}
    todo = [p for p in posts if p["id"] not in done and fails.get(str(p["id"]), 0) < 2]
    logger.info(f"question set {len(posts)}, done {len(done)}, to do {len(todo)}, failed-out "
                f"{sum(1 for v in fails.values() if v >= 2)}")
    status = {"set": len(posts), "done_before": len(done), "done_now": 0, "stopped": None}
    if not todo:
        status["stopped"] = "complete"
    rl = RateLimitCounter()
    logging.getLogger("llm_guard").addHandler(rl)
    logging.getLogger("main").addHandler(rl)
    bot = make_bot()
    bot.keep_both_briefs = True
    # gemini-3.5-flash has a tiny free daily cap that the live bot needs (12-24 00:21 CST it was already
    # spent): the backtest never calls it. Ensemble = Gemma, flash-lite, Gemma; fallbacks flash-lite only.
    bot.ENSEMBLE_MODELS = BACKTEST_RAW_ENSEMBLE
    bot._forecaster = llm_guard.GuardedForecaster(fallbacks=("gemini/gemini-3.1-flash-lite",))
    bot_main.HELPER_FALLBACK_MODEL = "gemini/gemma-4-31b-it"
    deadline = time.time() + args.max_minutes * 60
    for p in todo[: args.batch]:
        if time.time() > deadline:
            status["stopped"] = "time budget"
            break
        await wait_for_live()
        try:
            rec = await asyncio.wait_for(process(bot, p), timeout=args.per_question_minutes * 60)
        except Exception as e:
            logger.error(f"question {p['id']} failed: {str(e)[:300]}")
            rec = None
            if not (llm_guard.DEAD_MODELS or rl.daily):
                fails[str(p["id"])] = fails.get(str(p["id"]), 0) + 1
                fails_f.write_text(json.dumps(fails, indent=1))
        if llm_guard.DEAD_MODELS or rl.daily:
            # A daily free quota ran out: discard this question (models may have fallen back mid-way)
            # and stop, so the live bot keeps what is left. Retried on a later night.
            status["stopped"] = f"daily quota hit: {sorted(llm_guard.DEAD_MODELS) or 'Gemini per-day 429'}"
            logger.warning(status["stopped"])
            break
        if rec:
            (cache / f"{p['id']}.json").write_text(json.dumps(rec, indent=1))
            status["done_now"] += 1
            logger.info(f"{p['id']} y={rec['outcome']} summary={rec['final_summary']:.3f} raw={rec['final_raw']:.3f} "
                        f"same_models={rec['same_models']}")
        if rl.n > args.max_429:
            status["stopped"] = f"{rl.n} rate-limit retries this batch (> {args.max_429})"
            logger.warning(status["stopped"])
            break
    status["rate_limit_warnings"] = rl.n
    status["done_total"] = len({int(f.stem) for f in cache.glob("*.json") if f.stem.isdigit()})
    status["remaining"] = len([p for p in posts if str(p["id"]) not in {f.stem for f in cache.glob("*.json")}
                               and fails.get(str(p["id"]), 0) < 2])
    status["ts"] = datetime.now(timezone.utc).isoformat()
    (out / "last_batch.json").write_text(json.dumps(status, indent=1))
    print(json.dumps(status, indent=1))
    return 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="backtest_raw_out")
    ap.add_argument("--batch", type=int, default=6, help="questions this run")
    ap.add_argument("--target", type=int, default=55, help="max size of the fixed question set (Metaculus only shows\n"
                    "this bot account resolutions of questions it forecast: 38 binary as of 12-24)")
    ap.add_argument("--tournaments", default=DEFAULT_TOURNAMENTS)
    ap.add_argument("--max-minutes", type=float, default=150)
    ap.add_argument("--per-question-minutes", type=float, default=25)
    ap.add_argument("--max-429", type=int, default=8)
    sys.exit(asyncio.run(amain(ap.parse_args())))
