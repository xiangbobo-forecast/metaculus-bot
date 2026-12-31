"""Pure math for bot_v2 binary forecasts (no network, unit-tested offline).

Idea: start from an outside-view prior (reference class / base rate, written without the news), let
several independent inside-view samples (which read the research) move it, and only let the forecast
move far from the prior -- and far from 50% -- when the samples agree and the research is substantive.
Disagreement or thin research pulls the forecast back toward the prior, never blindly toward 50%.
All combining is done in log-odds space.
"""
from __future__ import annotations

import math
import re
import statistics

# Long-run share of YES among Metaculus bot-tournament binaries is well below one half (the current
# bot's comment records ~30% on its own resolved questions; public Metaculus track-record pages show
# roughly a third). Used only as a light anchor on the outside-view prior.
GLOBAL_YES_RATE = 0.35
GLOBAL_WEIGHT = 0.25          # share of the prior that comes from GLOBAL_YES_RATE
CLAMP = (0.03, 0.97)          # final clamp
THIN_CLAMP = (0.08, 0.92)     # clamp when the research brief is empty / unavailable


def logit(p: float) -> float:
    p = min(max(p, 1e-4), 1 - 1e-4)
    return math.log(p / (1 - p))


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def parse_pct(text: str, label: str = "Probability") -> float | None:
    """Last 'Probability: ZZ%' (or 'Prior: ZZ%') in the text, as a fraction; None if absent."""
    if not text:
        return None
    rx = re.compile(rf"{label}\s*[:=]\s*\**\s*([0-9]+(?:\.[0-9]+)?)\s*%", re.I)
    m = rx.findall(text)
    if not m:
        return None
    v = float(m[-1]) / 100
    if not 0 <= v <= 1:
        return None
    return v


def combine_prior(outside: list[float]) -> float:
    """Outside-view samples -> prior: mean log-odds, lightly anchored to the global YES rate."""
    if not outside:
        return GLOBAL_YES_RATE
    lo = statistics.mean(logit(p) for p in outside)
    return sigmoid((1 - GLOBAL_WEIGHT) * lo + GLOBAL_WEIGHT * logit(GLOBAL_YES_RATE))


def inside_weight(inside: list[float], research_ok: bool, has_source_extract: bool) -> float:
    """How far the inside view may move the prior (0..1). Evidence-based, not tuned on labels:
    more samples agreeing + substantive research = more weight; disagreement = less."""
    if len(inside) < 2:
        return 0.0
    ls = [logit(p) for p in inside]
    spread = max(ls) - min(ls)
    w = 0.5
    if research_ok:
        w += 0.15
    else:
        w -= 0.2
    if has_source_extract:
        w += 0.05
    if spread < 1.0:      # e.g. 40%..63% or 10%..23%
        w += 0.1
    elif spread > 2.2:    # e.g. 20%..80%: samples disagree, trust the prior more
        w -= 0.2
    return min(max(w, 0.2), 0.8)


def aggregate(prior: float, inside: list[float], research_ok: bool, has_source_extract: bool) -> dict:
    """Final probability with the pieces that produced it (for logging / the README)."""
    w = inside_weight(inside, research_ok, has_source_extract)
    med = statistics.median(logit(p) for p in inside) if inside else logit(prior)
    x = w * med + (1 - w) * logit(prior)
    p = sigmoid(x)
    lo, hi = CLAMP if research_ok else THIN_CLAMP
    p = min(max(p, lo), hi)
    return {"p": p, "prior": prior, "inside_median": sigmoid(med), "w_inside": w, "n_inside": len(inside)}
