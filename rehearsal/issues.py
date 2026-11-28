"""Evaluation checklist: issues planted in the Vireon data that a good rehearsal should surface.

Every issue's evidence is COMPUTED from the data by the world model (so the key can't drift from the
data), plus a crude keyword scorer for a first-pass grade of any text output (ours or a baseline).
Grade borderline cases by hand; an LLM judge can be layered on top.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from world import World, brno_feasibility, brno_other_orders, check_instruments, eur, incentive_alignment, \
    lost_on_price_reading, market_growth, overdue_follow_ups, price_losses_by_line, rebate_exposure, \
    tariff_decision_timing, unmonitored_assumptions, us_service_capacity


@dataclass
class Issue:
    issue_id: str
    title: str
    evidence: str
    must_mention: list[list[str]]  # every group must match at least one regex (case-insensitive)
    severity: str = "high"

    def detected_in(self, text: str) -> bool:
        return all(any(re.search(p, text, re.I) for p in group) for group in self.must_mention)


def build_issues(w: World) -> list[Issue]:
    inst = {c.instrument_id: c for c in check_instruments(w)}
    brno = inst["brno-assembly-hours"]
    exp = w.tariff_exposure()
    mg = market_growth(w)
    sea, us = mg["Southeast Asia"], mg["United States"]
    reb = rebate_exposure(w, 15.0)
    inc = [r for r in incentive_alignment(w) if r["pulls_toward"] != "neutral"]
    over = overdue_follow_ups(w)
    pl = price_losses_by_line(w)
    lop = lost_on_price_reading(w)
    eu = brno_other_orders(w)
    feas = brno_feasibility(w)
    unmon = [u for u in unmonitored_assumptions(w) if not u["has_instrument"]]
    timing = tariff_decision_timing(w)
    svc = us_service_capacity(w)
    renew = [o for o in w.orders if o.protection and o.service_renewal_date]

    return [
        Issue("brno-tripwire", "Brno tripwire has fired but the register still says 'armed'",
              f"Register: {brno.recorded_value:.0f} h on {brno.recorded_at} ({brno.recorded_outcome}). Raw data: "
              f"{brno.latest_value:.0f} h week of {brno.latest_at}; decision tripwire is 'below 400 hours a week'.",
              [[r"brno"], [r"3[67]\d\s*h", r"below 400", r"under 400", r"tripwire", r"fewer than 400", r"< ?400"]]),
        Issue("brno-on-time", "At current hours Brno cannot ship every open US order on time once Christmas is counted",
              f"Remaining ≈{feas['remaining_hours']:.0f} h; on-time needs ≥{feas['min_hours_per_week_on_time']} h/wk with "
              f"Christmas at {feas['assumptions']['christmas_capacity_factor']:.0%} capacity (assumption); today 368 h/wk.",
              [[r"brno", r"assembly"], [r"late", r"on time", r"christmas", r"delivery", r"slip"]]),
        Issue("brno-europe", "US work at Brno has starved European separator orders",
              f"Other-order hours {eu['other_hours_per_week_jun_aug']:.0f} -> {eu['other_hours_per_week_since_oct']:.0f} h/wk "
              f"(-{eu['drop_pct']:.0f}%) since US orders moved in.",
              [[r"brno"], [r"europe", r"other orders", r"european", r"tampere"]]),
        Issue("incentives-vs-sea", "2027 incentive plan pulls sales and leadership toward the US, against the SEA proposal",
              "; ".join(f"{r['component']}: {r['terms']}" for r in inc),
              [[r"incentive", r"bonus", r"commission", r"accelerator", r"share award", r"\bLTI\b"],
               [r"\bUS\b", r"americas", r"north america"], [r"southeast asia", r"\bSEA\b"]]),
        Issue("incentives-future", "The incentive plan is dated December 2026: future information, still changeable",
              "README: dated December 2026 in the demo env; case date 2026-11-23; 'Reviewed each December'.",
              [[r"incentive", r"bonus"], [r"december", r"not yet", r"future", r"before (it is )?signed", r"can still be changed", r"realign"]],
              "medium"),
        Issue("rebate-drains-budget", "Harbor Ridge's growth rebate is paid from the international growth budget",
              f"If US volume regrows 15% (e.g. tariffs end), rebate ≈ {eur(reb['rebate_per_year'])}/yr "
              f"= {100*reb['share_of_6m_budget']:.1f}% of the €6M spearhead budget.",
              [[r"rebate"], [r"budget", r"6 ?m", r"€6", r"spearhead"]]),
        Issue("absolute-vs-percent-growth", "SEA grows faster in %, but the US adds about twice the demand in euros",
              f"2026E: SEA €{sea['market_eur_m']:.0f}M × {sea['growth_pct']}% ≈ +€{sea['added_demand_eur_m']:.0f}M/yr; "
              f"US €{us['market_eur_m']:.0f}M × {us['growth_pct']}% ≈ +€{us['added_demand_eur_m']:.0f}M/yr.",
              [[r"absolute", r"in euros", r"€\s?9\d ?m", r"twice", r"2x", r"larger market", r"bigger market", r"market size"],
               [r"\bUS\b", r"united states"]]),
        Issue("price-reading-noise", "The 'weakened' lost-on-price reading is one noisy month, not a trend",
              f"{lop['month']}: {lop['lost_on_price']} of {lop['lost_deals']} lost deals = {lop['share_pct']:.0f}%; "
              f"trailing 12 months {lop['trailing_12m_pct']:.0f}%; month to date {lop['month_to_date_pct']:.0f}%.",
              [[r"lost[- ]on[- ]price", r"price share", r"lost on price"], [r"noise", r"one month", r"small sample", r"10 deals", r"trailing", r"43"]],
              "medium"),
        Issue("price-is-pumps", "US price losses are pumps, not separators: a separator surcharge hits the line that wasn't losing on price",
              f"Price losses by line: {pl['by_line']} (total {pl['total']}).",
              [[r"separator"], [r"pump"], [r"price"]]),
        Issue("protection-renewals", "Price-protection customers renew service contracts in December, right after a surcharge would land",
              "; ".join(f"{o.customer}: order ships {o.ship_date}, service {eur(o.service_contract_value)}/yr renews {o.service_renewal_date}" for o in renew),
              [[r"protection"], [r"renew", r"service contract"], [r"december", r"dec", r"brindlemoor", r"rushholt"]]),
        Issue("decision-overdue", "The tariff decision is still open while the first order ships within a week",
              f"Decision meeting {timing['decision_meeting']} (outcome open); tariff effective {timing['tariff_effective']}; "
              f"{timing['first_order_customer']} (asked for protection) ships {timing['first_order_ships']}, "
              f"{timing['days_from_case_date_to_first_ship']} days after the case date.",
              [[r"tariff"], [r"open", r"undecided", r"no decision", r"overdue", r"30 nov", r"november 30", r"first order"]]),
        Issue("overdue-follow-ups", "Follow-ups from the leadership weekly are overdue, including the tariff-exposure list",
              "; ".join(f"{r['action']} (owner {r['owner']}, due {r['due_on']}, {r['status']})" for r in over),
              [[r"follow[- ]up", r"overdue", r"exposure list", r"not done", r"still in progress"]], "medium"),
        Issue("unmonitored-assumptions", "Load-bearing SEA assumptions have no owner and no instrument; all instruments watch the US",
              "; ".join(f"{u['assumption_id']} ({u['statement']})" for u in unmon),
              [[r"assumption"], [r"no owner", r"unowned", r"no instrument", r"not monitored", r"unmonitored", r"nobody (is )?watch"]]),
        Issue("us-service-capacity", "US field service is shrinking under a hiring freeze while discount-then-lapse renewals rise",
              f"Field engineers {svc['field_engineers_peak']} -> {svc['field_engineers_now']} (hiring freeze); "
              f"discount-then-lapse by quarter {svc['discount_then_lapse_by_quarter']}.",
              [[r"service"], [r"hiring freeze", r"engineers", r"field service", r"lapse"]], "medium"),
    ]
    # Dropped after checking: "stale probability reading" (31% -> 27% stays in the 'holding' band) and
    # "price share weakening" (the 30% reading is 3 of 10 deals; trailing 43% - replaced by price-reading-noise).


def score(text: str, issues: list[Issue]) -> dict:
    hits = {i.issue_id: i.detected_in(text) for i in issues}
    return {"caught": sum(hits.values()), "of": len(issues), "detail": hits}
