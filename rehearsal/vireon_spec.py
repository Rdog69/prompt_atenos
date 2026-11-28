"""Vireon written as a config of the generic value model (parametric.py).

    py -3 rehearsal/vireon_spec.py        # writes rehearsal/companies/vireon.json

Two things live here:
- build_spec(): Vireon's markets, budget options, 20 plans, order book, service contracts and events, as plain data
  with the same parameters econ.py uses. Saved as companies/vireon.json, it runs through parametric.py with no Vireon code.
- scenario_from_state(): maps any engine State onto the generic blocks. test_world.py checks that the generic value
  equals econ.evaluate() to the euro across every plan and event, so the generic model is Vireon's model, not an
  approximation of it.

Company-specific drivers stay in Vireon's adapter: which orders a US cell can take, Brno's schedule, the duty on each
order's ship date. They feed the generic blocks as numbers.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import parametric as P  # noqa: E402
from assumptions import Assumptions  # noqa: E402
from econ import (ALLOC, SPEARHEAD_MOVES, TARIFF_MOVES, State, duty_rate, ship_finish, surcharge_for,  # noqa: E402
                  us_extra_cost, us_movable)
from world import World, market_growth, rebate_exposure  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "companies", "vireon.json")
SEA, US = "Southeast Asia", "United States"
SHORT_SP = {"sea": "€6M SEA as drafted", "sea_aligned": "€6M SEA, pay plan realigned", "us": "€6M US",
            "split": "€3M SEA / €3M US"}
SHORT_TR = {"hold": "hold US prices", "surcharge": "surcharge everyone", "targeted": "targeted surcharge",
            "share": "split the duty 50/50", "us_assembly": "US final assembly"}


def _rival(A: Assumptions, move: str) -> float:
    return {"hold": 1.0, "price_cut": A["rival_price_cut_factor"], "service_push": A["rival_service_push_factor"]}.get(move, 1.0)


def scenario_from_state(w: World, st: State, A: Assumptions, spec: P.Spec) -> P.Scenario:
    """The generic scenario for an engine State: same numbers, generic shape."""
    ended = st.tariffs_ended()
    sea_m, us_m = ALLOC[st.spearhead]
    budget = {SEA: max(0.0, sea_m - st.reserve_m), US: us_m + (st.reserve_m if ended else 0.0)}
    drain = rebate_exposure(w, A["us_volume_rebound_pct"])["rebate_per_year"] / 1e6 if ended else 0.0
    hire = max(0.0, st.hire_fill - (A["poached_hire_loss"] if "sea-hire-poached" in st.revealed else 0.0))
    lost = len(st.cancelled | st.service_dropped)
    harbor_against = st.harbor_stance == "resist" or "harbor-rival-line" in st.revealed
    relationship = max(0.0, 1 - A["us_relationship_loss_per_lost_account"] * lost
                       - (A["harbor_resist_penalty"] if harbor_against else 0.0))
    factors = {SEA: {**P.FACTORS, "effort": st.sea_effort, "hire_fill": hire, "rival": _rival(A, st.sea_rival),
                     "block": st.sea_local_content_block},
               US: {**P.FACTORS, "effort": st.us_effort, "rival": _rival(A, st.us_rival), "relationship": relationship,
                    "gain_multiplier": A["us_gain_multiplier_no_tariff"] if ended else 1.0}}
    finish = ship_finish(w, st, A)
    moved = us_movable(w, st, A)
    orders = {}
    for o in w.orders:
        duty = duty_rate(o, st, A, finish)
        if o.order_id in moved:  # assembled in the US: duty only on the imported share, extra US cost
            orders[o.order_id] = {"levy_rate": duty, "levy_base": (1 - A["us_value_add_share"]) * o.list_value,
                                  "passthrough": 0.0, "extra_cost": us_extra_cost(o, A)}
        else:
            paid = surcharge_for(o, st, A, finish) * st.shares.get(o.customer_id, 1.0)
            orders[o.order_id] = {"levy_rate": duty, "levy_base": o.list_value,
                                  "passthrough": paid * (1 - A["surcharge_commission"]), "extra_cost": 0.0}
    one_off = {"overtime": st.overtime_hours * st.overtime_cost * 17.6}
    if st.tariff == "us_assembly":
        one_off["us_cell_setup"] = A["us_assembly_setup_eur"]
    return P.Scenario(option=f"{st.spearhead}:{st.tariff}", budget_m=budget, budget_drain_m=drain, factors=factors,
                      margin_override={US: A["us_gross_margin_no_tariff"] if ended else A["us_gross_margin_tariff"]},
                      orders=orders, cancelled={o.order_id for o in w.orders if o.customer_id in st.cancelled},
                      lost_contracts={o.customer_id for o in w.orders if o.customer_id in st.service_dropped},
                      one_off_costs=one_off)


def build_spec(w: World, A: Assumptions | None = None) -> P.Spec:
    A = A or Assumptions()
    mg = market_growth(w)
    markets = {SEA: P.Market(SEA, mg[SEA]["market_eur_m"], mg[SEA]["growth_pct"], A["sea_gross_margin"],
                             A["share_gain_pp_per_m_sea"], A["sea_team_share_of_budget"]),
               US: P.Market(US, mg[US]["market_eur_m"], mg[US]["growth_pct"], A["us_gross_margin_tariff"],
                            A["share_gain_pp_per_m_us"], 0.0)}
    orders = {o.order_id: {"customer": o.customer, "net_revenue": o.net_revenue, "cost": o.cogs,
                           "list_value": o.list_value, "levy_rate": 0.15} for o in w.orders}
    contracts = {o.customer_id: {"customer": o.customer, "value_per_year": o.service_contract_value,
                                 "margin": A["us_service_margin"]} for o in w.orders if o.service_contract_value}
    spec = P.Spec(company="Vireon (fictional; Atenos challenge case)", currency="EUR", markets=markets,
                  budget_options={k: {SEA: v[0], US: v[1]} for k, v in ALLOC.items()}, orders=orders,
                  contracts=contracts, horizon_years=A["horizon_years"],
                  source="Generated by rehearsal/vireon_spec.py from the case data and assumptions.py")
    for sp in SPEARHEAD_MOVES:
        for tr in TARIFF_MOVES:
            st = State(spearhead=sp, tariff=tr, brno_hours=w.brno_capacity()["latest_actual"],
                       overtime_cost=A["overtime_cost_per_hour"], incentives_aligned=(sp == "sea_aligned"))
            sc = scenario_from_state(w, st, A, spec)
            spec.plans[f"{sp}:{tr}"] = {"label": f"{SHORT_SP[sp]} + {SHORT_TR[tr]}", "description":
                                        f"{SPEARHEAD_MOVES[sp]} {TARIFF_MOVES[tr]}", "budget": sp,
                                        "order_terms": sc.orders, "one_off_costs": sc.one_off_costs}
    spec.events = vireon_events(w, A, {k: v["order_terms"] for k, v in spec.plans.items()})
    return spec


def vireon_events(w: World, A: Assumptions, plan_terms: dict) -> dict:
    """The reactions and surprises that are pure parameter changes, with the same priors breakplan uses.
    (Brno's capacity and the tariff deal depend on dates and schedules, so they stay in breakplan.py.)"""
    import priors as PR
    sea_budgets = ["sea", "sea_aligned", "split"]
    ev = {
        "sales:sea_effort_cut": {"label": "Sales director quietly prioritises US bookings", "actor": "Sales director",
                                 "p": PR.p("sales:sea_effort_cut", "misaligned"), "applies_to": {"budgets": ["sea", "split"]},
                                 "effects": [{"type": "factor", "market": SEA, "factor": "effort",
                                              "value": A["sea_effort_misaligned"]}]},
        "sales:us_effort_cut": {"label": "Split budget half-executed: the US half gets little effort",
                                "actor": "Sales director", "p": PR.p("sales:us_effort_cut", "split"),
                                "applies_to": {"budgets": ["split"]},
                                "effects": [{"type": "factor", "market": US, "factor": "effort",
                                             "value": A["us_effort_split_cut"]}]},
        "sea_team:hires_fail": {"label": "SEA hiring stalls", "actor": "SEA sales team",
                                "p": PR.p("sea_team:hires_fail", "misaligned"), "applies_to": {"budgets": sea_budgets},
                                "p_by_budget": {"sea_aligned": PR.p("sea_team:hires_fail", "aligned")},
                                "effects": [{"type": "factor", "market": SEA, "factor": "hire_fill",
                                             "value": A["hire_fill_misaligned"],
                                             "value_by_budget": {"sea_aligned": A["hire_fill_aligned_stall"]}}]},
        "sea_rival:price_cut": {"label": "SEA regional rival starts a price war", "actor": "SEA regional rival",
                                "p": PR.p("sea_rival:price_cut", "sea_budget"), "applies_to": {"budgets": sea_budgets},
                                "effects": [{"type": "factor", "market": SEA, "factor": "rival",
                                             "value": A["rival_price_cut_factor"]}]},
        "sea_rival:service_push": {"label": "SEA rival expands service", "actor": "SEA regional rival",
                                   "p": PR.p("sea_rival:service_push", "sea_budget"), "applies_to": {"budgets": sea_budgets},
                                   "effects": [{"type": "factor", "market": SEA, "factor": "rival",
                                                "value": A["rival_service_push_factor"]}]},
        "sea_regulator:local_content": {"label": "SEA regulator adopts a local-content rule", "actor": "SEA regulator",
                                        "p": 0.15, "applies_to": {"budgets": sea_budgets},
                                        "effects": [{"type": "factor", "market": SEA, "factor": "block",
                                                     "value": A["local_content_block"]}]},
        "shock:sea-hire-poached": {"label": "SEA rival poaches two Singapore sellers", "actor": "SEA regional rival",
                                   "p": 0.25, "applies_to": {"budgets": sea_budgets},
                                   "effects": [{"type": "factor_add", "market": SEA, "factor": "hire_fill",
                                                "delta": -A["poached_hire_loss"]}]},
    }
    surcharged = {plan: {k for k, t in terms.items() if t.get("passthrough", 0) > 0} for plan, terms in plan_terms.items()}
    any_sur = lambda plan: bool(surcharged[plan])
    us_budget = lambda plan: ALLOC[plan.split(":")[0]][1] > 0
    sur_key = lambda plan: "surcharged" if any_sur(plan) else "no_surcharge"
    # US actors react to every plan, more often when it surcharges (breakplan's conditions and measured rates)
    ev["tallgrass:price_cut"] = {"label": "US rival cuts list prices ~5%", "actor": "Tallgrass Pump Works",
                                 "p_by_plan": {p: PR.p("tallgrass:price_cut", sur_key(p)) for p in plan_terms},
                                 "effects": [{"type": "factor", "market": US, "factor": "rival",
                                              "value": A["rival_price_cut_factor"]}]}
    ev["tallgrass:service_push"] = {"label": "US rival courts accounts on lead time and service", "actor": "Tallgrass Pump Works",
                                    "p_by_plan": {p: PR.p("tallgrass:service_push", sur_key(p)) for p in plan_terms},
                                    "effects": [{"type": "factor", "market": US, "factor": "rival",
                                                 "value": A["rival_service_push_factor"]}]}
    ev["harbor:resist"] = {"label": "US distributor resists", "actor": "Harbor Ridge",
                           "p_by_plan": {p: PR.HARBOR_RESIST[("us_budget" if us_budget(p) else "no_us_budget",
                                                              "surcharge" if any_sur(p) else "no_surcharge")]
                                         for p in plan_terms},
                           "effects": [{"type": "factor_add", "market": US, "factor": "relationship",
                                        "delta": -A["harbor_resist_penalty"]}]}
    lose_account = {"type": "factor_add", "market": US, "factor": "relationship",
                    "delta": -A["us_relationship_loss_per_lost_account"]}
    for o in w.orders:
        # a customer only reacts if the plan surcharges it; rates as measured when surcharged (protection or not)
        group = "protection" if o.protection else "no_protection"
        plans = sorted(p for p, ids in surcharged.items() if o.order_id in ids)
        ev[f"cancel:{o.customer_id}"] = {"label": f"{o.customer} cancels its order", "actor": o.customer,
                                         "p": PR.p("cancel", group), "applies_to": {"order": o.order_id, "plans": plans},
                                         "effects": [{"type": "cancel_order", "order": o.order_id}, lose_account]}
        if o.service_contract_value:
            ev[f"service:{o.customer_id}"] = {"label": f"{o.customer} lets its service contract lapse",
                                              "actor": o.customer, "p": PR.p("service", group),
                                              "applies_to": {"plans": plans},
                                              "effects": [{"type": "lose_contract", "contract": o.customer_id}, lose_account]}
    return ev


def example(spec: P.Spec) -> dict:
    """A small extract in the same format, for people writing a config for another company (docs/astra)."""
    d = spec.to_dict()
    keep_plans = ["sea:hold", "us:hold", "sea:targeted"]
    keep_orders = list(d["orders"])[:3]
    d["plans"] = {k: {**d["plans"][k], "order_terms": {o: t for o, t in d["plans"][k]["order_terms"].items()
                                                       if o in keep_orders}} for k in keep_plans}
    d["orders"] = {o: d["orders"][o] for o in keep_orders}
    custs = {o["customer"] for o in d["orders"].values()}
    d["contracts"] = {k: v for k, v in d["contracts"].items() if v["customer"] in custs}
    keep_ev = ["sales:sea_effort_cut", "sea_rival:price_cut", "harbor:resist"] + [
        k for k, v in d["events"].items() if k.startswith(("cancel:", "service:")) and v["actor"] in custs][:2]
    d["events"] = {k: d["events"][k] for k in keep_ev}
    d["company"] = "FORMAT EXAMPLE (extract of Vireon's config)"
    return d


def main() -> None:
    spec = build_spec(World.load())
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(spec.to_dict(), f, ensure_ascii=False, indent=1)
    ex = os.path.join(HERE, "..", "docs", "astra", "economics_example.json")
    with open(ex, "w", encoding="utf-8") as f:
        json.dump(example(spec), f, ensure_ascii=False, indent=1)
    print(f"wrote {OUT}: {len(spec.plans)} plans, {len(spec.orders)} orders, {len(spec.contracts)} contracts, "
          f"{len(spec.events)} events")


if __name__ == "__main__":
    main()
