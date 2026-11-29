# Roadmap (deadline Sun 29 Nov, 15:00)

> Working notes from Saturday 28 Nov, kept as a record. For the current state see the [README](../README.md) and [TECHNICAL.md](TECHNICAL.md).

Principle: **be undeniably strong at the core (a rehearsal that's correct, grounded and testable), then add novelties that are real capabilities, not decoration.** Every novelty must change what a leadership team decides, or how much they can trust the rehearsal.

## Rescoped core

**The move under test is the €6M 2027 spearhead decision (Southeast Asia vs US vs split), coupled with the open US tariff response.** That's the real "big move", and it's where most of the planted issues interact. The tariff response becomes a coupled sub-decision, not the whole demo.

1. **Two coupled scenarios on one world model**
   - Spearhead: SEA / US / split, plus "strengthened" variants (e.g. SEA with incentives realigned).
   - Tariff: hold / surcharge / targeted / share.
   - Coupling: tariff moves change US relationships, Harbor Ridge's stance and US volume, which feed the spearhead economics once tariffs end.
2. **Actors.**
   - Outside: per-customer agents (11 US accounts, with knock-on effects between peers), Harbor Ridge, Tallgrass (US rival), an SEA regional competitor, an SEA public-procurement regulator (local-content rules).
   - Inside: sales director (incentive-driven), SEA sales team (hiring and attrition under the 2027 plan), Brno/COO, CFO.
3. **Code owns the numbers.** Margins, duty, capacity, budget, rebate and service value over a time horizon. LLM replies are validated against JSON schemas and clamped.
4. **Grounding gate.** At least 95% of numbers in actor claims must trace to the prompt. Ungrounded claims are shown, not hidden.
5. **Outputs the brief asks for:** plans, contingencies, decision points, risks, signals to watch, as a **branch map** plus rows in Atenos's own schema.

## Critique → status

| # | Weakness found | Fix | Status |
|---|---|---|---|
| 1 | The compare table was circular (rule-based actors) | LLM actors, many seeded runs, report the spread; offline policies kept only as a fallback | wired, awaiting spend go-ahead |
| 2 | One call played all 11 customers | One agent per customer, run in parallel; each sees peers' visible moves from earlier rounds (same segment, plus big accounts) | in progress |
| 3 | The headline moment never fired on its own | Response policy accepts partner demands that are feasible *now*; a surprise (third fitter leaves) can later break them. Judge mode can force it | in progress |
| 4 | The spearhead move wasn't simulated | It becomes the main scenario (see above) | in progress |
| 5 | One-off margin mixed with annual service revenue | `horizon_years` × US service margin (45.3%, from data) | registry done, wiring in progress |
| 6 | Assumptions were hidden in code | `assumptions.py` registry with source labels; `--set key=value`; UI sliders later | done |
| 7 | Self-graded eval, too few items | Baseline comparison, LLM judge plus hand-checks, held-out anomaly injection, historical backtest | planned |
| 8 | Untested with a real LLM; latency | Parallel calls, disk cache (replays are instant and free), cached demo runs | client done |
| 9 | The surcharge outlived the tariff | The surcharge can only pass through duty above 5% | done |
| — | A weak eval item ("stale" probability reading 31% → 27%, same band) | Removed | done |

## Novelties (non-gimmick), in priority order

1. **Backtest on Vireon's own history.** Freeze the world at May 2025 and rehearse "add an 8% surcharge to US pumps". Compare against what the data shows happened: lost-on-price share 14% → 33–40% → 50%, rivals followed by only +1.5%, volume fell. That gives a validation score for the actor models before we trust them on 2026.
2. **Cross-decision conflict check ("your two open decisions are one decision").** Read the decision register and flag load-bearing assumptions that contradict each other (tariff stays *below 10%* vs tariff stays *high*), plus incentives that contradict strategy. Then rehearse the decisions jointly.
3. **Branch map → signposts → pre-committed responses.** Every dangerous branch found in rehearsal becomes an instrument with a threshold and a pre-agreed response and owner, written in Atenos's format (`decisions.csv` / `assumptions.csv` / `instruments.csv` columns). When reality comes in, it grades the rehearsal (which actors behaved as simulated), so the model calibrates per company over time.
4. **Distance to failure.** An adversarial search for the smallest combination of actor moves that breaks each plan. It reports robustness, not probability. Uses CSC GPUs (vLLM) for breadth; falls back to cheap API models.

## Evaluation plan (the numbers we will show)

| Metric | How | Target |
|---|---|---|
| Deterministic correctness | `test_world.py` case figures + mutation test | 100% (done) |
| Grounding rate | `grounding.py` over all actor replies in all runs | ≥ 95% |
| Planted-issue recall vs baseline | Our report vs a plain prompt given the same brief + all CSVs, same model, 5 seeds each, LLM judge plus hand-check | ours clearly higher; report the honest numbers |
| Held-out anomaly recall | Inject *new* anomaly types nothing was hand-coded for (e.g. US domestic-content rule for water utilities, Singapore sales attrition, Harbor Ridge signing a rival line), run end to end | report per anomaly, ours vs baseline |
| Backtest agreement | 2025 pump-surcharge episode: direction and magnitude band of each actor response vs the data | report per response |

We won't claim "X% accurate prediction". The brief says the aim is not to predict the future, and a judge would rightly discount it.

## Stretch goals

- Web UI: the judge sits in a seat (Harbor Ridge or the CEO), assumption sliders, rewind and branch, a side-by-side compare.
- Eevo (Upright) for step 6: options × stakeholders → expected value per stakeholder.
- Maritime: a 24/7 watcher that re-reads the instruments and fires pre-committed responses (side prize).
- Per-executive pre-reads for the leadership meeting.
- Approval receipts for pre-committed responses (reuse agent-trust-kit, disclosed).

## Timeline

| When | What |
|---|---|
| Sat 13:00–17:00 | Rescoped engine: spearhead + coupled tariff, per-customer agents, horizon, grounding gate |
| Sat 17:00–20:00 | First paid runs (after go-ahead), backtest, cross-decision check |
| Sat 20:00–24:00 | Branch map + Atenos-format output, baseline + held-out evals |
| Sun 08:00–12:00 | UI, cached demo runs, distance to failure if CSC is up |
| Sun 12:00–14:30 | Write-up, screenshots, pitch rehearsal; submit before 15:00 |

---

## Status update (Sat afternoon)

| Item | Status |
|---|---|
| Live LLM actors + grounding gate | **Done.** 5 live runs + a seeded experiment; grounding 89% -> 98.1-98.2% (target >=99%) |
| Per-customer agents with knock-on effects | **Done**; customers see peers' visible moves |
| Spearhead scenario coupled with the tariff response | **Done** |
| LLM CEO chair | **Done**; keeps the move under test, sees what actors said, previews labelled "before reactions" |
| Shocks sampled with probabilities | **Done** (`--sample N`) |
| Information boundaries (inside vs outside actors) | **Done.** The first live run exposed leaks, which are now fixed |
| Christmas dip measured from data | **Done** (57.6%); Brno is borderline: on time needs >=374 h/wk vs 368 actual |
| Eval checklist | **18 computed issues** |
| Measured actor behaviour feeding the offline model | **Done**: sales effort 0.33, SEA hiring 0.38 under the drafted plan |
| Maritime: judge-facing web app + 24/7 watcher | **Live**: https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/ (6-hourly scheduled check) |
| Distance to failure | **Merged** (`breakplan.py`, by Abdo) with measured effort 0.33 / hire fill 0.38 and measured priors (2 of 2, Laplace 0.75). Drafted SEA plan breaks on 1 event at 20/25/30% loss (−€1.01M of €2.36M); realigned needs 2-3+ |
| Backtest 2025 pump surcharge | **Done** ($0.05): direction 3/3 on the outcomes the move changed, beats persistence on all 3; misses: rival pricing, segment gap (docs/BACKTEST.md) |
| Branch recognition ("rehearse once, recognise the branch later") | **Done**: 5 rehearsed branches as instrument patterns in `watcher.py`; consequence recomputed at the live reading; pay-plan branch flagged as a blind spot; tested (case date / 20 Jan between branches / 15 Feb flipped) |
| "Unpriced reactions" log | Next |
| Baseline + held-out anomaly test | **Scripts ready** (`baseline.py`, `heldout.py`): plain vs tool-augmented reviewer, strict LLM judge on P1-P18 + 4 held-out anomalies (code alone catches 0/4). To run on Roihu (free; `docs/ROIHU_RUN_PROMPT.md`) or on OpenRouter Haiku (~$0.07) |
| Per-executive pre-reads | Next (~$0.50) |
| Step 6 option matrix + "strengthen each" (web `/`) | **Done**: 5 options plus the US final assembly option as a decision point with a "what would have to be true" bound (about €1.78M/yr) |
| War-room brief (web `/`, top) | **Done**: most robust option + what to pre-agree, top 3 ways the draft breaks, tripwires firing today, blind spot |
| Replay of a recorded live run (web `/replay`) | **Done**: round-by-round, inside/outside visibility badges, no API calls |
| FX check (real ECB data) | **Done**: a small cushion (euro 1.7-4.1% cheaper than at the order dates), not an amplifier |
| n=2 priors labelled honestly | **Done**: "pilot" instead of "measured" |
| Write-up, demo script, rehearsal, pick Atenos on the hub | Sunday morning; submit by 14:30 |
