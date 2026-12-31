"""
Score prediction files against the bank labels; compare two bots paired on the same questions.

    python spring_eval/score.py --data spring_eval_data --pred A.jsonl [--pred B.jsonl ...] [--cutoff 2025-06-01]

A prediction file is JSONL, one line per question:
    {"post_id": 123, "p": 0.31}                 binary (probability of YES)
    {"post_id": 456, "cdf": [0.0, ..., 1.0]}    numeric / discrete: Metaculus CDF, same length as the
                                                question's forecast_values (201 for numeric)
Built-in baselines: const50 (binary 50%), uniform (numeric: uniform CDF), and the first --pred file
(normally live_current.jsonl = what the current bot really submitted).

Binary:  Brier (lower better), log = ln p(outcome) (higher better, p clamped to [0.001, 0.999]),
         Metaculus baseline score = 100 * (1 + log2 p(outcome)) (higher better).
Numeric: log = ln pmf of the bin holding the resolution (Metaculus-style, pmf floored at 1e-6),
         relative to a uniform CDF (higher better); CRPS on the 0-1 scaled axis (lower better).
Paired difference B - A on common questions, rough 95% range from 10,000 bootstrap resamples.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from pathlib import Path


def load_jsonl(path) -> list[dict]:
    with open(path) as fh:
        return [json.loads(x) for x in fh if x.strip()]


def boot(d, n=10000, seed=0):
    if len(d) < 2:
        return (float("nan"), float("nan"))
    rnd = random.Random(seed)
    ms = sorted(statistics.mean(rnd.choices(d, k=len(d))) for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]


def location(lab: dict) -> float | str:
    r = lab["resolution"]
    if r in ("above_upper_bound", "below_lower_bound"):
        return r
    v = float(r)
    s = lab.get("scaling") or {}
    lo, hi, z = float(s["range_min"]), float(s["range_max"]), s.get("zero_point")
    if z is not None:
        z = float(z)
        deriv = (hi - z) / (lo - z)
        return (math.log((v - lo) * (deriv - 1) + (hi - lo)) - math.log(hi - lo)) / math.log(deriv)
    return (v - lo) / (hi - lo)


def cont_scores(cdf: list[float], lab: dict) -> dict:
    n = len(cdf)
    loc = location(lab)
    if loc == "below_lower_bound" or (isinstance(loc, float) and loc < 0):
        pmf, x = cdf[0], -0.001
    elif loc == "above_upper_bound" or (isinstance(loc, float) and loc > 1):
        pmf, x = 1 - cdf[-1], 1.001
    else:
        i = min(int(loc * (n - 1)), n - 2)
        pmf, x = cdf[i + 1] - cdf[i], loc
    uniform = 1.0 / (n - 1)
    log_rel = math.log(max(pmf, 1e-6)) - math.log(uniform)
    grid = [k / (n - 1) for k in range(n)]
    crps = statistics.mean((c - (1.0 if g >= x else 0.0)) ** 2 for c, g in zip(cdf, grid))
    return {"log": log_rel, "crps": crps}


def bin_scores(p: float, y: int) -> dict:
    p = min(0.999, max(0.001, p))
    po = p if y else 1 - p
    return {"brier": (p - y) ** 2, "log": math.log(po), "baseline": 100 * (1 + math.log2(po))}


def score_file(preds: dict[int, dict], labels: dict[int, dict]) -> dict[int, dict]:
    out = {}
    for pid, lab in labels.items():
        pr = preds.get(pid)
        if not pr:
            continue
        if lab["type"] == "binary" and pr.get("p") is not None:
            out[pid] = bin_scores(float(pr["p"]), lab["outcome"])
        elif lab["type"] != "binary" and pr.get("cdf"):
            out[pid] = cont_scores([float(c) for c in pr["cdf"]], lab)
    return out


def builtin(labels: dict[int, dict], live: dict[int, dict], name: str) -> dict[int, dict]:
    out = {}
    for pid, lab in labels.items():
        if lab["type"] == "binary":
            if name == "const50":
                out[pid] = {"p": 0.5}
        elif name == "uniform":
            n = len((live.get(pid) or {}).get("cdf") or []) or ((lab.get("inbound_outcome_count") or 200) + 1)
            lo = 0.05 if lab.get("open_lower_bound") else 0.0
            hi = 0.95 if lab.get("open_upper_bound") else 1.0
            out[pid] = {"cdf": [lo + (hi - lo) * k / (n - 1) for k in range(n)]}
    return out


def summarize(sc: dict[int, dict], labels: dict[int, dict], ids=None) -> dict:
    ids = [i for i in (ids if ids is not None else sc) if i in sc]
    res = {}
    for t, metrics in (("binary", ("brier", "log", "baseline")), ("numeric", ("log", "crps"))):
        sel = [i for i in ids if (labels[i]["type"] == "binary") == (t == "binary")]
        if sel:
            res[t] = {"n": len(sel), **{m: round(statistics.mean(sc[i][m] for i in sel), 4) for m in metrics}}
    return res


def paired(a: dict, b: dict, labels: dict, ids) -> dict:
    out = {}
    for t, metrics in (("binary", ("brier", "log")), ("numeric", ("log", "crps"))):
        sel = [i for i in ids if i in a and i in b and (labels[i]["type"] == "binary") == (t == "binary")]
        if not sel:
            continue
        out[t] = {"n": len(sel)}
        for m in metrics:
            d = [b[i][m] - a[i][m] for i in sel]
            lo, hi = boot(d)
            out[t][m] = {"diff": round(statistics.mean(d), 4), "ci95": [round(lo, 4), round(hi, 4)]}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="spring_eval_data")
    ap.add_argument("--pred", action="append", default=[], help="prediction JSONL; first one = reference")
    ap.add_argument("--cutoff", default="2025-06-01", help="also report questions opened after this date")
    ap.add_argument("--out", default=None, help="write score.json / score.md here")
    ap.add_argument("--out-name", default="score", help="file stem for --out (score -> score.json, score.md)")
    args = ap.parse_args()
    data = Path(args.data)
    labels = {r["post_id"]: r for r in load_jsonl(data / "labels.jsonl")}
    live_f = data / "live_current.jsonl"
    live = {r["post_id"]: r for r in load_jsonl(live_f)} if live_f.exists() else {}
    preds = args.pred or ([str(live_f)] if live_f.exists() else [])
    # runs/<name>/predictions.jsonl is named <name> (several runs share the stem "predictions")
    files = {(Path(p).parent.name if Path(p).stem == "predictions" else Path(p).stem): {r["post_id"]: r for r in load_jsonl(p)}
             for p in preds}
    files["const50/uniform"] = {**builtin(labels, live, "const50"), **builtin(labels, live, "uniform")}
    scored = {k: score_file(v, labels) for k, v in files.items()}
    names = list(scored)
    ref = names[0]
    post = [i for i, lab in labels.items() if (lab.get("as_of") or "") >= args.cutoff]
    report = {"labels": len(labels), "cutoff": args.cutoff, "files": {}, "vs_ref": {}}
    lines = [f"# Spring eval scores (bank {len(labels)} questions; reference = {ref})", ""]
    for k in names:
        common = [i for i in scored[ref] if i in scored[k]]
        report["files"][k] = {"own": summarize(scored[k], labels), "on_ref_questions": summarize(scored[k], labels, common)}
        lines.append(f"## {k}: {json.dumps(report['files'][k]['own'])}")
        if k != ref:
            report["vs_ref"][k] = {"all": paired(scored[ref], scored[k], labels, common),
                                   "post_cutoff": paired(scored[ref], scored[k], labels, [i for i in common if i in post])}
            lines.append(f"- {k} minus {ref} (paired): {json.dumps(report['vs_ref'][k])}")
    lines.append("")
    lines.append("Binary: Brier lower = better, log/baseline higher = better. Numeric: log (vs uniform) higher = better, CRPS lower = better.")
    print("\n".join(lines))
    if args.out:
        o = Path(args.out)
        o.mkdir(parents=True, exist_ok=True)
        (o / f"{args.out_name}.json").write_text(json.dumps(report, indent=1))
        (o / f"{args.out_name}.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
