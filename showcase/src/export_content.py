"""Export every number and quote the sites show, from the engine on abderahim-frontend (offline, no LLM calls).
usage: python3 export_content.py <path to rehearsal/> <out.json>"""
import datetime as dt
import json
import re
import sys

sys.path.insert(0, sys.argv[1])
import boundaries  # noqa: E402
import breakplan as bp  # noqa: E402
import leadership as L  # noqa: E402
import precompute  # noqa: E402
import priors as PR  # noqa: E402
import watcher  # noqa: E402
from assumptions import Assumptions  # noqa: E402
from econ import late_realignment_cost, required_effectiveness_ratio  # noqa: E402
from issues import build_issues  # noqa: E402
from world import World, eur  # noqa: E402

W = World.load()
A = Assumptions()
run = boundaries.load_run()
names = {o.customer_id: o.customer for o in W.orders}


def sentences(t):
    return [s for s in re.split(r"(?<=[.!?])\s+", str(t or "").strip()) if s]


def pick(t, phrase=None):
    ss = sentences(t)
    if phrase:
        for s in ss:
            if phrase.lower() in s.lower():
                return s
    return ss[0] if ss else ""


ev = {e.eid: e for e in bp.build_events(W, A)}
base = bp.value_with(W, "sea", "hold", A, ())
drop = base - bp.value_with(W, "sea", "hold", A, (ev["sales:sea_effort_cut"],))
card = boundaries.sales_director_card(W, run)
seen = {s["actor_id"]: s for s in boundaries.who_saw_pay_plan(W, run, 2)}

PRETTY = {"harbor_ridge": "Harbor Ridge", "tallgrass": "Tallgrass", "sea_rival": "SEA rival", "sea_regulator": "SEA regulator",
          "sales_director": "Sales director", "sea_team": "SEA team", "brno": "Brno plant", "ceo": "AI CEO"}
ROLE = {"harbor_ridge": "US distributor", "tallgrass": "US rival", "sea_rival": "Southeast Asia rival",
        "sea_regulator": "Indonesian procurement", "sales_director": "Inside Vireon", "sea_team": "Inside Vireon",
        "brno": "Inside Vireon", "ceo": "Chairs Vireon's response"}
KEY = {"sales_director": "therefore highest", "sea_team": "a third of planned hires", "ceo": "fixes the cause"}

SUR = {"incentive-plan": "the drafted 2027 pay plan is announced", "fitter-3": "a third Brno fitter resigns",
       "tariff-deal": "a US-EU tariff deal lands"}
sur = lambda s: SUR.get(s, s.replace("-", " "))
rounds = []
for r in run["log"]:
    voices = []
    for k, v in r["replies"].items():
        rep = v.get("reply") or {}
        reason = rep.get("reason", "")
        if not reason:
            continue
        cust = k.startswith("customer:")
        voices.append({"id": k, "name": names.get(k.split(":", 1)[1], k) if cust else PRETTY.get(k, k),
                       "role": "US customer" if cust else ROLE.get(k, ""),
                       "side": "inside" if k in ("sales_director", "sea_team", "brno", "ceo") else "outside",
                       "saw_plan": bool(seen.get(k, {}).get("saw_pay_plan")) if r["round"] == 2 else False,
                       "quote": pick(reason, KEY.get(k) if r["round"] == 2 else None)})
    sd = (r["replies"].get("sales_director") or {}).get("reply") or {}
    tm = (r["replies"].get("sea_team") or {}).get("reply") or {}
    rounds.append({"round": r["round"], "date": r["date"], "value": r["evaluation"]["value"],
                   "effort": float(sd.get("sea_effort") or 0), "hiring": float(tm.get("hire_fill_rate") or 0),
                   "response": r.get("response") or "no change", "revealed": [sur(x) for x in r["revealed"]],
                   "chain": [re.sub(r"Surprise: ([\w-]+)", lambda m: "Surprise: " + sur(m.group(1)), re.sub(r"(\w+): (\w+)_(\w+)$", lambda m: f"{m.group(1)}: {m.group(2)} {m.group(3)}", c.split(": ", 1)[1] if ": " in c else c).replace("surprise: ", "Surprise: ").replace("service push", "pushes service")) for c in r["chain"]], "voices": voices})

now, leap = watcher.check(W), watcher.check(W, dt.date(2027, 2, 15), True)
branches = lambda res: [{"name": b["name"], "status": b["status"], "consequence": b["consequence"],
                          "response": b["response"], "owner": b["owner"]} for b in res["branches"]]
instr = lambda res: [{"id": i["instrument_id"], "question": i["question"], "now": i["now"]["value"], "outcome": i["now"]["outcome"],
                      "fired": i["fired"], "unrecorded": i["unrecorded_change"], "response": i["agreed_response"],
                      "owner": i["owner"]} for i in res["instruments"]]

pre = precompute.load()
opts = [{"label": r["label"], "plan": r["plan"], "value": r["expected_value"], "distance": r["distance_to_failure"],
         "live": PR.LIVE_BROKEN.get(r["plan"]), "quick": r["share_of_sampled_worlds_broken"],
         "weak": (" + ".join(r["top_sets"][0]["labels"]) if r["top_sets"] else "nothing within 4 events")}
        for r in pre["options"]]
inst_rows, assm_rows = L.register_rows(W, pre["options"], list(ev.values()))
conf = __import__("story").assumption_conflicts(W) if hasattr(__import__("story"), "assumption_conflicts") else None
ratios = [(p, required_effectiveness_ratio(W, A, p)) for p in (0.0, 0.27, 0.5)]
exp = W.tariff_exposure()
may, never = PR.REALIGN_TIMING["may realign mid-flight"], PR.REALIGN_TIMING["never realigns"]

out = {
    "hero": {"drop": eur(drop), "base": eur(base), "cut": PR.COUNTS[("sales:sea_effort_cut", "misaligned")],
             "cut_aligned": PR.COUNTS[("sales:sea_effort_cut", "aligned")],
             "broken_drafted": PR.LIVE_BROKEN["sea:hold"], "broken_realigned": PR.LIVE_BROKEN["sea_aligned:hold"],
             "broken_us_hold": PR.LIVE_BROKEN["us:hold"], "open_us_orders": eur(exp["list_value"]),
             "extra_duty": eur(exp["extra_duty_if_prices_hold"])},
    "sales_director": {"sentence": pick(card["quote"], "therefore highest"), "full": card["quote"], "date": card["date"],
                       "effort": card["sea_effort"], "passage": card["passage_it_saw"], "brief": card["standing_brief_line"],
                       "cited": card["numbers_cited"], "found": card["numbers_found_in_prompt"],
                       "round1": card["saw_plan_in_round_1"], "inside_saw": card["inside_saw_plan"],
                       "outside_never": card["outside_never_saw"]},
    "realign": {"may": [may[0], may[1], eur(may[2])], "never": [never[0], never[1], eur(never[2])],
                "never_cost": round(PR.never_realign_cost() * 100), "per_week": eur(late_realignment_cost(W, A, 1)["per_week"]),
                "four_weeks": eur(late_realignment_cost(W, A, 4)["cost"])},
    "rounds": rounds,
    "watcher": {"today": now["as_of"], "leap": str(leap["as_of"]), "now": branches(now), "after": branches(leap),
                "instruments": instr(now),
                "steps": [{"date": d, "branches": branches(watcher.check(W, dt.date.fromisoformat(d), d != "2026-11-23")),
                           "fired": [i["id"] for i in instr(watcher.check(W, dt.date.fromisoformat(d), d != "2026-11-23")) if i["fired"]]}
                          for d in ("2026-11-23", "2026-12-15", "2027-01-20", "2027-02-15")]},
    "heatmap": {"rows": [["us", "€6M in the US"], ["sea_aligned", "€6M in SEA, pay plan realigned"],
                         ["sea", "€6M in SEA, as proposed"], ["split", "€3M / €3M split"]],
                "cols": [["hold", "Hold prices"], ["share", "Split the duty 50/50"], ["targeted", "Targeted surcharge"],
                         ["surcharge", "Surcharge everyone"]],
                "cells": {k: list(v) for k, v in PR.LIVE_BROKEN.items()}},
    "decisions": [{"date": d["date"], "label": d.get("date_label") or d.get("when"), "decide": d["decide"],
                   "owner": d["owner"], "why": d["why"]} for d in L.decision_points(W)],
    "options": opts,
    "strengthened": pre["strengthened"],
    "register": {"assumptions": len(assm_rows), "instruments": len(inst_rows),
                 "sample": [{k: r.get(k, "") for k in ("statement", "owner")} for r in assm_rows[:6]],
                 "instr_sample": [{k: r.get(k, "") for k in ("question", "holding", "weakened", "not_holding", "cadence")}
                                  for r in inst_rows[:4]]},
    "ratios": [[p, round(r, 2)] for p, r in ratios],
    "issues": [i.title for i in build_issues(W)],
    "opportunities": [{"title": o["title"], "evidence": o["evidence"]} for o in L.opportunities(W)],
    "prereads": [{"person": p["person"], "question": p["question"]} for p in L.prereads(W)],
    "haiku": {"broken": {k: list(v) for k, v in PR.LIVE_BROKEN_HAIKU.items()}, "effort": {k: list(v) for k, v in PR.HAIKU_EFFORT_CUT.items()},
              "reserve": {k: list(v) for k, v in PR.HAIKU_CEO_RESERVE.items()}},
}
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("ok", len(rounds), "rounds,", len(opts), "options,", len(out["decisions"]), "decisions,", len(out["issues"]), "issues")
