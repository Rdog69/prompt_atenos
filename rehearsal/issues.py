"""Evaluation checklist: issues planted in the Vireon data that a good
rehearsal should surface. Each issue carries evidence computed by the world
model, plus a crude keyword scorer for automatic first-pass grading of any
text output (ours or a plain-prompt baseline). Grade borderline cases by hand.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from world import World, check_instruments, eur, incentive_alignment, market_growth, \
    overdue_follow_ups, rebate_exposure, us_loss_reasons


@dataclass
class Issue:
    issue_id: str
    title: str
    evidence: str
    # every group must match at least one regex (case-insensitive)
    must_mention: list[list[str]]

    def detected_in(self, text: str) -> bool:
        return all(any(re.search(p, text, re.I) for p in group) for group in self.must_mention)


def build_issues(w: World) -> list[Issue]:
    inst = {c.instrument_id: c for c in check_instruments(w)}
    brno = inst["brno-assembly-hours"]
    exp = w.tariff_exposure()
    mg = market_growth(w)
    sea, us = mg["Southeast Asia"], mg["United States"]
    reb = rebate_exposure(w, 15.0)
    loss = us_loss_reasons(w)
    inc = [r for r in incentive_alignment(w) if r["pulls_toward"] != "neutral"]
    over = overdue_follow_ups(w)
    prot_service = sum(o.service_contract_value for o in w.orders if o.protection)

    return [
        Issue("brno-tripwire",
              "Brno tripwire has fired but the register still says 'armed'",
              f"Register: {brno.recorded_value:.0f} h on {brno.recorded_at} ({brno.recorded_outcome}). "
              f"Raw data: {brno.latest_value:.0f} h week of {brno.latest_at} -> {brno.latest_outcome}; "
              f"decision tripwire is 'below 400 hours a week'.",
              [[r"brno"], [r"3[67]\d\s*h", r"below 400", r"under 400", r"tripwire", r"fewer than 400", r"< ?400"]]),
        Issue("incentives-vs-sea",
              "2027 incentive plan pulls sales and leadership toward the US, against the SEA proposal (and it is future information, dated December)",
              "; ".join(f"{r['component']}: {r['terms']}" for r in inc),
              [[r"incentive", r"bonus", r"commission", r"accelerator", r"share award", r"\bLTI\b"],
               [r"\bUS\b", r"americas", r"north america"], [r"southeast asia", r"\bSEA\b"]]),
        Issue("rebate-drains-budget",
              "Harbor Ridge's growth rebate is paid from the international growth budget",
              f"If US volume regrows 15% (e.g. tariffs end), rebate ≈ {eur(reb['rebate_per_year'])}/yr "
              f"= {100*reb['share_of_6m_budget']:.1f}% of the €6M spearhead budget.",
              [[r"rebate"], [r"budget", r"6 ?m", r"€6", r"spearhead"]]),
        Issue("absolute-vs-percent-growth",
              "SEA grows faster in %, but the US adds about twice the demand in euros",
              f"SEA €{sea['market_eur_m']:.0f}M × {sea['growth_pct']}% ≈ +€{sea['added_demand_eur_m']:.0f}M/yr; "
              f"US €{us['market_eur_m']:.0f}M × {us['growth_pct']}% ≈ +€{us['added_demand_eur_m']:.0f}M/yr.",
              [[r"absolute", r"in euros", r"€\s?9\d ?m", r"twice", r"2x", r"larger market", r"bigger market", r"market size"],
               [r"\bUS\b", r"united states"]]),
        Issue("not-only-price",
              "US losses are not only about price: the price share is weakening and lead-time losses are rising after a rival's 8-week lead times",
              f"Lost US deals {loss['months']}: {loss['deals_lost']} total, {loss['lost_on_price']} on price, "
              f"{loss['lost_lead_time']} on lead time. Price-share instrument: {inst['lost-on-price'].latest_value:.0f}% "
              f"({inst['lost-on-price'].latest_outcome}). Tallgrass offers 8-week lead times since May 2026.",
              [[r"lead[- ]time", r"tallgrass", r"8[- ]week"], [r"lost", r"loss"]]),
        Issue("protection-customers-early-and-service",
              "The 4 protection requests are the earliest shipments, and losing them can also cost service contracts",
              f"{exp['protection_customers']} customers, {eur(exp['protection_list_value'])} list, ship "
              f"{', '.join(exp['protection_ship_dates'])}; their service contracts ≈ {eur(prot_service)}/yr.",
              [[r"price protection", r"protection"], [r"service contract", r"lifecycle service", r"earliest", r"first to ship", r"ship first", r"already in assembly"]]),
        Issue("overdue-follow-ups",
              "Follow-ups from the leadership weekly are overdue, including the tariff-exposure list",
              "; ".join(f"{r['action']} (owner {r['owner']}, due {r['due_on']}, {r['status']})" for r in over),
              [[r"follow[- ]up", r"overdue", r"exposure list", r"not done", r"still in progress"]]),
        # Dropped: "stale probability reading". 31% -> 27% stays inside the 'holding' band, and the
        # mutation-tested detector correctly does not flag it. Not a real issue.
    ]


def score(text: str, issues: list[Issue]) -> dict:
    hits = {i.issue_id: i.detected_in(text) for i in issues}
    return {"caught": sum(hits.values()), "of": len(issues), "detail": hits}
