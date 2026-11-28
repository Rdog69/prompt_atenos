"""Pre-recorded branches for the game: the player makes the round-2 call, and every line is still a real AI reply.

For each of the 20 moves (4 budgets x 5 tariff responses; the game shows the first 16) in the "tariffs stay" world:
- rounds 1 and 2 are played once with live AI actors; the AI CEO picks round 1's response, and we also record which
  round-2 response it would pick;
- at the end of round 2 (the pay plan has just been announced), every response the engine offers is taken in turn
  (`play_round(..., forced=label)`), and round 3 is played live from there.
Rounds 1-2 replay from the LLM cache (same prompt and seed), so only each branch's round 3 costs credit.
Code computes every number, as everywhere else. Output: demo/branches/<budget>_<tariff>.json, served at /api/branches.

    py -3 rehearsal/branches.py --offline                 # dry run with the rule-based actors (free)
    py -3 rehearsal/branches.py --live [--moves us:hold,sea:hold]   # SPENDS CREDIT (cap: LLM_BUDGET_USD)
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import llm  # noqa: E402
from actors import build_actors  # noqa: E402
from assumptions import Assumptions  # noqa: E402
from econ import SPEARHEAD_MOVES, TARIFF_MOVES, State, evaluate  # noqa: E402
from engine import play_round  # noqa: E402
from world import World  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "demo", "branches")
BUDGETS = ("us", "sea", "sea_aligned", "split")
TARIFFS = ("hold", "share", "targeted", "surcharge", "us_assembly")
MOVES = [f"{b}:{t}" for b in BUDGETS for t in TARIFFS]
WORLD = {2: ["incentive-plan", "fitter-3"]}   # "tariffs stay": the pay plan lands and a third fitter leaves in round 2
LOSS = 0.25
SEED = 0


def _slim(rec: dict) -> dict:
    """What the game shows from a round: who said what, what changed, the options and the numbers."""
    return {"round": rec["round"], "date": rec["date"], "revealed": rec["revealed"],
            "replies": {k: {"reply": v.get("reply"), "source": v.get("source"),
                            "numbers_grounded": [(v.get("grounding") or {}).get("grounded"), (v.get("grounding") or {}).get("claimed")]
                            if v.get("grounding") else None}
                        for k, v in rec["replies"].items()},
            "chain": rec["chain"], "options": rec.get("options", []), "response": rec.get("response"),
            "value": rec["evaluation"]["value"], "late": rec["evaluation"]["late"],
            "broken_promises": rec["evaluation"]["broken_promises"], "lost_accounts": rec["evaluation"]["lost_accounts"],
            "summary": rec.get("summary"), "public_summary": rec.get("public_summary")}


def record(move: str, mode: str) -> dict:
    sp, tr = move.split(":")
    w, A = World.load(), Assumptions()
    actors = build_actors(w)
    st = State(spearhead=sp, tariff=tr, brno_hours=w.brno_capacity()["latest_actual"],
               overtime_cost=A["overtime_cost_per_hour"], incentives_aligned=(sp == "sea_aligned"))
    v0 = evaluate(w, copy.deepcopy(st), A)["value"]
    r1 = play_round(w, st, A, actors, mode, None, "llm", SEED, WORLD.get(1, []))
    after1 = copy.deepcopy(st)
    s2 = copy.deepcopy(after1)
    r2 = play_round(w, s2, A, actors, mode, None, "llm", SEED, WORLD.get(2, []))
    branches = []
    for opt in r2["options"]:
        s = copy.deepcopy(after1)
        b2 = play_round(w, s, A, actors, mode, None, "llm", SEED, WORLD.get(2, []), forced=opt["label"])
        b3 = play_round(w, s, A, actors, mode, None, "llm", SEED, WORLD.get(3, []))
        branches.append({"choice": opt["label"], "preview": opt["preview"], "ai_ceo_choice": opt["label"] == r2["response"],
                         "value_after_choice": b2["evaluation"]["value"],
                         "round3": _slim(b3), "final_value": b3["evaluation"]["value"],
                         "falls_short": b3["evaluation"]["value"] < (1 - LOSS) * v0})
    return {"move": move, "budget": SPEARHEAD_MOVES[sp], "tariff": TARIFF_MOVES[tr], "world": "tariffs stay",
            "mode": mode, "model": llm.ACTOR_MODEL if mode != "offline" else "rule-based", "seed": SEED,
            "value_if_nobody_reacts": v0, "floor": (1 - LOSS) * v0,
            "round1": _slim(r1), "round2": _slim(r2), "ai_ceo_round2_choice": r2["response"], "branches": branches}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--live", action="store_true")
    g.add_argument("--offline", action="store_true")
    ap.add_argument("--moves", default=",".join(MOVES))
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    mode = "live" if a.live else "offline"
    os.makedirs(a.out, exist_ok=True)
    for move in a.moves.split(","):
        t = time.time()
        res = record(move, mode)
        path = os.path.join(a.out, move.replace(":", "_") + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, default=str)
        print(f"{move}: {len(res['branches'])} choices, AI CEO picks '{res['ai_ceo_round2_choice']}', "
              f"{time.time() - t:.0f}s, {llm.spend_line() if mode == 'live' else 'offline'}", flush=True)


if __name__ == "__main__":
    main()
