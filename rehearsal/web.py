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
import os
import re
import sys
import threading
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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
CHAT_MAX_BYTES = 64 * 1024  # POST /chat body cap (the Maritime trigger sends a short prompt)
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
.brand{font-weight:600;font-size:19px;letter-spacing:-0.02em;color:var(--ink);margin-right:auto}
.brand:hover{text-decoration:none}
nav{display:flex;gap:20px;overflow-x:auto}
nav a{color:var(--ink);opacity:.8;font-size:12px;letter-spacing:-0.01em;white-space:nowrap}
nav a:hover{opacity:1;text-decoration:none}
.hero{background:#fff;padding:68px 22px 36px;text-align:center}
.hero h1{font-size:56px;line-height:1.07;font-weight:600;letter-spacing:-0.005em;margin:0 auto;max-width:860px}
.hero .lede{font-size:21px;line-height:1.38;color:var(--grey);max-width:700px;margin:18px auto 0;letter-spacing:.011em}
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
ul,ol{padding-left:20px;margin:6px 0}li{margin:5px 0}
footer{max-width:1024px;margin:0 auto;padding:0 22px 48px;color:var(--grey);font-size:12px;line-height:1.5}
.codeline{font:13px/1.5 ui-monospace,"SF Mono",Menlo,Consolas,monospace;color:var(--grey);max-width:720px;margin:22px auto 0;letter-spacing:0}
.eyebrow{font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--red);margin:0 0 14px}
.pull{font-size:44px;line-height:1.12;font-weight:600;letter-spacing:-0.02em;margin:0 0 14px;max-width:900px}
.who{color:var(--grey);font-size:15px;margin:0 0 40px}
.voices{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin:26px 0}
.voice{margin:0;background:#fff;border-radius:14px;padding:18px 20px}.voice blockquote{margin:0;font-size:17px;line-height:1.4}
.voice figcaption{color:var(--grey);font-size:13px;margin-top:10px}
.saw{background:#fff;border-radius:14px;padding:18px 22px;border-left:3px solid var(--blue);font-size:15px}.saw p{margin:8px 0 0}
.strip{padding:44px 22px}.leap{display:flex;gap:28px;align-items:center;flex-wrap:wrap;font-size:21px;margin-bottom:14px}
.leap .arrow{font-size:28px;color:var(--grey)}
.callout{font-size:17px;margin:22px 0 0}.depth{font-size:14px;color:var(--grey);margin:0}
details.working>summary{background:#fff;border-radius:18px;padding:22px 30px;margin:0 0 20px;color:var(--ink);font-size:17px}
details.working[open]>summary{margin-bottom:20px}
.runform label{max-width:240px}
.convo{list-style:none;padding:0;margin:0 0 18px}.convo li{margin:0;padding:12px 0;border-bottom:1px solid var(--hair)}
.convo li:last-child{border-bottom:0}.convo .q{display:block;margin-top:3px}
.memo h2{font-size:24px;margin:28px 0 10px}.memo h1+p{color:var(--grey)}
@media print{header,footer,.noprint{display:none}body{background:#fff}main{padding:0}section{padding:0}}
@media (max-width:734px){.pull{font-size:30px}.band{padding:56px 18px}.band h2{font-size:28px}.lede2{font-size:17px}.stat .n{font-size:36px}.hero{padding:44px 18px 26px}.hero h1{font-size:36px;line-height:1.1}.hero .lede{font-size:17px}
section{padding:24px 20px;border-radius:14px}h2{font-size:26px}.big{font-size:32px}}
"""


def page(title: str, body: str, hero: str = "") -> bytes:
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head><body>
<header><div class="bar"><a class="brand" href="/">Rehearse</a><nav aria-label="Pages"><a href="/">Overview</a>
<a href="/replay">Replay</a><a href="/watch">Watcher</a><a href="/prereads">Pre-reads</a><a href="/register">Register rows</a>
<a href="/memo">Memo</a><a href="/run">Try a move</a></nav></div></header>
{hero}<main>{body}</main>
<footer>Rehearse is a prototype built for the Atenos challenge at the Aaltoes Prompt Strategy Hackathon 2026. Vireon is a
fictional company and all case data is the challenge's mock data. Code computes every number; AI plays the actors.</footer>
</body></html>""".encode("utf-8")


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


def _precomputed() -> dict:
    """demo/precomputed.json (precompute.py): the Step 6 rows and the strengthened plans. Empty if missing."""
    if "pre" not in _OPT:
        import precompute
        _OPT["pre"] = precompute.load() or {}
    return _OPT["pre"]


def options_matrix() -> list[dict]:
    """Distance to failure (breakplan.py) for the headline options. Read from demo/precomputed.json (instant, so a
    cold start doesn't spend ~14 s on Vercel); computed once (about 5 s) only if that file is missing."""
    if "rows" not in _OPT:
        rows = _precomputed().get("options")
        if rows and [r["label"] for r in rows] == [lab for _, _, lab in OPTIONS]:
            _OPT["rows"] = rows
        else:
            import breakplan as bp
            A = Assumptions()
            ev = bp.build_events(W, A)
            _OPT["rows"] = [dict(label=lab, **bp.analyse_plan(W, A, ev, s, t, 0.25, 4, 3)) for s, t, lab in OPTIONS]
    return _OPT["rows"]


def _live(plan: str) -> str:
    """Share of worlds broken in the live engine (Abdo's 800 recorded worlds, regulator neutralised), or a dash."""
    import priors as PR
    v = PR.LIVE_BROKEN.get(plan)
    return f"{v[0]}% <span class='muted'>(range {v[1]}–{v[2]}%)</span>" if v else "<span class='muted'>not run</span>"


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
<p><b>Why two rows show the same value:</b> the value assumes nobody reacts. Realigning the pay plan changes what happens
when they do, so compare the "how many things must go wrong" and "breaks" columns, not the euros.</p>
<p class="muted">A plan <b>breaks</b> when it loses 25% of its value. <b>How many things must go wrong</b> = the fewest
actor reactions or surprises that break it (robustness, not probability). "Breaks in live runs" comes from 800 recorded
live rehearsals<sup>1</sup>, where customers react to each other and the AI CEO responds mid-course. The quick check has
no mid-course response, so its percentage is only a guide to which combinations break a plan and which response
counters them. Values come from the offline model and labelled
assumptions, and they add one-off money (margin on the open US orders, overtime, US cell set-up), three years of lost
service margin and one year (2027) of spearhead margin, so they are not discounted cash flows. Gaps of a few percent
between options are within the noise of the share-gain assumptions; read the ranking, not the euros.</p>
<p class="muted">How much the distance depends on the definitions: the proposal as drafted breaks on the sales director's
effort cut alone at a 15%, 25% or 35% break line, as long as effort falls to 50% or less (the live AI sales directors
went to 30-35%); at 70% it takes two events. The realigned plan's distance is 1, 3 and more than 4 events at those three
lines, so its "3" holds only at the 25% line. Splitting one event into smaller ones would raise the count, so compare
plans on the same event list rather than reading the count as an absolute.</p>
<table><tr><th>Option</th><th>Value (offline)</th><th>How many things must go wrong</th><th>Breaks in live runs</th>
<th>Breaks in the quick check</th>
<th>Weakest point</th><th>Strengthen with (pre-agree)</th></tr>{rows}</table>{strengthen_section()}{us_note}
<p class="muted"><sup>1</sup> Qwen 3.8 27B on the CSC Roihu supercomputer, replayed with the AI regulator switched off
(it behaves differently in two models, so the regulator is a question for leadership instead).</p></section>"""


LEVER = {"realign": "realign the pay plan", "us_reserve": "hold €1M as a US option", "overtime": "pre-book Brno overtime"}


def strengthen_section() -> str:
    """Strongest version of each plan (breakplan.harden, precomputed): drafted vs strengthened, and each response alone."""
    plans = _precomputed().get("strengthened") or []
    if not plans:
        return ""
    label = {f"{s}:{t}": lab for s, t, lab in OPTIONS}
    pct = lambda v: f"{v:.0%}"
    rows = ""
    for p in plans:
        a, s = p["as_drafted"], p["strengthened"]
        lev = " + ".join(LEVER.get(x, x) for x in s["levers"]) or "<span class='muted'>nothing helps</span>"
        alone = ", ".join(f"{LEVER.get(k, k)} {'−' if v > 0 else '+'}{abs(v) * 100:.0f} pts"
                          for k, v in sorted(p["each_response_alone"].items(), key=lambda kv: -kv[1]))
        d = lambda x: "> 4" if x is None else x
        rows += (f"<tr><td><b>{esc(label.get(p['plan'], p['plan']))}</b></td><td>{d(a['distance'])} → <b>{d(s['distance'])}</b></td>"
                 f"<td>{pct(a['broken'])} → <b>{pct(s['broken'])}</b></td><td>{lev}</td><td class='muted'>{esc(alone)}</td></tr>")
    return f"""<h3 style="margin-top:34px">The strongest version of each plan</h3>
<p>Realigning the pay plan is the only response in the strongest version of any plan. Holding €1M as a US option makes the
realigned SEA plans more fragile, and pre-booking overtime never helps.</p>
<table><tr><th>Plan</th><th>Things that must go wrong: drafted → strengthened</th><th>Breaks in the quick check: drafted →
strengthened</th><th>Responses in the strongest version</th><th>Each response alone (change in breaks)</th></tr>{rows}</table>
<p class="muted">Quick-check (structural) percentages: every combination of up to 4 reactions, no mid-course response.
Responses come from breakplan.harden (Abdo's hardening, on Frank's priors).</p>"""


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
<ol>{"".join(f"<li><b>{esc(r['label'])}</b>: broken in {_live(r['plan'])}</li>" for r in ranked[:2])}</ol>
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
<table><tr><th>By</th><th>Decide</th><th>Owner</th><th>Why now</th></tr>{rows}</table>
<p class="muted">Dated from the data (order ship dates, renewal anniversaries, the Christmas window); triggers come
from the register's own thresholds. One page per executive: <a href="/prereads">pre-reads</a>.</p></section>
<section id="opportunities"><h2>Opportunities</h2><ul>{opp}</ul></section>"""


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


def _owner(o: str) -> str:
    """people.csv calls the sales director 'Demo presenter'; show the role first so it doesn't read as another executive."""
    return str(o).replace("Demo presenter (sales director)", "Sales Director (demo presenter)")


def register_page() -> bytes:
    inst, assm = _register()
    def tbl(rows, cols):
        head = "".join(f"<th>{esc(c)}</th>" for c in cols)
        body = "".join("<tr>" + "".join(f"<td>{esc(_owner(r.get(c, '')) if c == 'owner' else r.get(c, ''))}</td>" for c in cols)
                       + "</tr>" for r in rows)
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


def replay_page() -> bytes:
    if not os.path.exists(REPLAY):
        return page("Replay", "<section>No recorded run in this build.</section>")
    rec = json.load(open(REPLAY, encoding="utf-8"))[0]
    names = {o.customer_id: o.customer for o in W.orders}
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
        # the conversation: who said what this round (everyone but the 11 customers, who are in the table below)
        key = {k: ph for _, k, ph in VOICES} if r["round"] == 2 else {}
        try:
            import boundaries
            saw = {s["actor_id"]: s["saw_pay_plan"] for s in boundaries.who_saw_pay_plan(W, rec, r["round"])}
        except Exception:
            saw = {}
        convo = ""
        for k, v in r["replies"].items():
            reason = (v.get("reply") or {}).get("reason", "")
            if k.startswith("customer:") or not reason:
                continue
            q = _sentence_with(reason, key[k]) if k in key else " ".join(_sentences(reason)[:2])
            q = q if len(q) <= 320 else q[:317].rsplit(" ", 1)[0] + "…"
            tag = "inside" if k in INSIDE else "outside"
            pay = " <span class='tag'>saw the pay plan</span>" if saw.get(k) else ""
            convo += (f"<li><b>{esc('AI CEO' if k == 'ceo' else k.replace('_', ' ').capitalize())}</b>"
                      f"<span class='tag'>{tag}</span>{pay}<span class='q'>“{esc(q)}”</span></li>")
        secs += (f"<section><h2>Round {r['round']} · {esc(r['date'])} <span class='tag'>value {eur(r['evaluation']['value'])}</span></h2>"
                 f"{rev}<p><b>Who said what</b> (the AI's own words; customers are in the table below):</p><ul class='convo'>{convo}</ul>"
                 f"<p><b>What happened</b> (state changes, in order):</p><ol>{chain or '<li>no change</li>'}</ol>"
                 f"<p><b>AI CEO's response:</b> {esc(r.get('response') or 'no change')}</p>"
                 f"<details><summary>All {len(r['replies'])} actor replies</summary><table><tr><th>Actor</th><th>Decision</th>"
                 f"<th>Reason (as the AI wrote it)</th></tr>{rows}</table></details></section>")
    body = (f"<section><h2>Replay: a recorded live run</h2><p>Haiku 5.5 plays every actor; an AI CEO chairs Vireon's response. "
            f"Move under test: <b>{esc(SPEARHEAD_MOVES[rec['spearhead']])}</b> + <b>{esc(TARIFF_MOVES[rec['tariff']])}</b> "
            f"(seed {rec['seed']}). Replayed from the log, so viewing it makes no API calls.</p>"
            f"<p class='muted'>Watch round 2: the 2027 pay plan becomes visible inside the company, the AI sales director cuts "
            f"SEA effort, and the AI CEO finds the remedy itself.</p></section>{secs}")
    return page("Replay", body)


# ---------------------------------------------------------------- the five-minute path: standouts on the overview
def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", str(text or "").strip()) if s]


def _sentence_with(text: str, phrase: str) -> str:
    """The sentence of an actor's reply that contains `phrase` (verbatim), else its first sentence."""
    ss = _sentences(text)
    return next((s for s in ss if phrase.lower() in s.lower()), ss[0] if ss else "")


def _world_name(rehearsed_in: str) -> str:
    """'run.py --compare (world: tariff deal)' -> 'tariff-deal world'; other labels unchanged."""
    label = str(rehearsed_in)
    m = re.search(r"world: ([^)]+)\)", label)
    return f"{m.group(1).replace(' ', '-')} world" if m else label


def _replay_run() -> dict | None:
    if "run" not in _OPT:
        _OPT["run"] = json.load(open(REPLAY, encoding="utf-8"))[0] if os.path.exists(REPLAY) else None
    return _OPT["run"]


# who said it, which reply, and the phrase that marks the sentence to quote (round 2 of the recorded run)
VOICES = [("The AI sales director", "sales_director", "therefore highest"),
          ("The AI SEA team", "sea_team", "a third of planned hires"),
          ("The AI CEO", "ceo", "fixes the cause")]


def inside_problem_band() -> str:
    """Standout 1: the AI found an inside problem nobody told it about. Quote first, then the proof it holds at scale."""
    run = _replay_run()
    if not run:
        return ""
    import boundaries
    import priors as PR
    from econ import late_realignment_cost
    r2 = run["log"][1]
    said = [(who, _sentence_with((r2["replies"].get(k) or {}).get("reply", {}).get("reason", ""), ph)) for who, k, ph in VOICES]
    card = boundaries.sales_director_card(W, run)
    cut, n = PR.COUNTS[("sales:sea_effort_cut", "misaligned")]
    cut_al, n_al = PR.COUNTS[("sales:sea_effort_cut", "aligned")]
    may, never = PR.REALIGN_TIMING["may realign mid-flight"], PR.REALIGN_TIMING["never realigns"]
    late = late_realignment_cost(W, Assumptions(), 1)["per_week"]
    d, r = PR.LIVE_BROKEN["sea:hold"], PR.LIVE_BROKEN["sea_aligned:hold"]
    voices = "".join(f"<figure class='voice'><blockquote>“{esc(q)}”</blockquote><figcaption>{esc(who)}, round 2</figcaption></figure>"
                     for who, q in said[1:] if q)  # the sales director is the pull quote above
    outside = card["outside_never_saw"]
    saw = f"""<div class="saw"><div class="muted">What the sales director saw, rebuilt from the recorded run</div>
<p><b>The announcement in its round-2 prompt:</b> “{esc(card['passage_it_saw'])}”</p>
<p><b>All its standing brief says about pay:</b> “{esc(card['standing_brief_line'])}”</p>
<p class="muted">It cited {card['numbers_cited']} numbers and {card['numbers_found_in_prompt']} of them were in its prompt.
{"The plan wasn't in its round-1 prompt." if not card['saw_plan_in_round_1'] else "The plan was already in its round-1 prompt."} Inside the company, only
{esc(', '.join(card['inside_saw_plan']))} saw it; the {len(outside)} outside actors (customers, Harbor Ridge, rivals, the
regulator) never did.</p></div>"""
    return f"""<div class="band alt"><div class="inner"><p class="eyebrow">Found by the AI, not told to it</p>
<blockquote class="pull">“{esc(said[0][1])}”</blockquote>
<p class="who">The AI sales director, round 2 ({esc(card['date'])}), the moment the drafted 2027 pay plan is announced.
Southeast Asia effort falls to {float(card['sea_effort'] or 0):.0%} of full.</p>
<h2>The proposal's own pay plan breaks it.</h2>
<p class="lede2">Nobody told the AI that the pay plan works against the spearhead: it read the plan and worked it out. The
plan rewards US bookings, so the sales director moves effort to the US, hiring in Southeast Asia stalls, and the AI CEO
realigns the plan. It isn't one lucky run: in <b>{cut} of {n} live worlds</b> with the plan as drafted, the AI sales
director cut Southeast Asia effort. Once realigned: {cut_al} of {n_al}.</p>
<div class="chartwrap">{__import__('story').effort_svg()}</div>
<div class="voices">{voices}</div>
{saw}
<p class="note">Realign before signing: the proposal ends broken in {d[0]}% of live runs, {r[0]}% once the plan is
realigned. If nobody ever realigns, {never[0]} of {never[1]} worlds break and the median value falls
{PR.never_realign_cost():.0%} ({eur(may[2])} → {eur(never[2])}; Claude Haiku 5.5, {may[1]} paired worlds per variant).
Every week the drafted plan runs before it's realigned costs about {eur(late)} of Southeast Asia margin (effort only, so
conservative). <a href="/replay">Replay the run round by round</a>.</p></div></div>"""


def watcher_strip() -> str:
    """Standout 2: rehearse once, recognise the branch later. Today vs the 15 Feb time leap."""
    leap_day = dt.date(2027, 2, 15)
    now, leap = watcher.check(W), watcher.check(W, leap_day, True)
    st = lambda res: {b["name"]: b["status"] for b in res["branches"]}
    a, b = st(now), st(leap)
    flips_on = [n for n in b if b[n] == "on this branch" and a.get(n) != "on this branch"]
    flips_off = [n for n in a if a[n] == "on this branch" and b.get(n) != "on this branch"]
    blind = [n for n in b if b[n] == "blind spot"]
    flip = (f"flips from <b>{esc(', '.join(flips_off))}</b> to <b>{esc(', '.join(flips_on))}</b>"
            if flips_on or flips_off else "stays on the same branches")
    return f"""<div class="band strip"><div class="inner"><p class="eyebrow">Rehearse once, recognise the branch later</p>
<div class="leap"><div><div class="muted">Watcher today ({esc(now['as_of'])})</div><b>{esc(', '.join(flips_off) or '-')}</b></div>
<div class="arrow" aria-hidden="true">→</div>
<div><div class="muted">Time leap to {leap_day:%d %b %Y} (scenario feed)</div><b>{esc(', '.join(flips_on) or '-')}</b></div></div>
<p>On the time leap the watcher {flip}, and shows the pre-agreed response for it. Still on both days:
{esc(', '.join(n for n in b if b[n] == 'on this branch' and a.get(n) == 'on this branch'))}. It also flags
{f"<b>{esc(', '.join(blind))}</b> as a blind spot: a rehearsed branch no instrument in the register can see" if blind else "no blind spots"}.
<a href="/watch?feed=1&asof={leap_day}">See the leap</a> · <a href="/watch">today</a></p></div></div>"""


def _md_inline(t: str) -> str:
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)", r"<a href='\2'>\1</a>", t)


def md_html(md: str) -> str:
    """Just enough Markdown for memo.py's output: headings, paragraphs, lists, tables, bold, code, links."""
    out, para, lst, tbl = [], [], [], []

    def flush():
        if para:
            out.append(f"<p>{_md_inline(' '.join(para))}</p>"); para.clear()
        if lst:
            out.append("<ul>" + "".join(f"<li>{_md_inline(x)}</li>" for x in lst) + "</ul>"); lst.clear()
        if tbl:
            rows = [r for r in tbl if not re.fullmatch(r"\|?[\s:|-]+\|?", r)]
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            head = "".join(f"<th>{_md_inline(c)}</th>" for c in cells[0]) if cells else ""
            body = "".join("<tr>" + "".join(f"<td>{_md_inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
            out.append(f"<table><tr>{head}</tr>{body}</table>"); tbl.clear()

    for line in md.splitlines():
        s = line.rstrip()
        if not s.strip():
            flush(); continue
        if m := re.match(r"(#{1,3}) (.*)", s):
            flush(); h = len(m.group(1)) + 1; out.append(f"<h{h}>{_md_inline(m.group(2))}</h{h}>"); continue
        if s.lstrip().startswith("|"):
            if para or lst:
                flush()
            tbl.append(s); continue
        if m := re.match(r"\s*(?:[-*]|\d+\.) (.*)", s):
            if para or tbl:
                flush()
            lst.append(m.group(1)); continue
        if lst and line.startswith("  "):
            lst[-1] += " " + s.strip(); continue
        if lst or tbl:
            flush()
        para.append(s.strip())
    flush()
    return "".join(out)


def memo_page() -> bytes:
    import memo
    body = (f"<section class='memo'><p class='noprint'><button onclick='window.print()'>Print or save as PDF</button> "
            f"<span class='muted'>Generated from the engine and the case data; the same text as docs/DECISION_MEMO.md.</span></p>"
            f"{md_html(memo.build(W))}</section>")
    return page("Decision memo", body)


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
<div class="card"><div class="muted">Problems found in the data</div><div class="big">{len(issues)}</div>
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
        inst_rows, assm_rows = _register()
        _OPT["story"] = f"""<div class="hero"><h1>Rehearse the decision before you make it.</h1>
<p class="lede">Vireon is about to put €6M into Southeast Asia and still has to answer a 15% US tariff. The rehearsal plays
both moves against the customers, rivals, distributor and staff who will respond, then shows what breaks and what to agree first.</p>
<div class="cta"><a class="btn" href="/replay">Watch a rehearsal</a><a href="/memo">Take the decision memo into the meeting</a></div>
<p class="codeline">AI plays the people; code computes every euro, hour and date from Vireon's 31 files.
98% of the numbers the actors cite match the data.</p>
{story.key_numbers(W, drop, base)}</div>
{inside_problem_band()}
{watcher_strip()}
<div class="band alt"><div class="inner"><h2>Two decisions, one register that bets both ways.</h2>
<p class="lede2"><b>Vireon's register assumes the tariff stays below 10% for one decision and at 12% or more for the
other.</b> No tariff level keeps both safe. Two of the assumptions that matter most aren't in the register at all, and
nothing watches four of them.</p>
<div class="graphwrap">{_OPT["graph"]}</div>
<p class="note">Red lines: reactions the rehearsal found that break an assumption. Blue: a question to answer before
committing. Dashed: not in the register, or nothing watches it. Dots: today's readings (green holding, amber weakened, red not holding).
Hover a box for its full text.</p>
<p class="callout"><a href="/register">{len(assm_rows)} new assumption rows and {len(inst_rows)} instruments for your
decision register</a>, in your own CSV columns: each assumption has an owner, each instrument has holding / weakened /
not-holding bands.</p></div></div>
<div class="band"><div class="inner"><h2>What breaks, and how often.</h2>
<p class="lede2">Each cell is 50 live rehearsals in which AI customers, rivals, the distributor and Vireon's own people
react round after round, and an AI CEO responds. Holding US prices beats any surcharge in every row. The split breaks
often because the sales director runs the US half at about 35% effort.</p>
<div class="chartwrap">{story.heatmap_svg()}</div>{story.heatmap_table()}</div></div>
<div class="band alt"><div class="inner"><h2>What to decide, and by when.</h2>
<p class="lede2">The first deadline is a week away: the tariff response has been open since 26 October and the first
order ships on 30 November, to a customer that asked for price protection.</p>
<div class="chartwrap">{tl}</div><div class="chips">{chips}</div>
<p class="note">Hover a date for the owner and the reason. Every executive's part is on their <a href="/prereads">pre-read</a>,
and the whole meeting fits on one page: <a href="/memo">the decision memo</a>.</p></div></div>
<div class="band"><div class="inner"><h2>Where our AI was wrong, and why we still trust it.</h2>
<p class="lede2"><b>The misses first.</b> Replaying the case's own (synthetic) 2025 surcharge, the AI rivals held their
prices when the real ones raised them 1.5 points, and the AI water utilities came out too price-sensitive. The AI
regulator behaves differently in two models, so the tool asks leadership a question instead (how much SEA growth goes
through public tenders?) rather than trusting either model.</p>
<p class="lede2">What held: code computes every euro, hour and date from the case data, and the AI only chooses how each
actor reacts.</p>
{story.trust_row()}</div></div>
<div class="band alt"><div class="inner"><p class="depth">Depth, if you want it: 800 live worlds on the CSC Roihu
supercomputer and two models (Qwen 3.8, Claude Haiku 5.5), 97 automated checks, a backtest with a leakage guard.
<a href="/replay">Replay</a> · <a href="/watch">Watcher</a> · <a href="/prereads">Pre-reads</a> ·
<a href="/register">Register rows</a> · <a href="/memo">Decision memo</a> · <a href="/run">Try a move</a></p></div></div>"""
    hero = _OPT["story"]
    body = f"""<details class="working"><summary><b>The working:</b> the brief's five outputs, the war room, the options
side by side with how to strengthen each, every decision point, the opportunities and the problems found in the data</summary>
""" + outputs_section() + use_section() + war_room() + leadership_section() + f"""<section><h2>The decision on the table</h2>
<p>Vireon's leadership is about to commit the <b>€6M 2027 spearhead budget to Southeast Asia</b> while the <b>US tariff response</b>
(11 open orders, 4 customers asking for price protection) is still open. This tool rehearses both moves against the people
who will answer them (customers, the US distributor, rivals, a regulator, the plant, the sales organisation) over several
rounds, and turns what breaks into signposts with pre-agreed responses.</p>{cards}</section>{options_section()}
<section><h2>What would have to be true for Southeast Asia to beat the US</h2>
<p>Using only market sizes and margins from the data (plus labelled no-tariff assumptions): every euro spent in SEA must win at
least this many times the market-share points a euro wins in the US.</p>
<table><tr><th>P(US tariffs end)</th><th>Required SEA vs US effectiveness</th></tr>{ratio_rows}</table>
<p class="muted">The proposal never states this condition. It is the question leadership should answer before committing.</p></section>
<section><h2>Can Brno ship the US orders on time?</h2><table><tr><th>Brno capacity</th><th>Late orders</th><th>Worst slip</th></tr>{brno_rows}</table>
<p class="muted">Day-by-day schedule of the remaining assembly hours; order progress is a labelled assumption. The decision's own
tripwire is 400 h/week, and the register still says "armed, 410 h".</p></section>
<section id="risks"><h2>Problems found in the data ({len(issues)})</h2><table>{issue_rows}</table></section>
<section class="warn"><h2>Honesty notes</h2><p class="muted">Not a forecast: the brief asks to expose weaknesses, not to predict.
Euros, hours and thresholds are computed in code from the mock data. Numbers that are not in the data are labelled assumptions
(see <a href="/run">Rehearse a move</a>). The hosted page runs the rule-based actors (free); LLM actors run in the full tool.</p></section></details>"""
    return page("Rehearse: Vireon", body, hero)


# ---------------------------------------------------------------- rehearsal
# the numbers a visitor may change on /run, with the range each is clamped to
RUN_LIMITS = {"share_gain_pp_per_m_sea": (0.0, 1.0), "share_gain_pp_per_m_us": (0.0, 1.0),
              "us_gain_multiplier_no_tariff": (0.0, 5.0), "christmas_capacity_factor": (0.0, 1.0),
              "horizon_years": (0.0, 10.0), "us_relationship_loss_per_lost_account": (0.0, 1.0)}


def run_overrides(q: dict) -> tuple[dict, list[str]]:
    """Visitor inputs for /run: drop anything that isn't a finite number, clamp the rest. Returns (overrides, notes)."""
    import math
    overrides, notes = {}, []
    for k, (lo, hi) in RUN_LIMITS.items():
        raw = q.get(k, [""])[0].strip()
        if not raw:
            continue
        try:
            v = float(raw)
        except ValueError:
            notes.append(f"{k}: '{raw[:20]}' is not a number, kept the default")
            continue
        if not math.isfinite(v):
            notes.append(f"{k}: must be a finite number, kept the default")
            continue
        c = min(hi, max(lo, v))
        if c != v:
            notes.append(f"{k}: {v:g} is outside {lo:g} to {hi:g}, used {c:g}")
        overrides[k] = c
    return overrides, notes


def rehearsal(q: dict) -> bytes:
    sp = q.get("spearhead", ["sea"])[0]
    tr = q.get("tariff", ["hold"])[0]
    sp = sp if sp in SPEARHEAD_MOVES else "sea"
    tr = tr if tr in TARIFF_MOVES else "hold"
    keys = list(RUN_LIMITS)
    overrides, notes = run_overrides(q)
    A = Assumptions(overrides)
    opts_sp = "".join(f"<option value='{k}' {'selected' if k == sp else ''}>{esc(v)}</option>" for k, v in SPEARHEAD_MOVES.items())
    opts_tr = "".join(f"<option value='{k}' {'selected' if k == tr else ''}>{esc(v)}</option>" for k, v in TARIFF_MOVES.items())
    inputs = "".join(f"<label title='{esc(k)}'>{esc(DEFAULTS[k].note)} ({esc(DEFAULTS[k].unit)})"
                     f"<input name='{k}' size='6' inputmode='decimal' value='{A[k]:g}'></label>" for k in keys)
    warn = "".join(f"<li>{esc(n)}</li>" for n in notes)
    form = f"""<form method="get" action="/run" class="runform"><label>Where the €6M goes<select name="spearhead">{opts_sp}</select></label>
<label>US tariff response<select name="tariff">{opts_tr}</select></label>{inputs}<button>Rehearse</button></form>
{f'<ul class="muted">{warn}</ul>' if warn else ''}"""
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
                  f"<td><b>{esc(b['name'])}</b><div class='muted'>{sp}<br>rehearsed: {esc(_world_name(b['rehearsed_in']))}</div></td>"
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


# ---------------------------------------------------------------- server
class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str = "text/html; charset=utf-8") -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        u = urlparse(self.path)
        q = parse_qs(u.query)
        try:
            if u.path == "/":
                self._send(200, dashboard())
            elif u.path == "/run":
                self._send(200, rehearsal(q))
            elif u.path == "/watch":
                self._send(200, watch_page(q))
            elif u.path == "/replay":
                self._send(200, replay_page())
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
                try:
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
        except Exception:  # keep the demo up: a plain page for the visitor, the detail to stderr (Maritime logs)
            import traceback
            traceback.print_exc(file=sys.stderr)
            self._send(500, page("Something went wrong", "<section><h2>Something went wrong</h2><p>This page hit an "
                                 "error. Try again, or go back to the <a href='/'>overview</a>.</p></section>"))

    def do_POST(self) -> None:
        u = urlparse(self.path)
        if u.path != "/chat":
            self._send(404, b'{"error": "not found"}', "application/json")
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = -1
        if n < 0 or n > CHAT_MAX_BYTES:
            self._send(413, b'{"error": "body must be at most 64 KB"}', "application/json")
            return
        secret = os.environ.get("CHAT_SECRET")  # set it on the agent and send it as X-Chat-Secret from the cron trigger
        if secret:
            import hmac
            if not hmac.compare_digest(self.headers.get("X-Chat-Secret", ""), secret):
                self._send(403, b'{"error": "forbidden"}', "application/json")
                return
        raw = self.rfile.read(n) if n else b"{}"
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
