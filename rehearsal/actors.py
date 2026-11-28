"""Actors for the coupled Vireon rehearsal (spearhead + US tariff response).

Each actor has:
  brief(w, st, A)  -> its role and interests, grounded in the data (with file citations)
  context(...)     -> what it can see this round (only revealed information)
  schema           -> the JSON it must return
  offline(ctx)     -> a rule-based fallback (tests, demo safety net)
  apply(...)       -> how code turns its reply into state changes (validated and clamped)
"""
from __future__ import annotations

import datetime as dt

import json
from dataclasses import dataclass
from typing import Callable

from assumptions import Assumptions
from econ import SPEARHEAD_MOVES, TARIFF_MOVES, State, ship_finish, shipped_customers, surcharge_for
from world import World, brno_feasibility, brno_other_orders, eur, price_losses_by_line, tariff_decision_timing, \
    us_service_capacity


def _price_mix(w: World) -> str:
    p = price_losses_by_line(w)
    b = p["by_line"]
    return (f"Of {p['total']} US deals lost on price since Dec 2024, {b.get('Dosing pumps', 0)} were dosing pumps, "
            f"{b.get('Process pumps', 0)} process pumps and only {b.get('Separators', 0)} separators (us_pipeline_deals.csv).")

COMMON_RULES = """You are one actor in a strategy rehearsal for Vireon, a fictional Finnish maker of pumps, dosing equipment and separators (about €520M revenue).
Rules:
- Act in your OWN interest as described. You are not here to help Vireon, and you may do nothing.
- Use only facts in YOUR ROLE and the SITUATION. Put anything you assume in "assumptions" (that field may contain guesses).
- In "evidence", cite the facts behind your choice (file names / figures given to you).
- Every number in "reason" or "evidence" must be copied from YOUR ROLE or SITUATION, or shown as a calculation with its
  inputs in the same sentence (e.g. "10% of €467k = €46.7k"). Put any estimate or guess in "assumptions" instead.
- Reply with ONE JSON object matching the schema. No prose outside JSON."""


def clamp(x, lo, hi, default):
    try:
        return max(lo, min(hi, float(x)))
    except (TypeError, ValueError):
        return default


@dataclass
class Actor:
    actor_id: str
    name: str
    side: str
    phase: int
    brief: Callable
    schema: str
    offline: Callable
    apply: Callable
    context: Callable | None = None  # (w, st, A, base) -> dict; default: base


PUBLIC_EVENT_CATEGORIES = {"tariff", "market", "pricing", "competitor", "marketing"}


def common_context(w: World, st: State, A: Assumptions, surprises: dict, side: str = "inside") -> dict:
    """What an actor can know. Inside actors (Vireon's own people) see internal events, every development
    and the full round history. Outside actors (customers, distributor, rivals, regulators) see only public
    events, public developments and what Vireon has announced; never internal plans, staffing or values."""
    recent = [e for e in w.raw["events_log"] if e["date"] >= "2026-08-01"]
    if side != "inside":
        recent = [e for e in recent if e["category"] in PUBLIC_EVENT_CATEGORIES]
    def dev_text(s):
        if st.incentives_aligned and surprises[s].get("text_if_aligned"):
            return surprises[s]["text_if_aligned"]
        return surprises[s]["text"]
    devs = [dev_text(s) for s in st.revealed if side == "inside" or surprises[s].get("public")]
    history = [r["summary"] if side == "inside" else r.get("public_summary", "") for r in st.log]
    # outsiders see the market decision, not Vireon's internal pay design
    public_spearhead = "sea" if (side != "inside" and st.spearhead == "sea_aligned") else st.spearhead
    return {
        "date": st.date.isoformat(), "round": st.round + 1,
        "vireon_decisions": {
            "spearhead_2027": "ADOPTED, budget committed: " + SPEARHEAD_MOVES[public_spearhead],
            "us_tariff_response": "ANNOUNCED to US customers: " + TARIFF_MOVES[st.tariff],
        },
        **({"incentives_realigned_by_vireon": st.incentives_aligned} if side == "inside" else {}),
        ("recent_events" if side == "inside" else "recent_public_events"):
            [f"{e['date']} [{e['category']}/{e['market'] or 'group'}] {e['event']}" for e in recent],
        "new_developments": devs,
        "previous_rounds": history,
    }


# ======================================================================== customers (one agent each)
def customer_actor(o) -> Actor:
    cid = o.customer_id

    def brief(w, st, A):
        return (f"You are {o.customer} ({o.segment}, {o.customer_id}), a US customer of Vireon via its distributor Harbor Ridge. "
                f"Your open order {o.order_id}: {eur(o.list_value)} list value, planned ship date {o.ship_date}"
                + (f" (you have delayed it {st.delays[cid]} weeks: it now ships {o.ship_date + dt.timedelta(weeks=st.delays[cid])})"
                   if st.delays.get(cid) else "") + ", status "
                f"'{o.status}' (us_separator_orders_open.csv). You {'asked Harbor Ridge for price protection' if o.protection else 'did not ask for price protection'}. "
                + (f"You hold a Vireon US lifecycle service contract worth {eur(o.service_contract_value)} a year"
                   + (f", up for renewal on {o.service_renewal_date} (us_service_contract_renewals.csv). " if o.service_renewal_date else ". ")
                   if o.service_contract_value else "You have no Vireon service contract. ")
                + "Several US service customers recently asked for a discount and let their contracts lapse when refused "
                  "(us_service_contract_renewals.csv). "
                + _price_mix(w) + " "
                + ("Water utilities run fixed budgets and formal procurement; changing supplier mid-order is slow. " if "Water" in o.segment
                   else "Food and beverage processors care most about uptime and delivery dates. ")
                + "A local US rival, Tallgrass Pump Works, offers 8-week lead times since May 2026 and pays no EU import tariff (events_log.csv).")

    def context(w, st, A, base):
        peers = [m for m in st.public_moves if m["segment"] == o.segment or m["big_account"]]
        sur = surcharge_for(o, st, A, ship_finish(w, st, A))  # the same ship date finance uses
        return base | {"your_surcharge_share_of_list": round(sur, 3), "your_surcharge_eur": round(sur * o.list_value),
                       "your_order_status": "shipped (delivered; it can no longer be cancelled or delayed)"
                       if cid in shipped_customers(w, st, A) else o.status, "already_cancelled": cid in st.cancelled,
                       "harbor_ridge_this_round": st.log_harbor,
                       "tallgrass_is_courting_you": cid in st.rival_targets,
                       "what_peer_customers_did": peers[-6:]}

    def offline(ctx):
        s = ctx["your_surcharge_share_of_list"]
        if ctx["already_cancelled"]:
            return {"action": "accept", "reason": "already gone", "evidence": "", "drop_service_contract": False}
        if ctx["your_order_status"].startswith("shipped"):
            return {"action": "accept", "reason": "order already delivered", "evidence": "", "drop_service_contract": False}
        peer_cancels = [p for p in ctx["what_peer_customers_did"] if p["action"] == "cancel"]
        if s > 0 and o.protection and ctx["tallgrass_is_courting_you"] and o.status == "scheduled":
            return {"action": "cancel", "drop_service_contract": True, "reason": "asked for protection, got a surcharge; rival offers 8 weeks",
                    "evidence": "price_protection_requested=yes; Tallgrass 8-week lead times"}
        if s > 0 and peer_cancels and ctx["tallgrass_is_courting_you"] and o.status == "scheduled":
            return {"action": "cancel", "drop_service_contract": False, "reason": "peers switched to Tallgrass",
                    "evidence": "peer cancellations"}
        if s > 0 and o.protection:
            return {"action": "share", "share_of_surcharge_paid": 0.5, "drop_service_contract": False,
                    "reason": "asked for protection; order already moving", "evidence": "price_protection_requested=yes"}
        if s > 0 and ctx["tallgrass_is_courting_you"]:
            return {"action": "delay", "delay_weeks": 4, "drop_service_contract": False, "reason": "comparing rival quote",
                    "evidence": "Tallgrass courting"}
        return {"action": "accept", "drop_service_contract": False, "reason": "surcharge tolerable or none", "evidence": ""}

    def apply(st, r, A, w):
        a = r.get("action", "accept")
        fx = []
        if cid in st.cancelled:
            return fx
        if a in ("cancel", "delay") and cid in shipped_customers(w, st, A):
            a = "accept"  # the order has already shipped: only the service contract is still in play
        if a == "cancel":
            st.cancelled.add(cid); fx.append(f"{o.customer} cancels {eur(o.list_value)}")
        elif a == "share":
            st.shares[cid] = clamp(r.get("share_of_surcharge_paid"), 0, 1, 0.5); fx.append(f"{o.customer} pays {st.shares[cid]:.0%} of surcharge")
        elif a == "delay":
            wk = int(clamp(r.get("delay_weeks"), 0, 12, 2)); st.delays[cid] = st.delays.get(cid, 0) + wk
            fx.append(f"{o.customer} delays {wk} weeks")
        if r.get("drop_service_contract") and o.service_contract_value and cid not in st.service_dropped:
            st.service_dropped.add(cid); fx.append(f"{o.customer} drops service contract {eur(o.service_contract_value)}/yr")
        if a in ("cancel", "delay", "share") or r.get("drop_service_contract"):
            st.public_moves.append({"round": st.round + 1, "customer": o.customer, "segment": o.segment, "action": a,
                                    "big_account": o.list_value >= 600_000, "reason": str(r.get("reason", ""))[:160]})
        return fx

    return Actor(f"customer:{cid}", o.customer, "outside", 2, brief,
                 '{"action": "accept|share|delay|cancel", "share_of_surcharge_paid": 0-1, "delay_weeks": int, '
                 '"drop_service_contract": bool, "reason": "...", "evidence": "...", "assumptions": "..."}',
                 offline, apply, context)


# ======================================================================== Harbor Ridge
def _harbor_brief(w, st, A):
    t = tariff_decision_timing(w)
    rebate_src = (", paid from Vireon's international growth budget under the 2027 plan"
                  if "incentive-plan" in st.revealed else "")
    return ("You are Harbor Ridge, Vireon's US distributor. You earn a 23% commission on list value (company_profile.csv) "
            f"and a 3% rebate on year-on-year US volume growth{rebate_src} (harbor_ridge_monthly.csv). "
            "US volume has fallen since the tariffs, so your rebate "
            "has mostly been zero. A surcharge earns you no commission and strains your customer relationships. Four of the "
            "eleven open separator customers asked YOU for price protection (events_log.csv, 2026-10-22). "
            + _price_mix(w) + f" Vireon's tariff decision has been open since its {t['decision_meeting']} meeting; the 15% tariff "
            f"applies from {t['tariff_effective']} and the first order ({t['first_order_customer']}) ships {t['first_order_ships']}. "
            "You care whether Vireon invests in the US or elsewhere. You may support, make your support conditional, or resist.")


def _harbor_offline(ctx):
    if ctx["vireon_decisions"]["us_tariff_response"].split(": ", 1)[1].startswith("Hold"):
        return {"stance": "support", "demand": {"type": "none"}, "message_to_vireon": "Holding prices keeps my accounts.",
                "reason": "volume", "evidence": "23% commission on list"}
    return {"stance": "conditional",
            "demand": {"type": "expedite", "customer_ids": ctx["scheduled_protection_customers"], "weeks_earlier": 3,
                       "text": "Ship my price-protection accounts 3 weeks earlier and I'll sell the surcharge."},
            "message_to_vireon": "I can carry the surcharge if delivery beats Tallgrass.",
            "reason": "protect volume and rebate", "evidence": "four customers asked for price protection"}


def _harbor_apply(st, r, A, w):
    st.harbor_stance = r.get("stance", "support") if r.get("stance") in ("support", "conditional", "resist") else "support"
    st.harbor_demand = r.get("demand") or {"type": "none"}
    st.log_harbor = {"stance": st.harbor_stance, "message": str(r.get("message_to_vireon", ""))[:200]}
    return [f"Harbor Ridge: {st.harbor_stance} ({st.harbor_demand.get('type', 'none')})"]


# ======================================================================== Tallgrass (US rival)
def _tallgrass_brief(w, st, A):
    return ("You are Tallgrass Pump Works, a US manufacturer competing with Vireon. You opened a second US plant in May 2026 and "
            "offer 8-week lead times; you pay no EU import tariff (events_log.csv). Local US makers raised list prices about "
            "1.5% (Jul 2025) and 2% (Mar 2026). You hear which Vireon customers are unhappy. Choose where to attack, or hold. "
            "Customer ids you may target: " + ", ".join(f"{o.customer_id} {o.customer}" for o in w.orders))


def _tallgrass_offline(ctx):
    if ctx["vireon_decisions"]["us_tariff_response"].split(": ", 1)[1].startswith("Hold"):
        return {"action": "hold", "customer_ids": [], "offer": "", "reason": "Vireon absorbed the tariff", "evidence": ""}
    return {"action": "target_customers", "customer_ids": ctx["unhappy_customers"] or ctx["protection_customers"],
            "offer": "8-week delivery, no tariff", "reason": "customers resisting the surcharge", "evidence": "8-week lead times"}


def _tallgrass_apply(st, r, A, w):
    act = r.get("action", "hold")
    ids = {o.customer_id for o in w.orders}
    if act in ("target_customers", "price_cut", "lead_time_push"):
        st.rival_targets |= {c for c in (r.get("customer_ids") or []) if c in ids}
        st.us_rival = "price_cut" if act == "price_cut" else "service_push"
    return [f"Tallgrass: {act} {sorted(st.rival_targets)}"]


# ======================================================================== SEA regional rival
def _sea_rival_brief(w, st, A):
    return ("You are a regional Southeast Asian pump maker. You opened a service centre in Ho Chi Minh City in February 2026 "
            "(events_log.csv). Vireon sells in SEA at par with local competitors (spearhead_market_comparison.csv). If Vireon "
            "pours money into your region you can cut price, push service and lead time, or hold.")


def _sea_rival_offline(ctx):
    if "Southeast Asia" in ctx["vireon_decisions"]["spearhead_2027"] and ctx["round"] >= 2:
        return {"action": "price_cut", "reason": "defend home market against a €6M push", "evidence": "HCMC service centre"}
    return {"action": "hold", "reason": "no threat yet", "evidence": ""}


def _sea_rival_apply(st, r, A, w):
    act = r.get("action", "hold")
    st.sea_rival = act if act in ("hold", "price_cut", "service_push") else "hold"
    return [f"SEA rival: {st.sea_rival}"]


# ======================================================================== SEA procurement regulator
def _regulator_brief(w, st, A):
    status = ("You opened a public consultation on local content for water-equipment tenders in an earlier round."
              if st.sea_consultation else "No consultation on local content is open.")
    return ("You represent public procurement authorities for water utilities in Vireon's SEA growth markets (Singapore, "
            "Indonesia, Vietnam). Many water customers are public utilities that buy through public procurement. "
            "Indonesia already applies domestic-content (TKDN) rules in government procurement (real-world context, not "
            "in the case files). You see only public information. Changing procurement rules normally takes a public "
            "consultation first. "
            f"{status} Choose one action: 'none', 'welcome' (you see benefits for local "
            "utilities), 'consultation' (open a public consultation on local-content requirements; nothing binding yet), or "
            "'adopt_rule' (adopt a binding rule; only possible if a consultation is already open). Base your choice on "
            "the facts you see, and say in 'assumptions' what would make you change it. Do not estimate the economic effect: "
            "the rehearsal computes it.")


def _regulator_offline(ctx):
    if "Southeast Asia" in ctx["vireon_decisions"]["spearhead_2027"] and ctx["round"] >= 2:
        return {"action": "consultation" if ctx["round"] == 2 else "adopt_rule",
                "reason": "public water tenders in Indonesia favour domestic content", "evidence": "TKDN",
                "assumptions": "offline scenario: consultation in round 2, rule in round 3"}
    return {"action": "none", "reason": "", "evidence": ""}


def _regulator_apply(st, r, A, w):
    a = str(r.get("action", "none")).lower()
    if a in ("adopt_rule", "local_content", "local_service"):  # older action names map to a rule
        if st.sea_consultation:
            st.sea_local_content_block = max(st.sea_local_content_block, A["local_content_block"])
            return [f"SEA regulator adopts a local-content rule (blocks {st.sea_local_content_block:.0%} of SEA growth: "
                    f"registry assumption local_content_block)"]
        st.sea_consultation = True  # a binding rule needs a consultation first
        return ["SEA regulator moves to restrict local content: a rule needs a consultation first, so it opens one (no effect yet)"]
    if a == "consultation":
        already = st.sea_consultation
        st.sea_consultation = True
        return [] if already else ["SEA regulator opens a public consultation on local content (no effect yet)"]
    return [f"SEA regulator: {a}"] if a == "welcome" else []


# ======================================================================== sales director (inside)
def _sales_brief(w, st, A):
    return ("You are Vireon's sales director. You wrote the November proposal to make Southeast Asia the 2027 spearhead market "
            "with the €6M budget (spearhead_budget.csv). Your pay follows whatever incentive plan is in force; if a new plan is "
            "announced in NEW DEVELOPMENTS, it applies to you from 2027, unless Vireon has realigned incentives. Decide how hard "
            "you will actually push each market (effort 0-1), and say what you will tell the leadership team.")


def _sales_offline(ctx):
    revealed = any("incentive plan" in d.lower() for d in ctx["new_developments"])
    if revealed and not ctx["incentives_realigned_by_vireon"]:
        return {"sea_effort": 0.33, "us_effort": 1.0, "recommendation": "Keep SEA on paper; my bonus is US bookings.",
                "reason": "60% of bonus on US bookings growth", "evidence": "incentive_plan_2027.csv; effort 0.33 = mean of live LLM runs (0.35, 0.30, 0.35, 0.30)"}
    return {"sea_effort": 1.0, "us_effort": 1.0, "recommendation": "Execute the plan as approved.", "reason": "", "evidence": ""}


def _sales_apply(st, r, A, w):
    st.sea_effort = clamp(r.get("sea_effort"), 0, 1, 1.0)
    st.us_effort = clamp(r.get("us_effort"), 0, 1, 1.0)
    return [f"Sales director effort: SEA {st.sea_effort:.0%}, US {st.us_effort:.0%}"]


# ======================================================================== SEA sales team (inside)
def _sea_team_brief(w, st, A):
    return ("You speak for Vireon's Singapore sales and service team (27 people, headcount_monthly.csv) and the candidates it "
            "must hire in Jakarta and Ho Chi Minh City (€2.5M of the plan is team expansion, spearhead_budget.csv). Your pay "
            "and the new hires' pay follow the incentive plan in force; only a plan announced in NEW DEVELOPMENTS changes it. "
            "Estimate what share of planned hires you can actually fill (0-1) and whether anyone leaves.")


def _sea_team_offline(ctx):
    revealed = any("incentive plan" in d.lower() for d in ctx["new_developments"])
    if revealed and not ctx["incentives_realigned_by_vireon"]:
        return {"hire_fill_rate": 0.38, "reason": "no commission for six months deters good sellers (0.38 = mean of live LLM runs 0.45, 0.30)",
                "evidence": "incentive_plan_2027.csv"}
    return {"hire_fill_rate": 1.0, "reason": "", "evidence": ""}


def _sea_team_apply(st, r, A, w):
    st.hire_fill = clamp(r.get("hire_fill_rate"), 0, 1, 1.0)
    return [f"SEA team fills {st.hire_fill:.0%} of planned hires"]


# ======================================================================== Brno (inside)
def _brno_brief(w, st, A):
    cap = w.brno_capacity()
    eu = brno_other_orders(w)
    f = brno_feasibility(w, A["progress_final_assembly"], A["progress_in_assembly"], A["christmas_capacity_factor"])
    return (f"You are Aino Niemi, COO, speaking for the Brno plant, which assembles all US separator orders. Latest actual: "
            f"{cap['latest_actual']:.0f} assembly hours a week for US orders (week {cap['latest_actual_week']}), plan "
            f"{cap['current_plan']:.0f}, after two fitters left in November (brno_assembly_hours_weekly.csv). The decision "
            f"'Assemble US separator orders in Brno' has a tripwire at 400 hours a week (decisions.csv). Since US work moved "
            f"in, European separator assembly fell from about {eu['other_hours_per_week_jun_aug']:.0f} to "
            f"{eu['other_hours_per_week_since_oct']:.0f} hours a week. The plant's own schedule check says shipping every open "
            f"US order on time needs at least {f['min_hours_per_week_on_time']} hours a week once the Christmas weeks are "
            f"counted. Say what weekly US capacity you can sustain until March, how much overtime you would offer, at what "
            f"cost per hour, and what it does to European orders.")


def _brno_offline(ctx):
    return {"hours_per_week": ctx["brno_hours_now"], "overtime_hours_per_week": 30 if ctx["expedite_requested"] else 0,
            "overtime_cost_per_hour_eur": 60, "position": "Some overtime, no new fitters before March.",
            "reason": "two fitters left", "evidence": "brno_assembly_hours_weekly.csv"}


def _brno_apply(st, r, A, w):
    st.brno_hours = clamp(r.get("hours_per_week"), 0, 600, st.brno_hours)
    st.offered_overtime = clamp(r.get("overtime_hours_per_week"), 0, 120, 0)
    st.overtime_cost = clamp(r.get("overtime_cost_per_hour_eur"), 20, 200, A["overtime_cost_per_hour"])
    return [f"Brno: {st.brno_hours:.0f} h/wk, offers {st.offered_overtime:.0f} h/wk overtime at €{st.overtime_cost:.0f}/h"]


SCHEMAS = {
    "harbor_ridge": '{"stance": "support|conditional|resist", "demand": {"type": "none|expedite|cost_share", "customer_ids": ["C0045"], '
                    '"weeks_earlier": int, "vireon_share_of_concession": 0-1, "text": "..."}, "message_to_vireon": "...", '
                    '"reason": "...", "evidence": "...", "assumptions": "..."}',
    "tallgrass": '{"action": "hold|target_customers|price_cut|lead_time_push", "customer_ids": ["C0045"], "offer": "...", '
                 '"reason": "...", "evidence": "...", "assumptions": "..."}',
    "sea_rival": '{"action": "hold|price_cut|service_push", "reason": "...", "evidence": "...", "assumptions": "..."}',
    "sea_regulator": '{"action": "none|welcome|consultation|adopt_rule", "reason": "...", '
                     '"evidence": "...", "assumptions": "..."}',
    "sales_director": '{"sea_effort": 0-1, "us_effort": 0-1, "recommendation": "...", "reason": "...", "evidence": "...", "assumptions": "..."}',
    "sea_team": '{"hire_fill_rate": 0-1, "reason": "...", "evidence": "...", "assumptions": "..."}',
    "brno": '{"hours_per_week": int, "overtime_hours_per_week": int, "overtime_cost_per_hour_eur": number, "position": "...", '
            '"reason": "...", "evidence": "...", "assumptions": "..."}',
}


def build_actors(w: World) -> dict[str, Actor]:
    acts = {
        "harbor_ridge": Actor("harbor_ridge", "Harbor Ridge (US distributor)", "outside", 1, _harbor_brief, SCHEMAS["harbor_ridge"], _harbor_offline, _harbor_apply),
        "tallgrass": Actor("tallgrass", "Tallgrass Pump Works (US rival)", "outside", 1, _tallgrass_brief, SCHEMAS["tallgrass"], _tallgrass_offline, _tallgrass_apply),
        "sea_rival": Actor("sea_rival", "Regional SEA pump maker", "outside", 1, _sea_rival_brief, SCHEMAS["sea_rival"], _sea_rival_offline, _sea_rival_apply),
        "sea_regulator": Actor("sea_regulator", "SEA public procurement", "outside", 1, _regulator_brief, SCHEMAS["sea_regulator"], _regulator_offline, _regulator_apply),
        "sales_director": Actor("sales_director", "Sales director", "inside", 1, _sales_brief, SCHEMAS["sales_director"], _sales_offline, _sales_apply),
        "sea_team": Actor("sea_team", "SEA sales team", "inside", 1, _sea_team_brief, SCHEMAS["sea_team"], _sea_team_offline, _sea_team_apply),
        "brno": Actor("brno", "Brno plant / COO", "inside", 3, _brno_brief, SCHEMAS["brno"], _brno_offline, _brno_apply),
    }
    for o in w.orders:
        a = customer_actor(o)
        acts[a.actor_id] = a
    return acts


def system_prompt(actor: Actor, w: World, st: State, A: Assumptions) -> str:
    return COMMON_RULES + "\n\nYOUR ROLE:\n" + actor.brief(w, st, A) + "\n\nJSON SCHEMA:\n" + actor.schema


def dumps(x) -> str:
    return json.dumps(x, indent=1, default=str, ensure_ascii=False)
