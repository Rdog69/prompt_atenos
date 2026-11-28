"""The overview as a story: the key numbers first, then one chapter per beat, each with one visual.

Every number is computed from the data, the engine, the recorded live run in demo/, or the cited measured runs
(priors.py). Charts are inline SVG (no libraries). Each mark carries a <title> so hovering shows the exact value.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import os

from world import CHRISTMAS, TODAY, World, assumption_conflicts, eur

INK, GREY, HAIR, BLUE, RED, AMBER = "#1d1d1f", "#6e6e73", "#e8e8ed", "#0071e3", "#d70015", "#b25000"
FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Helvetica, Arial, sans-serif"
HERE = os.path.dirname(os.path.abspath(__file__))


def esc(x) -> str:
    return html.escape(str(x))


def _pct(band: str) -> str:
    import re
    return re.sub(r"(\d+(?:\.\d+)?)", r"\1%", band)


# ---------------------------------------------------------------- the four numbers
def key_numbers(w: World, drop: float, base: float) -> str:
    import priors as PR
    eff = PR.COUNTS[("sales:sea_effort_cut", "misaligned")]
    d, r, u = PR.LIVE_BROKEN["sea:hold"], PR.LIVE_BROKEN["sea_aligned:hold"], PR.LIVE_BROKEN["us:hold"]
    conf = assumption_conflicts(w)
    import breakplan as B
    rng = B.effort_range(w)
    tiles = [
        ("1 reaction", f"breaks the proposal as drafted: the sales director answering the 2027 pay plan "
                       f"costs {eur(drop)} of {eur(base)}.",
         f"Structural search over every combination of reactions. Holds if SEA effort falls below {rng['breaks_alone_below']:.0%} "
         f"(the AI runs: about {rng['measured']:.0%}); the pay plan is the biggest single risk below {rng['biggest_below']:.0%}"),
        (f"{eff[0] / eff[1]:.0%}", f"of {eff[1]} live worlds: the AI sales director cuts Southeast Asia effort while the "
                                  f"pay plan stays as drafted. Once it's realigned: 0%.", "Abdo's live runs, Qwen on CSC"),
        (f"{u[0]}% · {PR.LIVE_BROKEN_HAIKU['us:hold'][0]} of {PR.LIVE_BROKEN_HAIKU['us:hold'][1]}",
         f"of live worlds fall 25% short with the €6M in the US and prices held, on two AI models. The SEA plans fall short far "
         f"more often ({d[0]}% and {PR.LIVE_BROKEN_HAIKU['sea:hold'][0]} of {PR.LIVE_BROKEN_HAIKU['sea:hold'][1]} as drafted).",
         "Qwen, 50 worlds per plan (Abdo); Haiku, 30 per plan, current engine"),
        ("0", ("tariff levels keep both decisions safe: the register bets the tariff stays "
               f"{_pct(conf[0]['a_holding'])} and also {_pct(conf[0]['b_holding'])}.") if conf else "tariff conflicts found",
         "Computed from the register's own thresholds"),
    ]
    cells = "".join(f"<div class='stat'><div class='n'>{esc(n)}</div><p>{esc(t)}</p><p class='src'>{esc(s)}</p></div>"
                    for n, t, s in tiles)
    return f"<div class='stats'>{cells}</div>"


# ---------------------------------------------------------------- heatmap: budget x tariff response, share broken live
ROWS = [("us", "€6M in the US"), ("sea_aligned", "€6M in SEA, pay plan realigned"), ("sea", "€6M in SEA, as proposed"),
        ("split", "€3M / €3M split")]
COLS = [("hold", "Hold prices"), ("share", "Split the duty 50/50"), ("targeted", "Targeted surcharge"),
        ("surcharge", "Surcharge everyone")]
STEPS = [(10, "#fff0ee", INK), (25, "#fdd3cd", INK), (50, "#f5a195", INK), (75, "#e2604e", "#fff"),
         (90, "#c4301f", "#fff"), (101, "#96190f", "#fff")]


def _shade(v: float) -> tuple[str, str]:
    for top, fill, text in STEPS:
        if v < top:
            return fill, text
    return STEPS[-1][1], STEPS[-1][2]


def heatmap_svg() -> str:
    import priors as PR
    lw, cw, ch, gap, top = 236, 168, 62, 2, 34
    W = lw + len(COLS) * cw
    H = top + len(ROWS) * ch + 64
    out = [f'<text x="{lw + i * cw + cw / 2}" y="20" text-anchor="middle" font-size="13" font-weight="600" fill="{GREY}">'
           f'{esc(lab)}</text>' for i, (_, lab) in enumerate(COLS)]
    for j, (sh, rlab) in enumerate(ROWS):
        y = top + j * ch
        weight = "600" if sh == "sea" else "400"
        out.append(f'<text x="0" y="{y + ch / 2 + 5}" font-size="14" font-weight="{weight}" fill="{INK}">{esc(rlab)}</text>')
        for i, (tm, clab) in enumerate(COLS):
            v, lo, hi = PR.LIVE_BROKEN[f"{sh}:{tm}"]
            fill, txt = _shade(v)
            x = lw + i * cw
            ring = f' stroke="{INK}" stroke-width="2"' if (sh, tm) == ("sea", "hold") else ""
            out.append(f'<g><title>{esc(rlab)} + {esc(clab.lower())}: falls 25% short in {v}% of 50 live worlds '
                       f'(95% interval {lo}-{hi}%)</title>'
                       f'<rect x="{x + gap}" y="{y + gap}" width="{cw - 2 * gap}" height="{ch - 2 * gap}" rx="8" '
                       f'fill="{fill}"{ring}/>'
                       f'<text x="{x + cw / 2}" y="{y + ch / 2 + 6}" text-anchor="middle" font-size="18" font-weight="600" '
                       f'fill="{txt}">{v}%</text></g>')
    # legend: the ramp
    ly = top + len(ROWS) * ch + 26
    out.append(f'<text x="0" y="{ly + 12}" font-size="12.5" fill="{GREY}">Share of live worlds that fall 25% short</text>')
    lx, sw = lw, 70
    prev = 0
    for k, (topv, fill, _) in enumerate(STEPS):
        out.append(f'<rect x="{lx + k * sw}" y="{ly}" width="{sw - 2}" height="14" rx="3" fill="{fill}"/>')
        out.append(f'<text x="{lx + k * sw}" y="{ly + 30}" font-size="11.5" fill="{GREY}">{prev}%</text>')
        prev = min(topv, 100)
    out.append(f'<text x="{lx + len(STEPS) * sw - 2}" y="{ly + 30}" font-size="11.5" fill="{GREY}" text-anchor="end">100%</text>')
    out.append(f'<text x="{lw + len(COLS) * cw}" y="{ly + 12}" font-size="12.5" fill="{GREY}" text-anchor="end">'
               f'Outlined: the proposal on the table</text>')
    label = "Heatmap of the share of live rehearsals that fall 25% short, by budget choice and tariff response."
    return (f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" font-family="{FONT}">'
            f'<title>{label}</title>{"".join(out)}</svg>')


def heatmap_table() -> str:
    import priors as PR
    head = "".join(f"<th>{esc(c)}</th>" for _, c in COLS)
    rows = "".join(f"<tr><td>{esc(r)}</td>" + "".join(f"<td>{PR.LIVE_BROKEN[f'{s}:{t}'][0]}%</td>" for t, _ in COLS)
                   + "</tr>" for s, r in ROWS)
    return f"<details><summary>Show as a table</summary><table><tr><th></th>{head}</tr>{rows}</table></details>"


# ---------------------------------------------------------------- the recorded run: effort and hiring by round
def effort_svg() -> str:
    path = os.path.join(HERE, "demo", "replay_sea_targeted.json")
    if not os.path.exists(path):
        return ""
    log = json.load(open(path, encoding="utf-8"))[0]["log"]
    pts = []
    for r in log:
        sd = (r["replies"].get("sales_director") or {}).get("reply") or {}
        tm = (r["replies"].get("sea_team") or {}).get("reply") or {}
        pts.append((r["round"], r["date"], float(sd.get("sea_effort", 0)), float(tm.get("hire_fill_rate", 0)),
                    r.get("response") or ""))
    W, H, L, R, T, B = 760, 330, 58, 150, 76, 46
    xs = {p[0]: L + (p[0] - 1) * (W - L - R) / max(1, len(pts) - 1) for p in pts}
    y = lambda v: T + (1 - v) * (H - T - B)
    out = []
    for g in (0, 0.5, 1.0):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(g)}" y2="{y(g)}" stroke="{HAIR}" stroke-width="1"/>'
                   f'<text x="{L - 10}" y="{y(g) + 4}" text-anchor="end" font-size="12" fill="{GREY}">{g:.0%}</text>')
    for rnd, date, *_ in pts:
        d = dt.date.fromisoformat(date)
        out.append(f'<text x="{xs[rnd]}" y="{H - 16}" text-anchor="middle" font-size="12.5" fill="{GREY}">'
                   f'Round {rnd}, {d:%d %b}</text>')
    # annotation: the plan is announced as drafted in round 2, the AI CEO realigns it
    x2 = xs[2]
    out.append(f'<line x1="{x2}" x2="{x2}" y1="{T - 18}" y2="{H - B}" stroke="{GREY}" stroke-dasharray="3 4" stroke-width="1"/>'
               f'<text x="{x2 + 8}" y="{T - 22}" font-size="12.5" fill="{INK}">Pay plan announced as drafted; '
               f'the AI CEO then realigns it</text>')
    for key, idx, color, name in (("effort", 2, BLUE, "SEA sales effort"), ("hiring", 3, AMBER, "SEA hiring")):
        d = " ".join(f"{'M' if i == 0 else 'L'}{xs[p[0]]:.1f},{y(p[idx]):.1f}" for i, p in enumerate(pts))
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>')
        for p in pts:
            out.append(f'<g><title>{name}, round {p[0]}: {p[idx]:.0%}</title><circle cx="{xs[p[0]]}" cy="{y(p[idx])}" '
                       f'r="5" fill="{color}" stroke="#fff" stroke-width="2"/></g>')
        mid = pts[1]
        dy = 18 if key == "effort" else -10
        out.append(f'<text x="{xs[mid[0]] - 10}" y="{y(mid[idx]) + dy}" text-anchor="end" font-size="13" '
                   f'font-weight="600" fill="{INK}">{mid[idx]:.0%}</text>')
        last = pts[-1]
        out.append(f'<text x="{xs[last[0]] + 12}" y="{y(last[idx]) + (4 if key == "effort" else 16)}" font-size="13" '
                   f'fill="{INK}">{name} {last[idx]:.0%}</text>')
    legend = "".join(f'<rect x="{L + i * 290}" y="6" width="14" height="4" rx="2" fill="{c}"/>'
                     f'<text x="{L + i * 290 + 20}" y="12" font-size="12.5" fill="{INK}">{n}</text>'
                     for i, (c, n) in enumerate(((BLUE, "SEA sales effort (sales director)"), (AMBER, "SEA hiring (SEA team)"))))
    label = "Line chart of SEA sales effort and SEA hiring by round in one recorded live run."
    return (f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" font-family="{FONT}">'
            f'<title>{label}</title>{legend}{"".join(out)}</svg>')


# ---------------------------------------------------------------- the calendar of decisions
def timeline_svg(w: World) -> tuple[str, list[dict]]:
    import leadership as L
    dps = L.decision_points(w)
    dated = [d for d in dps if d["date"] and not d.get("date_label")]
    undated = [d for d in dps if d["date"] and d.get("date_label")]
    start, end = TODAY, dt.date(2027, 1, 6)
    W, H, L, R = 980, 210, 20, 20
    x = lambda d: L + (d - start).days / (end - start).days * (W - L - R)
    ay = 120
    out = [f'<rect x="{x(CHRISTMAS[0])}" y="{ay - 40}" width="{x(CHRISTMAS[1]) - x(CHRISTMAS[0])}" height="80" rx="8" '
           f'fill="#f5f5f7"/><text x="{x(CHRISTMAS[0]) + 8}" y="{ay + 32}" font-size="12" fill="{GREY}">Christmas: Brno at '
           f'58% capacity</text>',
           f'<line x1="{L}" x2="{W - R}" y1="{ay}" y2="{ay}" stroke="{GREY}" stroke-width="1.2"/>']
    for d in (dt.date(2026, 12, 1), dt.date(2027, 1, 1)):
        out.append(f'<line x1="{x(d)}" x2="{x(d)}" y1="{ay - 5}" y2="{ay + 5}" stroke="{GREY}"/>'
                   f'<text x="{x(d)}" y="{ay + 22}" text-anchor="middle" font-size="12" fill="{GREY}">{d:%d %b}</text>')
    out.append(f'<circle cx="{x(start)}" cy="{ay}" r="4" fill="{GREY}"/><text x="{x(start)}" y="{ay + 22}" '
               f'font-size="12" fill="{GREY}">Today, {start:%d %b}</text>')
    short = {"The US tariff response (open since the 26 Oct meeting)": "Decide the tariff response",
             "Brno overtime / re-sequencing before the Christmas dip": "Brno overtime and order sequence"}
    for k, d in enumerate(sorted(dated, key=lambda d: d["date"])):
        day = dt.date.fromisoformat(d["date"])
        lab = short.get(d["decide"], d["decide"].replace("Renewal terms for ", "Renewal: "))
        lab = lab.split(" Regional")[0].split(" Produce")[0] if lab.startswith("Renewal: ") else lab  # short; hover has the name
        lab = lab if len(lab) <= 34 else lab[:33] + "…"
        up = k % 2 == 0
        ty = ay - 58 if up else ay + 52
        out.append(f'<g><title>{esc(d["date"])}: {esc(d["decide"])}. Owner: {esc(d["owner"])}. {esc(d["why"])}</title>'
                   f'<line x1="{x(day)}" x2="{x(day)}" y1="{ay}" y2="{ty + (12 if up else -24)}" stroke="{HAIR}" stroke-width="1"/>'
                   f'<circle cx="{x(day)}" cy="{ay}" r="6" fill="{RED if k == 0 else BLUE}" stroke="#fff" stroke-width="2"/>'
                   f'<text x="{x(day)}" y="{ty}" text-anchor="middle" font-size="13" font-weight="600" fill="{INK}">{day:%d %b}</text>'
                   f'<text x="{x(day)}" y="{ty + 16}" text-anchor="middle" font-size="12.5" fill="{INK}">{esc(lab)}</text></g>')
    label = "Timeline of dated decision points from today to early January."
    svg = (f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" font-family="{FONT}">'
           f'<title>{label}</title>{"".join(out)}</svg>')
    return svg, undated + [d for d in dps if not d["date"]]


# ---------------------------------------------------------------- why trust it
def trust_row() -> str:
    tiles = [("8 of 8", "problems an outside reviewer hid in a company we had never seen were found, blind (code rules, one "
                        "fresh-eyes AI read and the generic economics; our findings were committed before the answer key "
                        "was opened).", ""),
             ("6 of 6", "outcome directions right when the actors rehearsed two of the case's own (synthetic) 2025 price moves, "
                        "each frozen at the day before. Win rate within 2.2 points both times. They overstate how much "
                        "customers blame price, both times.", ""),
             ("7 → 17-19", "of 20 problems in the Vireon data: a plain AI reading every file, then our analysis plus a "
                           "fresh-eyes pass, graded by an AI from a different model family. Hidden ones: 4 of 4.", ""),
             ("98%", "of the numbers the AI actors cite match the data or a shown calculation (a numeric check: it doesn't "
                     "verify the number is about the right customer or period).", "")]
    cells = "".join(f"<div class='stat small'><div class='n'>{esc(n)}</div><p>{esc(t)}</p></div>" for n, t, _ in tiles)
    return f"<div class='stats'>{cells}</div>"
