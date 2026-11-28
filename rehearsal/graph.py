"""The decision graph: decisions -> what they assume -> what's watched today -> what the rehearsal found.

Fixed layout (no physics), rendered as inline SVG by code. Labels come from the register files and the
engine; only the short display wording of nodes is written here. Red edges = a rehearsed reaction that breaks
an assumption; dashed nodes = something the register doesn't contain or nothing watches.
"""
from __future__ import annotations

import html

from assumptions import Assumptions
from econ import State, capacity_check, required_effectiveness_ratio
from world import World, assumption_conflicts, eur

INK, GREY, LINE, RED, GREEN, AMBER, BLUE = "#1d1d1f", "#6e6e73", "#c7c7cc", "#d70015", "#248a3d", "#b25000", "#0071e3"
STATUS = {"holding": GREEN, "weakened": AMBER, "not holding": RED}

W, TOP, PITCH, NH = 980, 46, 66, 54
COLS = {"dec": (0, 196), "asm": (246, 214), "ins": (512, 214), "fnd": (778, 202)}

DECISION_LABEL = {"spearhead-southeast-asia": "Put €6M into Southeast Asia (proposed)",
                  "hold-us-prices": "Hold US list prices through the tariff",
                  "brno-assembly": "Assemble US separator orders in Brno",
                  "renew-service-contracts": "Renew US service contracts at list price"}
ASSUMPTION_LABEL = {"us-tariff": "The US tariff stays below 10%",
                    "us-tariffs-stay-high": "US tariffs stay high",
                    "sea-demand": "SEA demand keeps growing fast",
                    "one-market-focus": "One focused market grows faster",
                    "brno-hours": "Brno gives 400 h a week to US orders",
                    "renewal-rate": "90% of US service contracts renew"}
INSTRUMENT_LABEL = {"tariff-rate": "US duty on process equipment", "us-duty-rate": "US duty on EU dosing pumps",
                    "tariffs-end-probability": "Odds tariffs end within a year", "lost-on-price": "US deals lost on price",
                    "brno-assembly-hours": "Brno hours for US orders", "renewals": "US service renewals"}
UNIT = {"tariff-rate": "%", "us-duty-rate": "%", "tariffs-end-probability": "%", "lost-on-price": "%",
        "brno-assembly-hours": " h", "renewals": "%"}


def _wrap(text: str, width: int) -> list[str]:
    return _wrap_all(text, width)[:3]


def _wrap_all(text: str, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + (1 if cur else 0) > width:
            lines.append(cur)
            cur = wd
        else:
            cur = f"{cur} {wd}".strip()
    lines.append(cur)
    return lines


def _node(col: str, row: float, text: str, *, bold=False, ghost=False, dot: str | None = None, sub: str | None = None,
          tone: str = INK) -> tuple[str, tuple[float, float, float, float]]:
    x, w = COLS[col]
    y = TOP + row * PITCH
    chars = int((w - (30 if dot else 20)) / 6.4)
    full = _wrap_all(text, chars)
    fs, lh = 12.5, 15
    if len(full) > 3 and not sub:  # long text: four smaller lines instead of cutting it mid-sentence
        full, fs, lh = _wrap_all(text, int((w - (30 if dot else 20)) / 5.7)), 11, 12
    cap = 4 if fs == 11 else 3
    lines = full[:cap]
    if len(full) > cap:
        lines[-1] = lines[-1].rstrip(".,;:") + "…"
    lines += [sub] if sub else []
    ty = y + NH / 2 - (len(lines) - 1) * lh / 2 + 4
    stroke = f'stroke="{RED}" stroke-dasharray="4 4" fill="#fff"' if ghost else f'stroke="#d2d2d7" fill="#fff"'
    out = [f'<title>{html.escape(text)}</title>',
           f'<rect x="{x}" y="{y}" width="{w}" height="{NH}" rx="12" {stroke} stroke-width="1"/>']
    tx = x + (26 if dot else 12)
    if dot:
        out.append(f'<circle cx="{x + 14}" cy="{y + NH / 2}" r="4.5" fill="{dot}"/>')
    for i, ln in enumerate(lines):
        is_sub = sub is not None and i == len(lines) - 1
        weight = "600" if bold and not is_sub else "400"
        color = GREY if is_sub else (RED if ghost else tone)
        out.append(f'<text x="{tx}" y="{ty + i * lh:.1f}" font-size="{12 if is_sub else fs}" font-weight="{weight}" '
                   f'fill="{color}">{html.escape(ln)}</text>')
    return "<g>" + "".join(out) + "</g>", (x, y, w, NH)


def _edge(a, b, color=LINE, width=1.2, dash: str | None = None) -> str:
    ax, ay = a[0] + a[2], a[1] + a[3] / 2
    bx, by = b[0], b[1] + b[3] / 2
    mx = (ax + bx) / 2
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="M{ax:.1f},{ay:.1f} C{mx:.1f},{ay:.1f} {mx:.1f},{by:.1f} {bx:.1f},{by:.1f}" fill="none" '
            f'stroke="{color}" stroke-width="{width}"{d}/>')


def decision_graph_svg(w: World, watch_rows: list[dict], threshold: float | None) -> str:
    import priors as PR
    A = Assumptions()
    ins_rows = {r["instrument_id"]: r for r in watch_rows}
    parts: list[str] = []
    box: dict[str, tuple] = {}

    # instruments column fixes the rows; ghosts mark what nothing watches
    rows = [("tariff-rate", "us-tariff"), ("us-duty-rate", "us-tariffs-stay-high"),
            ("tariffs-end-probability", "us-tariffs-stay-high"), ("lost-on-price", "us-tariffs-stay-high"),
            ("ghost:sea-demand", "sea-demand"), ("ghost:one-market-focus", "one-market-focus"),
            ("ghost:pay-plan", "pay-plan"), ("ghost:harbor", "harbor"),
            ("brno-assembly-hours", "brno-hours"), ("renewals", "renewal-rate")]
    for i, (iid, _) in enumerate(rows):
        if iid.startswith("ghost:"):
            svg, b = _node("ins", i, "Nothing watches this", ghost=True)
        else:
            r = ins_rows.get(iid)
            v, oc = (r["now"]["value"], r["now"]["outcome"]) if r else (None, "holding")
            sub = (f"{v:g}{UNIT[iid]}; register says {r['recorded']['value']:g}" if r and r["unrecorded_change"]
                   else f"{v:g}{UNIT[iid]}, {oc}")
            svg, b = _node("ins", i, INSTRUMENT_LABEL[iid], dot=STATUS.get(oc, GREY), sub=sub)
        parts.append(svg)
        box[iid] = b

    # assumptions sit at the centre of their instruments
    asm_rows: dict[str, list[int]] = {}
    for i, (_, aid) in enumerate(rows):
        asm_rows.setdefault(aid, []).append(i)
    for aid, rs in asm_rows.items():
        row = sum(rs) / len(rs)
        if aid == "pay-plan":
            svg, b = _node("asm", row, "Not in the register: the 2027 pay plan rewards SEA effort", ghost=True)
        elif aid == "harbor":
            svg, b = _node("asm", row, "Not in the register: Harbor Ridge keeps backing Vireon", ghost=True)
        else:
            svg, b = _node("asm", row, ASSUMPTION_LABEL[aid])
        parts.append(svg)
        box["a:" + aid] = b
        for i in rs:
            iid = rows[i][0]
            parts.insert(0, _edge(b, box[iid], dash="3 4" if iid.startswith("ghost:") else None))

    # decisions sit at the centre of their assumptions
    dec_of = {r["assumption_id"]: r["decision_id"] for r in w.raw["assumptions"]}
    dec_of.update({"pay-plan": "spearhead-southeast-asia", "harbor": "spearhead-southeast-asia"})
    dec_rows: dict[str, list[float]] = {}
    for aid in asm_rows:
        rs = asm_rows[aid]
        dec_rows.setdefault(dec_of[aid], []).append(sum(rs) / len(rs))
    for did, rs in dec_rows.items():
        svg, b = _node("dec", sum(rs) / len(rs), DECISION_LABEL.get(did, did), bold=True)
        parts.append(svg)
        for aid in asm_rows:
            if dec_of[aid] == did:
                parts.insert(0, _edge(b, box["a:" + aid]))

    # what the rehearsal found (computed), linked to the instrument row it threatens
    x = w.tariff_exposure()
    late = capacity_check(w, State(spearhead="sea", tariff="hold",
                                   brno_hours=w.brno_capacity()["latest_actual"] - A["fitter_loss_hours"]), A)["late"]
    worst = max((s["slip_days"] for s in late), default=0)
    prot = [o for o in w.orders if o.protection]
    findings = [
        ("tariff-rate", f"Tariffs stay at 15%: margin on the open orders falls from {x['margin_pct_at_5']:.0f}% to "
                        f"{x['margin_pct_at_15']:.0f}%", RED),
        ("us-duty-rate", f"If tariffs end, SEA must win {required_effectiveness_ratio(w, A, 1.0):.1f}x the share per euro "
                         f"the US wins ({required_effectiveness_ratio(w, A, 0.27):.2f}x at today's 27% odds)", RED),
        ("ghost:sea-demand", (f"A local-content rule would have to block {threshold:.0%} of SEA growth to break the "
                              f"realigned plan" if threshold else "Local-content exposure unknown"), BLUE),
        ("ghost:pay-plan", f"The sales director cuts SEA effort in {PR.p('sales:sea_effort_cut', 'misaligned'):.0%} of "
                           f"worlds while the pay plan stays as drafted", RED),
        ("ghost:harbor", f"Harbor Ridge resists in {PR.HARBOR_RESIST[('no_us_budget', 'no_surcharge')]:.0%} of worlds with "
                         f"no US budget, {PR.HARBOR_RESIST[('no_us_budget', 'surcharge')]:.0%} with a surcharge too", RED),
        ("brno-assembly-hours", f"One more fitter leaves: {len(late)} US orders ship late, the worst by {worst} days", RED),
        ("renewals", f"Price-protection customers drop service in {PR.p('service', 'protection'):.0%} of surcharged "
                     f"worlds; {eur(sum(o.service_contract_value for o in prot))}/yr at stake", RED),
    ]
    for iid, text, color in findings:
        row = [i for i, (r, _) in enumerate(rows) if r == iid][0]
        svg, b = _node("fnd", row, text, tone=INK)
        parts.append(svg)
        parts.insert(0, _edge(box[iid], b, color=color, width=1.6))

    # the conflict: two assumptions on different decisions that can't both hold
    conf = assumption_conflicts(w)
    if conf:
        a, b = box["a:us-tariff"], box["a:us-tariffs-stay-high"]
        x0, y0, y1 = a[0] - 2, a[1] + a[3] / 2, b[1] + b[3] / 2
        parts.append(f'<path d="M{x0},{y0} C{x0 - 34},{y0} {x0 - 34},{y1} {x0},{y1}" fill="none" stroke="{RED}" '
                     f'stroke-width="1.6"/>')
        parts.append(f'<text x="{x0 - 36}" y="{(y0 + y1) / 2 + 4}" font-size="11.5" fill="{RED}" text-anchor="end">'
                     f'can\'t both hold</text>')

    heads = [("dec", "Decisions"), ("asm", "What they assume"), ("ins", "What's watched today"),
             ("fnd", "What the rehearsal found")]
    head = "".join(f'<text x="{COLS[c][0]}" y="18" font-size="13" font-weight="600" fill="{GREY}">{t}</text>'
                   for c, t in heads)
    height = TOP + len(rows) * PITCH
    label = ("Graph of Vireon's decisions, the assumptions they rest on, what is watched today, and what the rehearsal "
             "found. Two assumptions can't both hold; two load-bearing assumptions are not in the register at all.")
    return (f'<svg class="graph" viewBox="0 0 {W} {height}" role="img" aria-label="{html.escape(label)}" '
            f'font-family="-apple-system, BlinkMacSystemFont, \'SF Pro Text\', \'Segoe UI\', Helvetica, Arial, sans-serif">'
            f'<title>{html.escape(label)}</title>{head}{"".join(parts)}</svg>')
