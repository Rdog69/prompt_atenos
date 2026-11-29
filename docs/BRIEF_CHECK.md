# Are we answering the brief? (checked Sat 28 Nov, ~15:40)

> Working notes from Saturday 28 Nov, kept as a record. For the current state see the [README](../README.md) and [TECHNICAL.md](TECHNICAL.md).

Every explicit ask in Atenos's brief and the Vireon case, against what the product shows **today** (live app + repo).
✅ delivered and visible · ⚠️ delivered but hard to see or partial · ❌ missing.

## The challenge brief (`Atenos-challenge-brief.pdf`)

| Brief says | What we deliver | Status | Fix (owner) |
|---|---|---|---|
| "How others, **outside** the company, will respond": competitors, customers, legislation, partners | 11 customer agents, Harbor Ridge (partner), Tallgrass + SEA rival, SEA regulator | ✅ | |
| "…and **inside** it": employees, sales teams, operations | Sales director (bonus-driven), SEA team (hiring, attrition), Brno plant | ✅ | |
| "Effects that compound": back-and-forth, our move → reaction → response → surprise | 3 rounds, contagion between customers, shocks, failure chains; AI CEO responds each round | ✅ | |
| Framework steps 1–6 | 16 plans → actors → code updates the world → AI CEO → shocks → Step 6 comparison | ✅ (`/`, "Step 6" section) | |
| **Outputs: plans, contingencies, decision points, risks, signals to watch** | All exist, but on the live pages **only "decision points" uses the brief's words.** Plans = option matrix; contingencies = pre-agreed responses; risks = 20 computed issues + failure chains; signals = instruments + watcher. | ⚠️ | Add a box on `/` titled with the brief's five words, each linking to its section (Frank, web.py, ~20 min) |
| "Not to predict but expose **weaknesses, interactions and opportunities**" | Weaknesses: distance to failure. Interactions: cross-decision conflict, contagion, inside↔outside (pay plan → effort). Opportunities: an "Opportunities" panel on `/` | ✅ | Say "interactions" explicitly in the demo |
| A 5–8 person team, a few weeks, partial info, 1–2 meetings | War-room brief (30 s), dated decision points with owners, one pre-read per executive (6), labelled assumptions | ✅ | |
| "AI could change **how often and how widely** it is done" | Widely: 800 rehearsals × 18 perspectives. Often: the watcher re-reads instruments 24/7 and says which branch reality is on | ⚠️ | Use these exact words in the write-up and demo (Abderahim, write-up draft) |
| "Nobody yet knows how, or **how a leadership team would use it**" | Before / in / after-the-meeting flow, described in Frank's `PITCH.md`, but not in the write-up draft or the demo script | ⚠️ | Add a "How a leadership team uses it" section (done in `WRITEUP_DRAFT.md`) |
| "What happens inside each step is yours to decide" | AI decides, code computes; grounding check | ✅ | |

## The Vireon case (`Vireon-case-background.pdf`)

| Case says | What we deliver | Status | Fix (owner) |
|---|---|---|---|
| Spearhead proposal: €6M to SEA, not the US | Rehearsed as 4 options (SEA / US / split / SEA realigned) | ✅ | |
| "What would need to be true" (3 bullets) + its 3 indicators | Computed ratio (≥ 2.45×); indicators re-read; unwatched assumptions flagged | ✅ | |
| **Tariff decision: "hold list prices, add a surcharge, or bring US final assembly forward"** | hold, surcharge, targeted, share, and US final assembly (the 5th move, `us_assembly`) | ✅ in the engine, the game and the branches | **Priced** in `rehearsal/us_assembly.py` / `results/us_assembly.md`: doesn't pay on today's 11 orders (duty saved ~€28k vs extra cost ~€46k per moved order); buys Brno capacity (0 late orders even after a 3rd fitter leaves) → a pre-agreed contingency. Still to do: add it as a 5th tariff move. It needs labelled assumptions (US assembly cost per order, ramp-up weeks, share of value that escapes the EU duty) and interacts with Brno capacity. A judge will notice the case's own option is missing. (Frank: econ.py + actors; ~1 h) |
| Current decisions and their latest readings | Stale tripwires detected (Brno fired unrecorded; renewals fired without action) | ✅ | |
| "Use as much or as little of the mock data as you like" | All 31 CSVs used; only the FX series is real | ✅ | |

## Are we drifting off-topic?

- **No, the core is on-brief.** The risk is **emphasis**: supercomputer runs, statistics and validation are support, not the answer.
- **In the demo and write-up, lead with the leadership experience**, in the brief's own words:
  - the move;
  - who responds, outside and inside;
  - what compounds;
  - the five outputs;
  - how a team uses it in its meetings.
- **Validation is one slide or paragraph.** The infrastructure is one line.
- **Atenos's judging criteria aren't published.** Atenos builds a decision/assumption/instrument product, so the strongest on-brief points are:
  1. the register rows in their format;
  2. the watcher that recognises the rehearsed branch;
  3. the before/in/after-meeting flow.

## Priority fixes before submission
1. ❌ → ✅ **"Bring US final assembly forward"**: priced (`us_assembly.py`) and in the engine as the 5th tariff move.
2. ⚠️ → ✅ **Put the brief's five output words on the war-room page.** Frank: web.py, quick.
3. ⚠️ → ✅ **Write-up and demo use "how often and how widely" and "how a leadership team would use it"** (Abderahim: draft updated).
