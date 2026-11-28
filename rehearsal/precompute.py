"""Precompute the slow Step 6 results so a cold start doesn't spend ~6 s (14 s on Vercel) on the first page view.

    py -3 rehearsal/precompute.py          # rewrites rehearsal/demo/precomputed.json

Holds the distance-to-failure rows for the Step 6 options (breakplan.analyse_plan) and the strongest version of
each plan (breakplan.harden, ported from Abdo). test_world.py recomputes the options rows and fails if this file
is stale, so rerun this script after changing the model, the assumptions or the data.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import breakplan as bp  # noqa: E402
from assumptions import Assumptions  # noqa: E402
from world import World  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "demo", "precomputed.json")
LOSS, MAX_K, TOP = 0.25, 4, 3

# the options on the Step 6 page (label shown on the page)
OPTIONS = [("sea", "hold", "Proposal as drafted: €6M SEA + hold US prices"),
           ("sea_aligned", "hold", "€6M SEA, pay plan realigned + hold US prices"),
           ("sea_aligned", "targeted", "€6M SEA, pay plan realigned + targeted surcharge (honour the 4 protection requests)"),
           ("split", "targeted", "€3M SEA / €3M US + targeted surcharge"),
           ("sea_aligned", "us_assembly", "€6M SEA, pay plan realigned + bring US final assembly forward"),
           ("us", "hold", "€6M US + hold US prices"),
           ("us", "us_assembly", "€6M US + bring US final assembly forward"),
           ("us", "targeted", "€6M US + targeted surcharge")]


def options_rows(w: World) -> list[dict]:
    A = Assumptions()
    ev = bp.build_events(w, A)
    rows = [dict(label=lab, **bp.analyse_plan(w, A, ev, s, t, LOSS, MAX_K, TOP)) for s, t, lab in OPTIONS]
    return json.loads(json.dumps(rows, default=str))  # the same shape the page reads back from the file


def strengthened(w: World) -> list[dict]:
    A = Assumptions()
    ev = bp.build_events(w, A)
    plans = list(dict.fromkeys((s, t) for s, t, _ in OPTIONS))
    return json.loads(json.dumps([bp.harden(w, A, ev, s, t, LOSS, MAX_K) for s, t in plans], default=str))


def load() -> dict | None:
    if not os.path.exists(PATH):
        return None
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    w = World.load()
    out = {"loss": LOSS, "max_k": MAX_K, "options": options_rows(w), "strengthened": strengthened(w)}
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"wrote {PATH}: {len(out['options'])} options, {len(out['strengthened'])} strengthened plans")


if __name__ == "__main__":
    main()
