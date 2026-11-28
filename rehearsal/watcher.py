"""Signpost watcher: re-read every instrument from raw data, flag tripwires that fired but were not
recorded, and surface the response leadership agreed in advance.

Runs on Maritime (24/7: a cron trigger or any visit wakes it). The mock data is frozen at the case date
(2026-11-23), so a labelled SCENARIO FEED can replay the developments the README says Atenos's own demo
scripts (a third Brno fitter in December, a tariff deal in January, tariffs ending in February) to show
the watcher firing. Feed readings are clearly marked as scenario, never mixed into the data.
"""
from __future__ import annotations

import datetime as dt

from world import TODAY, World, _band, check_instruments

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
        "weakened": "Hold the surcharge decision; prepare the targeted option.",
        "not holding": "Apply the agreed tariff response (targeted: honour the 4 protection requests, surcharge the rest).",
    },
    "tariffs-end-probability": {
        "owner": "Leadership team",
        "weakened": "Keep the €1M US option ready; brief Harbor Ridge on a restart plan.",
        "not holding": "Release the €1M US reserve; reopen the spearhead split (US share).",
    },
    "us-duty-rate": {
        "owner": "Mikko Saar (CFO)",
        "weakened": "Model US re-entry pricing without the surcharge.",
        "not holding": "Drop the US pump surcharge; release the US reserve.",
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
    return {"as_of": as_of.isoformat(), "scenario_feed": feed, "instruments": rows, "alerts": alerts}


def summary_text(res: dict) -> str:
    lines = [f"Signpost check as of {res['as_of']}" + (" (with scenario feed)" if res["scenario_feed"] else "") + ":"]
    for r in res["instruments"]:
        flag = "FIRED" if r["fired"] else "ok"
        extra = "  [register not updated]" if r["unrecorded_change"] else ""
        lines.append(f"- {r['instrument_id']}: {r['now']['value']:g} ({r['now']['outcome']}) {flag}{extra}")
        if r["fired"] and r["agreed_response"]:
            lines.append(f"    -> {r['owner']}: {r['agreed_response']}")
    return "\n".join(lines)


if __name__ == "__main__":
    w = World.load()
    print(summary_text(check(w)))
    print()
    print(summary_text(check(w, dt.date(2027, 2, 15), feed=True)))
