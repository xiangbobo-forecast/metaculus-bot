"""Optional AskNews news search for bot_v2 (Metaculus bot makers get free AskNews access on request).

Off unless ASKNEWS_CLIENT_ID + ASKNEWS_SECRET (or ASKNEWS_API_KEY) are set in the environment; returns
"" otherwise or on any error, so the forecast never depends on it. In backtests (as_of given) it uses
AskNews' historical index with end_timestamp = as_of and drops any article dated after as_of.
Never logs keys.
"""
from __future__ import annotations

import logging
import os
from datetime import datetime, timedelta, timezone

logger = logging.getLogger("bot_v2.asknews")

N_ARTICLES = 8
MAX_CHARS = 5000


def enabled() -> bool:
    return bool((os.getenv("ASKNEWS_CLIENT_ID") and os.getenv("ASKNEWS_SECRET")) or os.getenv("ASKNEWS_API_KEY"))


async def asknews_brief(query: str, as_of: datetime | None) -> str:
    if not enabled() or not query:
        return ""
    from asknews_sdk import AsyncAskNewsSDK

    kw = {}
    if os.getenv("ASKNEWS_CLIENT_ID") and os.getenv("ASKNEWS_SECRET"):
        kw = {"client_id": os.getenv("ASKNEWS_CLIENT_ID"), "client_secret": os.getenv("ASKNEWS_SECRET")}
    else:
        kw = {"api_key": os.getenv("ASKNEWS_API_KEY")}
    args = dict(query=query[:300], n_articles=N_ARTICLES, return_type="dicts", method="nl",
                strategy="news knowledge", time_filter="pub_date")
    if as_of is not None:
        args.update(historical=True, end_timestamp=int(as_of.timestamp()),
                    start_timestamp=int((as_of - timedelta(days=120)).timestamp()))
    try:
        async with AsyncAskNewsSDK(scopes={"news"}, **kw) as ask:
            resp = await ask.news.search_news(**args)
    except Exception as e:
        logger.warning(f"AskNews search failed: {type(e).__name__}")
        return ""
    lines = []
    for a in (getattr(resp, "as_dicts", None) or []):
        pub = getattr(a, "pub_date", None)
        if pub is not None and pub.tzinfo is None:
            pub = pub.replace(tzinfo=timezone.utc)
        if as_of is not None and pub is not None and pub > as_of:
            continue  # leak guard
        title = getattr(a, "eng_title", None) or getattr(a, "title", "")
        summ = (getattr(a, "summary", "") or "")[:500]
        src = getattr(a, "source_id", "")
        lines.append(f"- {pub.strftime('%Y-%m-%d') if pub else '?'} [{src}] {title}: {summ}")
    if not lines:
        return ""
    return ("ASKNEWS ARTICLES (newest relevant, dated):\n" + "\n".join(lines))[:MAX_CHARS]
