"""Break the plan: distance to failure for every move, plus the cheapest pre-committed response.

For each plan (spearhead x tariff response) we search every combination of adverse events
(actor reactions and surprises) for the SMALLEST set that makes the plan lose at least
`--loss` of its expected value. That gives:

  * distance to failure   - how many things must go wrong before the plan breaks (robustness, not a forecast)
  * the minimal breaking sets, ranked by plausibility (product of labelled event priors)
  * a hedge for each       - the contingency lever that keeps the plan intact if that set happens,
                             and what it costs if nothing goes wrong (the insurance premium)
  * signposts              - for each event, an instrument in Atenos's own instruments.csv format

Rules: events only apply when the plan provokes them (a customer can only walk away over a
surcharge if the plan surcharges them; the sales director only defects if the incentive plan is
not realigned). All euros come from econ.evaluate(); every prior is labelled. Priors can be
replaced by frequencies observed in LLM rollouts (--priors-from runs/<file>.json).

    python breakplan.py                       # all 16 plans, offline, ~seconds
    python breakplan.py --plans sea:hold,sea_aligned:hold,split:targeted --max-k 4
    python breakplan.py --loss 0.3 --set share_gain_pp_per_m_sea=0.25
    python breakplan.py --out ../out/breakplan   # writes report.md, breakplan.json, instruments/assumptions csv
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import os
from dataclasses import dataclass, field
from typing import Callable

import priors as PR
from assumptions import Assumptions
from econ import ALLOC, SPEARHEAD_MOVES, TARIFF_MOVES, State, evaluate, surcharge_for
from world import DATA_DIR as DATA, TODAY, World, eur


# ---------------------------------------------------------------- events
@dataclass
class Event:
    eid: str
    label: str
    actor: str
    kind: str                                   # "reaction" (provoked by the move) or "shock" (exogenous)
    applies: Callable[[World, State, Assumptions], bool]
    apply: Callable[[World, State, Assumptions], None]
    prior: Callable[[World, State, Assumptions], float]
    prior_source: str
    signpost: dict = field(default_factory=dict)  # instruments.csv-shaped row (minus ids)


def _service_anniversaries() -> dict[str, str]:
    out = {}
    with open(os.path.join(DATA, "us_service_contract_renewals.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["customer_id"]] = r["anniversary_date"]  # file is chronological: keeps the latest
    for cid, d in out.items():  # show the next anniversary after the case date
        if d and d < TODAY.isoformat():
            out[cid] = f"{int(d[:4]) + 1}{d[4:]}"
    return out


def _sea_budget(st: State) -> float:
    return max(0.0, ALLOC[st.spearhead][0] - st.reserve_m)


def build_events(w: World, A: Assumptions) -> list[Event]:
    ev: list[Event] = []
    anniv = _service_anniversaries()

    # --- customer reactions: only provoked if this plan surcharges them
    for o in w.orders:
        surcharged = (lambda o: lambda w, st, A: surcharge_for(o, st, A) > 0 and o.customer_id not in st.cancelled)(o)

        def cancel(w, st, A, cid=o.customer_id):
            st.cancelled.add(cid)

        ev.append(Event(
            f"cancel:{o.customer_id}", f"{o.customer} cancels order {o.order_id} ({eur(o.list_value)}) over the surcharge",
            o.customer, "reaction", surcharged, cancel,
            (lambda o: lambda w, st, A: PR.p("cancel", "protection" if o.protection else "no_protection"))(o),
            PR.label("cancel", "protection", "no_protection") + " (surcharged customers)",
            {"question": f"Is {o.customer}'s order {o.order_id} still confirmed?",
             "look_at": "Harbor Ridge weekly order status", "unit": "status", "cadence": "weekly",
             "holding": "confirmed", "weakened": "asks for price protection or a delay", "not_holding": "cancelled",
             "revisit_when": "Customer asks to delay or re-quote", "data_file": "us_separator_orders_open.csv"}))
        if o.service_contract_value:
            def drop(w, st, A, cid=o.customer_id):
                st.service_dropped.add(cid)

            ev.append(Event(
                f"service:{o.customer_id}",
                f"{o.customer} lets its service contract lapse ({eur(o.service_contract_value)}/yr)",
                o.customer, "reaction", surcharged, drop,
                (lambda o: lambda w, st, A: PR.p("service", "protection" if o.protection else "no_protection"))(o),
                PR.label("service", "protection", "no_protection") + " (surcharged customers; data: 3 of 19 US "
                "contracts lapsed after a discount request in Q3 2026)",
                {"question": f"Has {o.customer} renewed its service contract (anniversary {anniv.get(o.customer_id, 'n/a')})?",
                 "look_at": "Quarterly service renewal report", "unit": "status", "cadence": "monthly",
                 "holding": "renewed at list price", "weakened": "asks for a discount", "not_holding": "lapsed",
                 "revisit_when": "Discount requested 60 days before the anniversary",
                 "data_file": "us_service_contract_renewals.csv"}))

    any_surcharge = lambda w, st, A: any(surcharge_for(o, st, A) > 0 for o in w.orders)

    def harbor_resist(w, st, A):
        st.harbor_stance = "resist"

    ev.append(Event("harbor:resist", "Harbor Ridge resists (pushes rival lines, cuts effort on Vireon)", "Harbor Ridge",
                    "reaction", lambda w, st, A: True, harbor_resist,
                    lambda w, st, A: PR.HARBOR_RESIST[("us_budget" if ALLOC[st.spearhead][1] > 0 else "no_us_budget",
                                                       "surcharge" if any_surcharge(w, st, A) else "no_surcharge")],
                    PR.SOURCE + ": resists in 9% with US budget and no surcharge, 43% with a surcharge, 46% with no US "
                    "budget, 88% with both (UPDATES.md)",
                    {"question": "What is Harbor Ridge's stance on the Vireon line?",
                     "look_at": "Harbor Ridge quarterly business review + share of Vireon in its quotes",
                     "unit": "stance", "cadence": "monthly", "holding": "support", "weakened": "conditional demands",
                     "not_holding": "resists or quotes rival lines first", "revisit_when": "Harbor Ridge makes demands",
                     "data_file": "harbor_ridge_monthly.csv"}))

    def us_price_cut(w, st, A):
        st.us_rival = "price_cut"

    def us_service_push(w, st, A):
        if st.us_rival != "price_cut":
            st.us_rival = "service_push"

    ev.append(Event("tallgrass:price_cut", "Tallgrass cuts US list prices ~5%", "Tallgrass Pump Works", "shock",
                    lambda w, st, A: True, us_price_cut,
                    lambda w, st, A: PR.p("tallgrass:price_cut", "surcharged" if any_surcharge(w, st, A) else "no_surcharge"),
                    PR.label("tallgrass:price_cut", "surcharged", "no_surcharge"),
                    {"question": "US local competitor price index vs Vireon", "look_at": "Price tracking / lost-deal notes",
                     "unit": "index", "cadence": "monthly", "holding": "within 2% of last quarter",
                     "weakened": "2-5% cut", "not_holding": "5%+ cut", "revisit_when": "Any rival list-price cut over 2%",
                     "data_file": "price_position_monthly.csv"}))
    ev.append(Event("tallgrass:service_push", "Tallgrass courts Vireon accounts on lead time and service", "Tallgrass Pump Works",
                    "shock", lambda w, st, A: True, us_service_push,
                    lambda w, st, A: PR.p("tallgrass:service_push", "surcharged" if any_surcharge(w, st, A) else "no_surcharge"),
                    PR.label("tallgrass:service_push", "surcharged", "no_surcharge") + " (data: Tallgrass opened a 2nd US "
                    "plant with 8-week lead times, events_log 2026-05-14)",
                    {"question": "US deals lost on lead time per month", "look_at": "Joint pipeline with Harbor Ridge",
                     "unit": "deals", "cadence": "monthly", "holding": "1 or fewer", "weakened": "2",
                     "not_holding": "3 or more", "revisit_when": "Lead-time losses double vs trailing average",
                     "data_file": "us_pipeline_deals.csv"}))

    sea_active = lambda w, st, A: _sea_budget(st) > 0

    def sea_price_cut(w, st, A):
        st.sea_rival = "price_cut"

    def sea_service_push(w, st, A):
        if st.sea_rival != "price_cut":
            st.sea_rival = "service_push"

    ev.append(Event("sea_rival:price_cut", "SEA regional rival starts a price war", "SEA regional rival", "reaction",
                    sea_active, sea_price_cut, lambda w, st, A: PR.p("sea_rival:price_cut", "sea_budget"),
                    PR.label("sea_rival:price_cut", "sea_budget"),
                    {"question": "SEA local competitor price index vs Vireon", "look_at": "Singapore team price tracking",
                     "unit": "index", "cadence": "monthly", "holding": "at par (98-102)", "weakened": "rival 2-5% below",
                     "not_holding": "rival 5%+ below", "revisit_when": "Rival undercuts by 3%+ in two tenders",
                     "data_file": "price_position_monthly.csv"}))
    ev.append(Event("sea_rival:service_push", "SEA rival expands service from its Ho Chi Minh City centre",
                    "SEA regional rival", "reaction", sea_active, sea_service_push,
                    lambda w, st, A: PR.p("sea_rival:service_push", "sea_budget"),
                    PR.label("sea_rival:service_push", "sea_budget") + " (data: the rival opened a service centre in "
                    "Ho Chi Minh City, events_log 2026-02)",
                    {"question": "SEA deals lost to incumbent relationship or service", "look_at": "SEA pipeline",
                     "unit": "deals per quarter", "cadence": "monthly", "holding": "2 or fewer", "weakened": "3-4",
                     "not_holding": "5 or more", "revisit_when": "Rival opens a second SEA service site",
                     "data_file": "deals_closed_monthly.csv"}))

    def local_content(w, st, A):
        st.sea_local_content_block = max(st.sea_local_content_block, A["local_content_block"])

    ev.append(Event("sea_regulator:local_content",
                    f"An SEA procurement regulator adopts a local-content rule (blocks {A['local_content_block']:.0%} of growth)",
                    "SEA procurement regulator", "reaction", sea_active, local_content, lambda w, st, A: 0.15,
                    "assumption: 15% is the chance of a trigger. The AI regulator acts on a trigger, not by default: with a "
                    "calibrated brief both Qwen and Haiku acted 0/10 without one and 10/10 with a TKDN consultation (Abdo, "
                    "results/regulator_calibration.md). The effect is the registry's local_content_block. "
                    "See leadership.local_content_threshold",
                    {"question": "Do SEA public water tenders require local content?",
                     "look_at": "Procurement bulletins (ID, VN, TH, MY, PH)", "unit": "rule status", "cadence": "monthly",
                     "holding": "no requirement", "weakened": "consultation announced", "not_holding": "rule adopted",
                     "revisit_when": "Any consultation on local content for water equipment",
                     "data_file": "tariff_schedule.csv"}))

    misaligned = lambda w, st, A: _sea_budget(st) > 0 and not st.incentives_aligned
    is_split = lambda w, st, A: _sea_budget(st) > 0 and ALLOC[st.spearhead][1] > 0

    def us_effort_cut(w, st, A):
        st.us_effort = min(st.us_effort, A["us_effort_split_cut"])

    ev.append(Event("sales:us_effort_cut",
                    f"Split budget half-executed: the sales director runs the US half at {A['us_effort_split_cut']:.0%} effort",
                    "Sales director", "reaction", is_split, us_effort_cut,
                    lambda w, st, A: PR.p("sales:us_effort_cut", "split"),
                    PR.label("sales:us_effort_cut", "split") + " (Qwen; not checked on Haiku). The brief's 'sales teams' example",
                    {"question": "US share of new pipeline value vs plan", "look_at": "CRM pipeline by market",
                     "unit": "% of plan", "cadence": "monthly", "holding": "90% or more", "weakened": "60-90%",
                     "not_holding": "below 60%", "revisit_when": "Two months below 90% on either half of a split budget",
                     "data_file": "harbor_ridge_monthly.csv"}))

    def effort_cut(w, st, A):
        st.sea_effort = min(st.sea_effort, A["sea_effort_misaligned"])

    def hires_fail(w, st, A):
        st.hire_fill = min(st.hire_fill, A["hire_fill_misaligned"] if not st.incentives_aligned else A["hire_fill_aligned_stall"])

    ev.append(Event("sales:sea_effort_cut",
                    f"Sales director quietly prioritises US bookings (SEA effort {A['sea_effort_misaligned']:.0%})",
                    "Sales director", "reaction", misaligned, effort_cut, lambda w, st, A: A["p_effort_cut_misaligned"],
                    PR.label("sales:sea_effort_cut", "misaligned", "aligned") + "; Haiku: 2 of 2 unaligned announcements. "
                    "Severity from our Haiku runs (0.30-0.35; Qwen 0.20). 60% of its 2027 bonus is US bookings "
                    "(incentive_plan_2027.csv)",
                    {"question": "SEA share of new pipeline value vs plan", "look_at": "CRM pipeline by market",
                     "unit": "% of plan", "cadence": "monthly", "holding": "90% or more", "weakened": "60-90%",
                     "not_holding": "below 60%", "revisit_when": "Two months below 90%",
                     "data_file": "incentive_plan_2027.csv"}))
    ev.append(Event("sea_team:hires_fail",
                    f"SEA hiring stalls (to {A['hire_fill_misaligned']:.0%} of plan if the pay plan is as drafted, "
                    f"{A['hire_fill_aligned_stall']:.0%} if realigned)",
                    "SEA sales team", "reaction", sea_active, hires_fail,
                    lambda w, st, A: A["p_hires_fail_misaligned"] if not st.incentives_aligned else PR.p("sea_team:hires_fail", "aligned"),
                    PR.label("sea_team:hires_fail", "misaligned", "aligned") + ". Severity: Haiku 0.38 as drafted (Qwen 0.30); "
                    "Qwen median 0.60 once realigned. New hires get no commission for six months (incentive_plan_2027.csv)",
                    {"question": "SEA hires signed vs plan (Singapore, Jakarta, Ho Chi Minh City)",
                     "look_at": "Headcount report", "unit": "% of plan", "cadence": "monthly", "holding": "90% or more",
                     "weakened": "60-90%", "not_holding": "below 60%", "revisit_when": "Offer acceptance below 70%",
                     "data_file": "headcount_monthly.csv"}))

    # --- exogenous shocks (mirror engine.SHOCK_LIBRARY)
    def fitter3(w, st, A):
        st.brno_hours = max(0.0, st.brno_hours - A["fitter_loss_hours"])

    ev.append(Event("shock:fitter-3", "A third Brno fitter leaves (-40 h/week)", "Brno plant", "shock",
                    lambda w, st, A: True, fitter3, lambda w, st, A: 0.30, "assumption (engine shock library)",
                    {"question": "Brno assembly hours a week for US orders", "look_at": "Brno weekly staffing plan",
                     "unit": "hours per week", "cadence": "weekly (today: every 31 days)", "holding": "400 or more",
                     "weakened": "340 to 400", "not_holding": "below 340", "revisit_when": "Any resignation in Brno",
                     "data_file": "brno_assembly_hours_weekly.csv"}))

    def tariff_deal(w, st, A):
        if "tariff-deal" not in st.revealed:
            st.revealed.append("tariff-deal")

    ev.append(Event("shock:tariff-deal", "US-EU tariff deal: duty back to 5% from Feb 2027", "US trade policy", "shock",
                    lambda w, st, A: True, tariff_deal, lambda w, st, A: 0.27,
                    "data: prediction market 27% on 2026-11-23 (us_tariffs_end_probability_daily.csv)",
                    {"question": "Probability that US tariffs on EU goods end within 12 months",
                     "look_at": "Prediction market price, public", "unit": "percent", "cadence": "daily",
                     "holding": "below 40", "weakened": "40 to 70", "not_holding": "70 or more",
                     "revisit_when": "Above 50% for 5 trading days", "data_file": "us_tariffs_end_probability_daily.csv"}))

    def rival_line(w, st, A):
        if "harbor-rival-line" not in st.revealed:
            st.revealed.append("harbor-rival-line")

    ev.append(Event("shock:harbor-rival-line", "Harbor Ridge signs a competing US pump line", "Harbor Ridge", "shock",
                    lambda w, st, A: True, rival_line, lambda w, st, A: 0.20, "assumption (engine shock library)",
                    {"question": "Has Harbor Ridge added a competing pump line?",
                     "look_at": "Distributor announcements, trade press", "unit": "yes/no", "cadence": "monthly",
                     "holding": "no", "weakened": "talks reported", "not_holding": "signed",
                     "revisit_when": "Harbor Ridge attends a rival's dealer event", "data_file": "harbor_ridge_monthly.csv"}))

    def poached(w, st, A):
        if "sea-hire-poached" not in st.revealed:
            st.revealed.append("sea-hire-poached")

    ev.append(Event("shock:sea-hire-poached", "SEA rival poaches two Singapore sellers", "SEA regional rival", "shock",
                    sea_active, poached, lambda w, st, A: 0.25, "assumption (engine shock library)",
                    {"question": "Singapore team resignations per quarter", "look_at": "Headcount report",
                     "unit": "people", "cadence": "monthly", "holding": "0", "weakened": "1", "not_holding": "2 or more",
                     "revisit_when": "Any senior seller resigns", "data_file": "headcount_monthly.csv"}))
    return ev


def effort_range(w: World, loss: float = 0.25, spearhead: str = "sea", tariff: str = "hold") -> dict:
    """How far the sales director's SEA effort must fall for the pay-plan reaction to (a) be the single biggest risk to
    the drafted plan and (b) break it on its own. The measured effort (AI runs, ~0.30-0.35) sits far below both, so the
    claim doesn't hang on the exact number (Astra's review: state the range the recommendation holds over)."""
    def drops(eff: float):
        A = Assumptions({"sea_effort_misaligned": eff})
        ev = {e.eid: e for e in build_events(w, A)}
        base = value_with(w, spearhead, tariff, A, ())
        d = {k: base - value_with(w, spearhead, tariff, A, (e,)) for k, e in ev.items()}
        pay = d.pop("sales:sea_effort_cut")
        return pay, max(d.values()), base

    def bisect(ok) -> float:
        lo, hi = 0.0, 1.0  # ok(lo) is True, ok(hi) is False; 14 halvings = 0.01% precision
        for _ in range(14):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if ok(mid) else (lo, mid)
        return lo
    biggest = bisect(lambda e: drops(e)[0] > drops(e)[1])
    alone = bisect(lambda e: drops(e)[0] >= loss * drops(e)[2])
    return {"biggest_below": biggest, "breaks_alone_below": alone,
            "measured": Assumptions()["sea_effort_misaligned"]}


# ---------------------------------------------------------------- levers (pre-committed responses)
LEVERS: dict[str, tuple[str, Callable[[State, Assumptions], None]]] = {
    "realign": ("Realign the 2027 incentive plan with the spearhead market (before it is signed in December)",
                lambda st, A: (setattr(st, "incentives_aligned", True),
                               st.spearhead == "sea" and setattr(st, "spearhead", "sea_aligned"))),
    "us_reserve": ("Hold €1M of the budget as a US option, released only if tariffs end",
                   lambda st, A: setattr(st, "reserve_m", A["us_reserve_m"]) if ALLOC[st.spearhead][0] > 0 else None),
    "overtime": ("Pre-approve 40 h/week Brno overtime", lambda st, A: setattr(st, "overtime_hours", 40.0)),
    "tariff_hold": ("Switch the tariff response to 'hold'", lambda st, A: setattr(st, "tariff", "hold")),
    "tariff_targeted": ("Switch the tariff response to 'targeted' (honour the 4 protection requests)",
                        lambda st, A: setattr(st, "tariff", "targeted")),
    "resplit": ("Re-split the budget €3M SEA / €3M US", lambda st, A: setattr(st, "spearhead", "split")),
}
CONTINGENCY = ("realign", "us_reserve", "overtime")              # responses you can pre-agree
PLAN_CHANGES = ("tariff_hold", "tariff_targeted", "resplit")      # these change the move itself


# ---------------------------------------------------------------- core
def base_state(w: World, spearhead: str, tariff: str, A: Assumptions, levers: tuple[str, ...] = ()) -> State:
    st = State(spearhead=spearhead, tariff=tariff, brno_hours=w.brno_capacity()["latest_actual"],
               overtime_cost=A["overtime_cost_per_hour"], incentives_aligned=(spearhead == "sea_aligned"))
    for lv in levers:
        LEVERS[lv][1](st, A)
    return st


def value_with(w: World, spearhead: str, tariff: str, A: Assumptions, events: tuple[Event, ...],
               levers: tuple[str, ...] = ()) -> float:
    st = base_state(w, spearhead, tariff, A, levers)
    for e in events:  # applicability is judged on the plan as it stands (after levers), not after other events
        if e.applies(w, st, A):
            e.apply(w, st, A)
    return evaluate(w, st, A)["value"]


def analyse_plan(w: World, A: Assumptions, events: list[Event], spearhead: str, tariff: str,
                 loss: float, max_k: int, top: int) -> dict:
    st0 = base_state(w, spearhead, tariff, A)
    live = [e for e in events if e.applies(w, st0, A)]
    p = {e.eid: e.prior(w, st0, A) for e in live}
    v0 = evaluate(w, st0, A)["value"]
    floor = v0 - loss * abs(v0)

    breaking: list[frozenset[str]] = []
    minimal: list[dict] = []
    for k in range(1, max_k + 1):
        for combo in itertools.combinations(live, k):
            ids = frozenset(e.eid for e in combo)
            if any(b <= ids for b in breaking):
                continue  # a smaller subset already breaks it: not minimal
            v = value_with(w, spearhead, tariff, A, combo)
            if v < floor:
                breaking.append(ids)
                minimal.append({"events": [e.eid for e in combo], "labels": [e.label for e in combo],
                                "value": v, "drop": v0 - v, "plausibility": math.prod(p[e.eid] for e in combo)})
        if minimal and k >= min(e["events"].__len__() for e in minimal) + 1 and len(minimal) >= top:
            break  # we have the distance and one size beyond it
    distance = min((len(m["events"]) for m in minimal), default=None)
    minimal.sort(key=lambda m: (-m["plausibility"], len(m["events"])))

    # Monte Carlo under the labelled priors: share of worlds in which the plan breaks (not a forecast)
    import random
    rng = random.Random(7)
    n, hits = 4000, 0
    for _ in range(n):
        draw = tuple(e for e in live if rng.random() < p[e.eid])
        if draw and value_with(w, spearhead, tariff, A, draw) < floor:
            hits += 1

    by_id = {e.eid: e for e in events}
    # lever value with nothing going wrong (premium > 0 = insurance cost; < 0 = worth doing anyway)
    lever_v0 = {lv: value_with(w, spearhead, tariff, A, (), (lv,)) for lv in LEVERS}
    for m in minimal[:top]:
        combo = tuple(by_id[i] for i in m["events"])
        loss_unhedged = v0 - m["value"]
        hedges = []
        for lv in CONTINGENCY:
            v_hedged = value_with(w, spearhead, tariff, A, combo, (lv,))
            protection = loss_unhedged - (lever_v0[lv] - v_hedged)  # loss the lever prevents
            if protection > 1_000:
                hedges.append({"lever": lv, "response": LEVERS[lv][0], "value_if_it_happens": v_hedged,
                               "loss_prevented": protection, "keeps_plan_intact": v_hedged >= floor,
                               "premium_if_nothing_happens": v0 - lever_v0[lv]})
        hedges.sort(key=lambda h: (not h["keeps_plan_intact"], -h["loss_prevented"]))
        m["hedges"] = hedges
        m["first_signal"] = max(combo, key=lambda e: p[e.eid]).eid  # most likely event = earliest thing to watch
    no_regret = [{"lever": lv, "response": LEVERS[lv][0], "gain_if_nothing_happens": lever_v0[lv] - v0}
                 for lv in CONTINGENCY if lever_v0[lv] - v0 >= 0 and any(
                     h["lever"] == lv for m in minimal[:top] for h in m["hedges"])]
    better_plans = [{"lever": lv, "change": LEVERS[lv][0], "gain_if_nothing_happens": lever_v0[lv] - v0}
                    for lv in PLAN_CHANGES if lever_v0[lv] - v0 > 1_000]
    return {"plan": f"{spearhead}:{tariff}", "spearhead": SPEARHEAD_MOVES[spearhead], "tariff": TARIFF_MOVES[tariff],
            "expected_value": v0, "break_floor": floor, "events_in_play": len(live),
            "distance_to_failure": distance, "minimal_breaking_sets": len(minimal),
            "share_of_sampled_worlds_broken": hits / n, "top_sets": minimal[:top],
            "no_regret_levers": no_regret, "dominated_by": better_plans,
            "priors": {e.eid: {"p": p[e.eid], "source": e.prior_source} for e in live}}


# ---------------------------------------------------------------- Step 6: strengthen each plan
# Ported from Abdo's breakplan.py --harden (branch abderahim, commit 7c961c5), adapted to our priors registry.
def _live_p(w: World, A: Assumptions, events: list[Event], spearhead: str, tariff: str,
            levers: tuple[str, ...]) -> dict:
    """Events in play and their probabilities for this plan WITH these pre-agreed responses in place."""
    st = base_state(w, spearhead, tariff, A, levers)
    p = {e.eid: e.prior(w, st, A) for e in events if e.applies(w, st, A)}
    return {k: v for k, v in p.items() if v > 0}


def harden(w: World, A: Assumptions, events: list[Event], spearhead: str, tariff: str, loss: float,
           max_k: int, samples: int = 3000, seed: int = 11) -> dict:
    """Try every combination of pre-agreeable responses (CONTINGENCY) on the same sampled worlds (common random
    numbers) and against the ORIGINAL plan's promise (its no-reaction value minus `loss`). Returns each combination's
    distance to failure, share of worlds broken and cost if nothing goes wrong, plus the recommended one."""
    import random
    by_id = {e.eid: e for e in events}
    v0 = value_with(w, spearhead, tariff, A, ())
    floor = v0 - loss * abs(v0)
    rng = random.Random(seed)
    draws = [{e.eid: rng.random() for e in events} for _ in range(samples)]  # same worlds for every combination
    rows = []
    for r in range(len(CONTINGENCY) + 1):
        for combo in itertools.combinations(CONTINGENCY, r):
            p = _live_p(w, A, events, spearhead, tariff, combo)
            live = [by_id[k] for k in p]
            v_nothing = value_with(w, spearhead, tariff, A, (), combo)
            broken = sum(1 for u in draws
                         if value_with(w, spearhead, tariff, A, tuple(e for e in live if u[e.eid] < p[e.eid]), combo) < floor)
            dist = None
            for k in range(1, max_k + 1):
                if any(value_with(w, spearhead, tariff, A, c, combo) < floor for c in itertools.combinations(live, k)):
                    dist = k
                    break
            rows.append({"levers": list(combo), "distance": dist, "broken": broken / samples,
                         "cost_if_nothing_happens": v0 - v_nothing})
    base = next(x for x in rows if not x["levers"])
    # recommended: fewest broken worlds; ties -> cheaper, then fewer levers
    best = min(rows, key=lambda x: (round(x["broken"], 3), x["cost_if_nothing_happens"], len(x["levers"])))
    # marginal value of each response on its own
    single = {x["levers"][0]: base["broken"] - x["broken"] for x in rows if len(x["levers"]) == 1}
    return {"plan": f"{spearhead}:{tariff}", "promise": floor, "as_drafted": base, "strengthened": best,
            "each_response_alone": single, "all": rows}


def harden_md(hs: list[dict], max_k: int) -> str:
    dist = lambda d: f"> {max_k}" if d is None else str(d)
    L = ["", "## Step 6: the strongest version of each plan", "",
         "Every combination of responses that can be agreed in advance (realign the pay plan, hold €1M as a US "
         "option, pre-approve Brno overtime) was tried on the same sampled worlds. 'Broken' = below the *original* "
         "plan's promise (no-reaction value minus the loss threshold). Cost = value given up if nothing goes wrong "
         "(negative = it gains value anyway).", "",
         "Percentages are structural (fast search): use them to rank responses, not as forecasts.", "",
         "| Plan | As drafted: distance / broken | Strengthened with | Distance / broken | Cost if nothing happens |",
         "|---|---|---|---|---|"]
    for h in sorted(hs, key=lambda h: h["strengthened"]["broken"]):
        a, b = h["as_drafted"], h["strengthened"]
        names = " + ".join(LEVERS[l][0].split(" (")[0] for l in b["levers"]) or "nothing better found"
        cost = b["cost_if_nothing_happens"]
        cost_s = "none" if abs(cost) < 1_000 else (f"{eur(cost)}" if cost > 0 else f"gains {eur(-cost)}")
        L.append(f"| `{h['plan']}` | {dist(a['distance'])} / {a['broken']:.0%} | {names} | "
                 f"**{dist(b['distance'])} / {b['broken']:.0%}** | {cost_s} |")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- outputs
# Register wording for each event: the assumption that holds while the event does NOT happen, the decision it
# protects, and a proposed owner by role (owners are proposals: the register's own owners decide).
REGISTER = {
    "cancel": ("{c} keeps its order {o}.", "hold-us-prices", "Jonas Lehto"),
    "service": ("{c} renews its US service contract.", "renew-service-contracts", "Oskari Laine"),
    "harbor:resist": ("Harbor Ridge keeps backing Vireon's line in the US.", "hold-us-prices", "Jonas Lehto"),
    "tallgrass:price_cut": ("Tallgrass holds its US list prices.", "hold-us-prices", "Jonas Lehto"),
    "tallgrass:service_push": ("Tallgrass doesn't win Vireon accounts on lead time and service.", "hold-us-prices", "Jonas Lehto"),
    "sea_rival:price_cut": ("The SEA regional rival doesn't start a price war.", "spearhead-southeast-asia", "Demo presenter (sales director)"),
    "sea_rival:service_push": ("The SEA rival doesn't expand service from its Ho Chi Minh City centre.",
                               "spearhead-southeast-asia", "Demo presenter (sales director)"),
    "sea_regulator:local_content": ("SEA public water tenders stay open to imported equipment (no new local-content rule).",
                                    "spearhead-southeast-asia", "Demo presenter (sales director)"),
    "sales:us_effort_cut": ("Both halves of a split budget get full sales effort.", "spearhead-southeast-asia", "Elina Kallio"),
    "sales:sea_effort_cut": ("The sales director keeps full effort on SEA once the 2027 pay plan is announced.",
                             "spearhead-southeast-asia", "Elina Kallio"),
    "sea_team:hires_fail": ("SEA hiring reaches plan in Singapore, Jakarta and Ho Chi Minh City.", "spearhead-southeast-asia",
                            "Demo presenter (sales director)"),
    "shock:fitter-3": ("Brno keeps its current separator fitters.", "brno-assembly", "Aino Niemi"),
    "shock:tariff-deal": ("The US tariff path the plan assumes holds through 2027.", "spearhead-southeast-asia", "Mikko Saar"),
    "shock:harbor-rival-line": ("Harbor Ridge doesn't take on a competing US pump line.", "hold-us-prices", "Jonas Lehto"),
    "shock:sea-hire-poached": ("Vireon keeps its experienced Singapore sellers.", "spearhead-southeast-asia", "Demo presenter (sales director)"),
}


def register_wording(e: Event, w: World | None = None) -> tuple[str, str, str]:
    kind, _, rest = e.eid.partition(":")
    if kind in ("cancel", "service"):
        text, dec, owner = REGISTER[kind]
        o = next((o for o in (w.orders if w else []) if o.customer_id == rest), None)
        return text.format(c=e.actor, o=o.order_id if o else ""), dec, owner
    return REGISTER.get(e.eid, (f"This doesn't happen: {e.label}.", "spearhead-southeast-asia;hold-us-prices", ""))


def instruments_rows(results: list[dict], events: list[Event], w: World | None = None) -> tuple[list[dict], list[dict]]:
    """Signposts for every event that appears in a top breaking set, in Atenos's instruments.csv /
    assumptions.csv columns."""
    by_id = {e.eid: e for e in events}
    used: dict[str, set[str]] = {}
    for r in results:
        for m in r["top_sets"]:
            for i in m["events"]:
                used.setdefault(i, set()).add(r["plan"])
    inst, assm = [], []
    for i in sorted(used, key=lambda i: -len(used[i])):
        e = by_id[i]
        aid = "bp-" + i.replace(":", "-").replace("_", "-").lower()
        statement, decision, owner = register_wording(e, w)
        assm.append({"assumption_id": aid, "decision_id": decision, "statement": statement, "owner": owner,
                     "load_bearing": "yes",
                     "basis": f"Rehearsal: '{e.label}' breaks {len(used[i])} plan(s): {', '.join(sorted(used[i]))}",
                     "latest_status": "holding",
                     "source": "breakplan.py (owner proposed by role; the register's owners decide)"})
        inst.append({"instrument_id": aid.replace("bp-", "bpi-"), "assumption_id": aid, **e.signpost,
                     "source": f"breakplan.py (prior {e.prior_source})"})
    return inst, assm


def report_md(results: list[dict], A: Assumptions, loss: float) -> str:
    L = ["# Break the plan: distance to failure", "",
         f"A plan **breaks** when it loses at least {loss:.0%} of its expected value. **Distance to failure** is the "
         "smallest number of events (actor reactions or surprises, each only if the plan provokes it) that breaks it. "
         "This measures robustness, not probability. 'Sampled worlds broken' uses the labelled priors below and is "
         "only as good as they are.", "",
         "Caveats: (1) value = margin on the 11 open US orders (one-off) - service margin lost over the horizon "
         "+ 2027 spearhead margin (one year), so the break floor mixes one-off and annual money; "
         "(2) sampled worlds treat events as independent, so contagion between customers is ignored here "
         "(the live engine models it); (3) priors marked 'pilot' come from 2 live LLM runs (small n).", "",
         "| Plan | Expected value | Distance to failure | Minimal breaking sets | Sampled worlds broken |",
         "|---|---|---|---|---|"]
    for r in sorted(results, key=lambda r: (-(r["distance_to_failure"] or 99), r["share_of_sampled_worlds_broken"])):
        d = r["distance_to_failure"]
        L.append(f"| `{r['plan']}` | {eur(r['expected_value'])} | {d if d is not None else '> max k'} | "
                 f"{r['minimal_breaking_sets']} | {r['share_of_sampled_worlds_broken']:.0%} |")
    for r in results:
        L += ["", f"## `{r['plan']}`", f"*{r['spearhead']}* + *{r['tariff']}*", "",
              f"Expected value {eur(r['expected_value'])}; breaks below {eur(r['break_floor'])}. "
              f"Distance to failure: **{r['distance_to_failure']}**."]
        for j, m in enumerate(r["top_sets"], 1):
            L.append(f"\n**{j}. ** " + " **+** ".join(m["labels"]) +
                     f"  \n→ value {eur(m['value'])} (−{eur(m['drop'])}), plausibility {m['plausibility']:.3f}")
            if m["hedges"]:
                h = m["hedges"][0]
                cost = h["premium_if_nothing_happens"]
                cost_s = f"costs {eur(cost)} if nothing happens" if cost > 0 else "no modelled cost if nothing happens"
                fate = "keeps the plan intact" if h["keeps_plan_intact"] else "softens it but the plan still breaks"
                L.append(f"  \nPre-commit: **{h['response']}**. Prevents {eur(h['loss_prevented'])} of the loss "
                         f"({fate}); {cost_s}.")
            else:
                L.append("  \nNo pre-agreeable lever helps against this set: treat it as a decision point.")
            L.append(f"  \nWatch first: `{m['first_signal']}`")
        for nr in r["no_regret_levers"]:
            L.append(f"\n**No-regret move:** {nr['response']} (protects against the sets above at no modelled cost; "
                     "real costs such as renegotiating pay are not in the model).")
        for b in r["dominated_by"]:
            L.append(f"\n**Note:** this move is beaten even if nothing goes wrong by: {b['change']} "
                     f"(+{eur(b['gain_if_nothing_happens'])}).")
    changed = A.changed()
    if changed:
        L += ["", f"Assumptions changed from defaults: {changed}"]
    return "\n".join(L) + "\n"


def write_csv(path: str, rows: list[dict]) -> None:
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plans", help="comma list spearhead:tariff (default: all 16)")
    ap.add_argument("--loss", type=float, default=0.25, help="share of expected value lost that counts as a break")
    ap.add_argument("--max-k", type=int, default=4)
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--set", nargs="*", default=[], help="override assumptions key=value")
    ap.add_argument("--out", help="directory for report.md, breakplan.json, instruments/assumptions csv")
    ap.add_argument("--harden", action="store_true", help="Step 6: find the strongest version of each plan (Abdo)")
    a = ap.parse_args()

    A = Assumptions.parse(a.set)
    w = World.load()
    events = build_events(w, A)
    plans = ([tuple(p.split(":")) for p in a.plans.split(",")] if a.plans else
             [(s, t) for s in SPEARHEAD_MOVES for t in TARIFF_MOVES])
    results = [analyse_plan(w, A, events, s, t, a.loss, a.max_k, a.top) for s, t in plans]
    md = report_md(results, A, a.loss)
    hardened = [harden(w, A, events, s_, t_, a.loss, a.max_k) for s_, t_ in plans] if a.harden else []
    if hardened:
        md += harden_md(hardened, a.max_k)
    print(md)
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        with open(os.path.join(a.out, "report.md"), "w", encoding="utf-8") as f:
            f.write(md)
        with open(os.path.join(a.out, "breakplan.json"), "w", encoding="utf-8") as f:
            json.dump({"loss": a.loss, "assumptions_changed": A.changed(), "results": results,
                       "strengthened": hardened}, f, indent=1, default=str)
        inst, assm = instruments_rows(results, events, w)
        write_csv(os.path.join(a.out, "instruments_generated.csv"), inst)
        write_csv(os.path.join(a.out, "assumptions_generated.csv"), assm)
        print(f"wrote {a.out}/report.md, breakplan.json, instruments_generated.csv, assumptions_generated.csv")


if __name__ == "__main__":
    main()
