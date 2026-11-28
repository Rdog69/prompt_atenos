"""The board report: one page per company, built only from generic code (no company-specific logic).

Inputs per company (registry.py): the register in Atenos's seven CSV files, an economics config (parametric.Spec) and
an optional saved fresh-eyes AI read. Sections, the same for every company:

    who the company is and how it makes money -> key numbers -> what leadership should know (register rules, the AI
    read, the economics) -> the decisions on the table, their tripwires and latest readings -> which assumptions are
    watched -> who reacts and how likely -> the plans compared -> what would have to be true -> how it was made

Nothing here calls an LLM. web.py wraps the HTML in the site's page shell.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import threading

import parametric as P
import register_check as RC
import evidence as EV
import registry as REG

_CACHE: dict[str, dict] = {}
_LOCK = threading.Lock()
LOSS = 0.25


def esc(x) -> str:
    return html.escape(str(x))


def money(x: float, cur: str = "EUR") -> str:
    sym = {"EUR": "€", "USD": "$", "GBP": "£"}.get(cur, cur + " ")
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e6:
        return f"{sign}{sym}{x / 1e6:.2f}".rstrip("0").rstrip(".") + "M"
    if x >= 1e3:
        return f"{sign}{sym}{x / 1e3:.0f}k"
    return f"{sign}{sym}{x:.0f}"


def _size(size_m: float, cur: str) -> str:
    return money(1e6, cur).replace("1M", f"{size_m:,.0f}M")


def _pct(x: float) -> str:
    return f"{x:.0%}" if x >= 0.01 or x == 0 else "<1%"


# ---------------------------------------------------------------- analysis (cached per company)
def analyse(slug: str) -> dict:
    with _LOCK:
        if slug in _CACHE:
            return _CACHE[slug]
    c = REG.get(slug)
    if c is None:
        raise KeyError(slug)
    spec = P.Spec.load(c.economics)
    reg = RC.load(c.register_dir)
    as_of = dt.date.fromisoformat(c.case_date)
    rules = RC.check(reg, as_of)
    fresh = None
    if c.fresh_eyes and os.path.exists(c.fresh_eyes):
        with open(c.fresh_eyes, encoding="utf-8") as f:
            fresh = json.load(f)
    plans = []
    for pid in (list(spec.plans) or list(spec.budget_options)):
        r = P.distance_to_failure(spec, pid, loss=LOSS)
        plans.append({**r, "plan": pid, "label": spec.plans.get(pid, {}).get("label", pid),
                      "description": spec.plans.get(pid, {}).get("description", "")})
    # most robust = breaks least often at the config's odds; ties go to the plan that needs more reactions to break
    plans.sort(key=lambda r: (round(r["share_of_sampled_worlds_broken"], 3), -(r["distance_to_failure"] or 99), -r["value"]))
    big = sorted(spec.markets.values(), key=lambda m: -m.size_m)
    wwhtbt = None
    if len(big) >= 2:
        # the bet away from the biggest market: the market with the most budget in any option, other than the biggest
        alt = max(big[1:], key=lambda m: max(o.get(m.name, 0) for o in spec.budget_options.values()))
        wwhtbt = {"a": alt.name, "b": big[0].name, "ratio": P.required_effectiveness_ratio(spec, alt.name, big[0].name),
                  "rate_ratio": (alt.share_gain_pp_per_m / big[0].share_gain_pp_per_m) if big[0].share_gain_pp_per_m else None}
    out = {"company": c, "spec": spec, "reg": reg, "as_of": as_of, "rules": rules, "fresh": fresh, "plans": plans,
           "wwhtbt": wwhtbt, "economy": economy(spec), "decisions": decisions(reg, as_of, rules),
           "assumptions": assumptions(reg, as_of), "actors": actors(spec)}
    with _LOCK:
        _CACHE[slug] = out
    return out


def economy(spec: P.Spec) -> dict:
    budgets = {k: sum(v.values()) for k, v in spec.budget_options.items()}
    orders = spec.orders.values()
    net = sum(o["net_revenue"] for o in orders)
    cost = sum(o["cost"] for o in orders)
    levy = sum(o.get("levy_rate", 0.0) * o.get("list_value", 0.0) for o in orders)
    levied = [o for o in orders if o.get("levy_rate", 0.0) > 0]
    contracts = spec.contracts.values()
    per_year = sum(x["value_per_year"] for x in contracts)
    margin_year = sum(x["value_per_year"] * x["margin"] for x in contracts)
    return {"markets": list(spec.markets.values()), "budget_total_m": max(budgets.values()) if budgets else 0.0,
            "budget_options": spec.budget_options, "orders": len(spec.orders),
            "order_list": sum(o.get("list_value", 0.0) for o in orders), "order_net": net,
            "order_margin_before": (net - cost) / net if net else 0.0,
            "order_margin_after": (net - cost - levy) / net if net else 0.0, "levy": levy, "levied_orders": len(levied),
            "levy_rates": sorted({o["levy_rate"] for o in levied}), "contracts": len(spec.contracts),
            "contracts_per_year": per_year, "contract_margin_horizon": margin_year * spec.horizon_years,
            "horizon": spec.horizon_years,
            "margins": (min(m.gross_margin for m in spec.markets.values()), max(m.gross_margin for m in spec.markets.values()))
            if spec.markets else (0, 0)}


def _latest(reg: dict, as_of: dt.date) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in sorted(reg["instrument_readings"], key=lambda r: r["read_at"]):
        d = RC._date(r["read_at"])
        if d and d <= as_of:
            out[r["instrument_id"]] = r
    return out


def _band(inst: dict, reading: dict | None) -> str:
    if not reading:
        return "no reading"
    v = RC._num(reading.get("value", ""))
    return RC.band_of(v, inst) if v is not None else "unknown"


def _flags(rules: list[dict], key: str) -> list[dict]:
    return [r for r in rules if f"'{key}'" in r["title"]]


def decisions(reg: dict, as_of: dt.date, rules: list[dict]) -> list[dict]:
    inst_by_assm = {i["assumption_id"]: i for i in reg["instruments"]}
    latest = _latest(reg, as_of)
    out = []
    for d in reg["decisions"]:
        insts = [inst_by_assm[a["assumption_id"]] for a in reg["assumptions"]
                 if a["decision_id"] == d["decision_id"] and a["assumption_id"] in inst_by_assm]
        readings = [{"inst": i, "reading": latest.get(i["instrument_id"]), "band": _band(i, latest.get(i["instrument_id"]))}
                    for i in insts]
        status = next((v for k, v in d.items() if k.startswith("tripwire_status")), "")
        out.append({"d": d, "status": status, "readings": readings, "flags": _flags(rules, d["decision_id"])})
    return out


def assumptions(reg: dict, as_of: dt.date) -> list[dict]:
    inst_by_assm = {i["assumption_id"]: i for i in reg["instruments"]}
    latest = _latest(reg, as_of)
    out = []
    for a in reg["assumptions"]:
        i = inst_by_assm.get(a["assumption_id"])
        r = latest.get(i["instrument_id"]) if i else None
        band = _band(i, r) if i else "unwatched"
        said = (a.get("latest_status") or "").strip()
        out.append({"a": a, "inst": i, "reading": r, "band": band, "said": said,
                    "mismatch": bool(i and said and band not in ("unknown", "no reading") and said != band)})
    return out


def actors(spec: P.Spec) -> list[dict]:
    by: dict[str, list] = {}
    for eid, ev in spec.events.items():
        ps = [P.prob(spec, ev, p) for p in (spec.plans or spec.budget_options)]
        by.setdefault(ev.get("actor") or "Surprise", []).append({"id": eid, "label": ev["label"],
                                                                 "p_lo": min(ps), "p_hi": max(ps)})
    return [{"actor": k, "events": v} for k, v in by.items()]


def _who(actor: str, reg: dict) -> str:
    role = next((p.get("role", "") for p in reg["people"] if p.get("name") == actor), "")
    return f"{actor}, {role}" if role else actor


# ---------------------------------------------------------------- rendering
DOT = {"holding": "#248a3d", "weakened": "#c77700", "not holding": "#d70015", "unwatched": "#d70015",
       "no reading": "#86868b", "unknown": "#86868b"}


def dot(band: str) -> str:
    return (f"<span class='bandtag' style='--c:{DOT.get(band, '#86868b')}'><i></i>{esc(band)}</span>")


def plain_check(kind: str) -> str:
    return kind[:1].upper() + kind[1:]


def _p_range(e: dict) -> str:
    lo, hi = e["p_lo"], e["p_hi"]
    return _pct(lo) if abs(hi - lo) < 0.005 else f"{_pct(lo)} to {_pct(hi)}"


def key_numbers(A: dict) -> str:
    rules, plans, spec, w = A["rules"], A["plans"], A["spec"], A["wwhtbt"]
    high = sum(r["severity"] == "high" for r in rules)
    fresh_n = len(A["fresh"]["findings"]) if A["fresh"] else 0
    one = [p for p in plans if p["distance_to_failure"] == 1]
    robust = plans[0] if plans else None
    tiles = [(str(high), f"high-severity problems in the register that a rule can point to, out of {len(rules)} checks "
                         f"that fired" + (f"; the AI read adds its own {fresh_n}" if fresh_n else "") + ".",
              "Register rules on the seven files")]
    if plans:
        tiles.append((f"{len(one)} of {len(plans)}", "plans break on a single reaction: one thing going wrong costs them "
                      f"{LOSS:.0%} or more of their value.", "Search over every combination of up to 3 reactions"))
    if robust:
        tiles.append((_pct(robust["share_of_sampled_worlds_broken"]),
                      f"of sampled worlds break the most robust plan, “{robust['label']}”.",
                      EV.CONFIG))
    if w:
        tiles.append((f"≥ {w['ratio']:.2f}×", f"the share points per 1M that {w['a']} must win, compared with "
                      f"{w['b']}, to earn as much margin.", "Market sizes, growth and margins in the config"))
    cells = "".join(f"<div class='stat'><div class='n'>{esc(n)}</div><p>{esc(t)}</p><p class='src'>{esc(s)}</p></div>"
                    for n, t, s in tiles)
    return f"<div class='stats'>{cells}</div>"


def _day(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d:%b %Y}"


def hero(A: dict) -> str:
    c = A["company"]
    facts = "".join(f"<div class='fact'><div class='muted'>{esc(k)}</div><div>{esc(v)}</div></div>" for k, v in c.facts)
    return (f"<div class='hero cohero' style='--accent:{c.accent}'><div class='coid'>{REG.logo(c.slug, 64)}"
            f"<div><div class='eyebrow'>Board report · case date {_day(c.case_date)}</div><h1>{esc(c.name)}</h1><p class='tag2'>{esc(c.tagline)}</p></div></div>"
            f"<p class='lede'>{esc(c.description)}</p>"
            f"<div class='ontable'><b>On the table.</b> {esc(c.on_the_table)}</div>"
            f"<div class='facts'>{facts}</div><p class='src2'>Source: {esc(c.profile_source)}.</p>"
            f"{key_numbers(A)}</div>")


def _band_open(title: str, lede: str, alt: bool, anchor: str) -> str:
    return (f"<div class='band{' alt' if alt else ''}' id='{anchor}'><div class='inner'><h2>{esc(title)}</h2>"
            + (f"<p class='lede2'>{lede}</p>" if lede else ""))


def economy_band(A: dict, alt: bool) -> str:
    c, e, spec = A["company"], A["economy"], A["spec"]
    cur = spec.currency
    opts = list(e["budget_options"])
    mrows = "".join(
        f"<tr><td><b>{esc(m.name)}</b></td><td>{_size(m.size_m, cur)}</td><td>{m.growth_pct:g}%</td>"
        f"<td>{m.gross_margin:.0%}</td><td>{m.share_gain_pp_per_m:g}</td>"
        + "".join(f"<td>{money(e['budget_options'][o].get(m.name, 0) * 1e6, cur) if e['budget_options'][o].get(m.name) else '-'}</td>"
                  for o in opts) + "</tr>" for m in e["markets"])
    head = ("<tr><th>Market</th><th>Size this year</th><th>Growth next year</th><th>Gross margin</th>"
            "<th title='An assumption in the config, not data'>Share points per 1M*</th>"
            + "".join(f"<th>Budget: {esc(o)}</th>" for o in opts) + "</tr>")
    shock = ""
    if e["levied_orders"]:
        rates = ", ".join(f"{r:.0%}" for r in e["levy_rates"])
        shock = (f"<div class='card'><div class='muted'>Cost shock on open orders</div><div class='big'>{money(e['levy'], cur)}</div>"
                 f"<div class='muted'>a {rates} levy on {e['levied_orders']} of {e['orders']} orders; order margin "
                 f"{e['order_margin_before']:.0%} without it, {e['order_margin_after']:.0%} with it</div></div>")
    cards = (f"<div class='grid four'><div class='card'><div class='muted'>Growth budget</div><div class='big'>"
             f"{money(e['budget_total_m'] * 1e6, cur)}</div><div class='muted'>{len(opts)} ways to split it across "
             f"{len(e['markets'])} markets</div></div>"
             f"<div class='card'><div class='muted'>Open orders</div><div class='big'>{money(e['order_list'], cur)}</div>"
             f"<div class='muted'>{e['orders']} orders at list; {money(e['order_net'], cur)} net revenue</div></div>"
             f"<div class='card'><div class='muted'>Recurring contracts at stake</div><div class='big'>"
             f"{money(e['contracts_per_year'], cur)}/yr</div><div class='muted'>{e['contracts']} contracts; losing all of "
             f"them costs {money(e['contract_margin_horizon'], cur)} of margin over {e['horizon']:g} years</div></div>"
             f"{shock}</div>")
    return (_band_open("How the money works", esc(c.money), alt, "economics")
            + cards + f"<p class='note' style='margin-top:18px'><b>What's scarce:</b> {esc(c.scarce)}</p>"
            f"<div class='chartwrap' style='margin-top:22px'><table>{head}{mrows}</table></div>"
            f"<p class='note'>* Share points per 1M is how much market share a 1M of growth budget buys at full "
            f"effectiveness. It is an assumption in the config, not data. Market figures and margins come from the "
            f"config's source: {esc(spec.source[:220])}{'…' if len(spec.source) > 220 else ''}</p></div></div>")


def findings_band(A: dict, alt: bool) -> str:
    rules, fresh = A["rules"], A["fresh"]
    sev = {"high": 0, "medium": 1, "low": 2}
    rows = "".join(f"<li><span class='tag sev {r['severity']}'>{esc(r['severity'])}</span> <b>{esc(plain_check(r['check']))}</b>: "
                   f"{esc(r['title'])}<div class='muted'>{esc(r['evidence'][:320])}</div></li>"
                   for r in sorted(rules, key=lambda r: sev[r["severity"]]))
    rules_col = (f"<div class='card'><div class='muted'>Rules on the register · {len(rules)} found</div>"
                 f"<ul class='flist'>{rows or '<li>No rule fired.</li>'}</ul></div>")
    if fresh:
        def review(f):
            r = f.get("review")
            return (f"<div class='review'><span class='tag sev medium'>checked: {esc(r['verdict'])}</span> {esc(r['note'])}</div>"
                    if r else "")
        items = "".join(f"<li><b>{esc(f.get('title', ''))}</b>{review(f)}<div class='muted'>{esc(str(f.get('evidence', ''))[:300])}"
                        f"{'…' if len(str(f.get('evidence', ''))) > 300 else ''}</div></li>" for f in fresh["findings"])
        flagged = sum(1 for f in fresh["findings"] if f.get("review"))
        ai_col = (f"<div class='card'><div class='muted'>A fresh-eyes AI read of the same files · "
                  f"{len(fresh['findings'])} found" + (f", {flagged} wrong in part or weak (checked by hand)" if flagged else "")
                  + f"</div><ul class='flist'>{items}</ul><p class='src'>One read by "
                  f"{esc(fresh.get('model', 'an LLM'))} on {esc(fresh.get('run_on', ''))} (about "
                  f"${fresh.get('cost_usd', 0):.3f}), saved to a file: this page calls no model. Read it as a second "
                  f"opinion; the rules on the left are deterministic.</p></div>")
    else:
        ai_col = ("<div class='card'><div class='muted'>A fresh-eyes AI read of the same files</div><p>Not run for this "
                  "register yet. It is one LLM call (<code>register_check.py --fresh-eyes</code>).</p></div>")
    plans = A["plans"]
    eco = []
    if plans:
        r0 = plans[0]
        eco.append(f"<b>Most robust:</b> “{esc(r0['label'])}” needs "
                   f"{r0['distance_to_failure'] or 'more than 3'} things to go wrong and breaks in "
                   f"{_pct(r0['share_of_sampled_worlds_broken'])} of sampled worlds.")
        ones = [p for p in plans if p["distance_to_failure"] == 1]
        if ones:
            causes: dict[str, int] = {}
            for p in ones:
                for s in p["top_sets"]:
                    if len(s["labels"]) == 1:
                        causes[s["labels"][0]] = causes.get(s["labels"][0], 0) + 1
            top = sorted(causes.items(), key=lambda x: -x[1])[:3]
            eco.append(f"<b>{len(ones)} of {len(plans)} plans break on one reaction.</b> "
                       + "; ".join(f"“{esc(k)}” alone breaks {v} plan{'s' if v != 1 else ''}" for k, v in top) + ".")
        best = max(plans, key=lambda p: p["value"])
        if best is not r0:
            eco.append(f"<b>Worth most if nobody reacts:</b> “{esc(best['label'])}” at "
                       f"{money(best['value'], A['spec'].currency)}, which breaks in "
                       f"{_pct(best['share_of_sampled_worlds_broken'])} of sampled worlds.")
    w = A["wwhtbt"]
    if w:
        tail = f" {_verdict(w)}" if w["rate_ratio"] else ""
        eco.append(f"<b>What would have to be true:</b> each 1M in {esc(w['a'])} must win {w['ratio']:.2f}× the "
                   f"share points of a 1M in {esc(w['b'])}.{tail}")
    eco_col = (f"<div class='card'><div class='muted'>The economics · from the config</div><ul class='flist'>"
               + "".join(f"<li>{x}</li>" for x in eco) + "</ul></div>")
    return (_band_open("What leadership should know before the meeting",
                       "Three independent reads of the same company: deterministic rules on the register, one AI read "
                       "of the same files for what rules can't see, and the economics. Where two agree, trust it more.",
                       alt, "findings")
            + f"<div class='three'>{rules_col}{ai_col}{eco_col}</div></div></div>")


def decisions_band(A: dict, alt: bool) -> str:
    note = A.get("notes", {}).get("decisions", "")
    rows = ""
    for x in A["decisions"]:
        d = x["d"]
        meta = " · ".join(v for v in (d.get("status", ""), (f"decided {d['decided_on']}" if d.get("decided_on") else ""),
                                            f"{d.get('impact', '')} impact", d.get("reversibility", "")) if v)
        reads = "".join(f"<div>{dot(r['band'])} {esc(r['inst']['instrument_id'])}: "
                        + (f"<b>{esc(r['reading']['value'])}</b> {esc(r['inst'].get('unit', ''))} on {esc(r['reading']['read_at'])}"
                           if r["reading"] else "no reading") + "</div>" for r in x["readings"]) or \
            "<span class='muted'>no instrument</span>"
        flags = "".join(f"<div class='flag'>{esc(plain_check(f['check']))}</div>" for f in x["flags"]
                        if f["check"] != "reversibility label")
        rows += (f"<tr><td><b>{esc(d['title'])}</b><div class='muted'>{esc(d.get('owner', ''))} · {esc(meta)}</div></td>"
                 f"<td>{esc(d.get('tripwire', '') or '-')}<div class='muted'>Register: {esc(x['status'] or '-')}</div>{flags}</td>"
                 f"<td>{reads}</td></tr>")
    return (_band_open("The decisions, their tripwires and today's readings",
                       "Each decision's own condition for reopening it, what the register says about it, and the latest "
                       "reading of every instrument behind it, re-banded by code. A red note means a rule found a problem "
                       "with that row.", alt, "decisions") + note
            + f"<div class='chartwrap'><table><tr><th>Decision</th><th>Tripwire and register status</th><th>Latest readings "
              f"(band computed from the value)</th></tr>{rows}</table></div></div></div>")


def assumptions_band(A: dict, alt: bool) -> str:
    rows = ""
    xs = sorted(A["assumptions"], key=lambda x: (x["band"] != "unwatched", not x["mismatch"]))
    for x in xs:
        a, i, r = x["a"], x["inst"], x["reading"]
        watch = (f"{esc(i['question'])}<div class='muted'>{esc(i.get('cadence', ''))} · holding {esc(i.get('holding', ''))}</div>"
                 if i else "<b class='fired'>Nothing watches it</b>")
        reading = (f"{dot(x['band'])} <b>{esc(r['value'])}</b> on {esc(r['read_at'])}" if r else dot(x["band"]))
        said = esc(x["said"] or "no status")
        if x["mismatch"]:
            said = f"<b class='fired'>{said}</b><div class='muted'>reading says {esc(x['band'])}</div>"
        lb = "load-bearing" if a.get("load_bearing", "").lower() == "yes" else "supporting"
        rows += (f"<tr><td>{esc(a['statement'])}<div class='muted'>{esc(a.get('owner') or 'no owner')} · {lb} · "
                 f"{esc(a['decision_id'])}</div></td><td>{watch}</td><td>{reading}</td><td>{said}</td></tr>")
    n = len(A["assumptions"])
    unw = sum(x["band"] == "unwatched" for x in A["assumptions"])
    mis = sum(x["mismatch"] for x in A["assumptions"])
    return (_band_open("Which assumptions are watched",
                       f"{n} assumptions hold the decisions up. {unw} {'has' if unw == 1 else 'have'} no instrument, and {mis} "
                       f"{'say' if mis != 1 else 'says'} something different from {'their' if mis != 1 else 'its'} "
                       f"latest reading. Those come first.", alt, "assumptions")
            + f"<div class='chartwrap'><table><tr><th>Assumption</th><th>What watches it</th><th>Latest reading</th>"
              f"<th>Register says</th></tr>{rows}</table></div></div></div>")


def actors_band(A: dict, alt: bool) -> str:
    groups = sorted(A["actors"], key=lambda g: -max(e["p_hi"] for e in g["events"]))
    card = lambda g: (f"<div class='card'><b>{esc(_who(g['actor'], A['reg']))}</b><ul>"
                      + "".join(f"<li>{esc(e['label'])} <span class='muted'>({_p_range(e)})</span></li>" for e in g["events"])
                      + "</ul></div>")
    cards = "".join(card(g) for g in groups[:9])
    if len(groups) > 9:
        cards += (f"</div><details style='margin-top:14px'><summary>Show the other {len(groups) - 9} actors</summary>"
                  f"<div class='grid' style='margin-top:14px'>" + "".join(card(g) for g in groups[9:]) + "</div></details><div>")
    n_ev = sum(len(g["events"]) for g in groups)
    c = A["company"]
    how = ("Their odds come from reaction rates measured in Vireon's live AI rehearsals where those exist, and from "
           "labelled assumptions otherwise." if c.live_rehearsal else
           "Their odds are written in the config with the case, not measured: no AI actor has played them yet.")
    return (_band_open("Who reacts, and how likely",
                       f"{len(groups)} actors, inside and outside the company, with {n_ev} ways to respond. A reaction "
                       f"only counts if the plan provokes it. {how}", alt, "actors")
            + f"<div class='grid'>{cards}</div></div></div>")


def plans_band(A: dict, alt: bool) -> str:
    cur = A["spec"].currency
    def row(r):
        top = r["top_sets"][0] if r["top_sets"] else None
        weak = (" + ".join(esc(x) for x in top["labels"]) + f" <span class='muted'>(-{money(top['drop'], cur)})</span>"
                if top else "<span class='muted'>nothing within 3 reactions</span>")
        d = r["distance_to_failure"]
        return (f"<tr><td><b>{esc(r['label'])}</b></td><td>{money(r['value'], cur)}</td><td>{d if d is not None else '> 3'}</td>"
                f"<td>{_pct(r['share_of_sampled_worlds_broken'])}</td><td>{weak}</td></tr>")
    head = ("<tr><th>Plan</th><th>Value if nobody reacts</th><th>Reactions that break it</th><th>Breaks in sampled "
            "worlds</th><th>Easiest way it breaks</th></tr>")
    plans = A["plans"]
    shown, rest = plans[:8], plans[8:]
    more = (f"<details style='margin-top:12px'><summary>Show the other {len(rest)} plans</summary><div class='chartwrap'>"
            f"<table>{head}{''.join(row(r) for r in rest)}</table></div></details>") if rest else ""
    return (_band_open("The plans compared",
                       f"A plan breaks when reactions cut {LOSS:.0%} or more of its value. “Reactions that break "
                       "it” is how many things must go wrong; the sampled share uses each reaction's odds. Most "
                       "robust (breaks least often) first. Not a forecast: it shows what breaks each plan and how easily.", alt, "plans")
            + f"<p class='note' style='margin:-12px 0 18px'>{esc(EV.CONFIG)}."
            + (f" {esc(EV.WHY_THEY_DIFFER)}" if A["company"].live_rehearsal else "") + "</p>"
            + f"<div class='chartwrap'><table>{head}{''.join(row(r) for r in shown)}</table></div>{more}</div></div>")


def _verdict(w: dict) -> str:
    """The config's own share-gain rates against the bar. Those rates are assumptions, so a near miss is a knife edge."""
    gap = w["rate_ratio"] / w["ratio"] - 1
    side = "clears" if gap >= 0 else "misses"
    edge = (" A knife edge: a small change in an assumed rate flips it, so this is the number to argue about."
            if abs(gap) < 0.10 else "")
    return (f"The config assumes {esc(w['a'])} wins {w['rate_ratio']:.2f}× (an assumption, not data), which {side} the "
            f"bar by {abs(gap):.0%}.{edge}")


def wwhtbt_band(A: dict, alt: bool) -> str:
    w = A["wwhtbt"]
    if not w:
        return ""
    m = {x.name: x for x in A["economy"]["markets"]}
    a, b = m[w["a"]], m[w["b"]]
    pa = a.size_m * (1 + a.growth_pct / 100) * a.gross_margin
    pb = b.size_m * (1 + b.growth_pct / 100) * b.gross_margin
    verdict = f"<p style='margin-top:18px'>{_verdict(w)}</p>" if w["rate_ratio"] else ""
    return (_band_open("What would have to be true",
                       f"For a 1M in {esc(w['a'])} to earn as much margin as a 1M in {esc(w['b'])}, it must win "
                       f"this many times the market-share points. Nobody has to agree on a forecast to argue about this "
                       f"one number.", alt, "wwhtbt")
            + f"<div class='grid'><div class='card'><div class='muted'>Required</div><div class='big'>≥ {w['ratio']:.2f}×</div>"
              f"<div class='muted'>share points per 1M, {esc(w['a'])} vs {esc(w['b'])}</div></div>"
              f"<div class='card'><div class='muted'>Margin a share point earns next year</div><div class='big'>"
              f"{money(pb * 1e4, A['spec'].currency)} vs {money(pa * 1e4, A['spec'].currency)}</div><div class='muted'>"
              f"{esc(w['b'])} vs {esc(w['a'])}: size × next year's growth × gross margin</div></div></div>"
              f"{verdict}</div></div>")


def _rel(path: str) -> str:
    return os.path.relpath(path, REG.ROOT).replace("\\", "/")


def method_band(A: dict, alt: bool, extra: str = "") -> str:
    c = A["company"]
    live = (f"<div class='card'><div class='muted'>Also for {esc(c.name)}</div><p><b>A live rehearsal.</b> AI actors play "
            f"the customers, rivals, distributor, regulator and Vireon's own people round after round, with code computing "
            f"every number. Start with the <a href='/'>overview</a> or <a href='/replay'>replay a recorded run</a>.</p></div>"
            if c.live_rehearsal else
            f"<div class='card'><div class='muted'>Not yet for {esc(c.name)}</div><p><b>No live rehearsal.</b> The reactions "
            f"above are probabilities written into the config. The live version needs a brief for each actor (Vireon's 18 "
            f"are hand-written in <code>actors.py</code>); this report is everything that runs without one.</p></div>")
    return (_band_open("How this report was made", "", alt, "method")
            + f"<div class='grid'><div class='card'><div class='muted'>Same code for every company</div><p>"
              f"<code>register_check.py</code> applies the rules to the seven register files; <code>parametric.py</code> "
              f"turns the config into values, reactions and the search for what breaks each plan. No line of either "
              f"names a company.</p></div><div class='card'><div class='muted'>What is data and what isn't</div><p>Register "
              f"rows and readings are the company's own. Market rates, reaction odds and share gains in the config are "
              f"assumptions, and the report labels them. The AI read is one saved LLM call.</p></div>{live}</div>"
              f"{extra}<p class='note'>Inputs: <code>{esc(_rel(c.register_dir))}</code> and "
              f"<code>{esc(_rel(c.economics))}</code>. As of {A['as_of']}.</p></div></div>")


SECTIONS = [("economics", "Economics"), ("findings", "Findings"), ("decisions", "Decisions"),
            ("assumptions", "Assumptions"), ("actors", "Who reacts"), ("plans", "Plans"), ("wwhtbt", "Must be true"),
            ("method", "Method")]


def render(slug: str, extra: str = "", notes: dict | None = None) -> tuple[str, str]:
    """(hero, body) for the company's board report; `extra` is appended to the method band (web.py adds Vireon's
    deeper case-engine findings there)."""
    A = {**analyse(slug), "notes": notes or {}}
    bands = [economy_band, findings_band, decisions_band, assumptions_band, actors_band, plans_band, wwhtbt_band]
    body = "".join(f(A, i % 2 == 0) for i, f in enumerate(bands)) + method_band(A, len(bands) % 2 == 0, extra)
    return hero(A), body


# ---------------------------------------------------------------- JSON (for other frontends: /api/company/<slug>)
def company_json(c) -> dict:
    return {"slug": c.slug, "name": c.name, "tagline": c.tagline, "description": c.description,
            "case_date": c.case_date, "accent": c.accent, "logo_svg": REG.logo(c.slug, 64),
            "facts": [{"label": k, "value": v} for k, v in c.facts], "money": c.money, "scarce": c.scarce,
            "on_the_table": c.on_the_table, "profile_source": c.profile_source, "live_rehearsal": c.live_rehearsal,
            "report_url": c.report_url}


def as_json(slug: str) -> dict:
    """Everything the board report shows, as data. Same numbers as /c/<slug>."""
    A = analyse(slug)
    e = A["economy"]
    return {
        "company": company_json(A["company"]), "as_of": A["as_of"].isoformat(), "currency": A["spec"].currency,
        "loss_threshold": LOSS,
        "economy": {**{k: v for k, v in e.items() if k != "markets"},
                    "markets": [{"name": m.name, "size_m": m.size_m, "growth_pct": m.growth_pct,
                                 "gross_margin": m.gross_margin, "share_gain_pp_per_m": m.share_gain_pp_per_m,
                                 "share_gain_is_assumption": True} for m in e["markets"]]},
        "register_rules": A["rules"],
        "fresh_eyes": A["fresh"],
        "plans": [{k: r[k] for k in ("plan", "label", "description", "value", "floor", "distance_to_failure",
                                     "share_of_sampled_worlds_broken", "top_sets")} for r in A["plans"]],
        "what_would_have_to_be_true": A["wwhtbt"],
        "decisions": [{"decision": x["d"], "tripwire_status": x["status"], "flags": x["flags"],
                       "readings": [{"instrument": r["inst"], "reading": r["reading"], "band": r["band"]}
                                    for r in x["readings"]]} for x in A["decisions"]],
        "assumptions": [{"assumption": x["a"], "instrument": x["inst"], "reading": x["reading"], "band": x["band"],
                         "register_says": x["said"], "mismatch": x["mismatch"]} for x in A["assumptions"]],
        "actors": A["actors"],
    }


# ---------------------------------------------------------------- all companies, side by side
def compare_rows() -> list[tuple[str, list[str]]]:
    cos = list(REG.COMPANIES)
    As = [analyse(s) for s in cos]
    def mk(f):
        return [f(A) for A in As]
    cur = lambda A: A["spec"].currency
    rows = [
        ("Business", mk(lambda A: esc(A["company"].tagline))),
        ("How it earns", mk(lambda A: esc(A["company"].money.split(". ")[0] + "."))),
        ("Markets in the plans", mk(lambda A: "<br>".join(
            f"{esc(m.name)}: {_size(m.size_m, cur(A))}, +{m.growth_pct:g}%/yr" for m in A["economy"]["markets"]))),
        ("Gross margin in those markets", mk(lambda A: "{:.0%} to {:.0%}".format(*A["economy"]["margins"])
                                             if A["economy"]["margins"][0] != A["economy"]["margins"][1]
                                             else f"{A['economy']['margins'][0]:.0%}")),
        ("Growth budget", mk(lambda A: money(A["economy"]["budget_total_m"] * 1e6, cur(A)))),
        ("Open orders", mk(lambda A: f"{A['economy']['orders']} worth {money(A['economy']['order_list'], cur(A))}")),
        ("Recurring contracts at stake", mk(lambda A: f"{A['economy']['contracts']} worth "
                                            f"{money(A['economy']['contracts_per_year'], cur(A))} a year")),
        ("Cost shock", mk(lambda A: (f"{', '.join(f'{r:.0%}' for r in A['economy']['levy_rates'])} levy on "
                                     f"{A['economy']['levied_orders']} order{'s' if A['economy']['levied_orders'] != 1 else ''}: "
                                     f"{money(A['economy']['levy'], cur(A))}") if A["economy"]["levied_orders"] else "none")),
        ("What's scarce", mk(lambda A: esc(A["company"].scarce))),
        ("Register", mk(lambda A: f"{len(A['reg']['decisions'])} decisions, {len(A['reg']['assumptions'])} assumptions, "
                                  f"{len(A['reg']['instruments'])} instruments")),
        ("Problems a rule finds", mk(lambda A: f"{sum(r['severity'] == 'high' for r in A['rules'])} high, "
                                              f"{len(A['rules'])} in all")),
        ("Plans that break on one reaction", mk(lambda A: f"{sum(p['distance_to_failure'] == 1 for p in A['plans'])} of "
                                                          f"{len(A['plans'])}")),
        ("What would have to be true", mk(lambda A: (f"{esc(A['wwhtbt']['a'])} must win ≥ {A['wwhtbt']['ratio']:.2f}× "
                                                     f"the share points of {esc(A['wwhtbt']['b'])}") if A["wwhtbt"] else "-")),
        ("Live AI rehearsal", mk(lambda A: "Yes: 18 AI actors, recorded runs" if A["company"].live_rehearsal
                                 else "Not yet: reactions are config odds")),
    ]
    return rows


def companies_body() -> tuple[str, str]:
    cards = ""
    for s, c in REG.COMPANIES.items():
        A = analyse(s)
        links = f"<a class='btn' href='{c.report_url}'>Board report</a>"
        if c.live_rehearsal:
            links += " <a href='/'>Live rehearsal</a>"
        cards += (f"<div class='card cocard' style='--accent:{c.accent}'><div class='coid'>{REG.logo(s, 48)}<div>"
                  f"<h2 class='coname'>{esc(c.name)}</h2><div class='muted'>{esc(c.tagline)}</div></div></div><p>{esc(c.description)}</p>"
                  f"<p class='muted'><b>On the table:</b> {esc(c.on_the_table)}</p><div class='cta2'>{links}</div></div>")
    cos = list(REG.COMPANIES.values())
    head = "<tr><th></th>" + "".join(f"<th>{REG.logo(c.slug, 20)} {esc(c.name)}</th>" for c in cos) + "</tr>"
    rows = "".join(f"<tr><td><b>{esc(k)}</b></td>" + "".join(f"<td>{v}</td>" for v in vals) + "</tr>"
                   for k, vals in compare_rows())
    hero_html = (f"<div class='hero'><div class='coid center'>{REG.logo('rehearse', 56)}</div><h1>Two companies, one engine.</h1>"
                 f"<p class='lede'>Every company is a register in Atenos's format plus an economics config. The same code "
                 f"checks the register, prices the plans and searches for what breaks them. Vireon is the challenge case; "
                 f"Linden Quay is a company an outside reviewer wrote to test us blind.</p></div>")
    body = (f"<div class='band'><div class='inner'><div class='grid two'>{cards}</div></div></div>"
            f"<div class='band alt'><div class='inner'><h2>Two different economies.</h2><p class='lede2'>Vireon sells "
            f"equipment with thin, tariff-exposed margins and service on top; Linden Quay sells subscriptions at high "
            f"margins, and its constraint is people's hours, not cash. Every row below is computed from each company's "
            f"files.</p><div class='chartwrap'><table class='cmp'>{head}{rows}</table></div></div></div>")
    return hero_html, body


REPORT_CSS = """
.logo{display:inline-block;vertical-align:middle;flex:none}
footer{padding-top:28px}
.cohero{text-align:left;max-width:none}.cohero>*{max-width:1000px;margin-left:auto;margin-right:auto}
.coid{display:flex;align-items:center;gap:18px}.coid.center{justify-content:center;margin-bottom:18px}
.cohero h1{font-size:48px;margin:0;max-width:none}.eyebrow{font-size:13px;color:var(--accent,var(--grey));font-weight:600;letter-spacing:.02em;text-transform:uppercase}
.tag2{font-size:19px;color:var(--grey);margin:4px 0 0}
.cohero .lede{margin:22px auto 0;max-width:1000px;font-size:19px;color:var(--ink)}
.ontable{background:color-mix(in srgb,var(--accent,var(--blue)) 8%,#fff);border-radius:12px;padding:14px 18px;margin-top:18px!important;font-size:16px}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px 26px;margin-top:22px!important;font-size:15px}
.fact .muted{font-size:12.5px}
.src2{font-size:12.5px;color:var(--grey);margin-top:10px!important}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;align-items:start}
.band .card{background:var(--mist)}.band.alt .card{background:#fff}
.flist{padding-left:0;list-style:none;margin:10px 0 0}.flist li{margin:0 0 12px;font-size:14.5px;line-height:1.42}
.flist .muted{font-size:13px;margin-top:3px}
.sev{margin:0 6px 0 0}.sev.high{background:#fde8ea;color:#b0001a}.sev.medium{background:#fff2dc;color:#8a5300}.sev.low{background:#eef0f3}
.bandtag{display:inline-flex;align-items:center;gap:6px;font-size:13px;color:var(--ink);white-space:nowrap}
.bandtag i{width:9px;height:9px;border-radius:50%;background:var(--c);display:inline-block}
.flag{color:var(--red);font-size:13px;font-weight:600;margin-top:4px}
.review{font-size:13px;margin:4px 0 2px;color:#8a5300}
.card .coname{margin:0;font-size:24px;line-height:1.2}.cocard p{font-size:15.5px}.cta2{display:flex;gap:20px;align-items:center;margin-top:12px}
.grid.two{grid-template-columns:repeat(auto-fit,minmax(380px,1fr))}.grid.four{grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}
table.cmp td{font-size:14.5px}table.cmp td:first-child{width:22%}
.switch{position:relative}.switch summary{list-style:none;display:flex;align-items:center;gap:8px;cursor:pointer;font-size:14px;
color:var(--ink);padding:4px 10px 4px 4px;border-radius:980px;border:1px solid var(--line);background:#fff}
.switch summary::-webkit-details-marker{display:none}.switch summary:after{content:"\\25BE";color:var(--grey);font-size:11px}
.switch .menu{position:absolute;top:40px;left:0;background:#fff;border:1px solid var(--line);border-radius:14px;
box-shadow:0 12px 30px rgba(0,0,0,.12);padding:8px;width:330px;z-index:20}
.switch .item{display:flex;gap:12px;padding:10px;border-radius:10px;color:var(--ink);align-items:flex-start}
.switch .item.cur{background:var(--mist)}.switch .item .name{color:var(--ink)}
.switch .item .links{margin-top:4px;font-size:13px}.switch .item .links .muted{font-size:12.5px}
.switch .item small{display:block;color:var(--grey);font-size:12.5px;line-height:1.35}
.switch .all{display:block;font-size:13px;padding:8px 10px 4px;border-top:1px solid var(--hair);margin-top:4px}
.more{position:relative}.more summary{list-style:none;cursor:pointer;font-size:12px;opacity:.8}.more summary::-webkit-details-marker{display:none}
.more summary:after{content:" \\25BE";font-size:10px}.more .menu{position:absolute;right:0;top:30px;background:#fff;border:1px solid var(--line);
border-radius:12px;box-shadow:0 12px 30px rgba(0,0,0,.12);padding:6px;display:flex;flex-direction:column;min-width:170px;z-index:20}
.more .menu a{padding:8px 12px;border-radius:8px;font-size:13px;opacity:1}.more .menu a:hover{background:var(--mist)}
.brand{display:flex;align-items:center;gap:8px;margin-right:0}.bar .spacer{margin-right:auto}
.step{font-size:13px;font-weight:600;letter-spacing:.02em;text-transform:uppercase;color:var(--blue);margin-bottom:8px}
ul.sets{margin:0;padding-left:20px;font-size:17px}ul.sets li{margin:6px 0}
.grid2{display:grid;grid-template-columns:1.25fr 1fr;gap:22px;align-items:start}
.card.resp p{font-size:17px;margin:6px 0 10px}table.kv td{padding:7px 10px 7px 0;font-size:14.5px}
table.kv td:first-child{color:var(--grey);width:96px}
.band .card.resp{background:var(--mist)}.band.alt .card.resp{background:#fff}
.big2{font-size:24px;font-weight:600;letter-spacing:-0.01em;line-height:1.2;margin:6px 0}
.verdict{border-radius:14px;padding:18px 22px;margin:24px 0 14px;background:var(--mist)}
.verdict .vtag{font-size:28px;font-weight:600}.verdict .vtag:first-letter{text-transform:uppercase}
.verdict.ok .vtag{color:var(--green)}.verdict.fired .vtag{color:var(--red)}.verdict.warnc .vtag{color:#a05a00}
.verdict p{margin:6px 0 0}td.warnc{color:#a05a00;font-weight:600}
@media (max-width:900px){.grid2{grid-template-columns:1fr}.three{grid-template-columns:1fr}.grid.two{grid-template-columns:1fr}}
@media (max-width:734px){.cohero h1{font-size:34px}.coid .logo{width:48px;height:48px}}
"""
