"""
Build the offline question bank for the Spring 2027 FutureEval comparison (current bot vs bot_v2).

    METACULUS_TOKEN=... python spring_eval/build_bank.py --out spring_eval_data

Source: Metaculus API. Metaculus only shows a bot account the resolution of questions that account
itself forecast (others come back resolution=None, checked 12-24 and again 12-30), so the bank is
every RESOLVED binary / numeric / discrete question this bot account (user 313673) forecast, in any
tournament, plus anything it forecasts from now on (re-run this script to grow the bank).

Leak guard. Three files, kept apart:
  questions.jsonl  what a forecaster may see: the post as it looked while OPEN. Removed: resolution*,
                   aggregations / community prediction, my_forecasts, actual_* times, comments counts,
                   status forced to "open". as_of = question open_time (the bot must use only
                   information published before as_of: search date filters, archive.org snapshots).
  labels.jsonl     resolution + resolve time. Only spring_eval/score.py reads it.
  live_current.jsonl  the bot's REAL live forecast on each question (made while it was open, no
                   leakage possible) = the current version's true baseline.
Remaining leak: model training data newer than as_of. score.py reports a "post-cutoff" slice
(questions opened after --cutoff) so the comparison can be read on that slice alone.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import time
from pathlib import Path

import requests

API = "https://www.metaculus.com/api"
BOT_USER_ID = 313673
TYPES = ("binary", "numeric", "discrete")
HIDE_Q = ("resolution", "resolution_lower_bound", "resolution_upper_bound", "aggregations", "my_forecasts",
          "actual_resolve_time", "resolution_set_time", "actual_close_time", "coherence_link_aggregations",
          "average_coverage", "group_rank", "spot_scoring_time")
HIDE_POST = ("comment_count", "forecasts_count", "nr_forecasters", "vote", "resolved", "actual_close_time",
             "curation_status_updated_at", "user_permission", "unread_comment_count", "key_factors")


def _get(url: str, params: dict | None = None) -> dict:
    h = {"User-Agent": "xiangbobo-forecast spring-eval"}
    tok = os.environ.get("METACULUS_TOKEN")
    if tok:
        h["Authorization"] = f"Token {tok}"
    for i in range(8):
        r = requests.get(url, params=params, headers=h, timeout=60)
        if r.status_code == 429 or r.status_code >= 500:
            ra = r.headers.get("Retry-After", "")
            wait = int(ra) if ra.isdigit() else 20 * (i + 1)
            print(f"{r.status_code} on {url}, sleep {wait}s", flush=True)
            time.sleep(min(wait, 300))
            continue
        r.raise_for_status()
        return r.json()
    r.raise_for_status()
    return {}


def list_resolved_forecast_posts() -> list[dict]:
    # The API filters forecaster_id AFTER paging and always returns a "next" link, even on empty pages
    # past the end (12-30: first batch looped for 3h). Stop after 3 empty pages in a row; hard cap.
    out, url, params = [], f"{API}/posts/", {"statuses": "resolved", "forecaster_id": BOT_USER_ID, "limit": 100}
    empty, pages = 0, 0
    while url and pages < 300:
        d = _get(url, params)
        res = d.get("results", [])
        out += res
        pages += 1
        empty = 0 if res else empty + 1
        print(f"page {pages}: +{len(res)} (total {len(out)})", flush=True)
        if empty >= 3:
            break
        url, params = d.get("next"), None
        time.sleep(3)
    return out


def sanitize(post: dict) -> dict:
    p = copy.deepcopy(post)
    for k in HIDE_POST:
        p.pop(k, None)
    p["status"] = "open"
    q = p["question"]
    for k in HIDE_Q:
        q.pop(k, None)
    q["status"] = "open"
    return p


def live_forecast(q: dict) -> dict | None:
    latest = (q.get("my_forecasts") or {}).get("latest")
    if not latest:
        return None
    if q["type"] == "binary":
        return {"p": float(latest["forecast_values"][1]), "made_at": latest.get("start_time")}
    return {"cdf": [float(x) for x in latest["forecast_values"]], "made_at": latest.get("start_time")}


def label(q: dict) -> dict | None:
    res = q.get("resolution")
    if res in (None, "", "annulled", "ambiguous"):
        return None
    if q["type"] == "binary":
        if res not in ("yes", "no"):
            return None
        return {"outcome": 1 if res == "yes" else 0}
    return {"resolution": res}  # number as string, or above_upper_bound / below_lower_bound


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="spring_eval_data")
    args = ap.parse_args()
    out = Path(args.out)
    (out / "raw").mkdir(parents=True, exist_ok=True)
    posts = list_resolved_forecast_posts()
    print(f"listed {len(posts)} resolved posts this account forecast")
    qs, labs, lives, skipped = [], [], [], {}
    for p in posts:
        q = p.get("question") or {}
        if q.get("type") not in TYPES:
            skipped["type:" + str(q.get("type", "group"))] = skipped.get("type:" + str(q.get("type", "group")), 0) + 1
            continue
        f = out / "raw" / f"{p['id']}.json"
        if f.exists():
            det = json.loads(f.read_text())
        else:
            det = _get(f"{API}/posts/{p['id']}/")
            f.write_text(json.dumps(det))
            time.sleep(2.5)
        dq = det["question"]
        lab = label(dq)
        if lab is None:
            skipped["no_resolution"] = skipped.get("no_resolution", 0) + 1
            continue
        base = {"post_id": det["id"], "question_id": dq["id"], "type": dq["type"],
                "as_of": dq.get("open_time"), "close_time": dq.get("scheduled_close_time"),
                "tournament": [t.get("slug") for t in (det.get("projects") or {}).get("tournament", [])]}
        qs.append({**base, "post": sanitize(det)})
        labs.append({**base, **lab, "resolve_time": dq.get("actual_resolve_time"),
                     "scaling": dq.get("scaling"), "open_lower_bound": dq.get("open_lower_bound"),
                     "open_upper_bound": dq.get("open_upper_bound"),
                     "inbound_outcome_count": dq.get("inbound_outcome_count")})
        lf = live_forecast(dq)
        if lf:
            lives.append({"post_id": det["id"], "type": dq["type"], **lf})
    for name, rows in (("questions", qs), ("labels", labs), ("live_current", lives)):
        rows.sort(key=lambda r: r.get("as_of") or "")
        with open(out / f"{name}.jsonl", "w") as fh:
            for r in rows:
                fh.write(json.dumps(r) + "\n")
    counts = {t: sum(1 for r in qs if r["type"] == t) for t in TYPES}
    summary = {"posts_listed": len(posts), "bank": len(qs), "by_type": counts, "live_forecasts": len(lives),
               "skipped": skipped, "built": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())}
    (out / "bank_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
