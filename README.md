# prompt_atenos: Strategic Response Rehearsal

Prompt Strategy Hackathon (Aaltoes, Espoo, 28–29 Nov 2026), **Atenos challenge**:
*"How might AI help a leadership team find out how others, outside and inside the company, will respond to a strategic move, before they commit to it?"*

We rehearse a leadership move against the people who will answer it (customers, the US distributor, a rival, the plant, the sales organisation) over several rounds. **Code does every euro, hour and threshold. LLMs only play the actors.** The output isn't a report you throw away after the meeting. It's a set of signposts and pre-agreed responses, written in the same decision → assumption → instrument format Atenos's own data uses.

> **Status (Sat 28 Nov, afternoon):** the engine runs with **live LLM actors** (18 actors + an LLM CEO chair). The first live runs and a seeded experiment are done (see below). A **judge-facing web app and a 24/7 signpost watcher are live on Maritime**: https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/. Work log: [docs/PROGRESS.md](docs/PROGRESS.md); plan: [docs/ROADMAP.md](docs/ROADMAP.md); pitch: [docs/PITCH.md](docs/PITCH.md).

## Quick start (Windows PowerShell)

```powershell
py -3 rehearsal\test_world.py
```

```powershell
cd rehearsal; py -3 brief.py
```

```powershell
cd rehearsal; py -3 run.py --offline
```

```powershell
cd rehearsal; py -3 run.py --offline --compare
```

Live LLM actors (costs credit, about 3 cents per run with Claude Haiku 5.5): copy `.env.example` to `.env`, add `OPENROUTER_API_KEY`, then use `--live`.

```powershell
cd rehearsal; py -3 run.py --live --spearhead sea --tariff targeted --judge harbor_ridge --company manual
```

Test an assumption: `--set share_gain_pp_per_m_sea=0.25`. Change the surprises: `--schedule "2:fitter-3;3:tariff-deal"`.

Only the Python 3.12 standard library is needed. No pip installs.

## How it works

```
choose a move ─► actors react (LLM, JSON, cited evidence) ─► code updates the world ─► company responds
      ▲                                                                                    │
      └──────────────── next round: second-order effects + surprise events ◄───────────────┘
after the last round: compare moves ─► branch map, signposts, contingencies (Atenos format)
```

| File | Role |
|---|---|
| `rehearsal/world.py` | Deterministic world model built from the 31 Vireon CSVs: order margins, duty, Brno scheduling, instruments re-read from raw data, market growth, Harbor Ridge rebate, incentive alignment, overdue follow-ups |
| `rehearsal/assumptions.py` | Every number that is **not** in the data, labelled (`assumption` / `scenario` / `derived` / `data`) and overridable |
| `rehearsal/econ.py` | Coupled economics: tariff response + 2027 spearhead, service value over a horizon, Harbor Ridge rebate drain, and the "what would have to be true" ratio |
| `rehearsal/actors.py` | 18 actors: 11 US customers (one agent each, seeing peers' moves), Harbor Ridge, Tallgrass, SEA rival, SEA procurement regulator, sales director, SEA sales team, Brno. Each has a grounded brief, a JSON schema, an offline policy and code that applies its reply |
| `rehearsal/engine.py` | Phased rounds, surprises, company responses previewed in euros, failure chains built from state changes |
| `rehearsal/run.py` | CLI: single rehearsal, judge/manual play, two-world comparison (tariffs stay vs tariff deal), failure-chain coverage |
| `rehearsal/llm.py` | OpenRouter client (stdlib): disk cache, parallel calls, spend tracking. Points at any OpenAI-compatible server (e.g. vLLM on CSC) |
| `rehearsal/grounding.py` | Checks that every number an actor *claims* is traceable to what it was given |
| `rehearsal/issues.py` | **Eval checklist: 18 issues planted in the data**, with evidence computed by the world model, plus a keyword first-pass scorer |
| `rehearsal/watcher.py` | **Signpost watcher:** re-reads every instrument, flags tripwires that fired but weren't recorded, surfaces the pre-agreed response and owner; labelled scenario time leap |
| `rehearsal/web.py` + `Dockerfile` | Judge-facing web app (stdlib): dashboard, rehearse-a-move with editable assumptions, watcher page, JSON APIs, `/schedules` + `POST /chat` (Maritime wakes it every 6 h) |
| `rehearsal/test_world.py` | Correctness tests plus a mutation test of the tripwire detector |

## Verified so far (offline, reproducible)

- **19/19 case figures reproduced** from the PDFs and README: €6.2M open orders, margin 31% → 18%, €620k extra duty, 4 price-protection requests, and Harbor Ridge's only non-zero historical rebate (€32,068) recomputed exactly from volumes.
- **Mutation test of the tripwire detector:** 1,836 mutated datasets including exact band boundaries. Band accuracy, stale-tripwire recall and precision are all 100%, checked against an independently hand-coded band table.
- **Grounding checker:** passes real figures and flags invented ones ("25% price cut", "40% churn").

## Findings the code surfaces from the Vireon data

1. **The Brno tripwire fired and nobody recorded it.** The register says "armed, 410 h". Raw data shows 372 and 368 h a week in November, below the 400 h threshold.
2. **Two load-bearing assumptions point opposite ways.** "Hold US prices" bets the tariff stays *below 10%*; the spearhead proposal bets US tariffs *stay high*.
3. **The 2027 incentive plan pulls against the Southeast Asia proposal.** 60% of the sales director's bonus is on US bookings, the 1.5× accelerator is North America only, SEA new hires get no commission for six months, and executive share awards count only the Americas. It's dated December, so it's *future* information on the case date.
4. **The US adds about twice the demand in euros** (+€98M/yr vs +€48M/yr) even though SEA grows faster in percent.
5. **The US price problem is pumps, not separators.** Of 89 US deals lost on price, 52 were dosing pumps, 31 process pumps and only 6 separators, so a separator surcharge hits the line that *wasn't* losing on price. The October "weakened" lost-on-price reading (30%) is 3 of 10 deals; the trailing 12 months is 43%.
6. **The 4 price-protection customers ship earliest and hold about €544k/yr of service contracts.** Two renew in December (Brindlemoor 4 Dec, Rushholt 20 Dec), right when a surcharge would land. The first order ships 30 Nov while the tariff decision is still open.
7b. **Brno is borderline on delivery.** Brno's Christmas weeks run at 58% of a normal week, measured from Dec 2024 and Dec 2025. With that dip, shipping every open US order on time needs **≥374 h/week**. Today's 368 h makes the last order about 2 days late; the 376 h plan just makes it; one more fitter leaving (328 h) makes 3 orders late, the worst by 17 days. Day-by-day schedule. US work has also cut European separator assembly by 38%.
7c. **Two load-bearing assumptions behind the €6M proposal (`sea-demand`, `one-market-focus`) have no owner and no instrument.** Every existing instrument watches the US side.
7. **Follow-ups are overdue,** including the tariff-exposure list that was due *before* the tariff meeting.
8. **If a tariff deal lands, 6 of the 11 open orders ship after 1 Feb,** so the surcharge's gain nearly disappears while its relationship cost remains.
9. **What the SEA proposal implicitly assumes:** for SEA to beat spending the same €6M in the US, each euro in SEA must win **≥2.45× the share points** a euro wins in the US even if tariffs never end, and **2.75–3.7×** at today's 27% market odds of tariffs ending. Computed from market sizes and margins in the data; the proposal never states it.

10. **FX is a small cushion, not an amplifier (real ECB data):** the euro is 1.7–4.1% cheaper in dollars than on each open order's date (1.1165 on 6 Nov 2026). With euro invoicing, the protection customers' dollar cost is about 2.7% below what they signed for, so a 50/50 split (5% surcharge) nets about +2%. With dollar invoicing, Vireon's euro revenue is up 2–4%, which offsets roughly a quarter to a third of the 10-point duty rise. The files don't say which currency Vireon invoices in. It doesn't change the ranking.

## Data

`vireon_data/vireon-data/` is the Atenos-provided **fictional** mock data (31 CSVs + README), unchanged. The only real series is the ECB USD/EUR rate.

## Disclosure (hackathon rules)

Everything in `rehearsal/` was written during the event. Prior work by a team member ([agent-trust-kit](https://github.com/FrankPonce/agent-trust-kit): signed approvals and receipts) may be reused for the approval/receipt step and will be marked where used.

## First live runs (Haiku 5.5 actors + LLM CEO chair; 3 runs, $0.14 total)

- **All 171 actor/CEO replies were valid JSON**; about 2 minutes and 5 cents per 3-round run. Grounding (numbers in claims traceable to the prompt, or shown as a one-step calculation): **98.7% and 96.7%** after fixes (target ≥95%).
- **Incentive misalignment emerges from the AI actors, not from our rules:**

  | Plan | AI sales director: SEA effort by round | AI SEA team: hiring by round |
  |---|---|---|
  | As drafted | 90% → 35% → 30% | 40% → 30% → 30% |
  | Realigned before signing | 90% → 90% → 85% | 70% → 70% → 75% |

  One sample each; seeded repeats are next.
- **Second-order behaviour nobody coded:** after the tariff deal, customers delay orders so they ship after 1 Feb at 5% duty instead of 15%.
- **Fixed after run 1:**
  - Information leaks: outside actors had seen internal plans and staffing. They now see only public events.
  - Our own announcement text contradicted the realignment lever (the actors caught it).
  - The CEO chased previews that ignore reactions. The previews are now labelled, and the CEO keeps the move under test.
  - Grounding-checker bugs.

## Seeded experiment (4 seeds × 2 conditions, LLM actors + LLM CEO)

- **Every time the 2027 plan was announced unaligned (2 of 2), the AI sales director cut SEA effort to 0.35 and 0.30.** In all 26 aligned rounds, effort held at 0.85–0.90. Hiring under an unaligned announcement: 0.45 and 0.30.
- **The AI CEO found the remedy itself in 4 of 4 drafted-plan runs.** It realigned the incentive plan (twice pre-emptively, twice after the effort collapse), and effort recovered to 0.90. That's why final values converge (€2.20M vs €2.19M): the rehearsal surfaces both the failure and the fix.
- The offline policies now use these **measured** values (effort 0.33, hiring 0.38) instead of invented ones.
- Grounding across about 600 replies: 96.6–97.0%. After handing actors code-computed euro amounts: **98.1–98.2%**. Target ≥99%. The remaining misses are actors halving or summing figures in their head.
- OpenRouter spend to date: $0.55 of $30.

## Break the plan + branch recognition (offline, free)

- **Distance to failure** (`breakplan.py`, by Abdo): the smallest set of actor reactions or shocks that cuts a plan's value by at least 25%. It now uses **pilot values from the live AI runs** (SEA effort 0.33, hire fill 0.38; prior 0.75 = Laplace-smoothed 2 of 2). n=2, so these are pilot calibrations, not statistics.

  | plan | 20% loss | 25% | 30% |
  |---|---|---|---|
  | SEA as drafted (`sea:hold`) | 1 | 1 | 1 |
  | SEA realigned (`sea_aligned:hold`) | 2 | 3 | >4 |
  | split (`split:hold`) | 1 | 2 | 3 |
  | US (`us:hold`) | 2 | 2 | >4 |

  The drafted plan's own pay plan is its biggest single risk: **−€1.01M of €2.36M from one reaction.** Realigning before the plan is signed in December prevents all of it, at no *modelled* cost.
- **Rehearse once, recognise the branch later** (`watcher.py`, `/watch`): each rehearsed branch is stored as the instrument pattern it leaves behind. On the case date the watcher says we are on *tariffs stay*, *Brno squeeze* (1 order late at 368 h/wk) and *protection drift* (€544k/yr; Brindlemoor renews 4 Dec). On 20 Jan (scenario feed) we are *between* the two tariff branches. On 15 Feb it flips to *tariff deal* (SEA now needs 5.88× vs 3.70×). The pay-plan branch is a **blind spot**: no instrument in the register can see it.

## Backtest: the 2025 pump surcharge ([docs/BACKTEST.md](docs/BACKTEST.md))

The actors saw only data up to 31 May 2025 (checked automatically) and rehearsed the 8% US pump surcharge of 1 Jun 2025 (5 seeds, plus a no-surcharge control; $0.05). On the three outcomes the surcharge actually moved, the direction was right each time and persistence was beaten on error each time:

| | Rehearsed effect | Actual change |
|---|---|---|
| Win rate | −9 pts | −12 pts |
| Lost-on-price share | +16 pts | +19 pts |
| Harbor Ridge volume | −5 pts | −7 pts |

Honest misses:
- the AI rivals held prices, while the real ones raised them +1.5 pts;
- the AI water utilities turned price-driven, while the real ones didn't;
- the lost-on-price level overshoots (50% vs 38%).

## Baseline: plain prompt vs our tool ([docs/BASELINE.md](docs/BASELINE.md), $0.48)

On a copy of the data with 4 anomalies hidden in it (the tool wasn't built for them), using Haiku 5.5 over 3 seeds:

| | Plain prompt | With our analysis | Both together |
|---|---|---|---|
| Planted issues found (of 18) | 7.7 | 15.0 | 15–16 |
| Hidden anomalies found (of 4) | 3.7 | 2.7 | 4 |

- A plain LLM never found the issues that need arithmetic across files (the rebate drain, absolute growth, pumps-not-separators, the December renewals).
- Handing the model our analysis made it anchor and miss new anomalies, so the product pairs the code's findings with a fresh-eyes pass.
- The fresh-eyes pass also caught a trap we had missed (the €6M spearhead is labelled "reversible"), which is now computed. See [docs/AUDIT.md](docs/AUDIT.md) for everything the audit fixed.

