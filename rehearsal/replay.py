"""Counterfactual replay of recorded live rehearsals: same AI replies, one actor changed, code recomputes the rest.

The engine never lets the AI set numbers; code turns replies into euros. So a recorded run can be replayed
deterministically: feed every actor its recorded reply (and the CEO its recorded choice), optionally override
one actor, and let the current code recompute margins, schedules and value. No LLM calls, no cost.

    python replay.py 'runs/roihu/batch-*.json' --out runs/replay-identity          # fidelity check
    python replay.py 'runs/roihu/batch-*.json' --neutralize sea_regulator --out runs/replay-noreg

Caveat: later replies were written by actors who had seen the original (un-overridden) round, so this is a
first-order counterfactual: it removes the actor's direct effect, not every downstream reaction to it.
It CANNOT test a different CEO choice: actors' recorded later replies already reflect the original choice
(tried: forbidding the CEO's realignment changed nothing). Counterfactual company responses need live runs.
"""
from __future__ import annotations

import argparse
import copy
import glob
import json
import os

import engine
from assumptions import Assumptions
from measured import load

NEUTRAL = {
    "sea_regulator": {"action": "none", "blocked_share_of_sea_growth": 0.0,
                      "reason": "counterfactual replay: regulator neutralised", "evidence": ""},
    "harbor_ridge": {"stance": "support", "demand": {"type": "none"},
                     "message_to_vireon": "", "reason": "counterfactual replay: distributor neutralised"},
    "tallgrass": {"action": "hold", "customer_ids": [], "reason": "counterfactual replay: rival neutralised"},
    "sea_rival": {"action": "hold", "reason": "counterfactual replay: rival neutralised"},
}

_STATE = {"log": None, "neutralize": set(), "fallbacks": 0}
_orig_ask = engine.ask_phase


def _replay_ask(actors, w, st, A, bases, mode, judge, seed):
    rec = _STATE["log"][st.round] if st.round < len(_STATE["log"]) else {"replies": {}}
    out, missing = {}, []
    for a in actors:
        if a.actor_id in _STATE["neutralize"]:
            out[a.actor_id] = {"reply": copy.deepcopy(NEUTRAL[a.actor_id]), "source": "replay-neutralised", "grounding": None}
        elif a.actor_id in rec["replies"]:
            out[a.actor_id] = {"reply": copy.deepcopy(rec["replies"][a.actor_id]["reply"]), "source": "replay",
                               "grounding": rec["replies"][a.actor_id].get("grounding")}
        else:
            missing.append(a)
    if missing:  # actor not in the log (shouldn't happen): use its rule-based policy, and count it
        _STATE["fallbacks"] += len(missing)
        out |= _orig_ask(missing, w, st, A, bases, "offline", judge, seed)
    return out


def _replay_ceo(options, st, rec, seed, can_switch=False):
    log = _STATE["log"]
    want = log[st.round]["response"] if st.round < len(log) else None
    for o in options:
        if o["label"] == want:
            return o, None
    _STATE["fallbacks"] += 1  # recorded choice no longer offered (state changed): least-disruptive auto policy
    return engine.choose(options, "auto"), None


def replay(rows: list[dict], neutralize: set[str], A: Assumptions) -> tuple[list[dict], int]:
    engine.ask_phase, engine.ceo_choose = _replay_ask, _replay_ceo
    _STATE["neutralize"], _STATE["fallbacks"] = neutralize, 0
    out = []
    try:
        for r in rows:
            _STATE["log"] = r["log"]
            sched = {int(k): v for k, v in (r.get("schedule") or {}).items()}
            st = engine.run(r["spearhead"], r["tariff"], A, len(r["log"]), sched, "llm", None, "llm",
                            int(r.get("seed", 0)), verbose=False)
            out.append({**{k: r[k] for k in ("world", "spearhead", "tariff", "seed") if k in r},
                        "schedule": r.get("schedule"), "log": st.log,
                        "original_final_value": r["log"][-1]["evaluation"]["value"]})
    finally:
        engine.ask_phase, engine.ceo_choose = _orig_ask, engine.__dict__.get("_orig_ceo", engine.ceo_choose)
    return out, _STATE["fallbacks"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--neutralize", nargs="*", default=[], choices=sorted(NEUTRAL))
    ap.add_argument("--out", required=True, help="directory for replayed logs (same format as run logs)")
    a = ap.parse_args()
    rows = load([p for f in a.files for p in glob.glob(f)])
    res, fb = replay(rows, set(a.neutralize), Assumptions())
    os.makedirs(a.out, exist_ok=True)
    by = {}
    for r in res:
        by.setdefault((r["spearhead"], r["tariff"]), []).append(r)
    for (s, t), rs in by.items():
        with open(os.path.join(a.out, f"replay-{s}-{t}.json"), "w", encoding="utf-8") as f:
            json.dump(rs, f, default=str, ensure_ascii=False)
    same = sum(1 for r in res if abs(r["log"][-1]["evaluation"]["value"] - r["original_final_value"]) < 1.0)
    print(f"replayed {len(res)} worlds, neutralised {sorted(a.neutralize) or 'nothing'}; "
          f"final value identical to the recording in {same}/{len(res)}; fallbacks {fb}")


if __name__ == "__main__":
    engine._orig_ceo = engine.ceo_choose
    main()
