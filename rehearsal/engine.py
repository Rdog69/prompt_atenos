"""Strategic Response Simulation engine (Atenos framework), coupled Vireon case.

Round:  surprises -> phase 1 (partners, rivals, regulator, inside actors) -> phase 2 (each customer,
        seeing peers' visible moves) -> phase 3 (Brno, seeing partner demands) -> code applies replies
        -> company responds (options previewed in euros) -> evaluate -> log + failure chain.
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import sys

import grounding
from actors import Actor, build_actors, common_context, dumps, system_prompt
from assumptions import Assumptions
from econ import ALLOC, SPEARHEAD_MOVES, TARIFF_MOVES, State, capacity_check, evaluate, ship_finish, surcharge_for
from llm import LLMError, chat_many
from world import TODAY, World, eur

ROUND_DATES = [TODAY, dt.date(2026, 12, 15), dt.date(2027, 1, 20), dt.date(2027, 3, 1)]
SURPRISES = {
    "incentive-plan": {"public": False, "source": "data: incentive_plan_2027.csv (dated December 2026)",
                       "text": "The 2027 incentive plan is announced: sales director bonus 60% on US bookings growth through "
                               "Harbor Ridge and 40% on group bookings; one-time bonus for opening a US sales office; 1.5x "
                               "commission only for North America; SEA teams on flat quotas with no accelerator; SEA new hires "
                               "get no commission for six months; executive share awards vest only if the Americas reach 25% "
                               "of group revenue by 2028, SEA revenue does not count; Harbor Ridge's 3% growth rebate is paid "
                               "from the international growth budget.",
                       # what gets announced if leadership realigned the plan before signing (a modelled lever)
                       "text_if_aligned": "The 2027 incentive plan is announced, REALIGNED by leadership before signing: the "
                               "sales director's bonus is weighted on spearhead-market (Southeast Asia) bookings and group "
                               "bookings; the 1.5x new-market accelerator applies to Southeast Asia; SEA new hires earn "
                               "commission from day one; executive share awards count Southeast Asia revenue. Harbor Ridge's "
                               "3% growth rebate is still paid from the international growth budget."},
    "fitter-3": {"public": False, "source": "scenario (assumption: one more Brno fitter leaves)",
                 "text": "A third Brno separator fitter resigns, effective immediately."},
    "tariff-deal": {"public": True, "source": "scenario (README: the demo env scripts a January 2027 tariff deal)",
                    "text": "A US-EU deal is announced: the US tariff on EU process equipment returns to 5% for shipments "
                            "from 1 February 2027, and tariffs on EU pumps are expected to end."},
    "harbor-rival-line": {"public": True, "source": "scenario (assumption)",
                          "text": "Harbor Ridge signs a distribution agreement for a US pump maker's competing line."},
    "sea-hire-poached": {"public": False, "known_to": ["sea_rival"], "source": "scenario (assumption; the SEA rival runs a service centre in Ho Chi Minh City)",
                         "text": "The regional SEA rival hires away two experienced Vireon sellers in Singapore."},
    "tallgrass-price-cut": {"public": True, "source": "scenario (assumption)",
                            "text": "Tallgrass Pump Works cuts US list prices by 5% on separators and dosing pumps."},
    # trigger text from Abdo's regulator calibration (abderahim: rehearsal/experiments.py TRIGGER,
    # results/regulator_calibration.md): with it both models act 10/10, without a trigger 0/10
    "sea-local-content-consultation": {
        "public": True, "source": "scenario (trigger from Abdo's regulator calibration; probability is an assumption)",
        "text": "Indonesia's Ministry of Public Works opens a public consultation on raising TKDN domestic-content thresholds "
                "for imported water-treatment pumps in utility tenders, after foreign suppliers won 6 of the last 10 large "
                "utility tenders."},
}
DEFAULT_SCHEDULE = {2: ["incentive-plan", "fitter-3"], 3: ["tariff-deal"]}

# Shock library for sampled rehearsals: (round, probability, source of the probability)
SHOCK_LIBRARY = {
    "incentive-plan": (2, 1.00, "data: the plan is dated December 2026"),
    "fitter-3": (2, 0.30, "assumption"),
    "tariff-deal": (3, 0.27, "prediction market: 27% that tariffs end within 12 months (proxy)"),
    "harbor-rival-line": (3, 0.20, "assumption"),
    "sea-hire-poached": (3, 0.25, "assumption"),
    "tallgrass-price-cut": (2, 0.20, "assumption"),
    "sea-local-content-consultation": (2, 0.15, "assumption (same 15% as breakplan's regulator event)"),  # last: keeps earlier draws
}


def sample_schedule(seed: int) -> dict[int, list[str]]:
    import random
    rng = random.Random(10_000 + seed)
    out: dict[int, list[str]] = {}
    for name, (rnd, p, _) in SHOCK_LIBRARY.items():
        if rng.random() < p:
            out.setdefault(rnd, []).append(name)
    return out


def apply_shock(st: State, name: str, A: Assumptions) -> None:
    """Direct state effects of a shock (everything else is left to the actors' reactions)."""
    # harbor-rival-line and sea-hire-poached act persistently inside econ.spearhead_value (so an actor's
    # same-round reply cannot silently undo them)
    if name == "fitter-3":
        st.brno_hours = max(0.0, st.brno_hours - A["fitter_loss_hours"])
    elif name == "tallgrass-price-cut":
        st.us_rival = "price_cut"
    elif name == "sea-local-content-consultation":
        st.sea_consultation = True  # a ministry consultation is open, so a binding rule becomes possible next round


def parse_schedule(s: str | None) -> dict[int, list[str]]:
    if not s:
        return dict(DEFAULT_SCHEDULE)
    out = {}
    for part in s.split(";"):
        if part.strip():
            r, names = part.split(":")
            out[int(r)] = [n.strip() for n in names.split(",") if n.strip()]
    return out


# ---------------------------------------------------------------- asking actors
def actor_ctx(a: Actor, w: World, st: State, A: Assumptions, base: dict) -> dict:
    ctx = a.context(w, st, A, base) if a.context else dict(base)
    if a.actor_id.startswith("customer:"):
        cid = a.actor_id.split(":")[1]
        broken = {s["order"] for s in capacity_check(w, st, A)["broken_promises"]}
        order = next(o for o in w.orders if o.customer_id == cid)
        ctx |= {"vireon_promised_you_earlier_delivery": cid in st.promised,
                "vireon_promise_broken": order.order_id in broken}
    elif a.actor_id == "harbor_ridge":
        fin = ship_finish(w, st, A)  # the same ship dates finance prices duty on
        ctx |= {"open_orders": [{"customer_id": o.customer_id, "customer": o.customer, "ship_date": o.ship_date.isoformat(),
                                 "status": o.status, "price_protection_requested": o.protection,
                                 "surcharge_share_of_list": round(surcharge_for(o, st, A, fin), 3),
                                 "surcharge_eur": round(surcharge_for(o, st, A, fin) * o.list_value),
                                 "list_value_eur": o.list_value,
                                 "cancelled": o.customer_id in st.cancelled} for o in w.orders],
                "total_surcharge_eur_on_open_orders": round(sum(surcharge_for(o, st, A, fin) * o.list_value for o in w.orders
                                                                 if o.customer_id not in st.cancelled)),
                "scheduled_protection_customers": [o.customer_id for o in w.orders if o.protection and o.status == "scheduled"
                                                   and o.customer_id not in st.cancelled],
                "broken_delivery_promises": [s["customer"] for s in capacity_check(w, st, A)["broken_promises"]]}
    elif a.actor_id == "tallgrass":
        ctx |= {"unhappy_customers": sorted({w_o.customer_id for w_o in w.orders
                                             for m in st.public_moves if m["customer"] == w_o.customer}),
                "protection_customers": [o.customer_id for o in w.orders if o.protection]}
    elif a.actor_id == "brno":
        ctx |= {"brno_hours_now": st.brno_hours, "expedite_requested": st.harbor_demand.get("type") == "expedite",
                "harbor_ridge_demand": st.harbor_demand}
    return ctx


def ask_phase(actors: list[Actor], w: World, st: State, A: Assumptions, bases: dict, mode: str,
              judge: str | None, seed: int) -> dict[str, dict]:
    out, jobs, keys = {}, [], []
    for a in actors:
        base = dict(bases["inside" if a.side == "inside" else "outside"])
        known = [SURPRISES[x]["text"] for x in st.revealed if a.actor_id in SURPRISES[x].get("known_to", [])]
        if known:
            base["new_developments"] = base["new_developments"] + known
        ctx = actor_ctx(a, w, st, A, base)
        if judge and a.actor_id == judge:
            out[a.actor_id] = {"reply": ask_judge(a, ctx), "source": "judge", "grounding": None}
        elif mode == "offline":
            out[a.actor_id] = {"reply": a.offline(ctx), "source": "offline", "grounding": None}
        else:
            sysmsg, user = system_prompt(a, w, st, A), "SITUATION:\n" + dumps(ctx)
            jobs.append((sysmsg, user)); keys.append((a, ctx, sysmsg + user))
    if jobs:
        replies = chat_many(jobs, seed=seed, temperature=0.8)
        for (a, ctx, prompt), r in zip(keys, replies):
            if isinstance(r, LLMError) or not isinstance(r, dict):
                print(f"  ! WARNING: {a.name}: {r} -> RULE-BASED offline policy used for this reply "
                      f"(logged as source=offline-fallback; don't report it as AI behaviour)", file=sys.stderr)
                out[a.actor_id] = {"reply": a.offline(ctx), "source": "offline-fallback", "grounding": None}
            else:
                out[a.actor_id] = {"reply": r, "source": "llm", "grounding": grounding.check(r, prompt)}
    return out


def ask_judge(a: Actor, ctx: dict) -> dict:
    print(f"\n>>> YOU ARE {a.name.upper()}\n{dumps({k: v for k, v in ctx.items() if k not in ('recent_public_events',)})}")
    if a.actor_id == "harbor_ridge":
        stance = input("stance [support/conditional/resist]: ").strip() or "conditional"
        demand = {"type": "none"}
        if stance == "conditional":
            t = input("demand [expedite/cost_share]: ").strip() or "expedite"
            ids = [x.strip() for x in input("customer ids (blank = scheduled protection customers): ").split(",") if x.strip()]
            demand = {"type": t, "customer_ids": ids or ctx["scheduled_protection_customers"]}
            if t == "expedite":
                demand["weeks_earlier"] = int(input("weeks earlier [3]: ") or 3)
            else:
                demand["vireon_share_of_concession"] = float(input("share Vireon waives [0.5]: ") or 0.5)
        return {"stance": stance, "demand": demand, "message_to_vireon": input("message to Vireon: "), "reason": "judge"}
    return json.loads(input(f"JSON reply ({a.schema}):\n"))


# ---------------------------------------------------------------- company responses
def response_options(w: World, st: State, A: Assumptions) -> list[dict]:
    opts = [{"label": "Continue as planned", "apply": lambda s: None}]
    d = st.harbor_demand or {}
    ids = [c for c in (d.get("customer_ids") or []) if c not in st.cancelled and c in {o.customer_id for o in w.orders}]
    if d.get("type") == "expedite" and ids:
        wk = int(max(1, min(8, d.get("weeks_earlier", 3) or 3)))

        def promise(s, ot):
            for c in ids:
                s.delays[c] = s.delays.get(c, 0) - wk
                s.promised.add(c)
            s.overtime_hours = ot
            s.harbor_stance = "support"
        opts.append({"label": f"Accept Harbor Ridge: promise {len(ids)} accounts delivery {wk} weeks earlier",
                     "apply": lambda s: promise(s, 0.0)})
        if st.offered_overtime:
            ot = st.offered_overtime
            opts.append({"label": f"Accept Harbor Ridge and buy {ot:.0f} h/wk Brno overtime",
                         "apply": lambda s: promise(s, ot)})
    if d.get("type") == "cost_share" and ids and st.tariff not in ("hold", "us_assembly"):  # nothing to waive otherwise
        v = max(0.0, min(1.0, float(d.get("vireon_share_of_concession", 0.5) or 0.5)))

        def waive(s):
            s.concession.update({c: v for c in ids}); s.harbor_stance = "support"
        opts.append({"label": f"Accept Harbor Ridge: waive {v:.0%} of the surcharge for {len(ids)} accounts", "apply": waive})
    for m in TARIFF_MOVES:
        if m != st.tariff:
            opts.append({"label": f"Switch tariff response to '{m}'", "apply": lambda s, m=m: s.set_tariff(m)})
    if st.spearhead in ("sea", "split") and not st.incentives_aligned:
        def realign(s):
            s.incentives_aligned = True
            if s.spearhead == "sea":
                s.spearhead = "sea_aligned"
        opts.append({"label": "Realign the 2027 incentive plan with the spearhead market", "apply": realign})
    if st.spearhead in ("sea", "sea_aligned") and st.reserve_m == 0:
        opts.append({"label": f"Hold €{A['us_reserve_m']:.0f}M of the budget as a US option (deploy only if tariffs end)",
                     "apply": lambda s: setattr(s, "reserve_m", A["us_reserve_m"])})
    if st.spearhead != "split":
        opts.append({"label": "Re-split the spearhead budget €3M SEA / €3M US", "apply": lambda s: setattr(s, "spearhead", "split")})
    if st.harbor_stance == "conditional":
        # assumption: a declined condition reads as resistance. Wrapped into apply so the preview and the
        # executed choice go through the same state transition.
        def declining(f):
            def apply(s):
                f(s)
                if s.harbor_stance == "conditional":
                    s.harbor_stance = "resist"
            return apply
        for o in opts:
            o["apply"] = declining(o["apply"])
    for o in opts:
        trial = copy.deepcopy(st)
        o["apply"](trial)
        e = evaluate(w, trial, A)
        o["value"], o["broken"] = e["value"], len(e["capacity"]["broken_promises"])
        o["preview"] = f"value {eur(e['value'])}, broken promises {o['broken']}"
    return opts


CEO_SYSTEM = """You are Elina Kallio, President and CEO of Vireon (people.csv), chairing the leadership team.
Each round you see what customers, the US distributor, rivals, regulators and your own organisation just did and said,
and a menu of responses. Finance computed each option's consequence from the data (value in euros = equipment margin
- overtime - service margin lost over the horizon + 2027 spearhead margin; broken promises = delivery dates promised to
customers that Brno can no longer meet).
IMPORTANT: the computed consequence is measured BEFORE anyone reacts to your choice. It does not include how customers,
the distributor or rivals will respond next round. Use what they said this round to judge that yourself.
Pick ONE option by index. Weigh relationships, credibility and risk, not only the euro figure.
Reply with ONE JSON object: {"choice": int, "reason": "...", "evidence": "..."}"""


def ceo_choose(options: list[dict], st: State, rec: dict, seed: int, can_switch: bool = False) -> tuple[dict, dict | None]:
    """LLM CEO picks among code-previewed options; falls back to the auto policy. By default the CEO may only take
    contingency actions, so a rehearsal tests the move it was asked to test (switching is for judge/manual play)."""
    if not can_switch:
        options = [o for o in options if not o["label"].startswith(("Switch", "Re-split"))]
    menu = [{"index": i, "option": o["label"], "computed_consequence_before_reactions": o["preview"]}
            for i, o in enumerate(options)]
    said = {}
    for k, v in rec["replies"].items():
        r = v["reply"]
        msg = r.get("message_to_vireon") or r.get("offer") or r.get("position") or r.get("recommendation")
        if msg and not k.startswith("customer:"):
            said[k] = str(msg)[:300]
    situation = {"date": rec["date"], "round": rec["round"], "current_moves": {"spearhead": SPEARHEAD_MOVES[st.spearhead],
                 "tariff": TARIFF_MOVES[st.tariff]}, "what_happened_this_round": rec["chain"] or ["no notable changes"],
                 "what_actors_said": said, "new_developments": [SURPRISES[s]["text_if_aligned"] if st.incentives_aligned and SURPRISES[s].get("text_if_aligned")
                                      else SURPRISES[s]["text"] for s in st.revealed],
                 "previous_rounds": [r["summary"] for r in st.log], "options": menu}
    user = "SITUATION:\n" + dumps(situation)
    rs = chat_many([(CEO_SYSTEM, user)], seed=seed, temperature=0.4)
    r = rs[0]
    if isinstance(r, dict) and isinstance(r.get("choice"), int) and 0 <= r["choice"] < len(options):
        return options[r["choice"]], {"reply": r, "grounding": grounding.check(r, CEO_SYSTEM + user)}
    print(f"  ! CEO chair: {r} -> auto policy", file=sys.stderr)
    return choose(options, "auto"), None


def choose(options: list[dict], company: str, st: State | None = None) -> dict:
    if company == "manual":
        print("\n>>> VIREON LEADERSHIP: choose a response")
        for i, o in enumerate(options):
            print(f"  [{i}] {o['label']}  ->  {o['preview']}")
        return options[max(0, min(len(options) - 1, int(input("choice: ") or 0)))]
    # auto: keep the move under test; only take contingency actions (switching moves is for manual/judge play)
    options = [o for o in options if not o["label"].startswith(("Switch", "Re-split"))]
    # The preview is measured before anyone reacts, so it can't see that realigning the pay plan restores effort next
    # round. Rule (labelled): realign once the drafted plan has visibly cut SEA effort, which is what the AI CEO did in
    # 4 of 4 Haiku runs and usually did in Abdo's Qwen worlds.
    realign = next((o for o in options if o["label"].startswith("Realign")), None)
    if realign and st is not None and st.sea_effort < 0.6:
        return realign
    safe = [o for o in options if o["broken"] == 0] or options
    best = max(o["value"] for o in safe)
    # prefer the least disruptive option among those within €1k of the best
    return next(o for o in safe if o["value"] >= best - 1_000)


# ---------------------------------------------------------------- failure chains from state changes
def snapshot(st: State) -> dict:
    return {"cancelled": set(st.cancelled), "service": set(st.service_dropped), "sea_effort": st.sea_effort,
            "hire_fill": st.hire_fill, "block": st.sea_local_content_block, "harbor": st.harbor_stance,
            "sea_rival": st.sea_rival, "us_rival": st.us_rival, "brno": st.brno_hours, "revealed": list(st.revealed)}


def state_events(b: dict, a: dict, w: World) -> list[str]:
    name = {o.customer_id: o.customer for o in w.orders}
    ev = [f"surprise: {s}" for s in a["revealed"] if s not in b["revealed"]]
    ev += [f"{name[c]} cancels" for c in sorted(a["cancelled"] - b["cancelled"])]
    ev += [f"{name[c]} drops service contract" for c in sorted(a["service"] - b["service"])]
    if a["sea_effort"] < b["sea_effort"] - 0.05:
        ev.append(f"sales director's SEA effort falls to {a['sea_effort']:.0%} of full")
    if a["hire_fill"] < b["hire_fill"] - 0.05:
        ev.append(f"SEA hiring falls to {a['hire_fill']:.0%} of plan")
    if a["block"] > b["block"] + 0.01:
        ev.append(f"SEA local-content rule blocks {a['block']:.0%} of SEA growth")
    if a["harbor"] != b["harbor"] and a["harbor"] in ("conditional", "resist"):
        ev.append(f"Harbor Ridge turns {a['harbor']}")
    if a["sea_rival"] != b["sea_rival"] and a["sea_rival"] != "hold":
        ev.append({"price_cut": "SEA rival cuts prices", "service_push": "SEA rival pushes service"}.get(
            a["sea_rival"], f"SEA rival: {a['sea_rival']}"))
    if a["us_rival"] != b["us_rival"] and a["us_rival"] != "hold":
        ev.append({"price_cut": "Tallgrass cuts US prices", "service_push": "Tallgrass courts accounts on lead time and service"}.get(
            a["us_rival"], f"Tallgrass: {a['us_rival']}"))
    if a["brno"] < b["brno"] - 1:
        ev.append(f"Brno capacity falls to {a['brno']:.0f} h/wk")
    return ev


# ---------------------------------------------------------------- round + run
def play_round(w, st: State, A, actors, mode, judge, company, seed, new_surprises=(), ceo_can_switch=False,
               forced: str | None = None) -> dict:
    """One round. `forced` names the response to take (a label from response_options), as when a player chooses it in
    the game; otherwise `company` decides (auto, manual or the LLM CEO)."""
    if st.round > 0:  # lock in the capacity the previous round ran at, from its date until this round's
        st.capacity_log.append((st.date, st.brno_hours + st.overtime_hours))
    before = snapshot(st)
    for s in new_surprises:
        st.revealed.append(s)
        apply_shock(st, s, A)
    st.date = ROUND_DATES[min(st.round, len(ROUND_DATES) - 1)]
    bases = {"inside": common_context(w, st, A, SURPRISES, "inside"),
             "outside": common_context(w, st, A, SURPRISES, "outside")}
    rec = {"round": st.round + 1, "date": st.date.isoformat(), "spearhead": st.spearhead, "tariff": st.tariff,
           "revealed": list(st.revealed), "replies": {}, "effects": [], "chain": []}
    for phase in (1, 2, 3):
        group = [a for a in actors.values() if a.phase == phase]
        answers = ask_phase(group, w, st, A, bases, mode, judge, seed)
        for a in group:
            ans = answers[a.actor_id]
            rec["replies"][a.actor_id] = ans
            rec["effects"] += a.apply(st, ans["reply"], A, w)
    rec["chain"] += [f"R{rec['round']}: {e}" for e in state_events(before, snapshot(st), w)]
    opts = response_options(w, st, A)
    if forced is not None:
        pick = next((o for o in opts if o["label"] == forced), None)
        if pick is None:
            raise ValueError(f"no option {forced!r} this round; options: {[o['label'] for o in opts]}")
    elif company == "llm" and mode != "offline":
        pick, ceo = ceo_choose(opts, st, rec, seed, ceo_can_switch)
        if ceo:
            rec["replies"]["ceo"] = {"reply": ceo["reply"], "source": "llm", "grounding": ceo["grounding"]}
    else:
        pick = choose(opts, "auto" if company == "llm" else company, st)
    pick["apply"](st)
    rec["options"] = [{"label": o["label"], "preview": o["preview"]} for o in opts]
    rec["response"] = pick["label"]
    if pick["label"] != "Continue as planned":
        rec["chain"].append(f"R{rec['round']}: Vireon: {pick['label']}")
    ev = evaluate(w, st, A)
    rec["evaluation"] = {"value": ev["value"], "tariff": ev["tariff"], "spearhead": ev["spearhead"],
                         "late": [s["order"] for s in ev["capacity"]["late"]],
                         "broken_promises": [s["customer"] for s in ev["capacity"]["broken_promises"]],
                         "lost_accounts": ev["lost_accounts"]}
    for b in rec["evaluation"]["broken_promises"]:
        rec["chain"].append(f"R{rec['round']}: promise broken: {b}")
    prev_late = len(st.log[-1]["evaluation"]["late"]) if st.log else 0
    if len(rec["evaluation"]["late"]) > prev_late:
        worst = max(ev["capacity"]["late"], key=lambda s: s["slip_days"])
        rec["chain"].append(f"R{rec['round']}: {len(rec['evaluation']['late'])} US orders now ship late "
                            f"(worst {worst['customer']}, +{worst['slip_days']}d)")
    acts = {}
    for k, v in rec["replies"].items():
        if k.startswith("customer:"):
            a = v["reply"].get("action", "accept")
            acts[a] = acts.get(a, 0) + 1
    rec["summary"] = (f"R{rec['round']} {rec['date']} [{st.spearhead} | {st.tariff}] customers {acts}; "
                      f"Harbor Ridge {st.harbor_stance}; response: {pick['label']}; value {eur(ev['value'])}; "
                      f"lost accounts {len(ev['lost_accounts'])}; broken promises {len(ev['capacity']['broken_promises'])}")
    name = {o.customer_id: o.customer for o in w.orders}
    visible = [f"{name[k.split(':')[1]]} {v['reply'].get('action')}s" for k, v in rec["replies"].items()
               if k.startswith("customer:") and v["reply"].get("action") in ("cancel", "delay")]
    rec["public_summary"] = (f"R{rec['round']} {rec['date']}: Vireon's US tariff response: {TARIFF_MOVES[st.tariff]} "
                             f"Vireon's 2027 spearhead: {SPEARHEAD_MOVES['sea' if st.spearhead == 'sea_aligned' else st.spearhead]} Harbor Ridge stance: {st.harbor_stance}. "
                             f"Tallgrass: {st.us_rival}. SEA rival: {st.sea_rival}. Visible customer moves: "
                             f"{', '.join(visible) or 'none'}.")
    st.log.append(rec)
    st.round += 1
    return rec


def run(spearhead: str, tariff: str, A: Assumptions, rounds: int = 3, schedule: dict | None = None,
        mode: str = "offline", judge: str | None = None, company: str = "auto", seed: int = 0,
        verbose: bool = True, ceo_can_switch: bool = False) -> State:
    w = World.load()
    actors = build_actors(w)
    st = State(spearhead=spearhead, tariff=tariff, brno_hours=w.brno_capacity()["latest_actual"],
               overtime_cost=A["overtime_cost_per_hour"], incentives_aligned=(spearhead == "sea_aligned"))
    schedule = DEFAULT_SCHEDULE if schedule is None else schedule
    for r in range(1, rounds + 1):
        rec = play_round(w, st, A, actors, mode, judge, company, seed, schedule.get(r, []), ceo_can_switch)
        if verbose:
            print(rec["summary"])
            for c in rec["chain"]:
                print("    " + c)
    return st


def grounding_report(states: list[State]) -> dict:
    res = [v["grounding"] for st in states for rec in st.log for v in rec["replies"].values() if v["grounding"]]
    g, c, r = grounding.rate(res)
    bad = [u for x in res for u in x["ungrounded"]]
    return {"grounded": g, "claimed": c, "rate": r, "examples_ungrounded": bad[:10], "replies_checked": len(res)}
