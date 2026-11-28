"""Evaluation checklist: issues planted in the Vireon data that a good rehearsal should surface.

Every issue's evidence is COMPUTED from the data by the world model (so the key can't drift from the
data), plus a crude keyword scorer for a first-pass grade of any text output (ours or a baseline).
Grade borderline cases by hand; an LLM judge can be layered on top.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from world import World, assumption_conflicts, brno_feasibility, brno_other_orders, check_instruments, eur, incentive_alignment, \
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
    feas368 = next(r for r in feas["by_capacity"] if r["hours_per_week"] == 368)
    feas328 = next(r for r in feas["by_capacity"] if r["hours_per_week"] == 328)
    unmon = [u for u in unmonitored_assumptions(w) if not u["has_instrument"]]
    timing = tariff_decision_timing(w)
    svc = us_service_capacity(w)
    renew = [o for o in w.orders if o.protection and o.service_renewal_date]
    renew_dec = next(r for r in w.raw["decisions"] if r["decision_id"] == "renew-service-contracts")
    sea_rows = [r for r in w.raw["deals_closed_monthly"] if r["market"] == "Southeast Asia" and r["period_status"] != "month to date"][-12:]
    sea_loss = {"lost_incumbent_relationship": sum(int(r["lost_incumbent_relationship"]) for r in sea_rows),
                "total": sum(int(r["deals_lost"]) for r in sea_rows)}
    us_mk = [r for r in w.raw["dosing_pump_market_annual"] if r["region"] == "United States"]
    us_hist = [float(r["vireon_share_pct"]) for r in us_mk]
    us_rev = [float(r["vireon_dosing_pump_net_revenue_eur_m"]) for r in us_mk]
    from assumptions import Assumptions
    from econ import required_effectiveness_ratio
    ratio = [required_effectiveness_ratio(w, Assumptions(), p) for p in (0.0, 0.27)]

    out = [
        Issue("brno-tripwire", "Brno tripwire has fired but the register still says 'armed'",
              f"Register: {brno.recorded_value:.0f} h on {brno.recorded_at} ({brno.recorded_outcome}). Raw data: "
              f"{brno.latest_value:.0f} h week of {brno.latest_at}; decision tripwire is 'below 400 hours a week'.",
              [[r"brno"], [r"3[67]\d\s*h", r"below 400", r"under 400", r"tripwire", r"fewer than 400", r"< ?400"]]),
        Issue("brno-on-time", "Brno is borderline: at today's hours the last order ships late once Christmas is counted",
              f"Remaining ≈{feas['remaining_hours']:.0f} h; on time needs ≥{feas['min_hours_per_week_on_time']} h/wk with "
              f"Christmas at {feas['assumptions']['christmas_capacity_factor']:.0%} of a normal week (measured from Dec 2024/2025); "
              f"today 368 h/wk actual ({feas368['late_orders']} late, +{feas368['max_slip_days']}d), 376 planned; one more fitter "
              f"leaving (328 h/wk) makes {feas328['late_orders']} late, worst +{feas328['max_slip_days']}d.",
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
              "Price losses by line: " + ", ".join(f"{k} {v}" for k, v in pl["by_line"].items()) + f" (total {pl['total']}).",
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
        Issue("renewal-tripwire-no-action", "The service-renewal tripwire fired and the decision was left unchanged",
              f"decisions.csv renew-service-contracts: tripwire '{renew_dec['tripwire']}', status '{renew_dec['tripwire_status_2026_11_23']}', "
              f"decision still '{renew_dec['status']}'; the follow-up to call the lapsed accounts is overdue.",
              [[r"renew"], [r"tripwire", r"84", r"below 90", r"under 90"], [r"no action", r"unchanged", r"not revisited", r"still adopted", r"ignored", r"overdue"]],
              "medium"),
        Issue("sea-incumbent-rival", "The SEA rival already has a service centre where the plan hires, and SEA losses are mostly to incumbents",
              f"events_log: regional pump maker opened a service centre in Ho Chi Minh City (2026-02); €2.5M of the plan is team "
              f"expansion incl. Ho Chi Minh City; SEA losses last 12 months: {sea_loss['lost_incumbent_relationship']} of "
              f"{sea_loss['total']} to incumbent relationships (largest reason).",
              [[r"ho chi minh", r"hcmc", r"service cent"], [r"rival", r"competitor", r"incumbent"]], "medium"),
        Issue("us-erosion-predates-tariff", "US share erosion started before the 2026 separator tariff",
              f"US dosing-pump share {us_hist[0]} -> {us_hist[-1]} (2024 -> 2026E); revenue €{us_rev[1]}M -> €{us_rev[-1]}M "
              f"(2025 -> 2026E); the 12% pump surcharge has applied since Oct 2025.",
              [[r"share"], [r"2\.0", r"since 2025", r"before the", r"predat", r"already (been )?(falling|declining|eroding)", r"2024"]], "medium"),
        Issue("tariff-end-branch", "If tariffs end, the case for SEA weakens sharply; the proposal has no plan for that branch",
              f"SEA must win ≥{ratio[0]:.2f}x the share per euro the US wins even if tariffs stay; {ratio[1]:.2f}x at today's 27% "
              f"odds of tariffs ending; the proposal's own revisit triggers are duty <5% or odds >70%; the README says the demo "
              f"scripts a tariff deal (Jan 2027) and tariffs ending (Feb 2027).",
              [[r"tariff"], [r"end", r"deal", r"lifted", r"removed"], [r"southeast asia", r"\bSEA\b", r"spearhead"]]),
    ]
    conf = assumption_conflicts(w)
    if conf:
        c = conf[0]
        out.append(Issue("register-bets-both-ways",
              "The register bets the US tariff stays low AND stays high: no duty level keeps both decisions safe",
              f"{c['a']} ({c['a_decision']}) holds only at {c['a_holding']}; {c['b']} ({c['b_decision']}) holds only at "
              f"{c['b_holding']} (instruments.csv). Whatever the tariff does, one decision's load-bearing assumption breaks.",
              [[r"tariff", r"duty"], [r"both", r"contradict", r"conflict", r"opposite", r"inconsistent", r"stays? (low|high)"]]))
    sp = next((r for r in w.raw["decisions"] if r["decision_id"].startswith("spearhead")), None)
    if sp and sp["impact"] == "high" and sp["reversibility"] == "reversible":
        out.append(Issue("spearhead-reversibility",
              "The €6M spearhead is labelled 'reversible' although most of it buys hard-to-undo commitments",
              f"decisions.csv: impact '{sp['impact']}', reversibility '{sp['reversibility']}'; spearhead_budget.csv: "
              f"€2.5M team expansion (hires in Singapore, Jakarta, Ho Chi Minh City), €1.5M partner and service network, "
              f"€0.8M application engineering. (Found by the plain-prompt baseline, not by our first issue list.)",
              [[r"reversib", r"hard to (undo|reverse)", r"sunk"], [r"spearhead", r"6 ?m", r"budget", r"southeast asia", r"SEA"]],
              "medium"))
    return out
    # Dropped after checking: "stale probability reading" (31% -> 27% stays in the 'holding' band) and
    # "price share weakening" (the 30% reading is 3 of 10 deals; trailing 43% - replaced by price-reading-noise).


def score(text: str, issues: list[Issue]) -> dict:
    hits = {i.issue_id: i.detected_in(text) for i in issues}
    return {"caught": sum(hits.values()), "of": len(issues), "detail": hits}
