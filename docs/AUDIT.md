# Audit: Sat 28 Nov, ~14:20

> Working notes from Saturday 28 Nov, kept as a record. For the current state see the [README](../README.md) and [TECHNICAL.md](TECHNICAL.md).

A full pass over the roadmap (stretch goals included), the code, the docs and the pitch claims.

## Astra's second review (Sat 28 Nov, ~20:30): two timing bugs, fixed

Astra scored the build 8.5/10 and found two bugs that could distort a recommendation. We reproduced both to the euro and fixed them, with tests (`timing_locks` in `test_world.py`):
- A later switch repriced orders that had already shipped. Switching from holding prices to a surcharge on 15 Dec added €60,600 and €50,600 to the two orders that had shipped by then (€111,200 of retroactive revenue). The state now keeps a dated timeline of tariff responses (`State.set_tariff`, `econ.tariff_at`), and each order pays the terms in force on its ship date.
- US assembly started its ramp-up from the case date, whenever it was chosen. Choosing it on 20 Jan moved the same four orders as choosing it in November. The ramp-up now starts on the day leadership commits. Chosen on 20 Jan, the cell opens after the last order ships and moves none; chosen on 15 Dec, it takes only the last two.

Astra also asked us to show the range of effort assumptions the pay-plan finding holds over. `breakplan.effort_range` computes it: the pay plan is the single biggest risk while SEA effort falls below 74%, and breaks the drafted plan on its own below 61%. The AI runs measured about 33%. The range is on the home page under the headline number.

Astra's follow-up asked for one decision demonstrated end to end, and for an answer to "what if your AI is wrong?". Both are built at `/stress` (`rehearsal/stress.py`, `stress_test` in the tests). The search didn't confirm Astra's illustrative story (SEA realigned is not the recommendation once reactions count), so the page follows what the model found. Every way the US plan breaks runs through Harbor Ridge. Holding prices keeps it on side at a stated price. The €1M US reserve is what makes the SEA alternative fragile.

## Fixed in this audit

| Hole | Found by | Fix |
|---|---|---|
| The pitch's opening line ("the register bets the tariff stays low *and* high") was found by hand, not computed, and the roadmap's cross-decision conflict check was never built | us | `world.assumption_conflicts()` scans holding ranges across the register; new issue `register-bets-both-ways` |
| The €6M spearhead is labelled "reversible" with high impact, a planted trap we missed | the plain-prompt baseline | new issue `spearhead-reversibility` |
| Duty ignored customer delays: an order delayed past 1 Feb still paid 15% after a tariff deal, which is what our AI customers did | Hydrogen (verified) | `econ.effective_ship_date()`; customers now see their shifted ship date |
| After realignment, the AI CEO's prompt still showed the *unaligned* announcement | Hydrogen (verified) | the CEO gets the same text as the actors |
| `/chat` returned 500 on a malformed date | Hydrogen (verified) | guarded |
| In the held-out check, the word "singapore" could falsely credit the code with finding H2 | Hydrogen (verified) | matches the injected text only |
| On long prompts, hidden reasoning used the whole output budget, the reply came back empty, and the engine silently used the rule-based policy | us (cost $1.19) | `llm.py` retries once with reasoning off and the engine warns loudly. All 741 past live replies were real |
| The pitch said "14% → 33-40%" (a cherry-picked baseline) and "35/35 checks", and had no validation results | us | corrected; backtest, baseline and cross-model results added |

Hydrogen claims that were wrong:
- `/api/state` does not use a 0.5 holiday factor; the default is 0.576, which matches the data.
- "4/11 customer revolt": the data shows only 4 protection requests.
- No data supports a Tampere engineering drain.
- Merging into `master`: the user said no.

## Roadmap status

| Item | Status |
|---|---|
| Engine, 18 actors, information boundaries, LLM CEO, shocks, grounding | done |
| Live runs + seeded experiment | done ($0.55) |
| Distance to failure (breakplan, Abdo) | done; Abdo's newer `--priors` version conflicts with ours (not merged) |
| Branch recognition watcher + blind spot | done, live |
| Backtest 2025 surcharge | done ($0.05) |
| Baseline + held-out | done on Haiku ($0.48); Qwen run pending (Abdo) |
| Step 6 matrix, war-room brief, replay | done, live |
| FX check | done |
| Fresh-eyes pass in the product (from the baseline) | missing: a cached plain review of the *clean* data, shown next to the code's issues (~$0.08, one call) |
| Atenos-format export (proposed register rows) | missing on the web: breakplan can write `instruments_generated.csv`, but no judge sees it, and the pitch claims it |
| Per-executive pre-reads | missing, though the pitch describes them. A code-only version per person in `people.csv` costs nothing |
| 3-seat executive table (CEO/CFO/COO) | missing (engine change, plus credit for a live demo) |
| "Unpriced reactions" log | missing (stretch) |
| Judge seat on the web (play Harbor Ridge) | CLI only (stretch) |
| Grounding ≥99% | 98.1-98.2% (stretch) |
| Use Abdo's 148-world priors in our model | pending: his numbers are in his UPDATES.md (raw logs not shared). Cite them labelled; don't merge his branch |
| Eevo | skipped (stretch) |
| `graphify --update` | stale |
| Write-up on the platform, demo script, 2 rehearsals, backup video, pick Atenos on the hub | not started |

## Remaining risks a judge could poke

- The offline euro values rest on invented share-gain rates. Present ratios and robustness instead of euros; the UI already says "read the ranking".
- The AI regulator depends on the model (Haiku 0/39, Qwen 98%), so present it as a decision point.
- Samples are small: backtest 5 seeds, baseline 3 seeds, held-out 4 items. Call the results a direction, not a rate.
- The judge is the same model family as the reviewers.
- The demo depends on the live Maritime URL. Keep a local fallback (`py -3 rehearsal\web.py`) and screenshots.

## Alignment with how Atenos will judge

Atenos sets its own criteria and hasn't published them, so the brief's own words are the best proxy.

| The brief asks for | Where we answer it | Status |
|---|---|---|
| "How others, **outside and inside** the company, will respond" | 18 actors, including inside ones (sales director, SEA team, Brno, AI CEO), with information boundaries; `/replay` | strong |
| The 6-step loop (move → reactions → world update → company response → next round with surprises → compare) | engine rounds, shocks and the AI CEO; Step 6 matrix "how to strengthen each" | strong |
| Plans | Step 6 option matrix | done |
| Contingencies | "pre-agree" levers per breaking set; the watcher's pre-agreed responses | done |
| Decision points | dated decision points with owners (dashboard), plus triggers from the register's thresholds | added in this audit |
| Risks | 20 computed issues, failure chains, distance to failure | strong |
| Signals to watch | watcher, branch recognition, blind spot; proposed instruments | strong |
| Expose weaknesses, interactions and opportunities | weaknesses: issues; interactions: register-bets-both-ways, rebate drain, Brno shared by US/EU; an opportunities panel | opportunities added in this audit |
| "Not to predict the future" | distance to failure and coverage; nothing claims a forecast; the backtest scores direction | strong |
| A leadership team of 5-8, partial info, 1-2 meetings | war-room brief; one pre-read per executive (6 in the data) | pre-reads added in this audit |
| Fits Atenos's product (their register schema) | proposed rows in their `assumptions.csv` / `instruments.csv` format (`/register`, CSV download) | added in this audit |
| Trust (implied) | tests, grounding, backtest, baseline, held-out, misses reported | strong |
| Presentation (implied) | demo script, platform write-up, rehearsal, backup | not started |

Still weak against the brief:
- Partial information: we show what's unmonitored, but not what leadership doesn't know. A "missing signals" list, like the one the plain baseline produced, would help.
- The leadership team is a single AI CEO, not a 5-8 person table.
