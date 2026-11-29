"""Judge-facing web app + signpost watcher (stdlib only). Runs locally or on Maritime.

    py -3 web.py                 # http://localhost:8080
    PORT=9000 py -3 web.py

Routes: /  (dashboard)   /run  (offline rehearsal)   /watch  (signpost watcher)
        /api/state  /api/watch  /health  POST /chat  (Maritime agent contract: cron triggers run the watcher)
No LLM calls here: everything is code over the Vireon data, so the page is free to run 24/7.
"""
from __future__ import annotations

import datetime as dt
import html
import io
import json
import math
import os
import re
import sys
import threading
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evidence as EV  # noqa: E402
import registry  # noqa: E402
import report  # noqa: E402
import watcher  # noqa: E402
from assumptions import DEFAULTS, Assumptions  # noqa: E402
from econ import SPEARHEAD_MOVES, TARIFF_MOVES, required_effectiveness_ratio  # noqa: E402
from engine import DEFAULT_SCHEDULE, run  # noqa: E402
from issues import build_issues  # noqa: E402
from world import World, brno_feasibility, eur, holiday_factor_from_data  # noqa: E402

W = World.load()
LOCK = threading.Lock()
DATA_DIR = os.environ.get("REHEARSE_LOG_DIR") or ("/data" if os.path.isdir("/data") else os.path.join(os.path.dirname(__file__), "runs"))
SCHEDULES = [{"id": "signpost-check", "cron": "0 */6 * * *", "tz": "Europe/Helsinki",
              "prompt": "Run the signpost check", "enabled": True}]
WORLDS = {"tariffs stay": {2: ["incentive-plan", "fitter-3"]},
          "tariff deal": {2: ["incentive-plan", "fitter-3"], 3: ["tariff-deal"]}}

CSS = """
:root{--ink:#1d1d1f;--grey:#6e6e73;--mist:#f5f5f7;--line:#d2d2d7;--hair:#e8e8ed;--blue:#0071e3;--link:#0066cc;
--red:#d70015;--green:#248a3d}
*{box-sizing:border-box}
body{margin:0;background:var(--mist);color:var(--ink);font:17px/1.47 -apple-system,BlinkMacSystemFont,"SF Pro Text",
"Segoe UI",Helvetica,Arial,sans-serif;letter-spacing:-0.022em;-webkit-font-smoothing:antialiased}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
:focus-visible{outline:2px solid var(--blue);outline-offset:2px;border-radius:4px}
header{position:sticky;top:0;z-index:10;background:rgba(251,251,253,.82);backdrop-filter:saturate(180%) blur(20px);
-webkit-backdrop-filter:saturate(180%) blur(20px);border-bottom:1px solid rgba(0,0,0,.08)}
.bar{max-width:1024px;margin:0 auto;padding:0 22px;height:48px;display:flex;align-items:center;gap:24px}
.brand{font-family:"Palatino Linotype",Palatino,"Book Antiqua","Iowan Old Style",Georgia,serif;font-weight:400;font-size:21px;letter-spacing:0;color:var(--ink);margin-right:auto}
.brand:hover{text-decoration:none}
nav{display:flex;gap:20px;align-items:center;white-space:nowrap}
nav a{color:var(--ink);opacity:.8;font-size:12px;letter-spacing:-0.01em;white-space:nowrap}
nav a:hover{opacity:1;text-decoration:none}
.hero{background:#fff;padding:44px 22px 32px;text-align:center}
.hero h1{font-size:52px;line-height:1.07;font-weight:600;letter-spacing:-0.005em;margin:0 auto;max-width:860px}
.hero .lede{font-size:20px;line-height:1.38;color:var(--grey);max-width:760px;margin:14px auto 0;letter-spacing:.011em}
.hero .lede.small{font-size:15px;margin-top:10px}
.hero .stats{margin-top:34px}
.hero .cta{margin-top:26px;display:flex;gap:28px;justify-content:center;align-items:center;flex-wrap:wrap;font-size:17px}
.btn{display:inline-block;background:var(--blue);color:#fff;border-radius:980px;padding:11px 22px}
.btn:hover{text-decoration:none;background:#0077ed}
.graphwrap{max-width:1000px;margin:52px auto 0;overflow-x:auto;text-align:left}
.band{background:#fff;padding:84px 22px}.band.alt{background:var(--mist)}
.band .inner{max-width:1000px;margin:0 auto}
.band h2{font-size:40px;line-height:1.1;letter-spacing:-0.01em;margin:0 0 14px;max-width:820px}
.lede2{font-size:19px;line-height:1.42;color:var(--grey);max-width:740px;margin:0 0 30px;letter-spacing:.004em}
.band .graphwrap{margin-top:8px}
.chartwrap{overflow-x:auto}.chart{display:block;width:100%;min-width:640px;height:auto}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:30px;max-width:1000px;margin:56px auto 0;text-align:left}
.stat .n{font-size:46px;font-weight:600;letter-spacing:-0.02em;line-height:1.05;color:var(--ink)}
.stat.small .n{font-size:36px}
.stat p{font-size:15px;line-height:1.45;color:var(--ink);margin:10px 0 0;letter-spacing:-0.012em}
.stat .src{font-size:12.5px;color:var(--grey);margin-top:6px}
.chips{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}
.chip{background:var(--mist);border-radius:14px;padding:12px 16px;font-size:14px;line-height:1.4;max-width:470px}
.band.alt .chip{background:#fff}
.graph{display:block;width:100%;min-width:760px;height:auto}
.note{font-size:14px;color:var(--grey);max-width:1000px;margin:18px auto 0;text-align:left;letter-spacing:-0.016em}
main{max-width:1024px;margin:0 auto;padding:28px 22px 56px}
section{background:#fff;border-radius:18px;padding:34px 38px;margin:0 0 20px}
h2{font-size:32px;line-height:1.125;font-weight:600;letter-spacing:.004em;margin:0 0 16px}
p{margin:0 0 12px}
table{border-collapse:collapse;width:100%;font-size:15px;letter-spacing:-0.016em;font-variant-numeric:tabular-nums}
th{font-size:13px;font-weight:600;color:var(--grey);text-align:left;padding:10px 14px 10px 0;border-bottom:1px solid var(--line)}
td{padding:13px 14px 13px 0;border-bottom:1px solid var(--hair);vertical-align:top}
tr:last-child td{border-bottom:0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px}
.card{background:var(--mist);border-radius:14px;padding:20px 22px}
.out{display:flex;flex-direction:column;gap:6px;color:var(--ink)}.out:hover{text-decoration:none;background:#ececf0}
.five{grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}.card p{margin:6px 0 0}
.big{font-size:40px;font-weight:600;letter-spacing:-0.01em;line-height:1.1;margin:6px 0}
.muted{color:var(--grey);font-size:14px;letter-spacing:-0.016em}
.fired{color:var(--red);font-weight:600}.ok{color:var(--green);font-weight:600}
.tag{display:inline-block;font-size:12px;font-weight:400;color:var(--grey);background:var(--mist);border-radius:980px;
padding:3px 10px;margin-left:10px;vertical-align:middle;letter-spacing:-0.01em}
.warn{background:#fff}
form{display:flex;flex-wrap:wrap;gap:12px;align-items:end}
label{font-size:13px;color:var(--grey);display:flex;flex-direction:column;gap:4px}
select,input{font:inherit;font-size:15px;padding:8px 12px;border:1px solid var(--line);border-radius:10px;background:#fff;color:var(--ink)}
button{font:inherit;font-size:15px;padding:9px 18px;border:0;border-radius:980px;background:var(--blue);color:#fff;cursor:pointer}
code{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;font-size:.86em;background:var(--mist);padding:1px 6px;border-radius:6px}
details summary{cursor:pointer;color:var(--link)}
.quote{margin:0 0 16px;padding:0 0 0 18px;border-left:3px solid var(--blue);font-size:22px;line-height:1.35}
.quote cite{display:block;font-size:13px;color:var(--grey);font-style:normal;margin-top:6px}
.saw{display:grid;grid-template-columns:1fr 1fr;gap:28px;background:var(--mist);border-radius:14px;padding:22px 24px;margin:22px 0 8px;font-size:15px}li.changed{color:var(--red)}.saw .passage{font-style:italic;margin:6px 0 0}@media (max-width:734px){.saw{grid-template-columns:1fr}}.voice{margin:0 0 12px;padding:0 0 0 14px;border-left:3px solid var(--line);font-size:15px}.working{margin-top:10px}.working>summary{padding:16px 0}
ul,ol{padding-left:20px;margin:6px 0}li{margin:5px 0}
footer{max-width:1024px;margin:0 auto;padding:0 22px 48px;color:var(--grey);font-size:12px;line-height:1.5}
@media (max-width:734px){.band{padding:56px 18px}.band h2{font-size:28px}.lede2{font-size:17px}.stat .n{font-size:36px}.hero{padding:44px 18px 26px}.hero h1{font-size:36px;line-height:1.1}.hero .lede{font-size:17px}
section{padding:24px 20px;border-radius:14px}h2{font-size:26px}.big{font-size:32px}}
"""


# The story's identity (navy, gold, serif headings) applied to the report. Loaded last, so it overrides CSS and
# REPORT_CSS. Navy for the header and each page's hero; warm paper for the reading surface, where long tables stay dark
# ink on cream for legibility. Status colours (red, green, amber) are kept so the signals still read.
SERIF = '"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif'
THEME_CSS = """
:root{--navy:#0b1a33;--navy2:#10244a;--paper:#faf7f0;--cream:#f3efe6;--gold:#d9b45b;--golddk:#8a6a1f;--mute:#b9b4a8;
--ink:#1b2335;--grey:#5d6170;--mist:#ece6d8;--line:#d6ccb6;--hair:#e6dfcf;--blue:#0b1a33;--link:#8a6a1f;--red:#b3261e;--green:#2f7a45}
body{background:var(--cream)}
:focus-visible{outline-color:var(--gold)}
h1,h2,.big,.big2,.stat .n,.verdict .vtag,.card .coname{font-family:SERIF;font-weight:400;letter-spacing:-.01em}
header{background:rgba(11,26,51,.94);border-bottom:1px solid rgba(217,180,91,.25)}
.brand,.brand:hover{color:var(--cream)}nav a{color:var(--cream)}nav a:hover{color:var(--gold)}
.more summary{color:var(--cream)}
.switch summary{background:transparent;border-color:rgba(243,239,230,.28);color:var(--cream)}
.switch summary:after{color:var(--mute)}
.switch .menu,.more .menu{background:var(--paper);border-color:var(--line)}.more .menu a{color:var(--ink)}
.hero{background:linear-gradient(180deg,var(--navy) 0%,var(--navy2) 100%);color:var(--cream)}
.hero h1{color:var(--cream)}.hero .lede,.hero .muted,.hero .tag2,.hero .src,.hero .src2,.hero .fact .muted{color:var(--mute)}
.hero a{color:var(--gold)}.hero .stat .n{color:var(--gold)}.hero .stat p,.hero .cohero .lede,.cohero .lede{color:var(--cream)}
.hero .ontable{background:rgba(243,239,230,.07);color:var(--cream)}
.hero .graphwrap{background:var(--paper);border-radius:14px;padding:14px}
.band{background:var(--paper)}.band.alt{background:var(--cream)}
section{background:var(--paper)}
.card,.chip,.verdict,.saw{background:var(--mist)}.band.alt .card,.band.alt .chip{background:var(--paper)}
.band .card.resp{background:var(--mist)}.band.alt .card.resp{background:var(--paper)}
.btn,button,.hero .btn,.band .btn{background:var(--gold);color:var(--navy);font-weight:600}.btn:hover{background:#e3c172}
.btn.ghost,.hero .btn.ghost{background:transparent;color:var(--gold);border:1px solid var(--gold)}.band .btn.ghost{color:var(--golddk);border-color:var(--golddk)}
.step,.eyebrow{color:var(--golddk)}.hero .eyebrow{color:var(--accent,var(--gold))}
.quote{border-left-color:var(--gold)}
select,input{background:var(--paper)}
code{background:var(--mist)}
.tag{background:var(--mist)}
""".replace("SERIF", SERIF)


NAV = {"vireon": [("/story", "Story"), ("/", "Overview"), ("/stress", "Stress test"), ("/c/vireon", "Board report"), ("/replay", "Replay"), ("/watch", "Watcher"),
                  ("/memo", "Memo"), ("/prereads", "Pre-reads"), ("/register", "Register rows"), ("/run", "Try a move")],
       "linden-quay": [("/c/linden-quay", "Board report")] + [(f"/c/linden-quay#{a}", t) for a, t in
                                                               report.SECTIONS if a != "method"],
       "": [("/companies", "All companies"), ("/", "Vireon overview"), ("/c/linden-quay", "Linden Quay report")]}


def switcher(current: str) -> str:
    """The company switcher: every company in the registry, with its board report and, if it has one, its live rehearsal."""
    cur = registry.get(current)
    label = (f"{registry.logo(cur.slug, 22)}<span>{esc(cur.name)}</span>" if cur else
             f"{registry.logo('rehearse', 22)}<span>All companies</span>")
    items = ""
    for c in registry.COMPANIES.values():
        live = ("<a href='/'>Live rehearsal</a>" if c.live_rehearsal else "<span class='muted'>Live rehearsal: not yet</span>")
        items += (f"<div class='item{' cur' if c.slug == current else ''}'>{registry.logo(c.slug, 30)}<span>"
                  f"<a class='name' href='{c.report_url}'><b>{esc(c.name)}</b></a><small>{esc(c.tagline)}</small>"
                  f"<small class='links'><a href='{c.report_url}'>Board report</a> · {live}</small></span></div>")
    return (f"<details class='switch'><summary aria-label='Switch company'>{label}</summary><div class='menu'>{items}"
            f"<a class='all' href='/companies'>Compare the companies side by side</a></div></details>")


def page(title: str, body: str, hero: str = "", company: str = "vireon") -> bytes:
    items = NAV.get(company, NAV["vireon"])
    main, more = items[:5], items[5:]  # five links fit a laptop header; the rest go under "More" (no sideways scroll)
    links = "".join(f'<a href="{h}">{esc(t)}</a>' for h, t in main)
    if more:
        links += ("<details class='more'><summary>More</summary><div class='menu'>"
                  + "".join(f'<a href="{h}">{esc(t)}</a>' for h, t in more) + "</div></details>")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>{registry.head_meta(title)}<style>{CSS}{report.REPORT_CSS}{THEME_CSS}</style></head><body>
<header><div class="bar"><a class="brand" href="/companies">{registry.logo('rehearse', 24)}Rehearse</a>{switcher(company)}
<span class="spacer"></span><nav aria-label="Pages">{links}</nav></div></header>
{hero}{f"<main>{body}</main>" if body else ""}
<footer>Rehearse is a prototype built for the Atenos challenge at the Aaltoes Prompt Strategy Hackathon 2026. Vireon and
Linden Quay are fictional companies: Vireon's data is the challenge's mock data, and Linden Quay was written by an outside
reviewer for a blind test. Code computes every number; AI plays the actors.</footer>
</body></html>""".encode("utf-8")


def company_page(slug: str) -> bytes | None:
    c = registry.get(slug)
    if c is None:
        return None
    extra = ""
    if c.live_rehearsal:  # Vireon: what its case engine finds beyond the register, from all 31 files
        iss = build_issues(W)
        top = [i for i in iss if i.severity == "high"][:6]
        extra = (f"<div class='card' style='margin-top:16px'><div class='muted'>Beyond the register</div><p>Vireon's case "
                 f"engine reads all 31 case files, not just the seven register files, and finds {len(iss)} problems. "
                 f"The ones the register can't show:</p><ul>" + "".join(f"<li>{esc(i.title)}</li>" for i in top)
                 + f"</ul><p class='muted'>All {len(iss)} with their evidence are under “The full working” on the "
                 f"<a href='/#risks'>overview</a>.</p></div>")
    notes = {}
    if c.live_rehearsal:  # Vireon: the register is stale where the raw data has moved on; say so above the table
        from world import check_instruments
        stale = [i for i in check_instruments(W) if i.stale]
        if stale:
            notes["decisions"] = ("<div class='card' style='margin:0 0 18px'><b>This table shows the register as written, and "
                                  "parts of it are stale.</b> " + " ".join(
                f"{esc(i.instrument_id)}: the register says {i.recorded_value:g} ({esc(i.recorded_outcome)}) on "
                f"{esc(i.recorded_at)}; the raw data shows {i.latest_value:g} ({esc(i.latest_outcome)}) on {esc(i.latest_at)}."
                for i in stale) + " The case engine re-reads every instrument from the raw files; the watcher flags it.</div>")
    hero, body = report.render(slug, extra, notes)
    return page(f"{c.name}: board report", "", hero + body, slug)


def stress_page(q: dict) -> bytes:
    """Stress-test the decision (stress.py): the recommendation, what it rests on, what breaks it, the cheapest response
    with an owner and a deadline, and whether it survives the judge's own assumptions and the other AI model."""
    import leadership as L
    import priors as PR
    import stress as S
    d = S.load()
    sim = d["sim"]["plans"]
    rec, alt = d["rec"], d["alt"]
    r, a = sim[rec], sim[alt]
    pct = lambda x: f"{x:.0%}"
    head = ("<tr><th>Plan</th><th>If nobody reacts</th><th>Expected, with reactions</th><th>Best of the four in</th>"
            "<th>Falls 25% short in</th><th>If a tariff deal comes</th><th>If it doesn't</th></tr>")

    def table_rows(plans, order):
        return "".join(f"<tr><td><b>{esc(plans[k]['label'])}</b></td><td>{eur(plans[k]['v0'])}</td>"
                       f"<td><b>{eur(plans[k]['ev'])}</b></td><td>{pct(plans[k]['best_share'])}</td>"
                       f"<td>{pct(plans[k]['short_share'])}</td><td>{eur(plans[k]['ev_deal'])}</td>"
                       f"<td>{eur(plans[k]['ev_no_deal'])}</td></tr>" for k in order)

    def sets(xs):
        return "".join(f"<li>{' + '.join(esc(l) for l in x['labels'])} <span class='muted'>(both happen in "
                       f"{x['p']:.1%} of worlds; -{eur(x['drop'])})</span></li>" for x in xs)

    def card(what, owner, when, cost, watch):
        return (f"<div class='card resp'><div class='muted'>Pre-agreed response</div><p><b>{what}</b></p><table class='kv'>"
                f"<tr><td>Owner</td><td>{owner}</td></tr><tr><td>Decide by</td><td>{when}</td></tr>"
                f"<tr><td>What it costs</td><td>{cost}</td></tr><tr><td>Watch</td><td>{watch}</td></tr></table></div>")

    pts = L.decision_points(W)
    tariff_pt = next((p for p in pts if "tariff response" in p.get("decide", "")), {})
    realign_pt = next((p for p in pts if "incentive plan" in p.get("decide", "")), {})
    price = d["price"]["plans"]
    hold, full, tgt = price["us:hold"], price["us:surcharge"], price["us:targeted"]
    res = d["resist"]
    price_rows = "".join(f"<tr><td>{esc(price[k]['label'])}</td><td>{eur(price[k]['v0'])}</td>"
                         f"<td><b>{eur(price[k]['ev'])}</b></td><td>{pct(price[k]['short_share'])}</td></tr>"
                         for k in d["price"]["ranked"])
    # step 4: the judge's own assumptions
    ch = S.challenge(q)
    A0 = Assumptions()
    defaults = {"us_gain_multiplier_no_tariff": A0["us_gain_multiplier_no_tariff"], "tariff_deal_p": 27,
                "share_gain_pp_per_m_sea": A0["share_gain_pp_per_m_sea"],
                "share_gain_pp_per_m_us": A0["share_gain_pp_per_m_us"],
                "sea_effort_misaligned": A0["sea_effort_misaligned"]}
    val = lambda k: esc((q.get(k) or [""])[0] or f"{defaults[k]:g}")
    inputs = "".join(f"<label>{esc(lbl)} <span class='muted'>ours: {defaults[k]:g}</span><input name='{k}' size='6' "
                     f"value='{val(k)}'></label>" for k, (lbl, lo, hi) in S.CHALLENGE.items())
    ceo = (q.get("ceo") or [""])[0]
    form = (f"<form method='get' action='/stress#challenge'>{inputs}<label>The AI CEO's behaviour<select name='ceo'>"
            f"<option value='full' {'selected' if ceo != 'haiku' else ''}>Commits the full budget</option>"
            f"<option value='haiku' {'selected' if ceo == 'haiku' else ''}>Holds €1M back for the US (as Haiku did)</option>"
            f"</select></label><button>Test it</button></form>")
    result = ""
    if ch:
        v = ch["verdict"]
        cls = {"survives": "ok", "flips": "fired", "too close to call": "warnc"}[v["verdict"]]
        cs = ch["sim"]["plans"]
        what = {"survives": f"{esc(cs[v['plan']]['label'])} is still worth most.",
                "flips": f"{esc(cs[v['plan']]['label'])} is now worth most.",
                "too close to call": (f"{esc(cs[v['plan']]['label'])} and {esc(cs[v['runner_up']]['label'])} are within "
                                      f"{eur(ch['sim']['gap'])}, so the choice rests on judgement, not the model.")}[v["verdict"]]
        result = (f"<div class='verdict {cls}'><div class='vtag'>{esc(v['verdict'])}</div><p>{what}</p></div>"
                  f"<div class='chartwrap'><table>{head}{table_rows(cs, ch['sim']['ranked'])}</table></div>"
                  f"<p class='note'>{ch['sim']['n']:,} sampled worlds, the same draws for every plan. "
                  f"<a href='/stress#challenge'>Back to our assumptions</a>.</p>")
    tips = [("Odds of a tariff deal", "survives even at 0%" if d["tip_deal"] is None else f"flips below {d['tip_deal']:.0%}",
             "ours: 27%, from the prediction market (data)"),
            ("US selling once tariffs end",
             f"flips only below {d['tip_mult']:.2f}×" if d["tip_mult"] is not None else "survives from 0.5× to 4×",
             f"ours: {d['multiplier']:g}× (an assumption)"),
            ("SEA share points per €1M", f"flips above {d['tip_sea']:.2f}" if d["tip_sea"] is not None else "survives",
             f"ours: {d['share_sea']:g} (invented; ratio checked below)"),
            ("US share points per €1M", f"flips below {d['tip_us']:.3f}" if d["tip_us"] is not None else "survives",
             f"ours: {d['share_us']:g} (invented; ratio checked below)")]
    tip_cards = "".join(f"<div class='card'><div class='muted'>{esc(k)}</div><div class='big2'>{esc(v)}</div>"
                        f"<div class='muted'>{esc(src)}</div></div>" for k, v, src in tips)
    mrows = "".join(f"<tr><td><b>{esc(m['claim'])}</b>"
                    + (f"<div class='muted'>{esc(m['why'])}</div>" if m.get("why") else "")
                    + f"</td><td>{esc(m['qwen'])}</td><td>{esc(m['haiku'])}</td>"
                    f"<td class='{'ok' if m['holds'] == 'both' else 'warnc'}'>"
                    f"{esc('Both models' if m['holds'] == 'both' else m['holds'])}</td></tr>" for m in S.models())
    hres, hshort = PR.HAIKU_CEO_RESERVE["sea_aligned:hold"], PR.LIVE_BROKEN_HAIKU["sea_aligned:hold"]
    lead0 = a["v0"] - r["v0"]
    sea_off = d["tip_sea"] / d["share_sea"] - 1 if d["tip_sea"] else float("nan")
    us_off = 1 - d["tip_us"] / d["share_us"] if d["tip_us"] else float("nan")
    anc = S.share_anchor(d)
    hero = f"""<div class="hero"><h1>Stress-test the decision.</h1>
<p class="lede">One decision, four steps: what we recommend and why, what breaks it, the cheapest response that protects
it, and whether it survives your objections. Each step is computed by the model; the page reads it out.</p>
<p class="lede small">{d['sim']['n']:,} sampled worlds per plan, with every reaction at the odds measured in live AI runs where
we have them. Every plan meets the same draws, so the differences between plans aren't sampling noise.</p></div>
<div class="band"><div class="inner"><div class="step">Step 1 · The recommendation</div>
<h2>Put the €6M in the US and hold US prices.</h2>
<p class="lede2">Before anyone reacts, SEA with the pay plan realigned is worth {eur(lead0)} more ({eur(a['v0'])} against
{eur(r['v0'])}). Once customers, rivals, the distributor and the sales team react at their measured odds, the US plan is the
best of the four in {pct(r['best_share'])} of worlds and falls 25% short in only {pct(r['short_share'])}.</p>
<div class="chartwrap"><table>{head}{table_rows(sim, d['sim']['ranked'])}</table></div>
<p class="note">It doesn't rest on a tariff deal: without one, the US plan is still worth {eur(r['ev_no_deal'])} against
{eur(a['ev_no_deal'])}. A deal widens the gap.</p>
<p class="note"><b>Where these numbers come from.</b> {esc(EV.STRUCTURAL)}. {esc(EV.WHY_THEY_DIFFER)} {esc(EV.NOT_A_FORECAST)}
Step 4 shows what flips it.</p></div></div>
<div class="band alt"><div class="inner"><div class="step">Step 2 · Grant the friendly assumption</div>
<h2>Every way the US plan breaks runs through Harbor Ridge.</h2>
<p class="lede2">The smallest sets of reactions that make the US plan fall 25% short:</p><ul class="sets">{sets(d['sets'])}</ul>
<p class="lede2" style="margin-top:18px">All {d['via_partner']} of {d['n_sets']} involve the distributor. Grant that Harbor Ridge
cooperates, and no combination of up to three reactions breaks the plan. Its robustness is borrowed from one partner, so the
question becomes what keeps Harbor Ridge on side.</p></div></div>
<div class="band"><div class="inner"><div class="step">Step 3 · The cheapest response that protects it</div>
<h2>Keeping Harbor Ridge on side means holding US prices, and that has a price.</h2>
<p class="lede2">In the live Qwen runs, Harbor Ridge resisted in {pct(res['us_budget:no_surcharge'])} of worlds when Vireon put the
budget in the US and held prices, and in {pct(res['us_budget:surcharge'])} when it surcharged. Holding gives up
{eur(full['v0'] - hold['v0'])} of surcharge revenue if nobody reacts ({eur(tgt['v0'] - hold['v0'])} against the targeted
surcharge). Across the sampled worlds it is worth {eur(hold['ev'] - full['ev'])} more than a full surcharge, and falls short in
{pct(hold['short_share'])} of worlds instead of {pct(full['short_share'])}.</p>
<div class="grid2"><div class="chartwrap"><table><tr><th>Tariff response, €6M in the US</th><th>If nobody reacts</th>
<th>Expected</th><th>Falls short in</th></tr>{price_rows}</table></div>
{card("Hold US list prices through the tariff, and tell Harbor Ridge before the first order ships.",
      esc(tariff_pt.get('owner', 'Jonas Lehto + Mikko Saar')),
      f"{esc(tariff_pt.get('date', '2026-11-30'))}, when the first order ships to a customer that asked for price protection",
      f"Up to {eur(full['v0'] - hold['v0'])} of surcharge revenue, if nobody reacts",
      "Harbor Ridge's stance and any rival line it signs; Tallgrass list prices")}</div></div></div>
<div class="band alt"><div class="inner"><div class="step">Step 3, continued · The interaction nobody planned for</div>
<h2>If you still choose Southeast Asia, the cautious hedge is what breaks it.</h2>
<p class="lede2">Holding €{d['reserve_m']:g}M back for the US in case tariffs end looks prudent. In the model it costs
{eur(d['hedge_cost_no_deal'])} if tariffs stay and the money sits idle, and it lets two common reactions break the realigned
SEA plan instead of three:</p>
<ul class="sets">{sets(d['trap_with'])}</ul>
<p class="lede2" style="margin-top:18px">Neither reaction breaks it alone. We didn't write this scenario: the AI CEO chose this
hedge in {hres[0]} of {hres[1]} live Haiku worlds, and the realigned plan then fell short in {hshort[0]} of {hshort[1]}. That's
why realigning didn't help on Haiku.</p>
<h3 style="margin:26px 0 8px">The fair challenge: what if waiting has value?</h3>
<p class="lede2">Holding money back buys information. The model already spends the reserve in the US if a tariff deal lands.
Below, the unused €1M also goes to Southeast Asia late when no deal comes, at a fraction of a full year's effect, across
different odds of a deal. The hedge can pay on average, but in every row it makes the plan fall short
{min(h['short_with'] / max(h['short_without'], 1e-9) for h in d['hedge_variants']):.0f} to
{max(h['short_with'] / max(h['short_without'], 1e-9) for h in d['hedge_variants']):.0f} times as often. It trades robustness
for upside.</p>
<div class="chartwrap"><table><tr><th>Unused €1M reaches SEA late, at</th><th>Odds of a tariff deal</th><th>Change in expected value</th>
<th>Falls 25% short, with the hedge</th><th>Without it</th></tr>{''.join(
    f"<tr><td>{'never' if h['late_release'] == 0 else format(h['late_release'], '.0%') + ' of a full year'}</td><td>{h['deal_p']:.0%}</td>"
    f"<td><b>{'+' if h['ev_change'] >= 0 else '-'}{eur(abs(h['ev_change']))}</b></td><td>{h['short_with']:.0%}</td>"
    f"<td>{h['short_without']:.0%}</td></tr>" for h in d['hedge_variants'])}</table></div>
{card("Commit the full €6M to Southeast Asia and realign the 2027 pay plan before it is signed. If you hold €1M back anyway, "
      "pre-agree the date it goes to Southeast Asia if no deal has come.",
      esc(realign_pt.get('owner', 'Elina Kallio + the sales director')),
      "December 2026, before the pay plan is signed (the day isn't in the data)",
      f"Realigning has no cost in the data. It pays as long as it costs less than {eur(d['realign_worth'])}, its expected "
      f"gain over the drafted plan. Committing the reserve gives up the US upside if a deal lands, and buys robustness.",
      "SEA hiring against plan; the regional rival's prices and its service centre")}</div></div>
<div class="band" id="challenge"><div class="inner"><div class="step">Step 4 · Your turn</div>
<h2>Dispute the weakest assumption.</h2>
<p class="lede2">How far each assumption would have to move for the recommendation to flip. The two share-gain rates are the
weakest numbers in the model, because we invented them. The recommendation flips if the US rate is
{us_off:.0%} lower than ours or the SEA rate {sea_off:.0%} higher.</p>
<div class="grid">{tip_cards}</div>
<div class="card" style="margin-top:22px"><div class="muted">Checked against Vireon's own deal record</div>
<p><b>Only the ratio of the two rates decides, and the data pins it down.</b> Over the 12 months to {anc['months'][1]}, a closed US
opportunity (won or lost) brought in {eur(anc['us_rev_per_opp'])} and a Southeast Asian one {eur(anc['sea_rev_per_opp'])}
({anc['n_us']} and {anc['n_sea']} opportunities, deals_closed_monthly.csv). So the recommendation flips only if creating a US
opportunity costs more than {anc['cost_to_flip']:.1f}× what an Asian one costs. Our invented rates already assume
{anc['cost_assumed']:.1f}×.</p></div>
<p class="lede2" style="margin-top:28px">Change any of them, or switch the AI CEO's behaviour, and the same worlds are re-run.</p>
{form}{result}</div></div>
<div class="band alt"><div class="inner"><div class="step">What if your AI is wrong?</div>
<h2>Which conclusions hold on both AI models.</h2>
<p class="lede2">We ran the rehearsal on two model families: Qwen (800 worlds on CSC's Roihu supercomputer) and Claude Haiku
(150 worlds on the current engine). A conclusion worth acting on should hold on both.</p>
<div class="chartwrap"><table><tr><th>Conclusion</th><th>Qwen</th><th>Haiku</th><th>Holds on</th></tr>{mrows}</table></div>
<p class="note">So: prefer the US and hold prices. If you choose SEA, realign the pay plan and commit the full budget. Whether
realigning alone rescues SEA depends on which model plays the CEO.</p></div></div>"""
    return page("Stress-test the decision", "", hero)


API = {"/api": "this index", "/api/headline": "the four key numbers on / with their sources",
       "/api/stress": "the stress test: recommendation, breaking sets, responses, tipping points, both-model table",
       "/api/stress/challenge": "same query parameters as /stress (e.g. ?share_gain_pp_per_m_sea=0.3): verdict and table",
       "/api/companies": "every company: profile, logo SVG, facts, how it makes money",
       "/api/company/<slug>": "the board report as data (vireon, linden-quay)",
       "/api/memo": "the decision memo as Markdown", "/api/decision-points": "dated decisions, owners and triggers",
       "/api/models": "which conclusions hold on both AI models",
       "/api/branches": "the game's round-2 choice: per move, every response and where it ends (pre-recorded live AI)",
       "/api/branches/<move>": "one move in full, e.g. /api/branches/sea:hold: rounds 1-2, then round 3 for each choice"}


def _branches(move: str | None = None):
    import branches as BR
    folder = BR.OUT
    def load(m):
        p = os.path.join(folder, m.replace(":", "_") + ".json")
        if not os.path.exists(p):
            return None
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    if move is not None:
        return load(move) if move in BR.MOVES else None
    out = []
    for m in BR.MOVES:
        d = load(m)
        if d:
            out.append({"move": m, "budget": d["budget"], "tariff": d["tariff"], "model": d["model"],
                        "value_if_nobody_reacts": d["value_if_nobody_reacts"], "floor": d["floor"],
                        "after_round2": d["round2"]["value"], "ai_ceo_round2_choice": d["ai_ceo_round2_choice"],
                        "choices": [{"choice": b["choice"], "final_value": b["final_value"], "falls_short": b["falls_short"],
                                     "ai_ceo_choice": b["ai_ceo_choice"]} for b in d["branches"]]})
    return {"world": "tariffs stay (pay plan announced and a third Brno fitter leaves in round 2)", "moves": out}


def headline() -> dict:
    import breakplan as bp
    import priors as PR
    from world import assumption_conflicts
    A0 = Assumptions()
    ev = {e.eid: e for e in bp.build_events(W, A0)}
    base = bp.value_with(W, "sea", "hold", A0, ())
    drop = base - bp.value_with(W, "sea", "hold", A0, (ev["sales:sea_effort_cut"],))
    eff = PR.COUNTS[("sales:sea_effort_cut", "misaligned")]
    conf = assumption_conflicts(W)
    return {
        "proposal_breaks_on_one_reaction": {"drop_eur": drop, "base_eur": base, "reaction": ev["sales:sea_effort_cut"].label,
                                            "effort_range": bp.effort_range(W),
                                            "source": "structural search over every combination of reactions"},
        "sales_director_cuts_sea_effort": {"qwen": {"hits": eff[0], "worlds": eff[1]},
                                           "qwen_realigned": dict(zip(("hits", "worlds"), PR.COUNTS[("sales:sea_effort_cut", "aligned")])),
                                           "haiku": dict(zip(("hits", "worlds"), PR.HAIKU_EFFORT_CUT["misaligned"])),
                                           "haiku_realigned": dict(zip(("hits", "worlds"), PR.HAIKU_EFFORT_CUT["aligned"]))},
        "falls_25pct_short_live": {"qwen_pct": {k: v[0] for k, v in PR.LIVE_BROKEN.items()},
                                   "qwen_ci_pct": {k: [v[1], v[2]] for k, v in PR.LIVE_BROKEN.items()},
                                   "haiku": {k: {"short": v[0], "worlds": v[1]} for k, v in PR.LIVE_BROKEN_HAIKU.items()}},
        "register_bets_both_ways": conf[0] if conf else None,
        "checks": "py -3 rehearsal/test_world.py",
    }


def api(path: str, q: dict):
    import leadership as L
    import memo
    import stress as S
    if path == "/api":
        return API
    if path == "/api/headline":
        return headline()
    if path == "/api/stress":
        return {**S.load(), "models": S.models(), "share_anchor": S.share_anchor()}
    if path == "/api/stress/challenge":
        ch = S.challenge(q)
        if ch is None:
            return {"error": "pass at least one of " + ", ".join(list(S.CHALLENGE) + ["ceo=haiku"])}
        return ch
    if path == "/api/companies":
        return [report.company_json(c) for c in registry.COMPANIES.values()]
    if path.startswith("/api/company/"):
        slug = path[len("/api/company/"):].strip("/")
        return report.as_json(slug) if registry.get(slug) else None
    if path == "/api/memo":
        return {"markdown": memo.build(W)}
    if path == "/api/decision-points":
        return L.decision_points(W)
    if path == "/api/models":
        return S.models()
    if path == "/api/branches":
        return _branches()
    if path.startswith("/api/branches/"):
        return _branches(path[len("/api/branches/"):].strip("/"))
    return None


def companies_page() -> bytes:
    hero, body = report.companies_body()
    return page("Rehearse: companies", "", hero + body, "")


def esc(x) -> str:
    return html.escape(str(x))


# ---------------------------------------------------------------- step 6: the options compared, and how to strengthen each
OPTIONS = [("sea", "hold", "Proposal as drafted: €6M SEA + hold US prices"),
           ("sea_aligned", "hold", "€6M SEA, pay plan realigned + hold US prices"),
           ("sea_aligned", "targeted", "€6M SEA, pay plan realigned + targeted surcharge (honour the 4 protection requests)"),
           ("split", "targeted", "€3M SEA / €3M US + targeted surcharge"),
           ("sea_aligned", "us_assembly", "€6M SEA, pay plan realigned + bring US final assembly forward"),
           ("us", "hold", "€6M US + hold US prices"),
           ("us", "us_assembly", "€6M US + bring US final assembly forward"),
           ("us", "targeted", "€6M US + targeted surcharge")]
_OPT: dict = {}
# /run: allowed range for each number a visitor can change
RUN_LIMITS = {"share_gain_pp_per_m_sea": (0.0, 1.0), "share_gain_pp_per_m_us": (0.0, 1.0),
              "us_gain_multiplier_no_tariff": (0.0, 5.0), "christmas_capacity_factor": (0.0, 1.0),
              "horizon_years": (0.0, 10.0), "us_relationship_loss_per_lost_account": (0.0, 1.0)}


def options_matrix() -> list[dict]:
    """Distance to failure (breakplan.py) for the headline options. Read from demo/precomputed.json (a test keeps it in
    step with the model), so a cold start doesn't spend ~6 s; computed only if the file is missing."""
    if "rows" not in _OPT:
        import precompute
        pre = precompute.load()
        if pre and [r["label"] for r in pre["options"]] == [lab for *_, lab in OPTIONS]:
            _OPT["rows"] = pre["options"]
            return _OPT["rows"]
        import breakplan as bp
        A = Assumptions()
        ev = bp.build_events(W, A)
        _OPT["rows"] = [dict(label=lab, **bp.analyse_plan(W, A, ev, s, t, 0.25, 4, 3)) for s, t, lab in OPTIONS]
    return _OPT["rows"]


def _live(plan: str) -> str:
    """Share of worlds broken in the live engine (Abdo's 800 recorded worlds, regulator neutralised), or a dash."""
    import priors as PR
    v = PR.LIVE_BROKEN.get(plan)
    return f"{v[0]}% <span class='muted'>(range {v[1]}-{v[2]}%)</span>" if v else "<span class='muted'>not run</span>"


def options_section() -> str:
    rows = ""
    for r in options_matrix():
        d = r["distance_to_failure"]
        top = r["top_sets"][0] if r["top_sets"] else None
        weak = (" + ".join(top["labels"]) + f" (−{eur(top['drop'])})") if top else "nothing breaks it within 4 events"
        if top and top["hedges"]:
            h = top["hedges"][0]
            fix = f"{h['response']} (prevents {eur(h['loss_prevented'])})"
        else:
            fix = "no pre-agreeable lever: a decision point" if top else "-"
        note = "".join(f"<div class='muted'>Earns +{eur(b['gain_if_nothing_happens'])} more if nothing goes wrong: "
                       f"{esc(b['change'])}. Compare its robustness row.</div>" for b in r["dominated_by"])
        rows += (f"<tr><td><b>{esc(r['label'])}</b>{note}</td><td>{eur(r['expected_value'])}</td>"
                 f"<td class='{'fired' if (d or 99) <= 1 else 'ok' if (d or 99) >= 3 else ''}'>{d if d is not None else '> 4'}</td>"
                 f"<td>{_live(r['plan'])}</td><td class='muted'>{r['share_of_sampled_worlds_broken']:.0%}</td>"
                 f"<td>{esc(weak)}</td><td>{esc(fix)}</td></tr>")
    from econ import State, us_assembly_pnl
    u = us_assembly_pnl(W, State(spearhead="sea_aligned", tariff="us_assembly"), Assumptions())
    A0 = Assumptions()
    now, fit = W.brno_capacity()["latest_actual"], W.brno_capacity()["latest_actual"] - A0["fitter_loss_hours"]
    lh, lu = u["late"][("hold", fit)], u["late"][("us_assembly", fit)]
    us_note = (f"<p class='muted'>US final assembly (the case's third option): a partner cell could open in about "
               f"{A0['us_assembly_ramp_weeks']:g} weeks and take {len(u['moved'])} of the 11 open orders (the scheduled ones "
               f"shipping from {u['first_moved_ship']:%d %b}). Per moved order it saves {eur(u['duty_saved_per_order'])} of duty "
               f"but costs {eur(u['extra_cost_per_order'])} more to assemble in the US, so on duty alone it loses money. It pays "
               f"only if US value added reaches {u['va_needed']:.0%} of customs value (assumed {A0['us_value_add_share']:.0%}) "
               f"or the US premium falls to {eur(u['max_premium_eur_per_h'])}/h (assumed {eur(A0['us_hour_premium_eur'])}/h). "
               f"What it buys is Brno capacity: if a third fitter leaves ({fit:g} h/week), {lu[0]} orders ship late instead of "
               f"{lh[0]} (worst +{lh[1]} days), plus a US footprint ahead of any US local-content rule. So it works as a "
               f"pre-agreed contingency for Brno, not as the base plan. The value column charges the full "
               f"{eur(u['setup'])} set-up against these {len(u['moved'])} orders and gives no credit for later shipments "
               f"or for Brno hours freed for Europe, so it understates the cell. Order-level approach from Abdo's "
               f"us_assembly.py; all costs are labelled assumptions.</p>")
    return f"""<section id="plans"><h2>Step 6: the options compared, and how to strengthen each</h2>
<p class="muted">A plan <b>falls short</b> when it ends up worth 25% less than it looked on paper. <b>Things that must go wrong</b> = the fewest actor
reactions or surprises that break it (robustness, not probability). <b>Falls short in live runs</b> comes from 800 recorded live
rehearsals, where customers react to each other and the AI CEO responds mid-course.<sup>1</sup> <b>Falls short in the quick
check</b> has no mid-course response, so its percentage is only a guide to which combinations break a plan and which response
counters them. <b>Value</b> assumes nobody reacts, which is why realigning the pay plan doesn't change it: realigning changes
what happens when they do (see the other columns). Values come from the offline model and labelled
assumptions, and they add one-off money (margin on the open US orders, overtime, US cell set-up), three years of lost
service margin and one year (2027) of spearhead margin, so they are not discounted cash flows. Gaps of a few percent
between options are within the noise of the share-gain assumptions; read the ranking, not the euros.</p>
<p class="muted">How much the distance depends on the definitions: the proposal as drafted breaks on the sales director's
effort cut alone at a 15%, 25% or 35% break line, as long as effort falls to 50% or less (the live AI sales directors
went to 30-35%); at 70% it takes two events. The realigned plan's distance is 1, 3 and more than 4 events at those three
lines, so its "3" holds only at the 25% line. Splitting one event into smaller ones would raise the count, so compare
plans on the same event list rather than reading the count as an absolute.</p>
<table><tr><th>Option</th><th>Value if nobody reacts</th><th>Things that must go wrong</th><th>Falls 25% short in live runs</th>
<th>Falls 25% short in the quick check</th>
<th>Weakest point</th><th>Strengthen with (pre-agree)</th></tr>{rows}</table>{us_note}{_strengthened()}
<p class="muted"><sup>1</sup> Qwen3.8-27B on CSC's Roihu supercomputer (Abdo), replayed with the SEA regulator switched off.</p></section>"""


def _strengthened() -> str:
    """Step 6, 'how to strengthen each': every combination of responses that can be agreed in advance, tried on the same
    sampled worlds (breakplan.harden, ported from Abdo; precomputed)."""
    import precompute
    pre = precompute.load()
    if not pre or not pre.get("strengthened"):
        return ""
    lever = {"realign": "realign the pay plan", "us_reserve": "hold €1M as a US option", "overtime": "pre-approve Brno overtime"}
    label = {s_ + ":" + t_: lab for s_, t_, lab in OPTIONS}
    rows = ""
    for h in sorted(pre["strengthened"], key=lambda h: h["strengthened"]["broken"]):
        a, b = h["as_drafted"], h["strengthened"]
        names = " + ".join(lever.get(x, x) for x in b["levers"]) or "nothing improves it"
        rows += (f"<tr><td>{esc(label.get(h['plan'], h['plan']))}</td><td>{a['broken']:.0%}</td><td>{esc(names)}</td>"
                 f"<td><b>{b['broken']:.0%}</b></td></tr>")
    return (f"<h3>The strongest version of each plan</h3><p class='muted'>Every combination of responses that can be agreed "
            f"in advance, tried on the same sampled worlds (quick check). Realigning the pay plan is the only response in the "
            f"strongest version of any plan; holding €1M as a US option makes the realigned SEA plans more fragile, and "
            f"overtime never helps. Method ported from Abdo's breakplan --harden.</p>"
            f"<table><tr><th>Plan</th><th>Falls short as drafted</th><th>Strengthened with</th><th>Falls short then</th></tr>{rows}</table>")


def outputs_section() -> str:
    """The brief's five outputs, in its own words, each linked to where the page delivers it."""
    items = [("Plans", "#plans", "Six options side by side, with how many things must go wrong before each one breaks."),
             ("Contingencies", "#brief", "What to agree in advance for each way a plan breaks, and who owns it."),
             ("Decision points", "#decision-points", "Who decides what, by which date, and the triggers that reopen a decision."),
             ("Risks", "#risks", "20 problems computed from the data, and the failure chains the rehearsal produced."),
             ("Signals to watch", "/watch", "Instruments re-read from the data every 6 hours, matched to the rehearsed branches.")]
    tiles = "".join(f"<a class='card out' href='{h}'><b>{esc(t)}</b><span class='muted'>{esc(d)}</span></a>"
                    for t, h, d in items)
    return f"""<section id="outputs"><h2>What the brief asks for, and where to find it</h2>
<div class="grid five">{tiles}</div></section>"""


def use_section() -> str:
    """The brief's open question: how would a leadership team use this?"""
    return """<section id="use"><h2>How a leadership team uses it</h2><div class="grid">
<div class="card"><b>Before the meeting</b><p class="muted">Each executive reads a one-page <a href="/prereads">pre-read</a>:
what they own, which of their tripwires are firing, and the one question only they can answer.</p></div>
<div class="card"><b>In the meeting</b><p class="muted">The team plays the move, sees which plans break and how easily, and
agrees the responses for the two or three dangerous branches while things are calm.</p></div>
<div class="card"><b>After the meeting</b><p class="muted">The agreed signposts become <a href="/register">rows in the decision
register</a>. The <a href="/watch">watcher</a> says which rehearsed branch reality is on and surfaces the response agreed in advance.</p></div>
</div></section>"""


def war_room() -> str:
    opts = options_matrix()
    import priors as PR
    live = lambda r: PR.LIVE_BROKEN.get(r["plan"], (999,))[0]
    ranked = sorted([r for r in opts if r["plan"] in PR.LIVE_BROKEN], key=lambda r: (live(r), -(r["distance_to_failure"] or 99)))
    drafted = opts[0]
    sea_fix = next(r for r in opts if r["plan"] == "sea_aligned:hold")
    wr = watcher.check(W)
    fired = [r for r in wr["instruments"] if r["fired"]]
    blind = [b for b in wr["branches"] if b["status"] == "blind spot"]

    chains = "".join(f"<li>{esc(' + '.join(m['labels']))} <b>(−{eur(m['drop'])})</b></li>" for m in drafted["top_sets"][:3])
    trip = "".join(f"<li><b>{esc(r['instrument_id'])}</b>: {r['now']['value']:g} ({esc(r['now']['outcome'])})"
                   + (" <span class='fired'>register not updated</span>" if r["unrecorded_change"] else "") + "</li>" for r in fired)
    trip += "".join(f"<li><span class='fired'>blind spot</span>: {esc(b['name'])} (no instrument)</li>" for b in blind)
    return f"""<section id="brief"><h2>War-room brief</h2><div class="grid">
<div class="card"><div class="muted">Most robust in the live runs</div>
<ol>{"".join(f"<li><b>{esc(r['label'])}</b>: falls 25% short in {_live(r['plan'])}</li>" for r in ranked[:2])}</ol>
<div class="muted">The proposal as drafted: {_live(drafted['plan'])}. Holding prices beats any surcharge in every budget split.</div>
<div style="margin-top:8px"><b>If the team chooses Southeast Asia:</b> realign the 2027 pay plan before it's signed in
December. It is the response that matters ({_live(drafted['plan'])} → {_live(sea_fix['plan'])}), at no modelled cost.</div></div>
<div class="card"><div class="muted">Top 3 ways the proposal as drafted breaks</div><ol>{chains}</ol></div>
<div class="card"><div class="muted">Tripwires firing today ({esc(wr['as_of'])})</div><ul>{trip}</ul>
<div class="muted"><a href="/watch">Which rehearsed branch are we on?</a></div></div></div>
<p class="muted">Robustness from the offline model with labelled assumptions; not a forecast. The AI actors' behaviour behind it:
<a href="/replay">replay a live run</a>.</p></section>"""


# ---------------------------------------------------------------- the brief's outputs for a 5-8 person team
def leadership_section() -> str:
    import leadership as L
    dps = L.decision_points(W)
    rows = "".join(
        f"<tr><td><b>{esc(d.get('date_label') or d['date'] or d['when'])}</b></td><td>{esc(d['decide'])}</td>"
        f"<td>{esc(d['owner'])}</td><td class='muted'>{esc(d['why'])}</td></tr>" for d in dps)
    opp = "".join(f"<li><b>{esc(o['title'])}.</b> <span class='muted'>{esc(o['evidence'])}</span></li>"
                  for o in L.opportunities(W))
    return f"""<section id="decision-points"><h2>Decision points</h2>
<p class="muted">The timeline above and the <a href="/memo">decision memo</a> have the short version.</p>
<details><summary>Every decision point, with owner and why now ({len(dps)})</summary>
<table><tr><th>By</th><th>Decide</th><th>Owner</th><th>Why now</th></tr>{rows}</table></details>
<p class="muted">Dated from the data (order ship dates, renewal anniversaries, the Christmas window); triggers come
from the register's own thresholds. One page per executive: <a href="/prereads">pre-reads</a>.</p></section>
<section id="opportunities"><h2>Opportunities</h2><ul>{opp}</ul></section>"""


def memo_page() -> bytes:
    """The decision memo (memo.py) as a printable page: what the team takes into the meeting."""
    import memo
    md = memo.build(W)
    out, table = [], []

    def flush():
        if table:
            rows = [[c.strip() for c in ln.strip("|").split("|")] for ln in table if not set(ln) <= set("|-: ")]
            head = "".join(f"<th>{_md_inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{_md_inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f"<table><tr>{head}</tr>{body}</table>")
            table.clear()
    for ln in md.splitlines():
        if ln.startswith("|"):
            table.append(ln)
            continue
        flush()
        if ln.startswith("# "):
            out.append(f"<h2>{_md_inline(ln[2:])}</h2>")
        elif ln.startswith("## "):
            out.append(f"<h3>{_md_inline(ln[3:])}</h3>")
        elif ln.startswith("- "):
            out.append(f"<ul><li>{_md_inline(ln[2:])}</li></ul>")
        elif ln.strip():
            out.append(f"<p>{_md_inline(ln)}</p>")
    flush()
    css = "<style>@media print{header,footer{display:none}body{background:#fff}section{padding:0}}</style>"
    return page("Decision memo", css + "<section class='memo'>" + "".join(out).replace("</ul><ul>", "") + "</section>")


def _md_inline(t: str) -> str:
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", lambda m: "<b>" + m.group(1) + "</b>", t)
    return re.sub(r"`(.+?)`", lambda m: "<code>" + m.group(1) + "</code>", t)


def prereads_page() -> bytes:
    import leadership as L
    secs = ""
    for r in L.prereads(W):
        own = "".join(f"<li>{esc(o)}</li>" for o in r["owns"]) or "<li class='muted'>no decision or assumption in the register</li>"
        trip = "".join(
            f"<li><b>{esc(t['instrument'])}</b>: {t['now']:g} ({esc(t['outcome'])})"
            + (" <span class='fired'>register not updated</span>" if t["register_not_updated"] else "")
            + (f"<div class='muted'>Pre-agreed: {esc(t['agreed_response'])}</div>" if t["agreed_response"] else "") + "</li>"
            for t in r["tripwires"])
        iss = "".join(f"<li><b>{esc(i['title'])}</b><div class='muted'>{esc(i['evidence'])}</div></li>" for i in r["issues"])
        notes = "".join(f"<li class='fired'>{esc(n)}</li>" for n in r["notes"])
        secs += (f"<section><h2>{esc(r['person'])}</h2>"
                 f"<p><b>The question only you can answer:</b> {esc(r['question'])}</p>"
                 f"<div class='grid'><div class='card'><div class='muted'>You own</div><ul>{own}{notes}</ul></div>"
                 f"<div class='card'><div class='muted'>Your tripwires today</div><ul>{trip or '<li class=muted>none</li>'}</ul></div></div>"
                 f"<p class='muted' style='margin-top:10px'>What the rehearsal puts on your desk:</p><ul>{iss}</ul></section>")
    body = ("<section><h2>Pre-reads: one page per executive</h2><p>For the leadership team's one or two meetings: "
            "what each person owns in the register, which of their tripwires are firing, the rehearsal's findings in their "
            "area, and the one question only they can answer. Generated from the data and the engine (no LLM).</p>"
            "<p class='muted'>Which findings land on whose desk is a labelled mapping by role.</p></section>" + secs)
    return page("Pre-reads", body)


def _register() -> tuple[list[dict], list[dict]]:
    import breakplan as bp
    import leadership as L
    return L.register_rows(W, options_matrix(), bp.build_events(W, Assumptions()))


def _csv(rows: list[dict]) -> bytes:
    import csv as _csv_mod
    buf = io.StringIO()
    if rows:
        wr = _csv_mod.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    return buf.getvalue().encode("utf-8")


def register_page() -> bytes:
    inst, assm = _register()
    def tbl(rows, cols):
        head = "".join(f"<th>{esc(c)}</th>" for c in cols)
        body = "".join("<tr>" + "".join(f"<td>{esc(r.get(c, ''))}</td>" for c in cols) + "</tr>" for r in rows)
        return f"<table><tr>{head}</tr>{body}</table>"
    body = (f"<section><h2>Proposed register rows <span class='tag'>Atenos's own format</span></h2>"
            f"<p>The rehearsal's output, written as new rows for the decision register: one assumption per thing that "
            f"breaks a rehearsed plan, each with an instrument (question, where to look, cadence, holding / weakened / "
            f"not-holding bands, when to revisit). The same columns as <code>assumptions.csv</code> and "
            f"<code>instruments.csv</code>, so they import straight into the register the watcher reads.</p>"
            f"<p><a href='/register/assumptions.csv'>assumptions_proposed.csv</a>, "
            f"<a href='/register/instruments.csv'>instruments_proposed.csv</a></p></section>"
            f"<section><h2>Assumptions ({len(assm)})</h2>"
            f"{tbl(assm, ['assumption_id', 'decision_id', 'statement', 'owner', 'load_bearing', 'basis'])}</section>"
            f"<section><h2>Instruments ({len(inst)})</h2>"
            f"{tbl(inst, ['instrument_id', 'assumption_id', 'question', 'look_at', 'cadence', 'holding', 'weakened', 'not_holding', 'revisit_when'])}</section>")
    return page("Register rows", body)


# ---------------------------------------------------------------- replay of a recorded live LLM run (no API calls)
REPLAY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo", "replay_sea_targeted.json")
INSIDE = {"sales_director", "sea_team", "brno", "ceo"}  # see internal plans; everyone else sees public moves only


def _decision(rep: dict) -> str:
    out = []
    for k, v in rep.items():
        if k in ("reason", "evidence", "assumptions", "text", "recommendation", "position"):
            continue
        if isinstance(v, dict):
            v = v.get("type", "")
        elif isinstance(v, list):
            v = f"{len(v)} items"
        elif isinstance(v, str) and len(v) > 40:  # free text (messages, offers) belongs in the reason column
            continue
        out.append(f"{k}={v}")
    return ", ".join(out)


VOICES = [("sales_director", "AI sales director"), ("sea_team", "AI SEA team"), ("harbor_ridge", "Harbor Ridge (US distributor)"),
          ("sea_rival", "Regional SEA rival"), ("ceo", "AI CEO")]


def _first_sentences(text: str, n: int) -> str:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(parts[:n])


def replay_page() -> bytes:
    if not os.path.exists(REPLAY):
        return page("Replay", "<section>No recorded run in this build.</section>")
    rec = json.load(open(REPLAY, encoding="utf-8"))[0]
    names = {o.customer_id: o.customer for o in W.orders}
    import boundaries as BD  # who could see the pay plan in each round (from Abdo's version of this page)
    saw_plan = {(i + 1, x["actor_id"]): x["saw_pay_plan"] for i in range(len(rec["log"]))
                for x in BD.who_saw_pay_plan(W, rec, i + 1)}
    secs = ""
    for r in rec["log"]:
        rows = ""
        for k, v in r["replies"].items():
            rep = v.get("reply") or {}
            who = names.get(k.split(":", 1)[1], k) if k.startswith("customer:") else k.replace("_", " ")
            vis = ("<span class='tag'>inside: sees internal plans</span>" if k in INSIDE
                   else "<span class='tag'>outside: sees public moves only</span>")
            rows += (f"<tr><td><b>{esc(who)}</b> {vis}</td><td>{esc(_decision(rep))}</td>"
                     f"<td>{esc(str(rep.get('reason', ''))[:420])}</td></tr>")
        chain = "".join(f"<li>{esc(c)}</li>" for c in r["chain"])
        rev = f"<p><b>Surprises so far:</b> {esc(', '.join(r['revealed']))}</p>" if r["revealed"] else ""
        voices = ""
        for k, who in VOICES:  # the conversation first: who said what this round, in their own words
            rep = (r["replies"].get(k) or {}).get("reply") or {}
            if rep.get("reason"):
                side = "inside" if k in INSIDE else "outside"
                pay = " <span class='tag'>saw the pay plan</span>" if saw_plan.get((r["round"], k)) else ""
                voices += (f"<blockquote class='voice'><b>{esc(who)}</b> <span class='tag'>{side}</span>{pay}<br>"
                           f"{esc(_first_sentences(str(rep['reason']), 2))}</blockquote>")
        saw = _saw_panel() if r["round"] == 2 else ""
        secs += (f"<section><h2>Round {r['round']} · {esc(r['date'])} <span class='tag'>value {eur(r['evaluation']['value'])}</span></h2>"
                 f"{rev}{voices}{saw}<p><b>What happened</b> (state changes, in order):</p><ol>{chain or '<li>no change</li>'}</ol>"
                 f"<p><b>AI CEO's response:</b> {esc(r.get('response') or 'no change')}</p>"
                 f"<details><summary>All {len(r['replies'])} actor replies</summary><table><tr><th>Actor</th><th>Decision</th>"
                 f"<th>Reason (as the AI wrote it)</th></tr>{rows}</table></details></section>")
    body = (f"<section><h2>Replay: a recorded live run</h2><p>Haiku 5.5 plays every actor; an AI CEO chairs Vireon's response. "
            f"Move under test: <b>{esc(SPEARHEAD_MOVES[rec['spearhead']])}</b> + <b>{esc(TARIFF_MOVES[rec['tariff']])}</b> "
            f"(seed {rec['seed']}). Replayed from the log, so viewing it makes no API calls.</p>"
            f"<p class='muted'>Watch round 2: the 2027 pay plan becomes visible inside the company, the AI sales director cuts "
            f"SEA effort, and the AI CEO finds the remedy itself.</p></section>{secs}")
    return page("Replay", body)


# ---------------------------------------------------------------- dashboard
def dashboard() -> bytes:
    exp = W.tariff_exposure()
    hf = holiday_factor_from_data(W)
    f = brno_feasibility(W, holiday_factor=hf["factor"])
    A = Assumptions()
    ratios = [(p, required_effectiveness_ratio(W, A, p)) for p in (0.0, 0.27, 0.5)]
    issues = build_issues(W)
    cards = f"""<div class="grid">
<div class="card"><div class="muted">Open US separator orders</div><div class="big">{eur(exp['list_value'])}</div>
<div class="muted">margin {exp['margin_pct_at_5']:.0f}% → {exp['margin_pct_at_15']:.0f}% at 15% duty; extra duty {eur(exp['extra_duty_if_prices_hold'])}</div></div>
<div class="card"><div class="muted">What must be true for the SEA proposal</div><div class="big">≥ {ratios[0][1]:.2f}×</div>
<div class="muted">share points per euro vs the US, even if tariffs never end; {ratios[1][1]:.2f}× at today's 27% odds</div></div>
<div class="card"><div class="muted">Brno: hours/week needed to ship on time</div><div class="big">{f['min_hours_per_week_on_time']} h</div>
<div class="muted">today 368 h actual; Christmas measured at {hf['factor']:.0%} of a normal week (Dec 2024/2025)</div></div>
<div class="card"><div class="muted">Planted issues the code surfaces</div><div class="big">{len(issues)}</div>
<div class="muted">every one computed from the 31 CSVs</div></div></div>"""
    brno_rows = "".join(f"<tr><td>{r['hours_per_week']} h/wk</td><td>{r['late_orders']}</td><td>{('+' + str(r['max_slip_days']) + ' days') if r['late_orders'] else '-'}</td></tr>"
                        for r in f["by_capacity"])
    issue_rows = "".join(f"<tr><td><b>{esc(i.title)}</b><span class='tag'>{esc(i.severity)}</span><div class='muted'>{esc(i.evidence)}</div></td></tr>"
                         for i in issues)
    ratio_rows = "".join(f"<tr><td>{p:.0%}</td><td><b>{r:.2f}×</b></td></tr>" for p, r in ratios)
    if "graph" not in _OPT:
        import graph
        import leadership as L
        _OPT["graph"] = graph.decision_graph_svg(W, watcher.check(W)["instruments"], L.local_content_threshold(W))
    if "story" not in _OPT:
        import breakplan as bp
        import story
        A0 = Assumptions()
        ev = {e.eid: e for e in bp.build_events(W, A0)}
        base = bp.value_with(W, "sea", "hold", A0, ())
        drop = base - bp.value_with(W, "sea", "hold", A0, (ev["sales:sea_effort_cut"],))
        tl, rest = story.timeline_svg(W)
        chips = "".join(f"<div class='chip'><b>{esc(d.get('date_label') or d.get('when'))}</b><br>{esc(d['decide'])}"
                        f"<div class='muted'>{esc(d['owner'])}</div></div>" for d in rest)
        _OPT["story"] = _story(story, drop, base, tl, chips)
    hero = _OPT["story"]
    working = (outputs_section() + use_section() + f"""<section><h2>The decision on the table</h2>
<p>Vireon's leadership is about to commit the <b>€6M 2027 spearhead budget to Southeast Asia</b> while the <b>US tariff response</b>
(11 open orders, 4 customers asking for price protection) is still open. This tool rehearses both moves against the people
who will answer them (customers, the US distributor, rivals, a regulator, the plant, the sales organisation) over several
rounds, and turns what breaks into signposts with pre-agreed responses.</p>{cards}</section>{options_section()}
<section><h2>What would have to be true for Southeast Asia to beat the US</h2>
<p>Using only market sizes and margins from the data (plus labelled no-tariff assumptions): every euro spent in SEA must win at
least this many times the market-share points a euro wins in the US.</p>
<table><tr><th>Odds US tariffs end</th><th>Required SEA vs US effectiveness</th></tr>{ratio_rows}</table>
<p class="muted">The proposal never states this condition. It is the question leadership should answer before committing.</p></section>
<section><h2>Can Brno ship the US orders on time?</h2><table><tr><th>Brno capacity</th><th>Late orders</th><th>Worst slip</th></tr>{brno_rows}</table>
<p class="muted">Day-by-day schedule of the remaining assembly hours; order progress is a labelled assumption. The decision's own
tripwire is 400 h/week, and the register still says "armed, 410 h".</p></section>
<section id="risks"><h2>Problems found in the data ({len(issues)})</h2><table>{issue_rows}</table></section>
<section class="warn"><h2>Honesty notes</h2><p class="muted">Not a forecast: the brief asks to expose weaknesses, not to predict.
Euros, hours and thresholds are computed in code from the mock data. Numbers that are not in the data are labelled assumptions
(see <a href="/run">Try a move</a>). The hosted page runs the rule-based actors (free); LLM actors run in the full tool.</p></section>""")
    body = (war_room() + leadership_section()
            + f"""<details class="working"><summary><b>The full working</b>: the brief's five outputs, every option side by side
and how to strengthen each, what would have to be true, Brno's capacity, and the {len(issues)} problems the code finds in the
data</summary>{working}</details>""")
    return page("Rehearse: Vireon", body, hero)


def _quotes() -> list[tuple[str, str]]:
    """The three lines from round 2 of the recorded run that carry the story, in the actors' own words."""
    try:
        with open(REPLAY, encoding="utf-8") as f:
            log = json.load(f)[0]["log"][1]["replies"]
    except (OSError, KeyError, IndexError):
        return []
    want = [("sales_director", "My pay is therefore highest when I focus on the US.", "AI sales director"),
            ("sea_team", "I expect to fill only about a third of planned hires", "AI SEA team"),
            ("ceo", "Realigning the plan with the spearhead market fixes the cause.", "AI CEO")]
    out = []
    for aid, phrase, who in want:
        text = str(((log.get(aid) or {}).get("reply") or {}).get("reason", ""))
        if phrase in text:  # quote only what the recorded run actually says
            out.append((phrase.rstrip(".") + ".", who))
    return out


def _saw_panel() -> str:
    """Proof that the sales director wasn't prompted: what it saw, and who never saw it (boundaries.py)."""
    import boundaries as BD
    c = BD.sales_director_card(W)
    facts = [f"It didn't see the plan in round 1; it reacted the round the plan was announced.",
             f"Its standing brief says only: \u201c{esc(c['standing_brief_line'])}\u201d",
             f"All {c['numbers_found_in_prompt']} of the {c['numbers_cited']} numbers it cited were in its prompt.",
             f"The {len(c['outside_never_saw'])} outside actors (customers, Harbor Ridge, rivals, the regulator) never saw the plan."]
    return (f"<div class='saw'><div><div class='muted'>What the AI sales director saw in round 2</div>"
            f"<p class='passage'>\u201c{esc(c['passage_it_saw'][:300])}\u2026\u201d</p></div>"
            f"<div><div class='muted'>Why this isn't prompted</div><ul>{''.join(f'<li>{f}</li>' for f in facts)}</ul></div></div>")


def _watch_strip() -> str:
    """Today vs the time leap, with what changed marked: the watcher recognising a rehearsed branch."""
    now, later = watcher.check(W), watcher.check(W, dt.date(2027, 2, 15), True)
    shown = lambda res: {b["name"]: b["status"] for b in res["branches"] if b["status"] in ("on this branch", "blind spot")}
    a, b = shown(now), shown(later)

    def col(cur, other, title):
        rows = "".join(f"<li{' class=changed' if n not in other else ''}><b>{esc(st)}</b>: {esc(n)}"
                       f"{' <span class=tag>changed</span>' if n not in other else ''}</li>" for n, st in cur.items())
        return f"<div class='card'><div class='muted'>{title}</div><ul>{rows}</ul></div>"
    return f"<div class='grid'>{col(a, b, 'Today, 23 Nov')}{col(b, a, 'Time leap to 15 Feb (scenario feed)')}</div>"


def _story(story, drop: float, base: float, tl: str, chips: str) -> str:
    import priors as PR
    from econ import late_realignment_cost
    hits, n = PR.COUNTS[("sales:sea_effort_cut", "misaligned")]
    never = PR.REALIGN_TIMING["never realigns"]
    late = late_realignment_cost(W, Assumptions(), 4)
    quotes = "".join(f"<blockquote class='quote'>\u201c{esc(q)}\u201d<cite>{esc(who)}, round 2 of a recorded live run</cite>"
                     f"</blockquote>" for q, who in _quotes())
    inst, assm = _register()
    return f"""<div class="hero"><h1>Rehearse the decision before you make it.</h1>
<p class="lede">Vireon is about to put €6M into Southeast Asia and still has to answer a 15% US tariff. The rehearsal plays
both moves against the customers, rivals, distributor and staff who will respond, then shows what breaks and what to agree first.</p>
<p class="lede small">AI plays the people. Code computes every euro, hour and date from the 31 case files, and 98% of the
numbers the AI actors cite match the data.</p>
<div class="cta"><a class="btn" href="/replay">Watch a rehearsal</a><a href="/stress">Stress-test the decision</a><a href="/memo">Take the decision memo into the meeting</a>
<a href="/watch">See what's firing today</a></div>
{story.key_numbers(W, drop, base)}</div>
<div class="band"><div class="inner"><h2>The AI found a problem nobody told it about: the proposal's own pay plan.</h2>
<p class="lede2">The 2027 pay plan rewards US bookings. When it's announced as drafted, the AI sales director reads it and
cuts Southeast Asia effort from 90% to 30%, and hiring falls with it. The AI CEO diagnoses the cause and realigns the plan.
It isn't one lucky run: the effort cut happened in {hits} of {n} live worlds with the plan as drafted.</p>
{quotes}
<div class="chartwrap">{story.effort_svg()}</div>
{_saw_panel()}
<p class="note">If nobody realigns, {never[0]} of {never[1]} worlds break and the median value falls
{PR.never_realign_cost():.0%} (Abdo's live runs, Haiku, 8 paired worlds per variant). Every week the drafted plan runs
before it's realigned costs about {eur(late['per_week'])} of SEA margin. On a second model and the current engine the
effort cut replicates ({PR.HAIKU_EFFORT_CUT['misaligned'][0]} of 30 worlds drafted, {PR.HAIKU_EFFORT_CUT['aligned'][0]} of 30
realigned), but the AI CEO then holds €1M back for the US in most SEA worlds, which our analysis flags as making the
realigned plan more fragile: realigning is necessary, not sufficient. <a href="/replay">Replay the run round by round</a>.</p></div></div>
<div class="band alt"><div class="inner"><h2>Two decisions, one register that bets both ways.</h2>
<p class="lede2">Vireon's register assumes the US tariff stays below 10% for one decision and at 12% or more for the other.
Whatever the tariff does, one of them breaks. Two assumptions that matter most aren't in the register at all, and nothing
watches four of them.</p>
<div class="graphwrap">{_OPT["graph"]}</div>
<p class="note">Red lines: reactions the rehearsal found that break an assumption. Blue: a question to answer before
committing. Dashed: not in the register, or nothing watches it. Dots: today's readings (green holding, amber weakened, red not
holding). Hover a box for its full text.</p></div></div>
<div class="band"><div class="inner"><h2>Rehearse once, recognise the branch later.</h2>
<p class="lede2">Each dangerous branch becomes a pattern of readings the watcher checks every 6 hours. It says which branch
reality is on and surfaces the response agreed in advance. It also flags the branch no instrument can see.</p>
{_watch_strip()}
<p class="note"><a href="/watch?feed=1&asof=2027-02-15">Open the watcher with the time leap</a>. The rehearsal's output
also becomes <a href="/register">{len(assm)} new rows for the decision register</a>, in Atenos's own CSV columns, each with an
owner and holding / weakened / not-holding bands.</p></div></div>
<div class="band alt"><div class="inner"><h2>Which plans fall short, and how often.</h2>
<p class="lede2">Each cell is 50 live rehearsals in which AI customers, rivals, the distributor and Vireon's own people
react round after round, and an AI CEO responds. Holding US prices beats any surcharge in every row. The split falls short
often because the sales director runs the US half at about 35% effort.</p>
<div class="chartwrap">{story.heatmap_svg()}</div>{story.heatmap_table()}</div></div>
<div class="band"><div class="inner"><h2>What to decide, and by when.</h2>
<p class="lede2">The first deadline is a week away: the tariff response has been open since 26 October and the first
order ships on 30 November, to a customer that asked for price protection.</p>
<div class="chartwrap">{tl}</div><div class="chips">{chips}</div>
<p class="note">Hover a date for the owner and the reason. Every executive's part is on their <a href="/prereads">pre-read</a>,
and the whole plan fits in the <a href="/memo">decision memo</a>.</p></div></div>
<div class="band alt"><div class="inner"><h2>Why trust it, starting with where it was wrong.</h2>
<p class="lede2">We tested the AI actors on two of the case's own (synthetic) price moves, the 8% surcharge of June 2025 and
the raise to 12% that October, each time using only data from before the move. Their consistent error: they overstate how
much customers blame price, by 12 to 14 points both times. In June they also held prices when the real rivals raised them
1.5 points. They got the direction of all 6 outcomes the moves changed right, and the win rate within 2.2 points both times.</p>
{story.trust_row()}
<p class="note">Any company is a config: the same engine reproduces Vireon's numbers to the cent from a JSON file and ran
the <a href="/c/linden-quay">blind company</a> with no new code (<a href="/companies">both companies side by side</a>). Behind it: 800 live worlds on CSC's Roihu supercomputer across two AI models, a
regulator calibrated on both, and 148 automated checks. <a href="/run">Try a move</a> to change the assumptions yourself.</p></div></div>"""


# ---------------------------------------------------------------- rehearsal
def rehearsal(q: dict) -> bytes:
    sp = q.get("spearhead", ["sea"])[0]
    tr = q.get("tariff", ["hold"])[0]
    sp = sp if sp in SPEARHEAD_MOVES else "sea"
    tr = tr if tr in TARIFF_MOVES else "hold"
    keys = ["share_gain_pp_per_m_sea", "share_gain_pp_per_m_us", "us_gain_multiplier_no_tariff", "christmas_capacity_factor",
            "horizon_years", "us_relationship_loss_per_lost_account"]
    overrides = {}
    for k in keys:
        if q.get(k, [""])[0]:
            try:
                v = float(q[k][0])
            except ValueError:
                continue
            if math.isfinite(v):  # inf / nan would crash the schedule; clamp the rest to a sensible range
                lo, hi = RUN_LIMITS[k]
                overrides[k] = min(hi, max(lo, v))
    A = Assumptions(overrides)
    opts_sp = "".join(f"<option value='{k}' {'selected' if k == sp else ''}>{esc(SPEARHEAD_MOVES[k])}</option>"
                      for k in SPEARHEAD_MOVES)
    opts_tr = "".join(f"<option value='{k}' {'selected' if k == tr else ''}>{esc(TARIFF_MOVES[k])}</option>"
                      for k in TARIFF_MOVES)
    lo_hi = lambda k: f" (allowed {RUN_LIMITS[k][0]:g} to {RUN_LIMITS[k][1]:g})"
    inputs = "".join(f"<label title='{esc(DEFAULTS[k].note)}'>{esc(DEFAULTS[k].note)}{esc(lo_hi(k))}"
                     f"<input name='{k}' size='6' value='{A[k]:g}'></label>" for k in keys)
    form = f"""<form method="get" action="/run"><label>Spearhead<select name="spearhead">{opts_sp}</select></label>
<label>Tariff response<select name="tariff">{opts_tr}</select></label>{inputs}<button>Rehearse</button></form>
<p class="muted">{esc(SPEARHEAD_MOVES[sp])} + {esc(TARIFF_MOVES[tr])}</p>"""
    out = []
    for wname, sched in WORLDS.items():
        buf = io.StringIO()
        with LOCK, redirect_stdout(buf):
            st = run(sp, tr, A, 3, sched, "offline", None, "auto", 0, verbose=False)
        rounds = ""
        for r in st.log:
            chain = "".join(f"<li>{esc(c.split(': ', 1)[1])}</li>" for c in r["chain"]) or "<li class='muted'>no notable changes</li>"
            ev = r["evaluation"]
            rounds += (f"<tr><td><b>R{r['round']}</b><div class='muted'>{r['date']}</div></td><td><ul style='margin:0'>{chain}</ul></td>"
                       f"<td>{esc(r['response'])}</td><td><b>{eur(ev['value'])}</b><div class='muted'>late {len(ev['late'])}, "
                       f"lost accounts {len(ev['lost_accounts'])}</div></td></tr>")
        out.append(f"<section><h2>World: {esc(wname)}</h2><table><tr><th>Round</th><th>What happened</th><th>Vireon's response</th>"
                   f"<th>Value</th></tr>{rounds}</table></section>")
    atable = "".join(f"<tr><td><code>{esc(r['key'])}</code></td><td>{r['value']:g}</td><td>{esc(r['unit'])}</td><td>{esc(r['source'])}</td>"
                     f"<td class='muted'>{esc(r['note'])}</td></tr>" for r in A.table())
    body = (f"<section><h2>Rehearse a move</h2><p>This page runs the rule-based version of every actor, so a move and "
            f"any assumption change come back in under a second. The AI actors' own behaviour is in the "
            f"<a href='/replay'>recorded live run</a> and the command line, and their reaction rates from 800 live worlds "
            f"set the odds behind the option matrix on the <a href='/'>overview</a>.</p>{form}<p class='muted'>Value = equipment margin − overtime − service margin lost over the "
            f"horizon + 2027 spearhead margin. Rule-based actors here (free); the full tool runs LLM actors.</p></section>"
            + "".join(out) + f"<section><h2>Every number that is not in the data</h2><table><tr><th>key</th><th>value</th><th>unit</th>"
            f"<th>source</th><th>note</th></tr>{atable}</table></section>")
    return page("Rehearse a move", body)


# ---------------------------------------------------------------- watcher
def watch_page(q: dict) -> bytes:
    feed = q.get("feed", ["0"])[0] == "1"
    try:
        as_of = dt.date.fromisoformat(q.get("asof", [""])[0]) if q.get("asof", [""])[0] else None
    except ValueError:
        as_of = None
    res = watcher.check(W, as_of, feed)
    log_run(res, "page")
    rows = ""
    for r in res["instruments"]:
        st = "<span class='fired'>FIRED</span>" if r["fired"] else "<span class='ok'>ok</span>"
        unrec = "<div class='fired'>register not updated</div>" if r["unrecorded_change"] else ""
        resp = f"<b>{esc(r['owner'])}</b>: {esc(r['agreed_response'])}" if r["agreed_response"] else "<span class='muted'>-</span>"
        rec = r["recorded"]
        rows += (f"<tr><td><b>{esc(r['instrument_id'])}</b><div class='muted'>{esc(r['question'])}</div></td>"
                 f"<td>{esc(rec['value'])} ({esc(rec['outcome'])})<div class='muted'>{esc(rec['at'])}</div></td>"
                 f"<td>{r['now']['value']:g} ({esc(r['now']['outcome'])})<div class='muted'>{esc(r['now']['source'])}</div></td>"
                 f"<td>{st}{unrec}</td><td>{resp}</td></tr>")
    cls = {"on this branch": "fired", "blind spot": "fired", "partly": "tag", "not on it": "ok"}
    brows = ""
    for b in res["branches"]:
        sp = ", ".join(f"{esc(c['instrument_id'])}: {esc(c['now'] or 'no instrument')}" for c in b["signposts"])
        resp = f"<b>{esc(b['owner'])}</b>: {esc(b['response'])}" if b["response"] else "<span class='muted'>-</span>"
        brows += (f"<tr><td><span class='{cls[b['status']]}'>{esc(b['status'])}</span><div class='muted'>{esc(b['matched'])} signposts</div></td>"
                  f"<td><b>{esc(b['name'])}</b><div class='muted'>{sp}<br>rehearsed in: {esc(b['rehearsed_in'])}</div></td>"
                  f"<td>{esc(b['consequence'])}</td><td>{resp}</td></tr>")
    unl = (f"<p class='muted'>Fired but not linked to any rehearsed branch (re-rehearse with this reading): "
           f"<b>{esc(', '.join(res['fired_not_rehearsed']))}</b></p>" if res["fired_not_rehearsed"] else "")
    branch_sec = f"""<section><h2>Which rehearsed branch are we on? <span class="tag">rehearse once, recognise the branch later</span></h2>
<p class="muted">Each branch the rehearsal produced is written as the instrument pattern it leaves behind. The consequence is
recomputed by the engine at today's reading, not stored text. "Blind spot" = a rehearsed branch no instrument in the register can see.</p>
<table><tr><th>Status</th><th>Branch</th><th>Rehearsed consequence at today's reading</th><th>Pre-agreed response</th></tr>{brows}</table>{unl}</section>"""
    steps = "".join(f"<a href='/watch?feed=1&asof={d}'>{d}</a>, " for d in ("2026-11-23", "2026-12-15", "2027-01-20", "2027-02-15"))
    body = f"""<section><h2>Signpost watcher <span class="tag">runs 24/7 on Maritime</span></h2>
<p>Re-reads every instrument from the raw data, compares it with what the decision register last recorded, and surfaces the
response leadership agreed in advance. As of <b>{res['as_of']}</b>{' with the <b>scenario feed</b>' if feed else ' (data only)'}.</p>
<p class="muted">Time leap (scenario feed replaying the developments the case README says Atenos's demo scripts): {steps}
<a href="/watch">data only</a></p></section>
{branch_sec}
<section><h2>Instruments</h2>
<table><tr><th>Instrument</th><th>Register says</th><th>Now</th><th>Status</th><th>Pre-agreed response</th></tr>{rows}</table></section>
<section class="muted">Scenario readings are labelled and never written into the data. JSON: <a href="/api/watch">/api/watch</a>.
Maritime cron triggers call <code>POST /chat</code>, which runs this check and logs it.</section>"""
    return page("Signpost watcher", body)


def log_run(res: dict, source: str) -> None:
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(os.path.join(DATA_DIR, "watcher_log.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"at": dt.datetime.utcnow().isoformat() + "Z", "source": source, "as_of": res["as_of"],
                                 "feed": res["scenario_feed"], "fired": [r["instrument_id"] for r in res["instruments"] if r["fired"]],
                                 "unrecorded": [r["instrument_id"] for r in res["instruments"] if r["unrecorded_change"]]}) + "\n")
    except OSError:
        pass


MEDIA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "media")
SHOWCASE_DIR = os.path.join(os.path.dirname(MEDIA_DIR), "showcase", "site")  # Abdo's game and page styles (static)
SHOWCASE_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".json": "application/json",
                  ".css": "text/css; charset=utf-8", ".ttf": "font/ttf", ".otf": "font/otf", ".png": "image/png", ".svg": "image/svg+xml"}


def showcase_file(path: str) -> str | None:
    """/game/... -> showcase/site/game/..., /styles/... -> showcase/site/... (the picker and nine styles).
    Same mapping as the rewrites in vercel.json. Returns a file path inside SHOWCASE_DIR or None."""
    if path.startswith("/game/"):
        rel = "game/" + path[len("/game/"):]
    elif path.startswith("/styles/"):
        rel = path[len("/styles/"):]
    else:
        return None
    root = os.path.realpath(SHOWCASE_DIR)
    fp = os.path.realpath(os.path.join(root, rel))
    if fp != root and not fp.startswith(root + os.sep):
        return None
    if os.path.isdir(fp):
        fp = os.path.join(fp, "index.html")
    return fp if os.path.isfile(fp) else None

# ---------------------------------------------------------------- server
class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str = "text/html; charset=utf-8") -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        if ctype.startswith("application/json"):  # other frontends (Abdo's) read the data straight from the browser
            self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        u = urlparse(self.path)
        if u.path in ("/game", "/styles"):  # the game fetches game.json relative to its URL, so it needs the slash
            self.send_response(301)
            self.send_header("Location", u.path + "/" + ("?" + u.query if u.query else ""))
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if u.path.startswith(("/game/", "/styles/")):
            fp = showcase_file(u.path)
            if fp:
                with open(fp, "rb") as f:
                    self._send(200, f.read(), SHOWCASE_TYPES.get(os.path.splitext(fp)[1], "application/octet-stream"))
            else:
                self._send(404, b"not found", "text/plain")
            return
        if len(u.path) > 1 and u.path.endswith("/"):  # /story/ and /story are the same page
            u = u._replace(path=u.path.rstrip("/") or "/")
        q = parse_qs(u.query)
        try:
            if u.path.startswith("/media/"):  # the reel and cover (Vercel serves these statically before the app)
                name = os.path.basename(u.path)
                fp = os.path.join(MEDIA_DIR, name)
                types = {".mp4": "video/mp4", ".png": "image/png"}
                if name and os.path.isfile(fp) and os.path.splitext(name)[1] in types:
                    with open(fp, "rb") as f:
                        self._send(200, f.read(), types[os.path.splitext(name)[1]])
                else:
                    self._send(404, b"not found", "text/plain")
                return
            if u.path == "/":
                self._send(200, dashboard())
            elif u.path == "/run":
                self._send(200, rehearsal(q))
            elif u.path == "/watch":
                self._send(200, watch_page(q))
            elif u.path == "/replay":
                self._send(200, replay_page())
            elif u.path in API or u.path.startswith(("/api/company/", "/api/branches/")):
                out = api(u.path, q)
                if out is None:
                    self._send(404, b'{"error": "not found"}', "application/json")
                else:
                    self._send(200, json.dumps(out, default=str, ensure_ascii=False).encode("utf-8"),
                               "application/json; charset=utf-8")
            elif u.path == "/story":
                import storypage
                self._send(200, storypage.build(W, headline(), _quotes()))
            elif u.path == "/stress":
                self._send(200, stress_page(q))
            elif u.path == "/companies":
                self._send(200, companies_page())
            elif u.path.startswith("/c/"):
                out = company_page(u.path[3:].strip("/"))
                self._send(200 if out else 404, out or page("Not found", "<section>No such company. See "
                                                            "<a href='/companies'>all companies</a>.</section>"))
            elif u.path == "/memo":
                self._send(200, memo_page())
            elif u.path == "/prereads":
                self._send(200, prereads_page())
            elif u.path == "/register":
                self._send(200, register_page())
            elif u.path in ("/register/assumptions.csv", "/register/instruments.csv"):
                inst, assm = _register()
                self._send(200, _csv(assm if "assumptions" in u.path else inst), "text/csv; charset=utf-8")
            elif u.path == "/api/watch":
                feed = q.get("feed", ["0"])[0] == "1"
                try:  # from Abdo's abderahim-frontend: a bad date reads as today instead of a 500
                    as_of = dt.date.fromisoformat(q["asof"][0]) if q.get("asof") else None
                except ValueError:
                    as_of = None
                self._send(200, json.dumps(watcher.check(W, as_of, feed), default=str).encode(), "application/json")
            elif u.path == "/api/state":
                state = {"tariff_exposure": W.tariff_exposure(), "brno": brno_feasibility(W),
                         "issues": [{"id": i.issue_id, "title": i.title, "evidence": i.evidence} for i in build_issues(W)]}
                self._send(200, json.dumps(state, default=str).encode(), "application/json")
            elif u.path == "/api/log":
                p = os.path.join(DATA_DIR, "watcher_log.jsonl")
                self._send(200, open(p, "rb").read()[-20000:] if os.path.exists(p) else b"", "text/plain; charset=utf-8")
            elif u.path == "/health":
                self._send(200, b'{"ok": true}', "application/json")
            elif u.path == "/schedules":
                # Maritime holds the alarm clock: it wakes the sleeping VM and delivers the prompt to POST /chat
                self._send(200, json.dumps(SCHEDULES).encode(), "application/json")
            else:
                self._send(404, page("Not found", "<section>Not found.</section>"))
        except Exception as e:  # keep the demo up; log the detail, show the visitor a plain message
            print(f"error on {self.path}: {e!r}", file=sys.stderr)
            self._send(500, page("Something went wrong", "<section><h2>Something went wrong</h2><p>That page couldn't be "
                                 "built. Try the <a href='/'>overview</a>.</p></section>"))

    def do_POST(self) -> None:
        u = urlparse(self.path)
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if n < 0 or n > 64_000:  # the Maritime cron sends a short prompt; refuse anything large
            self._send(413, b'{"error": "body must be at most 64 KB"}', "application/json")
            return
        secret = os.environ.get("CHAT_SECRET")  # from Abdo: set it on the agent, send it as X-Chat-Secret from the cron
        if secret:
            import hmac
            if not hmac.compare_digest(self.headers.get("X-Chat-Secret", ""), secret):
                self._send(403, b'{"error": "forbidden"}', "application/json")
                return
        raw = self.rfile.read(n) if n else b"{}"
        if u.path != "/chat":
            self._send(404, b'{"error": "not found"}', "application/json")
            return
        try:
            msg = json.loads(raw or b"{}").get("message", "")
        except json.JSONDecodeError:
            msg = raw.decode("utf-8", "replace")
        m = re.search(r"(20\d\d-\d\d-\d\d)", msg or "")
        try:
            as_of = dt.date.fromisoformat(m.group(1)) if m else None
        except ValueError:  # e.g. "2026-13-45" matches the pattern but is not a date
            as_of = None
        feed = bool(re.search(r"scenario|feed|time.?leap", msg or "", re.I))
        res = watcher.check(W, as_of, feed)
        log_run(res, "chat")
        self._send(200, json.dumps({"response": watcher.summary_text(res)}).encode(), "application/json")

    def log_message(self, fmt, *args) -> None:
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))


def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    print(f"serving on 0.0.0.0:{port}", flush=True)
    threading.Thread(target=options_matrix, daemon=True).start()  # warm the Step 6 cache (about 5 s)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
