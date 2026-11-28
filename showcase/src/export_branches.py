"""Compact per-move files for the game's "you make the call" mode, from Frank's recorded branches
(rehearsal/demo/branches/*.json: one live Claude Haiku world per move; rounds 1-2 recorded once, then every response the
engine offered at the end of round 2 was taken in turn and round 3 played live from it). No LLM calls here.
usage: python3 export_branches.py <rehearsal dir> <out dir>"""
import ast
import json
import os
import re
import sys

sys.path.insert(0, sys.argv[1])
from world import World  # noqa: E402

SRC, OUT = os.path.join(sys.argv[1], "demo", "branches"), sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W = World.load()
TARIFF = {"hold": "Hold US prices", "share": "Split the duty 50/50", "targeted": "Targeted surcharge",
          "surcharge": "Surcharge everyone", "us_assembly": "Bring US final assembly forward"}


def lit(x):
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)
        except Exception:
            return {}
    return x or {}


def sentences(t):
    return [s for s in re.split(r"(?<=[.!?])\s+", str(t or "").strip()) if s]


def quote(t, n=200, k=1):
    s = " ".join(sentences(t)[:k])
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0] + "…"


def f(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def act(k, r, sp):
    if k.startswith("customer:"):
        a, drop = str(r.get("action", "accept")), str(r.get("drop_service_contract")) == "True"
        lab = {"accept": "accepts the terms", "share": "asks to split the surcharge", "cancel": "cancels the order",
               "delay": f"delays the order {int(f(r.get('delay_weeks')))} weeks"}.get(a, a)
        lab += ", drops service" if drop else ""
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
    if k == "sea_regulator":
        a = str(r.get("action", "none"))
        return {"none": "takes no action", "consultation": "opens a consultation", "adopt_rule": "adopts a local-content rule",
                "local_content": "adds a local-content rule", "local_service": "adds a local-service rule"}.get(a, a.replace("_", " ")), \
            "n" if a == "none" else "a" if a == "consultation" else "r"
    if k == "sales_director":
        se, ue = f(r.get("sea_effort"), 1), f(r.get("us_effort"), 1)
        e = ue if sp == "us" else se
        return f"SEA effort {se:.0%} · US effort {ue:.0%}", "g" if e >= .8 else "a" if e >= .5 else "r"
    if k == "sea_team":
        h = f(r.get("hire_fill_rate"), 1)
        return f"fills {h:.0%} of planned hires", "g" if h >= .7 else "a" if h >= .5 else "r"
    if k == "brno":
        h, o = f(r.get("hours_per_week"), 368), f(r.get("overtime_hours_per_week"))
        return f"{h:.0f} h/week" + (f" + {o:.0f} overtime" if o else ""), "g" if h >= 365 else "a" if h >= 345 else "r"
    return "", "n"


def pretty(label):
    m = re.match(r"Switch tariff response to '(\w+)'", label)
    if m:
        return "Switch to: " + TARIFF.get(m.group(1), m.group(1))
    return (label.replace("Realign the 2027 incentive plan with the spearhead market", "Realign the 2027 pay plan with the spearhead market")
            .replace("Re-split the spearhead budget", "Re-split the budget")
            .replace("Accept Harbor Ridge:", "Give Harbor Ridge its ask:").replace("Accept Harbor Ridge and", "Give Harbor Ridge its ask and")
            .replace(" 1 accounts", " 1 account").replace(" 1 weeks", " 1 week"))


def money(preview):
    m = re.search(r"€([\d.]+)([Mk])", preview or "")
    return round(float(m.group(1)) * (1e6 if m.group(2) == "M" else 1e3)) if m else None


def chain(r):
    out = []
    for c in r.get("chain", []):
        c = re.sub(r"^R\d+: ", "", c)
        if c.startswith(("surprise:", "Vireon:")):
            continue
        c = re.sub(r"\b(\w+)_(\w+)\b", r"\1 \2", c).replace("service push", "pushes service").replace("target customers", "courts US accounts")
        out.append(c[0].upper() + c[1:])
    return out[:7]


def rnd(r, sp):
    reps = {}
    for k, v in r["replies"].items():
        if k == "ceo":
            continue
        rep = lit(v.get("reply"))
        lab, mood = act(k, rep, sp)
        reps[k] = [lab, mood, quote(rep.get("reason", ""))]
    ceo = lit((r["replies"].get("ceo") or {}).get("reply"))
    return {"date": r["date"], "rev": r.get("revealed", []), "replies": reps, "chain": chain(r), "value": round(r["value"]),
            "late": len(r.get("late", [])), "lost": len(r.get("lost_accounts", [])),
            "resp": r.get("response") or "Continue as planned", "why": quote(ceo.get("reason", ""), 260, 2)}


index = {}
for fn in sorted(os.listdir(SRC)):
    if not fn.endswith(".json"):
        continue
    d = json.load(open(os.path.join(SRC, fn), encoding="utf-8"))
    sp, tr = d["move"].split(":")
    r2 = d["round2"]
    choices = []
    for b in d["branches"]:
        choices.append({"label": b["choice"], "pretty": pretty(b["choice"]), "preview": money(b.get("preview")),
                        "after": round(b.get("value_after_choice") or 0), "final": round(b["final_value"]),
                        "short": bool(b["falls_short"]), "ai": bool(b.get("ai_ceo_choice")), "r3": rnd(b["round3"], sp)})
    out = {"move": d["move"], "model": d.get("model"), "world": d.get("world"), "v0": round(d["value_if_nobody_reacts"]),
           "floor": round(d["floor"]), "rounds": [rnd(d["round1"], sp), rnd(r2, sp)], "ai_r2": d.get("ai_ceo_round2_choice"), "choices": choices}
    json.dump(out, open(os.path.join(OUT, f"{sp}_{tr}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    best = max(choices, key=lambda c: c["final"])
    index[d["move"]] = {"v0": out["v0"], "floor": out["floor"], "best": best["pretty"], "best_final": best["final"],
                        "ai": next((c["pretty"] for c in choices if c["ai"]), None), "n": len(choices)}
    print(f"{d['move']:24s} {len(choices)} choices · best {best['pretty'][:44]:44s} €{best['final'] / 1e6:.2f}M · AI: {index[d['move']]['ai']}")
json.dump(index, open(os.path.join(OUT, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("total", sum(os.path.getsize(os.path.join(OUT, x)) for x in os.listdir(OUT)) // 1024, "KB")
