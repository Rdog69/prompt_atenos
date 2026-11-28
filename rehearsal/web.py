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
DATA_DIR = "/data" if os.path.isdir("/data") else os.path.join(os.path.dirname(__file__), "runs")
SCHEDULES = [{"id": "signpost-check", "cron": "0 */6 * * *", "tz": "Europe/Helsinki",
              "prompt": "Run the signpost check", "enabled": True}]
WORLDS = {"tariffs stay": {2: ["incentive-plan", "fitter-3"]},
          "tariff deal": {2: ["incentive-plan", "fitter-3"], 3: ["tariff-deal"]}}

CSS = """
body{font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;margin:0;color:#1d2433;background:#f6f7f9}
header{background:#14213d;color:#fff;padding:18px 24px}header h1{margin:0;font-size:20px}header p{margin:4px 0 0;opacity:.8}
nav a{color:#fff;margin-right:16px;text-decoration:none;font-weight:600}main{max-width:1060px;margin:0 auto;padding:18px}
section{background:#fff;border:1px solid #e3e6eb;border-radius:10px;padding:16px 18px;margin:14px 0}
h2{font-size:17px;margin:0 0 10px}table{border-collapse:collapse;width:100%;font-size:14px}
td,th{border-bottom:1px solid #eef0f3;padding:6px 8px;text-align:left;vertical-align:top}th{color:#5a6478;font-weight:600}
.big{font-size:26px;font-weight:700}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.card{background:#f9fafb;border:1px solid #eef0f3;border-radius:8px;padding:10px 12px}.muted{color:#6b7385;font-size:13px}
.fired{color:#b42318;font-weight:700}.ok{color:#067647;font-weight:600}.tag{display:inline-block;padding:1px 7px;border-radius:9px;
background:#eef2ff;color:#3538cd;font-size:12px;margin-left:6px}.warn{background:#fffaeb;border-color:#fedf89}
form{display:flex;flex-wrap:wrap;gap:10px;align-items:end}label{font-size:13px;color:#5a6478;display:flex;flex-direction:column}
select,input{font:inherit;padding:5px 8px;border:1px solid #cfd4dc;border-radius:6px}button{font:inherit;padding:7px 14px;border:0;
border-radius:6px;background:#14213d;color:#fff;cursor:pointer}code{background:#f2f4f7;padding:1px 5px;border-radius:4px}
"""


def page(title: str, body: str) -> bytes:
    return f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head><body>
<header><h1>Vireon rehearsal: see the response before you move</h1>
<p>Atenos challenge · Prompt Strategy Hackathon · code owns the numbers, AI plays the actors</p>
<nav style="margin-top:8px"><a href="/">Dashboard</a><a href="/run">Rehearse a move</a><a href="/watch">Signpost watcher</a></nav></header>
<main>{body}</main></body></html>""".encode("utf-8")


def esc(x) -> str:
    return html.escape(str(x))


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
    body = f"""<section><h2>The decision on the table</h2>
<p>Vireon's leadership is about to commit the <b>€6M 2027 spearhead budget to Southeast Asia</b> while the <b>US tariff response</b>
(11 open orders, 4 customers asking for price protection) is still open. This tool rehearses both moves against the people
who will answer them (customers, the US distributor, rivals, a regulator, the plant, the sales organisation) over several
rounds, and turns what breaks into signposts with pre-agreed responses.</p>{cards}</section>
<section><h2>What would have to be true for Southeast Asia to beat the US</h2>
<p>Using only market sizes and margins from the data (plus labelled no-tariff assumptions): every euro spent in SEA must win at
least this many times the market-share points a euro wins in the US.</p>
<table><tr><th>P(US tariffs end)</th><th>Required SEA vs US effectiveness</th></tr>{ratio_rows}</table>
<p class="muted">The proposal never states this condition. It is the question leadership should answer before committing.</p></section>
<section><h2>Can Brno ship the US orders on time?</h2><table><tr><th>Brno capacity</th><th>Late orders</th><th>Worst slip</th></tr>{brno_rows}</table>
<p class="muted">Day-by-day schedule of the remaining assembly hours; order progress is a labelled assumption. The decision's own
tripwire is 400 h/week, and the register still says "armed, 410 h".</p></section>
<section><h2>What the rehearsal surfaces from the data ({len(issues)})</h2><table>{issue_rows}</table></section>
<section class="warn"><h2>Honesty notes</h2><p class="muted">Not a forecast: the brief asks to expose weaknesses, not to predict.
Euros, hours and thresholds are computed in code from the mock data. Numbers that are not in the data are labelled assumptions
(see <a href="/run">Rehearse a move</a>). The hosted page runs the rule-based actors (free); LLM actors run in the full tool.</p></section>"""
    return page("Vireon rehearsal", body)


# ---------------------------------------------------------------- rehearsal
def rehearsal(q: dict) -> bytes:
    sp = q.get("spearhead", ["sea"])[0]
    tr = q.get("tariff", ["targeted"])[0]
    sp = sp if sp in SPEARHEAD_MOVES else "sea"
    tr = tr if tr in TARIFF_MOVES else "targeted"
    keys = ["share_gain_pp_per_m_sea", "share_gain_pp_per_m_us", "us_gain_multiplier_no_tariff", "christmas_capacity_factor",
            "horizon_years", "us_relationship_loss_per_lost_account"]
    overrides = {}
    for k in keys:
        if q.get(k, [""])[0]:
            try:
                overrides[k] = float(q[k][0])
            except ValueError:
                pass
    A = Assumptions(overrides)
    opts_sp = "".join(f"<option value='{k}' {'selected' if k == sp else ''}>{esc(k)}</option>" for k in SPEARHEAD_MOVES)
    opts_tr = "".join(f"<option value='{k}' {'selected' if k == tr else ''}>{esc(k)}</option>" for k in TARIFF_MOVES)
    inputs = "".join(f"<label>{esc(k)}<input name='{k}' size='6' value='{A[k]:g}'></label>" for k in keys)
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
    body = (f"<section><h2>Rehearse a move</h2>{form}<p class='muted'>Value = equipment margin − overtime − service margin lost over the "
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
    steps = "".join(f"<a href='/watch?feed=1&asof={d}'>{d}</a> · " for d in ("2026-11-23", "2026-12-15", "2027-01-20", "2027-02-15"))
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
            elif u.path == "/api/watch":
                feed = q.get("feed", ["0"])[0] == "1"
                as_of = dt.date.fromisoformat(q["asof"][0]) if q.get("asof") else None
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
        except Exception as e:  # keep the demo up; show the error instead of dropping the connection
            self._send(500, page("Error", f"<section><h2>Error</h2><pre>{esc(repr(e))}</pre></section>"))

    def do_POST(self) -> None:
        u = urlparse(self.path)
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b"{}"
        if u.path != "/chat":
            self._send(404, b'{"error": "not found"}', "application/json")
            return
        try:
            msg = json.loads(raw or b"{}").get("message", "")
        except json.JSONDecodeError:
            msg = raw.decode("utf-8", "replace")
        m = re.search(r"(20\d\d-\d\d-\d\d)", msg or "")
        as_of = dt.date.fromisoformat(m.group(1)) if m else None
        feed = bool(re.search(r"scenario|feed|time.?leap", msg or "", re.I))
        res = watcher.check(W, as_of, feed)
        log_run(res, "chat")
        self._send(200, json.dumps({"response": watcher.summary_text(res)}).encode(), "application/json")

    def log_message(self, fmt, *args) -> None:
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))


def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    print(f"serving on 0.0.0.0:{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
