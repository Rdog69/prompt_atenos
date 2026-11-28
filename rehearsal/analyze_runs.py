"""Analyse a batch of live rehearsals (run.py / batch.py logs): how stable, and what happened per plan.

    python analyze_runs.py 'runs/roihu/batch-*.json' --out ../out/analysis [--loss 0.25]

Writes analysis.md + analysis.json + measured_priors.json (for breakplan --priors):
  1. Event frequencies per condition with 95% Wilson intervals and a split-half check (worlds 0-24 vs 25-49).
  2. Per plan: final value (mean, p10/p50/p90) vs the plan's no-reaction value, share of live worlds where the plan
     lost >= --loss of that value ("broken in the live engine", contagion included), lost accounts, the CEO's
     responses, the most common failure chains, grounding.
  3. Cross-check: breakplan's independent-events estimate of "worlds broken" (with the measured priors) vs the
     live engine's actual share. Agreement = the fast search is a fair proxy; disagreement = contagion matters.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import statistics as stats
from collections import Counter, defaultdict

from assumptions import Assumptions
from econ import evaluate
from measured import load, measure
from world import World, eur


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def pct(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    if not xs:
        return float("nan")
    i = (len(xs) - 1) * q
    lo, hi = math.floor(i), math.ceil(i)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def world_index(r: dict) -> int:
    return int(str(r.get("world", "world 0")).split()[-1])


def norm_chain(c: str) -> str:
    c = c.split(": ", 1)[1] if re.match(r"R\d+: ", c) else c
    return re.sub(r"\d+(\.\d+)?", "#", c)  # group "effort to 10%" with "effort to 30%"


def event_stats(rows: list[dict], protection: set[str]) -> list[dict]:
    a = measure([r for r in rows if world_index(r) < 25], protection)
    b = measure([r for r in rows if world_index(r) >= 25], protection)
    allm = measure(rows, protection)
    out = []
    for eid, conds in allm.items():
        for cond, v in conds.items():
            lo, hi = wilson(v["hits"], v["worlds"])
            pa = a.get(eid, {}).get(cond, {}).get("p")
            pb = b.get(eid, {}).get(cond, {}).get("p")
            out.append({"event": eid, "condition": cond, "p": v["p"], "hits": v["hits"], "worlds": v["worlds"],
                        "ci95": [lo, hi], "half_a": pa, "half_b": pb,
                        "half_diff": abs(pa - pb) if pa is not None and pb is not None else None,
                        "severity_median": v["severity_median"]})
    return out


def plan_stats(rows: list[dict], w: World, A: Assumptions, loss: float) -> list[dict]:
    from breakplan import base_state  # the same no-reaction plan state breakplan uses
    by = defaultdict(list)
    for r in rows:
        by[(r["spearhead"], r["tariff"])].append(r)
    out = []
    for (s, t), rs in sorted(by.items()):
        v0 = evaluate(w, base_state(w, s, t, A), A)["value"]
        finals = [r["log"][-1]["evaluation"]["value"] for r in rs]
        broken = sum(1 for v in finals if v < v0 - loss * abs(v0))
        lost = [len(r["log"][-1]["evaluation"]["lost_accounts"]) for r in rs]
        responses = Counter(rec["response"] for r in rs for rec in r["log"] if rec["response"] != "Continue as planned")
        # chains are nearly unique per world, so report how often each event appears (share of worlds)
        chains = Counter(e for r in rs for e in {norm_chain(c) for rec in r["log"] for c in rec["chain"]
                                                 if not c.split(": ", 1)[-1].startswith(("Vireon:", "surprise:"))})
        g = [rep["grounding"] for r in rs for rec in r["log"] for rep in rec["replies"].values()
             if isinstance(rep, dict) and rep.get("grounding")]
        claimed = sum(x.get("claimed", 0) for x in g)
        grounded = sum(x.get("grounded", 0) for x in g)
        lo, hi = wilson(broken, len(rs))
        out.append({"plan": f"{s}:{t}", "worlds": len(rs), "no_reaction_value": v0,
                    "final_mean": stats.mean(finals), "p10": pct(finals, .1), "p50": pct(finals, .5),
                    "p90": pct(finals, .9), "live_broken": broken / len(rs), "live_broken_ci95": [lo, hi],
                    "lost_accounts_mean": stats.mean(lost), "ceo_responses": responses.most_common(4),
                    "top_events": [(e, k / len(rs)) for e, k in chains.most_common(5)],
                    "grounding": grounded / claimed if claimed else None})
    return out


def breakplan_estimates(plans: list[str], priors: dict, loss: float, max_k: int) -> dict[str, dict]:
    import breakplan as bp
    bp.MEAS.clear()
    bp.MEAS.update(priors["events"])
    A = Assumptions()
    w = World.load()
    ev = bp.build_events(w, A)
    out = {}
    for p in plans:
        s, t = p.split(":")
        r = bp.analyse_plan(w, A, ev, s, t, loss, max_k, 1)
        out[p] = {"distance": r["distance_to_failure"], "sampled_broken": r["share_of_sampled_worlds_broken"]}
    return out


def report(ev: list[dict], plans: list[dict], bp_est: dict, n: int, loss: float) -> str:
    L = [f"# Live rehearsal analysis ({n} worlds)", "",
         "## 1. How often each reaction happened", "",
         "p = share of worlds where it happened at least once; 95% Wilson interval; split-half = worlds 0-24 vs 25-49.", "",
         "| Event | Condition | p | 95% CI | n | Half A | Half B | Median severity |", "|---|---|---|---|---|---|---|---|"]
    for e in ev:
        f = lambda x: "" if x is None else f"{x:.0%}"
        sv = "" if e["severity_median"] is None else f"{e['severity_median']:.2f}"
        L.append(f"| `{e['event']}` | {e['condition']} | **{e['p']:.0%}** | {e['ci95'][0]:.0%}–{e['ci95'][1]:.0%} | "
                 f"{e['hits']}/{e['worlds']} | {f(e['half_a'])} | {f(e['half_b'])} | {sv} |")
    diffs = [e["half_diff"] for e in ev if e["half_diff"] is not None]
    if diffs:
        L += ["", f"Split-half agreement: mean |A−B| = {stats.mean(diffs):.0%}, max = {max(diffs):.0%} "
                  f"over {len(diffs)} event/condition pairs."]
    L += ["", f"## 2. What happened to each plan (live engine, contagion included)", "",
          f"'Broken' = final value at least {loss:.0%} below the plan's no-reaction value. "
          "'Fast search' = breakplan's independent-events estimate with the measured priors.", "",
          "| Plan | Worlds | No-reaction value | Final p10 / p50 / p90 | Broken (live) | 95% CI | Fast search | Distance | Lost accounts | Grounding |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for p in sorted(plans, key=lambda x: x["live_broken"]):
        b = bp_est.get(p["plan"], {})
        sb = "" if not b else f"{b['sampled_broken']:.0%}"
        dist = "" if not b else (b["distance"] if b["distance"] is not None else "> k")
        g = "" if p["grounding"] is None else f"{p['grounding']:.0%}"
        L.append(f"| `{p['plan']}` | {p['worlds']} | {eur(p['no_reaction_value'])} | {eur(p['p10'])} / {eur(p['p50'])} / "
                 f"{eur(p['p90'])} | **{p['live_broken']:.0%}** | {p['live_broken_ci95'][0]:.0%}–{p['live_broken_ci95'][1]:.0%} | "
                 f"{sb} | {dist} | {p['lost_accounts_mean']:.1f} | {g} |")
    L += ["", "## 3. Most common events and CEO responses per plan", ""]
    for p in plans:
        L.append(f"**`{p['plan']}`**: CEO responses: " + (", ".join(f"{k} ({v})" for k, v in p["ceo_responses"]) or "none"))
        for e, share in p["top_events"]:
            L.append(f"- {share:.0%} of worlds: {e}")
        L.append("")
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default="../out/analysis")
    ap.add_argument("--loss", type=float, default=0.25)
    ap.add_argument("--max-k", type=int, default=3)
    ap.add_argument("--no-breakplan", action="store_true", help="skip the fast-search cross-check (faster)")
    a = ap.parse_args()
    rows = load([p for f in a.files for p in glob.glob(f)])
    w, A = World.load(), Assumptions()
    protection = {o.customer_id for o in w.orders if o.protection}
    ev = event_stats(rows, protection)
    plans = plan_stats(rows, w, A, a.loss)
    os.makedirs(a.out, exist_ok=True)
    priors = {"source": "live LLM rehearsals", "runs": len(rows), "events": measure(rows, protection)}
    with open(os.path.join(a.out, "measured_priors.json"), "w", encoding="utf-8") as f:
        json.dump(priors, f, indent=1)
    bp_est = {} if a.no_breakplan else breakplan_estimates([p["plan"] for p in plans], priors, a.loss, a.max_k)
    md = report(ev, plans, bp_est, len(rows), a.loss)
    with open(os.path.join(a.out, "analysis.md"), "w", encoding="utf-8") as f:
        f.write(md)
    with open(os.path.join(a.out, "analysis.json"), "w", encoding="utf-8") as f:
        json.dump({"worlds": len(rows), "events": ev, "plans": plans, "breakplan": bp_est}, f, indent=1, default=str)
    print(md)
    print(f"wrote {a.out}/analysis.md, analysis.json, measured_priors.json")


if __name__ == "__main__":
    main()
