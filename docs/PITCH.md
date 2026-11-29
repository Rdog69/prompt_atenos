# Pitch, strengths and positioning

## One line
"Your register says Vireon is betting the tariff stays low *and* stays high. Here's what happens when the world picks one, and what you should agree today so you're ready when it does."

Second line, for the stress test: "Before anyone reacts, Southeast Asia looks €30k better. Once the world answers, the US wins in 70% of worlds, and every way it fails runs through one partner. Here's what keeping that partner costs, who decides, and by when."

## The gap in Atenos's model
Atenos's mock data is shaped like a product: decisions → load-bearing assumptions → instruments with thresholds → readings → tripwires → meetings → follow-ups. (That's our inference from the schema.) It monitors decisions after they're made, while the challenge asks about the time before.

Rehearsal and monitoring are usually disconnected. A rehearsal that ends as a report is forgotten after the meeting, and monitoring that no rehearsal designed watches whatever someone happened to think of. In our tool the rehearsal produces the instruments, thresholds and pre-agreed responses, and real-world readings later grade the rehearsal.

## How it differs from a typical entry
The typical entry has LLM personas chat for a few rounds and then writes a summary. Ours differs on things a judge can check:

| | Typical | Ours |
|---|---|---|
| Numbers | LLM writes them | Code computes every euro, hour and threshold from the 31 CSVs; tests reproduce all case figures |
| Trust | "Looks plausible" | Grounding gate (98% of cited numbers match the data or a shown calculation; a numeric check, not attribution); backtests on two of the case's own (synthetic) 2025 price moves, frozen the day before (direction 6 of 6, win rate within 2.2 pts both times; overstates price blame both times); baseline: a plain LLM finds 7.7 of 18 planted issues, ours plus a fresh-eyes pass 15 to 16, plus 4 of 4 held-out anomalies |
| Scope | One decision | Decisions rehearsed jointly; cross-decision assumption conflicts detected |
| Inside actors | Rarely | The company's own incentive plan, plant capacity and budget rules act as forces |
| Output | Report | Branch map, signposts and pre-committed responses in Atenos's own format |
| Honesty | Implied prediction | No forecast: coverage of failure modes and distance to failure, with assumptions exposed and editable |

## How a leadership team uses it (answers the brief's open question)
1. Before the meeting, each executive gets a one-page pre-read showing how the move hits their area, plus the one question only they can answer.
2. In the meeting, the team plays the move live, looks at the branch map, and agrees responses for the 2 or 3 dangerous branches while things are calm.
3. Afterwards, the signposts become instruments in the register. When one fires, the pre-agreed response and its owner come up, and the outcomes grade the rehearsal.

## Strengths of the team and approach
- Evaluation-first engineering: the person building this designs test harnesses for agent behaviour (NetCrash, agent-trust-kit) and applies that to strategy.
- A product-driven pitch (it earned a judges' special prize at the Nokia Student Network Challenge 2026).
- A model-agnostic, stdlib-only engine that runs on OpenRouter or on CSC GPUs with an open model.

## Anticipated judge questions
- *"How do you know the actors are realistic?"* The backtest on the 2025 pump surcharge compares what our actors did with what the data shows happened, including where they were wrong.
- *"Isn't this just prompts?"* No. The LLM chooses reactions and the code decides consequences. The assumptions table shows every number that isn't from the data.
- *"What would Atenos ship?"* The signpost generator and the cross-decision conflict check plug straight into a decision/assumption/instrument register.
- *"Why not predict?"* The brief says not to. We report coverage (distinct failure chains) and distance to failure.

## Facts we stand on (all from the Vireon data)
- Open US separator orders: €6.2M; extra duty at 15%: €620k; margin 31% → 18%.
- 4 price-protection customers: €2.25M list, earliest ship dates, about €544k/yr of service contracts.
- Brno: 368 h/wk actual vs a 400 h tripwire; the register still says 410 h.
- Market growth: SEA +€48M/yr vs US +€98M/yr.
- Lost US deals in the last 12 months: 124 total, 53 on price, 25 on lead time.
- June 2025 pump surcharge (8%): the lost-on-price share went from 19% (Dec to May) to 38% (Jun to Aug); rivals +1.5 pts; win rate 56% → 44%; Harbor Ridge volume −5.6% yoy. The later 50% came after the 15% duty and the 12% surcharge, so it isn't this move.

## Measured results (live LLM actors; repeatable)

- No rule in our code tells the sales director to cut effort; the AI does it on its own. When the 2027 plan was announced as drafted, the AI sales director cut Southeast Asia effort in 356 of 400 Qwen worlds and 25 of 30 Haiku worlds, and said openly that its pay favours the US. With the plan realigned: 0 of 355 and 0 of 30.
- The AI CEO found the remedy on its own: with the plan as drafted, the Haiku CEO realigned it mid-flight in 30 of 30 worlds.
- After a tariff deal, customers delayed orders so they would ship after 1 Feb at 5% duty instead of 15%. Nobody coded that behaviour. The P&L now credits it: a delayed order's duty follows its new ship date.
- Over 98% of the figures AI actors cite match a number in the data or a calculation shown in the same sentence. The check is numeric, so it can't tell whether a figure is attributed to the right customer or period. All money and capacity come from code, covered by 148 checks (every case figure, a mutation test, leakage and branch tests).
- The dashboard is live on Maritime. A judge can open it on their phone, rehearse a move, and time-leap the watcher to see tripwires fire with the pre-agreed response.
- Abdo's 800 Roihu runs (Qwen3.8-27B, 16 plans × 50 worlds) found the same pattern at scale: effort cut in 89% of misaligned worlds (356/400) and 0% of aligned ones (0/355). Haiku cuts effort to 0.30-0.35, Qwen to about 0.20.
- The regulator disagrees across models. Haiku imposed local content 0 of 39 times; Qwen did in 592 of 600 worlds and always chose to block 50%. It now picks only an action, and code applies a labelled effect. The pitch shows the threshold instead: a rule would have to block 46% of SEA growth to break the realigned plan on its own.
- With no US budget, Harbor Ridge resists in 46% of worlds (88% with a surcharge), against 9% when the US gets budget and no surcharge. The all-SEA plan costs Vireon the goodwill of its only US channel.
- Backtest on the case's own 2025 history, which is synthetic like the rest of the data (`docs/BACKTEST.md`): frozen at 31 May 2025, the actors reproduce the direction and rough size of the 8% surcharge's effect (win rate −9 vs actual −12 pts; lost-on-price +16 vs +19; volume −5 vs −7). They missed the rivals (held prices vs +1.5) and the segment gap.
- Baseline (`docs/BASELINE.md`): a plain LLM over all the CSVs never finds the cross-file issues (rebate drain, absolute growth, pumps-not-separators, December renewals). It is better at spotting new text anomalies, so the product pairs our analysis with a fresh-eyes pass: 15 to 16 of 18 planted issues plus 4 of 4 held-out ones in every seed.

## Stress test (`/stress`): what to say

- **The recommendation:** €6M in the US with prices held. It's the best of four plans in 70% of 2,000 sampled worlds and falls 25% short in 3%. It still leads with no tariff deal.
- **What breaks it:** every smallest breaking set runs through Harbor Ridge. Grant that the distributor cooperates and nothing within three reactions breaks it.
- **The response and its price:** hold prices (CCO + CFO, by 30 Nov). It forgoes €620k of surcharge if nobody reacts and is worth €243k more on expectation, because Harbor Ridge resists 9% of the time when prices are held against 43% when surcharged.
- **The surprise:** for the SEA alternative, the cautious €1M US reserve is what breaks it (costs €250k if tariffs stay; two reactions break it instead of three). The AI CEO chose that hedge in 27 of 30 Haiku worlds. We didn't write that scenario.
- **The judge's turn:** "Type the SEA share rate you believe." The rates are invented, and we say so. But only their ratio decides, and Vireon's deal record pins it: a US opportunity brings in about 2× an Asian one. It flips only if a US opportunity costs over 2.3× as much to create; we already assume 1.5×.

## "Doesn't the hedge only look bad because waiting has no value?"
"We tested that. Give the reserve its option value: spent in the US if a deal lands, released to Southeast Asia late if not. It can then pay on average (+€18k at half a year's effect), but in every variant it makes the plan fall short 2 to 5 times as often. So it isn't a bad bet; it's a trade of robustness for upside, and if you take it, agree the release date now. It's the table on /stress."

## "What if your AI is wrong?"
"We ran it on two model families. The pay-plan effect holds on both (356 of 400 Qwen worlds, 25 of 30 Haiku), and so does the US plan being the most robust (6%, and 1 of 30). Two things depend on the model: whether realigning alone rescues Southeast Asia, and whether a regulator acts. The stress page shows that table, and we built the recommendation only on what holds on both."

## What to say when asked "why not just ChatGPT the CSVs?"
"We tried exactly that, three times. A plain model finds the visible problems and misses the ones that need arithmetic across files: the rebate that drains the same budget, the pumps-not-separators price problem, the December renewal cliff. Our code finds those every time. The plain model is better at noticing new text in the data, so we run it as a fresh-eyes pass next to the code. Together they caught 15 to 16 of the 18 problems we planted, and all 4 we hid, in every run."
