"""Thin live entry point for bot_v2 (NOT wired to any workflow; prints only, never posts).

    python bot_v2/run_live.py --post 12345 [--post 67890]

Fetches each post from the Metaculus API (METACULUS_TOKEN from the environment) and prints the
bot_v2 forecast. Wiring it into the tournament workflow (and posting) is a separate, reviewed step
taken only if bot_v2 wins the spring_eval backtest.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot_v2.forecast import forecast  # noqa: E402

API = "https://www.metaculus.com/api/posts/{}/"


def fetch_post(pid: int) -> dict:
    r = requests.get(API.format(pid), headers={"Authorization": f"Token {os.environ['METACULUS_TOKEN']}"}, timeout=30)
    r.raise_for_status()
    return r.json()


async def amain(ids: list[int]) -> None:
    now = datetime.now(timezone.utc)
    for pid in ids:
        post = fetch_post(pid)
        out = await forecast(post, now, live=True)
        if "cdf" in out:
            out = {"cdf_head": out["cdf"][:3], "cdf_len": len(out["cdf"])}
        print(json.dumps({"post_id": pid, **out}, default=str))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--post", type=int, action="append", required=True)
    asyncio.run(amain(ap.parse_args().post))
