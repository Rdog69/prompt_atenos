# Hub write-up: DRAFT for Frank and Abderahim to review

*Not on the hub yet. The hub write-up is public by default once saved, so we save it only when we both say so.
Fields below match the hub form. Cover photo: add a screenshot of the live war-room page on the website.*

---

**Project name:** Rehearsal: a flight simulator for leadership decisions
*(alternatives: "See it before you move", "Vireon War Room")*

**One-line pitch:** Rehearse a strategic move against the customers, rivals, regulators and your own people who will answer it, before you commit; then watch for the branch reality takes.

**Links:**
- **Demo (live, 24/7 on Maritime):** https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/
- **Replay of a live AI run:** https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/replay
- **Watcher with time leap:** https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/watch?feed=1&asof=2027-02-15
- **Repo:** private. Decide: make it public, or offer access on request.

---

## The problem

Leadership teams commit to big moves (entering a market, changing prices, answering a tariff) with a few weeks, partial information and one or two meetings. Strategies rarely fail because the idea was bad. They fail because the world answered in a way nobody played through. A rival matches the price cut; the distributor demands better terms; the sales team chases its bonus instead of the plan.

Nobody rehearses that back-and-forth more than once, or from more than a few perspectives.

Atenos's own case shows it. Vireon's leadership is about to put **€6M into Southeast Asia** while a **15% US tariff** squeezes 11 open orders (€6.2M, margin 31% → 18%). Hidden in its 31 data files:
- **the company's own 2027 pay plan works against the proposal:** 60% of the sales director's bonus is US bookings, and executive share awards ignore Southeast Asia;
- **a plant tripwire has already fired and nobody recorded it;**
- **the decision register bets that the tariff stays low *and* high at the same time.**

## What we built

A **rehearsal engine** for a leadership decision, running live today on Atenos's Vireon case.

- **The moves:** 16 plans to rehearse (4 ways to spend the €6M × 4 responses to the tariff).
- **The actors:** 18 AI actors answer each move over several rounds.
  - **Outside:** 11 US customers, the US distributor, two rivals and a regulator. Customers see each other's public moves, so reactions spread.
  - **Inside:** the sales director, the Singapore team and the Brno plant. They see the pay plan, the budget and the plant.
- **An AI CEO** responds each round, choosing from options that code has priced in euros.
- **Surprises:** a fitter leaves, a tariff deal lands, a rival poaches sellers.
- **For each plan, "Break the plan"** finds the smallest set of reactions that breaks it, and the response to agree in advance that prevents the damage.
- **What a 5–8 person team receives:**
  - a war-room brief;
  - dated decision points with owners;
  - one pre-read per executive;
  - **new rows for the decision register in Atenos's own format;**
  - a **24/7 watcher** that re-reads the indicators, flags tripwires that fired unrecorded, and recognises **which rehearsed branch reality is on**, with the response the team agreed.

**Rehearse once, recognise the branch later.** That links Atenos's monitoring, which works after a decision, to the moment before it.

**The five outputs the brief asks for:**
- **Plans:** the option matrix, all 16 plans compared.
- **Contingencies:** the response to agree in advance for each way a plan breaks.
- **Decision points:** dated, with owners (the first: the tariff response, due before the first order ships on 30 Nov).
- **Risks:** 20 problems computed from the data, plus the failure chains the rehearsals produce.
- **Signals to watch:** new instruments, with thresholds, that the watcher reads 24/7.

## How a leadership team uses it

The brief asks how a team would actually use this. Our answer covers three moments around its one or two meetings:

1. **Before the meeting:**
   - Each executive gets a one-page pre-read: how the move hits their area, and the question only they can answer.
   - The war-room brief fits in 30 seconds.
2. **In the meeting:**
   - Play the move live and see which plans break and how easily.
   - Agree the responses for the 2–3 dangerous branches while everyone is calm.
   - Leave with dated decision points and owners.
3. **After it:**
   - The agreed responses and signals become rows in the decision register.
   - The watcher tells the team **which branch reality is on**, and hands them the response they agreed.

That's how AI changes **how often and how widely** a team rehearses. *Widely:* 18 perspectives across 800 rehearsals instead of a few voices in one meeting. *Often:* the watcher keeps checking every day, not once.

## How it works, and what's AI about it

**AI decides, code computes.**
- Each actor is an LLM with its own brief and only the information that party would really have. It returns a **decision** ("cancel", "resist", "cut Southeast Asia effort to 20%"), never a number.
- Tested code turns those decisions into euros, hours and delivery dates, using Atenos's data.
- Every number an actor cites is checked against what it was given: **98–99% trace back.**

**At scale:** we ran **800 full live rehearsals** (16 plans × 50 sampled worlds) with an open model (Qwen3.8-27B) on the CSC Roihu supercomputer, at no API cost, plus Claude Haiku runs for comparison.

**What the AI actors did:**
- **The incentive trap emerges on its own.** When the pay plan is announced as drafted, the AI sales director cuts Southeast Asia effort in **89% of worlds** (to about 20%), and says openly that its pay favours the US. With the plan realigned: **0%**. The same happens with a second AI model.
- **The AI CEO discovers the fix itself:** it realigns the pay plan mid-rehearsal.
- **Behaviour nobody coded:** after a tariff deal, customers delay orders so they ship at the lower duty.

**What it tells Vireon:**
- **The proposal as drafted is fragile.** It breaks (loses 25%+ of its value) after **1** adverse event.
- **Realigning the pay plan before it's signed in December** moves it to **3** events. In the live rehearsals, broken worlds fall from **32% to 18%**.
- **Holding US prices with a US spearhead is the most robust plan** (6% broken), which the proposal never considered.
- **Decision point:** check Southeast Asian local-content rules before committing the €6M. The AI regulator raised this, and it's real in some markets.

**Why trust it** (five checks):
1. **The maths:** 60 tests reproduce every figure in the case.
2. **Grounding:** 98–99% of cited numbers trace to the data.
3. **Stability:** across 800 worlds, two independent halves agree within 2 points, and the key behaviour holds in two different AI models.
4. **Reality check:** we froze Vireon's data at 31 May 2025 and rehearsed its real June 2025 price surcharge. The rehearsal got the **direction right on all three outcomes** (win rate, lost-on-price share, distributor volume) and was closer than "nothing changes" on all three. It missed rival pricing, and we say so.
5. **Better than a plain prompt:** an LLM given all 31 files finds 7.7 of 18 planted problems. Our analysis plus a fresh-eyes pass finds **15–16 of 18, and 4 of 4 problems we hid in the data.**

**Limits:**
- It measures robustness, not a forecast, as the brief asks.
- Absolute share-gain rates are labelled assumptions.
- AI actors have known biases (rivals under-react on price), and we flag them.

## What's next

- **Connect to a live decision register,** so rehearsals read and write real assumptions and instruments, and outcomes grade the rehearsal: did reality follow the branch we rehearsed?
- **Seat the real leadership team:** each executive plays their own chair against the AI world.
- **Calibrate actors per company** on its own history, as we did with Vireon's 2025 surcharge.

---

*Numbers to double-check before saving:*
- grounding 98–99%;
- 89% / 0%;
- 32% → 18% (a first-order replay without the regulator artifact);
- 6% for US + hold;
- 7.7 vs 15–16 of 18;
- 60 tests.

*Sources:* Frank's `README.md` / `docs/BACKTEST.md` / `docs/BASELINE.md`, and `results/roihu-20261128/`.
