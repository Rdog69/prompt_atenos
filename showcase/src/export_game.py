"""Compact game data from the 800 recorded live worlds (Qwen on CSC Roihu, regulator neutralised), 10 per move.
usage: python3 export_game.py <rehearsal dir of the engine that produced the replay> <replay-noreg dir> <out.json>
No LLM calls: every line is a recorded reply."""
import ast
import json
import os
import re
import sys

sys.path.insert(0, sys.argv[1])
from assumptions import Assumptions  # noqa: E402
from breakplan import base_state  # noqa: E402
from econ import evaluate  # noqa: E402
from world import World  # noqa: E402

W, A = World.load(), Assumptions()
SRC, OUT = sys.argv[2], sys.argv[3]
names = {o.customer_id: o.customer for o in W.orders}
protected = {o.customer_id for o in W.orders if o.protection}

SUR = {"incentive-plan": ("Pay plan announced", "The drafted 2027 incentive plan pays the sales director 60% on US bookings growth; SEA hires get no commission for six months."),
       "fitter-3": ("Brno fitter resigns", "A third Brno separator fitter resigns, effective immediately."),
       "tariff-deal": ("Tariff deal lands", "A US-EU deal: the US tariff on EU process equipment returns to 5% from 1 February."),
       "harbor-rival-line": ("Harbor Ridge takes a rival line", "Harbor Ridge signs a distribution deal for a US pump maker's competing line."),
       "sea-hire-poached": ("Sellers poached", "The SEA rival hires away two experienced Vireon sellers in Singapore."),
       "tallgrass-price-cut": ("Tallgrass cuts prices", "Tallgrass cuts US list prices by 5% on separators and dosing pumps."),
       "sea-local-content-consultation": ("Local-content consultation", "Indonesia opens a consultation on raising domestic-content thresholds for imported pumps.")}


def lit(x):
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)
        except Exception:
            return {}
    return x or {}


def first(text, n=170):
    ss = [s for s in re.split(r"(?<=[.!?])\s+", str(text or "").strip()) if s]
    s = ss[0] if ss else ""
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0] + "…"


def f(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def act(k, r, spearhead):
    """(short action label, mood: g/a/r/n)"""
    if k.startswith("customer:"):
        a = str(r.get("action", "accept"))
        drop = str(r.get("drop_service_contract")) == "True"
        lab = {"accept": "accepts the terms", "share": "asks to split the surcharge", "cancel": "cancels the order",
               "delay": f"delays the order {int(f(r.get('delay_weeks')))} weeks"}.get(a, a)
        if drop:
            lab += ", drops service"
        return lab, "r" if a == "cancel" or drop else "a" if a in ("share", "delay") else "g"
    if k == "harbor_ridge":
        s = str(r.get("stance", "support"))
        return {"support": "backs Vireon", "conditional": "backs Vireon, with conditions", "resist": "resists"}.get(s, s), \
            {"support": "g", "conditional": "a", "resist": "r"}.get(s, "n")
    if k == "tallgrass":
        a = str(r.get("action", "hold"))
        return {"hold": "holds", "target_customers": "courts your US accounts", "lead_time_push": "pushes faster delivery",
                "price_cut": "cuts prices"}.get(a, a.replace("_", " ")), "g" if a == "hold" else "r" if a == "price_cut" else "a"
    if k == "sea_rival":
        a = str(r.get("action", "hold"))
        return {"hold": "holds", "service_push": "pushes service", "price_cut": "cuts prices"}.get(a, a.replace("_", " ")), \
            "g" if a == "hold" else "r" if a == "price_cut" else "a"
    if k == "sales_director":
        se, ue = f(r.get("sea_effort"), 1), f(r.get("us_effort"), 1)
        e = ue if spearhead == "us" else se
        return f"SEA effort {se:.0%} · US effort {ue:.0%}", "g" if e >= .8 else "a" if e >= .5 else "r"
    if k == "sea_team":
        h = f(r.get("hire_fill_rate"), 1)
        return f"fills {h:.0%} of planned hires", "g" if h >= .7 else "a" if h >= .5 else "r"
    if k == "brno":
        h, o = f(r.get("hours_per_week"), 368), f(r.get("overtime_hours_per_week"))
        return f"{h:.0f} h/week" + (f" + {o:.0f} overtime" if o else ""), "g" if h >= 365 else "a" if h >= 345 else "r"
    if k == "sea_regulator":
        return "sits out (model-dependent)", "n"
    return "", "n"


plans, stats = {}, {}
for fn in sorted(os.listdir(SRC)):
    m = re.match(r"replay-(\w+)-(\w+)\.json", fn)
    if not m:
        continue
    sp, tr = m.groups()
    worlds = json.load(open(os.path.join(SRC, fn), encoding="utf-8"))
    v0 = evaluate(W, base_state(W, sp, tr, A), A)["value"]
    line = v0 - 0.25 * abs(v0)
    finals = [w["log"][-1]["evaluation"]["value"] for w in worlds]
    short = sum(v < line for v in finals)
    order = sorted(range(len(worlds)), key=lambda i: finals[i])
    pick = [order[int((i + .5) * len(order) / 10)] for i in range(10)]
    out = []
    for i in pick:
        w = worlds[i]
        rounds = []
        for r in w["log"]:
            reps = {}
            for k, v in r["replies"].items():
                rep = lit(v.get("reply"))
                lab, mood = act(k, rep, sp)
                q = "" if k == "sea_regulator" else first(rep.get("reason", ""))
                reps[k] = [lab, mood, q]
            chain = []
            for c in r["chain"]:
                c = re.sub(r"^R\d+: ", "", c)
                if c.startswith(("surprise:", "Vireon:")):
                    continue  # shown as the surprise card and as the AI CEO's turn
                c = re.sub(r"\b(\w+)_(\w+)\b", r"\1 \2", c).replace("service push", "pushes service").replace("target customers", "courts US accounts").replace("turns resist", "resists").replace("turns support", "backs Vireon").replace("turns conditional", "sets conditions")
                chain.append(c[0].upper() + c[1:])
            rounds.append({"date": r["date"], "rev": [x for x in r["revealed"]], "resp": r.get("response") or "Continue as planned", "chain": chain[:7],
                           "value": round(r["evaluation"]["value"]), "late": len(r["evaluation"].get("late", [])),
                           "lost": len(r["evaluation"].get("lost_accounts", [])), "replies": reps})
        out.append({"world": w["world"], "final": round(finals[i]), "short": finals[i] < line, "rounds": rounds})
    key = f"{sp}:{tr}"
    plans[key] = out
    stats[key] = {"v0": round(v0), "line": round(line), "short": short, "n": len(worlds)}
    print(f"{key:24s} v0 €{v0 / 1e6:.2f}M  falls short {short}/{len(worlds)}  sample short {sum(x['short'] for x in out)}/10")

actors = {"customers": [{"id": f"customer:{c}", "name": names[c], "protected": c in protected} for c in names]}
json.dump({"plans": plans, "stats": stats, "surprises": SUR, "customers": actors["customers"]},
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("wrote", OUT, os.path.getsize(OUT) // 1024, "KB")
