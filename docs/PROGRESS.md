# Progress log (branch `frank/rehearsal-engine`)

> Working notes from Saturday 28 Nov, kept as a record. For the current state see the [README](../README.md) and [TECHNICAL.md](TECHNICAL.md).

What we built, in order, with the reasoning and the results. Costs are actual.

## Saturday 28 Nov

1. **Brief chosen: Atenos, "See the response before you move".** Viran's dataset starts in Dec 2025, so it can't support a re-tender backtest, and "contract ends" is Viran's own example. Atenos gives a rich mock company (Vireon, 31 CSVs) with planted problems.
2. **Deterministic world model** (`world.py`). Every euro, hour and threshold is computed from the CSVs. Tests reproduce all 19 case figures, including the EUR 6.2M of open orders, the 31% -> 18% margin, the EUR 620k extra duty and the one historical rebate (EUR 32,068).
3. **Tripwire detector** re-reads every instrument from raw data. It found that **Brno's tripwire fired unrecorded** (368 h vs 400; the register says 410). Mutation-tested on 1,836 altered datasets: 100%.
4. **Rescope to coupled decisions:** the EUR 6M 2027 spearhead (SEA / US / split / SEA with incentives realigned) x the US tariff response (hold / surcharge / targeted / share), in two worlds (tariffs stay / tariff deal).
5. **"What would have to be true":** SEA must win **>=2.45x** the share points per euro that the US wins, even if tariffs never end; 3.70x at today's 27% odds of tariffs ending. Computed from data market sizes and margins.
6. **18 actors** (11 customers as separate agents with knock-on effects, distributor, US rival, SEA rival, SEA regulator, sales director, SEA team, Brno), phased rounds, surprises, contingency responses previewed in euros, failure chains, an assumptions registry, a grounding checker.
7. **Team review** (Abdo's PLAN.md and his Claude's critique). Adopted after verifying each against the data:
   - price losses are pumps, not separators (6 of 89);
   - the 30% lost-on-price reading is noise (3 of 10 deals; trailing 43%);
   - protection customers renew service in December;
   - Brno's European hours fell 38%;
   - unmonitored SEA assumptions;
   - the renewal tripwire fired with no action;
   - the SEA rival's service centre in Ho Chi Minh City;
   - US share erosion predates the tariff;
   - the tariff-end branch.

   The Christmas dip is measured from data (57.6%), which makes Brno borderline: on time needs >=374 h/wk.
8. **Knowledge graph** of the repo (`graphify-out/`).
9. **Maritime:** a judge-facing web app and signpost watcher, deployed as a public web agent. A 6-hourly scheduled check runs via `/schedules`. Free within the Growth credit.
10. **First live LLM runs** (Haiku 5.5 actors + LLM CEO; about $0.05 and 2 minutes per 3-round run). They exposed and we fixed:
    - information leaks (outside actors saw internal plans and staffing);
    - our own announcement text contradicting the realignment lever (the actors flagged it);
    - the CEO chasing previews that ignore reactions;
    - grounding-checker bugs.
11. **Seeded experiment** (4 seeds x 2 conditions):
    - an unaligned announcement cut SEA effort to 0.35 / 0.30 (2/2);
    - aligned rounds held at 0.85-0.90 (26/26);
    - the AI CEO realigned incentives on its own in 4/4 runs.

    The measured values now drive the offline model. Grounding 98.1-98.2%.

**OpenRouter spend to date: $0.55 of $30. Maritime: inside the plan credit.**

## Next

See the status table at the end of [ROADMAP.md](ROADMAP.md): merge break-the-plan with the measured effort, branch recognition in the watcher, the 2025 backtest, baseline + held-out test, per-executive pre-reads, then the write-up and demo.
