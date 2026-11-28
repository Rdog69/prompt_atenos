# Live rerun on the current engine (Sat 28 Nov, evening)

The headline live numbers come from Abdo's 800 worlds on Qwen3.8-27B, run on an older engine with the SEA regulator switched off afterwards. To check them on the current engine (time-consistent production, duty from the feasible ship date, the TKDN trigger, previews that match outcomes), we reran the five plans that matter on a second model.

## Setup

- Claude Haiku 5.5 plays every actor and the CEO, through OpenRouter.
- 5 plans × 30 sampled worlds, with the same surprise draws for every plan (`run.py --live --company llm --sample 30 --independent`). Each world has its own seed, so the 30 are independent samples of the actors. A first run without `--independent` reused one seed, which made worlds with the same surprises identical (15 distinct per plan); its numbers agreed with these.
- A plan "falls short" in a world when its final value is at least 25% below its value if nobody reacts, as in Abdo's runs.
- $5.87. Grounding 97.7-98.1% per plan. No reply fell back to the rule-based actors.

Logs: `rehearsal/runs/rerun2-20261128/` (not committed; regenerate with the command above).

## Results

| Plan | Falls 25% short (Haiku, current engine) | Falls 25% short (Qwen, older engine, Abdo) |
|---|---|---|
| €6M US + hold prices | **1 of 30** | 6% |
| €6M US + US final assembly | 6 of 30 | not run |
| €6M SEA, realigned + US final assembly | 19 of 30 | not run |
| €6M SEA as drafted + hold | 19 of 30 | 32% |
| €6M SEA, realigned + hold | 21 of 30 | 18% |

## What replicates and what doesn't

**Replicates on a second model and the current engine:**
- The pay-plan effect. With the plan as drafted, the AI sales director cut SEA effort below 60% in round 2 in **25 of 30** worlds; with it realigned, in **0 of 30**. (Qwen: 89% vs 0%.)
- The US with prices held is the most robust plan (1 of 30 broken; Qwen 6%).

**Doesn't replicate:** realigning doesn't lower the share of broken SEA worlds here (19 vs 21 of 30). Two reasons, both visible in the logs:
1. **The Haiku CEO hedges.** It holds €1M back as a US option, only spent if tariffs end, in 25 of 30 drafted and 27 of 30 realigned SEA worlds. So about €5M reaches SEA, and with rival pressure the median value lands just under the break line (€1.74M against a €1.77M floor). Our quick check (`breakplan --harden`) had already flagged this: holding €1M as a US option makes every realigned SEA plan more fragile. The AI CEO does exactly what the analysis warns against.
2. **Late realignment isn't priced.** With the plan as drafted, the Haiku CEO realigns mid-flight in 30 of 30 worlds and effort recovers by round 3. The value model scores the final state, so the effort lost in between doesn't count. `econ.late_realignment_cost` prices that gap separately: about €19k of SEA margin per week.

## What we claim, then

- Robust across two models and two engine versions: the drafted pay plan makes the AI sales director cut SEA effort (25 of 30, and 89%), realigning removes it (0 of 30, and 0%), and the US with prices held is the most robust plan (1 of 30, and 6%).
- Realigning is necessary but not sufficient for SEA: how often the SEA plans end up broken depends on what the CEO does next, and an AI CEO's reflex to keep a US reserve is itself one of the weaknesses the rehearsal exposes. If leadership picks SEA, it should commit the full budget.
