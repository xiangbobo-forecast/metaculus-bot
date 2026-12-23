"""
Score tools/backtest_raw.py results: summary brief vs raw material, paired per question.

    python tools/backtest_raw_score.py backtest_raw_out   -> prints + writes <out>/score.json, <out>/score.md

Final probability per variant = live math (median, shrink 50% toward 35%, clamp 2-98%), as stored.
Brier: lower is better. Log score: mean ln(p of the actual outcome), higher is better.
Paired difference = raw - summary per question; rough 95% range from 10,000 bootstrap resamples.

Decision rule (fixed 2026-12-24, before any results): switch the live default to RESEARCH_MODE=raw
only if, on the full set (target ~50 questions), raw is better on BOTH Brier and log score:
mean Brier diff <= -0.005 AND mean log diff >= +0.01. Anything smaller is a near-tie -> keep summary.
"""

from __future__ import annotations

import json
import math
import random
import statistics
import sys
from pathlib import Path

BRIER_MARGIN = -0.005
LOG_MARGIN = 0.01
MIN_N = 45


def brier(p, y):
    return (p - y) ** 2


def logs(p, y):
    return math.log(max(1e-3, p if y else 1 - p))


def boot(d, n=10000, seed=0):
    rnd = random.Random(seed)
    ms = sorted(statistics.mean(rnd.choices(d, k=len(d))) for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]


def unshrunk(samples):
    ps = [s["p"] for s in samples if s.get("p") is not None]
    return max(0.01, min(0.99, statistics.median(ps)))


def block(recs, label):
    if not recs:
        return {"label": label, "n": 0}
    y = [r["outcome"] for r in recs]
    s = [r["final_summary"] for r in recs]
    w = [r["final_raw"] for r in recs]
    db = [brier(b, t) - brier(a, t) for a, b, t in zip(s, w, y)]
    dl = [logs(b, t) - logs(a, t) for a, b, t in zip(s, w, y)]
    us = [unshrunk(r["summary"]) for r in recs]
    uw = [unshrunk(r["raw"]) for r in recs]
    out = {
        "label": label,
        "n": len(recs),
        "yes": sum(y),
        "brier_summary": round(statistics.mean(brier(p, t) for p, t in zip(s, y)), 4),
        "brier_raw": round(statistics.mean(brier(p, t) for p, t in zip(w, y)), 4),
        "log_summary": round(statistics.mean(logs(p, t) for p, t in zip(s, y)), 4),
        "log_raw": round(statistics.mean(logs(p, t) for p, t in zip(w, y)), 4),
        "brier_diff_raw_minus_summary": round(statistics.mean(db), 4),
        "brier_diff_95": [round(x, 4) for x in boot(db)] if len(db) > 1 else None,
        "log_diff_raw_minus_summary": round(statistics.mean(dl), 4),
        "log_diff_95": [round(x, 4) for x in boot(dl)] if len(dl) > 1 else None,
        "raw_wins_brier": sum(x < 0 for x in db),
        "ties": sum(x == 0 for x in db),
        "brier_unshrunk_summary": round(statistics.mean(brier(p, t) for p, t in zip(us, y)), 4),
        "brier_unshrunk_raw": round(statistics.mean(brier(p, t) for p, t in zip(uw, y)), 4),
        "brier_const35": round(statistics.mean(brier(0.35, t) for t in y), 4),
        "mean_p_summary": round(statistics.mean(s), 3),
        "mean_p_raw": round(statistics.mean(w), 3),
    }
    return out


def decide(b, complete):
    if b["n"] < MIN_N and not complete:
        return f"not yet: {b['n']} questions scored (need ~{MIN_N}+ or the full set)"
    raw_better = b["brier_diff_raw_minus_summary"] <= BRIER_MARGIN and b["log_diff_raw_minus_summary"] >= LOG_MARGIN
    if raw_better:
        return "SWITCH: raw is better on both Brier and log -> set live default RESEARCH_MODE=raw"
    return "KEEP summary: raw not better on both Brier and log (or near-tie)"


def main(out_dir: str) -> dict:
    out = Path(out_dir)
    recs = [json.loads(f.read_text()) for f in sorted((out / "cache").glob("*.json")) if f.stem.isdigit()]
    status = json.loads((out / "last_batch.json").read_text()) if (out / "last_batch.json").exists() else {}
    complete = status.get("remaining") == 0
    allb = block(recs, "all")
    clean = block([r for r in recs if r.get("same_models")], "same actual models in both variants")
    res = {"all": allb, "clean": clean, "decision": decide(allb, complete), "complete": complete,
           "per_question": [{"post_id": r["post_id"], "y": r["outcome"], "summary": round(r["final_summary"], 3),
                             "raw": round(r["final_raw"], 3), "same_models": r.get("same_models"),
                             "chars": r.get("brief_chars")} for r in recs]}
    (out / "score.json").write_text(json.dumps(res, indent=1))
    lines = [f"# Raw vs summary backtest ({allb['n']} questions scored{', set complete' if complete else ''})", ""]
    for b in (allb, clean):
        if not b["n"]:
            continue
        lines += [
            f"## {b['label']} (n={b['n']}, YES={b['yes']})",
            f"- Brier: summary {b['brier_summary']} vs raw {b['brier_raw']} (const 35%: {b['brier_const35']}); "
            f"raw-summary {b['brier_diff_raw_minus_summary']} 95% {b['brier_diff_95']}; raw wins {b['raw_wins_brier']}/{b['n']}",
            f"- Log: summary {b['log_summary']} vs raw {b['log_raw']}; raw-summary {b['log_diff_raw_minus_summary']} 95% {b['log_diff_95']}",
            f"- Before shrink, Brier: summary {b['brier_unshrunk_summary']} vs raw {b['brier_unshrunk_raw']}",
            "",
        ]
    lines.append(f"**Decision rule:** {res['decision']}")
    (out / "score.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "backtest_raw_out")
