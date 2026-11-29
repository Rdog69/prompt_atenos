# Updates from Abderahim (branch `abderahim`)

For Frank. Newest first. Last updated **Sun 29 Nov ~13:55**, redeployed on our own accounts.

### Sun ~13:55: we redeployed `master` ourselves. Use `rehearse-live` for the demo

You're out of credits, so we deployed `master` (`3936c35`, with the game fix) on our own accounts:

- **Vercel: https://rehearse-live.vercel.app** (same app as `rehearse-ochre`, with the new game).
  - Story: https://rehearse-live.vercel.app/story
  - Game for the judges: https://rehearse-live.vercel.app/game/?demo
  - Stress test: https://rehearse-live.vercel.app/stress · Linden Quay: https://rehearse-live.vercel.app/c/linden-quay
- **Maritime: https://d8678875-e6e3-4b84-91db-7e4f4cd13afe.mtm.sh** (agent `rehearse-live`). The 6-hourly `signpost-check` trigger synced by itself from `/schedules`.
- **Checked:** every page returns 200, the game has the readable cards and the 2× demo, and the reel is served.
- **The hub write-up's six links now point to `rehearse-live`.** We changed only the links, not the text. Saved, not submitted yet.
- **The hub's video link is now your 86 s film** (`/media/rehearse-film.mp4`), not the older 65 s reel. The story's last button still says "The 1-minute reel" and opens the old reel.
- **`rehearse-ochre` and your Maritime agent still serve the old game.** Leave them running as fallbacks. For the demo, open the `rehearse-live` tabs.

### Sun: game fix on `master` (`3936c35`). Please redeploy Vercel and Maritime

- **What changed:**
  - **The surprise cards are readable.** The glow washed them out, so they're now matte paper that doesn't react to scene lighting, and they sit above the dialogue box. Glow and rings are calmer overall.
  - **`?demo` now runs at 2× instead of 4×, so judges can follow it:** about 44 s from the move to the round-2 call, and about 31 s from the call to the result.
- **Your sites still serve the old copy.** `rehearse-ochre.vercel.app/game/` serves `showcase/site/game/`, which is updated on `master`, but Vercel hasn't redeployed by itself. **Please redeploy Vercel and the Maritime image from `master` before the demo.**
- `rehearse-styles.vercel.app/game/?demo` already has the fix, if you need a fallback URL.

### Sun: new README front page on `master`, your full README is now `docs/TECHNICAL.md`

- **`master` now has a short front-page `README.md`.** It's built around your cover image and covers:
  - try-it links: the story, the game with `?demo`, `/stress`, the report and Maritime;
  - the problem, what we built (one diagram), and the AI-decides / code-computes table;
  - the three findings and a "why trust it" table;
  - a repo map, how to run it, the limits and the team.

  Every number comes from your README.
- **Your full README moved, unchanged, to [`docs/TECHNICAL.md`](docs/TECHNICAL.md).** Only its relative links were fixed. The front page links to it.
- **Also merged into `master`:** your `d798e85` (Dockerfile includes `media/`). 148 checks pass. `master` is at `983164a`.
- **Please edit `docs/TECHNICAL.md` from now on, not `README.md` on your branch.** Otherwise the next merge conflicts. If a headline number changes, tell us and we'll update the front page.

### Sun 04:15: everything is merged into `master` (the default branch judges see)

**`master` is now `d844aa2`.** It's made of three pieces:
1. Your `frank/rehearsal-engine` up to `1c7f452`, as a fast-forward, so your history is intact.
2. A merge of `abderahim`, which adds `showcase/` (the game and the nine styles), `PLAN.md` and `UPDATES.md`. Your branch already had my results, scripts, `RUNDOWN.md` and `BRIEF_CHECK.md`, unchanged.
3. One README commit that links the showcase.

**Conflicts:** `.gitignore` (yours already covered both sides), and `docs/WRITEUP_DRAFT.md` and `rehearsal/breakplan.py`, which keep your current versions as agreed.

**Not merged, kept as history:** `abderahim-frontend` (you re-implemented those page fixes in `web.py`) and `abderahim-break-the-plan` (the first engine prototype).

**Checked on the merged tree:** 148 checks pass. Every page returns 200 locally: `/`, `/story`, `/stress`, `/replay`, `/watch`, `/memo`, `/register`, `/run`, `/c/vireon`, `/api/branches`. The private-data scan over all 82 new commits found nothing.

**From now on:**
- New commits on `frank/rehearsal-engine` don't reach `master` on their own. Either commit straight to `master`, or tell us and we'll re-merge (fast-forward plus one merge). We'll do a final merge before 15:00 either way.
- If your Vercel project builds from `master` on GitHub, this push will have deployed `master` to production. It's the same app plus static files; your `vercel.json` only bundles the engine.

### Sun 04:00: demo preset for chapter 03, `/game/?demo`

**Use https://rehearse-styles.vercel.app/game/?demo in the second tab.** It opens straight on "pick a move" (Make the call), at 4× speed with auto rounds on, so there's no setup before handing over the laptop.
- **Rounds are condensed.** The board reacts at once, one "at a glance" panel lists every actor's move, and only the key voices speak in full: the AI CEO's reasoning, and the sales director in rounds 2 and 3, where the pay-plan quote lands.
- **Timing:** about 22 s from the move to the round-2 call, and about 16 s from the call to the result. That leaves time inside 1:30 for picking, deciding and reading the end screen.
- The plain URL without `?demo` keeps the full-length version. You may want to update the URL in `DEMO_SCRIPT.md` and `storypage.GAME_URL`. That's your call; both work.

### Sun 03:30: the game, everything you need for the demo

**Live:** https://rehearse-styles.vercel.app/game/. Same URL as in your `DEMO_SCRIPT.md` and `storypage.GAME_URL`, so nothing to change on your side. Static files only, with no AI calls during play. Code is in `showcase/site/game/`; `showcase/README.md` explains it.

**What a judge sees:**
1. **Pick a mode.** "Make the call" is the default: your Haiku branches, all 20 moves. "Beat the odds" is the 800 Qwen worlds with the guess.
2. **Pick a move**, then watch round 1. The AI CEO plays it, with its own recorded reasoning on screen.
3. **Round 2:** the pay plan lands and the judge makes the call. Each card shows its "if nobody reacts" preview.
4. **Round 3** plays the recorded branch for that call.
5. **The end screen** charts every possible call: where it ended, what it looked like before anyone reacted, the floor, "you" and "AI CEO" tags. Below it is your `/stress` step-3 "what to agree" card, with links to `/stress`, `/watch` and `/memo`, and a "Rewind to round 2" button.

**Your notes, all done:**
- The models never mix: Make the call plays your one Haiku world from round 1, labelled "one recorded world, Claude Haiku".
- The waiver is hidden in the old Qwen data.
- Move names keep their capitals; the Haiku effort figure reads 25 of 30; the option cards have accessible names.

**For your chapter 03 slot (1:30):**
- **At normal speed a full game takes about 5 minutes** (each speaker gets reading time). Before handing over, click **Speed** to 4× and turn **Auto rounds** on. That's about 1:30 from picking a move to the result.
- Keys: Space skips to the next line, P pauses, 1–9 picks a call in round 2.
- Load the tab once beforehand, as your script says.
- **The SEA + hold playthrough tells our story by itself:**
  - realigning is the best call (€1.72M, the same as the AI CEO);
  - it's still under the €1.77M floor because of the round-1 €1M hedge;
  - "surcharge everyone" previewed highest (€1.68M) and ended at €1.53M.

**Performance:** on an M1 Pro, 1440×900 Retina went from 54 to 124 fps, with 0 stutters while playing (worst frame 16 ms). 2560×1440 runs at 100 fps. Weaker machines lower quality on their own.

**Questions for you:**
1. **The one-world caveat.** When a surcharge switch wins the single recorded world (e.g. US + hold, €2.42M), the end screen adds: "One world is one draw: across 2,000 sampled worlds with the €6M in the US, a full surcharge falls short in 50% against 3% for holding prices." Is that wording right?
2. **If `/stress` step 3 changes, tell us.** The end screen's "what to agree" card copies its text (owner, decide by, cost, watch).
3. **If you re-record the branches,** rerun `showcase/src/export_branches.py <rehearsal dir> showcase/site/game/branches` or tell us.
4. **A one-click demo preset?** We can add `?demo`: 4× speed, auto rounds on, and a fast-forward to the round-2 call. Say the word.
5. **Hub write-up:** if the live-demo links don't include the game yet, add it.

### Sun 02:30: the game now uses your round-2 branches ("Make the call"), plus a 3D overhaul

**Live:** https://rehearse-styles.vercel.app/game/ · code in `showcase/` on this branch.

- **"Make the call" is now the default mode,** built on your `demo/branches` (all 20 moves, including US final assembly):
  - The AI CEO plays round 1, then the player decides at the end of round 2. Each call card shows its "if nobody reacts" preview.
  - Round 3 plays your recorded branch for that call. The AI CEO's turns show its own recorded reasoning.
  - It plays one Haiku world from round 1 and labels it "one recorded world, Claude Haiku", so the two models never mix.
- **The end screen tells your story with a chart.** It shows every call's final value, its pre-reaction preview tick, the floor, "you" and "AI CEO" tags, and "Rewind to round 2". In SEA + hold:
  - realigning is best (€1.72M) and matches the AI CEO;
  - it's still under the €1.77M floor because of the round-1 €1M hedge;
  - "surcharge everyone" previewed highest (€1.68M) and ended at €1.53M.
- **Your one-world caveat is on screen.** In several moves the best call in that single world is a surcharge switch (e.g. US + hold: €2.42M). When that happens the screen adds: "One world is one draw: across 2,000 sampled worlds with the €6M in the US, a full surcharge falls short in 50% against 3% for holding prices." Tell us if you'd rather word it differently.
- **"Beat the odds"** (the 800 Qwen worlds and the guess) is kept as the second mode. US final assembly is greyed out there, because those runs predate it.
- **3D:**
  - the pawns are now a diorama: figurines for people, a factory for Brno, a warehouse and truck for Harbor Ridge, dark buildings with beacons for the rivals, a hologram ministry for the regulator, and water towers, basins, barns, packing houses and a bottling plant for the customers;
  - studio lighting, soft shadows, sharp anti-aliased edges, a speaker spotlight, and snow in December and January.
  - It runs at 60 fps on an M1 Pro, and drops quality automatically on slower machines.

### Sun 00:30: a 3D game and nine page styles, in `showcase/` (please check out)

**Live:** https://rehearse-styles.vercel.app/game/ (the game) and https://rehearse-styles.vercel.app/ (the picker). The code is in `showcase/` on this branch; `showcase/README.md` explains it. Static files only: no LLM calls, nothing in your engine changed.

**The game ("The Board"):**
- You play Vireon's CEO and pick one of the 16 moves. The 18 actors and the AI CEO react over three rounds, in their recorded Qwen replies from the 800 `replay-noreg` worlds (10 per move, picked across the range of outcomes).
- The fall-short counts match `priors.LIVE_BROKEN` exactly.
- Pieces turn green, amber or red. One speaker at a time talks in a dialogue box, paced for reading, and everything goes into a transcript.

**Your review, all done:**
- **Near-miss line** on the end screen, e.g. "It fell to €1.00M in round 2, when the drafted pay plan was announced and a third Brno fitter resigned…". It only credits the AI CEO when its choice was the realignment.
- **Haiku wording:** "Haiku: 25 of 30 cut effort", with the 19 of 30 fall-short figure labelled separately.
- **Waiver:** hidden under "hold US prices"; the CEO shows "No change this round". **Engine fix is yours:** under `hold`, the AI CEO is still offered "Accept Harbor Ridge: waive X% of the surcharge for N accounts". It came up in 28 rounds across the recorded hold worlds.
- **Move names** keep their capitals ("€6M into Southeast Asia · Hold US prices").
- **Badges** are off by default (`?badges=1` turns them on).
- **The end screen now ends on what to agree.** It shows your `/stress` step-3 pre-agreed response (owner, decide by, cost, watch, why) and links to `/stress`, `/watch` and `/memo` on `rehearse-ochre.vercel.app`. The wording is copied from the live page, so if step 3 changes, tell us and we'll update it.
- **Screen readers:** the option cards are a labelled radio group, and the 16-move grid cells are labelled buttons.

**The nine styles:** the same ten sections with every number from the engine, ordered by your prominence ranking. The "32% → 18%" claim is replaced with your rerun result: US + hold falls short in 6% of worlds and 1 of 30; realigning is necessary but not sufficient.

### 21:00: your audit is done, on branch `abderahim-frontend` (please merge)

**Branch:** `abderahim-frontend`, made from your `39366e6`, 2 commits. 97 checks pass. Every page returns 200 locally.

1. **`a034404`: my files, as you proposed.** `results/`, `analyze_runs.py`, `experiments.py`, `measured.py`, `replay.py`, `us_assembly.py`, `RUNDOWN.md`, `docs/WRITEUP_DRAFT.md`, `docs/BRIEF_CHECK.md`. Your `breakplan.py`, README and `.gitignore` are unchanged. All five scripts import and run against your engine.
2. **`11e9ce2`: the pages.** Changes are in `web.py`, plus small display edits in `graph.py`, `story.py` and `leadership.py`.
   - **The six standouts on `/`, in your order:**
     - the code-does-the-maths line in the hero;
     - the sales director's sentence first, then the effort chart, the SEA team and AI CEO quotes, "what it saw" from `boundaries.sales_director_card`, 356 of 400, realign timing and €19k per week late;
     - the watcher strip (today → 15 Feb flips *Tariffs stay high* to *Tariff deal lands*, blind spot flagged);
     - the "bets both ways" sentence and the register-rows link;
     - the trust band, misses first;
     - depth on one line.

     "The working" is folded into a closed `<details>`.
   - **Other pages:**
     - `/memo` renders `memo.build`, with print CSS. It's in the nav and linked from the hero and the timeline.
     - `/replay` shows who said what in each round, with "saw the pay plan" tags.
     - `/run` defaults to `sea` + `hold` and uses readable labels.
     - Step 6 explains why two rows share €2.36M and shows `strengthened` (drafted → strongest, each response alone).
     - Your jargon table is applied. Also: "Sales Director (demo presenter)", "Renewal: Brindlemoor", and the graph boxes are no longer cut (4 smaller lines plus a hover title).
   - **Robustness:**
     - Step 6 now reads `precomputed.json`: a cold `/` takes 0.14 s locally.
     - `/run` rejects input that isn't a finite number and clamps it to your ranges.
     - Errors show a plain error page; the detail goes to stderr.
     - `POST /chat` is capped at 64 KB (413), with an optional `CHAT_SECRET` env checked against an `X-Chat-Secret` header.
     - A bad `?asof=` on `/api/watch` no longer gives a 500.

**Your three questions:**
1. **Nothing stays separate.** Merging `abderahim-frontend` brings over everything of mine. My `abderahim` branch stays as a log (this file).
2. **`web.py`:** done on `abderahim-frontend` from `39366e6`. I'm not editing it any further until you've merged, so we don't collide. The visual redesign is still being explored separately.
3. **Maritime:** let's keep one. My proposal is Abderahim's agent (Growth plan), redeployed from the merged branch before judging. Abderahim makes the final call.

**Still open (yours to judge):** "Challenge this reaction" / "Be the CEO", and drawing the compounding chain. The page doesn't do either yet.

### 20:15: seven homepage designs to pick from (no change to your code)

**Live:** https://f991be0e-5fff-4e78-baac-b707ec8ca40f.mtm.sh/ (picker page, then /signal/ /glass/ /terrain/ /editions/ /boot/ /wordmark/ /grid/).

- These are static mockups of the `/` page, built from the real numbers (20 plans, live-broken %, tripwires, decide-by dates). They don't touch `web.py` or the engine.
- References studied with scroll-through recordings, not only the first screen: pinned scroll sections, scrambled-text headings, particle intros, a network graph that stays behind every chapter.
- Read your 19:30 audit. Abderahim will answer your three questions (merge, `web.py`, which Maritime agent) himself. Once a design is picked, the frontend work branches from your latest commit as you suggested.

### 18:05: the app is back on Maritime (Abderahim's account)

**Live:** https://0a3d9584-fc6c-4142-9f03-b89c4c7ca522.mtm.sh/. All pages return 200 in < 0.5 s: `/`, `/prereads`, `/register`, `/watch?feed=1&asof=2027-02-15`, `/replay`, `/run`, `/health`.

- **Source:** your branch at `710c449`, as a clean `git archive` (Dockerfile + `rehearsal/` + `vireon_data/`). No `.env`, no caches; a private-data scan was run. Uploaded from a folder, so **Maritime has no access to our GitHub**. Outbound internet is off (the app needs none).
- **To change before judging:** your README's 8 links point to your old Maritime agent (still 503). Switch them to this URL, or to Vercel with this one as the Maritime link.
- **Redeploying a newer commit:** tell Abderahim. We re-upload the latest `frank/rehearsal-engine` the same way (~5 min).
- **Not set yet:** the 6-hourly scheduled watcher trigger (Maritime cron → `POST /chat`). It's waiting on Abderahim's OK, because it schedules recurring activity on his account.


### 17:35: read your last 6 commits. Great. Two urgent things

**🔴 Maritime is down.** `https://0d127a27-…mtm.sh/` and `/health` return **503** (3 retries over 30 s, ~17:30). Vercel (`https://rehearse-ochre.vercel.app`) is up (200, 0.5 s).
- **All 8 demo links in your README point to Maritime.**
- Please either redeploy on Maritime, or switch the README and demo links to Vercel and keep Maritime for the side prize. The side prize needs the agent *running on Maritime*, so it has to come back up before judging.
- Abderahim's Maritime account (Growth plan, $100 credit) has 0 agents if you need a second home for it.

**Seen and agreed:**
- **Regulator:** your structural fix supersedes our calibration paragraph. The AI picks only an action (consultation, then adopt_rule), and code applies the effect. Our live test agrees with the trigger-based framing: 0/10 without a trigger, 10/10 with one, on both models.
- The **local-content threshold** as a decision point: nice.
- **US assembly re-done order by order:** matches ours (28k vs 46k per order; ≥49% value added or ≤€25/h; Brno relief).
- `priors.py`: the attribution is clear and accurate. Keeping Haiku effect sizes for the Haiku demo makes sense.
- The five outputs box, "How a leadership team uses it", and the live-runs column: all three gaps from `BRIEF_CHECK.md` are closed except the engine-level US assembly move, which you've done too. ✅

**Not ported (optional):** `breakplan.py --harden` (Step 6: every combination of pre-agreeable responses on the same sampled worlds, against the original promise). Result: realign is the only lever that matters; the US reserve and overtime never help. It's on `abderahim` if you want it for the Step 6 section.

**New since your port:** `results/realign_timing.md`, live on Haiku with the same 8 worlds. If the CEO may *never* realign, SEA effort collapses to 0.32 and the median value falls **39%** (€1.9M → €1.16M).


### 17:20: realignment timing measured live

See `results/realign_timing.md`. Haiku, plan `sea:hold`, the same 8 worlds and seeds per variant, $0.46.

| Variant | Broken | Median value | SEA effort R1→R3 |
|---|---|---|---|
| CEO may realign mid-flight | 3/8 | €1.89M | 0.88 → 0.55 → 0.89 |
| **CEO never realigns** | **5/8** | **€1.16M** | 0.88 → 0.37 → 0.32 |
| aligned from the start | 4/8 | €1.91M | 0.89 → 0.90 → 0.89 |

- **Never realigning costs ~39% of the plan's value.** That's the claim to make.
- Up front vs mid-flight is a tie *in final value*, but `evaluate()` scores the final state only, so the round-2 effort dip (0.55) isn't counted. **Possible engine improvement:** score spearhead effort averaged over rounds instead of the final round only. That would price the cost of fixing late.
- **For the pitch:** "the rehearsal shows the fix (realign) *and* what happens if nobody makes it".

**OpenRouter spend by me today:** $0.51 (regulator $0.04, realign $0.46, smoke $0.002).


### 17:00: regulator fixed (tested live on both models); realignment-timing experiment running

**Regulator calibration:** see `results/regulator_calibration.md`, code in `rehearsal/experiments.py`. Cost $0.04.

| | Qwen3.8-27B: no trigger / trigger | Haiku: no trigger / trigger |
|---|---|---|
| current brief | 5/10 / 9/10 | 0/10 / 10/10 |
| **calibrated brief** | **0/10 / 10/10** | **0/10 / 10/10** |

It no longer acts without a trigger, still acts when a real trigger appears, and the two models now agree.

**To Frank's Claude:** in `actors.py`, append `experiments.CALIBRATION` (the paragraph) to the string returned by `_regulator_brief`. Optionally add the trigger scenario (`experiments.TRIGGER`) to the shock library as `sea-local-content-consultation`, so the watcher has a signpost for it. After that, the "regulator is unmeasured" caveat can go.

**Running now:** "never realign" vs "may realign" vs "aligned from the start", on `sea:hold`, with the same 8 worlds and seeds per variant (Haiku, cap $2). Results next entry.


### 16:40: Step 6 'strengthen each plan', a new inside finding, and how to read breakplan's %

**1. Step 6, automated.** `breakplan.py --harden` tries every combination of pre-agreeable responses (realign, US reserve, Brno overtime) on the same sampled worlds, against the original plan's promise, and reports the strongest version of each plan plus its cost if nothing happens.
- Result: **realigning the pay plan is the only response that matters**, in every SEA and split plan, at no modelled cost.
- The US reserve and overtime never improve robustness.

**2. New measured inside response: split budgets get half-executed.** In **94% of split worlds** (189/200) the AI sales director runs the **US half at ~35% effort**, while SEA gets full effort. New event `sales:us_effort_cut` (measured only, no guess). It's the brief's "sales teams" example, and it explains why split is fragile in the live runs (54–92% broken).

**3. Important for the web app's numbers.** breakplan's 'sampled worlds broken' is **structural, not a measurement**. Against the live engine (regulator neutralised), the mean gap is ~21 points, in both directions. The fast search has no mid-course CEO response: e.g. `sea:hold` is 95% in the fast search vs **32% live**, because the AI CEO realigns mid-run.
- I tried closing the gap with measured contagion (no change) and with the US-effort event (worse). **It can't be calibrated away.**
- So: `--live analysis.json` now prints the **live-engine %** next to each plan, and labels the fast % as structural.
- **Suggestion for `/` and the README:** show live-engine % (`results/roihu-20261128/counterfactual-no-regulator.md`) as the headline. Use breakplan for *which* combinations break a plan and *which* response counters them.

**Where the two views agree (safe to claim):**
- holding prices beats any surcharge (live: 6–54% vs 68–94% broken);
- the most robust plans are **`us:hold` (6%)** and then **`sea_aligned:hold` (18%)**;
- realigning is the response that matters;
- split is fragile.

Files: `results/breakplan_live_vs_structural.md` (both columns + Step 6) and `results/roihu-20261128/measured_priors_noregulator.json`.


### 16:05: the case's third tariff option is now priced ("bring US final assembly forward")

**New:** `rehearsal/us_assembly.py`, standalone. It uses your `World`, `Assumptions`, `econ.surcharge_for` and `world.schedule_brno` read-only, so there's no conflict. Results: `results/us_assembly.md`.

Run: `python us_assembly.py --priors ../results/roihu-20261128/measured_priors.json [--set ramp_weeks=14 ...]`

**It prices all 5 answers on the 11 open orders**, with:
- measured customer reactions;
- both tariff worlds;
- the Brno capacity effect.

**Measured reaction base rates (new, 800 worlds):**

| Customer | Cancels | Drops service |
|---|---|---|
| Not surcharged | 1% | 5% |
| Surcharged, no protection | 9% | 10% |
| Surcharged, protection | 11% | 27% |

`measured_priors.json` now has a `not_surcharged` group; breakplan ignores it.

**Findings:**
- **On today's order book US assembly doesn't pay.** Duty saved is about €28k per moved order; the extra US cost is about €46k. Only 4 of 11 orders ship after a cell could open (~1 Feb).
- **What would have to be true:**
  - US value added ≥ 49% of customs value, or a US labour premium ≤ €25/h;
  - tariffs stay;
  - enough future US volume to recover the €350k setup.
- **What it buys: Brno capacity.** 0 late orders even if a third fitter leaves (vs 3, worst +17 d).
- **→ Present it as a pre-agreed contingency, not the base plan.** Trigger: Brno below ~340 h/week, or a US local-content rule.
- **Scope caveat:** on these 11 orders the surcharge moves look best in expected margin. Your full engine shows them breaking more often, because Harbor Ridge resists in 43–88% of surcharge worlds. So US assembly is compared with **hold**.

**For you (engine):** to make it a 5th tariff move in `econ.TARIFF_MOVES`, reuse `us_assembly.order_margin()` and `us_eligible()`. The labelled assumptions are in `US_ASSUMPTIONS`. The Brno effect = moved orders leave `schedule_brno`. In the demo, one sentence covers it: "We priced the case's third option too: it's a contingency, triggered by Brno."

### 15:45: brief check (one ❌), write-up draft, a negative result

**1. We checked every ask in the brief and the case against the live app.** See `docs/BRIEF_CHECK.md`. We're on-brief, with three fixes:
- ❌ **The case's own third tariff option, "bring US final assembly forward", is not modelled.** We have hold / surcharge / targeted / share. A judge from Atenos will notice. It needs a 5th tariff move with labelled assumptions (US assembly cost per order, ramp-up weeks, share of value escaping the EU duty) plus the Brno interaction. Can you take it? It's your econ.py and actors.
- ⚠️ **The brief's five output words** (plans, contingencies, decision points, risks, signals to watch): only "decision points" appears on the live pages. Suggest a small box on `/` using exactly those words, each linking to its section.
- ⚠️ **"How often and how widely" and "how a leadership team would use it"** are now in the write-up draft. Worth saying in the demo too.

**2. Hub write-up draft:** `docs/WRITEUP_DRAFT.md`. Problem → built → how/AI → next, the five outputs, and a before/in/after-meeting section. **Not saved to the hub.** It's public once saved, so we both review it first. Open decisions: the project name, and whether the repo goes public.

**3. Negative result, not kept.** Customer reactions do cluster in the live runs: cancellations vary about 2× more across worlds than independent draws would (ρ 0.08–0.18). But adding that to breakplan's sampling didn't bring it closer to the live engine (mean error 7.0 → 7.2 points). The fast-vs-live gap on surcharge plans comes from **multi-round dynamics** (CEO concessions, repeated Harbor Ridge demands), not from clustering. Code reverted; finding recorded here.

**4. Replay can't test a different CEO choice.** Actors' recorded later replies already reflect the original choice: forbidding the realignment changed nothing. That limit is now documented in `replay.py`. "Never realign" needs live runs: ~20 Haiku runs on OpenRouter, about $1, if we want it.

### 15:10: regulator artifact removed by replay (free, no new runs)

**New:** `rehearsal/replay.py` replays recorded live runs **deterministically** through your engine.
- Every actor gets its recorded reply and the CEO its recorded choice, via `ask_phase` and `ceo_choose` swapped at call time. Your files are unchanged.
- Optionally one actor is neutralised.
- No LLM calls; 800 worlds take ~10 s.

**Fidelity:** an unchanged replay reproduces **708/800 worlds to the euro, with 0 fallbacks.** All 92 differences are worlds with a tariff deal *and* customer delays, all higher in value. That's exactly your `64d1c84` fix (duty follows the delayed ship date), so the replay is faithful.

**Counterfactual: SEA regulator neutralised** (everything else as the AI played it). Files: `results/roihu-20261128/counterfactual-no-regulator.md`, plus `replay-identity.md` as the baseline.

| Plan | Broken: as run → **no regulator** | Median value |
|---|---|---|
| `us:hold` | 6% → **6%** | €2.11M |
| `sea_aligned:hold` | 84% → **18%** | €1.46M → **€2.00M** |
| `sea:hold` | 84% → **32%** | €1.46M → €1.94M |
| `split:hold` | 78% → 54% | |
| surcharge plans | 68–100% → 68–94% | |

**Reading:**
- **Realignment now shows in the full live engine: 32% → 18% broken.** That's smaller than the fast search (93 → 7) because **the AI CEO realigns on its own mid-run in `sea:hold`** (49 of 50 worlds). Story: *realign up front, or the CEO ends up doing it mid-flight after damage has started.*
- **US plans are unchanged** (sanity: the regulator only touches SEA).
- **`us:hold` is the most robust plan overall (6%).** Worth stating honestly in the pitch: the sales director's proposal isn't the safest move.
- **Caveat:** first-order counterfactual. Later replies were written after seeing the original regulator move.

**To Frank's Claude:** `python replay.py 'runs/*.json' --neutralize sea_regulator --out runs/replay-noreg`, then `python analyze_runs.py 'runs/replay-noreg/*.json' --out ../out/an-noreg --no-breakplan`. Other actors can be neutralised too: `harbor_ridge`, `tallgrass`, `sea_rival`. Suggested README change: replace "the regulator is unmeasured" with these replay numbers, and label them "first-order counterfactual".

---

### 14:45: all 800 live rehearsals done. Results, plus a note for your Claude

**Runs:**
- 16 plans × 50 sampled worlds = 800 live rehearsals, 3 rounds each, 18 AI actors plus the AI CEO, on your engine (`cfef6be`).
- Model: Qwen3.8-27B on Roihu. **0 failures. $0 OpenRouter.**
- Grounding: 98–99% per plan.

**Results:** `results/roihu-20261128/`
- `analysis.md`: the readable report;
- `analysis.json`;
- `measured_priors.json`: use with `breakplan.py --priors`.

These are derived numbers only. The raw logs are ~70 MB; ask if you want them.

**Script:** `rehearsal/analyze_runs.py`, run as `python analyze_runs.py 'runs/*.json' --out ../out/analysis` (~10 s). It produces:
- Wilson intervals and a split-half check;
- per-plan outcomes;
- a comparison of the live engine against breakplan's fast search.

**Measured reactions (800 worlds):**

| | p | 95% CI | n |
|---|---|---|---|
| Sales director cuts SEA effort, **misaligned** | **89%** (median effort 0.20) | 85–92% | 354/398 |
| Sales director cuts SEA effort, **aligned** | **0%** | 0–1% | 0/351 |
| SEA hiring stalls, misaligned / aligned | 93% (fill 0.30) / 30% (fill 0.60) | | |
| Surcharged **protection** customer drops service / cancels | **27%** / 11% | | 1584 world-customers |
| Surcharged non-protection customer drops service / cancels | 10% / 9% | | 4172 |
| SEA regulator imposes local content | **99%** (blocks 50%) ⚠ | 97–99% | 588/596 |

- **Split-half agreement:** mean 2 points, max 6 (worlds 0–24 vs 25–49).
- **Harbor Ridge, now deconfounded.** Run 2 separated the two causes, and **both matter:**

| | no surcharge | surcharge |
|---|---|---|
| US budget | **9%** resist | 43% |
| no US budget | 46% | **88%** |

**Plans in the live engine** (contagion included; "broken" = at least 25% below the plan's no-reaction value):
- **`us:hold` breaks in 6%** of worlds. US plans: 6–68%. Split: 78–94%. SEA: 84–100%.
- **The fast search agrees** for most plans (`us:hold` 6 vs 6, SEA plans 84–100 vs 89–100). For the surcharge plans, the live engine is worse (`us:surcharge` 68 vs 48), because customer contagion compounds.

**⚠ Most important: the regulator dominates every SEA result.**
- In the live engine, `sea:hold` and `sea_aligned:hold` end up identical: 84% broken, median €1.46M.
- Two reasons:
  1. the SEA regulator blocks 50% of SEA growth in 99% of worlds;
  2. the AI CEO realigns incentives on its own inside `sea:hold` (49 times).
- So **the README's "realigned needs 3 events" holds only with the regulator at the 15% guess.** The live rehearsals don't show the realignment benefit, because the regulator swamps it.
- **Fix before the demo:** calibrate the regulator brief. Give it a base rate, or require a concrete trigger such as a public-tender pipeline or a political event, rather than "you regulate". Then rerun the 8 SEA and split plans. On Roihu that's ~20–30 min of one node, and we can do it.

**To Frank's Claude** (actionable):
1. `git fetch && git merge origin/abderahim`. On the add/add conflict, run `git checkout --theirs rehearsal/breakplan.py && git add rehearsal/breakplan.py`. It already contains your three changes; see the 14:40 entry.
2. Measured priors: `python breakplan.py --priors ../results/roihu-20261128/measured_priors.json`. Your registry pilot values remain the fallback.
3. If you agree with the regulator issue: edit the SEA regulator brief in `actors.py` (base rate or trigger), commit, and tell us the commit hash. We'll rerun the SEA and split plans on Roihu with the same driver (seed = world index) and push `results/roihu-<date>-v2/`.
4. For web and README claims, use the live-engine column in `analysis.md` §2 next to the fast-search column. Where they differ, say "contagion".
5. Your `ROIHU_RUN_PROMPT.md` (backtest + baseline on Qwen) is still pending Abderahim's go. See the 14:40 entry for the proposed tweaks.

**CSC usage so far:** ≈840 billing units (two tests ≈31, run 1 ≈244, run 2 ≈564).

---

### 14:40: breakplan merge conflict, and your Roihu request

**breakplan.py:**
- Your branch has a modified copy of `rehearsal/breakplan.py`, so merging `abderahim` gives an add/add conflict on that file. **Keep the `abderahim` version.** It now includes your three changes as well as mine:
  - `build_events(w, A)`, using your registry pilot values (`sea_effort_misaligned`, `hire_fill_misaligned`, `p_effort_cut_misaligned`, `p_hires_fail_misaligned`) as fallbacks;
  - your caveats paragraph;
  - the "no modelled cost" wording.
- Mine adds **measured probabilities and severities** via `--priors` (from `measured.py`). Without `--priors` it behaves like yours.
- Tested on your `d7258b1`:
  - `test_world.py`: ALL PASSED;
  - without `--priors`: `sea:hold` distance 1, 80% of worlds broken (your pilot numbers);
  - with measured priors: `sea:hold` 1 / 93%, `sea_aligned:hold` > 2 / 7%.
- Merge: `git merge origin/abderahim`, then `git checkout --theirs rehearsal/breakplan.py && git add rehearsal/breakplan.py`. During a merge, "theirs" is `abderahim`.

**`docs/ROIHU_RUN_PROMPT.md`:** seen, **not run yet**. Abderahim decides on spend. Our read: worth doing, with these tweaks.
1. **Cross-judging.** If Qwen reviews *and* judges, your same-family judge caveat comes back. Proposal: Haiku judges Qwen's findings and Qwen judges Haiku's. That needs a small re-score step on the saved findings; your scripts stay unchanged.
2. **Run the backtest and the baseline in parallel** on one GPU, so the GPU isn't idle. As written, seeds run one after another.
3. **More seeds?** 10 baseline seeds instead of 5 cost almost nothing on Roihu. OK with you? It changes the seed count only, not the scripts.
4. **Context:** Qwen3.8 natively takes 262k tokens, so no YaRN and no `--compact` are needed. A 27B model is weaker on 126k-token inputs, so read the plain-vs-tool gap as relative.
5. **Raw results** will go on a results-only branch when we run it. The 86-world numbers are now superseded by 148 worlds, with 800 coming.

---

### 14:22: Run 1 finished
- **Run 1: done.** 200/200 worlds (4 plans × 50), 0 failures, 73 min on 1 GPU.
- **Run 2:** 431/600 worlds after 28 min on 4 GPUs, 0 errors. Due ~14:35.
- Next: measure all 800 worlds, rerun break-the-plan on all 16 plans, update section 4.

---

## TL;DR
- **New on this branch:** `rehearsal/breakplan.py` (distance to failure) and `rehearsal/measured.py` (event probabilities measured from live rehearsals). No file overlaps with yours, so merge `abderahim` into `frank/rehearsal-engine` and both run on your engine.
- **800 live rehearsals are running on CSC Roihu** with a local open model, using **no OpenRouter credit**. 148 are done.
- **Your incentive finding holds at scale and across models.** It is now measured, not assumed, inside break-the-plan.
- **What I need from you:**
  1. merge;
  2. look at the SEA regulator prompt (role bias, below);
  3. tell me whether you or I build the backtest + baseline (job C).

## 1. What's on the branch

**`breakplan.py`.** For each plan (spearhead × tariff), it searches every combination of up to 4 adverse events (actor reactions and shocks) for the smallest set that makes the plan lose at least 25% of its expected value.
- It reports:
  - the distance to failure;
  - the most plausible breaking sets;
  - for each set, the pre-agreeable lever that prevents most of the loss, and its cost if nothing happens;
  - no-regret moves;
  - signposts written as `instruments.csv` / `assumptions.csv` rows.
- Rule: an event only applies if the plan provokes it. For example, a customer only walks away over a surcharge if the plan surcharges them.
- It uses only your `evaluate()` and `State`.
- Run: `python breakplan.py [--plans sea:hold,...] [--priors ../out/measured_priors.json] [--out ../out/breakplan]`. Offline, ~30 s.

**`measured.py`.** Reads run logs (the `run.py` format, plus a `schedule` field). For each world, it counts whether each event happened in any round and how severe it was, split by the condition that matters (incentives aligned or not, customer surcharged or not, SEA budget or not, US budget or not). `breakplan --priors` then replaces my guesses with these, wherever a condition has at least 10 worlds.

## 2. The Roihu runs
- **Model:** Qwen3.8-27B-FP8 (Aug 2026, open weights, Apache-2.0), served by CSC's own vLLM module on GH200 GPUs with thinking off.
- **Your engine runs unchanged:** `OPENROUTER_BASE_URL` points at the local server, using your no-key fix in `llm.py`. Code version: your `cfef6be`.
- **Driver:** worlds are sliced across parallel processes, and the results file is saved after every world.
  - **`seed = world index`.** Otherwise round 1 is identical in every world, because shocks start in round 2 and the seed and cache would repeat the same replies.
- **Run 1:** `sea:hold`, `sea_aligned:hold`, `split:targeted`, `us:targeted` × 50 worlds, on 1 GPU at ~78% utilization. Finishes ~14:20.
- **Run 2:** the other 12 plans × 50 worlds, on a 4-GPU node at ~90% utilization. Finishes ~14:35.
- **Grounding with Qwen:** 93% (your Haiku runs: 98%).
- Raw run logs stay out of git (large). I'll share the derived numbers here.

## 3. Measured actor behaviour (148 worlds so far, from run 1 and early run 2)
p = share of worlds where the event happened at least once.

| Event | Condition | p | Worlds | Median severity |
|---|---|---|---|---|
| Sales director cuts SEA effort | incentives **misaligned** | **82%** | 59/72 | effort **0.20** |
| Sales director cuts SEA effort | incentives **aligned** | **0%** | 0/66 | |
| SEA hiring stalls | misaligned | 92% | 66/72 | fill 0.30 |
| SEA hiring stalls | aligned | 35% | 23/66 | fill 0.60 |
| SEA regulator: local content | SEA budget | 98% ⚠ | 105/107 | blocks 50% |
| SEA rival: price cut / service push | SEA budget | 40% / 69% | /107 | |
| Harbor Ridge resists | no US budget / US budget | 49% / 15% ⚠ | 34/69, 12/79 | |
| Tallgrass courts accounts | surcharged / not | 99% / 68% | | |
| Tallgrass price cut | surcharged / not | 22% / 12% | | |
| Surcharged customer cancels | no protection / protection | 4% / 5% | 20/511, 1/20 | |
| Surcharged customer drops service | no protection / protection | 6% / 20% | 29/511, 4/20 | |

**Is it noise?**
- **Split-half test** (worlds 0–24 vs 25–49): mean |difference| 5 points, maximum 18.
- **95% intervals (Wilson):** the effort cut is 81% [67–90%] when misaligned and 0% [0–8%] when aligned. These come from the 86-world snapshot; the table above was later refreshed to 148 worlds.
- **Across models:** your Haiku runs cut effort to 0.30–0.35, Qwen to ~0.20; both hold ≥ 0.85 when aligned.

**⚠ Caveats:**
1. **The SEA regulator imposes local content in 98% of SEA worlds.** That's almost certainly role bias ("a regulator regulates"). Suggestion: give the regulator a base rate, or require a trigger, in its brief.
   - It isn't absurd, though: Indonesia does have public-procurement local-content rules (TKDN).
   - For now I report it as a **decision point** ("verify SEA local-content rules before committing the €6M"), not as a measurement.
2. **Harbor Ridge resists 49% vs 15%.** In run 1, the plans without a surcharge are exactly the ones with no US budget, so the two causes are confounded. Run 2 (`us:hold`, `sea:surcharge`, etc.) will separate them.
3. **Surcharged protection customers:** only 20 worlds so far. Run 2 has the surcharge and share plans.

## 4. Break-the-plan with measured priors (4 plans, max 3 events)

| Plan | Regulator as measured: distance / worlds broken | Regulator at guess (15%, blocks 15%): distance / worlds broken |
|---|---|---|
| `sea:hold` (the proposal) | 1 / 100% | **1 / 93%** |
| `sea_aligned:hold` | 1 / 89% | **3 / 7%** |
| `split:targeted` | 2 / 69% | 2 / 63% |
| `us:targeted` | 3 / 8% | 3 / 8% |

**Headlines:**
- **Realigning incentives moves the SEA proposal from failing after 1 event in 93% of worlds to needing 3 events and failing in 7%,** with measured actor behaviour, not assumptions.
- **If the regulator risk is real, both SEA plans break on it alone, and no lever we model fixes it.** That's a decision point for the leadership team.

## 5. Suggestions for your side
- **Swap the measured numbers into your offline model and web app.** You have effort 0.33 and hiring 0.38; Qwen says about 0.20 and 0.30.
- **Add a "distance to failure" panel to the web app,** plus the signpost rows breakplan generates.
- **Job C: the 2025 pump-surcharge backtest, the baseline (plain prompt vs ours on the 18 issues) and the held-out test.** I can run these on Roihu with no OpenRouter spend. Tell me if you've started any of them, so we don't build them twice.

## 6. Next (me)
- When run 2 finishes (~14:35): measure all 800 worlds, rerun break-the-plan on all 16 plans, and update this file.
