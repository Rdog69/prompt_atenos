# Pitch, strengths and positioning

## One line
**"Your register says Vireon is betting the tariff stays low *and* stays high. Here's what happens when the world picks one, and what you should agree today so you're ready when it does."**

## The gap in Atenos's model
Atenos's mock data is shaped like a product: decisions → load-bearing assumptions → instruments with thresholds → readings → tripwires → meetings → follow-ups. (That's our inference from the schema.) It monitors decisions **after** they're made. The challenge asks about **before**.

What neither side closes on its own: **rehearsal and monitoring are disconnected.** A rehearsal that ends as a report is forgotten after the meeting. Monitoring that wasn't designed by a rehearsal watches whatever someone happened to think of. **We build the link.** The rehearsal produces the instruments, thresholds and pre-agreed responses, and real-world readings later grade the rehearsal.

## Why this stands out (vs the typical entry)
The typical entry: LLM personas chat for a few rounds, then a summary. Ours differs on things a judge can check:

| | Typical | Ours |
|---|---|---|
| Numbers | LLM writes them | Code computes every euro, hour and threshold from the 31 CSVs; tests reproduce all case figures |
| Trust | "Looks plausible" | Grounding gate (98% of cited numbers traceable); **backtest** on Vireon's 2025 surcharge (direction 3/3, beats persistence 3/3); **baseline**: a plain LLM finds 7.7 of 18 planted issues, ours + a fresh-eyes pass 15–16, plus 4 of 4 held-out anomalies |
| Scope | One decision | Decisions rehearsed jointly; cross-decision assumption conflicts detected |
| Inside actors | Rarely | The company's own incentive plan, plant capacity and budget rules act as forces |
| Output | Report | Branch map + signposts + pre-committed responses in Atenos's own format |
| Honesty | Implied prediction | "Not a forecast": coverage of failure modes and distance to failure, with assumptions exposed and editable |

## How a leadership team uses it (answers the brief's open question)
1. **Before the meeting:** each executive gets a one-page pre-read showing how the move hits their area, plus the one question only they can answer.
2. **In the meeting:** play the move live, see the branch map, and agree responses for the 2–3 dangerous branches while calm.
3. **After:** signposts become instruments in the register. When one fires, the pre-agreed response and its owner surface. Outcomes grade the rehearsal.

## Strengths of the team / approach
- Evaluation-first engineering: the person building this designs test harnesses for agent behaviour (NetCrash, agent-trust-kit) and applies that to strategy.
- A product-driven pitch (earned a judges' special prize at the Nokia Student Network Challenge 2026).
- Model-agnostic, stdlib-only engine: runs on OpenRouter or on CSC GPUs with an open model.

## Anticipated judge questions
- **"How do you know the actors are realistic?"** The backtest on the 2025 pump surcharge: what our actors did vs what the data shows happened. We also show where they were wrong.
- **"Isn't this just prompts?"** No. The LLM chooses reactions; the code decides consequences. The assumptions table shows every number that isn't from the data.
- **"What would Atenos ship?"** The signpost generator and the cross-decision conflict check plug straight into a decision/assumption/instrument register.
- **"Why not predict?"** Because the brief says not to. We report coverage (distinct failure chains) and distance to failure.

## Facts we stand on (all from the Vireon data)
- Open US separator orders: €6.2M; extra duty at 15%: €620k; margin 31% → 18%.
- 4 price-protection customers: €2.25M list, earliest ship dates, about €544k/yr of service contracts.
- Brno: 368 h/wk actual vs a 400 h tripwire; the register still says 410 h.
- Market growth: SEA +€48M/yr vs US +€98M/yr.
- Lost US deals in the last 12 months: 124 total, 53 on price, 25 on lead time.
- June 2025 pump surcharge (8%): lost-on-price share 19% (Dec–May) → 38% (Jun–Aug); rivals +1.5 pts; win rate 56% → 44%; Harbor Ridge volume −5.6% yoy. (The later 50% came after the 15% duty and the 12% surcharge, so it isn't this move.)

## Measured results (live LLM actors; repeatable)

- **The incentive trap emerges from the AI, not from our rules.** When the 2027 plan was announced as drafted, the AI sales director cut Southeast Asia effort to **0.30-0.35** in 2 of 2 cases, saying openly that its pay favours the US. In **26 of 26 aligned rounds**, effort held at **0.85-0.90**.
- **The AI CEO discovered the remedy on its own in 4 of 4 runs:** realign the incentive plan before or right after it is announced. The rehearsal surfaces the failure *and* the fix.
- **Behaviour nobody coded:** after a tariff deal, customers delay orders so they ship after 1 Feb at 5% duty instead of 15%. (The P&L now credits that: a delayed order's duty follows its new ship date.)
- **Honest numbers:** 98%+ of the figures AI actors cite trace to the data or to a calculation shown in the same sentence; all money and capacity come from code (55 checks, incl. every case figure, a mutation test, leakage and branch tests).
- **Live on Maritime:** a judge can open the dashboard on their phone, rehearse a move, and time-leap the watcher to see tripwires fire with the pre-agreed response.
- **At scale and across models:** Abdo's Roihu runs (Qwen3.8-27B, 148 worlds; see his `UPDATES.md`) found the same pattern: effort cut in 82% of misaligned worlds (59/72) and 0% of aligned (0/66). Haiku cuts to 0.30–0.35, Qwen to ~0.20. **The regulator disagrees across models** (Haiku imposed local content 0 of 39 times, Qwen in 98% of worlds), so we treat it as unmeasured: a decision point ("verify SEA local-content rules"), not a finding.
- **Backtest against Vireon's own history** (`docs/BACKTEST.md`): frozen at 31 May 2025, the actors reproduce the direction and rough size of the 8% surcharge's effect (win rate −9 vs actual −12 pts; lost-on-price +16 vs +19; volume −5 vs −7). Honest misses: rivals (held vs +1.5), segment gap.
- **Baseline** (`docs/BASELINE.md`): a plain LLM over all the CSVs never finds the cross-file issues (rebate drain, absolute growth, pumps-not-separators, December renewals). It is better at new text anomalies, so the product pairs our analysis with a fresh-eyes pass: 15–16 of 18 planted plus 4 of 4 held-out in every seed.

## What to say when asked "why not just ChatGPT the CSVs?"
"We tried exactly that, three times. A plain model finds the visible problems and misses the ones that need arithmetic across files: the rebate that drains the same budget, the pumps-not-separators price problem, the December renewal cliff. Our code finds those every time. The plain model is better at noticing new text in the data, so we run it as a fresh-eyes pass next to the code. Together they caught 15 to 16 of the 18 problems we planted, and all 4 we hid, in every run."

