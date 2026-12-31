"""Pick ONE shared bank slice for a paired run (spring_eval_pair.yaml), so both bots forecast the same
questions: newest-first (same order as run_eval.py), the first `limit` questions that at least one of the
named runs has not cached yet. Prints comma-separated post ids.

    python spring_eval/plan_pair.py --data spring_eval_data --runs current,v2 --limit 20 --types binary,numeric,discrete
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="spring_eval_data")
ap.add_argument("--runs", required=True)
ap.add_argument("--limit", type=int, required=True)
ap.add_argument("--types", default="binary,numeric,discrete")
a = ap.parse_args()
data = Path(a.data)
types = set(a.types.split(","))
bank = [json.loads(x) for x in open(data / "questions.jsonl") if x.strip()]
bank = [r for r in bank if r["type"] in types]
bank.sort(key=lambda r: r.get("as_of") or "", reverse=True)
caches = [data / "runs" / n / "cache" for n in a.runs.split(",")]
todo = [r["post_id"] for r in bank if not all((c / f"{r['post_id']}.json").exists() for c in caches)]
print(",".join(str(i) for i in todo[: a.limit]))
