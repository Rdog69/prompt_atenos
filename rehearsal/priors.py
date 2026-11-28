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
}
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
