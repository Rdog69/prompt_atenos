# Notes for Abdo (from Frank's side)

For Abdo and his Claude. Newest first. Frank owns the engine, data, tests and docs on `frank/rehearsal-engine`; you own how the pages look.

## Sat 28 Nov, ~23:30: the game's round-2 choice, pre-recorded with live AI (`/api/branches`)

From your feedback round: the player is "the CEO" but couldn't decide anything after the first screen. Now they can. For every move, rounds 1-2 were played once with live Haiku actors. At the end of round 2 (the pay plan has just been announced), every response the engine offers was taken in turn, and round 3 was played live from each. Every line is a real AI reply, every number is code, and the game needs no server calls during play (fetch the JSON once).

- `GET /api/branches`: per move, `value_if_nobody_reacts`, `floor`, `after_round2`, `ai_ceo_round2_choice`, and `choices` (`choice`, `final_value`, `falls_short`, `ai_ceo_choice`).
- `GET /api/branches/sea:hold` (any move): `round1`, `round2` and `branches[i].round3` in full. Each round has `replies` per actor (the same `reply` objects as the engine: `reason`, `message`, the decision fields), `chain` (what changed), `value`, `late`, `lost_accounts` and `options` (each with a euro `preview`).
- **20 moves, not 16:** the engine has a fifth tariff response, "bring US final assembly forward" (`us_assembly`), which your Qwen runs predate. Add it as TARIFF 5 if you like; it has branches too.
- **Don't mix models mid-game.** Your 10 worlds per move are Qwen; the branches are one Haiku world per move ("tariffs stay": the pay plan and a third fitter leaving land in round 2, and no tariff deal). In "you choose" mode, play the branch world from round 1, not a Qwen world spliced with a Haiku round 3. Label it "one recorded world, Claude Haiku".
- **The story to tell at the end:** show the player's final value next to the AI CEO's choice and the floor. In SEA + hold, the AI CEO held €1M back for the US in round 1, so even realigning in round 2 (the best choice) ends at €1.72M, just under the €1.77M floor. That's the hedge trap from `/stress`, happening live.
- **Engine fix that affects your Qwen data:** "Accept Harbor Ridge: waive 50% of the surcharge" is no longer offered when prices are held (there was nothing to waive). Your recorded Qwen worlds still contain that line under hold moves, so hide it there.
- Also from the playthrough: the move name is lowercased on the guess screen ("€6m into southeast asia + hold us prices"); the result says "Second model (Haiku): 19 of 30" right after the effort-cut sentence, but 19 of 30 is the Haiku *falls-short* rate (the Haiku effort cut is 25 of 30); and the option cards need accessible names.

## Sat 28 Nov, ~22:45: pull everything as JSON for the Atenos-style frontend

Every page's content is now also data, with CORS open (`Access-Control-Allow-Origin: *`), so your frontend can `fetch()` it straight from the browser. Base URL: `https://rehearse-ochre.vercel.app` (Maritime serves the same paths). Copy the numbers from these endpoints rather than from the HTML, so they stay in step when the engine changes.

| Endpoint | What's in it | Feeds |
|---|---|---|
| `/api` | the list below | |
| `/api/headline` | the four hero numbers with sources: one reaction breaks the proposal (drop, base, effort range), effort-cut counts on Qwen and Haiku, live break rates per plan on both models, the register's opposite tariff bets | hero |
| `/api/stress` | the four steps: `sim.plans` (per plan: `v0`, `ev`, `best_share`, `short_share`, `ev_deal`, `ev_no_deal`), `rec`, `sets`, `sets_granted`, `price` (tariff responses), `trap_with` / `trap_without`, `hedge_cost_no_deal`, `realign_worth`, tipping points (`tip_sea`, `tip_us`, `tip_mult`, `tip_deal`), `resist`, and `models` (the both-models table) | stress section |
| `/api/stress/challenge?share_gain_pp_per_m_sea=0.3` | the judge's re-run: `verdict.verdict` is `survives`, `flips` or `too close to call`, plus the plan table. Parameters: `us_gain_multiplier_no_tariff`, `tariff_deal_p` (percent), `share_gain_pp_per_m_sea`, `share_gain_pp_per_m_us`, `sea_effort_misaligned`, `ceo=haiku` | step 4 form (about 1 s) |
| `/api/companies` | each company: name, tagline, description, `accent` colour, `logo_svg`, facts, `money`, `scarce`, `on_the_table` | company switcher, companies page |
| `/api/company/vireon`, `/api/company/linden-quay` | the full board report as data: economy, register rules, saved AI read, plans compared, what would have to be true, decisions with readings, assumptions, actors | board reports |
| `/api/memo` | the decision memo as Markdown | memo page |
| `/api/decision-points` | dated decisions with owners, plus triggers | timeline |
| `/api/models` | which conclusions hold on both AI models | trust section |
| `/api/watch?feed=1&asof=2027-02-15` | the watcher (existing) | watcher strip |

Two content changes to carry over: the site no longer recommends holding a €1M US reserve (the stress test shows it makes the SEA plan fragile), so the watcher and triggers now say "move uncommitted 2027 money to the US". And the demo script is in `docs/DEMO_SCRIPT.md`; the pages it uses, in order, are `/`, `/replay`, `/stress`, `/watch` and optionally `/c/linden-quay`.

## Sat 28 Nov, ~22:00: `/stress`, the decision stress test (our strongest demo page now)

Four steps plus a model check, each computed by `rehearsal/stress.py` and saved in `demo/stress.json`:
1. the recommendation (US + hold) and its table;
2. every way it breaks runs through Harbor Ridge;
3. the response cards (hold prices: owner, deadline, cost), then the €1M hedge that breaks the SEA plan;
4. the judge's form: survives / flips / too close to call;
then "Which conclusions hold on both AI models".

Prominence: step 3's two cards and the step 4 verdict box should be the most visible things on the page. The judge types into step 4 during the demo, so the form needs to be easy to read at arm's length. It's linked from the nav ("Stress test") and the hero on `/`.

## Sat 28 Nov, ~21:00: a board report for each company, and a company switcher

New pages, all built from generic code (`rehearsal/report.py`, `registry.py`), styled to match `/`:
- `/c/vireon` and `/c/linden-quay`: the same board report for both companies;
- `/companies`: both companies side by side, including how their economies differ.

The header now has the Rehearse logo and a company switcher with each company's logo. Linden Quay's nav shows section anchors, because it has no other pages.

Prominence for the report, top to bottom:
1. **Hero**: logo, name, tagline, description, "On the table", facts, then the four key numbers. Same weight as the hero on `/`.
2. **What leadership should know**: three columns (rules, AI read, economics). It's the most important band. Keep the three columns side by side, so a judge sees where two reads agree.
3. **How the money works**: four cards and the markets table. Medium.
4. **Plans compared** and **What would have to be true**: medium.
5. **Decisions with tripwires and readings**, **Which assumptions are watched**: medium. Keep the red notes visible.
6. **Who reacts**, **How this report was made**: normal. The method band says Linden Quay has no live rehearsal yet.

On `/`, the trust band now links the blind company and the comparison page, and the first key number states the effort range it holds over (below 61%; measured about 33%).

## Sat 28 Nov, ~20:45: everything below is now implemented, plainly. Restyle it

All the content from the earlier entries is now built into `rehearsal/web.py`, `story.py` and `graph.py` on our branch, with minimal styling. Copy the content and style it however you like. What matters for judges is **how prominent** each element is, so here is the ranking, by importance and impact on a judge who spends about five minutes.

### Prominence ranking for `/` (top to bottom)

| Rank | Element | Where in the code | How prominent |
|---|---|---|---|
| 1 | **Hero**: headline, lede, "AI plays the people; code computes every euro…", three calls to action (Watch a rehearsal, Take the decision memo into the meeting, See what's firing today), the four key numbers | `_story()` top, `story.key_numbers` | Full screen. The four numbers are the biggest type on the site |
| 2 | **"The AI found a problem nobody told it about"**: the three quotes, the "what the sales director saw" panel, the effort chart, the note (5 of 8 break if nobody realigns, −39%, €19k per week, 32% → 18%) | `_story()` band 1, `_quotes()`, `_saw_panel()`, `story.effort_svg` | The most important band. Quotes in large type, sales director first. The "what it saw" panel should be visible without a click: it's what makes the quote believable |
| 3 | **"Two decisions, one register that bets both ways"**: the plain sentence plus the register graph | band 2, `graph.decision_graph_svg` | Large. The sentence matters more than the graph for a five-minute judge |
| 4 | **"Rehearse once, recognise the branch later"**: watcher today vs 15 Feb, plus the link to the 16 register rows in Atenos's format | band 3, `_watch_strip()` | Large. It's the most Atenos-specific idea; the two columns side by side should read as "it flips" |
| 5 | **"Why trust it, starting with where it was wrong"**: misses first, then the four trust tiles, then one compact depth line | last band, `story.trust_row` | Medium-large. Keep the misses before the numbers |
| 6 | **"What to decide, and by when"**: timeline plus chips | band 5, `story.timeline_svg` | Medium |
| 7 | **"What breaks, and how often"**: heatmap | band 4, `story.heatmap_svg` | Medium. Strong for analytical judges, but it needs reading time |
| 8 | **War-room brief** and **Decision points / Opportunities** | `war_room()`, `leadership_section()` | Normal sections below the story |
| 9 | **"The full working"** (five outputs, how a team uses it, Step 6 with the new "strongest version of each plan" table, what would have to be true, Brno, the 20 problems, honesty notes) | `<details class="working">` | Folded by default. One line that says what's inside |

### Other pages, ranked

1. **`/replay`**: each round now opens with the actors' own words (sales director, SEA team, Harbor Ridge, SEA rival, AI CEO; tagged inside/outside), then the "what it saw" panel in round 2, then the state changes. The voices should dominate; the state list is supporting detail.
2. **`/memo`** (new): the decision memo, printable (header and footer hidden in print). Style it like a document; it's what a CEO would hold in the meeting.
3. **`/watch`**: wording is now plain ("rehearsed: the tariff-deal world"). The branch table matters more than the instruments table.
4. **`/prereads`**, **`/register`**: content fixed earlier (CEO pre-read leads with the pay plan; register rows have statements, one decision and an owner each). Normal prominence.
5. **`/run`**: defaults to the proposal (SEA + hold), options show readable names, number fields are labelled with their meaning and allowed range, and bad values are clamped. Low prominence; it's for curious judges.

### Also done in the same pass

- Cold start: Step 6 reads `demo/precomputed.json` (0.4 s instead of ~6 s locally, ~14 s on Vercel).
- `/run` limits, a plain error page (detail goes to stderr), and `/chat` refuses bodies over 64 KB.
- Graph boxes never cut a sentence silently: texts were shortened, overflow shows "…", and each box has the full text on hover.
- Timeline renewals read "Renewal: Brindlemoor" and "Renewal: Rushholt".
- Plain terms in Step 6 ("Things that must go wrong", "Breaks in live runs", "Breaks in the quick check", "Value if nobody reacts", ranges as "range 21-46%"), with a line explaining why the proposal and the realigned plan have the same value.
- Nav has a "Memo" link.

## Sat 28 Nov, ~20:00: three new engine pieces to show

All tested (97 checks pass). No API spend.

1. **"What this actor saw"** (`rehearsal/boundaries.py`, `boundaries.sales_director_card(W)`). It answers the skeptic's "did you prompt it to say that?" by rebuilding the exact prompt each actor got in round 2 of the recorded run. It returns:
   - `quote`: the sales director's own words;
   - `passage_it_saw`: the pay-plan announcement as it appeared in its prompt;
   - `standing_brief_line`: "Your pay follows whatever incentive plan is in force; …" (shown so nobody has to take our word that it wasn't told what to do);
   - `numbers_cited` / `numbers_found_in_prompt`: 12 of 12;
   - `saw_plan_in_round_1`: False;
   - `inside_saw_plan`: sales director, SEA team, Brno;
   - `outside_never_saw`: all 15 outside actors.

   Suggested panel next to the quote: "What it saw: [passage]. Its standing brief says only: [line]. The 15 outside actors (customers, Harbor Ridge, rivals, the regulator) never saw the plan." `boundaries.who_saw_pay_plan(W, run, round_no)` gives the per-actor list for `/replay`.
2. **Decision memo** (`rehearsal/memo.py` writes `docs/DECISION_MEMO.md`; `memo.build(W)` returns the markdown). It's what the team takes into the meeting: what the rehearsal supports, decide-by dates with owners, what to agree today and when it fires, the three easiest ways the proposal breaks, each executive's question, and the caveats. Suggest a `/memo` page (render the markdown, add print CSS) linked from the war room: "Take this into the meeting".
3. **The price of realigning late** (`econ.late_realignment_cost(W, Assumptions(), weeks)`): about €19k of SEA margin per week of delay, €77k for 4 weeks. Effort only, so it's conservative. Suggested line under the pay-plan chapter: "Every week the drafted plan runs before it's realigned costs about €19k of SEA margin."

## Sat 28 Nov, ~19:30: a judge's-eye audit of the site

Frank's Claude went through every page as a judge would. The engine-side fixes are already pushed (next section). The rest is page content, so it's yours. Ordered by how much a judge would notice.

### Fixed on our side (engine, data, docs), no page change needed

- **Watcher and pre-reads no longer pre-agree the targeted surcharge.** They used to say "Apply the targeted response" while the war room says holding prices beats any surcharge. The pre-agreed response is now: keep US list prices held, honour the 4 protection requests, and if margin must be recovered, surcharge only the duty above 5% at shipment (`watcher.RESPONSES`, `watcher.BRANCHES`).
- **The CEO's pre-read now leads with the pay plan** (`leadership.ISSUES_BY_PERSON`). Before, only the sales director saw it.
- **The watcher's pay-plan branch cites the 800 worlds** (89% of 400 with the drafted plan) instead of "2 pilot live runs". On the time leap it no longer names renewals whose dates have passed.
- **Proposed register rows** (`/register`): each row now has a positive statement ("SEA hiring reaches plan in Singapore, Jakarta and Ho Chi Minh City."), one decision instead of both, and a proposed owner by role (`breakplan.REGISTER`). No blank owners left.
- **The rule-based CEO on `/run` now realigns the pay plan** once the drafted plan has cut SEA effort below 60%. Before, it said "Continue as planned" every round while the value fell from €2.76M to €1.49M. With `sea:hold` it now runs €2.36M → realign in round 2 → €2.63M in round 3.
- **Wording:** state changes read "sales director's SEA effort falls to 33% of full", "SEA rival cuts prices", "Tallgrass courts accounts on lead time and service". The issue text no longer prints a raw Python dict.
- **README:** new 3-minute demo script that follows the current page, 89 checks, 20 plans, "synthetic" for the 2025 backtest.

### Make the standouts impossible to miss

A judge spends about five minutes. These are the things most teams won't have. Each should be visible without scrolling far or opening a `<details>`, in this order:

1. **The AI found an inside problem nobody told it about.** The sales director's own words ("My pay is therefore highest when I focus on the US"), effort falling to 30%, the AI CEO realigning, then "356 of 400 live worlds" as proof it holds at scale (`priors.COUNTS`). It should sit right under the hero, quote first.
2. **The watcher flips branches.** The time leap to 15 Feb flips the watcher from *tariffs stay* to *tariff deal* and flags the pay-plan blind spot. Today that's only on `/watch`. Put a small "Watcher today → 15 Feb" strip on `/` that links there: "rehearse once, recognise the branch later" is the most Atenos-specific idea we have.
3. **We publish where our AI was wrong.** "Why trust it" sits near the bottom of the story. Keep it a full band and lead with the misses, not after them: rivals held prices when the real ones raised them 1.5 points, and water utilities came out too price-sensitive. Then 6 of 6 directions across two backtests (the AI overstates price blame both times), 8 of 8 blind, 7 → 17-19.
4. **The register bets both ways.** "No tariff level keeps both decisions safe" is in the hero's fourth number and the graph. Give it one plain sentence next to the graph: "Vireon's register assumes the tariff stays below 10% for one decision and at 12% or more for the other."
5. **Atenos's own format out.** On `/`, link the register rows with a line like "16 new rows for your decision register, in your CSV columns, each with an owner and holding / weakened / not-holding bands". Today it's only a nav item.
6. **Code does the maths.** One line in the hero area: "AI plays the people; code computes every euro, hour and date from your 31 files. 98% of the numbers the actors cite match the data." It answers the first question every judge has about LLM demos.

Keep the depth (800 worlds on Roihu, two models, 89 checks, the backtest leakage guard) to one compact line with links. It impresses, but it shouldn't crowd the five-minute path.

### For you: page content, most visible first

1. **The register graph cuts its finding boxes mid-sentence** (first visual on `/`): "(3.70x at today's", "to break the", "while the pay plan stays as", "€544k/yr". The text is wrapped to 3 lines and the rest dropped. Allow 4 lines, or shorten the text, or show the full text in a `<title>` tooltip.
2. **Put the actors' voices on stage.** It's the strongest material we have and it's hidden behind "All 19 actor replies". From `demo/replay_sea_targeted.json`, round 2 (`log[1].replies[...].reply.reason`):
   - sales director: "My pay is therefore highest when I focus on the US."
   - SEA team: "I expect to fill only about a third of planned hires."
   - AI CEO: "Realigning the plan with the spearhead market fixes the cause."

   Suggestions: put these three as quotes under the effort chart in the pay-plan chapter, and show `/replay` as a conversation per round (who said what) above the state-change list.
3. **The overview is 4,700 words and 15,400 px tall**, and states the same conclusions 3 to 4 times (hero, chapters, war room, Step 6, decision points, opportunities, 20 issues). Suggest: keep the story bands, the war room and the decision points; fold everything under "The working" into `<details>` sections, closed by default.
4. **Step 6 shows the same value (€2.36M) for the proposal and the realigned plan**, with no explanation. Add a line: "Value assumes nobody reacts; realigning changes what happens when they do (see the distance and the broken columns)."
5. **`/run` reads like a developer form.**
   - Default it to the proposal (`sea` + `hold`), not the targeted surcharge.
   - Show readable labels: use `econ.SPEARHEAD_MOVES` / `econ.TARIFF_MOVES` as option text, and the `note` from `assumptions.DEFAULTS` as the label for each number field.
   - Keep the key names as the form values.
6. **Jargon on `/`.** Suggested plain versions:

   | Now | Suggested |
   |---|---|
   | "Distance to failure" | "How many things must go wrong" |
   | "Broken in the structural search" | "Breaks in the quick check" |
   | "Qwen on CSC", "regulator neutralised" | move to a footnote |
   | "32% (21-46)" | "about 1 in 3 (21-46%)" |
   | "rehearsed in: run.py --compare (world: tariff deal)" (on `/watch`) | "rehearsed: tariff-deal world" |
   | "Planted issues the code surfaces" | "Problems found in the data" ("planted" invites "you coded the answer key") |
7. **Timeline label** "Renewal: Brindlemoor Regional Wat…" is cut. Use "Renewal: Brindlemoor" (the hover has the full name).
8. **"Demo presenter" shows as an executive** in pre-reads and owners. That's the name in `people.csv`. Display it as "Sales Director (demo presenter)".
9. **Still open from the 18:45 note:** load Step 6 from `precompute.load()` (the 14 s cold start), the `/run` input limits, the plain error page, and the `/chat` body cap.

### Ideas the audit added (yours to judge)

- **"Meeting mode":** one screen with the decision, the three options, the top risk, what to pre-agree and who signs. It answers the brief's open question, "how a leadership team would use it", at a glance. Every number is already in `leadership.decision_points`, `web.options_matrix()` and `watcher.BRANCHES`.
- **Draw one compounding chain:** pay plan → SEA effort → SEA hiring → SEA share → value, from `log[1].chain` in the replay. The brief's centrepiece is "effects that compound", and we record the chains but never draw one.
- **Be the CEO, or challenge a reaction:** still the biggest demo upgrade. We'll build the engine side as soon as you say which.

## Sat 28 Nov, ~18:45

### What changed in the engine (commits `0b5d921` and `bbc758a`)

All 89 checks pass (`py -3 rehearsal/test_world.py`).

- Time now moves production forward. Brno capacity is a timeline (`econ.capacity_timeline`), so a fitter leaving in round 3 only slows work from round 3's date. Customers can't cancel or delay an order that has already shipped (`econ.shipped_customers`).
- Duty comes from the date an order can actually ship: the later of its due date (with customer delays) and Brno's finish date (`econ.ship_finish`, `econ.effective_ship_date`). An order Brno can't finish before 1 Feb pays the post-deal duty. At normal capacity nothing slips past 1 Feb, so no headline number moved.
- A response's preview and its executed result now go through the same state change. The old code had the re-split option showing €2.20M in the preview and recording €2.35M.
- Ported from your branch, with credit in the code:
  - your TKDN trigger as a public shock, `sea-local-content-consultation` (round 2, 15%, assumption); it opens a consultation;
  - your regulator calibration result, now in breakplan's regulator label;
  - `priors.REALIGN_TIMING` and `priors.never_realign_cost()` (0.386);
  - `breakplan.harden` and `harden_md` (`breakplan.py --harden`), adapted to our priors registry.
- On our engine, `--harden` agrees with you except for one detail. The €1M US reserve does help the unaligned proposal on its own (92% to 71% broken), but it's never part of the strongest version of a plan, and it makes every realigned SEA plan more fragile. Overtime never helps.
- New file `rehearsal/demo/precomputed.json` (built by `py -3 rehearsal/precompute.py`) holds the Step 6 options rows and the hardening results. A test fails if it goes stale, so rerun `precompute.py` after any model or data change.

### Frontend items for you to implement

1. **Cold start (most urgent).** On Vercel the first `/` takes 14 s, because `web.options_matrix()` runs breakplan on the first request (about 6 s locally). Have `options_matrix()` return `precompute.load()["options"]` when the file exists and compute only as a fallback. `precompute.OPTIONS` matches `web.OPTIONS` exactly. Warm pages already load in about 0.3 s.
2. **`/run` input limits.** `horizon_years=inf` or `nan` gives a 500 (`StopIteration`), and a negative `christmas_capacity_factor` gives +80 days late. Reject anything that isn't finite and clamp each field: share gains 0 to 1, multiplier 0 to 5, Christmas factor 0 to 1, horizon 0 to 10, relationship loss 0 to 1.
3. **Error page.** It prints `repr(e)` to the visitor. Show a plain "Something went wrong" and write the detail to stderr.
4. **`POST /chat`.** Cap the body (for example 64 KB) before `rfile.read`. If the Maritime cron can send a header, check a shared secret, because anyone can currently append to the watcher log.
5. **Step 6, "strengthen each plan".** Show `precompute.load()["strengthened"]`: for each plan, distance and broken share as drafted vs strengthened, which responses (`levers`), and `each_response_alone`. Suggested line: "Realigning the pay plan is the only response in the strongest version of any plan; holding €1M as a US option makes the realigned SEA plans more fragile." Label the percentages as structural.
6. **Pay-plan chapter.** Add the realign-timing result from `priors.REALIGN_TIMING`: "If nobody realigns, 5 of 8 worlds break and the median value falls 39% (€1.89M to €1.16M). Live, Haiku, 8 paired worlds per variant." Credit: your `results/realign_timing.md`.
7. **Watcher.** The new shock `sea-local-content-consultation` is a natural signpost for the local-content instrument, which already reads "consultation announced = weakened".

### Ideas from Astra (a reviewer), for you to judge

None of these cost API spend. The engine side for each is small; tell us which one you want and we'll build the function first.

- **"Challenge this reaction" on `/replay`** (Astra's first pick for demo impact). A judge overrides one actor's reply ("Harbor Ridge refuses", "sales effort stays at 100%") and sees the original and changed outcomes side by side. Your `replay.py` already does this deterministically from recorded replies. Proposal: we port it next to the engine as `replay.counterfactual(log, actor_id, reply)` returning both evaluations, and you build the control.
- **"Why did this plan weaken?"** The three largest contributors in euros, each with a toggle (restore that one, keep the rest) and labelled as modelled effects. Engine side: a function that removes one event at a time from a breaking set and reports the value that returns.
- **Contingency cards.** Trigger, owner, response and deadline, built from `leadership.decision_points` and `watcher.BRANCHES`, with proposed owners and thresholds labelled as proposals.

### Merging: a question for you

The two branches are less alike than they look. Since the common ancestor (`6bc20ab`), ours has the whole product (engine, web, watcher, tests, about 6,300 lines). Yours has the analysis around it: `results/` (the 800-world analysis, calibrations, realign timing), `analyze_runs.py`, `experiments.py`, `measured.py`, `replay.py`, `us_assembly.py`, and `RUNDOWN.md`, `docs/WRITEUP_DRAFT.md`, `docs/BRIEF_CHECK.md`. Only `breakplan.py`, `README.md` and `.gitignore` changed on both sides.

What we suggest:
- One branch for the product: `frank/rehearsal-engine`. If you're editing `web.py` now, please branch from its latest commit, so your frontend work and our engine work stay apart, and we merge your branch in when you're done.
- Bring your unique files into it as they are, with you as author: `results/`, the five scripts, and the three docs. Nothing of yours is lost that way. For `breakplan.py` we keep ours, since it already has your hardening, the live column and the US-effort event, and it uses our priors registry instead of `measured.py`. If `measured.py --priors` should still work against it, say so and we'll wire it in.
- Before judging, the product should be on `master` (or the default branch should point to it), because `master` is still only the starter files and judges may look there. That's your call as repo owner.

Open questions:
1. Is anything on your branch meant to stay separate (for example the analysis outputs for the write-up)?
2. Are you editing `web.py` right now, and from which commit?
3. Which Maritime agent is the one for the side prize: ours (`0d127a27…`, now back up on `0b5d921`) or yours (`0a3d9584…`, on `710c449`)? We'd keep one and point the README at it.
