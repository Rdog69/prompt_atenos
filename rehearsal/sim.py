"""Strategic response rehearsal: Vireon's answer to the 15% US tariff.

Follows the Atenos framework: choose a move -> actors react -> code updates the
world -> company responds -> next round with a surprise -> compare.

    py -3 sim.py --offline                       # rule-based actors, no key needed
    py -3 sim.py --move targeted                 # LLM actors via OpenRouter
    py -3 sim.py --judge harbor_ridge            # you play Harbor Ridge
    py -3 sim.py --company manual                # you make Vireon's responses
    py -3 sim.py --compare --offline             # run every move and compare
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import os
import sys
from dataclasses import dataclass, field

from actors import ACTORS, actor_prompt, dumps
from llm import LLMError, chat_json
from world import MOVES, TODAY, World, eur, move_surcharge, schedule_brno

ROUND_DATES = [TODAY, dt.date(2026, 12, 15), dt.date(2027, 1, 20)]
OVERTIME_WEEKS = 17.6  # case date to last planned ship date (2027-03-26)

# Surprise library. 'source' says whether it is in the data or a labelled scenario.
SURPRISES = {
    "incentive-plan": {"date": "2026-12", "source": "data: incentive_plan_2027.csv (dated December 2026)",
                       "text": "The 2027 incentive plan is published: sales director bonus 60% on US bookings growth via "
                               "Harbor Ridge; one-time bonus for opening a US sales office; 1.5x commission only for North "
                               "America; SEA teams on flat quotas, SEA new hires no commission for 6 months; executive share "
                               "awards vest only if the Americas reach 25% of revenue, SEA does not count; Harbor Ridge rebate "
                               "paid from the international growth budget."},
    "tariff-deal": {"date": "2027-01", "source": "scenario (README: the demo scripts a January 2027 tariff deal)",
                    "text": "A US-EU deal is announced: the tariff on EU process equipment returns to 5% for shipments "
                            "from 1 February 2027. Orders shipping after that date pay 5%."},
    "fitter-3": {"date": "2026-12", "source": "scenario (assumption: one more fitter, -40 h/wk)",
                 "text": "A third Brno fitter resigns, effective immediately. US assembly capacity falls by 40 hours a week."},
}
DEFAULT_SURPRISES = ["incentive-plan", "tariff-deal"]


@dataclass
class State:
    move: str
    round: int = 0
    revealed: list[str] = field(default_factory=list)
    cancelled: set[str] = field(default_factory=set)
    service_dropped: set[str] = field(default_factory=set)
    shares: dict[str, float] = field(default_factory=dict)       # customer -> fraction of surcharge paid
    delays: dict[str, int] = field(default_factory=dict)          # customer -> weeks (negative = expedite)
    promised: set[str] = field(default_factory=set)               # customers promised earlier delivery
    concession: dict[str, float] = field(default_factory=dict)    # customer -> fraction of surcharge waived
    brno_hours: float = 368.0
    overtime_hours: float = 0.0
    overtime_cost_per_hour: float = 0.0
    rival_targets: set[str] = field(default_factory=set)
    log: list[dict] = field(default_factory=list)


# ---------------------------------------------------------------- code-side world update
def duty_rate(o, st: State) -> float:
    if "tariff-deal" in st.revealed and o.ship_date >= dt.date(2027, 2, 1):
        return 0.05
    return 0.15


def surcharge_for(o, st: State) -> float:
    """A tariff surcharge only passes through duty above the old 5% rate; it
    falls away for orders that ship after a tariff deal."""
    cap = max(0.0, duty_rate(o, st) - 0.05)
    return min(move_surcharge(st.move, o), cap) * (1 - st.concession.get(o.customer_id, 0.0))


def pnl(w: World, st: State) -> dict:
    margin, lines = 0.0, []
    for o in w.orders:
        if o.customer_id in st.cancelled:
            m = 0.0
        else:
            paid = surcharge_for(o, st) * st.shares.get(o.customer_id, 1.0)
            m = o.margin(duty_rate(o, st), surcharge=paid)
        margin += m
        lines.append((o.customer_id, m))
    ot = st.overtime_hours * st.overtime_cost_per_hour * OVERTIME_WEEKS
    service = sum(o.service_contract_value for o in w.orders if o.customer_id in st.service_dropped)
    return {"equipment_margin": margin, "overtime_cost": ot, "net_margin": margin - ot,
            "service_lost_per_year": service, "cancelled": sorted(st.cancelled)}


def capacity_check(w: World, st: State) -> dict:
    sched = schedule_brno(w.orders, st.brno_hours + st.overtime_hours, delays=st.delays, cancelled=st.cancelled)
    late = [s for s in sched if s["slip_days"] > 0]
    by_cust = {o.order_id: o.customer_id for o in w.orders}
    broken = [s for s in late if by_cust[s["order"]] in st.promised]
    return {"hours_per_week": st.brno_hours + st.overtime_hours, "late": late, "broken_promises": broken}


def orders_ctx(w: World, st: State) -> list[dict]:
    return [{"customer_id": o.customer_id, "customer": o.customer, "segment": o.segment, "status": o.status,
             "ship_date": (o.ship_date + dt.timedelta(weeks=st.delays.get(o.customer_id, 0))).isoformat(),
             "protection": o.protection, "list_value": o.list_value, "cancelled": o.customer_id in st.cancelled}
            for o in w.orders]


# ---------------------------------------------------------------- actors
def ask(actor_id: str, w: World, st: State, situation: dict, offline: bool, judge: str | None) -> dict:
    actor = ACTORS[actor_id]
    if judge == actor_id:
        return ask_judge(actor, situation)
    if offline:
        return actor.offline(situation)
    system, user = actor_prompt(actor, w, "SITUATION:\n" + dumps(situation))
    try:
        return chat_json(system, user)
    except LLMError as e:
        print(f"  ! {actor.name}: {e} -> offline policy", file=sys.stderr)
        return actor.offline(situation)


def ask_judge(actor, situation: dict) -> dict:
    print(f"\n>>> YOU ARE {actor.name.upper()}. Situation:\n{dumps({k: situation[k] for k in ('date', 'move', 'move_text', 'events') if k in situation})}")
    if actor.actor_id == "harbor_ridge":
        stance = input("stance [support/conditional/resist]: ").strip() or "conditional"
        demand = {"type": "none"}
        if stance == "conditional":
            t = input("demand [expedite/cost_share]: ").strip() or "expedite"
            ids = input("customer ids (comma sep, blank = protection customers): ").strip()
            ids = [x.strip() for x in ids.split(",") if x.strip()] or [o["customer_id"] for o in situation["orders"] if o["protection"]]
            demand = {"type": t, "customer_ids": ids}
            if t == "expedite":
                demand["weeks_earlier"] = int(input("weeks earlier [3]: ") or 3)
            else:
                demand["vireon_share_of_concession"] = float(input("share of surcharge Vireon waives [0.5]: ") or 0.5)
        msg = input("message to Vireon: ").strip()
        return {"stance": stance, "demand": demand, "message_to_vireon": msg, "reason": "judge", "evidence": "judge"}
    raw = input(f"JSON reply ({actor.schema}):\n")
    return json.loads(raw)


# ---------------------------------------------------------------- one round
def play_round(w: World, st: State, offline: bool, judge: str | None, company: str) -> dict:
    date = ROUND_DATES[min(st.round, len(ROUND_DATES) - 1)]
    events = [SURPRISES[e] | {"id": e} for e in st.revealed]
    base = {"date": date.isoformat(), "round": st.round + 1, "move": st.move, "move_text": MOVES[st.move],
            "surcharges": {o.customer_id: round(surcharge_for(o, st), 3) for o in w.orders},
            "orders": orders_ctx(w, st), "events": events, "revealed": st.revealed,
            "previous_rounds": [{k: r[k] for k in ("round", "summary")} for r in st.log]}
    rec = {"round": st.round + 1, "date": date.isoformat(), "move": st.move, "events": [e["id"] for e in events]}

    # 2. actors react, in sequence, each seeing what came before
    hr = ask("harbor_ridge", w, st, base, offline, judge)
    rec["harbor_ridge"] = hr
    cust = ask("customers", w, st, base | {"harbor_ridge": hr, "rival_targets": sorted(st.rival_targets)}, offline, judge)
    rec["customers"] = cust
    reactions = [r for r in cust.get("reactions", []) if r.get("customer_id") in {o.customer_id for o in w.orders}]
    rival = ask("tallgrass", w, st, base | {"last_reactions": reactions}, offline, judge)
    rec["tallgrass"] = rival
    demand = hr.get("demand") or {}
    brno = ask("brno", w, st, base | {"expedite_requested": demand.get("type") == "expedite", "harbor_ridge_demand": demand},
               offline, judge)
    rec["brno"] = brno

    # 3. code updates the world
    for r in reactions:
        cid, a = r["customer_id"], r.get("action", "accept")
        if a == "cancel":
            st.cancelled.add(cid)
        elif a == "share":
            st.shares[cid] = max(0.0, min(1.0, float(r.get("share_of_surcharge_paid", 0.5))))
        elif a == "delay":
            st.delays[cid] = st.delays.get(cid, 0) + max(0, min(12, int(r.get("delay_weeks", 2))))
        if r.get("drop_service_contract"):
            st.service_dropped.add(cid)
    if rival.get("action") in ("target_customers", "price_cut", "lead_time_push"):
        st.rival_targets |= set(rival.get("customer_ids") or [])
    st.brno_hours = float(max(0, min(600, brno.get("hours_per_week", st.brno_hours))))
    offered_ot = float(max(0, min(120, brno.get("overtime_hours_per_week", 0))))
    ot_cost = float(max(0, brno.get("overtime_cost_per_hour_eur", 60) or 60))

    # 4. company responds to Harbor Ridge's demand (and Brno's overtime offer)
    options = response_options(w, st, demand, offered_ot, ot_cost)
    choice = choose_response(options, company)
    choice["apply"](st)
    rec["company_response"] = choice["label"]

    rec["pnl"] = pnl(w, st)
    rec["capacity"] = capacity_check(w, st)
    rec["summary"] = summarize(rec)
    st.log.append(rec)
    st.round += 1
    return rec


def response_options(w: World, st: State, demand: dict, offered_ot: float, ot_cost: float) -> list[dict]:
    opts = [{"label": "Decline Harbor Ridge's demand; keep the move", "apply": lambda s: None}]
    t = demand.get("type")
    ids = [c for c in (demand.get("customer_ids") or []) if c not in st.cancelled]
    if t == "expedite" and ids:
        wk = max(1, min(8, int(demand.get("weeks_earlier", 3))))

        def accept_exp(s, ot=0.0):
            for c in ids:
                s.delays[c] = s.delays.get(c, 0) - wk
                s.promised.add(c)
            s.overtime_hours, s.overtime_cost_per_hour = ot, ot_cost
        opts.append({"label": f"Promise {len(ids)} customers delivery {wk} weeks earlier (no overtime)",
                     "apply": lambda s: accept_exp(s)})
        if offered_ot:
            opts.append({"label": f"Promise earlier delivery and buy {offered_ot:.0f} h/wk overtime at €{ot_cost:.0f}/h",
                         "apply": lambda s: accept_exp(s, offered_ot)})
    if t == "cost_share" and ids:
        v = max(0.0, min(1.0, float(demand.get("vireon_share_of_concession", 0.5))))
        opts.append({"label": f"Waive {v:.0%} of the surcharge for {len(ids)} customers",
                     "apply": lambda s: s.concession.update({c: v for c in ids})})
    for m in MOVES:
        if m != st.move:
            opts.append({"label": f"Switch move to '{m}': {MOVES[m]}", "apply": lambda s, m=m: setattr(s, "move", m)})
    # attach a preview of consequences to each option (code, not LLM)
    for o in opts:
        trial = copy.deepcopy(st)
        o["apply"](trial)
        p, c = pnl(w, trial), capacity_check(w, trial)
        o["net_margin"], o["late"], o["broken"] = p["net_margin"], len(c["late"]), len(c["broken_promises"])
        o["preview"] = f"net margin {eur(p['net_margin'])}, late orders {o['late']}, broken promises {o['broken']}"
    return opts


def choose_response(options: list[dict], company: str) -> dict:
    if company == "manual":
        print("\n>>> VIREON LEADERSHIP: choose a response")
        for i, o in enumerate(options):
            print(f"  [{i}] {o['label']}  ->  {o['preview']}")
        i = int(input("choice: ") or 0)
        return options[max(0, min(len(options) - 1, i))]
    # auto policy: keep the move; accept a demand only if it breaks no promise, else decline
    candidates = [o for o in options if not o["label"].startswith("Switch")]
    safe = [o for o in candidates if o["broken"] == 0]
    return max(safe or candidates[:1], key=lambda o: o["net_margin"])


def summarize(rec: dict) -> str:
    c = rec["customers"].get("reactions", [])
    acts = {}
    for r in c:
        acts[r.get("action", "?")] = acts.get(r.get("action", "?"), 0) + 1
    p, cap = rec["pnl"], rec["capacity"]
    return (f"R{rec['round']} {rec['date']} move={rec['move']}: customers {acts}; Harbor Ridge {rec['harbor_ridge'].get('stance')}"
            f" ({(rec['harbor_ridge'].get('demand') or {}).get('type', 'none')}); Tallgrass {rec['tallgrass'].get('action')};"
            f" response: {rec['company_response']}; net margin {eur(p['net_margin'])}; service lost {eur(p['service_lost_per_year'])}/yr;"
            f" late {len(cap['late'])}; broken promises {len(cap['broken_promises'])}")


# ---------------------------------------------------------------- run / compare
def run(move: str, rounds: int, surprises: list[str], offline: bool, judge: str | None, company: str,
        verbose: bool = True) -> State:
    w, st = World.load(), State(move=move)
    for r in range(rounds):
        if r > 0 and r - 1 < len(surprises):
            st.revealed.append(surprises[r - 1])
            if surprises[r - 1] == "fitter-3":
                st.brno_hours -= 40
        rec = play_round(w, st, offline, judge, company)
        if verbose:
            print(rec["summary"])
            for k in ("harbor_ridge", "tallgrass", "brno", "sales_director"):
                if k in rec:
                    msg = rec[k].get("message_to_vireon") or rec[k].get("offer") or rec[k].get("position") or rec[k].get("recommendation")
                    if msg:
                        print(f"    {ACTORS[k].name}: {msg}")
            for s in rec["capacity"]["broken_promises"]:
                print(f"    !! promise broken: {s['customer']} due {s['due']}, ready {s['finish']} (+{s['slip_days']}d)")
    # sales director reacts once at the end, having seen everything
    rec = st.log[-1]
    rec["sales_director"] = ask("sales_director", w, st, {"date": rec["date"], "move": st.move, "revealed": st.revealed,
                                                          "rounds": [r["summary"] for r in st.log]}, offline, judge)
    if verbose:
        print(f"    Sales director pushes for {rec['sales_director'].get('pushes_for')}: {rec['sales_director'].get('recommendation')}")
    return st


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--move", choices=list(MOVES), default="targeted")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--surprises", default=",".join(DEFAULT_SURPRISES))
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--judge", choices=list(ACTORS), default=None)
    ap.add_argument("--company", choices=["auto", "manual"], default="auto")
    ap.add_argument("--compare", action="store_true")
    a = ap.parse_args()
    surprises = [s for s in a.surprises.split(",") if s]
    os.makedirs("runs", exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")

    if a.compare:
        rows = []
        for m in MOVES:
            print(f"\n######## move: {m}")
            st = run(m, a.rounds, surprises, a.offline, None, "auto")
            p = pnl(World.load(), st)
            rows.append((m, p, st))
        print("\n== Compare (same actors, same surprises)")
        for m, p, st in sorted(rows, key=lambda x: -(x[1]["net_margin"] - x[1]["service_lost_per_year"])):
            print(f"  {m:10s} net margin {eur(p['net_margin']):>8s}  service lost {eur(p['service_lost_per_year']):>7s}/yr  "
                  f"cancelled {len(p['cancelled'])}  broken promises {len(st.log[-1]['capacity']['broken_promises'])}")
        logs = {m: st.log for m, _, st in rows}
    else:
        st = run(a.move, a.rounds, surprises, a.offline, a.judge, a.company)
        logs = {a.move: st.log}
    path = os.path.join("runs", f"run-{stamp}{'-offline' if a.offline else ''}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=1, default=str, ensure_ascii=False)
    print(f"\nlog: {path}")


if __name__ == "__main__":
    main()
