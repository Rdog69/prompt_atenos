"""Print the computed situation brief and the evaluation checklist.

    py -3 brief.py            # human-readable brief
    py -3 brief.py --json     # also write world_state.json (context for LLM actors)
"""
from __future__ import annotations

import json
import sys

from issues import build_issues
from world import MOVES, Reaction, World, check_instruments, eur, evaluate_move, \
    incentive_alignment, market_growth, overdue_follow_ups, rebate_exposure, schedule_brno, us_loss_reasons


def main() -> None:
    w = World.load()
    exp = w.tariff_exposure()
    cap = w.brno_capacity()

    print("== Tariff exposure (11 open US separator orders)")
    print(f"  list value {eur(exp['list_value'])}; extra duty if prices hold {eur(exp['extra_duty_if_prices_hold'])}")
    print(f"  margin {exp['margin_pct_at_5']:.1f}% at 5% duty -> {exp['margin_pct_at_15']:.1f}% at 15%")
    print(f"  {exp['protection_customers']} ask for price protection: {eur(exp['protection_list_value'])} list, "
          f"{eur(exp['extra_duty_on_protection_orders'])} extra duty, ship {exp['protection_ship_dates']}")

    print("\n== Moves, everyone accepts (upper bound)")
    for m in MOVES:
        r = evaluate_move(w, m)
        print(f"  {m:10s} margin {eur(r['equipment_margin']):>8s}  vs 5%-duty world {eur(r['vs_margin_at_5pct_duty']):>8s}  | {r['description']}")

    print("\n== Example reaction: surcharge, and the 4 protection customers cancel and drop service")
    react = {o.customer_id: Reaction("cancel", drop_service_contract=True, reason="refused surcharge")
             for o in w.orders if o.protection}
    r = evaluate_move(w, "surcharge", react)
    print(f"  margin {eur(r['equipment_margin'])}; service value lost {eur(r['service_value_at_risk_per_year'])}/yr")

    print(f"\n== Brno: latest actual {cap['latest_actual']:.0f} h/wk (week {cap['latest_actual_week']}), "
          f"plan {cap['current_plan']:.0f}, threshold {cap['threshold']:.0f}")
    for hpw in (cap["latest_actual"], 300):
        late = [s for s in schedule_brno(w.orders, hpw) if s["slip_days"] > 0]
        print(f"  at {hpw:.0f} h/wk: {len(late)} orders late" +
              ("".join(f"\n     {s['order']} {s['customer']}: due {s['due']}, done {s['finish']} (+{s['slip_days']}d)" for s in late)))

    print("\n== Instruments re-read from raw data")
    for c in check_instruments(w):
        flag = "  <-- STALE" if c.stale else ""
        print(f"  {c.instrument_id:24s} register {c.recorded_value} ({c.recorded_outcome}, {c.recorded_at}) | "
              f"raw {c.latest_value:g} ({c.latest_outcome}, {c.latest_at}){flag}")

    mg = market_growth(w)
    print("\n== Market growth")
    for k, v in mg.items():
        print(f"  {k}: €{v['market_eur_m']:.0f}M × {v['growth_pct']}% = +€{v['added_demand_eur_m']:.0f}M/yr (Vireon share {v['vireon_share_pct']}%)")
    for g in (10, 15, 25):
        rb = rebate_exposure(w, g)
        print(f"  US volume +{g}% -> Harbor Ridge rebate {eur(rb['rebate_per_year'])}/yr ({100*rb['share_of_6m_budget']:.1f}% of €6M)")
    print(f"  US loss reasons: {us_loss_reasons(w)}")

    print("\n== Incentive plan 2027 (dated December 2026 = future information)")
    for r in incentive_alignment(w):
        print(f"  [{r['pulls_toward']:13s}] {r['component']}: {r['terms']}")

    print("\n== Overdue follow-ups")
    for r in overdue_follow_ups(w):
        print(f"  {r['action']} (due {r['due_on']}, {r['status']})")

    issues = build_issues(w)
    print(f"\n== Evaluation checklist ({len(issues)} planted issues)")
    for i in issues:
        print(f"  [{i.issue_id}] {i.title}\n      evidence: {i.evidence}")

    if "--json" in sys.argv:
        state = {
            "case_date": "2026-11-23",
            "tariff_exposure": exp, "brno": cap,
            "orders": [o.__dict__ | {"ship_date": o.ship_date.isoformat()} for o in w.orders],
            "instruments": [c.__dict__ | {"stale": c.stale} for c in check_instruments(w)],
            "market_growth": mg, "incentives_2027_future_info": incentive_alignment(w),
            "overdue_follow_ups": overdue_follow_ups(w), "us_loss_reasons": us_loss_reasons(w),
        }
        with open("world_state.json", "w", encoding="utf-8") as f:
            json.dump(state, f, indent=1, default=str)
        print("\nwrote world_state.json")


if __name__ == "__main__":
    main()
