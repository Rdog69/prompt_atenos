"""CLI for the rehearsal.

    py -3 run.py --offline                                  # one rehearsal, default moves (sea | targeted)
    py -3 run.py --offline --compare                        # every spearhead x tariff move, same surprises
    py -3 run.py --spearhead us --tariff hold --live        # LLM actors (spends credit)
    py -3 run.py --judge harbor_ridge --company manual --live
    py -3 run.py --offline --set share_gain_pp_per_m_sea=0.25
    py -3 run.py --offline --schedule "2:fitter-3;3:tariff-deal"
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from collections import Counter

from assumptions import Assumptions
from econ import SPEARHEAD_MOVES, TARIFF_MOVES, required_effectiveness_ratio
from engine import grounding_report, parse_schedule, run, sample_schedule
from llm import spend_line
from world import World, eur

WORLDS = {"tariffs stay": {2: ["incentive-plan", "fitter-3"]},
          "tariff deal": {2: ["incentive-plan", "fitter-3"], 3: ["tariff-deal"]}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spearhead", choices=list(SPEARHEAD_MOVES), default="sea")
    ap.add_argument("--tariff", choices=list(TARIFF_MOVES), default="targeted")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--schedule", default=None, help='e.g. "2:incentive-plan,fitter-3;3:tariff-deal"')
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--offline", action="store_true")
    g.add_argument("--live", action="store_true")
    ap.add_argument("--judge", default=None)
    ap.add_argument("--company", choices=["auto", "manual", "llm"], default="auto",
                    help="who makes Vireon's responses: code policy, you, or the LLM CEO chair")
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--sample", type=int, default=0, help="run each move across N sampled shock worlds")
    ap.add_argument("--independent", action="store_true", help="with --sample: give every world its own seed")
    ap.add_argument("--ceo-can-switch", action="store_true", help="let the LLM CEO abandon the move under test")
    ap.add_argument("--set", nargs="*", default=[])
    a = ap.parse_args()
    if not (a.offline or a.live):
        ap.error("choose --offline (free) or --live (spends OpenRouter credit)")
    mode = "llm" if a.live else "offline"
    A = Assumptions.parse(a.set)
    sched = parse_schedule(a.schedule)
    w = World.load()

    print("Assumptions changed from default:", A.changed() or "none")
    print("What would have to be true for SEA to beat the US (share points per euro, SEA vs US): "
          + ", ".join(f"P(tariffs end)={p:.0%}: {required_effectiveness_ratio(w, A, p):.2f}x" for p in (0, 0.27, 0.5)))

    combos = [(s, t) for s in SPEARHEAD_MOVES for t in TARIFF_MOVES] if a.compare else [(a.spearhead, a.tariff)]
    # compare in BOTH worlds so no move wins just because the schedule favoured it
    if a.sample:
        worlds = {f"world {i}": sample_schedule(i) for i in range(a.sample)}
        print("Sampled shock worlds:", {k: v for k, v in list(worlds.items())[:5]}, "..." if a.sample > 5 else "")
    else:
        worlds = {"given": sched} if a.schedule or not a.compare else WORLDS
    results = []
    for wi, (wname, wsched) in enumerate(worlds.items()):
        for s, t in combos:
            for seed0 in range(a.seeds):
                # sampled worlds get their own seed, so two worlds that drew the same surprises are still independent
                # samples of the actors (one shared seed made them identical through the reply cache)
                seed = seed0 * 1000 + wi if (a.sample and a.independent) else seed0
                print(f"\n######## [{wname}] {s} | {t} | seed {seed}")
                st = run(s, t, A, a.rounds, wsched, mode, a.judge, a.company, seed, verbose=not a.compare,
                         ceo_can_switch=a.ceo_can_switch)
                results.append((wname, s, t, seed, st))

    if len(results) > 1:
        print("\n== Compare. value = equipment margin - overtime - service margin lost over horizon + 2027 spearhead margin")
        if mode == "offline":
            print("  WARNING: offline actors are rule-based and share-gain rates are labelled assumptions; this ranking "
                  "reflects those rules, not a finding. Use --live for actor behaviour, and --set to test assumptions.")
        by = {}
        for wname, s, t, seed, st in results:
            by.setdefault((s, t), {}).setdefault(wname, []).append(st.log[-1]["evaluation"]["value"])
        names = list(worlds)
        rows = sorted(by.items(), key=lambda kv: -min(sum(v) / len(v) for v in kv[1].values()))
        if len(names) <= 3:
            print("  " + " " * 24 + "".join(f"{n:>16s}" for n in names) + ("      worst case" if len(names) > 1 else ""))
            for (s, t), vals in rows:
                means = [sum(vals[n]) / len(vals[n]) for n in names]
                print(f"  {s:12s} {t:10s}  " + "".join(f"{eur(m):>16s}" for m in means)
                      + (f"{eur(min(means)):>16s}" if len(names) > 1 else ""))
        else:
            print(f"  across {len(names)} sampled shock worlds" + " " * 6 + f"{'mean':>10s}{'worst':>10s}{'best':>10s}")
            for (s, t), vals in rows:
                means = [sum(vals[n]) / len(vals[n]) for n in names]
                print(f"  {s:12s} {t:10s}{'':22s}{eur(sum(means)/len(means)):>10s}{eur(min(means)):>10s}{eur(max(means)):>10s}")
        print("\n== Failure chains (coverage, not probability)")
        chains = Counter(" -> ".join(c.split(": ", 1)[1] for r in st.log for c in r["chain"]) or "(no notable events)"
                         for *_, st in results)
        for chain, n in chains.most_common(8):
            print(f"  {n:3d} run(s): {chain}")

    if mode == "llm":
        print("\nGrounding:", grounding_report([x[-1] for x in results]))
        print(spend_line())
    os.makedirs("runs", exist_ok=True)
    path = os.path.join("runs", f"{dt.datetime.now():%Y%m%d-%H%M%S}-{mode}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump([{"world": wn, "spearhead": s, "tariff": t, "seed": seed, "log": st.log} for wn, s, t, seed, st in results],
                  f, indent=1, default=str, ensure_ascii=False)
    print(f"log: {path}")


if __name__ == "__main__":
    main()
