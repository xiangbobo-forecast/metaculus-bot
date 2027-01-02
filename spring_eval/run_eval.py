"""
Run one bot over the offline bank in leak-aware mode and write its predictions (never posts).

    python spring_eval/run_eval.py --bot spring_eval.adapters.current --data spring_eval_data \
        --out spring_eval_data/runs/current [--limit 30] [--types binary,numeric,discrete]

--bot is a module with  async def forecast(post: dict, as_of: datetime) -> {"p": ..} | {"cdf": [..]}.
bot_v2 must expose exactly this (bot_v2/forecast.py -> --bot bot_v2.forecast). `post` is the sanitized
question as it looked while open; as_of = its open time; the bot may only use information published
before as_of. Results cached per question (<out>/cache/<post_id>.json), so runs resume.
Output: <out>/predictions.jsonl (feed to spring_eval/score.py) and <out>/run_status.json.
Stops early on a daily free-quota 429 so the live bot keeps its quota.
"""
from __future__ import annotations

import argparse
import asyncio
import importlib
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
logger = logging.getLogger("spring_eval")


def _quota_dead() -> bool:
    try:
        import llm_guard
        return bool(llm_guard.DEAD_MODELS)
    except Exception:
        return False


async def amain(a) -> int:
    data, out = Path(a.data), Path(a.out)
    cache = out / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    types = set(a.types.split(","))
    bank = [json.loads(x) for x in open(data / "questions.jsonl") if x.strip()]
    bank = [r for r in bank if r["type"] in types]
    if a.ids:  # shared selection planned by the caller (paired runs): only these questions
        keep = {int(x) for x in a.ids.split(",") if x.strip()}
        bank = [r for r in bank if int(r["post_id"]) in keep]
    bank.sort(key=lambda r: r.get("as_of") or "", reverse=True)  # newest first: least training-data leak
    mod = importlib.import_module(a.bot)
    status = {"bot": a.bot, "bank": len(bank), "done_now": 0, "failed": [], "stopped": None}
    deadline = time.time() + a.max_minutes * 60
    todo = [r for r in bank if not (cache / f"{r['post_id']}.json").exists()][: a.limit]
    for r in todo:
        if time.time() > deadline:
            status["stopped"] = "time budget"
            break
        as_of = datetime.fromisoformat(r["as_of"].replace("Z", "+00:00"))
        try:
            pred = await asyncio.wait_for(mod.forecast(r["post"], as_of), timeout=a.per_question_minutes * 60)
            (cache / f"{r['post_id']}.json").write_text(json.dumps({"post_id": r["post_id"], "type": r["type"], **pred}))
            status["done_now"] += 1
            logger.info(f"{r['post_id']} {r['type']} done")
        except Exception as e:
            logger.error(f"{r['post_id']} failed: {str(e)[:300]}")
            status["failed"].append(r["post_id"])
        if _quota_dead():
            status["stopped"] = "daily free quota hit"
            break
    rows = [json.loads(f.read_text()) for f in sorted(cache.glob("*.json"))]
    with open(out / "predictions.jsonl", "w") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")
    status["done_total"] = len(rows)
    status["ts"] = datetime.utcnow().isoformat() + "Z"
    (out / "run_status.json").write_text(json.dumps(status, indent=1))
    print(json.dumps(status, indent=1))
    return 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--bot", required=True)
    ap.add_argument("--data", default="spring_eval_data")
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=10**6)
    ap.add_argument("--types", default="binary,numeric,discrete")
    ap.add_argument("--ids", default="", help="comma-separated post ids to restrict the bank to (paired runs)")
    ap.add_argument("--max-minutes", type=float, default=150)
    ap.add_argument("--per-question-minutes", type=float, default=25)
    sys.exit(asyncio.run(amain(ap.parse_args())))
