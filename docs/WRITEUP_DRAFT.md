# Hub write-up: draft for Frank and Abderahim to review

*Not on the hub yet. The hub saves write-ups publicly, so we save it only when we both agree. Fields follow the hub form. Cover image: a screenshot of the `/stress` page (step 3, the response card) or the top of `/`.*

*Updated Sat 28 Nov, ~22:30. Every number below is on the live site or in `docs/`, and the checklist at the end says where.*

---

**Project name:** Rehearse: a flight simulator for leadership decisions

**One-line pitch:** Rehearse a strategic move against the customers, rivals, distributor and your own people who will answer it, see what breaks and what it costs to prevent, then let a watcher tell you which rehearsed branch reality is on.

**Links:**
- Start here, the story in 10 one-screen chapters: https://rehearse-ochre.vercel.app/story
- Live site: https://rehearse-ochre.vercel.app
- The game, 90 seconds as Vireon's CEO: https://rehearse-ochre.vercel.app/game/?demo
- Stress test, one decision end to end: https://rehearse-ochre.vercel.app/stress
- Replay of a live AI run: https://rehearse-ochre.vercel.app/replay
- Decision memo for the meeting: https://rehearse-ochre.vercel.app/memo
- Watcher, with a time leap to February: https://rehearse-ochre.vercel.app/watch?feed=1&asof=2027-02-15
- A second company, never seen before the blind test: https://rehearse-ochre.vercel.app/c/linden-quay
- The same app running 24/7 on Maritime, where the watcher wakes every 6 hours: https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/
- Code: branch `frank/rehearsal-engine` of https://github.com/Rdog69/prompt_atenos (private for now; decide before saving)

---

## The problem

A leadership team commits to a big move with a few weeks, partial information and one or two meetings. The idea itself is rarely what fails. What fails is the response nobody played through: the rival that matches the price, the distributor that pushes a competing line, the sales team that follows its bonus instead of the plan.

Atenos's Vireon case has all of these. Leadership is about to put €6M into Southeast Asia while a 15% US tariff hits 11 open orders worth €6.2M (margin 31% → 18%). Spread across its 31 data files:
- the 2027 pay plan pays the sales director mostly for US bookings, which works against the Southeast Asia proposal;
- a plant tripwire has already fired, and the register still says "armed";
- the register bets that the tariff stays below 10% for one decision and at 12% or more for the other.

## What we built

Rehearse, live on Vireon's case and on a second company.

**The rehearsal.** 18 AI actors answer each move over several rounds:
- outside the company, 11 US customers, the US distributor Harbor Ridge, two rivals and a regulator. They see only public moves, and customers see each other's;
- inside it, the sales director, the Singapore team and the Brno plant, which see the pay plan, the budget and the plant.

An AI CEO responds each round, choosing between options that code has already priced. Surprises arrive along the way: a fitter leaves, a tariff deal lands, a rival poaches sellers.

**The stress test** takes one decision from recommendation to objection:
1. **The recommendation:** put the €6M in the US and hold US prices. On paper Southeast Asia looks slightly better. Once the world reacts, the US plan is the best of four in 70% of 2,000 sampled worlds.
2. **What breaks it:** every way the US plan fails runs through one partner, the distributor Harbor Ridge.
3. **The cheapest response, with an owner and a deadline:** hold prices, decided by the CCO and CFO before the first order ships on 30 Nov. Harbor Ridge resisted about one time in ten when prices were held, and four in ten when they were surcharged.
4. **The surprise:** if the team picks Southeast Asia anyway, the cautious move of holding €1M back for the US is what breaks it. The AI CEO chose exactly that hedge in 27 of 30 live worlds. Even with its full option value, it makes the plan fall short several times as often, so if you hold it, agree the release date now.
5. **The judge's turn:** change an assumption and the same worlds re-run, then the page says whether the recommendation survives, flips or is too close to call. The weakest numbers are the share-gain rates, which we had to invent. Only their ratio decides, and Vireon's deal record pins it: a US opportunity brings in about twice what an Asian one does. The answer flips only if a US opportunity costs more than 2.3× as much to create, and our rates already assume 1.5×.

**What a leadership team of 5-8 gets:**
- a one-page pre-read per executive, with the question only they can answer;
- a decision memo with dated decisions, owners and pre-agreed responses;
- new rows for the decision register, in Atenos's own column format;
- a watcher that re-reads the instruments every 6 hours, flags tripwires that fired without anyone recording them, and recognises which rehearsed branch reality is on, with the response the team agreed.

**Any company is a config.** The same code produces a board report for every company: who it is and how it makes money, register checks, an AI read, the plans compared and what would have to be true. Vireon and Linden Quay share one page design, and `/companies` compares their economies side by side.

**The brief's five outputs:** plans (20 compared), contingencies (a response per way a plan breaks), decision points (dated, with owners), risks (20 problems computed from the data, plus the failure chains) and signals to watch (instruments with thresholds the watcher reads).

## How a leadership team uses it

1. **Before the meeting:** each executive reads a one-page pre-read, and the team reads the memo.
2. **In the meeting:** play the move, open the stress test, and argue about the one number that would flip the recommendation. Agree the responses for the dangerous branches while everyone is calm.
3. **After it:** the agreed signals become rows in the register, and the watcher reports which branch reality is on and hands over the response already agreed.

Atenos's product watches decisions after they're made. Rehearse covers the time before, and its output is the monitoring the team runs afterwards.

## How it works, and where the AI is

**AI decides, code computes.** Each actor is an LLM with its own brief and only the information that party would have. It returns a decision ("resist", "cancel", "cut Southeast Asia effort to 30%"), never a euro figure. Tested code turns decisions into euros, hours and delivery dates from Atenos's data. 98% of the numbers actors cite match their data or a calculation they show.

**At scale, on two model families:**
- 800 live worlds on Qwen (16 plans × 50, on CSC's Roihu supercomputer, run by Abderahim);
- 150 live worlds on Claude Haiku on the current engine (5 plans × 30, $5.87).

**What holds on both models:**
- With the pay plan as drafted, the AI sales director cuts Southeast Asia effort in 356 of 400 Qwen worlds and 25 of 30 Haiku worlds. With it realigned: 0 of 355, and 0 of 30. No rule tells it to; it reads the plan and says its pay favours the US.
- The US with prices held is the plan that falls 25% short least often (6% on Qwen, 1 of 30 on Haiku).

**What depends on the model, and the page says so:** whether realigning alone rescues Southeast Asia (Qwen yes, 32% → 18%; Haiku no, because its CEO held the €1M back), and whether a regulator acts (Qwen 592 of 600 worlds, Haiku 0 of 39).

## Why trust it

1. **The maths:** 148 automated checks, including every figure the case publishes, a mutation test of the tripwire detector, and a lock that stops a later policy from repricing shipped orders.
2. **Grounding:** 98% of the figures the actors cite trace to their data or a shown calculation.
3. **Two backtests:** we froze Vireon's (synthetic) history the day before two of its own past price moves (the 8% surcharge in June 2025 and the raise to 12% in October) and rehearsed each one. Across both, the actors called the direction right on 6 of 6 outcomes and got the win rate within 2.2 points both times. Episode 2 used episode 1's scoring rules unchanged. Both times they overstated how much customers blame price, and we say so on the site.
4. **Against a plain prompt:** an LLM given all 31 files finds 7 of 20 planted problems. Our analysis plus a fresh-eyes AI pass finds 17 to 19 in every run, and 4 of 4 problems we hid. A judge from a different model family graded it.
5. **A blind test:** an outside reviewer wrote a second company with 8 hidden problems and kept the answer key. We committed our findings before opening it: 8 of 8.
6. **Robustness, not a forecast:** each claim states the range it holds over. The pay-plan risk holds for any effort cut below 61% (the AI runs measured about 33%), and the stress test shows where each assumption would flip the recommendation.

**Limits we state on the site:**
- the share-gain rates are invented. We check their ratio against the deal record, but the cost of creating an opportunity in each market is still an assumption;
- one AI CEO stands in for a leadership team;
- the samples are small (30-50 worlds per plan);
- the data is the challenge's synthetic case.

## What's next

- Read and write a real decision register, so outcomes grade the rehearsal: did reality follow the branch we rehearsed?
- Seat the real leadership team: each executive plays their own chair against the AI world.
- Calibrate the actors per company on its own history, as we did with Vireon's 2025 surcharge, and replace the invented share-gain rates with the company's own.

---

## Checklist before saving (where each number lives)

| Claim | Source |
|---|---|
| 70% / 27 of 30 | `/stress`, `rehearsal/demo/stress.json` |
| ~2× revenue per opportunity, flips past 2.3×, we assume 1.5× | `stress.share_anchor()`, `/stress` step 4 |
| 9% vs 43% Harbor Ridge resistance | `rehearsal/priors.py` `HARBOR_RESIST` (Qwen) |
| 356/400, 0/355, 25/30, 0/30 | `priors.py`, `docs/RERUN.md` |
| 6% and 1 of 30; 32% → 18% vs 19 → 21 of 30 | `priors.py`, `docs/RERUN.md` |
| 27 of 30 CEO reserve | `docs/RERUN.md` |
| 98% grounding | `docs/RERUN.md` (97.7-98.1%), README |
| 148 checks | `py -3 rehearsal/test_world.py` |
| Backtests 6 of 6, win rate within 2.2 pts | `docs/BACKTEST.md` |
| 7 of 20 vs 17-19, 4 of 4 | `docs/BASELINE.md` (Qwen judge) |
| 8 of 8 blind | `docs/BLIND_TEST.md` |
| 61% / 33% effort range | home page, `breakplan.effort_range` |
| Spend: about $10 of OpenRouter credit | HANDOFF |

**Before saving:** decide whether the repo goes public (Abderahim's call), pick Atenos on the hub, and paste the Maritime note into the side-prize field if there is one.

**Maritime side-prize note (draft):** The same stdlib Python app runs as a public Maritime web agent. Maritime's scheduler wakes it every 6 hours and posts "Run the signpost check" to `/chat`. The watcher then re-reads every instrument, records which rehearsed branch reality is on, and logs it to `/data/watcher_log.jsonl`. It costs about $1-2 a month of box time, and the AI calls are paid separately with our own key, only when the rehearsal runs live.
