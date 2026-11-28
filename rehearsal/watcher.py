"""Signpost watcher: re-read every instrument from raw data, flag tripwires that fired but were not
recorded, and surface the response leadership agreed in advance.

Runs on Maritime (24/7: a cron trigger or any visit wakes it). The mock data is frozen at the case date
(2026-11-23), so a labelled SCENARIO FEED can replay the developments the README says Atenos's own demo
scripts (a third Brno fitter in December, a tariff deal in January, tariffs ending in February) to show
the watcher firing. Feed readings are clearly marked as scenario, never mixed into the data.
"""
from __future__ import annotations

import datetime as dt

from assumptions import Assumptions
from econ import State, capacity_check, required_effectiveness_ratio
from world import TODAY, World, _band, check_instruments, eur

# Pre-committed responses: agreed in the meeting, fired by the watcher. Proposals from the rehearsal,
# owners from people.csv / assumptions.csv.
RESPONSES = {
    "brno-assembly-hours": {
        "owner": "Aino Niemi (COO)",
        "weakened": "Pre-approve Brno overtime and re-sequence: ship the price-protection accounts first.",
        "not holding": "Move the last two US separator orders to Tampere final assembly; tell Harbor Ridge the new dates.",
    },
    "renewals": {
        "owner": "Oskari Laine (EVP Lifecycle Services)",
        "weakened": "Offer targeted renewal terms to accounts that asked for price protection (Brindlemoor 4 Dec, Rushholt 20 Dec).",
        "not holding": "Revisit list-price renewal policy for all US service contracts.",
    },
    "tariff-rate": {
        "owner": "Mikko Saar (CFO)",
        "weakened": "Keep US list prices held; prepare a surcharge that only passes on duty above 5% at shipment.",
        "not holding": "Keep US list prices held and honour the 4 protection requests (in the live rehearsals every "
                       "surcharge option broke more plans than holding). If margin must be recovered, surcharge only "
                       "the duty above 5% at shipment.",
    },
    "tariffs-end-probability": {
        "owner": "Leadership team",
        "weakened": "Prepare the US restart (accounts, Harbor Ridge plan) without holding budget back; brief Harbor Ridge.",
        "not holding": "Move uncommitted 2027 spearhead money to the US; reopen the split (US share).",
    },
    "us-duty-rate": {
        "owner": "Mikko Saar (CFO)",
        "weakened": "Model US re-entry pricing without the surcharge.",
        "not holding": "Drop the US pump surcharge; move uncommitted spearhead money to the US.",
    },
    "lost-on-price": {
        "owner": "Jonas Lehto (CCO)",
        "weakened": "Check the trailing 12 months before acting: one month of ~10 deals is noise.",
        "not holding": "Price is no longer the main US loss reason: shift US effort to lead time and service.",
    },
}

# Scenario feed: (effective date, instrument, value, label). Not data.
SCENARIO_FEED = [
    ("2026-12-14", "brno-assembly-hours", 328.0, "scenario: a third Brno fitter leaves (-40 h/week)"),
    ("2026-12-31", "renewals", 82.0, "scenario: Q4 renewals close at 82% after two discount-then-lapse cases"),
    ("2027-01-15", "tariffs-end-probability", 74.0, "scenario: US-EU tariff deal announced (README: the demo scripts a January deal)"),
    ("2027-02-01", "tariff-rate", 5.0, "scenario: duty on EU process equipment back to 5%"),
    ("2027-02-01", "us-duty-rate", 4.0, "scenario: tariffs on EU pumps end (README: February)"),
]


def check(w: World, as_of: dt.date | None = None, feed: bool = False) -> dict:
    as_of = as_of or TODAY
    insts = {r["instrument_id"]: r for r in w.raw["instruments"]}
    rows = []
    for c in check_instruments(w):
        value, at, outcome, source = c.latest_value, c.latest_at, c.latest_outcome, c.evidence
        if feed:
            for d, iid, v, label in SCENARIO_FEED:
                if iid == c.instrument_id and dt.date.fromisoformat(d) <= as_of:
                    inst = insts[iid]
                    value, at, source = v, d, label
                    outcome = _band(v, inst["holding"], inst["weakened"], inst["not_holding"])
        tripwire_fired = outcome != "holding"
        unrecorded = c.recorded_outcome is not None and c.recorded_outcome != outcome
        resp = RESPONSES.get(c.instrument_id, {})
        rows.append({
            "instrument_id": c.instrument_id, "question": c.question,
            "recorded": {"value": c.recorded_value, "at": c.recorded_at, "outcome": c.recorded_outcome},
            "now": {"value": value, "at": at, "outcome": outcome, "source": source},
            "revisit_when": insts[c.instrument_id]["revisit_when"],
            "fired": tripwire_fired, "unrecorded_change": unrecorded,
            "owner": resp.get("owner"), "agreed_response": resp.get(outcome) if tripwire_fired else None,
        })
    # The decision tripwire for Brno is "below 400 h" even though the instrument's 'weakened' band starts at 300-400
    for r in rows:
        if r["instrument_id"] == "brno-assembly-hours" and r["now"]["value"] < 400:
            r["fired"] = True
            r["agreed_response"] = r["agreed_response"] or RESPONSES["brno-assembly-hours"]["weakened"]
    alerts = [r for r in rows if r["fired"] and (r["unrecorded_change"] or feed)]
    branches, unlinked = recognise(w, rows, as_of)
    return {"as_of": as_of.isoformat(), "scenario_feed": feed, "instruments": rows, "alerts": alerts,
            "branches": branches, "fired_not_rehearsed": unlinked}


# ---------------------------------------------------------------- rehearse once, recognise the branch later
# Each rehearsed branch is written as the instrument pattern it produces. When later readings match the
# pattern, the watcher says which branch reality is on, recomputes the rehearsed consequence at today's
# reading (code, not stored text) and surfaces the response agreed for that branch.
WORSE = {"weakened", "not holding"}


def _brno(w: World, A: Assumptions, v: dict) -> str:
    h = v["brno-assembly-hours"]
    late = capacity_check(w, State(spearhead="sea", tariff="hold", brno_hours=h), A)["late"]
    by_id = {o.order_id: o for o in w.orders}
    if not late:
        return f"At {h:g} h/week every US order still ships on time through Christmas."
    worst = max(late, key=lambda s: s["slip_days"])
    prot = [by_id[s["order"]].customer for s in late if by_id[s["order"]].protection]
    return (f"At {h:g} h/week, with Christmas weeks at {A['christmas_capacity_factor']:.1%} of normal, {len(late)} US order(s) "
            f"ship late, worst +{worst['slip_days']} days ({by_id[worst['order']].customer})"
            + (f"; late price-protection accounts: {', '.join(prot)}." if prot else "."))


def _stay(w: World, A: Assumptions, v: dict) -> str:
    x = w.tariff_exposure()
    if v["tariff-rate"] < 10:
        return (f"Duty is back at {v['tariff-rate']:g}%: the 'hold US prices' bet holds again, "
                f"and the spearhead's bet that tariffs stay high has lost its premise.")
    return (f"Duty at {v['tariff-rate']:g}%: holding prices cuts margin on the {x['orders']} open orders from "
            f"{x['margin_pct_at_5']:.0f}% to {x['margin_pct_at_15']:.0f}%. The 'hold US prices' bet is broken; "
            f"the spearhead's bet that tariffs stay high is holding.")


def _deal(w: World, A: Assumptions, v: dict) -> str:
    p = v["tariffs-end-probability"] / 100
    after = sum(o.ship_date >= dt.date(2027, 2, 1) for o in w.orders)
    was = "" if abs(p - 0.27) < 0.005 else f" (was {required_effectiveness_ratio(w, A, 0.27):.2f}x at 27% on the case date)"
    return (f"{after} of {len(w.orders)} open orders ship after 1 Feb at 5% duty, so a surcharge gains almost nothing. "
            f"At {p:.0%} odds of tariffs ending, SEA must win {required_effectiveness_ratio(w, A, p):.2f}x the share "
            f"points per euro the US wins{was}.")


def _protect(w: World, A: Assumptions, v: dict) -> str:
    as_of = v.get("_as_of") or TODAY
    prot = sorted((o for o in w.orders if o.protection and o.service_contract_value), key=lambda o: o.ship_date)
    due = sorted((o.service_renewal_date, o.customer, o.service_contract_value) for o in prot
                 if o.service_renewal_date and o.service_renewal_date >= as_of)  # only renewals still ahead
    nxt = "; ".join(f"{c} renews {d:%d %b} ({eur(val)}/yr)" for d, c, val in due[:2])
    return (f"Renewals at {v['renewals']:g}% (tripwire 90%). {eur(sum(o.service_contract_value for o in prot))}/yr of "
            f"service contracts sit with the price-protection customers" + (f"; next: {nxt}." if nxt else "."))


def _drag(w: World, A: Assumptions, v: dict) -> str:
    import breakplan  # distance to failure: the single largest rehearsed loss
    ev = {e.eid: e for e in breakplan.build_events(w, A)}
    v0 = breakplan.value_with(w, "sea", "hold", A, ())
    v1 = breakplan.value_with(w, "sea", "hold", A, (ev["sales:sea_effort_cut"],))
    import priors as PR
    hits, n = PR.COUNTS[("sales:sea_effort_cut", "misaligned")]
    return (f"The largest single rehearsed loss: {eur(v0 - v1)} of {eur(v0)} if the plan is signed as drafted. The AI "
            f"sales director cut SEA effort in {hits / n:.0%} of {n} live worlds with the drafted plan (to about "
            f"{A['sea_effort_misaligned']:.0%} in the Haiku runs). No instrument in the register can see it: add 'SEA share "
            f"of new pipeline value vs plan' before the plan is signed in December.")


BRANCHES = [
    {"id": "tariffs-stay", "name": "Tariffs stay high", "rehearsed_in": "the tariffs-stay world",
     "signature": [("tariff-rate", WORSE), ("tariffs-end-probability", {"holding"})], "consequence": _stay,
     "owner": "Mikko Saar (CFO)",
     "response": "Keep US list prices held and honour the 4 protection requests; if margin must be recovered, surcharge "
                 "only the duty above 5% at shipment. Keep the spearhead."},
    {"id": "tariff-deal", "name": "Tariff deal lands", "rehearsed_in": "the tariff-deal world",
     "signature": [("tariffs-end-probability", {"not holding"}), ("us-duty-rate", {"not holding"})], "consequence": _deal,
     "owner": "Leadership team",
     "response": "Drop any surcharge, move uncommitted 2027 spearhead money to the US, reopen the split with the US share."},
    {"id": "brno-squeeze", "name": "Brno can't keep the US delivery promise", "rehearsed_in": "the shock: a third Brno fitter leaves",
     "signature": [("brno-assembly-hours", WORSE)], "consequence": _brno, "owner": "Aino Niemi (COO)",
     "response": "Pre-approved overtime; ship price-protection accounts first; move the last two orders to Tampere if below 340 h."},
    {"id": "protection-drift", "name": "Price-protection customers drift away", "rehearsed_in": "AI customers letting service lapse",
     "signature": [("renewals", WORSE)], "consequence": _protect, "owner": "Oskari Laine (EVP Lifecycle Services)",
     "response": "Targeted renewal terms for the protection accounts before their anniversaries."},
    {"id": "incentive-drag", "name": "Pay plan pulls effort away from SEA",
     "rehearsed_in": "800 live worlds and the quick check",
     "signature": [("sea-pipeline-share", WORSE)], "consequence": _drag, "owner": "CEO + sales director",
     "response": "Realign the 2027 incentive plan with the spearhead before it is signed in December."},
]


def recognise(w: World, rows: list[dict], as_of: dt.date) -> tuple[list[dict], list[str]]:
    A = Assumptions()
    now = {r["instrument_id"]: r for r in rows}
    values = {i: r["now"]["value"] for i, r in now.items()}
    values["_as_of"] = as_of  # so consequences only mention dates still ahead
    out = []
    for b in BRANCHES:
        conds = []
        for iid, allowed in b["signature"]:
            r = now.get(iid)
            conds.append({"instrument_id": iid, "needs": sorted(allowed),
                          "now": r["now"]["outcome"] if r else None, "met": bool(r) and r["now"]["outcome"] in allowed})
        blind = [c["instrument_id"] for c in conds if c["now"] is None]
        met = sum(c["met"] for c in conds)
        status = ("blind spot" if blind else "on this branch" if met == len(conds)
                  else "partly" if met else "not on it")
        out.append({"id": b["id"], "name": b["name"], "status": status, "signposts": conds, "blind": blind,
                    "matched": f"{met}/{len(conds)}", "rehearsed_in": b["rehearsed_in"], "owner": b["owner"],
                    "response": b["response"] if status in ("on this branch", "blind spot") else None,
                    "consequence": b["consequence"](w, A, values)})
    covered = {iid for b, o in zip(BRANCHES, out) if o["status"] in ("on this branch", "partly") for iid, _ in b["signature"]}
    unlinked = [r["instrument_id"] for r in rows if r["fired"] and r["instrument_id"] not in covered]
    order = {"on this branch": 0, "blind spot": 1, "partly": 2, "not on it": 3}
    out.sort(key=lambda o: order[o["status"]])
    return out, unlinked


def summary_text(res: dict) -> str:
    lines = [f"Signpost check as of {res['as_of']}" + (" (with scenario feed)" if res["scenario_feed"] else "") + ":"]
    for r in res["instruments"]:
        flag = "FIRED" if r["fired"] else "ok"
        extra = "  [register not updated]" if r["unrecorded_change"] else ""
        lines.append(f"- {r['instrument_id']}: {r['now']['value']:g} ({r['now']['outcome']}) {flag}{extra}")
        if r["fired"] and r["agreed_response"]:
            lines.append(f"    -> {r['owner']}: {r['agreed_response']}")
    lines.append("Rehearsed branches:")
    for b in res.get("branches", []):
        lines.append(f"- [{b['status'].upper()}] {b['name']} ({b['matched']} signposts): {b['consequence']}")
        if b["response"]:
            lines.append(f"    -> {b['owner']}: {b['response']}")
    if res.get("fired_not_rehearsed"):
        lines.append(f"Fired but not linked to any rehearsed branch (re-rehearse): {', '.join(res['fired_not_rehearsed'])}")
    return "\n".join(lines)


if __name__ == "__main__":
    w = World.load()
    print(summary_text(check(w)))
    print()
    print(summary_text(check(w, dt.date(2027, 2, 15), feed=True)))
