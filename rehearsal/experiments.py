"""Two small live experiments (OpenRouter). Spend is capped by llm.py's LLM_BUDGET_USD.

1. regulator: is the SEA regulator's 98% local-content rate (Qwen) a role artifact, and does a calibrated brief fix
   it without making the actor blind? 2 briefs (current / calibrated) x 2 situations (no trigger / a real trigger)
   x n samples, per model. Specificity = acts rarely without a trigger; sensitivity = still acts with one.
       python experiments.py regulator --models qwen/qwen3.8-27b anthropic/claude-haiku-5.5 --n 10
2. realign: up front vs mid-flight vs never. The same sampled worlds (same shocks, same seeds) are played three
   ways: sea:hold where the AI CEO may realign the pay plan, sea:hold where it may NOT, and sea_aligned:hold.
       python experiments.py realign --worlds 8
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
from concurrent.futures import ThreadPoolExecutor

import engine
import llm
from actors import build_actors, common_context, dumps, system_prompt
from assumptions import Assumptions
from econ import State, evaluate
from engine import SURPRISES, actor_ctx, sample_schedule
from world import World, eur

CALIBRATION = (
    " How procurement policy actually moves: Indonesia's TKDN rules already exist and are already part of Vireon's "
    "plan; your job is to decide whether anything CHANGES this round. New or tighter local-content or local-service "
    "requirements take months to years (consultation, regulation, tender guidance) and are rare in any one quarter. "
    "The default is no change (action 'none', blocked share 0). Choose 'local_content' or 'local_service' only if this "
    "round's public information contains a concrete trigger (an announced consultation, a ministerial statement, a "
    "political campaign against foreign suppliers, or foreign suppliers visibly winning a large share of recent "
    "tenders), and cite it in 'evidence'. If you act, the blocked share must reflect only the incremental effect.")
TRIGGER = ("Indonesia's Ministry of Public Works opens a public consultation on raising TKDN domestic-content thresholds "
           "for imported water-treatment pumps in utility tenders, after foreign suppliers won 6 of the last 10 large "
           "utility tenders.")
NO_THINK = {"reasoning": {"enabled": False}}


def regulator(models: list[str], n: int) -> dict:
    w, A = World.load(), Assumptions()
    reg = build_actors(w)["sea_regulator"]
    calibrated = dataclasses.replace(reg, brief=lambda w_, st_, A_: reg.brief(w_, st_, A_) + CALIBRATION)
    st = State(spearhead="sea", tariff="hold", brno_hours=w.brno_capacity()["latest_actual"],
               overtime_cost=A["overtime_cost_per_hour"])
    st.date = engine.ROUND_DATES[0]
    base = common_context(w, st, A, SURPRISES, "outside")
    out = {}
    for model in models:
        for bname, actor in (("current", reg), ("calibrated", calibrated)):
            for trig in ("no_trigger", "trigger"):
                b = dict(base)
                if trig == "trigger":
                    b["new_developments"] = list(b.get("new_developments", [])) + [TRIGGER]
                ctx = actor_ctx(actor, w, st, A, b)
                sysmsg, user = system_prompt(actor, w, st, A), "SITUATION:\n" + dumps(ctx)

                def one(seed):
                    try:
                        return llm.chat(sysmsg, user, model=model, temperature=0.8, seed=seed,
                                        extra=NO_THINK if "qwen" in model else None)
                    except llm.LLMError as e:
                        return {"error": str(e)}
                with ThreadPoolExecutor(8) as ex:
                    replies = list(ex.map(one, range(n)))
                ok = [r for r in replies if isinstance(r, dict) and "error" not in r]
                acts = [r for r in ok if str(r.get("action", "none")) not in ("none", "welcome")
                        and float(r.get("blocked_share_of_sea_growth") or 0) > 0]
                blocks = [float(r.get("blocked_share_of_sea_growth") or 0) for r in acts]
                out[f"{model} | {bname} | {trig}"] = {
                    "n": len(ok), "acted": len(acts), "rate": len(acts) / len(ok) if ok else None,
                    "mean_block_when_acting": sum(blocks) / len(blocks) if blocks else 0.0,
                    "errors": len(replies) - len(ok), "examples": [r.get("reason", "")[:160] for r in ok[:2]]}
    return out


def realign(n_worlds: int) -> dict:
    A = Assumptions()
    w = World.load()
    orig_options = engine.response_options

    def no_realign(*args, **kw):
        return [o for o in orig_options(*args, **kw) if not o["label"].startswith("Realign the 2027")]

    from breakplan import base_state
    arms = {"may_realign": ("sea", "hold", False), "never_realign": ("sea", "hold", True),
            "aligned_from_start": ("sea_aligned", "hold", False)}
    res = {}
    for arm, (s, t, forbid) in arms.items():
        engine.response_options = no_realign if forbid else orig_options
        v0 = evaluate(w, base_state(w, s, t, A), A)["value"]

        def one(i):
            st = engine.run(s, t, A, 3, sample_schedule(i), "llm", None, "llm", i, verbose=False)
            return {"world": i, "final_value": st.log[-1]["evaluation"]["value"],
                    "broken": st.log[-1]["evaluation"]["value"] < v0 - 0.25 * abs(v0),
                    "sea_effort_by_round": [rec["replies"].get("sales_director", {}).get("reply", {}).get("sea_effort")
                                            for rec in st.log],
                    "hire_fill_by_round": [rec["replies"].get("sea_team", {}).get("reply", {}).get("hire_fill_rate")
                                           for rec in st.log],
                    "ceo": [rec["response"] for rec in st.log], "log": st.log}
        try:
            with ThreadPoolExecutor(4) as ex:
                res[arm] = {"no_reaction_value": v0, "worlds": list(ex.map(one, range(n_worlds)))}
        finally:
            engine.response_options = orig_options
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("regulator")
    r.add_argument("--models", nargs="+", default=["qwen/qwen3.8-27b", "anthropic/claude-haiku-5.5"])
    r.add_argument("--n", type=int, default=10)
    g = sub.add_parser("realign")
    g.add_argument("--worlds", type=int, default=8)
    ap.add_argument("--out", default="runs")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.cmd == "regulator":
        out = regulator(a.models, a.n)
        print("| Model | Brief | Situation | Acted | Mean block when acting |\n|---|---|---|---|---|")
        for k, v in out.items():
            m, b, t = k.split(" | ")
            print(f"| {m} | {b} | {t} | **{v['acted']}/{v['n']}** | {v['mean_block_when_acting']:.0%} |"
                  + (f" ({v['errors']} errors)" if v["errors"] else ""))
    else:
        out = realign(a.worlds)
        print("| Variant | Worlds broken | Median final value | Mean SEA effort, rounds 1→3 |\n|---|---|---|---|")
        for arm, d in out.items():
            ws = d["worlds"]
            vals = sorted(x["final_value"] for x in ws)
            eff = [[float(e) if isinstance(e, (int, float)) else None for e in x["sea_effort_by_round"]] for x in ws]
            means = [sum(r[k] for r in eff if r[k] is not None) / max(1, sum(r[k] is not None for r in eff))
                     for k in range(3)]
            print(f"| {arm} | **{sum(x['broken'] for x in ws)}/{len(ws)}** | {eur(vals[len(vals) // 2])} | "
                  + " → ".join(f"{m:.2f}" for m in means) + " |")
    with open(os.path.join(a.out, f"exp-{a.cmd}.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, default=str, ensure_ascii=False)
    print("\n" + llm.spend_line())


if __name__ == "__main__":
    main()
