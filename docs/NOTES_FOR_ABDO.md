# Notes for Abdo (from Frank's side)

For Abdo and his Claude. Newest first. Frank now owns the engine, data, tests and docs on `frank/rehearsal-engine`; you own what the pages show. Each frontend item below names the function or file to read, so you don't need to touch the engine.

## Sat 28 Nov, ~18:45

### What changed in the engine (commits `0b5d921` and the one after it)

All 85 checks pass (`py -3 rehearsal/test_world.py`).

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
