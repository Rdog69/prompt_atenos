# Rehearse: the full technical write-up

*The front page is [`README.md`](../README.md). This is the complete version: method, modules, findings, validation, how to run it and limits.*

## prompt_atenos: a flight simulator for leadership decisions

Aaltoes Prompt Strategy Hackathon, Espoo, 28-29 Nov 2026 · Atenos challenge, "See the response before you move"

> *"How might AI help a leadership team find out how others, outside and inside the company, will respond to a strategic move, before they commit to it?"*

Live site: https://rehearse-ochre.vercel.app ([stress test](https://rehearse-ochre.vercel.app/stress) · [board reports](https://rehearse-ochre.vercel.app/companies)). The same app runs 24/7 on Maritime: https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/
· [Replay a live AI run](https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/replay)
· [Signpost watcher, time leap](https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/watch?feed=1&asof=2027-02-15)
· [Pre-reads](https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/prereads)
· [Register rows](https://0d127a27-655d-4810-9ee3-b8227d1803ff.mtm.sh/register)

## TL;DR

**Start here: [the story](https://rehearse-ochre.vercel.app/story)** (10 one-screen chapters; step with → or space). It ends with a link into the full report.

Vireon's leadership is about to put €6M into Southeast Asia and still has to answer a 15% US tariff. Rehearse plays both moves against the 18 people who will answer them: customers, the distributor, rivals and a regulator outside the company, and the sales director, the Singapore team and the plant inside it. AI plays the people. Code computes every euro from Atenos's 31 data files.

What it found:
1. **The proposal's own pay plan sabotages it.** When the 2027 pay plan is announced, the AI sales director reads it, sees it pays for US bookings, and cuts Southeast Asia effort. No rule told it to. It did this in nearly 9 of 10 worlds, on two AI model families. Realigning the plan before it's signed in December is the cheapest fix.
2. **Put the €6M in the US and hold prices.** It's the plan that holds up best once the world reacts. Every way it fails runs through one partner, the distributor Harbor Ridge, and holding prices keeps it on side. Owner: the CCO and CFO. Deadline: 30 November, when the first order ships.
3. **The cautious hedge is the trap.** If the team still picks Asia, holding €1M back "in case tariffs end" is what breaks the plan. The AI CEO chose that hedge on its own in 27 of 30 worlds.

Why trust it: we rehearsed two of the case's own past price moves with the AI frozen on the day before, and it called the direction right 6 times out of 6. It also overstates how much customers blame price, and the pages say so. On a company an outsider wrote with hidden problems, it found 8 of 8. The one invented number that matters (how much market €1M buys) is checked against Vireon's deal record: the answer only flips if a US deal costs over 2.3× as much to win as an Asian one.

The output is what the brief asks for: plans, contingencies, decision points, risks, opportunities and signals to watch. It also writes new rows for Atenos's own decision register, which a watcher then checks every 6 hours.

Demo script: [`docs/DEMO_SCRIPT.md`](DEMO_SCRIPT.md). Hub write-up: [`docs/WRITEUP_DRAFT.md`](WRITEUP_DRAFT.md). Every page is also JSON at [`/api`](https://rehearse-ochre.vercel.app/api).

### ELI5

A pilot doesn't learn what happens when an engine fails by waiting for it to fail; they practise in a simulator first. A leadership team usually can't. They have a few weeks, partial information and one or two meetings, and they only find out how customers, rivals or their own sales people react *after* committing.

We built the simulator. You pick a move. AI characters, each knowing only what they'd really know, decide how to react. Our code works out what that does to money, factory hours and deliveries. Then the company responds, surprises happen, and we go again.

At the end you see which plans break, how easily, and what to agree today so you're ready. After that, a watcher keeps checking the real data and tells you when reality starts following one of the paths you rehearsed.

The full 5-10 minute demo script is [`docs/DEMO_SCRIPT.md`](DEMO_SCRIPT.md), the hub write-up draft is [`docs/WRITEUP_DRAFT.md`](WRITEUP_DRAFT.md), and every page's content is also JSON at [`/api`](https://rehearse-ochre.vercel.app/api).

## The numbers behind the TL;DR


Vireon's leadership is about to commit €6M to Southeast Asia and still has to decide how to answer a 15% US tariff. Before they commit, this tool plays both moves against the people who will respond, over several rounds:
- outside the company: 11 US customers, the US distributor, two rivals and a regulator;
- inside it: the sales director, the Singapore team, the Brno plant and an AI CEO.

AI plays the people. Code computes every euro, hour and deadline from Atenos's 31 data files.

The output covers everything the brief lists (plans, contingencies, decision points, risks, opportunities and signals to watch). It also gives one pre-read per executive and new rows for the decision register in Atenos's own format, which a watcher then checks around the clock.

Why trust it:
- 148 checks reproduce the case figures and guard the engine (a mutation test, leakage, time and preview consistency, terms locked at shipment).
- 98% of the numbers the AI actors cite match a number in their data or a calculation they show. This is a numeric consistency check: it doesn't prove the number belongs to the right customer, period or metric.
- Backtests on two of the case's own (synthetic) 2025 price moves, each frozen on the day before, get the direction right 6 times out of 6 and the win rate within 2.2 points both times. Both times they overstate how much customers blame price.
- A plain LLM given all the CSVs finds 7.7 of 18 planted problems. Our analysis plus a fresh-eyes pass finds 15 to 16, and all 4 problems we hid in the data.

The main finding: the proposal's own 2027 pay plan is its biggest risk (−€1.01M of €2.36M). When the drafted plan is announced, the AI sales director cuts Southeast Asia effort: Haiku did in 4 of 4 runs, and Qwen did in 89% of 400 worlds. The finding doesn't depend on the exact cut: the pay plan stays the biggest single risk as long as effort falls below 74%, and breaks the plan on its own below 61%. The AI runs put it at about 33%. Realigning the plan before it's signed in December is the cheapest fix in the rehearsal.

The [stress test](https://rehearse-ochre.vercel.app/stress) takes that decision through four steps, each computed by the model:
1. The recommendation: put the €6M in the US and hold prices. Before anyone reacts, SEA with the pay plan realigned is worth €30k more. Once reactions are drawn at their measured odds, the US plan is the best of four in 70% of 2,000 sampled worlds and falls 25% short in 3%.
2. Grant the friendly assumption: every way the US plan breaks runs through the distributor, Harbor Ridge. Grant that it cooperates, and no combination of up to three reactions breaks the plan.
3. The cheapest response: keeping Harbor Ridge on side means holding prices (owner: the CCO and CFO; decide by 30 Nov, when the first order ships). Holding gives up €620k of surcharge if nobody reacts, but across the sampled worlds it's worth €243k more than a full surcharge. If the team still picks SEA, the cautious move of holding €1M back for the US is what breaks it: the hedge costs €250k if tariffs stay and lets two common reactions break the plan instead of three. The AI CEO chose that hedge in 27 of 30 live Haiku worlds.
4. The judge's turn: change the weakest assumptions and see whether the recommendation survives, flips or is too close to call. It survives 0% odds of a tariff deal. It flips if the real US share-gain rate is 37% below our invented one, or the SEA rate 58% above ours. Only the ratio of the two rates decides, and Vireon's deal record pins it: a closed US opportunity brings in about €94k and an Asian one €45k, so the answer flips only if a US opportunity costs more than 2.3× as much to create (our rates already assume 1.5×).

A last table shows which conclusions hold on both AI models (Qwen and Haiku) and which depend on one.

## How it maps to the challenge

| The brief asks for | What we built | Where |
|---|---|---|
| How others outside and inside will respond | 18 AI actors with information boundaries: outside actors only see public moves; inside actors see the pay plan, the plant, the budget | `actors.py`, `/replay` |
| Step 1: choose a move | 4 spearhead options × 5 tariff responses (hold, surcharge, share, targeted, US final assembly) = 20 plans | `econ.py` |
| Step 2: actors react | One AI agent per actor; JSON replies with cited evidence; customers see each other's moves (contagion) | `actors.py`, `engine.py` |
| Step 3: update the world | Code applies each reply: margins, duty, service contracts, Brno's day-by-day schedule | `world.py`, `econ.py` |
| Step 4: the company responds | An AI CEO picks from options that code has priced in euros | `engine.py` |
| Step 5: next round, second-order effects, surprises | Rounds with shocks (a fitter leaves, a tariff deal, a rival poaches sellers) | `engine.py` |
| Step 6: compare, and strengthen each | Option matrix with distance to failure and the pre-agreeable lever that fixes each weak point | `breakplan.py`, `/` |
| Plans · contingencies · decision points · risks · signals to watch | Option matrix · pre-agreed responses · dated decision points with owners · 20 computed issues + failure chains · the watcher | `/`, `/watch` |
| "Expose weaknesses, interactions and opportunities" | Cross-decision conflicts (the register bets both ways on the tariff); an opportunities panel | `issues.py`, `leadership.py` |
| "Not to predict the future" | We measure robustness: how many things must go wrong before a plan breaks | everywhere |
| A team of 5-8, partial info, 1-2 meetings | War-room brief; one pre-read per executive (6 in the data) | `/prereads` |
| Atenos's product | Output as rows for their own register (`assumptions.csv` / `instruments.csv` columns), and a watcher that monitors them | `/register`, `watcher.py` |

## How it works

### The rehearsal loop (the brief's six steps)

```mermaid
flowchart LR
    M["1 · Choose a move<br/>spearhead × tariff response"] --> R["2 · Actors react<br/>18 AI agents, JSON + evidence"]
    R --> W["3 · Code updates the world<br/>euros, hours, deliveries"]
    W --> C["4 · Company responds<br/>AI CEO picks from priced options"]
    C --> S["5 · Next round<br/>second-order effects + surprises"]
    S --> R
    S --> X["6 · Compare and strengthen<br/>distance to failure, hedges"]
    X --> O["Plans · contingencies · decision points<br/>risks · signals · register rows"]
```

### What the AI decides and what the code computes

```mermaid
flowchart LR
    subgraph AI["AI (Haiku 5.5 or Qwen on CSC)"]
        A1["Customer: accept / share / delay / cancel"]
        A2["Distributor: support / conditional / resist"]
        A3["Sales director: effort per market"]
        A4["CEO: which priced option"]
    end
    subgraph CODE["Code (stdlib Python, tested)"]
        C1["Margins, duty, surcharge pass-through"]
        C2["Brno day-by-day schedule incl. Christmas dip"]
        C3["Share gain, rebate drain, service value"]
        C4["Grounding check on every cited number"]
    end
    AI -- "a decision, never a number" --> CODE
    CODE -- "consequences in euros and days" --> AI
```

Actors choose reactions, and code decides what those reactions cost. An actor can't invent a 40% churn rate or a €5M loss. Every number it cites in its reasoning is checked against what it was given (`grounding.py`), and 98% match. The check is numeric: a correct number attributed to the wrong customer or period would still pass.

### The modules and how they connect

```mermaid
flowchart TB
    CSV[("31 Vireon CSVs<br/>(Atenos mock data)")] --> WORLD["world.py<br/>deterministic world model"]
    REG["assumptions.py<br/>every non-data number, labelled"] --> ECON
    WORLD --> ECON["econ.py<br/>coupled profit and loss: tariff + spearhead"]
    WORLD --> ACT["actors.py<br/>18 actors: brief, schema, apply()"]
    ACT <--> LLM["llm.py<br/>OpenRouter or vLLM · cache · budget cap"]
    ACT --> ENG["engine.py<br/>rounds · shocks · AI CEO · failure chains"]
    ECON --> ENG
    ENG --> GR["grounding.py"]
    ENG --> LOG[("run logs")]
    ECON --> BP["breakplan.py<br/>distance to failure (Abdo)"]
    WORLD --> ISS["issues.py<br/>20 computed issues"]
    WORLD --> WAT["watcher.py<br/>signposts · branch recognition"]
    BP --> WAT
    ISS --> LEAD["leadership.py<br/>decision points · opportunities<br/>pre-reads · register rows"]
    WAT --> LEAD
    BP --> LEAD
    LEAD --> WEB["web.py · live on Maritime"]
    WAT --> WEB
    BP --> WEB
    LOG --> WEB
```

### Rehearse once, recognise the branch later

Atenos's model monitors decisions after they're made, and the challenge asks about the time before. Here the rehearsal writes the instruments and responses that the monitoring then uses:

```mermaid
flowchart LR
    REH["Rehearsal<br/>before the meeting"] --> BR["Each failure branch stored<br/>as the instrument pattern it leaves"]
    REH --> PRE["Pre-agreed responses<br/>+ owners"]
    REH --> ROWS["Proposed register rows<br/>(Atenos's columns)"]
    ROWS --> REGS[("Decision register")]
    REGS --> WAT["Watcher · 24/7 on Maritime"]
    BR --> WAT
    WAT -- "readings match a branch" --> ON["'We are on branch X'<br/>+ the response agreed in advance"]
    WAT -- "no instrument can see it" --> BLIND["Blind spot: add an instrument"]
    WAT -- "fired, matches no branch" --> AGAIN["Re-rehearse"]
```

## Any company is a config

Vireon's maths lives in `econ.py`, but nothing in the method is specific to Vireon. `rehearsal/parametric.py` writes the same value model as generic blocks:
- an order book under a cost shock (a tariff here; a tax or an FX move elsewhere), part of which can be passed on;
- recurring contracts, lost over a horizon;
- growth bets: a budget split across markets, where each 1M buys share points, scaled by effort, hiring, rivals, regulation and relationships;
- one-off costs;
- events: each actor reaction or surprise written as a change to those parameters, with a probability.

Vireon is one config, [`rehearsal/companies/vireon.json`](../rehearsal/companies/vireon.json), generated by `vireon_spec.py` with the same parameters `econ.py` uses. The tests check that the generic model gives **the same value as `econ.py` to the cent on 740 states** (every plan, every event, random combinations), and the same distance to failure as `breakplan.py` on every Step 6 plan.

A second company needs a JSON file, not new code:

    py -3 rehearsal/company.py rehearsal/companies/vireon.json

What stays company-specific is the drivers that feed those blocks: for Vireon, Brno's day-by-day schedule, which orders a US cell can take, and the duty on each order's ship date.

### A board report for every company

Each company in [`rehearsal/registry.py`](../rehearsal/registry.py) gets the same board report at `/c/<company>`, built by [`rehearsal/report.py`](../rehearsal/report.py) from generic code only: [`/c/vireon`](https://rehearse-ochre.vercel.app/c/vireon) and [`/c/linden-quay`](https://rehearse-ochre.vercel.app/c/linden-quay). [`/companies`](https://rehearse-ochre.vercel.app/companies) puts the two side by side. The report has the same sections for both companies:
- who the company is, with its logo, and how it makes money;
- the four key numbers;
- what leadership should know, from the register rules, a saved fresh-eyes AI read and the economics;
- each decision with its tripwire and today's readings;
- which assumptions are watched;
- who reacts and how likely;
- the plans compared;
- what would have to be true;
- how the report was made.

The page calls no model. Vireon also has the live rehearsal (18 hand-written AI actors and recorded runs). Linden Quay doesn't yet: its reactions are the odds written in its config, and the report says so. A header switcher moves between companies.

## Modules

| Layer | File | What it does |
|---|---|---|
| World | `rehearsal/world.py` | Loads the 31 CSVs and computes every fact the rest uses: order margins at each duty rate, Brno's day-by-day schedule with the Christmas dip measured from data (57.6%), instruments re-read from raw data (stale-tripwire detection), market growth, the Harbor Ridge rebate, incentive alignment, overdue follow-ups, the FX change since each order, and the register-wide conflict scan |
| | `rehearsal/assumptions.py` | Every number that is not in the data, labelled `data` / `derived` / `pilot` / `assumption` / `scenario`, and overridable with `--set key=value` |
| Economics | `rehearsal/econ.py` | Coupled P&L: the tariff response on the 11 open orders (duty follows each customer's actual ship date), service margin over a horizon, spearhead share gain, rebate drain, and the "what would have to be true" ratio |
| Actors | `rehearsal/actors.py` | 18 actors: 11 US customers (one agent each), Harbor Ridge, Tallgrass, the SEA rival, the SEA regulator, the sales director, the SEA team, Brno. Each has a grounded brief, a JSON schema, a rule-based fallback policy, and an `apply()` that clamps the reply and changes the state |
| Engine | `rehearsal/engine.py` | Rounds in 3 phases (partners and inside actors → customers → plant), surprises and a shock library, company options priced before you pick, the AI CEO, and failure chains from state diffs. It warns loudly if any reply falls back to the rules |
| | `rehearsal/llm.py` | Stdlib OpenRouter / OpenAI-compatible client: disk cache (same seed + prompt replays free), parallel calls, spend tracking, a hard budget cap; an empty reply retries once with reasoning off |
| | `rehearsal/grounding.py` | Checks every number in an actor's claims against its prompt (unit variants allowed) |
| Analysis | `rehearsal/breakplan.py` | Distance to failure (by Abdo): the smallest set of reactions or shocks that cuts a plan's value by 25%, the hedge that prevents it, no-regret moves, signposts |
| | `rehearsal/priors.py` | How often each reaction happened in Abdo's 800 live worlds (counts, Wilson intervals), used by breakplan instead of guesses. The regulator and the effect sizes are left out on purpose |
| | `rehearsal/issues.py` | 20 issues computed from the data, each with evidence and a keyword scorer |
| | `rehearsal/leadership.py` | The brief's outputs for a 5-8 person team: dated decision points with owners, opportunities, one pre-read per executive, proposed register rows |
| Monitoring | `rehearsal/watcher.py` | Re-reads every instrument, flags fired-but-unrecorded tripwires, recognises which rehearsed branch reality is on, flags blind spots, and offers a labelled scenario time leap |
| Interface | `rehearsal/web.py` + `Dockerfile` | The judge-facing app (stdlib): `/` war room + matrix, `/run` rehearse with editable assumptions, `/replay`, `/watch`, `/prereads`, `/register` (+ CSV), JSON APIs, Maritime cron via `POST /chat` |
| | `rehearsal/run.py` | CLI: single run, `--compare` (20 plans × 2 worlds), `--sample N`, `--judge harbor_ridge` (a human plays an actor), `--company manual\|auto\|llm`, `--seeds N` |
| Validation | `rehearsal/test_world.py` | 60 checks: case figures, a mutation test (1,836 datasets), branch recognition, FX, leakage, held-out sanity, audit fixes, brief outputs |
| | `rehearsal/backtest.py` | Freezes the world at 31 May 2025, rehearses the real June 2025 surcharge, and scores it against what happened |
| | `rehearsal/baseline.py` + `heldout.py` | Plain LLM vs ours on the same data with 4 hidden anomalies, graded by a strict LLM judge |

## What the rehearsal finds in the Vireon data

`issues.py` computes 20 issues from the files. The top ones:

1. The register bets the tariff stays low *and* high. `hold-us-prices` holds only while the duty is below 10%; the spearhead's instrument holds only at 12% or more. No duty level keeps both decisions safe.
2. The 2027 pay plan works against the SEA proposal:
   - 60% of the sales director's bonus is on US bookings;
   - the accelerator is North America only;
   - SEA hires get no commission for 6 months;
   - share awards count only the Americas.

   The plan is dated December, so it can still change.
3. The Brno tripwire fired and nobody recorded it. The register says "armed, 410 h"; the raw data shows 368 h, below the 400 h line.
4. Brno is borderline on delivery. With the measured Christmas dip, shipping on time needs at least 374 h a week. At 368 h one order is late. If one more fitter leaves (328 h), three are late, the worst by 17 days.
5. What would have to be true: SEA must win at least 2.45× the share per euro the US wins even if tariffs never end, and 3.70× at today's 27% odds of them ending. The proposal never states this.
6. The US adds twice the demand in euros (+€98M/yr vs +€48M) even though SEA grows faster in percent.
7. The price problem is pumps. Of 89 US deals lost on price, 83 were pumps and 6 were separators.
8. The 4 price-protection customers ship first and hold €544k/yr of service contracts. Brindlemoor renews on 4 Dec and Rushholt on 20 Dec, right when a surcharge would land.
9. The 3 load-bearing assumptions behind the €6M have no owner and no instrument; every instrument watches the US.
10. The €6M is labelled "reversible" at high impact, though most of it buys hires and partner contracts. The plain-LLM baseline found this one, and we then added it.
11. If a tariff deal lands, 6 of 11 open orders ship after 1 Feb, so a fixed surcharge loses its point. Make it conditional on the duty at shipment.
12. FX cushions the tariff slightly (real ECB data): the euro is 1.7-4.1% cheaper in dollars than when each order was placed.
13. Putting all €6M in SEA turns the US distributor against Vireon. In Abdo's 800 worlds Harbor Ridge resists in 46% of worlds when the US gets no budget, against 9% when it does; with a surcharge on top it's 88%. Every US sale goes through Harbor Ridge.

## Five checks on whether it works

```mermaid
flowchart LR
    T["1 · Is the maths right?<br/>148 checks, mutation test"] --> G["2 · Do actors stick to the facts?<br/>grounding 98%"]
    G --> S["3 · Is the behaviour stable?<br/>seeds + 2 AI models"]
    S --> B["4 · Is it realistic?<br/>backtest on 2025"]
    B --> P["5 · Is it better than a plain prompt?<br/>baseline + hidden anomalies"]
```

| Check | Result | Cost |
|---|---|---|
| 1. Correctness | Every case figure reproduced (€6.2M open orders, margin 31% → 18%, €620k extra duty, the €32,068 rebate…). Tripwire detector: 100% on 1,836 mutated datasets | free |
| 2. Grounding | 98.1-98.2% of numbers in actors' claims match a number in their prompt, or a calculation shown with its inputs (target 99%). Numeric consistency only, not attribution. All 741 live replies were real AI replies (0 fallbacks) | n/a |
| 3. Stability | Seeds (Haiku): every unaligned announcement → SEA effort 0.30-0.35; 26/26 aligned rounds 0.85-0.90. Abdo's 800 Roihu runs (Qwen3.8-27B, 16 plans × 50 worlds, 0 failures, grounding 98-99%): effort cut in 89% of misaligned worlds (356/400, 95% CI 86-92%) vs 0% aligned (0/355, CI 0-1%); the two halves of the sample agree within 2 points on average. The regulator behaved differently in the two models (Haiku 0/39, Qwen 592/600). Abdo's calibration fixed that: with a brief that says rule changes need a trigger, both models act 0/10 without one and 10/10 with one, so the regulator is now a trigger (`sea-local-content-consultation`), not a base rate | $0.55 + free (CSC) |
| 4. Backtest ([details](BACKTEST.md)) | Frozen at 31 May 2025 (automatic leakage check). Rehearsed effect vs actual: win rate −9 vs −12 pts; lost-on-price share +16 vs +19; distributor volume −5 vs −7. Direction right 3/3; beats "nothing changes" 3/3. Misses: AI rivals held prices (real: +1.5 pts); AI water utilities turned price-driven (real ones didn't). **Episode 2**, the surcharge raised from 8% to 12% on 1 Oct 2025, with the rules fixed beforehand: direction 3/3 again, win rate 40.0% vs 40.7% actual; it overstates price blame again (+14 pts) and the distributor's drop (−7% vs −2%) | $0.05 + $0.06 |
| 5. Baseline + hidden anomalies ([details](BASELINE.md)) | Same model given all the CSVs and a plain prompt: 7.7 of 18 planted issues and 3.7 of 4 hidden anomalies; it never finds the ones that need arithmetic across files. Given our analysis, the model anchors on it (2.7 of 4 hidden), so we pair the code with a fresh-eyes pass: 15-16 of 18 + 4 of 4 in every seed | $0.48 |

### What the live AI runs showed

- The AI produced the pay-plan trap on its own; no rule tells it to. The AI sales director cut SEA effort as soon as the drafted plan was announced, and said openly that its pay favours the US.
- The AI CEO found the remedy itself in 4 of 4 runs: realign the pay plan.
- After a tariff deal, AI customers delayed orders so they would ship after 1 Feb at 5% duty. Nobody coded that, and the P&L now credits it.
- The live runs exposed three bugs, all fixed:
  - information leaks (outside actors saw internal plans);
  - our own announcement contradicting the realignment;
  - a CEO chasing previews that ignore reactions.

### Distance to failure (25% loss = "broken")

The chance of each reaction comes from Abdo's 800 live worlds (`priors.py`); how much each one costs comes from code. The regulator stays a labelled assumption.

| Plan | Value if nothing goes wrong | Events needed to break it | Broken in live runs | Broken in the structural search |
|---|---|---|---|---|
| €6M US + hold US prices | €2.33M | 2 | 6% | 3% |
| €6M SEA, pay plan realigned + hold US prices | €2.36M | 3 | 18% | 6% |
| €6M SEA + hold US prices (as proposed) | €2.36M | 1 | 32% | 93% |
| €6M US + targeted | €2.73M | 3 | 30% | 22% |
| €6M SEA, pay plan realigned + targeted surcharge | €2.76M | 3 | 74% | 22% |
| €3M / €3M split + targeted | €2.74M | 2 | 74% | 96% |
| €6M SEA, realigned + US final assembly | €1.94M | 2 | not run | 17% |
| €6M US + US final assembly | €1.91M | 2 | not run | 3% |

"Broken in live runs" comes from Abdo's 800 recorded rehearsals (Qwen on CSC), replayed with the regulator switched off. In those runs customers react to each other and the AI CEO responds mid-course. The structural search has no mid-course response, so it can be about 20 points off in either direction. It's useful for which combinations break a plan and which response counters them, not for how often. Both views agree on four things:
- holding US prices beats any surcharge in every budget split;
- US with prices held is the most robust plan, then SEA with the pay plan realigned;
- realigning the pay plan before it's signed is the response that matters;
- a split budget is fragile, because in 189 of 200 split worlds the AI sales director runs the US half at about 35% effort, the brief's "sales teams" example.

The case's third tariff option, bringing US final assembly forward, is modelled order by order (the approach is Abdo's). A partner cell could open in about 10 weeks and take the 4 scheduled orders that ship from 26 Feb. Per moved order it saves €28k of duty, because duty is still charged on the imported kit, but costs €46k more to assemble in the US. So on duty alone it loses money, and it pays only if US value added reaches 49% of customs value. What it buys is Brno capacity: if a third fitter leaves, no order ships late instead of three. That makes it a contingency to agree in advance for Brno, not the base plan.

The targeted surcharge earns about €0.4M more if nothing goes wrong, but it breaks far more often. Harbor Ridge resists far more often under a surcharge (43% vs 9% when the US also gets budget), and a surcharge multiplies cancellations about nine times (1% of customers cancel when not surcharged, 9 to 11% when surcharged).

Abdo's replay of his 800 recorded worlds with the regulator switched off gives the same order in the live engine, where customers react to each other and the AI CEO responds: the drafted SEA plan breaks in 32% of worlds even though the AI CEO usually realigns the pay plan mid-way, against 18% when it is realigned before signing, and 6% for the US with prices held. Realigning before the plan is signed beats fixing it after the effort has dropped. A rerun on a second model and the current engine (Haiku, 30 independent worlds per plan, [`docs/RERUN.md`](RERUN.md)) confirms the effort cut (25 of 30 drafted, 0 of 30 realigned) and the US with prices held as the most robust plan (1 of 30), but not 32% → 18%: there the AI CEO holds €1M back for the US in most SEA worlds, and the realigned plan breaks about as often as the drafted one. Realigning is necessary, not sufficient.

Abdo also measured what happens if nobody realigns (Haiku, the same 8 worlds per variant, $0.46, `results/realign_timing.md` on his branch). If the AI CEO may never realign, SEA effort falls to 0.32 by round 3, 5 of 8 worlds break, and the median value drops 39% (€1.89M to €1.16M). With n=8 per variant this is a direction, not a rate.

Trying every combination of responses that can be agreed in advance (`breakplan.py --harden`, ported from Abdo) gives the same answer: realigning the pay plan takes the drafted SEA plan from 92% to 6% of sampled worlds broken, and it is the only response in the strongest version of any plan. Holding €1M as a US option helps the unaligned plan a little on its own (92% to 71%), but it makes every realigned SEA plan more fragile; Brno overtime never helps. These percentages are structural, so use them to rank responses.

A local-content rule in SEA would have to block 46% of SEA growth or more to break the realigned plan on its own (40% with US prices held); the split never breaks on it. No data covers that share, so the dashboard asks leadership to check it before committing.

## Run it

Python 3.12 standard library only, no pip installs.

```powershell
py -3 rehearsal\test_world.py
```

```powershell
cd rehearsal; py -3 web.py
```

```powershell
cd rehearsal; py -3 run.py --offline --compare
```

```powershell
cd rehearsal; py -3 breakplan.py --plans sea:hold,sea_aligned:hold
```

```powershell
cd rehearsal; py -3 watcher.py
```

Live AI actors cost OpenRouter credit, about $0.03-0.05 per 3-round run on Claude Haiku 5.5. Copy `.env.example` to `.env`, set `OPENROUTER_API_KEY`, then:

```powershell
cd rehearsal; py -3 run.py --live --spearhead sea --tariff targeted --company llm
```

| To | Do |
|---|---|
| Play an actor yourself | `--judge harbor_ridge` |
| Test an assumption | `--set share_gain_pp_per_m_sea=0.25` |
| Change the surprises | `--schedule "2:fitter-3;3:tariff-deal"` |
| Use another server (e.g. vLLM on CSC) | Set `OPENROUTER_BASE_URL` and `ACTOR_MODEL`; no key needed. See [docs/ROIHU_RUN_PROMPT.md](ROIHU_RUN_PROMPT.md) |
| Run the backtest | `py -3 backtest.py --live --seeds 5` (about $0.05) |
| Run the baseline | `py -3 baseline.py --live --seeds 3` (about $0.50; prompts over 100k tokens bill at 5×) |

So far we've spent $2.28 of a $30 OpenRouter budget, plus free CSC GPU time.

## Limits

- It doesn't forecast. It measures how robust each plan is and what breaks it.
- The share-gain rates per €M are invented and labelled. That's why we present ratios ("what would have to be true") and robustness instead of absolute euros. Change them with `--set` and watch the ranking.
- The AI actors have known biases:
  - in the backtest they under-reacted on rival pricing and flattened segment differences;
  - the regulator's behaviour depends on which model plays it, so it picks only an action and code applies a labelled effect; we report the size a rule would need to break the plan instead of a guess.
- The samples are small: 5 backtest seeds, 3 baseline seeds and 4 hidden anomalies. Read them as direction, not rates.
- The leadership team in the engine is one AI CEO rather than a 5-8 person table. The pre-reads are for the real team.

## Docs

- [docs/PITCH.md](PITCH.md): the pitch and judge Q&A.
- [docs/AUDIT.md](AUDIT.md): holes found and fixed, and status against the brief.
- [docs/BACKTEST.md](BACKTEST.md), [docs/BASELINE.md](BASELINE.md): validation details.
- [docs/ROADMAP.md](ROADMAP.md), [docs/PROGRESS.md](PROGRESS.md): plan and work log.

## Data and disclosure

- `vireon_data/vireon-data/` is Atenos's fictional mock data (31 CSVs + README), unchanged. The only real series is the ECB USD/EUR rate.
- `rehearsal/heldout_data/` is a generated copy with injected anomalies, used only by `baseline.py` (gitignored).
- Frank wrote everything in `rehearsal/` during the event, except Abdo's `breakplan.py`; Abdo also ran the Roihu runs.
- Prior work by a team member ([agent-trust-kit](https://github.com/FrankPonce/agent-trust-kit)) is not used in this build.

## Showcase: the 3D game and page styles

`showcase/` holds Abderahim's static front ends, built from the engine's own outputs (no AI calls, no keys):
- **The Board**, a 3D game. You play Vireon's CEO and make the round-2 call: https://rehearse-styles.vercel.app/game/ (add `?demo` for the judge's 90-second version). "Make the call" runs on `rehearsal/demo/branches`; "Beat the odds" runs on the 800 recorded Qwen worlds.
- **Nine page styles** of the same story: https://rehearse-styles.vercel.app/

Details and how to rebuild them: `showcase/README.md`.
