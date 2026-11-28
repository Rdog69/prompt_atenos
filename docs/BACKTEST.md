# Backtest: the 2025 US pump surcharge

**Question:** if Vireon had rehearsed its 8% US pump surcharge (1 Jun 2025) with our actors, using only what it knew on 31 May 2025, would the rehearsal have shown what actually happened?

**Setup** (`rehearsal/backtest.py`):
- **Actors (Haiku 5.5):** two buyer panels (US food processors, US water utilities), the two local US pump makers (Tallgrass Pump Works, Keelson Metering) and Harbor Ridge.
- **No leakage:** every actor sees only data rows dated on or before 2025-05-31. The run aborts if any later date appears in an actor's data.
- **Conditions:** each actor answers twice, once under the surcharge and once under a no-surcharge control (Vireon absorbs the duty). 5 seeds each.
- **Scoring:** against the data for Jun–Aug 2025 (before the 15% duty on 1 Sep and the 12% surcharge in Oct), next to a persistence baseline ("the last six months repeat").
- **Cost:** 50 calls, $0.05.

## Result

| Jun–Aug 2025 | Rehearsal (surcharge) | No-surcharge control | Persistence | Actual | Direction | Within pre-set band |
|---|---|---|---|---|---|---|
| Win rate (%) | 46.4 | 55.4 | 56.4 | **44.2** | hit | hit (±10); persistence miss |
| Lost-on-price share of losses (%) | 50.3 | 34.4 | 18.8 | **37.9** | hit | miss (+12.4, band ±10); persistence miss (−19.1) |
| Harbor Ridge volume vs a year earlier (%) | −6.4 | −1.0 | +0.9 | **−5.6** | hit | hit (±5); persistence miss |
| Local rivals' list-price change (pts) | 0.0 | 0.0 | 0.0 | **+1.5** | **miss** (all 10 replies held prices) | on the band edge (±1.5), same as persistence |
| Food minus water lost-on-price share (pts) | 7.3 | 30.0 | 24.1 | **26.9** | hit (food > water) | **miss**; persistence hit |

**Effect of the move** (rehearsal: surcharge minus control; reality: after minus before):

| | Rehearsed effect | Actual change |
|---|---|---|
| Win rate | −9.0 pts | −12.2 pts |
| Lost-on-price share | +15.9 pts | +19.1 pts |
| Distributor volume | −5.4 pts | −6.5 pts |

## Reading it honestly

- **Where it worked:** the three outcomes the surcharge actually moved. The direction was right in every case, the size was close, and persistence was beaten on error in all three:

  | Outcome | Rehearsal error | Persistence error |
  |---|---|---|
  | Win rate | 2.2 | 12.2 |
  | Lost-on-price share | 12.4 | 19.1 |
  | Harbor Ridge volume | 0.8 | 6.5 |

  The control isolates the move: without the surcharge, the same actors predict almost no change.
- **Miss 1, the rivals:** the AI rivals held prices in every seed; the real ones raised them +1.5 pts in July. The strategic point still holds: rivals did not match the 8%, which left a gap of about 6.5 pts. But "rivals hold" is not what happened.
- **Miss 2, the segments:** under the surcharge, the AI water utilities became nearly as price-driven as the food processors (33–50% of losses on price). The real utilities stayed relationship- and tender-driven (23%). The actors over-generalise price sensitivity. Persistence was better here.
- **Overshoot:** the lost-on-price share (50% vs 38%) overshoots, although the seed range (37–55%) contains the actual.
- **Grounding:** 93.8% here, against 98% in the main engine. These prompts don't hand the actors pre-computed figures.
- **Caveats:**
  - one episode, 5 seeds, small monthly deal counts (29 losses in the window);
  - "actual change" is before vs after, not a controlled experiment (the 11.7% duty from May is in both periods);
  - the macro tariff path mirrors real 2025 US–EU events the model may know, but the outcomes scored are fictional and not public.

**What it means for the main rehearsal:** trust the actors on the direction and rough size of customer and distributor reactions to a price move. Don't trust them on rival pricing (they under-react) or on segment differences (they flatten them). Those are flagged in the rehearsal outputs as known biases.
