"""Stress-test the decision: does the recommendation survive the reactions, the friendly assumptions and the AI model?

Astra's review asked for one decision demonstrated end to end, in four steps:
1. the recommendation and what it rests on;
2. grant the friendly assumption, and show the plan can still fail (the smallest set of reactions that does it);
3. the interaction nobody expected, and the cheapest response that protects the plan, with an owner and a deadline;
4. let the judge dispute the weakest assumption and see at once whether the recommendation survives, flips or becomes
   too close to call.
Plus "what if your AI is wrong?": which conclusions hold on both AI models we ran.

Everything here is code over breakplan's reactions (their odds measured in live AI runs where we have them) and econ's
value function. Sampled worlds use common random numbers: every plan meets the same draws, so differences between
plans are not sampling noise. Not a forecast: it shows what the choice depends on.

    py -3 rehearsal/stress.py            # print the four steps
    py -3 rehearsal/stress.py --write    # refresh demo/stress.json, which the web page reads
"""
from __future__ import annotations

import itertools
import math
import random
from functools import lru_cache

import breakplan as B
import priors as PR
from assumptions import Assumptions
from world import World, eur

PLANS = [("us", "hold", "€6M in the US, hold US prices"),
         ("sea_aligned", "hold", "€6M in SEA, pay plan realigned, hold prices"),
         ("sea", "hold", "€6M in SEA as drafted, hold prices"),
         ("split", "hold", "€3M SEA / €3M US, hold prices")]
LABEL = {f"{s}:{t}": l for s, t, l in PLANS}
LOSS = 0.25
FRIENDLY = "Harbor Ridge"   # the US distributor: the partner the US plan sells through
PRICE_MOVES = [("hold", "Hold US prices"), ("targeted", "Targeted surcharge (honour the 4 protection requests)"),
               ("share", "Split the extra duty 50/50"), ("surcharge", "Surcharge everyone")]
DEAL = "shock:tariff-deal"
# what a judge can dispute on the page: key -> (label, low, high, default source)
CHALLENGE = {
    "us_gain_multiplier_no_tariff": ("How much easier US selling gets if tariffs end (×)", 0.5, 4.0),
    "tariff_deal_p": ("Odds of a US-EU tariff deal in the rehearsal (%)", 0.0, 100.0),
    "share_gain_pp_per_m_sea": ("SEA share points won per €1M", 0.0, 1.0),
    "share_gain_pp_per_m_us": ("US share points won per €1M", 0.0, 1.0),
    "sea_effort_misaligned": ("SEA effort if the pay plan stays as drafted (0-1)", 0.0, 1.0),
}


def _w() -> World:
    return _world()


@lru_cache(maxsize=1)
def _world() -> World:
    return World.load()


def _events(A: Assumptions) -> dict:
    return {e.eid: e for e in B.build_events(_w(), A)}


def _live(A: Assumptions, ev: dict, sp: str, tr: str, levers=(), grant=(), p_override=None) -> dict[str, float]:
    st = B.base_state(_w(), sp, tr, A, levers)
    out = {}
    for k, e in ev.items():
        if k in grant or not e.applies(_w(), st, A):
            continue
        p = (p_override or {}).get(k, e.prior(_w(), st, A))
        if p > 0:
            out[k] = p
    return out


def simulate(A: Assumptions | None = None, n: int = 2000, seed: int = 5, grant=(), sea_levers=(),
             p_override: dict | None = None, plans: list | None = None) -> dict:
    """Every headline plan on the same n sampled worlds. sea_levers are applied to the SEA plans (e.g. the AI CEO's
    US reserve). Returns per plan: value if nobody reacts, expected value, share of worlds where it is the best plan,
    share where it falls LOSS short of its own promise, and expected value with and without a tariff deal."""
    A = A or Assumptions()
    plans = plans or PLANS
    ev = _events(A)
    rng = random.Random(seed)
    lev = {(s, t): (sea_levers if s in ("sea", "sea_aligned") else ()) for s, t, _ in plans}
    live = {(s, t): _live(A, ev, s, t, lev[(s, t)], grant, p_override) for s, t, _ in plans}
    v0 = {(s, t): B.value_with(_w(), s, t, A, (), lev[(s, t)]) for s, t, _ in plans}
    own_floor = {(s, t): (1 - LOSS) * B.value_with(_w(), s, t, A, ()) for s, t, _ in plans}  # the plan as promised
    labels = {f"{s}:{t}": l for s, t, l in plans}
    vals = {k: [] for k in live}
    deal_flags = []
    for _ in range(n):
        u = {k: rng.random() for k in ev}
        deal_flags.append(u[DEAL] < (p_override or {}).get(DEAL, 0.27))
        for k, p in live.items():
            draw = tuple(ev[e] for e in p if u[e] < p[e])
            vals[k].append(B.value_with(_w(), k[0], k[1], A, draw, lev[k]))
    best = [max(vals, key=lambda k: vals[k][i]) for i in range(n)]
    out = {}
    for k, v in vals.items():
        d = [x for x, f in zip(v, deal_flags) if f]
        nd = [x for x, f in zip(v, deal_flags) if not f]
        out[f"{k[0]}:{k[1]}"] = {"plan": f"{k[0]}:{k[1]}", "label": labels[f"{k[0]}:{k[1]}"], "v0": v0[k],
                                 "ev": sum(v) / n, "best_share": best.count(k) / n,
                                 "short_share": sum(x < own_floor[k] for x in v) / n,
                                 "ev_deal": sum(d) / len(d) if d else None, "ev_no_deal": sum(nd) / len(nd) if nd else None,
                                 "values": v}
    ranked = sorted(out.values(), key=lambda r: -r["ev"])
    top, second = ranked[0], ranked[1]
    diffs = [a - b for a, b in zip(top["values"], second["values"])]
    mean = sum(diffs) / n
    se = math.sqrt(sum((x - mean) ** 2 for x in diffs) / (n - 1) / n)
    for r in out.values():
        del r["values"]
    return {"plans": out, "ranked": [r["plan"] for r in ranked], "gap": mean, "gap_se": se,
            "deal_share": sum(deal_flags) / n, "n": n}


def verdict(sim: dict, baseline: str) -> dict:
    """Survives / flips / too close to call. Too close: the top two are within 3% of the leader's expected value, or
    within two standard errors of the paired difference."""
    top = sim["ranked"][0]
    ev_top = sim["plans"][top]["ev"]
    close = sim["gap"] < max(0.03 * abs(ev_top), 2 * sim["gap_se"])
    if close:
        return {"verdict": "too close to call", "plan": top, "runner_up": sim["ranked"][1]}
    return {"verdict": "survives" if top == baseline else "flips", "plan": top, "runner_up": sim["ranked"][1]}


def minimal_sets(A: Assumptions, sp: str, tr: str, levers=(), grant=(), max_k: int = 3, top: int = 4) -> list[dict]:
    """The smallest sets of reactions that make the plan fall LOSS short of its promise (the plan without levers),
    most plausible first. `grant` removes reactions the judge is willing to rule out."""
    ev = _events(A)
    p = _live(A, ev, sp, tr, levers, grant)
    floor = (1 - LOSS) * B.value_with(_w(), sp, tr, A, ())
    v0 = B.value_with(_w(), sp, tr, A, (), levers)
    sets: list[tuple] = []
    for k in range(1, max_k + 1):
        for c in itertools.combinations(p, k):
            if any(set(s) <= set(c) for s in sets):
                continue
            if B.value_with(_w(), sp, tr, A, tuple(ev[x] for x in c), levers) < floor:
                sets.append(c)
        if sets:
            break
    rows = [{"events": list(c), "labels": [ev[x].label for x in c], "p": math.prod(p[x] for x in c),
             "drop": v0 - B.value_with(_w(), sp, tr, A, tuple(ev[x] for x in c), levers),
             "alone": {x: v0 - B.value_with(_w(), sp, tr, A, (ev[x],), levers) for x in c}} for c in sets]
    return sorted(rows, key=lambda r: -r["p"])[:top]


def tipping_point(key: str, lo: float, hi: float, base: str, n: int = 600) -> float | None:
    """The value of one assumption at which the recommended plan stops being the best on expected value (bisection,
    same worlds every step). None if it doesn't flip inside [lo, hi]."""
    def leads(x):
        A = Assumptions({key: x})
        s = simulate(A, n=n)
        return s["ranked"][0] == base
    a, b = leads(lo), leads(hi)
    if a == b:
        return None
    for _ in range(10):
        mid = (lo + hi) / 2
        if leads(mid) == a:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def deal_tipping_point(base: str, n: int = 600) -> float | None:
    def leads(p):
        return simulate(n=n, p_override={DEAL: p})["ranked"][0] == base
    lo, hi = 0.0, 0.27
    if leads(lo):
        return None
    for _ in range(10):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if not leads(mid) else (lo, mid)
    return (lo + hi) / 2


def hedge_variants(n: int = 1200, seed: int = 5) -> list[dict]:
    """Astra's fair challenge: does the hedge only look bad because waiting has no value? The model already deploys the
    reserve in the US if a tariff deal lands. Here we also let the unused €1M go to Southeast Asia late when no deal comes,
    at a fraction of a full year's effect (`late`), and vary the deal odds. Same worlds for both arms."""
    A = Assumptions()
    ev, w = _events(A), _w()
    floor = (1 - LOSS) * B.value_with(w, "sea_aligned", "hold", A, ())
    rows = []
    for late in (0.0, 0.5, 0.75):
        for p_deal in (0.27, 0.4, 0.5):
            po = {DEAL: p_deal}
            l0 = _live(A, ev, "sea_aligned", "hold", (), (), po)
            lr = _live(A, ev, "sea_aligned", "hold", ("us_reserve",), (), po)
            rng = random.Random(seed)
            diff = short_r = short_0 = 0.0
            for _ in range(n):
                u = {k: rng.random() for k in ev}
                v0 = B.value_with(w, "sea_aligned", "hold", A, tuple(ev[k] for k in l0 if u[k] < l0[k]))
                dr = tuple(ev[k] for k in lr if u[k] < lr[k])
                vr = B.value_with(w, "sea_aligned", "hold", A, dr, ("us_reserve",))
                if not any(e.eid == DEAL for e in dr):
                    vr += late * (v0 - vr)   # the unused €1M reaches SEA late, at a fraction of its full-year effect
                diff += (vr - v0) / n
                short_r += (vr < floor) / n
                short_0 += (v0 < floor) / n
            rows.append({"late_release": late, "deal_p": p_deal, "ev_change": diff, "short_with": short_r,
                         "short_without": short_0})
    return rows


@lru_cache(maxsize=1)
def story() -> dict:
    """The four steps on default assumptions (cached: about 10 s)."""
    A = Assumptions()
    sim = simulate(A)
    rec = sim["ranked"][0]
    alt = sim["ranked"][1]
    r, a = sim["plans"][rec], sim["plans"][alt]
    sp, tr = rec.split(":")
    sets = minimal_sets(A, sp, tr)
    # the friendly assumption to grant: the partner the plan sells through (Harbor Ridge), never a rival. Grant every
    # reaction of theirs and search again.
    ev = _events(A)
    granted_actor = FRIENDLY
    grant = tuple(k for k, e in ev.items() if e.actor == granted_actor)
    sets_granted = minimal_sets(A, sp, tr, grant=grant)
    via = sum(any(ev[x].actor == granted_actor for x in st["events"]) for st in minimal_sets(A, sp, tr, top=99))
    n_sets = len(minimal_sets(A, sp, tr, top=99))
    # what keeps the partner on side: the tariff response. Same worlds, the recommended budget with each response.
    resp = simulate(A, plans=[(sp, t, l) for t, l in PRICE_MOVES])
    # the alternative leadership is most drawn to (the sales director's proposal, realigned) and the hedge trap
    asp, atr = alt.split(":")
    trap_without = minimal_sets(A, asp, atr)
    trap_with = minimal_sets(A, asp, atr, levers=("us_reserve",))
    reserve = simulate(A, sea_levers=("us_reserve",))
    hedge_cost_no_deal = B.value_with(_w(), asp, atr, A, ()) - B.value_with(_w(), asp, atr, A, (), ("us_reserve",))
    realign_worth = sim["plans"]["sea_aligned:hold"]["ev"] - sim["plans"]["sea:hold"]["ev"]
    reserve_worth = reserve["plans"][alt]["ev"] - a["ev"]
    tip_mult = tipping_point("us_gain_multiplier_no_tariff", 0.5, 4.0, rec)
    tip_deal = deal_tipping_point(rec)
    return {"sim": sim, "rec": rec, "alt": alt, "sets": sets, "granted_actor": granted_actor, "grant": grant,
            "sets_granted": sets_granted, "trap_without": trap_without, "trap_with": trap_with, "reserve_sim": reserve,
            "hedge_cost_no_deal": hedge_cost_no_deal, "realign_worth": realign_worth, "reserve_worth": reserve_worth,
            "tip_mult": tip_mult, "tip_deal": tip_deal, "via_partner": via, "n_sets": n_sets, "price": resp,
            "tip_sea": tipping_point("share_gain_pp_per_m_sea", 0.05, 0.6, rec),
            "tip_us": tipping_point("share_gain_pp_per_m_us", 0.01, 0.3, rec),
            "share_sea": A["share_gain_pp_per_m_sea"], "share_us": A["share_gain_pp_per_m_us"],
            "resist": PR.HARBOR_RESIST, "hedge_variants": hedge_variants(),
            "multiplier": A["us_gain_multiplier_no_tariff"], "reserve_m": A["us_reserve_m"]}


def challenge(q: dict) -> dict | None:
    """The judge's version of the assumptions (query string) -> the same comparison and a verdict."""
    over, p_override = {}, {}
    for k, (_, lo, hi) in CHALLENGE.items():
        raw = (q.get(k) or [""])[0]
        if raw == "":
            continue
        try:
            v = float(raw)
        except ValueError:
            continue
        if not math.isfinite(v):
            continue
        v = min(hi, max(lo, v))
        if k == "tariff_deal_p":
            p_override[DEAL] = v / 100
        else:
            over[k] = v
    haiku_ceo = (q.get("ceo") or [""])[0] == "haiku"
    if not over and not p_override and not haiku_ceo:
        return None
    sim = simulate(Assumptions(over), n=1200, p_override=p_override or None,
                   sea_levers=("us_reserve",) if haiku_ceo else ())
    return {"overrides": over, "deal_p": p_override.get(DEAL), "haiku_ceo": haiku_ceo, "sim": sim,
            "verdict": verdict(sim, load()["rec"])}


def _hold_vs_surcharge(q: dict) -> str:
    """Qwen live runs: per budget, holding prices against every surcharge variant."""
    budgets = ("us", "sea_aligned", "sea", "split")
    held = [q[f"{b}:hold"][0] for b in budgets]
    worst_other = [min(q[f"{b}:{t}"][0] for t in ("targeted", "share", "surcharge")) for b in budgets]
    every = all(h < o for h, o in zip(held, worst_other))
    full = [q[f"{b}:surcharge"][0] for b in budgets]
    return (f"{min(held)}-{max(held)}% short when held, {min(full)}-{max(full)}% with a full surcharge; held beats every "
            f"surcharge variant in {'every' if every else 'not every'} budget")


def models() -> list[dict]:
    """What if your AI is wrong? Each conclusion on the two models we ran live, and whether it depends on the model."""
    q, h = PR.LIVE_BROKEN, PR.LIVE_BROKEN_HAIKU
    eff_q = PR.COUNTS[("sales:sea_effort_cut", "misaligned")], PR.COUNTS[("sales:sea_effort_cut", "aligned")]
    eff_h = PR.HAIKU_EFFORT_CUT["misaligned"], PR.HAIKU_EFFORT_CUT["aligned"]
    frac = lambda t: f"{t[0]} of {t[1]}"
    us_best_q = min(q, key=lambda k: q[k][0]) == "us:hold"
    us_best_h = min(h, key=lambda k: h[k][0] / h[k][1]) == "us:hold"
    return [
        {"claim": "The drafted pay plan makes the sales director cut SEA effort; realigning removes it",
         "qwen": f"{frac(eff_q[0])} worlds drafted, {frac(eff_q[1])} realigned",
         "haiku": f"{frac(eff_h[0])} drafted, {frac(eff_h[1])} realigned", "holds": "both"},
        {"claim": "€6M in the US with prices held is the plan that falls short least often",
         "qwen": f"{q['us:hold'][0]}% of 50 worlds, lowest of 16 plans",
         "haiku": f"{frac(h['us:hold'])} worlds, lowest of 5 plans", "holds": "both" if us_best_q and us_best_h else "no"},
        {"claim": "Realigning makes the SEA plan fall short less often",
         "qwen": f"{q['sea:hold'][0]}% drafted → {q['sea_aligned:hold'][0]}% realigned",
         "haiku": f"{frac(h['sea:hold'])} drafted → {frac(h['sea_aligned:hold'])} realigned",
         "holds": "Qwen only",
         "why": f"the Haiku CEO held €1M back for the US in {frac(PR.HAIKU_CEO_RESERVE['sea_aligned:hold'])} realigned "
                f"worlds: the hedge trap in step 3"},
        {"claim": "Holding US prices beats any surcharge, whatever the budget", "qwen": _hold_vs_surcharge(q),
         "haiku": "not run (the Haiku rerun only held prices or assembled in the US)", "holds": "Qwen only"},
        {"claim": "An SEA regulator moves on local content",
         "qwen": "acted in 592 of 600 worlds", "haiku": "acted in 0 of 39 replies", "holds": "Depends on the model",
         "why": "so the regulator only picks an action and code applies a fixed, labelled effect"},
    ]


SAVED = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "demo", "stress.json")


def _jsonable(x):
    if isinstance(x, dict):
        return {(":".join(k) if isinstance(k, tuple) else k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    return x


def share_anchor(d: dict | None = None) -> dict:
    """The two share-gain rates are invented, but the recommendation only depends on their ratio (the US and SEA
    tipping points land on the same ratio). Vireon's own deal record pins that ratio down: revenue per closed
    opportunity (won or lost) in each market over the last 12 closed months. If €1M creates the same number of
    opportunities in both markets, the data ratio is what €1M buys in the US against SEA. The answer flips only if a US
    opportunity costs `cost_to_flip` times an SEA one to create; our invented rates already assume `cost_assumed`."""
    import csv
    import os
    from econ import market_growth
    from world import DATA_DIR
    d = d or load()
    with open(os.path.join(DATA_DIR, "deals_closed_monthly.csv"), newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["period_status"] == "closed"]
    months = sorted({r["month"] for r in rows})[-12:]

    def per_opp(m):
        rs = [r for r in rows if r["market"] == m and r["month"] in months]
        opps = sum(int(r["deals_won"]) + int(r["deals_lost"]) for r in rs)
        return sum(float(r["won_value_eur"]) for r in rs) / opps, opps

    (us, n_us), (sea, n_sea) = per_opp("United States"), per_opp("Southeast Asia")
    mg = market_growth(_w())
    size = {m: mg[m]["market_eur_m"] * (1 + mg[m]["growth_pct"] / 100) for m in ("United States", "Southeast Asia")}
    rev = lambda us_rate, sea_rate: (us_rate * size["United States"]) / (sea_rate * size["Southeast Asia"])
    model = rev(d["share_us"], d["share_sea"])
    flip = max(rev(d["tip_us"], d["share_sea"]), rev(d["share_us"], d["tip_sea"]))  # the two agree to within 1%
    data = us / sea
    return {"months": (months[0], months[-1]), "us_rev_per_opp": us, "sea_rev_per_opp": sea, "n_us": n_us,
            "n_sea": n_sea, "data_ratio": data, "model_ratio": model, "flip_ratio": flip,
            "cost_assumed": data / model, "cost_to_flip": data / flip}


def save() -> dict:
    import json
    out = _jsonable(story())
    with open(SAVED, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    return out


def load() -> dict:
    """The default story from demo/stress.json (a test keeps it in step with the model); computed if missing."""
    import json
    import os
    if os.path.exists(SAVED):
        with open(SAVED, encoding="utf-8") as f:
            return json.load(f)
    return _jsonable(story())


def main() -> None:
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    if "--write" in sys.argv:
        save()
        print("wrote", SAVED)
    s = story()
    for k in s["sim"]["ranked"]:
        r = s["sim"]["plans"][k]
        print(f"{r['label']}: v0 {eur(r['v0'])}, EV {eur(r['ev'])}, best in {r['best_share']:.0%}, "
              f"short in {r['short_share']:.0%}, EV deal {eur(r['ev_deal'])}, no deal {eur(r['ev_no_deal'])}")
    print("recommended", s["rec"], "| breaking sets", [x["events"] for x in s["sets"]])
    print("grant", s["granted_actor"], "->", [x["events"] for x in s["sets_granted"]], "| sets via partner", s["via_partner"], "of", s["n_sets"])
    for k in s["price"]["ranked"]:
        r = s["price"]["plans"][k]
        print(f"   {r['label']}: v0 {eur(r['v0'])}, EV {eur(r['ev'])}, best {r['best_share']:.0%}, short {r['short_share']:.0%}")
    print("tip sea", s["tip_sea"], "tip us", s["tip_us"])
    print("trap without reserve", [x["events"] for x in s["trap_without"]][:2], "with", [x["events"] for x in s["trap_with"]][:2])
    print("hedge cost if no deal", eur(s["hedge_cost_no_deal"]), "| reserve EV change", eur(s["reserve_worth"]),
          "| realign worth", eur(s["realign_worth"]))
    print("tipping: multiplier", s["tip_mult"], "deal odds", s["tip_deal"])


if __name__ == "__main__":
    main()
