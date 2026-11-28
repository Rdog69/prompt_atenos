# Rundown: the problem, our solution, and what we found

*Team Mi Bomba (Frank + Abderahim) · Aaltoes Prompt Strategy Hackathon · Atenos challenge · Sat 28 Nov 2026*

One page per idea, plain language. Details live in the linked files.

---

## 1. The challenge

**Atenos asks:** *"How might AI help a leadership team find out how others, outside and inside the company, will respond to a strategic move, before they commit to it?"*

**Why it matters:**
- Strategies rarely fail because the idea was bad. They fail because the world answered in a way nobody played through:
  - a rival matches a price cut;
  - a distributor demands better terms;
  - top performers leave.
- Leadership teams (5–8 people, a few weeks, partial information, one or two meetings) rarely rehearse a move more than once, or from more than a few perspectives.

**The brief's framework, "Strategic Response Simulation":**
1. Choose a move.
2. Actors react.
3. Update the world.
4. The company responds.
5. Next round, with second-order effects and surprises.
6. Compare the alternatives and strengthen each.

**The outputs it asks for:** plans, contingencies, decision points, risks and signals to watch. It says the aim is **not to predict the future but to expose weaknesses, interactions and opportunities.**

**Atenos's hidden hint:** their mock data is shaped like a product: decisions → load-bearing assumptions → instruments with thresholds → readings → tripwires. They monitor decisions **after** they're made. The challenge asks about **before**.

---

## 2. The case: Vireon

A fictional industrial pump maker: €520M revenue, 11 countries, plants in Tampere (Finland) and Brno (Czechia). The case date is **23 Nov 2026**. The data is 31 CSV files plus a background PDF.

Two decisions are on the table at once:

| Decision | Options |
|---|---|
| **The €6M 2027 "spearhead" budget** | The sales director proposes putting it all into **Southeast Asia (SEA)**, because US tariffs make the US hard. Alternatives: the US, or a split. |
| **The US tariff response** | The US raised the tariff on EU process equipment from 5% to 15% on 1 Nov. 11 open orders (€6.2M) see their margin fall from **31% to 18%**, and 4 customers ask for price protection. Options: hold prices, surcharge, honour protection only ("targeted"), or share the duty 50/50. |

---

## 3. What's hidden in the data

The data is full of planted traps. Our code **computes 20 of them** (`rehearsal/issues.py`). The most important:

| # | Problem | Evidence |
|---|---|---|
| 1 | **The register bets the tariff stays low *and* high.** "Hold US prices" holds only below 10% duty; the SEA proposal's own instrument holds only at 12% or more. No duty level keeps both decisions safe. | `assumptions.csv`, `instruments.csv` |
| 2 | **The 2027 pay plan works against the SEA proposal.** 60% of the sales director's bonus is US bookings; the 1.5× accelerator applies to North America only; SEA hires get no commission for 6 months; executive share awards count the Americas only. It's dated December, **so it can still be changed.** | `incentive_plan_2027.csv` |
| 3 | **A tripwire fired and nobody recorded it.** Brno's US assembly hours are 368–372 a week (threshold 400); the register still says "armed, 410". | `brno_assembly_hours_weekly.csv` vs `decisions.csv` |
| 4 | **Brno is borderline on delivery.** With the Christmas dip measured from data (57.6%), on-time delivery needs ≥ 374 h a week. One more fitter leaving (328 h) means 3 late orders. | |
| 5 | **"What would have to be true":** per euro, SEA must win ≥ 2.45× the market share the US wins, even if tariffs never end, and 3.70× at today's 27% odds of tariffs ending. The proposal never says so. | market + margin data |
| 6 | **Percent vs euros:** SEA grows faster in %, but the US adds **twice the demand in euros** (+€98M vs +€48M a year). | `dosing_pump_market_annual.csv` |
| 7 | **The price problem is pumps, not separators** (83 of 89 US price losses), so a separator surcharge hits the line that *wasn't* losing on price. | `us_pipeline_deals.csv` |
| 8 | **The 4 protection customers ship first and hold €544k/yr of service contracts**; two renew in December, right when a surcharge would land. | orders × service renewals |
| 9 | **The €6M rests on unwatched assumptions:** the SEA assumptions have no owner and no instrument. | `assumptions.csv`, `instruments.csv` |
| 10 | **Harbor Ridge's growth rebate is paid from the same international budget,** so if US volume recovers, the SEA money funds the US distributor. | `incentive_plan_2027.csv` |

Plus: overdue follow-ups, the service-renewal tripwire fired with no action, a noisy "weakened" indicator (3 of 10 deals), an SEA rival already in Ho Chi Minh City, and the €6M labelled "reversible" despite high impact.

---

## 4. Our solution: a flight simulator for leadership decisions

**The idea:** a pilot doesn't wait for an engine to fail; they practise in a simulator. We built that simulator for a leadership decision.

### How a rehearsal works (the brief's six steps, one to one)
1. **Choose a move:** 4 spearhead options (SEA / US / split / SEA with the pay plan realigned) × 4 tariff responses = **16 plans**.
2. **Actors react:** **18 AI actors**, each with its own brief and only the information it would really have.
   - **Outside:** 11 US customers (one agent each; they see each other's public moves, so reactions spread), the distributor Harbor Ridge, US rival Tallgrass, an SEA rival and an SEA regulator.
   - **Inside:** the sales director, the SEA team and the Brno plant.
3. **Code updates the world:** margins, duty, service contracts, Brno's day-by-day schedule, share gain, budget.
4. **The company responds:** an AI CEO picks from options that the code has priced in euros.
5. **Next round:** second-order effects plus sampled surprises (a fitter leaves, a tariff deal, a rival poaches sellers, Harbor Ridge signs a competing line).
6. **Compare and strengthen:** distance to failure, the hedge for each weak point, and an option matrix.

### The key design rule: AI decides, code computes
- Actors return a **decision, never a number** (e.g. "cancel", "resist", "SEA effort 0.2").
- Every euro, hour and deadline is computed by tested code from the 31 CSVs.
- Every number an actor cites in its reasoning is checked against what it was given: **98–99% trace back.**
- Every number that isn't in the data is labelled in one registry (`assumptions.py`) and can be changed.

### What a leadership team gets
- **War-room brief:** the decision on the table, dated decision points with owners, opportunities, and tripwires already firing.
- **Option matrix:** each plan's distance to failure, plus the pre-agreeable lever that fixes each weak point.
- **One pre-read per executive.**
- **Proposed register rows in Atenos's own format** (`assumptions.csv` / `instruments.csv` columns).
- **A 24/7 watcher:** it re-reads the instruments, flags fired-but-unrecorded tripwires, and recognises **which rehearsed branch reality is on** ("we're on the *Brno squeeze* branch, and here's the response you agreed"). It also flags blind spots that no instrument can see.

**Rehearse once, recognise the branch later.** This connects Atenos's monitoring (after the decision) to the challenge (before it).

**Live:** https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/, hosted on Maritime. Pages: `/replay`, `/watch` (with a time leap), `/prereads`, `/register`.

---

## 5. Break the plan (distance to failure)

**Question:** *how many things must go wrong before this plan breaks?* "Breaks" means it loses at least 25% of its expected value.

**How:** the code tries every combination of up to 4 adverse events (actor reactions and surprises), each counted only if the plan itself provokes it. For example, a customer only walks away over a surcharge if the plan surcharges them. It reports:
- the **smallest breaking sets**, ranked by how plausible they are;
- for each set, the **response to agree in advance**, how much loss it prevents, and its cost if nothing happens;
- **no-regret moves**;
- **signposts**, written as instrument rows.

This measures robustness, not a forecast, which matches "not to predict".

**Measured live (Haiku, same 8 worlds per variant):** if the CEO is never allowed to realign, SEA effort collapses to 0.32 and the median outcome falls ~39% (€1.9M → €1.16M). Realigning up front or mid-flight ends at about the same value, but only up front avoids the effort dip in between (`results/realign_timing.md`).

**Headline (using the pilot and measured probabilities):** the proposal as drafted (€6M SEA, prices held) **breaks after 1 event**, the sales director deprioritising SEA as their pay plan rewards. **Realigning the pay plan before it's signed moves it to 3 events.** The fix costs nothing in the model; renegotiating pay has real-world costs the model doesn't include.

---

## 6. Scale: 800 live rehearsals on a supercomputer

**Setup:**
- **Where:** CSC's Roihu supercomputer (NVIDIA GH200 GPUs).
- **Model:** the open model Qwen3.8-27B, served locally with CSC's vLLM module.
- **Cost:** no OpenRouter credit; the engine runs unchanged.
- **Scope:** 16 plans × 50 sampled worlds = **800 full 3-round rehearsals**, 0 failures.
  - Run 1: 1 GPU, 78% busy.
  - Run 2: a full 4-GPU node, ~90% busy, 42 minutes.
  - ≈ 840 CSC billing units in total.

**What the AI actors actually did:**

| Reaction | How often | 95% interval |
|---|---|---|
| Sales director cuts SEA effort when the pay plan is **not** realigned | **89%**, down to effort 0.2 | 85–92% |
| …when it **is** realigned | **0%** | 0–1% |
| SEA hiring stalls: not realigned / realigned | 93% / 30% | |
| A surcharged **price-protection** customer drops its service contract | **27%** | 25–29% |
| A surcharged customer without protection drops service / cancels | 10% / 9% | |
| Harbor Ridge resists: US budget + no surcharge → no US budget + surcharge | **9% → 88%** | |
| Sales director runs the **US half of a split budget** at ~35% effort | **94%** of split worlds | 189/200 |

**Harbor Ridge, both causes separated:**

| | no surcharge | surcharge |
|---|---|---|
| US budget | 9% | 43% |
| no US budget | 46% | 88% |

**Stability:** worlds 0–24 and 25–49 agree within **2 points** on average (max 6). The incentive effect also appears with a second, different model (Claude Haiku: effort 0.30–0.35 unaligned, 0.85–0.90 aligned).

**These measured frequencies replace guesses** in "Break the plan" (`breakplan.py --priors`).

---

## 7. How we know it works (five checks)

| Check | Question | Result |
|---|---|---|
| 1. Correctness | Is the maths right? | 60 tests reproduce every case figure (€6.2M, 31% → 18%, €620k extra duty, the €32,068 rebate…). The tripwire detector is 100% correct on 1,836 mutated datasets. |
| 2. Grounding | Do actors stick to the facts? | 98–99% of the numbers actors cite trace to their inputs; 0 fallbacks to rule-based behaviour. |
| 3. Stability | Is the behaviour noise? | Halves agree within 2 points across 800 worlds; the incentive effect holds in two different AI models. |
| 4. Backtest | Is it realistic? | We froze the world at 31 May 2025 and rehearsed Vireon's real June 2025 surcharge. **Direction right on 3 of 3 outcomes**, and closer than "nothing changes" on all 3 (e.g. win rate −9 vs actual −12 points). Misses: AI rivals didn't raise prices (the real ones did, +1.5); AI water utilities became too price-driven. |
| 5. Baseline | Is it better than a plain prompt? | Given all the CSVs, a plain LLM finds **7.7 of 18** planted problems and never the ones that need arithmetic across files. Our analysis plus a fresh-eyes pass finds **15–16 of 18, and 4 of 4 anomalies we hid in the data.** |

---

## 8. Honest limits and open issues

- **The SEA regulator is the weak actor.** With Qwen it imposes a local-content rule in 99% of worlds (blocking 50% of SEA growth); with Haiku, never. So we treat it as **unmeasured**.
  - In the live 800-world runs it dominates every SEA plan: the proposal and the realigned version end up looking the same.
  - It points to a real question (Indonesia has local-content rules for public procurement), so it belongs in the brief as a **decision point**, not a measurement.
  - **Removed by replay:** because code computes every euro, we replayed all 800 recorded worlds with the same AI replies, the regulator neutralised (`rehearsal/replay.py`, no new AI calls). An unchanged replay reproduces 708/800 worlds exactly; the other 92 differ only through a later bug fix.
    - Without the regulator: realigned SEA breaks in **18%** of worlds (median €2.00M) vs **32%** as proposed (€1.94M).
    - The gap is smaller than the fast search suggests because the AI CEO realigns on its own mid-run.
    - **US + hold prices is the most robust plan (6%).**
    - Next: calibrate the regulator's brief and rerun the SEA plans for a clean measurement.
- **The fast search's percentages are structural, not measurements.** Without a mid-course company response it can differ from the live engine by ~20 points either way, so headline percentages come from the live rehearsals. The fast search shows *which* combinations break a plan and *which* response counters them; on those, both agree.
- **Share-gain rates per € are invented** (and labelled). That's why we show ratios ("what would have to be true") and robustness rather than absolute euros.
- **Known actor biases from the backtest:** AI rivals under-react on price, and AI segments are too alike.
- **Small validation samples:** 5 backtest seeds, 3 baseline seeds, 4 hidden anomalies. Read them as direction.
- **One AI CEO plays the leadership team.** The pre-reads are meant for the real 5–8 people.

---

## 9. What's where

| | |
|---|---|
| Engine, actors, web app, validation | `frank/rehearsal-engine` branch (`rehearsal/`, `docs/`) |
| Distance to failure, measured priors, run analysis | `abderahim` branch: `rehearsal/breakplan.py`, `rehearsal/measured.py`, `rehearsal/analyze_runs.py` |
| 800-run results | `abderahim`: `results/roihu-20261128/analysis.md`, `measured_priors.json` |
| Team status log | `abderahim`: `UPDATES.md` |
| Validation write-ups | `docs/BACKTEST.md`, `docs/BASELINE.md`, `docs/AUDIT.md` (Frank's branch) |
| Live demo | https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/ |

**Spend so far:** about $2.30 of $30 OpenRouter credit, plus ≈ 840 CSC billing units.
