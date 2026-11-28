"""Run the generic rehearsal maths on any company config: no company-specific code.

    py -3 rehearsal/company.py rehearsal/companies/vireon.json
    py -3 rehearsal/company.py path/to/other_company.json [--loss 0.25]

For each plan: its value if nobody reacts, how many things must go wrong before it breaks, which ones, and the share of
sampled worlds in which it breaks under the config's probabilities. Then 'what would have to be true' between the two
largest markets. The config format is parametric.Spec (see companies/vireon.json, or docs/astra/economics_example.json
for a small one).
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import parametric as P  # noqa: E402


def fmt(x: float, cur: str) -> str:
    sym = {"EUR": "€", "USD": "$", "GBP": "£"}.get(cur, cur + " ")
    return f"{sym}{x / 1e6:.2f}M" if abs(x) >= 1e6 else f"{sym}{x / 1e3:.0f}k"


def report(spec: P.Spec, loss: float = 0.25) -> str:
    lines = [f"# {spec.company}", "", f"A plan breaks when it loses {loss:.0%} of its value if nobody reacts. Not a forecast:",
             "it shows what breaks each plan and how easily.", "",
             "| Plan | Value if nobody reacts | Things that must go wrong | Breaks in sampled worlds | Easiest way it breaks |",
             "|---|---|---|---|---|"]
    plans = list(spec.plans) or list(spec.budget_options)
    rows = []
    for plan in plans:
        r = P.distance_to_failure(spec, plan, loss=loss)
        top = r["top_sets"][0] if r["top_sets"] else None
        rows.append((r, plan, top))
    for r, plan, top in sorted(rows, key=lambda x: (-(x[0]["distance_to_failure"] or 99), x[0]["share_of_sampled_worlds_broken"])):
        label = spec.plans.get(plan, {}).get("label", plan)
        weak = (" + ".join(top["labels"]) + f" (-{fmt(top['drop'], spec.currency)})") if top else "nothing within 3 events"
        d = r["distance_to_failure"]
        lines.append(f"| {label} | {fmt(r['value'], spec.currency)} | {d if d is not None else '> 3'} | "
                     f"{r['share_of_sampled_worlds_broken']:.0%} | {weak} |")
    big = sorted(spec.markets.values(), key=lambda m: -m.size_m)[:2]
    if len(big) == 2:
        a, b = big[1], big[0]
        lines += ["", f"What would have to be true: each 1M spent in {a.name} must win at least "
                      f"{P.required_effectiveness_ratio(spec, a.name, b.name):.2f}x the share points a 1M wins in {b.name} "
                      f"to earn as much margin (before anyone reacts)."]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--loss", type=float, default=0.25)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    print(report(P.Spec.load(a.config), a.loss))


if __name__ == "__main__":
    main()
