# SEA regulator: calibration test (live, OpenRouter, Sat 28 Nov)

**Problem:** across the 800 Roihu rehearsals, the SEA regulator actor imposed a local-content rule in 98% of worlds (Qwen3.8-27B). Haiku did so in 0 of 39 rounds. The brief invites action ("you respond to a foreign supplier scaling up sales: you may … tighten local-content …") and never says rule changes are rare and need a trigger.

**Fix tested:** the same brief, plus the `CALIBRATION` paragraph in `rehearsal/experiments.py`:
- the status quo is the default;
- rule changes take months to years;
- act only on a concrete trigger in this round's public information, and cite it;
- the blocked share is the incremental effect only.

**Test design:**
- 2 briefs (current / calibrated) × 2 situations (no trigger / a real trigger: a TKDN consultation after foreign suppliers won 6 of 10 tenders) × 10 samples, per model.
- Round 1, plan `sea:hold`; temperature 0.8; Qwen with reasoning off.
- Specificity = it doesn't act without a trigger. Sensitivity = it still acts with one.

| Model | Brief | No trigger: acted | Trigger: acted | Block when acting (no trigger / trigger) |
|---|---|---|---|---|
| qwen/qwen3.8-27b | current | 5/10 | 9/10 | 40% / 46% |
| qwen/qwen3.8-27b | **calibrated** | **0/10** | **10/10** | – / 20% |
| anthropic/claude-haiku-5.5 | current | 0/10 | 10/10 | – / 34% |
| anthropic/claude-haiku-5.5 | **calibrated** | **0/10** | **10/10** | – / 13% |

**Result:** the calibrated brief removes the role artifact (0/10 without a trigger on both models) and keeps sensitivity (10/10 with a trigger). The two models now agree. Blocks shrink to an incremental effect.

**Cost:** 76 calls, $0.04.

**Caveat:** the comparison of 5/10 here vs 98% on Roihu isn't like-for-like. Here it's one round with a different serving setup; on Roihu it's "any of 3 rounds".
