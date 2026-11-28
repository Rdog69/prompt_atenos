"""Deterministic world model for the Vireon case (Atenos challenge).

Everything that is money, capacity or a threshold is computed here, in code,
from the supplied CSVs. LLM actors only choose *reactions*; this module turns
those reactions into consequences. Standard library only.
"""
from __future__ import annotations

import csv
import datetime as dt
import os
import re
from dataclasses import dataclass, field

DATA_DIR = os.environ.get(
    "VIREON_DATA",
    os.path.join(os.path.dirname(__file__), "..", "vireon_data", "vireon-data"),
)
TODAY = dt.date(2026, 11, 23)  # case date from the README
COMMISSION = 0.23  # Harbor Ridge commission on list value (company_profile.csv)
REBATE_RATE = 0.03  # 3% of year-on-year quarterly volume growth (harbor_ridge_monthly.csv)

# Share of planned assembly hours still to do, by order status. ASSUMPTION:
# the data gives status but not progress; these are labelled defaults.
REMAINING_SHARE = {"in final assembly": 0.10, "in assembly": 0.50, "scheduled": 1.0}


def _load(name: str) -> list[dict]:
    with open(os.path.join(DATA_DIR, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _d(s: str) -> dt.date:
    return dt.date.fromisoformat(s[:10])


def _f(s: str) -> float:
    return float(s) if s not in ("", None) else 0.0


def eur(x: float) -> str:
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e6:
        return f"{sign}€{x/1e6:.2f}M"
    if x >= 1e3:
        return f"{sign}€{x/1e3:.0f}k"
    return f"{sign}€{x:.0f}"


# --------------------------------------------------------------------------
# Open US separator orders and the tariff response
# --------------------------------------------------------------------------
@dataclass
class Order:
    order_id: str
    customer_id: str
    customer: str
    segment: str
    list_value: float
    net_revenue: float
    cogs: float
    hours: float
    ship_date: dt.date
    status: str
    protection: bool
    service_contract_value: float = 0.0  # annual value of the customer's US service contract, if any
    service_renewal_date: dt.date | None = None  # next renewal not yet due (us_service_contract_renewals.csv)

    def margin(self, duty_rate: float, surcharge: float = 0.0, duty_share_borne: float = 1.0) -> float:
        """Euro margin. Duty is charged on list value (README); surcharge is
        added to revenue and, ASSUMPTION, carries no distributor commission.
        duty_share_borne < 1 models Vireon absorbing only part of the duty."""
        duty = duty_rate * self.list_value * duty_share_borne
        return self.net_revenue + surcharge * self.list_value - self.cogs - duty


@dataclass
class Reaction:
    """What one customer does after Vireon's move. Chosen by an actor (LLM or judge)."""
    action: str = "accept"  # accept | cancel | delay | share
    delay_weeks: int = 0
    share_of_surcharge_paid: float = 1.0  # for 'share': fraction of the surcharge the customer accepts
    drop_service_contract: bool = False
    reason: str = ""


MOVES = {
    "hold": "Hold US list prices and absorb the 15% duty in the margin.",
    "surcharge": "Add a tariff surcharge of 10% of list to all 11 open orders.",
    "targeted": "Honour the 4 price-protection requests; surcharge the other 7.",
    "share": "Offer every customer a 50/50 split of the extra duty (5% surcharge).",
}


def move_surcharge(move: str, order: Order) -> float:
    if move == "hold":
        return 0.0
    if move == "surcharge":
        return 0.10
    if move == "targeted":
        return 0.0 if order.protection else 0.10
    if move == "share":
        return 0.05
    raise ValueError(move)


def evaluate_move(world: "World", move: str, reactions: dict[str, Reaction] | None = None,
                  duty_rate: float = 0.15) -> dict:
    """Margin outcome of a tariff move given customer reactions (default: everyone accepts)."""
    reactions = reactions or {}
    rows, total_margin, lost_service = [], 0.0, 0.0
    for o in world.orders:
        r = reactions.get(o.customer_id, Reaction())
        s = move_surcharge(move, o)
        if r.action == "cancel":
            m = 0.0
        else:
            paid = s * (r.share_of_surcharge_paid if r.action == "share" else 1.0)
            m = o.margin(duty_rate, surcharge=paid)
        if r.drop_service_contract:
            lost_service += o.service_contract_value
        total_margin += m
        rows.append({"order": o.order_id, "customer": o.customer, "surcharge": s,
                     "reaction": r.action, "margin": m, "reason": r.reason})
    baseline_5 = sum(o.margin(0.05) for o in world.orders)
    return {
        "move": move,
        "description": MOVES[move],
        "equipment_margin": total_margin,
        "vs_margin_at_5pct_duty": total_margin - baseline_5,
        "service_value_at_risk_per_year": lost_service,
        "rows": rows,
    }


# --------------------------------------------------------------------------
# Brno capacity
# --------------------------------------------------------------------------
CHRISTMAS = (dt.date(2026, 12, 21), dt.date(2027, 1, 3))  # plant holiday window; the dip is measured from data below


def holiday_factor_from_data(w: "World") -> dict:
    """Brno's Christmas capacity relative to normal weeks, measured from the two past Christmases
    (weeks starting 22/23 and 29/30 Dec vs the three weeks before)."""
    rows = {r["week_start"]: _f(r["total_assembly_hours"]) for r in w.raw["brno_assembly_hours_weekly"]}
    ratios = []
    for hol, base in ((("2024-12-23", "2024-12-30"), ("2024-12-02", "2024-12-09", "2024-12-16")),
                      (("2025-12-22", "2025-12-29"), ("2025-12-01", "2025-12-08", "2025-12-15"))):
        h = sum(rows[d] for d in hol) / len(hol)
        b = sum(rows[d] for d in base) / len(base)
        ratios.append(h / b)
    return {"factor": sum(ratios) / len(ratios), "by_year": [round(r, 3) for r in ratios]}


def schedule_brno(orders: list[Order], hours_per_week, start: dt.date = TODAY,
                  delays: dict[str, int] | None = None, cancelled: set[str] | None = None,
                  remaining: dict[str, float] | None = None, holiday_factor: float = 1.0) -> list[dict]:
    """Earliest-due-date schedule of remaining assembly hours, integrated day by day.
    hours_per_week is a number, or a capacity timeline [(from_date, hours), ...] so a change in a later round
    only affects production from that date on (work already done stays done).
    holiday_factor < 1 reduces capacity inside the Christmas window.
    Returns finish date and slip (days late) per order."""
    delays, cancelled = delays or {}, cancelled or set()
    remaining = remaining or REMAINING_SHARE
    todo = [o for o in orders if o.customer_id not in cancelled]
    todo.sort(key=lambda o: o.ship_date + dt.timedelta(weeks=delays.get(o.customer_id, 0)))
    segs = sorted(hours_per_week) if isinstance(hours_per_week, (list, tuple)) else [(start, hours_per_week)]

    def per_day(d):
        h = segs[0][1]
        for since, hrs in segs:
            if since <= d:
                h = hrs
        return max(h, 1e-6) / 7.0
    day, carry, out = start, 0.0, []  # carry = hours available today not yet used
    for o in todo:
        need = o.hours * remaining.get(o.status, 1.0)
        while need > 1e-9:
            if carry <= 1e-9:
                f = holiday_factor if CHRISTMAS[0] <= day <= CHRISTMAS[1] else 1.0
                carry = per_day(day) * f
                day += dt.timedelta(days=1)
                if (day - start).days > 2000:
                    break
            used = min(carry, need)
            carry -= used
            need -= used
        finish = day
        due = o.ship_date + dt.timedelta(weeks=delays.get(o.customer_id, 0))
        out.append({"order": o.order_id, "customer": o.customer, "due": due, "finish": finish,
                    "slip_days": max(0, (finish - due).days)})
    return out


def brno_feasibility(w: "World", progress_final: float = 0.9, progress_in: float = 0.5,
                     holiday_factor: float = 0.576) -> dict:
    """P12: can Brno ship all open US orders on time? Exact day-by-day check across capacities."""
    remaining = {"in final assembly": 1 - progress_final, "in assembly": 1 - progress_in, "scheduled": 1.0}
    need = sum(o.hours * remaining.get(o.status, 1.0) for o in w.orders)
    rows = []
    for hpw in (400, 376, 368, 328, 300):
        s = schedule_brno(w.orders, hpw, remaining=remaining, holiday_factor=holiday_factor)
        late = [x for x in s if x["slip_days"] > 0]
        rows.append({"hours_per_week": hpw, "late_orders": len(late), "max_slip_days": max([x["slip_days"] for x in late], default=0),
                     "late": [(x["customer"], x["slip_days"]) for x in late]})
    lo, hi = 1, 600  # minimum weekly hours with zero late orders (binary search)
    while lo < hi:
        mid = (lo + hi) // 2
        if any(x["slip_days"] for x in schedule_brno(w.orders, mid, remaining=remaining, holiday_factor=holiday_factor)):
            lo = mid + 1
        else:
            hi = mid
    return {"remaining_hours": need, "planned_hours_total": sum(o.hours for o in w.orders),
            "min_hours_per_week_on_time": lo, "by_capacity": rows,
            "assumptions": {"progress_final_assembly": progress_final, "progress_in_assembly": progress_in,
                            "christmas_capacity_factor": holiday_factor, "christmas_window": [d.isoformat() for d in CHRISTMAS]}}


# --------------------------------------------------------------------------
# Instruments: re-read every indicator from raw data, compare with the register
# --------------------------------------------------------------------------
def _band(value: float, holding: str, weakened: str, not_holding: str) -> str:
    """Classify a reading using the register's own band text (e.g. 'below 10', '10 to 15', '400 or more')."""
    def match(rule: str) -> bool:
        rule = rule.strip()
        if rule.startswith("below"):
            return value < float(rule.split()[1])
        if rule.endswith("or more"):
            return value >= float(rule.split()[0])
        if " to " in rule:
            lo, hi = (float(x) for x in rule.split(" to "))
            return lo <= value < hi
        return False
    for name, rule in (("holding", holding), ("not holding", not_holding), ("weakened", weakened)):
        if match(rule):
            return name
    return "unclassified"


@dataclass
class InstrumentCheck:
    instrument_id: str
    question: str
    recorded_value: float | None
    recorded_at: str | None
    recorded_outcome: str | None
    latest_value: float
    latest_at: str
    latest_outcome: str
    evidence: str

    @property
    def stale(self) -> bool:
        return self.recorded_outcome is not None and self.recorded_outcome != self.latest_outcome


def _latest_raw(w: "World", inst_id: str) -> tuple[float, str, str]:
    if inst_id == "tariff-rate":
        rows = [r for r in w.raw["tariff_schedule"] if r["product_group"].startswith("Process equipment")
                and r["effective_from"] and _d(r["effective_from"]) <= TODAY]
        r = max(rows, key=lambda r: r["effective_from"])
        return _f(r["tariff_pct"]), r["effective_from"], "tariff_schedule.csv: " + r["note"]
    if inst_id == "brno-assembly-hours":
        rows = [r for r in w.raw["brno_assembly_hours_weekly"] if r["basis"] == "actual"]
        r = rows[-1]
        return _f(r["assembly_hours_us_orders"]), r["week_start"], \
            f"brno_assembly_hours_weekly.csv week {r['week_start']} (actual): {r['note'] or 'no note'}"
    if inst_id == "renewals":
        rows = [r for r in w.raw["us_service_renewals_quarterly"] if r["status"] == "complete"]
        r = rows[-1]
        return _f(r["renewal_rate_pct"]), r["quarter"], \
            f"us_service_renewals_quarterly.csv {r['quarter']}: {r['renewed_at_list_price']} of {r['contracts_due']}"
    if inst_id == "us-duty-rate":
        r = w.raw["us_duty_rate_eu_dosing_pumps_monthly"][-1]
        return _f(r["effective_duty_rate_pct"]), r["month"], "us_duty_rate_eu_dosing_pumps_monthly.csv"
    if inst_id == "tariffs-end-probability":
        r = w.raw["us_tariffs_end_probability_daily"][-1]
        return _f(r["probability_pct"]), r["date"], "us_tariffs_end_probability_daily.csv"
    if inst_id == "lost-on-price":
        rows = [r for r in w.raw["us_lost_deals_price_share_monthly"] if r["period_status"] == "closed"]
        r = rows[-1]
        return _f(r["price_share_pct"]), r["month"], \
            f"us_lost_deals_price_share_monthly.csv {r['month']} (trailing 12m {r['trailing_12m_price_share_pct']}%)"
    raise KeyError(inst_id)


def check_instruments(w: "World") -> list[InstrumentCheck]:
    out = []
    for inst in w.raw["instruments"]:
        iid = inst["instrument_id"]
        readings = [r for r in w.raw["instrument_readings"] if r["instrument_id"] == iid]
        last = max(readings, key=lambda r: r["read_at"]) if readings else None
        val, at, ev = _latest_raw(w, iid)
        out.append(InstrumentCheck(
            instrument_id=iid, question=inst["question"],
            recorded_value=_f(last["value"]) if last else None,
            recorded_at=last["read_at"] if last else None,
            recorded_outcome=last["outcome"] if last else None,
            latest_value=val, latest_at=at,
            latest_outcome=_band(val, inst["holding"], inst["weakened"], inst["not_holding"]),
            evidence=ev))
    return out


# --------------------------------------------------------------------------
# Spearhead market economics
# --------------------------------------------------------------------------
def market_growth(w: "World") -> dict:
    rows = {r["region"]: r for r in w.raw["dosing_pump_market_annual"] if r["year"] == "2026E"}
    out = {}
    for region in ("Southeast Asia", "United States"):
        r = rows[region]
        size, g = _f(r["dosing_pump_market_eur_m"]), _f(r["market_growth_pct"])
        out[region] = {"market_eur_m": size, "growth_pct": g, "added_demand_eur_m": size * g / 100,
                       "vireon_share_pct": _f(r["vireon_share_pct"])}
    return out


def rebate_exposure(w: "World", us_volume_growth_pct: float) -> dict:
    """Harbor Ridge rebate (paid from the international growth budget) if US
    equipment volume grows by the given % year on year for four quarters."""
    rows = [r for r in w.raw["harbor_ridge_monthly"] if r["period_status"] == "closed"][-12:]
    base = sum(_f(r["volume_at_constant_prices_eur"]) for r in rows)
    growth = base * us_volume_growth_pct / 100
    rebate = REBATE_RATE * max(0.0, growth)
    return {"trailing_12m_volume": base, "growth_pct": us_volume_growth_pct,
            "rebate_per_year": rebate, "share_of_6m_budget": rebate / 6e6}


def us_loss_reasons(w: "World", months: int = 12) -> dict:
    rows = [r for r in w.raw["deals_closed_monthly"] if r["market"] == "United States"
            and r["period_status"] != "month to date"][-months:]
    keys = ["lost_on_price", "lost_lead_time", "lost_technical_fit", "lost_incumbent_relationship", "lost_no_decision"]
    tot = {k: sum(int(_f(r[k])) for r in rows) for k in keys}
    lost = sum(int(_f(r["deals_lost"])) for r in rows)
    return {"months": f"{rows[0]['month']}..{rows[-1]['month']}", "deals_lost": lost,
            **{k: v for k, v in tot.items()}}


# --------------------------------------------------------------------------
# Incentives, follow-ups, information timing
# --------------------------------------------------------------------------
US_PATTERN = re.compile(r"\bUS\b|North America|Americas|Harbor Ridge|United States")
SEA_WORDS = ("southeast asia", "singapore", "jakarta", "ho chi minh")


def incentive_alignment(w: "World") -> list[dict]:
    """Tag each 2027 incentive component by which market it rewards.
    NOTE: the plan is dated December 2026, i.e. after the case date."""
    out = []
    for r in w.raw["incentive_plan_2027"]:
        raw = r["component"] + " " + r["terms"]
        t = raw.lower()
        rewards_us = bool(US_PATTERN.search(raw))
        sea = any(k in t for k in SEA_WORDS)
        penal_sea = sea and any(k in t for k in ("no commission", "does not count", "no new-market", "flat quotas"))
        out.append({"component": r["component"], "who": r["who"], "terms": r["terms"],
                    "pulls_toward": "US" if rewards_us and not penal_sea else ("away from SEA" if penal_sea else "neutral")})
    return out


def overdue_follow_ups(w: "World") -> list[dict]:
    return [r for r in w.raw["follow_ups"] if r["status"] != "done" and _d(r["due_on"]) < TODAY]


def price_losses_by_line(w: "World") -> dict:
    """US deals lost on price, by product line (us_pipeline_deals.csv)."""
    out: dict[str, int] = {}
    for r in w.raw["us_pipeline_deals"]:
        if r["outcome"] == "lost" and r["loss_reason"].lower() == "price":
            out[r["product_line"]] = out.get(r["product_line"], 0) + 1
    return {"by_line": out, "total": sum(out.values())}


def lost_on_price_reading(w: "World") -> dict:
    """The instrument's latest monthly reading vs its trailing-12-month value (is the move signal or noise?)."""
    rows = [r for r in w.raw["us_lost_deals_price_share_monthly"] if r["period_status"] == "closed"]
    r = rows[-1]
    mtd = [x for x in w.raw["us_lost_deals_price_share_monthly"] if x["period_status"] != "closed"]
    return {"month": r["month"], "lost_deals": int(_f(r["lost_deals"])), "lost_on_price": int(_f(r["lost_on_price"])),
            "share_pct": _f(r["price_share_pct"]), "trailing_12m_pct": _f(r["trailing_12m_price_share_pct"]),
            "month_to_date_pct": _f(mtd[-1]["price_share_pct"]) if mtd else None}


def brno_other_orders(w: "World") -> dict:
    """European (non-US) separator assembly hours at Brno before and after US orders moved in (Sep 2026)."""
    rows = w.raw["brno_assembly_hours_weekly"]
    before = [_f(r["assembly_hours_other_orders"]) for r in rows if "2026-06-01" <= r["week_start"] < "2026-09-01"]
    after = [_f(r["assembly_hours_other_orders"]) for r in rows if r["week_start"] >= "2026-10-01" and r["basis"] == "actual"]
    b, a = sum(before) / len(before), sum(after) / len(after)
    return {"other_hours_per_week_jun_aug": b, "other_hours_per_week_since_oct": a, "drop_pct": 100 * (1 - a / b)}


def unmonitored_assumptions(w: "World") -> list[dict]:
    """Load-bearing assumptions with no owner and/or no instrument watching them."""
    watched = {r["assumption_id"] for r in w.raw["instruments"]}
    out = []
    for r in w.raw["assumptions"]:
        if r["load_bearing"] == "yes" and (not r["owner"] or r["assumption_id"] not in watched):
            out.append({"assumption_id": r["assumption_id"], "decision_id": r["decision_id"], "statement": r["statement"],
                        "owner": r["owner"] or None, "has_instrument": r["assumption_id"] in watched})
    return out


def tariff_decision_timing(w: "World") -> dict:
    first = min(w.orders, key=lambda o: o.ship_date)
    return {"decision_meeting": "2026-10-26", "decision_outcome": "open", "tariff_effective": "2026-11-01",
            "first_order_ships": first.ship_date.isoformat(), "first_order_customer": first.customer,
            "first_order_asked_protection": first.protection,
            "days_from_case_date_to_first_ship": (first.ship_date - TODAY).days}


def assumption_conflicts(w: "World") -> list[dict]:
    """Register-wide scan: pairs of instruments, on different decisions, that watch the same quantity (the US duty
    rate) but are 'holding' on disjoint ranges, so no value of that quantity keeps both decisions' assumptions intact.
    Uses the register's own band text; 'same quantity' = the question names a duty/tariff rate (not a probability)."""
    deci = {r["assumption_id"]: r["decision_id"] for r in w.raw["assumptions"]}
    rate = [r for r in w.raw["instruments"] if re.search(r"duty|tariff", r["question"], re.I)
            and "probab" not in (r["unit"] + r["question"]).lower()]
    grid = [x / 2 for x in range(0, 201)]  # 0..100 in steps of 0.5
    held = {r["instrument_id"]: {x for x in grid if _band(x, r["holding"], r["weakened"], r["not_holding"]) == "holding"}
            for r in rate}
    out = []
    for i, a in enumerate(rate):
        for b in rate[i + 1:]:
            if deci[a["assumption_id"]] == deci[b["assumption_id"]]:
                continue
            if held[a["instrument_id"]] and held[b["instrument_id"]] and not (held[a["instrument_id"]] & held[b["instrument_id"]]):
                out.append({"a": a["instrument_id"], "a_decision": deci[a["assumption_id"]], "a_holding": a["holding"],
                            "b": b["instrument_id"], "b_decision": deci[b["assumption_id"]], "b_holding": b["holding"]})
    return out


def fx_since_order(w: "World") -> dict:
    """EUR/USD (real ECB data) at each open order's date vs the latest reading. The files give US list prices
    in euros but don't say which currency Vireon invoices in, so both readings are reported:
    euro invoicing -> the customer's dollar cost moved by the FX change;
    dollar invoicing -> Vireon's euro revenue moved the opposite way."""
    fx = [(r["TIME_PERIOD"], _f(r["OBS_VALUE"])) for r in w.raw["fx_usd_eur_ecb"]]
    latest_at, latest = fx[-1]
    ordered = {r["order_id"]: r["order_date"] for r in w.raw["us_separator_orders_open"]}
    rows = []
    for o in w.orders:
        at_order = [v for t, v in fx if t <= ordered[o.order_id]][-1]  # last ECB reading on or before the order date
        rows.append({"order_id": o.order_id, "customer": o.customer, "protection": o.protection,
                     "usd_per_eur_at_order": at_order, "usd_cost_change_pct": 100 * (latest / at_order - 1),
                     "eur_revenue_change_if_usd_priced_pct": 100 * (at_order / latest - 1)})
    prot = [r for r in rows if r["protection"]]
    return {"latest": latest, "latest_at": latest_at, "orders": rows,
            "protection_usd_cost_change_pct": sum(r["usd_cost_change_pct"] for r in prot) / len(prot),
            "all_usd_cost_change_pct": sum(r["usd_cost_change_pct"] for r in rows) / len(rows)}


def us_service_capacity(w: "World") -> dict:
    rows = [r for r in w.raw["headcount_monthly"] if r["country"] == "United States"]
    peak = max(int(_f(r["headcount_end_of_month"])) for r in rows)
    lapses: dict[str, int] = {}
    for r in w.raw["us_service_contract_renewals"]:
        if r["lapse_reason"].lower().startswith("asked for a discount"):
            lapses[r["quarter"]] = lapses.get(r["quarter"], 0) + 1
    return {"field_engineers_peak": peak, "field_engineers_now": int(_f(rows[-1]["headcount_end_of_month"])),
            "hiring_freeze": any("freeze" in r["note"].lower() for r in rows),
            "discount_then_lapse_by_quarter": lapses}


# --------------------------------------------------------------------------
# World
# --------------------------------------------------------------------------
@dataclass
class World:
    raw: dict = field(default_factory=dict)
    orders: list[Order] = field(default_factory=list)

    @classmethod
    def load(cls) -> "World":
        names = [n[:-4] for n in os.listdir(DATA_DIR) if n.endswith(".csv")]
        w = cls(raw={n: _load(n + ".csv") for n in names})
        service, renewal = {}, {}
        for r in w.raw["us_service_contract_renewals"]:
            service[r["customer_id"]] = _f(r["annual_value_eur"])  # latest row per customer wins
            if r["outcome"] == "not yet due" and _d(r["anniversary_date"]) >= TODAY:
                renewal[r["customer_id"]] = _d(r["anniversary_date"])
        for r in w.raw["us_separator_orders_open"]:
            w.orders.append(Order(
                order_id=r["order_id"], customer_id=r["customer_id"], customer=r["customer_name"],
                segment=r["segment"], list_value=_f(r["order_value_eur_list"]),
                net_revenue=_f(r["net_revenue_eur"]), cogs=_f(r["cost_of_goods_ex_duty_eur"]),
                hours=_f(r["assembly_hours_planned"]), ship_date=_d(r["planned_ship_date"]),
                status=r["status"], protection=r["price_protection_requested"].lower() == "yes",
                service_contract_value=service.get(r["customer_id"], 0.0),
                service_renewal_date=renewal.get(r["customer_id"])))
        return w

    def brno_capacity(self) -> dict:
        rows = self.raw["brno_assembly_hours_weekly"]
        actual = [r for r in rows if r["basis"] == "actual"]
        plan = [r for r in rows if r["basis"] == "plan"]
        return {"latest_actual": _f(actual[-1]["assembly_hours_us_orders"]), "latest_actual_week": actual[-1]["week_start"],
                "current_plan": _f(plan[-1]["assembly_hours_us_orders"]) if plan else None,
                "fitters_on_us_orders": int(_f((plan or actual)[-1]["fitters_on_us_orders"])),
                "threshold": 400.0}

    def tariff_exposure(self) -> dict:
        extra = sum((0.15 - 0.05) * o.list_value for o in self.orders)
        prot = [o for o in self.orders if o.protection]
        return {"orders": len(self.orders), "list_value": sum(o.list_value for o in self.orders),
                "extra_duty_if_prices_hold": extra,
                "protection_customers": len(prot), "protection_list_value": sum(o.list_value for o in prot),
                "extra_duty_on_protection_orders": sum(0.10 * o.list_value for o in prot),
                "protection_ship_dates": sorted(o.ship_date.isoformat() for o in prot),
                "margin_pct_at_5": 100 * sum(o.margin(0.05) for o in self.orders) / sum(o.net_revenue for o in self.orders),
                "margin_pct_at_15": 100 * sum(o.margin(0.15) for o in self.orders) / sum(o.net_revenue for o in self.orders)}
