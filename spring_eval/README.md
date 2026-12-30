# Spring 2027 eval: current bot vs bot_v2

Goal: before Spring FutureEval opens (2027-01-25), score both versions on the same resolved questions;
the better one runs Spring under the same bot account. Nothing here posts to Metaculus or touches the
live workflows (run_bot_on_tournament etc.).

- `build_bank.py`  bank of resolved binary/numeric/discrete questions this bot account forecast
  (Metaculus hides other questions' resolutions from bot accounts). Writes questions.jsonl (leak-safe,
  as the question looked while open), labels.jsonl, live_current.jsonl (the bot's real live forecasts).
- `run_eval.py`    runs a bot module over the bank with as_of = open time; caches per question.
- `score.py`       Brier / log / Metaculus baseline (binary), log-vs-uniform / CRPS (numeric), paired
  bootstrap comparison, plus a post-cutoff slice (questions after model training cutoffs).
- `adapters/current.py`  the current main.py bot in backtest mode.
- `.github/workflows/spring_eval.yaml` (this branch only): push a change to `spring_eval/run_request.json`
  to run one batch; data + score.md go to branch `spring-eval-data`.

Bot interface (bot_v2 must implement): `bot_v2/forecast.py` with
`async def forecast(post: dict, as_of: datetime) -> {"p": float} | {"cdf": list[float]}`.

Leak rules: the bot sees only `post` (sanitized) and may use only information published before `as_of`
(date-filtered search, archive.org snapshots before as_of, no prediction-market prices, no Metaculus
community prediction). It must never read labels.jsonl, raw/, live_current.jsonl or any run output.
