# Backtest: two US price moves from the case's 2025 history

**Summary.** We rehearsed two real moves from the case's own record, each with the actors frozen at the day before. Across both, the rehearsal called the direction of all 6 outcomes the moves changed (win rate, how many losses are blamed on price, distributor volume). It got the win rate within 2.2 points both times. It errs the same way both times: it overstates how much customers blame price. Episode 2 was run with the scoring rules and bands of episode 1, unchanged.

| Episode | Directions right (outcomes the move changed) | Win rate: rehearsal vs actual | Closer than "nothing changes" |
|---|---|---|---|
| 1. 8% surcharge, Jun 2025 | 3 of 3 | 46.4% vs 44.2% | 3 of 3 |
| 2. Surcharge 8% → 12%, Oct 2025 | 3 of 3 | 40.0% vs 40.7% | 1 of 3 (win rate) |

# Episode 1: the 8% US pump surcharge, Jun 2025

If Vireon had rehearsed its 8% US pump surcharge (1 Jun 2025) with our actors, using only what it knew on 31 May 2025, would the rehearsal have shown what happened next in the data? The 2025 history is part of the supplied case, so it is synthetic like the rest of the data; this tests the actors against the case's own record, not against real-world events.

## Setup

The code is in `rehearsal/backtest.py`.

- Actors (Haiku 5.5): two buyer panels (US food processors, US water utilities), the two local US pump makers (Tallgrass Pump Works, Keelson Metering) and Harbor Ridge.
- Every actor sees only data rows dated on or before 2025-05-31. The run aborts if any later date appears in an actor's data.
- Each actor answers twice, once under the surcharge and once under a control where Vireon absorbs the duty. 5 seeds each.
- Scoring is against the data for Jun-Aug 2025, before the 15% duty on 1 Sep and the 12% surcharge in Oct. A persistence baseline ("the last six months repeat") is scored alongside.
- 50 calls, $0.05.

## Result

| Jun-Aug 2025 | Rehearsal (surcharge) | No-surcharge control | Persistence | Actual | Direction | Within pre-set band |
|---|---|---|---|---|---|---|
| Win rate (%) | 46.4 | 55.4 | 56.4 | **44.2** | hit | hit (±10); persistence miss |
| Lost-on-price share of losses (%) | 50.3 | 34.4 | 18.8 | **37.9** | hit | miss (+12.4, band ±10); persistence miss (−19.1) |
| Harbor Ridge volume vs a year earlier (%) | −6.4 | −1.0 | +0.9 | **−5.6** | hit | hit (±5); persistence miss |
| Local rivals' list-price change (pts) | 0.0 | 0.0 | 0.0 | **+1.5** | **miss** (all 10 replies held prices) | on the band edge (±1.5), same as persistence |
| Food minus water lost-on-price share (pts) | 7.3 | 30.0 | 24.1 | **26.9** | hit (food > water) | **miss**; persistence hit |

Effect of the move (rehearsal: surcharge minus control; reality: after minus before):

| | Rehearsed effect | Actual change |
|---|---|---|
| Win rate | −9.0 pts | −12.2 pts |
| Lost-on-price share | +15.9 pts | +19.1 pts |
| Distributor volume | −5.4 pts | −6.5 pts |

## What it got right and wrong

The rehearsal got the three outcomes the surcharge actually moved. Direction was right in all three, size was close, and the error was smaller than persistence's every time:

| Outcome | Rehearsal error | Persistence error |
|---|---|---|
| Win rate | 2.2 | 12.2 |
| Lost-on-price share | 12.4 | 19.1 |
| Harbor Ridge volume | 0.8 | 6.5 |

The control isolates the move: without the surcharge, the same actors predict almost no change.

It missed on the rivals. The AI rivals held prices in every seed, while the real ones raised theirs 1.5 pts in July. Rivals still didn't match the 8%, which left a gap of about 6.5 pts, so the strategic reading survives, but "rivals hold" is wrong.

It also missed on the segments. Under the surcharge, the AI water utilities became nearly as price-driven as the food processors (33-50% of losses on price). The real utilities stayed driven by relationships and tenders (23%). The actors over-generalise price sensitivity, and persistence did better here.

The lost-on-price share overshoots (50% vs 38%), although the seed range (37-55%) contains the actual. Grounding was 93.8%, against 98% in the main engine, because these prompts don't hand the actors pre-computed figures.

Caveats:
- one episode, 5 seeds, and small monthly deal counts (29 losses in the window);
- "actual change" compares before and after, so it is not a controlled experiment (the 11.7% duty from May is in both periods);
- the macro tariff path mirrors real 2025 US-EU events the model may know, but the scored outcomes are fictional and not public.

For the main rehearsal, trust the actors on the direction and rough size of customer and distributor reactions to a price move. Don't trust them on rival pricing, where they under-react, or on segment differences, which they flatten. The rehearsal outputs flag both as known biases.

# Episode 2: the surcharge raised from 8% to 12%, 1 Oct 2025

Same five actors, same questions, same scoring rules and bands, fixed before the run. The actors see only data dated on or before 30 Sep 2025, including the first surcharge and the rivals' 1.5-point raise. The window is Oct-Dec 2025, before the rivals' next price move in March 2026. The control keeps the surcharge at 8%. Haiku 5.5, 5 seeds, 50 calls, $0.06. Log: `rehearsal/runs/backtest-oct25-20261128-224531.json`.

| Oct-Dec 2025 | Rehearsal (12%) | Control (8%) | Persistence | Actual | Direction | Within band |
|---|---|---|---|---|---|---|
| Win rate (%) | 40.0 | 42.0 | 47.7 | **40.7** | hit | hit (±10) |
| Lost-on-price share of losses (%) | 59.9 | 43.0 | 35.7 | **45.7** | hit | miss (+14.2) |
| Harbor Ridge volume vs a year earlier (%) | −7.0 | −4.0 | −0.4 | **−2.0** | hit | miss (−5.0, band ±5) |
| Local rivals' list-price change (pts) | 0.3 | 0.1 | 0.0 | **0.0** | miss by the rule (one seed of five raised 1 pt; four held) | hit (±1.5) |
| Food minus water lost-on-price share (pts) | 6.7 | −3.3 | 14.3 | **8.8** | hit (food > water) | hit (±15) |

Error against persistence ("the last six months repeat"):

| Outcome | Rehearsal error | Persistence error |
|---|---|---|
| Win rate | 0.7 | 7.0 |
| Lost-on-price share | 14.2 | 10.0 |
| Harbor Ridge volume | 5.0 | 1.6 |

What it shows:
- The win rate was right both times: within 2.2 points in June and 0.7 in October, and much closer than persistence both times.
- The price-blame bias repeats. The AI overstates the share of losses blamed on price in both episodes (+12 and +14 points). The error always runs the same way, so the main rehearsal flags it as a known bias.
- The distributor overreacted to the second raise. Harbor Ridge resisted in all 5 seeds and forecast −7% where the real drop was −2%. This bias flatters our "hold prices" advice, so we tested it. Even if Harbor Ridge resisted a surcharge no more often than it resists held prices (9% instead of the measured 43%), holding still comes out ahead in the stress test (€2.73M vs €2.59M expected for a full surcharge, 1,000 worlds). The advice doesn't rest on the distributor's overreaction.
- On the rivals: in June the real rivals raised and the AI held. In October the real rivals held and four of five AI seeds held, but one seed raised 1 point, which pushes the average over the pre-set 0.25-point line, so it scores as a miss. The AI's rivals seem to hold by default, so even a hit here wouldn't show skill.
- On segments, food processors came out more price-driven than water utilities this time, as in reality. In June the AI flattened that gap.

Caveats: the US hiring freeze started the same day as the raise, so the actual change isn't the surcharge's effect alone. Grounding was 89.2%. Both episodes come from the same synthetic case, and the deal counts are small (35 losses in the window).
