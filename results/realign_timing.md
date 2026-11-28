# Realignment timing: may realign vs never vs aligned from the start (live, Haiku, Sat 28 Nov)

**Question:** the replay can't test a different CEO choice, so we ran it live. Plan `sea:hold`, played three ways on **the same 8 sampled worlds** (same shocks, same seeds):
- the AI CEO **may** realign the 2027 pay plan mid-flight;
- the CEO may **never** realign (the option is removed);
- the pay plan is realigned **from the start** (`sea_aligned:hold`).

| Variant | Worlds broken (≥25% below promise) | Median final value | Mean SEA effort, rounds 1 → 3 |
|---|---|---|---|
| may realign (mid-flight) | 3/8 | €1.89M | 0.88 → 0.55 → 0.89 |
| **never realigns** | **5/8** | **€1.16M** | 0.88 → 0.37 → 0.32 |
| aligned from the start | 4/8 | €1.91M | 0.89 → 0.90 → 0.89 |

**Reading:**
- **Not realigning is what breaks the plan:** SEA effort collapses to 0.32 and the median outcome falls by about **39%** (€1.9M → €1.16M).
- **Up front vs mid-flight:** about the same final value here (and 3/8 vs 4/8 is noise at n=8). The value model scores the **final** state only, so it doesn't count the effort lost before a mid-flight fix (0.55 in round 2). Realigning up front avoids that dip at no modelled cost.
- **Agrees with the 800-world Qwen data:** there, worlds where the AI CEO realigned late (round 3) or never were broken 75–100% of the time.

**Cost:** 631 calls, $0.46. The cached calls are the variants' shared round-1 prompts (paired design). n=8 per variant: read it as direction.
