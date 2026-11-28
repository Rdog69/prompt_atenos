"""Coupled economics: the US tariff response and the 2027 spearhead decision.

All consequences are computed here. Actors only set the state fields they
control (reactions, effort, rival moves); every conversion from a reaction to
euros goes through a labelled number in assumptions.py.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field

from assumptions import Assumptions
from world import TODAY, World, market_growth, rebate_exposure, schedule_brno

TARIFF_MOVES = {
    "hold": "Hold US list prices and absorb the 15% duty in the margin.",
    "surcharge": "Add a tariff surcharge of 10% of list to all 11 open US separator orders.",
    "targeted": "Honour the 4 price-protection requests; surcharge the other 7.",
    "share": "Offer every customer a 50/50 split of the extra duty (5% surcharge).",
    "us_assembly": "Hold US list prices; open a US final-assembly cell (partner or 3PL site, ~10 weeks) and move the "
                   "scheduled orders that ship late enough to it.",
}
SPEARHEAD_MOVES = {
    "sea": "Put the full €6M 2027 spearhead budget into Southeast Asia (the sales director's proposal).",
    "us": "Put the full €6M into the US instead.",
    "split": "Split the budget €3M Southeast Asia / €3M US.",
    "sea_aligned": "Southeast Asia, and realign the 2027 incentive plan so SEA bookings count for bonuses and share awards.",
}
ALLOC = {"sea": (6.0, 0.0), "us": (0.0, 6.0), "split": (3.0, 3.0), "sea_aligned": (6.0, 0.0)}


@dataclass
class State:
    spearhead: str
    tariff: str
    round: int = 0
    date: dt.date = TODAY
    revealed: list[str] = field(default_factory=list)
    # tariff side
    cancelled: set[str] = field(default_factory=set)
    service_dropped: set[str] = field(default_factory=set)
    shares: dict[str, float] = field(default_factory=dict)
    delays: dict[str, int] = field(default_factory=dict)
    promised: set[str] = field(default_factory=set)
    concession: dict[str, float] = field(default_factory=dict)
    brno_hours: float = 368.0
    overtime_hours: float = 0.0
    overtime_cost: float = 60.0
    harbor_stance: str = "support"
    harbor_demand: dict = field(default_factory=lambda: {"type": "none"})
    log_harbor: dict | None = None
    offered_overtime: float = 0.0
    us_rival: str = "hold"
    rival_targets: set[str] = field(default_factory=set)
    public_moves: list[dict] = field(default_factory=list)  # visible customer moves (for contagion)
    capacity_log: list[tuple] = field(default_factory=list)  # [(from_date, Brno h/week)] for rounds already played
    # the tariff response in force over time: earlier responses as [(from_date or None, response)], the current one
    # since tariff_since (None = since the case date). Orders keep the terms in force when they ship.
    tariff_log: list[tuple] = field(default_factory=list)
    tariff_since: dt.date | None = None
    # spearhead side
    sea_effort: float = 1.0
    us_effort: float = 1.0
    hire_fill: float = 1.0
    incentives_aligned: bool = False
    reserve_m: float = 0.0
    sea_rival: str = "hold"
    sea_local_content_block: float = 0.0
    sea_consultation: bool = False     # a public consultation on SEA local content is open (needed before a rule)
    log: list[dict] = field(default_factory=list)

    def tariffs_ended(self) -> bool:
        return "tariff-deal" in self.revealed

    def set_tariff(self, move: str) -> None:
        """Leadership switches the tariff response on this round's date. Orders that ship before it keep the old
        terms, and a US assembly cell starts its ramp-up from this date, not from the case date."""
        if move == self.tariff:
            return
        self.tariff_log.append((self.tariff_since, self.tariff))
        self.tariff, self.tariff_since = move, self.date


def tariff_at(st: State, day: dt.date) -> str:
    """The tariff response in force on `day`: the latest one adopted on or before it (the first one if earlier)."""
    segs = list(st.tariff_log) + [(st.tariff_since, st.tariff)]
    cur = segs[0][1]
    for start, move in segs:
        if start is None or start <= day:
            cur = move
    return cur


# ---------------------------------------------------------------- tariff side
def effective_ship_date(o, st: State, finish: dict | None = None) -> dt.date:
    """When the order actually ships: the planned date plus any delay the customer asked for (weeks, as in
    schedule_brno), or later if Brno can't finish it by then. `finish` maps order_id -> Brno finish date
    (ship_finish()); without it only customer delays count."""
    due = o.ship_date + dt.timedelta(weeks=max(0, st.delays.get(o.customer_id, 0)))
    done = (finish or {}).get(o.order_id)
    return max(due, done) if done else due


def duty_rate(o, st: State, A: Assumptions, finish: dict | None = None) -> float:
    if st.tariffs_ended() and effective_ship_date(o, st, finish) >= dt.date(2027, 2, 1):
        return A["tariff_deal_duty"]
    return 0.15


def surcharge_for(o, st: State, A: Assumptions, finish: dict | None = None) -> float:
    """The surcharge an order pays: set by the response in force when it ships, so a later switch never reprices an
    order that has already left (Astra's review: switching on 15 Dec added €111k to two shipped orders)."""
    terms = tariff_at(st, effective_ship_date(o, st, finish))
    base = {"hold": 0.0, "surcharge": A["surcharge_full"], "share": A["surcharge_share"],
            "targeted": 0.0 if o.protection else A["surcharge_full"], "us_assembly": 0.0}[terms]
    cap = max(0.0, duty_rate(o, st, A, finish) - 0.05)  # a tariff surcharge only passes through duty above the old 5%
    return min(base, cap) * (1 - st.concession.get(o.customer_id, 0.0))


def us_movable(w: World, st: State, A: Assumptions) -> set[str]:
    """Orders a US final-assembly cell can take: still 'scheduled' and shipping at least the buffer after the cell opens.
    The ramp-up starts when leadership commits to it (tariff_since), so choosing it late recovers less."""
    if st.tariff != "us_assembly":
        return set()
    opens = (st.tariff_since or TODAY) + dt.timedelta(weeks=A["us_assembly_ramp_weeks"] + A["us_assembly_buffer_weeks"])
    return {o.order_id for o in w.orders if o.status == "scheduled" and o.ship_date >= opens}


def us_extra_cost(o, A: Assumptions) -> float:
    return o.hours * A["us_hours_factor"] * A["us_hour_premium_eur"] + o.cogs * A["kit_logistics_share"]


def ship_finish(w: World, st: State, A: Assumptions) -> dict:
    """order_id -> the date Brno finishes it, on the capacity timeline (orders moved to a US cell are not in it).
    Past production is fixed by the timeline, so duty on orders already shipped doesn't change later."""
    return {s["order"]: s["finish"] for s in capacity_check(w, st, A)["schedule"]}


def tariff_pnl(w: World, st: State, A: Assumptions, finish: dict | None = None) -> dict:
    margin = 0.0
    moved = us_movable(w, st, A)
    finish = ship_finish(w, st, A) if finish is None else finish
    for o in w.orders:
        if o.customer_id in st.cancelled:
            continue
        if o.order_id in moved:  # assembled in the US: duty only on the imported share, extra US cost
            margin += (o.net_revenue - o.cogs - us_extra_cost(o, A)
                       - duty_rate(o, st, A, finish) * (1 - A["us_value_add_share"]) * o.list_value)
            continue
        paid = surcharge_for(o, st, A, finish) * st.shares.get(o.customer_id, 1.0)
        margin += o.margin(duty_rate(o, st, A, finish), surcharge=paid * (1 - A["surcharge_commission"]))
    ot = st.overtime_hours * st.overtime_cost * 17.6
    lost_service = sum(o.service_contract_value for o in w.orders if o.customer_id in st.service_dropped)
    return {"equipment_margin": margin, "overtime_cost": ot,
            "service_revenue_lost_per_year": lost_service,
            "service_margin_lost_horizon": lost_service * A["us_service_margin"] * A["horizon_years"]}


def capacity_timeline(st: State) -> list[tuple]:
    """Brno hours per week over time: what earlier rounds ran at, then the current hours from this round's date."""
    return list(st.capacity_log) + [(st.date, st.brno_hours + st.overtime_hours)]


def shipped_customers(w: World, st: State, A: Assumptions) -> set[str]:
    """Customers whose order has left Brno by the current round's date (finished and due), so it can no longer be
    cancelled or delayed."""
    if st.date <= TODAY:
        return set()
    cust = {o.order_id: o.customer_id for o in w.orders}
    return {cust[s["order"]] for s in capacity_check(w, st, A)["schedule"] if max(s["finish"], s["due"]) < st.date}


def capacity_check(w: World, st: State, A: Assumptions) -> dict:
    remaining = {"in final assembly": 1 - A["progress_final_assembly"], "in assembly": 1 - A["progress_in_assembly"],
                 "scheduled": 1.0}
    moved = {o.customer_id for o in w.orders if o.order_id in us_movable(w, st, A)}  # leave Brno's schedule
    sched = schedule_brno(w.orders, capacity_timeline(st), delays=st.delays,
                          cancelled=st.cancelled | moved, remaining=remaining, holiday_factor=A["christmas_capacity_factor"])
    cust = {o.order_id: o.customer_id for o in w.orders}
    late = [s for s in sched if s["slip_days"] > 0]
    return {"hours_per_week": st.brno_hours + st.overtime_hours, "late": late, "schedule": sched,
            "broken_promises": [s for s in late if cust[s["order"]] in st.promised]}


# ---------------------------------------------------------------- spearhead side
def spearhead_value(w: World, st: State, A: Assumptions) -> dict:
    mg = market_growth(w)
    sea_m, us_m = ALLOC[st.spearhead]
    sea_m = max(0.0, sea_m - st.reserve_m)
    us_reserve = st.reserve_m if st.tariffs_ended() else 0.0  # the reserve is only deployed if tariffs end
    us_m += us_reserve
    rebate = rebate_exposure(w, A["us_volume_rebound_pct"])["rebate_per_year"] / 1e6 if st.tariffs_ended() else 0.0
    budget = sea_m + us_m
    scale = max(0.0, (budget - rebate) / budget) if budget else 0.0  # rebate is paid from the same budget
    sea_m, us_m = sea_m * scale, us_m * scale

    team = A["sea_team_share_of_budget"]
    hire_fill = max(0.0, st.hire_fill - (A["poached_hire_loss"] if "sea-hire-poached" in st.revealed else 0.0))
    sea_eff = sea_m * (team * hire_fill + (1 - team)) * st.sea_effort
    rival_f = {"hold": 1.0, "price_cut": A["rival_price_cut_factor"], "service_push": A["rival_service_push_factor"]}
    sea_pp = sea_eff * A["share_gain_pp_per_m_sea"] * rival_f.get(st.sea_rival, 1.0) * (1 - st.sea_local_content_block)

    lost_accounts = len(st.cancelled | st.service_dropped)
    harbor_against = st.harbor_stance == "resist" or "harbor-rival-line" in st.revealed
    relationship = max(0.0, 1 - A["us_relationship_loss_per_lost_account"] * lost_accounts
                       - (A["harbor_resist_penalty"] if harbor_against else 0.0))
    us_gain = A["share_gain_pp_per_m_us"] * (A["us_gain_multiplier_no_tariff"] if st.tariffs_ended() else 1.0)
    us_pp = us_m * st.us_effort * us_gain * rival_f.get(st.us_rival, 1.0) * relationship

    sea_size = mg["Southeast Asia"]["market_eur_m"] * (1 + mg["Southeast Asia"]["growth_pct"] / 100)
    us_size = mg["United States"]["market_eur_m"] * (1 + mg["United States"]["growth_pct"] / 100)
    us_margin = A["us_gross_margin_no_tariff"] if st.tariffs_ended() else A["us_gross_margin_tariff"]
    sea_rev, us_rev = sea_pp / 100 * sea_size * 1e6, us_pp / 100 * us_size * 1e6
    return {"sea_spend_m": sea_m, "us_spend_m": us_m, "rebate_drain_m": rebate if budget else 0.0,
            "sea_effective_m": sea_eff, "us_relationship": relationship,
            "sea_share_gain_pp": sea_pp, "us_share_gain_pp": us_pp,
            "sea_revenue_2027": sea_rev, "us_revenue_2027": us_rev,
            "margin_gain_2027": sea_rev * A["sea_gross_margin"] + us_rev * us_margin}


def us_assembly_pnl(w: World, st: State, A: Assumptions) -> dict:
    """Unit economics and 'what would have to be true' for US final assembly (order-level approach from Abdo's
    us_assembly.py). On duty alone it loses money per order; what it buys is Brno capacity."""
    probe = State(spearhead=st.spearhead, tariff="us_assembly", revealed=list(st.revealed))
    moved = [o for o in w.orders if o.order_id in us_movable(w, probe, A)]
    n = max(1, len(moved))
    saved = sum(0.15 * A["us_value_add_share"] * o.list_value for o in moved) / n
    extra = sum(us_extra_cost(o, A) for o in moved) / n
    lv = sum(o.list_value for o in moved) / n
    hrs = sum(o.hours * A["us_hours_factor"] for o in moved) / n
    kit = sum(o.cogs * A["kit_logistics_share"] for o in moved) / n
    hold = State(spearhead=st.spearhead, tariff="hold", brno_hours=w.brno_capacity()["latest_actual"])
    usa = State(spearhead=st.spearhead, tariff="us_assembly", brno_hours=w.brno_capacity()["latest_actual"])
    late = {}
    for name, s_ in (("hold", hold), ("us_assembly", usa)):
        for hours in (w.brno_capacity()["latest_actual"], w.brno_capacity()["latest_actual"] - A["fitter_loss_hours"]):
            s_.brno_hours = hours
            lt = capacity_check(w, s_, A)["late"]
            late[(name, hours)] = (len(lt), max((x["slip_days"] for x in lt), default=0))
    return {"active": st.tariff == "us_assembly", "moved": [o.order_id for o in moved],
            "first_moved_ship": min((o.ship_date for o in moved), default=None),
            "duty_saved_per_order": saved, "extra_cost_per_order": extra,
            "va_needed": extra / (0.15 * lv) if lv else None,
            "max_premium_eur_per_h": (0.15 * A["us_value_add_share"] * lv - kit) / hrs if hrs else None,
            "setup": A["us_assembly_setup_eur"], "late": late,
            "net": -A["us_assembly_setup_eur"] if st.tariff == "us_assembly" else 0.0}


def evaluate(w: World, st: State, A: Assumptions) -> dict:
    c = capacity_check(w, st, A)
    t, s = tariff_pnl(w, st, A, {x["order"]: x["finish"] for x in c["schedule"]}), spearhead_value(w, st, A)
    setup = A["us_assembly_setup_eur"] if st.tariff == "us_assembly" else 0.0  # moved orders are priced in tariff_pnl
    value = t["equipment_margin"] - t["overtime_cost"] - t["service_margin_lost_horizon"] + s["margin_gain_2027"] - setup
    return {"value": value, "tariff": t, "spearhead": s, "capacity": c,
            "lost_accounts": sorted(st.cancelled | st.service_dropped)}


def required_effectiveness_ratio(w: World, A: Assumptions, p_tariffs_end: float) -> float:
    """'What would have to be true': how many times more share points per euro the SEA spend
    must buy than the US spend for SEA to win, given P(tariffs end). Uses only market sizes and
    margins from the data plus the labelled no-tariff assumptions; independent of the invented
    absolute share-gain rates."""
    mg = market_growth(w)
    sea_size = mg["Southeast Asia"]["market_eur_m"] * (1 + mg["Southeast Asia"]["growth_pct"] / 100)
    us_size = mg["United States"]["market_eur_m"] * (1 + mg["United States"]["growth_pct"] / 100)
    sea_factor = A["sea_gross_margin"] * sea_size
    us_factor = us_size * ((1 - p_tariffs_end) * A["us_gross_margin_tariff"]
                           + p_tariffs_end * A["us_gain_multiplier_no_tariff"] * A["us_gross_margin_no_tariff"])
    return us_factor / sea_factor


def breakeven_tariff_end(w: World, A: Assumptions) -> dict:
    """Probability of tariffs ending at which US beats SEA on 2027 spearhead margin, all else default.
    Answers 'what would have to be true for the decision to flip?'."""
    def val(move, ended):
        st = State(spearhead=move, tariff="hold", revealed=["tariff-deal"] if ended else [])
        return spearhead_value(w, st, A)["margin_gain_2027"]
    sea_on, sea_off = val("sea", False), val("sea", True)
    us_on, us_off = val("us", False), val("us", True)
    # p*us_off + (1-p)*us_on = p*sea_off + (1-p)*sea_on
    denom = (us_off - us_on) - (sea_off - sea_on)
    p = (sea_on - us_on) / denom if denom else None
    return {"sea_if_tariffs_stay": sea_on, "sea_if_tariffs_end": sea_off,
            "us_if_tariffs_stay": us_on, "us_if_tariffs_end": us_off,
            "breakeven_probability": p}


def late_realignment_cost(w: World, A: Assumptions, weeks_late: float) -> dict:
    """What it costs to realign the 2027 pay plan `weeks_late` weeks after it takes effect instead of before it's
    signed. A modelled estimate, separate from plan values: for those weeks SEA sales effort runs at the level the AI
    sales directors chose under the drafted plan (sea_effort_misaligned), and the SEA share gain accrues evenly over
    2027. Effort only: hires lost during the gap (SEA new hires get no commission for six months) would add to it."""
    st = State(spearhead="sea_aligned", tariff="hold", incentives_aligned=True)
    s = spearhead_value(w, st, A)
    sea_margin_per_year = s["sea_revenue_2027"] * A["sea_gross_margin"]
    lost_share = (weeks_late / 52.0) * (1 - A["sea_effort_misaligned"])
    return {"weeks_late": weeks_late, "sea_margin_full_effort": sea_margin_per_year,
            "cost": sea_margin_per_year * lost_share, "per_week": sea_margin_per_year * (1 - A["sea_effort_misaligned"]) / 52.0,
            "effort_during_gap": A["sea_effort_misaligned"]}
