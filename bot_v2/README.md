# bot_v2 (Spring 2027 candidate)

Alternative forecaster for the Spring 2027 FutureEval bot tournament. It is scored against the current
bot (`main.py`) on the offline bank in `spring_eval/`; whichever scores better runs Spring under the same
account. Spec: issue #1. Nothing here posts to Metaculus or touches the live workflows.

## Why
On 71 resolved binaries the current bot's live Brier is 0.278, worse than always saying 50% (0.250);
its numeric/discrete forecasts are clearly better than uniform. So v2 changes **binary only** and keeps
the numeric/discrete pipeline identical, which makes the comparison clean.

## Binary method
1. **Research**: the current bot's leak-aware pipeline (imported from `main.py`: Google News / GDELT /
   Wikipedia / Keenable / resolution-source pages, all cut at `as_of`, no prediction markets in backtests),
   plus **AskNews** (`asknews_news.py`) when `ASKNEWS_CLIENT_ID`+`ASKNEWS_SECRET` (or `ASKNEWS_API_KEY`)
   exist; historical index with `end_timestamp=as_of`, later articles dropped. Off when no key.
2. **Outside view**: 2 samples (Gemma, flash-lite) see only the question, not the news, and give a
   reference-class prior ("Prior: ZZ%"), including the status quo and how short the window is.
3. **Inside view**: 5 samples (3 framings: standard / pre-mortem / status-quo, over Gemma and flash-lite,
   temperature 0.7) read the research and the prior, must start from the prior and name dated evidence
   for every move; <10% or >90% needs direct evidence.
4. **Calibration** (`calibrate.py`, pure math, offline-tested):
   - prior = mean log-odds of the outside samples, anchored 25% toward a 35% global YES rate;
   - final = w * median(inside log-odds) + (1-w) * prior log-odds;
   - w starts at 0.5, +0.15 with a substantive research brief (-0.2 without), +0.05 with a
     resolution-source extract, +0.1 when samples agree (log-odds spread < 1), -0.2 when they disagree
     (spread > 2.2); bounded to 0.2..0.8;
   - clamp 3..97% (8..92% when research is empty).
   So the forecast moves far from the prior (and from 50%) only when independent samples agree on real
   evidence; disagreement pulls it back to the prior, not blindly to 50%. Nothing is fitted to the bank
   labels.

## Numeric / discrete
Same as the current bot (same research, prompts, models, smoothing).

## Models and cost
Free Gemini tier only: `gemma-4-31b-it`, `gemini-3.1-flash-lite`. `gemini-3.5-flash` and Groq are left to
the live bot (small free daily caps). Per binary question: ~2 research helper calls + 7 forecast calls.
No paid model or API.

## Files
- `forecast.py`: `async def forecast(post, as_of) -> {"p"} | {"cdf"}` (evaluator interface).
- `calibrate.py`: parsing and combining rules.  `asknews_news.py`: optional AskNews search.
- `run_live.py`: thin live entry (prints only, not wired to any workflow). It is the only caller that
  passes `live=True`; the evaluator's `forecast(post, as_of)` is always leak-aware.
- `tests/test_offline.py`: `python -m bot_v2.tests.test_offline` (no network, no keys).
- `eval_request.json` + `.github/workflows/spring_eval_pair.yaml` (this branch): push a change to the
  request to run one batch of the current bot and v2 in parallel on one shared bank slice
  (`spring_eval/plan_pair.py` picks it; `run_eval.py --ids`); results and
  `score.md` / `score_pair.md` (v2 vs current, paired) go to branch `spring-eval-data`.
