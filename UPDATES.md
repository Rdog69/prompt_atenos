# Updates from Abderahim (branch `abderahim`)

For Frank. Newest first. Last updated **Sat 28 Nov, ~14:40**.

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
