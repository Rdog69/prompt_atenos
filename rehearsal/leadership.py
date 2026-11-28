"""What a leadership team of five to eight needs from the rehearsal, in the brief's own terms.

The brief asks for "plans, contingencies, decision points, risks, signals to watch" and to "expose weaknesses,
interactions and opportunities", for a team with partial information and one or two meetings. This module turns
the engine's computed results into:
  decision_points()  dated decisions with owners (what must be decided, by when, and why)
  opportunities()    upside the data supports, not only risks
  prereads()         one page per executive in people.csv: what they own, what fired, the question only they can answer
  register_rows()    proposed rows in Atenos's own register format (assumptions.csv / instruments.csv columns)
Code only, no LLM: free to run 24/7. Every number comes from the data or the engine.
"""
from __future__ import annotations

import datetime as dt

from assumptions import Assumptions
from econ import State, capacity_check, required_effectiveness_ratio
from world import (CHRISTMAS, World, assumption_conflicts, eur, fx_since_order, market_growth, overdue_follow_ups,
                   price_losses_by_line, tariff_decision_timing, unmonitored_assumptions)

FEB1 = dt.date(2027, 2, 1)


def _people(w: World) -> dict[str, dict]:
    return {r["person_id"]: r for r in w.raw["people"]}


def _label(p: dict) -> str:
    role = p["role"].split(" (")[0]
    return role if p["name"] == "Demo presenter" else f"{p['name']} ({role})"


def local_content_threshold(w: World, spearhead: str = "sea_aligned", tariff: str = "targeted", loss: float = 0.25) -> float | None:
    """Smallest share of SEA growth a local-content rule must block to break the plan ON ITS OWN (breakplan's 25% loss
    rule). Turns the regulator, which no data measures and whose AI behaviour differs by model, into a threshold
    leadership can check before committing."""
    import breakplan as bp
    for k in range(0, 101):
        A = Assumptions({"local_content_block": k / 100})
        ev = {e.eid: e for e in bp.build_events(w, A)}
        v0 = bp.value_with(w, spearhead, tariff, A, ())
        if bp.value_with(w, spearhead, tariff, A, (ev["sea_regulator:local_content"],)) < v0 - loss * abs(v0):
            return k / 100
    return None


def _hedge_cost() -> float:
    import stress  # the saved stress test (demo/stress.json): what holding €1M back costs if tariffs stay
    return stress.load()["hedge_cost_no_deal"]


def decision_points(w: World) -> list[dict]:
    P = _people(w)
    A = Assumptions()
    t = tariff_decision_timing(w)
    pts = [{"date": t["first_order_ships"], "decide": "The US tariff response (open since the 26 Oct meeting)",
            "owner": f"{_label(P['jonas'])} + {_label(P['mikko'])}",
            "why": f"The first order ships ({t['first_order_customer']}, which asked for price protection), "
                   f"{t['days_from_case_date_to_first_ship']} days after the case date, at 15% duty with no agreed policy."}]
    for o in sorted((o for o in w.orders if o.protection and o.service_renewal_date), key=lambda o: o.service_renewal_date):
        pts.append({"date": o.service_renewal_date.isoformat(), "decide": f"Renewal terms for {o.customer}",
                    "owner": _label(P["oskari"]),
                    "why": f"{eur(o.service_contract_value)}/yr service contract; the customer asked for tariff price "
                           f"protection, and renewals are already below the 90% tripwire."})
    late = capacity_check(w, State(spearhead="sea", tariff="hold", brno_hours=w.brno_capacity()["latest_actual"]), A)["late"]
    pts.append({"date": (CHRISTMAS[0] - dt.timedelta(days=7)).isoformat(),
                "decide": "Brno overtime / re-sequencing before the Christmas dip", "owner": _label(P["aino"]),
                "why": f"Christmas weeks ({CHRISTMAS[0]:%d %b}-{CHRISTMAS[1]:%d %b}) run at "
                       f"{A['christmas_capacity_factor']:.0%} of normal; at {w.brno_capacity()['latest_actual']:g} h/week, "
                       f"{len(late)} US order(s) ship late. The decision's own 400 h tripwire has already fired."})
    pts.append({"date": "2026-12-01", "date_label": "December (before signing; day not in the data)",
                "decide": "Realign (or not) the 2027 incentive plan before it is signed",
                "owner": f"{_label(P['elina'])} + {_label(P['presenter'])}",
                "why": "The plan is dated December 2026 and reviewed each December. As drafted it pays for US bookings, "
                       "the opposite of the SEA spearhead: the largest single rehearsed loss."})
    r0, r27 = required_effectiveness_ratio(w, A, 0.0), required_effectiveness_ratio(w, A, 0.27)
    pts.append({"date": "2026-12-01", "date_label": "with the 2027 budget (day not in the data)",
                "decide": "Commit the €6M 2027 spearhead (US, SEA or split; holding €1M back makes SEA more fragile)",
                "owner": _label(P["elina"]),
                "why": f"What would have to be true: SEA must win at least {r0:.2f}x the share per euro the US wins "
                       f"({r27:.2f}x at today's 27% odds of tariffs ending). The proposal never states this."})
    th = local_content_threshold(w)
    if th is not None:
        pts.append({"date": "2026-12-01", "date_label": "before committing the €6M (day not in the data)",
                    "decide": "Check SEA local-content exposure",
                    "owner": f"{_label(P['presenter'])} + {_label(P['elina'])}",
                    "why": f"What share of SEA growth goes through public tenders that could get local-content rules? If a rule "
                           f"would block {th:.0%} or more, the realigned SEA plan breaks on that rule alone and no lever we model "
                           f"saves it (the split plan doesn't break on it even at 50%). No data covers this, and the AI regulator "
                           f"behaves differently in different models, so it is a question to answer, not a measurement."})
    pts.sort(key=lambda p: p["date"])
    triggers = [
        {"when": "Prediction market on tariffs ending reaches 70%", "decide": "Move uncommitted 2027 spearhead money to the US; reopen the split",
         "owner": "Leadership team", "why": "the spearhead's own instrument turns 'not holding' at 70% (instruments.csv)"},
        {"when": "Effective US duty on EU pumps falls below 6%", "decide": "Revisit the spearhead (its own tripwire is <5%)",
         "owner": _label(P["elina"]), "why": "the spearhead's load-bearing assumption is that tariffs stay high"},
        {"when": "Brno below 340 h/week", "decide": "Move the last two US orders to Tampere final assembly",
         "owner": _label(P["aino"]), "why": "pre-agreed response from the rehearsal (watcher)"},
    ]
    return pts + [{"date": None, **t} for t in triggers]


def opportunities(w: World) -> list[dict]:
    A = Assumptions()
    mg = market_growth(w)
    pl = price_losses_by_line(w)
    fx = fx_since_order(w)
    after = sum(o.ship_date >= FEB1 for o in w.orders)
    import breakplan as bp
    ev = {e.eid: e for e in bp.build_events(w, A)}
    drop = bp.value_with(w, "sea", "hold", A, ()) - bp.value_with(w, "sea", "hold", A, (ev["sales:sea_effort_cut"],))
    return [
        {"title": "Realign the pay plan before it is signed: the cheapest fix in the rehearsal",
         "evidence": f"Prevents the largest single rehearsed loss ({eur(drop)}), and the plan isn't signed until "
                     f"December. No modelled cost (renegotiating pay has real costs we don't model)."},
        {"title": "Make any surcharge conditional on the duty at shipment",
         "evidence": f"{after} of {len(w.orders)} open orders ship after 1 Feb 2027. If a tariff deal lands, a fixed surcharge "
                     f"overcharges them and invites delays. 'Surcharge = duty above 5% at shipment' keeps the margin if "
                     f"tariffs stay and keeps the customers if they end."},
        {"title": "Separator buyers rarely decide on price, unlike pump buyers",
         "evidence": f"Of {pl['total']} US deals lost on price, {pl['by_line']['Separators']} were separators "
                     f"({pl['by_line']['Dosing pumps']} dosing, {pl['by_line']['Process pumps']} process pumps). A targeted "
                     f"or shared separator surcharge risks less than the 2025 pump surcharge did (separator deals are "
                     f"few, so treat this as a lead)."},
        {"title": "FX already gives the protection customers about 3% back",
         "evidence": f"The euro is {-fx['protection_usd_cost_change_pct']:.1f}% cheaper in dollars than when they ordered "
                     f"(ECB). With euro invoicing, a 50/50 split (5% surcharge) costs them about "
                     f"{(1 + fx['protection_usd_cost_change_pct'] / 100) * 1.05 * 100 - 100:+.1f}% in dollars vs signing."},
        {"title": "The US adds twice the demand in euros: keep that option open without holding cash back",
         "evidence": f"2026E added demand: US +€{mg['United States']['added_demand_eur_m']:.0f}M vs SEA "
                     f"+€{mg['Southeast Asia']['added_demand_eur_m']:.0f}M a year. Holding €1M back for the US costs about "
                     f"{eur(_hedge_cost())} if tariffs stay and lets two reactions break a realigned SEA plan (see /stress), so agree a "
                     f"trigger instead: if the odds of tariffs ending reach 70%, move uncommitted 2027 money to the US."},
    ]


QUESTION = {
    "elina": lambda w, c: (f"Which bet is the company making on the US tariff? The register holds both: {c['a']} holds "
                           f"only at '{c['a_holding']}' and {c['b']} only at '{c['b_holding']}'." if c else
                           "Which bet is the company making on the US tariff?"),
    "mikko": lambda w, c: "Is the tariff still 'below 10%'? Your assumption says so; the duty has been 15% since 1 Nov.",
    "jonas": lambda w, c: (f"Hold, surcharge or targeted, decided before {tariff_decision_timing(w)['first_order_customer']} "
                           f"ships on {tariff_decision_timing(w)['first_order_ships']}?"),
    "aino": lambda w, c: "Can Brno find the hours through Christmas, or do the last two US orders move to Tampere?",
    "oskari": lambda w, c: "What terms do the price-protection customers get at their December renewals?",
    "presenter": lambda w, c: ("Would you still pick Southeast Asia if your 2027 bonus didn't depend mostly on "
                               "US bookings? And who owns the SEA assumptions that no instrument watches?"),
}
ISSUES_BY_PERSON = {  # which computed issues land on whose desk (a labelled mapping by role)
    "elina": ["incentives-vs-sea", "register-bets-both-ways", "spearhead-reversibility", "tariff-end-branch",
              "absolute-vs-percent-growth", "unmonitored-assumptions"],  # the CEO decides the pay-plan realignment
    "mikko": ["register-bets-both-ways", "rebate-drains-budget", "decision-overdue", "tariff-end-branch"],
    "jonas": ["price-is-pumps", "price-reading-noise", "decision-overdue", "us-erosion-predates-tariff"],
    "aino": ["brno-tripwire", "brno-on-time", "brno-europe"],
    "oskari": ["protection-renewals", "renewal-tripwire-no-action", "us-service-capacity"],
    "presenter": ["incentives-vs-sea", "incentives-future", "sea-incumbent-rival", "overdue-follow-ups",
                  "absolute-vs-percent-growth"],
}


def prereads(w: World) -> list[dict]:
    import watcher
    from issues import build_issues
    P = _people(w)
    iss = {i.issue_id: i for i in build_issues(w)}
    wr = watcher.check(w)
    inst_by_assm = {r["assumption_id"]: r["instrument_id"] for r in w.raw["instruments"]}
    rows = {r["instrument_id"]: r for r in wr["instruments"]}
    conf = (assumption_conflicts(w) or [None])[0]
    unmon = unmonitored_assumptions(w)
    out = []
    order = ["elina", "mikko", "jonas", "aino", "oskari", "presenter"]
    for pid, p in sorted(P.items(), key=lambda kv: order.index(kv[0]) if kv[0] in order else 99):
        owns_dec = [r for r in w.raw["decisions"] if r["owner"].startswith(p["name"])]
        owns_assm = [r for r in w.raw["assumptions"] if r["owner"].startswith(p["name"])]
        tripwires = []
        for a in owns_assm:
            r = rows.get(inst_by_assm.get(a["assumption_id"], ""))
            if r:
                tripwires.append({"instrument": r["instrument_id"], "now": r["now"]["value"], "outcome": r["now"]["outcome"],
                                  "fired": r["fired"], "register_not_updated": r["unrecorded_change"],
                                  "agreed_response": r["agreed_response"]})
        extra = ([f"Unowned load-bearing assumption on your decision: {u['assumption_id']}" for u in unmon
                  if any(d["decision_id"] == u["decision_id"] for d in owns_dec)] if owns_dec else [])
        out.append({"person": _label(p), "owns": [d["title"] for d in owns_dec] + [a["statement"] for a in owns_assm],
                    "tripwires": tripwires, "issues": [{"title": iss[i].title, "evidence": iss[i].evidence}
                                                       for i in ISSUES_BY_PERSON.get(pid, []) if i in iss],
                    "notes": extra, "question": QUESTION[pid](w, conf) if pid in QUESTION else None})
    return out


def register_rows(w: World, results: list[dict], events: list) -> tuple[list[dict], list[dict]]:
    """Proposed additions to the register, in assumptions.csv / instruments.csv columns: signposts for every event
    in a rehearsed breaking set (breakplan), plus the tariff-path conflict as one leadership-level assumption."""
    import breakplan as bp
    inst, assm = bp.instruments_rows(results, events, w)
    c = (assumption_conflicts(w) or [None])[0]
    if c:
        assm.insert(0, {"assumption_id": "us-tariff-path", "decision_id": f"{c['a_decision']};{c['b_decision']}",
                        "statement": "Leadership holds ONE view of the 2027 US tariff path, and both decisions are tested against it.",
                        "owner": "Elina Kallio", "load_bearing": "yes",
                        "basis": f"Today the register bets both ways: {c['a']} holds at '{c['a_holding']}', {c['b']} at "
                                 f"'{c['b_holding']}' (assumption_conflicts)", "latest_status": "not holding",
                        "source": "rehearsal (world.assumption_conflicts)"})
    return inst, assm
