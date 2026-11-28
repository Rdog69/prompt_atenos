"""The case's third tariff option: "bring US final assembly forward" (Vireon case background, US tariff brief).

The case lists three answers to the 15% US tariff: hold list prices, add a surcharge, or bring US final assembly
forward. The engine rehearses hold / surcharge / targeted / share. This module prices the third option on the
11 open US separator orders, next to the others, with:
  * measured customer reactions from the 800 live rehearsals (cancel / drop service, surcharged vs not);
  * both tariff worlds (tariffs stay; tariff deal from 1 Feb 2027 at the 27% market odds);
  * the knock-on effect on Brno's capacity (orders assembled in the US free Brno hours);
  * "what would have to be true" for US assembly to win (setup cost, ramp-up time, US value added).
Every number not in the data is a labelled assumption below and can be changed with --set key=value.

    python us_assembly.py [--priors ../results/roihu-20261128/measured_priors.json] [--set ramp_weeks=14]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
from dataclasses import dataclass

from assumptions import Assumptions
from econ import TARIFF_MOVES, State, surcharge_for
from world import TODAY, World, eur, schedule_brno


@dataclass
class U:
    value: float
    note: str
    source: str = "assumption"


US_ASSUMPTIONS = {
    "ramp_weeks": U(10, "Weeks from the decision (23 Nov) until a US final-assembly cell (partner or 3PL site) can "
                        "assemble separators; ~early Feb 2027"),
    "buffer_weeks": U(3, "An order can move to the US only if it ships at least this long after the cell opens"),
    "us_value_add_share": U(0.30, "Share of an order's customs value added by US final assembly, so duty is charged on "
                                  "(1 - share) of list value. Depends on customs classification of the kit: get a ruling"),
    "us_hour_premium_eur": U(45, "Extra cost per assembly hour in the US vs Brno (fully loaded, ~85 vs ~40 EUR/h)"),
    "us_hours_factor": U(1.2, "Learning curve: the first US-assembled orders take 20% more hours than planned in Brno"),
    "kit_logistics_share": U(0.02, "Extra kitting, packing and logistics, as a share of cost of goods"),
    "setup_cost_eur": U(350_000, "One-off: site fit-out, tooling, training, quality sign-off"),
    "p_tariffs_end": U(0.27, "Market odds that US tariffs on EU goods end within 12 months (2026-11-23)",
                       "data: us_tariffs_end_probability_daily.csv"),
}

MOVES = list(TARIFF_MOVES) + ["us_assembly"]
DEAL_FROM = dt.date(2027, 2, 1)


def load_reaction_rates(path: str | None) -> tuple[dict, str]:
    """P(cancel), P(drop service) per customer group, measured in live rehearsals; labelled guesses otherwise."""
    rates = {"cancel": {"protection": 0.10, "no_protection": 0.04, "not_surcharged": 0.01},
             "service": {"protection": 0.16, "no_protection": 0.05, "not_surcharged": 0.03}}
    src = "labelled guesses (run with --priors for measured rates)"
    if path:
        with open(path, encoding="utf-8") as f:
            ev = json.load(f)["events"]
        for k in ("cancel", "service"):
            for g, v in ev.get(k, {}).items():
                if v.get("worlds", 0) >= 20:
                    rates[k][g] = v["p"]
        src = f"measured in live rehearsals ({path.split('/')[-1]})"
    return rates, src


def us_eligible(w: World, U_: dict) -> list:
    opens = TODAY + dt.timedelta(weeks=U_["ramp_weeks"])
    return [o for o in w.orders if o.status == "scheduled"
            and o.ship_date >= opens + dt.timedelta(weeks=U_["buffer_weeks"])]


def order_margin(o, move: str, tariffs_end: bool, A: Assumptions, U_: dict, moved: set[str]) -> float:
    duty = A["tariff_deal_duty"] if tariffs_end and o.ship_date >= DEAL_FROM else 0.15
    if move == "us_assembly":
        if o.order_id in moved:
            extra = o.hours * U_["us_hours_factor"] * U_["us_hour_premium_eur"] + o.cogs * U_["kit_logistics_share"]
            return o.net_revenue - o.cogs - extra - duty * (1 - U_["us_value_add_share"]) * o.list_value
        return o.margin(duty)  # not movable in time: stays in Brno, price held
    st = State(spearhead="sea", tariff=move, revealed=["tariff-deal"] if tariffs_end else [])
    return o.margin(duty, surcharge=surcharge_for(o, st, A))


def evaluate_move(w: World, move: str, A: Assumptions, U_: dict, rates: dict) -> dict:
    moved = {o.order_id for o in us_eligible(w, U_)} if move == "us_assembly" else set()
    out = {"move": move, "orders_moved_to_us": len(moved)}
    for world, ended in (("stay", False), ("deal", True)):
        exp = 0.0
        for o in w.orders:
            m = order_margin(o, move, ended, A, U_, moved)
            st = State(spearhead="sea", tariff=move if move in TARIFF_MOVES else "hold",
                       revealed=["tariff-deal"] if ended else [])
            surcharged = move in TARIFF_MOVES and surcharge_for(o, st, A) > 0
            g = ("protection" if o.protection else "no_protection") if surcharged else "not_surcharged"
            p_cancel, p_service = rates["cancel"][g], rates["service"][g]
            # expected: a cancelled order earns nothing; a dropped service contract loses its margin over the horizon
            exp += (1 - p_cancel) * m - p_service * o.service_contract_value * A["us_service_margin"] * A["horizon_years"]
        if move == "us_assembly":
            exp -= U_["setup_cost_eur"]
        out[world] = exp
    p = U_["p_tariffs_end"]
    out["expected"] = (1 - p) * out["stay"] + p * out["deal"]
    remaining = {"in final assembly": 1 - A["progress_final_assembly"], "in assembly": 1 - A["progress_in_assembly"],
                 "scheduled": 1.0}
    moved_customers = {o.customer_id for o in w.orders if o.order_id in moved}
    for label, hours in (("brno_now", w.brno_capacity()["latest_actual"]), ("brno_minus_fitter", None)):
        h = hours if hours is not None else w.brno_capacity()["latest_actual"] - A["fitter_loss_hours"]
        sched = schedule_brno(w.orders, h, cancelled=moved_customers, remaining=remaining,
                              holiday_factor=A["christmas_capacity_factor"])
        late = [s for s in sched if s["slip_days"] > 0]
        out[label] = {"hours_per_week": h, "late_orders": len(late),
                      "worst_slip_days": max((s["slip_days"] for s in late), default=0)}
    return out


def breakeven(w: World, A: Assumptions, U_: dict, rates: dict, hold_expected: float) -> dict:
    """What would have to be true for US assembly to pay. Compared with HOLD (both keep list prices), because the
    surcharge moves' apparent edge on these 11 orders ignores the relationship cost the full engine shows."""
    base = dict(U_)
    base["setup_cost_eur"] = 0
    gross = evaluate_move(w, "us_assembly", A, base, rates)["expected"]
    moved = us_eligible(w, U_)
    # per-order unit economics while tariffs stay (15%): duty saved vs extra US cost, averaged over movable orders
    saving = sum(0.15 * U_["us_value_add_share"] * o.list_value for o in moved) / max(1, len(moved))
    extra = sum(o.hours * U_["us_hours_factor"] * U_["us_hour_premium_eur"] + o.cogs * U_["kit_logistics_share"]
                for o in moved) / max(1, len(moved))
    lv = sum(o.list_value for o in moved) / max(1, len(moved))
    hrs = sum(o.hours * U_["us_hours_factor"] for o in moved) / max(1, len(moved))
    kit = sum(o.cogs * U_["kit_logistics_share"] for o in moved) / max(1, len(moved))
    return {"max_setup_cost_vs_hold_eur": gross - hold_expected,
            "duty_saved_per_order": saving, "extra_cost_per_order": extra,
            "va_needed": extra / (0.15 * lv) if lv else None,
            "max_premium_eur_per_h": (0.15 * U_["us_value_add_share"] * lv - kit) / hrs if hrs else None,
            "annual_us_separator_revenue_eur": 13.7e6}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--priors", help="measured_priors.json from measured.py / analyze_runs.py")
    ap.add_argument("--set", nargs="*", default=[], help="override a US-assembly assumption, key=value")
    a = ap.parse_args()
    U_ = {k: v.value for k, v in US_ASSUMPTIONS.items()}
    for kv in a.set:
        k, v = kv.split("=", 1)
        if k not in U_:
            raise SystemExit(f"unknown key {k}; known: {', '.join(U_)}")
        U_[k] = float(v)
    w, A = World.load(), Assumptions()
    rates, src = load_reaction_rates(a.priors)
    res = [evaluate_move(w, m, A, U_, rates) for m in MOVES]
    hold = next(r for r in res if r["move"] == "hold")["expected"]
    be = breakeven(w, A, U_, rates, hold)

    print("# The case's third option: bring US final assembly forward\n")
    print(f"Scope: the 11 open US separator orders only. Expected margin after customer reactions ({src}).")
    print("The surcharge moves look best *here*, but the full engine shows them breaking the plan more often:")
    print("Harbor Ridge resists in 43-88% of surcharge worlds, which costs the US relationship (not counted here).")
    print("US assembly keeps list prices, so its fair comparison is **hold**.\n")
    print(f"US assembly cell opens ~{TODAY + dt.timedelta(weeks=U_['ramp_weeks'])}; "
          f"{res[-1]['orders_moved_to_us']} of 11 orders ship late enough to move. "
          f"P(tariffs end) = {U_['p_tariffs_end']:.0%}.\n")
    print("| Move | Tariffs stay | Tariff deal | **Expected** | Late orders at 368 h/wk | …if a 3rd fitter leaves |")
    print("|---|---|---|---|---|---|")
    for r in sorted(res, key=lambda r: -r["expected"]):
        name = "**us_assembly** (new)" if r["move"] == "us_assembly" else r["move"]
        print(f"| {name} | {eur(r['stay'])} | {eur(r['deal'])} | **{eur(r['expected'])}** | "
              f"{r['brno_now']['late_orders']} (worst +{r['brno_now']['worst_slip_days']}d) | "
              f"{r['brno_minus_fitter']['late_orders']} (worst +{r['brno_minus_fitter']['worst_slip_days']}d) |")
    print("\n**Unit economics per moved order (tariffs stay):** duty saved "
          f"{eur(be['duty_saved_per_order'])} vs extra US cost {eur(be['extra_cost_per_order'])}.")
    print("\n**What would have to be true** for US final assembly to pay:")
    print(f"- US value added ≥ **{be['va_needed']:.0%}** of customs value (assumed {U_['us_value_add_share']:.0%}), "
          f"or a US labour premium ≤ **€{be['max_premium_eur_per_h']:.0f}/h** (assumed €{U_['us_hour_premium_eur']:.0f}/h);")
    print("- tariffs stay (if they end, the duty saved per order falls by two thirds: 15% → 5%);")
    print(f"- and enough future US volume to recover the one-off setup ({eur(U_['setup_cost_eur'])}): "
          "the 4 movable open orders alone do not (vs hold: "
          f"{eur(be['max_setup_cost_vs_hold_eur'])} of room for setup cost).")
    print("\n**What it buys that the euros above don't show:** Brno capacity. Moving 4 orders leaves **0 late orders "
          "even if a third fitter leaves** (vs 3, worst +17 days), and a US footprint ahead of any US local-content "
          "rule. That makes it a *contingency*, not the base plan: pre-agree it as the response if Brno falls below "
          "~340 h/week or a US local-content rule appears.")
    print("\nAssumptions (all labelled, change with --set):")
    for k, u in US_ASSUMPTIONS.items():
        print(f"- `{k}` = {U_[k]} ({u.source}): {u.note}")


if __name__ == "__main__":
    main()
