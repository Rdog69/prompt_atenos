"""One wording for where a percentage comes from, used beside every headline number on every page.

The site reports three kinds of "falls 25% short" rates. They answer different questions, so they differ:
- structural: the value model in code with no AI in the loop; reactions drawn at measured odds; nobody responds
  mid-course. Good for which combinations break a plan, and how often relative to other plans.
- live: AI actors and an AI CEO play every round; the CEO responds mid-course. Small samples.
The board report (generic config) and the stress test (Vireon's own engine) are both structural, on different random
draws, so 2% and 3% for the same plan is sampling noise, not a disagreement.
"""
from __future__ import annotations

STRUCTURAL = ("Structural model, no AI in the loop: 2,000 sampled worlds, reaction odds measured in live AI runs, "
              "share gains assumed, no mid-course response")
CONFIG = ("Structural model on the company config, no AI in the loop: 2,000 sampled worlds at the config's reaction odds")
LIVE_QWEN = "Live AI rehearsals: Qwen, 50 worlds per plan, earlier engine version"
LIVE_HAIKU = "Live AI rehearsals: Claude Haiku, 30 worlds per plan, current engine"
WHY_THEY_DIFFER = ("Why the rates differ by page: structural rates (2-3% for the US plan) have no AI and no mid-course "
                   "response, and two structural runs on different draws differ by a point or so; live rates (6% on Qwen, "
                   "1 of 30 on Haiku) come from AI actors and an AI CEO playing every round, on small samples. All agree on the "
                   "order: the US plan with prices held falls short least often.")
NOT_A_FORECAST = ("Not a forecast. The worlds use invented share-gain rates and AI-measured reaction odds; the point is "
                  "which plan holds up and what would flip it.")
