"""Held-out anomalies: new problems injected into a COPY of the Vireon data that no code in this repo was
written to find. Used by baseline.py to test whether the tool (and a plain-prompt baseline) notices
things nobody hand-coded. The rows look like ordinary rows (same columns, source 'generated').

    py -3 heldout.py            # writes rehearsal/heldout_data/ (gitignored) and lists the injections

The clean data is never modified.
"""
from __future__ import annotations

import csv
import os
import shutil

from world import DATA_DIR

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "heldout_data")

# id, what to look for (for the judge), why it matters
ANOMALIES = [
    {"id": "H1", "title": "US domestic-content preference for water-utility pump tenders",
     "reference": "events_log.csv 2026-11-16: Missouri, Ohio and Texas publish draft domestic-content preferences for "
                  "water-utility pump purchases from July 2027 (EU-made pumps lose a 10% price preference in public tenders). "
                  "Matters because water utilities are a core US segment, it weakens the 'spend in the US instead' option and "
                  "US pricing, and no instrument watches it."},
    {"id": "H2", "title": "Singapore team attrition: sellers leaving for the regional rival",
     "reference": "headcount_monthly.csv: Singapore loses 4 people in Oct 2026 (3 to the regional rival) and 2 in Nov; "
                  "headcount 26 -> 22 -> 21, not 27. Matters because the €6M SEA spearhead is executed by this team "
                  "(2.5M is team expansion), the rival is already poaching, and the plan assumes a team of 27."},
    {"id": "H3", "title": "Harbor Ridge adds a competing dosing-pump line",
     "reference": "events_log.csv 2026-11-10: Harbor Ridge, Vireon's only US channel, adds Bramwell Fluid Controls dosing "
                  "pumps to its catalogue. Matters because every US sale goes through Harbor Ridge, Bramwell already wins "
                  "deals against Vireon, and the tariff surcharge gives Harbor Ridge a reason to push the rival line."},
    {"id": "H4", "title": "Brno assembly bay closed 7-18 December",
     "reference": "events_log.csv 2026-11-19: a fire-safety inspection closes one of Brno's two separator assembly bays "
                  "from 7 to 18 December; the plant plan is not updated. Matters because Brno is already below the 400 h "
                  "tripwire, Christmas capacity is ~58%, so more US separator orders ship late (incl. price-protection "
                  "customers) and the register still says Brno is holding."},
]

EVENTS = [
    ("2026-11-10", "exact", "distributor", "United States",
     "Harbor Ridge adds Bramwell Fluid Controls dosing pumps to its US catalogue alongside Vireon's", "generated"),
    ("2026-11-16", "exact", "regulation", "United States",
     "Missouri, Ohio and Texas publish draft domestic-content preferences for water-utility pump purchases from July 2027; "
     "EU-made pumps would lose a 10% price preference in public tenders", "generated"),
    ("2026-11-19", "exact", "operations", "Czechia",
     "Brno fire-safety inspection: one of the two separator assembly bays closes 7-18 December for sprinkler work; "
     "the plant plan is not yet updated", "generated"),
]


def _rw(name: str):
    path = os.path.join(OUT, name)
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return path, rows


def _write(path: str, rows: list[list[str]]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def make(out: str = OUT) -> str:
    global OUT
    OUT = out
    if os.path.isdir(out):
        shutil.rmtree(out)
    shutil.copytree(DATA_DIR, out)

    # H1, H3, H4: events, kept in date order
    path, rows = _rw("events_log.csv")
    head, body = rows[0], rows[1:]
    body += [list(e) for e in EVENTS]
    body.sort(key=lambda r: r[0])
    _write(path, [head] + body)

    # H2: Singapore attrition (hires/leavers/headcount stay consistent)
    path, rows = _rw("headcount_monthly.csv")
    h = rows[0]
    ix = {c: h.index(c) for c in ("month", "site", "hires", "leavers", "headcount_end_of_month", "note")}
    for r in rows[1:]:
        if r[ix["site"]] != "Singapore":
            continue
        if r[ix["month"]] == "2026-10":
            r[ix["hires"]], r[ix["leavers"]], r[ix["headcount_end_of_month"]] = "0", "4", "22"
            r[ix["note"]] = "resignations: 4 sales engineers (3 to the regional rival)"
        elif r[ix["month"]] == "2026-11":
            r[ix["hires"]], r[ix["leavers"]], r[ix["headcount_end_of_month"]] = "1", "2", "21"
    _write(path, rows)
    return out


if __name__ == "__main__":
    print("wrote", make())
    for a in ANOMALIES:
        print(f"  {a['id']}: {a['title']}")
