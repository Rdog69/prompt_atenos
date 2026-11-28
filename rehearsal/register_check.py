"""Generic checks on any decision register in Atenos's format (the seven CSV files), with no company-specific code.

    py -3 rehearsal/register_check.py rehearsal/companies/linden_quay --as-of 2026-11-23

Each check is a rule a careful chief of staff would apply before a leadership meeting:
- readings re-banded: does the latest reading's value sit in the band the register says it does?
- register not updated: the latest reading has moved but the assumption's latest_status hasn't;
- tripwire met or stale: a decision's tripwire has been crossed by the readings, or its status predates the latest reading;
- tripwire looser than its assumption: the decision only reopens in the not-holding band, so weakened readings pass silently;
- load-bearing assumptions with no instrument or no owner;
- shared capacity over-committed: assumptions that draw on the same stated pool claim more than the pool holds;
- a gate before its prerequisite: a meeting that must approve a decision needs a deliverable that is due after it;
- overdue follow-ups;
- high-impact decisions labelled reversible.
The rehearsal's other half, a fresh-eyes read by an LLM (--fresh-eyes), catches what rules can't, such as a
measurement whose definition quietly changed.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import re
import sys


def load(folder: str) -> dict[str, list[dict]]:
    out = {}
    for name in ("decisions", "assumptions", "instruments", "instrument_readings", "people", "meetings", "follow_ups"):
        p = os.path.join(folder, name + ".csv")
        out[name] = list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []
    return out


def _num(s: str) -> float | None:
    m = re.search(r"-?\d+(?:\.\d+)?", (s or "").replace(",", ""))
    return float(m.group()) if m else None


def in_band(value: float, band: str) -> bool:
    """Bands as the register writes them: 'below 10', '10 to 15' (lower included), '15 or more', 'above 5'."""
    b = (band or "").lower().strip()
    nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", b.replace(",", ""))]
    if not nums:
        return False
    if b.startswith(("below", "under", "less than")):
        return value < nums[0]
    if "or more" in b or b.startswith(("at least", "above", "over")):
        return value >= nums[0] if "or more" in b or "at least" in b else value > nums[0]
    if "or less" in b:
        return value <= nums[0]
    if " to " in b and len(nums) >= 2:
        lo, hi = sorted(nums[:2])
        return lo <= value < hi
    return False


def band_of(value: float, inst: dict) -> str:
    for name, col in (("holding", "holding"), ("weakened", "weakened"), ("not holding", "not_holding")):
        if in_band(value, inst.get(col, "")):
            return name
    return "unknown"


STOP = {"revisit", "after", "when", "with", "that", "this", "from", "each", "weekly", "share", "readings", "reading",
        "percent", "falls", "reaches", "more", "than", "below", "least", "stays", "what", "within"}


def threshold(trip: str) -> float | None:
    """The tripwire's threshold: the number after 'reaches', 'below', 'of', 'at', or before 'or more' / a unit."""
    t = trip.lower().replace(",", "")
    for pat in (r"(?:reaches|falls below|below|under|above|exceeds|of|at)\s+(-?\d+(?:\.\d+)?)",
                r"(-?\d+(?:\.\d+)?)\s*(?:percent|%|ms|milliseconds|hours|firms|days)?\s+or more"):
        m = re.search(pat, t)
        if m:
            return float(m.group(1))
    return _num(t)


def _date(s: str) -> dt.date | None:
    m = re.search(r"\d{4}-\d{2}-\d{2}", s or "")
    return dt.date.fromisoformat(m.group()) if m else None


def check(reg: dict, as_of: dt.date) -> list[dict]:
    F = []
    add = lambda kind, sev, title, evidence: F.append({"check": kind, "severity": sev, "title": title, "evidence": evidence})
    assm = {a["assumption_id"]: a for a in reg["assumptions"]}
    dec = {d["decision_id"]: d for d in reg["decisions"]}
    inst_by_assm = {i["assumption_id"]: i for i in reg["instruments"]}
    readings: dict[str, list[dict]] = {}
    for r in reg["instrument_readings"]:
        if (_date(r["read_at"]) or as_of) <= as_of:
            readings.setdefault(r["instrument_id"], []).append(r)
    for v in readings.values():
        v.sort(key=lambda r: r["read_at"])
    people = {p["name"] for p in reg["people"]}

    for i in reg["instruments"]:
        rs = readings.get(i["instrument_id"], [])
        a = assm.get(i["assumption_id"], {})
        if not rs:
            add("no readings", "medium", f"Instrument '{i['instrument_id']}' has no readings", i["question"])
            continue
        last = rs[-1]
        v = _num(last["value"])
        computed = band_of(v, i) if v is not None else "unknown"
        if computed != "unknown" and last.get("outcome") and computed != last["outcome"]:
            add("reading mis-banded", "high", f"'{i['instrument_id']}' reads {last['value']} ({computed}) but is recorded "
                f"as {last['outcome']}", f"bands: holding {i['holding']} / weakened {i['weakened']} / not holding {i['not_holding']}")
        status = a.get("latest_status", "")
        if a and status and computed != "unknown" and status != computed:
            add("register not updated", "high",
                f"Assumption '{a['assumption_id']}' still says '{status}', but its latest reading is {computed}",
                f"{i['instrument_id']} = {last['value']} on {last['read_at']} ({last['rationale']})")

    for d in reg["decisions"]:
        insts = [inst_by_assm[a["assumption_id"]] for a in reg["assumptions"]
                 if a["decision_id"] == d["decision_id"] and a["assumption_id"] in inst_by_assm]
        trip, status = d.get("tripwire", ""), next((v for k, v in d.items() if k.startswith("tripwire_status")), "")
        if not insts or not trip:
            continue
        # the instrument the tripwire talks about: most words in common with its question, assumption and id
        words = lambda t: set(re.findall(r"[a-z]{4,}", t.lower())) - STOP
        def overlap(i):
            a = assm.get(i["assumption_id"], {})
            return len(words(trip) & words(" ".join([i["question"], i["instrument_id"].replace("-", " "),
                                                      a.get("statement", "")])))
        i = max(insts, key=overlap)
        if overlap(i) == 0:
            continue
        tnum = threshold(trip)
        rs = readings.get(i["instrument_id"], [])
        if tnum is None or not rs:
            continue
        last, sdate = rs[-1], _date(status)
        v = _num(last["value"])
        below = bool(re.search(r"\b(below|under|less than)\b", trip.lower()))
        hit = lambda x: x is not None and ((x < tnum) if below else (x >= tnum))
        crossed = hit(v)
        if "consecutive" in trip.lower():
            k = 3 if "three" in trip.lower() else 2
            tail = [_num(r["value"]) for r in rs[-k:]]
            crossed = len(tail) == k and all(hit(x) for x in tail)
        if crossed and "armed" in status.lower():
            add("tripwire met, still armed", "high", f"Decision '{d['decision_id']}': its tripwire has been crossed "
                f"but the register still says armed", f"tripwire: {trip} | status: {status} | {i['instrument_id']} = "
                f"{last['value']} on {last['read_at']}")
        elif sdate and _date(last["read_at"]) and _date(last["read_at"]) > sdate:
            add("tripwire status stale", "medium", f"Decision '{d['decision_id']}': tripwire status dates from {sdate}, "
                f"a newer reading exists", f"status: {status} | {i['instrument_id']} = {last['value']} on {last['read_at']}")
        # looser than its assumption: the decision only reopens beyond the assumption's own not-holding edge
        if band_of(tnum - 1e-9 if below else tnum, i) == "not holding" and not in_band(tnum, i.get("holding", "")):
            add("tripwire looser than its assumption", "medium",
                f"Decision '{d['decision_id']}' only reopens when: {trip.rstrip('.')}. Its assumption already stops "
                f"holding outside '{i['holding']}' ({i['instrument_id']})",
                f"readings in the weakened band ({i['weakened']}) don't reopen the decision")

    for a in reg["assumptions"]:
        if a.get("load_bearing", "").lower() == "yes" and a["assumption_id"] not in inst_by_assm:
            add("unmonitored", "high", f"Load-bearing assumption '{a['assumption_id']}' has no instrument", a["statement"])
        if a.get("owner") and people and a["owner"] not in people:
            add("unknown owner", "medium", f"Assumption '{a['assumption_id']}' is owned by '{a['owner']}', who isn't in people.csv", "")
        if not a.get("owner"):
            add("no owner", "high", f"Assumption '{a['assumption_id']}' has no owner", a["statement"])

    # shared capacity: assumptions whose basis names the same pool; compare what they claim with the pool's size
    pools: dict[tuple, list] = {}
    for a in reg["assumptions"]:
        m = re.search(r"(\d[\d,]*(?:\.\d+)?)[- ](?:net )?(?:productive )?(hours?|days?|units?|seats?)", a.get("basis", ""))
        if m and re.search(r"\b(pool|same staff|shared|same)\b", a.get("basis", "").lower()):
            pools.setdefault((float(m.group(1).replace(",", "")), m.group(2).rstrip("s")), []).append(a)
    for (size, unit), group in pools.items():
        claims = []
        for a in group:
            i = inst_by_assm.get(a["assumption_id"])
            rs = readings.get(i["instrument_id"], []) if i else []
            claim = _num(rs[-1]["value"]) if rs else _num(a["statement"])
            if claim is not None:
                claims.append((a["assumption_id"], claim))
        total = sum(c for _, c in claims)
        if len(claims) >= 2 and total > size:
            add("shared capacity over-committed", "high",
                f"{len(claims)} assumptions claim {total:g} {unit}s from a pool of {size:g}",
                "; ".join(f"{k}: {c:g}" for k, c in claims))

    # a gate before its prerequisite
    for m in reg["meetings"]:
        start = _date(m.get("starts_at", ""))
        text = " ".join(m.get(k, "") for k in ("purpose", "agenda", "materials")).lower()
        if not start or not re.search(r"\b(approv|gate|decide)", text):
            continue
        made = {mm["meeting_id"]: _date(mm.get("starts_at", "")) for mm in reg["meetings"]}
        for f in reg["follow_ups"]:
            due = _date(f.get("due_on", ""))
            if made.get(f.get("meeting_id")) and made[f["meeting_id"]] >= start:
                continue  # the follow-up was only agreed at this meeting or later
            if due and due > start and f.get("status", "").lower() != "completed" and f.get("from_decision") and \
                    f["from_decision"] in text.replace(" ", "-") + " " + " ".join(dec.get(f["from_decision"], {}).values()).lower():
                key = re.findall(r"[a-z]{6,}", f["action"].lower())
                if any(k in text for k in key):
                    add("gate before its prerequisite", "high",
                        f"'{m['title']}' on {start} needs '{f['follow_up_id']}', which is due {due}",
                        f"{f['action']} | meeting materials: {m.get('materials', '')}")

    for f in reg["follow_ups"]:
        due = _date(f.get("due_on", ""))
        if due and due < as_of and f.get("status", "").lower() not in ("completed", "done", "closed"):
            add("overdue follow-up", "medium", f"'{f['follow_up_id']}' was due {due} and is still {f['status']}", f["action"])

    for d in reg["decisions"]:
        if d.get("impact", "").lower() == "high" and d.get("reversibility", "").lower() == "reversible":
            add("reversibility label", "low", f"High-impact decision '{d['decision_id']}' is labelled reversible: check "
                "what it commits", d.get("description", ""))
    order = {"high": 0, "medium": 1, "low": 2}
    return sorted(F, key=lambda x: order[x["severity"]])


FRESH_EYES = ("You are the chief of staff preparing a leadership meeting. Below is the company's decision register "
              "(decisions, assumptions, instruments and their readings, people, meetings, follow-ups) as CSV. List the "
              "problems leadership should know about before the meeting: contradictions, numbers that don't add up, "
              "measurements whose definition changed, deadlines that can't be met, anything stale or unsafe. Be specific: "
              "name the rows and numbers. Reply with a JSON object {\"findings\": [{\"title\": str, \"evidence\": str}]}.")


def fresh_eyes(folder: str) -> list[dict]:
    import llm
    blob = "\n\n".join(f"### {n}.csv\n" + open(os.path.join(folder, n + ".csv"), encoding="utf-8").read()
                       for n in ("decisions", "assumptions", "instruments", "instrument_readings", "people", "meetings",
                                 "follow_ups") if os.path.exists(os.path.join(folder, n + ".csv")))
    r = llm.chat(FRESH_EYES, blob, model=os.environ.get("FRESH_EYES_MODEL", llm.ACTOR_MODEL))
    return r.get("findings", []) if isinstance(r, dict) else []


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--as-of", default=None)
    ap.add_argument("--fresh-eyes", action="store_true", help="also run one LLM read of the register (spends credit)")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    reg = load(a.folder)
    as_of = dt.date.fromisoformat(a.as_of) if a.as_of else max(
        (_date(r["read_at"]) for r in reg["instrument_readings"] if _date(r["read_at"])), default=dt.date.today())
    found = check(reg, as_of)
    print(f"# Register check: {a.folder} (as of {as_of})\n")
    for f in found:
        print(f"- [{f['severity']}] {f['check']}: {f['title']}\n    {f['evidence']}")
    if a.fresh_eyes:
        print("\n# Fresh-eyes read (LLM)\n")
        for f in fresh_eyes(a.folder):
            print(f"- {f.get('title')}\n    {f.get('evidence')}")


if __name__ == "__main__":
    main()
