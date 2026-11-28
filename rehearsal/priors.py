"""Measured actor-reaction frequencies used by breakplan.py instead of guessed priors.

Source: Abdo's 800 live rehearsals on CSC Roihu (Qwen3.8-27B-FP8 served by vLLM, thinking off; this engine at
commit cfef6be; 16 plans x 50 worlds; seed = world index). Copied as data, with attribution, from
`results/roihu-20261128/measured_priors.json` and `UPDATES.md` on his branch (read-only; nothing merged).
p = share of worlds (or customer-worlds) where the reaction happened at least once in the 3 rounds.

Not taken from these runs:
- the SEA regulator: its behaviour differs by model (Haiku acted in 0 of 39 replies, Qwen in 592 of 600 worlds),
  and its effect size was chosen by the AI. It now picks only an action, and code applies the effect
  (actors._regulator_apply, registry `local_content_block`);
- effect sizes (how far effort or hiring falls): those stay with our own Haiku runs in the registry, because
  Qwen's are harsher (effort 0.20 vs 0.33, hiring 0.30 vs 0.38) and Haiku is the model the live demo uses.
"""
from __future__ import annotations

import math

SOURCE = "measured: Qwen3.8-27B, 800 live worlds on CSC Roihu (Abdo, results/roihu-20261128)"

# (event, condition) -> (hits, worlds)
COUNTS: dict[tuple[str, str], tuple[int, int]] = {
    ("sales:sea_effort_cut", "misaligned"): (356, 400),
    ("sales:sea_effort_cut", "aligned"): (0, 355),
    ("sea_team:hires_fail", "misaligned"): (373, 400),
    ("sea_team:hires_fail", "aligned"): (106, 355),
    ("cancel", "protection"): (170, 1600),
    ("cancel", "no_protection"): (377, 4200),
    ("service", "protection"): (428, 1600),
    ("service", "no_protection"): (432, 4200),
    ("tallgrass:price_cut", "surcharged"): (160, 600),
    ("tallgrass:price_cut", "no_surcharge"): (30, 200),
    ("tallgrass:service_push", "surcharged"): (587, 600),
    ("tallgrass:service_push", "no_surcharge"): (139, 200),
    ("sea_rival:price_cut", "sea_budget"): (270, 600),
    ("sea_rival:service_push", "sea_budget"): (382, 600),
    ("sales:us_effort_cut", "split"): (189, 200),  # split plans: the US half gets ~35% effort (Qwen; not checked on Haiku)
}
# Base rates when NOT surcharged (UPDATES.md table, counts not published): a surcharge multiplies cancellations ~9x
NOT_SURCHARGED = {"cancel": 0.01, "service": 0.05}

# Share of worlds broken in the LIVE engine (customers react to each other, the AI CEO responds mid-course), from
# Abdo's replay of the 800 recorded worlds with the regulator neutralised (counterfactual-no-regulator.md):
# (percent, 95% CI low, high). breakplan's own % is structural: good for WHICH combinations break a plan and which
# response counters them, not for how often (it has no mid-course CEO; mean gap ~21 points).
LIVE_BROKEN = {"us:hold": (6, 2, 16), "sea_aligned:hold": (18, 10, 31), "us:share": (30, 19, 44),
               "us:targeted": (30, 19, 44), "sea:hold": (32, 21, 46), "split:hold": (54, 40, 67),
               "sea_aligned:share": (64, 50, 76), "sea:share": (68, 54, 79), "us:surcharge": (68, 54, 79),
               "sea_aligned:targeted": (74, 60, 84), "split:share": (74, 60, 84), "split:targeted": (74, 60, 84),
               "sea:targeted": (78, 65, 87), "split:surcharge": (92, 81, 97), "sea:surcharge": (94, 84, 98),
               "sea_aligned:surcharge": (94, 84, 98)}
# Realignment timing, measured live (Abdo, abderahim: results/realign_timing.md). Haiku, plan sea:hold, the same 8
# sampled worlds and seeds per variant, $0.46. n=8 per variant: read it as direction.
# variant -> (worlds broken, worlds, median final value EUR, mean SEA effort by round 1..3)
REALIGN_TIMING = {
    "may realign mid-flight": (3, 8, 1_890_000, (0.88, 0.55, 0.89)),
    "never realigns": (5, 8, 1_160_000, (0.88, 0.37, 0.32)),
    "aligned from the start": (4, 8, 1_910_000, (0.89, 0.90, 0.89)),
}
REALIGN_TIMING_SOURCE = "measured live: Claude Haiku 5.5, 8 paired worlds per variant (Abdo, results/realign_timing.md)"


def never_realign_cost() -> float:
    """Share of median value lost when the CEO may never realign, vs may realign mid-flight (about 39%)."""
    may, never = REALIGN_TIMING["may realign mid-flight"][2], REALIGN_TIMING["never realigns"][2]
    return 1 - never / may


# Harbor Ridge, deconfounded by run 2 (UPDATES.md table; per-cell counts not published)
HARBOR_RESIST = {("us_budget", "no_surcharge"): 0.09, ("us_budget", "surcharge"): 0.43,
                 ("no_us_budget", "no_surcharge"): 0.46, ("no_us_budget", "surcharge"): 0.88}


def p(event: str, condition: str) -> float:
    hits, n = COUNTS[(event, condition)]
    return hits / n


def wilson(event: str, condition: str, z: float = 1.96) -> tuple[float, float]:
    hits, n = COUNTS[(event, condition)]
    ph = hits / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def label(event: str, *conditions: str) -> str:
    parts = []
    for c in conditions:
        hits, n = COUNTS[(event, c)]
        parts.append(f"{c.replace('_', ' ')} {hits}/{n} = {hits / n:.0%}")
    return f"{SOURCE}: " + "; ".join(parts)


# Live rerun on the CURRENT engine (Sat 28 Nov, evening): Claude Haiku 5.5 plays every actor and the CEO, 5 plans x 30
# sampled worlds, the same surprise draws for every plan, $0.97 (docs/RERUN.md). Replies are cached per identical
# situation, so the 30 worlds per plan are 15 distinct surprise combinations. plan -> (broken, worlds)
LIVE_BROKEN_HAIKU = {"sea:hold": (23, 30), "sea_aligned:hold": (24, 30), "sea_aligned:us_assembly": (19, 30),
                     "us:hold": (0, 30), "us:us_assembly": (10, 30)}
# what replicates across models: the effort cut (round 2, effort below 0.6), drafted vs realigned
HAIKU_EFFORT_CUT = {"misaligned": (30, 30), "aligned": (0, 30)}
# why the SEA plans break more often here: the AI CEO holds back EUR 1M as a US option in every SEA world
HAIKU_CEO_RESERVE = {"sea:hold": (30, 30), "sea_aligned:hold": (30, 30)}
