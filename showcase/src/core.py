"""Shared content sections, base CSS and interactions for every style. Styles restyle; content stays identical."""
import html
import json

E = lambda x: html.escape(str(x))
pct = lambda v: f"{v:.0%}"

NAV = [("move", "The move"), ("found", "What it found"), ("cast", "The cast"), ("watch", "Watcher"),
       ("bets", "Two bets"), ("breaks", "What breaks"), ("options", "Options"), ("decide", "Decide by"),
       ("trust", "Trust"), ("meeting", "The meeting")]

SHORT_OWNER = lambda o: (o.replace("President and Chief Executive Officer", "CEO").replace("Chief Commercial Officer", "CCO")
                         .replace("Chief Financial Officer", "CFO").replace("Chief Operating Officer", "COO")
                         .replace("Executive Vice President, Lifecycle Services", "EVP Services")
                         .replace("Demo presenter (sales director)", "Sales Director"))
BRANCH_CLS = {"on this branch": "on", "blind spot": "blind", "partly": "part", "not on it": "off"}


def default_wrap(sid, num, kicker, title, lede, inner):
    return (f'<section class="sec" id="{sid}" data-sec="{num}"><div class="in">'
            f'<div class="sec-head" data-reveal><span class="num">{num:02d}</span><span class="kick">{E(kicker)}</span>'
            f'<h2 data-scramble>{E(title)}</h2>{f"<p class=lede>{lede}</p>" if lede else ""}</div>{inner}</div></section>')


# ------------------------------------------------------------------ sections
def key_numbers(C):
    h = C["hero"]
    tiles = [("1", " reaction", f"breaks the proposal as drafted: the sales director answering the 2027 pay plan costs {h['drop']} of {h['base']}."),
             (str(round(h['cut'][0] / h['cut'][1] * 100)), "%", f"of {h['cut'][1]} live worlds: the AI sales director cuts Southeast Asia effort while the pay plan stays as drafted (second model: {C['haiku']['effort']['misaligned'][0]} of {C['haiku']['effort']['misaligned'][1]}). Realigned: 0."),
             (str(h['broken_us_hold'][0]), f"% · {C['haiku']['broken']['us:hold'][0]} of {C['haiku']['broken']['us:hold'][1]}", f"of live worlds fall 25% short with the €6M in the US and prices held, on two AI models. The SEA plan as drafted: {h['broken_drafted'][0]}% and {C['haiku']['broken']['sea:hold'][0]} of {C['haiku']['broken']['sea:hold'][1]}."),
             ("0", " tariff levels", "keep both of Vireon's decisions safe: the register bets the tariff stays below 10% and also at 12% or more.")]
    return '<div class="keys">' + "".join(
        f'<div class="key" data-reveal><div class="kn"><span data-count="{n}">{n}</span><span class="ku">{E(u)}</span></div><p>{E(t)}</p></div>'
        for n, u, t in tiles) + "</div>"


def move(C):
    h = C["hero"]
    steps = [("Choose a move", "€6M into Southeast Asia, and a response to the 15% US tariff."),
             ("Actors react", "11 US customers, Harbor Ridge, Tallgrass, the SEA rival and regulator, the sales director, the SEA team, Brno."),
             ("Update the world", "Code recomputes every euro, hour and date from Vireon's 31 files."),
             ("The company responds", "An AI CEO picks Vireon's response from options the code prices."),
             ("Next round", "Three rounds, Nov to Jan: surprises land and effects compound."),
             ("Compare", "Eight options, 800 + 150 live worlds on two models, what breaks each and what to agree first.")]
    facts = [("€520M", "revenue, 11 countries"), ("€6M", "2027 spearhead budget"), ("15%", "US duty since 1 Nov"),
             (h["open_us_orders"], "in 11 open US orders"), ("4", "customers asking for price protection")]
    return (f'<div class="facts">{"".join(f"<div class=fact data-reveal><b>{E(a)}</b><span>{E(b)}</span></div>" for a, b in facts)}</div>'
            f'<ol class="steps">{"".join(f"<li data-reveal><span class=sn>{i + 1}</span><b>{E(a)}</b><span>{E(b)}</span></li>" for i, (a, b) in enumerate(steps))}</ol>'
            '<p class="note">Atenos\'s own framework, step for step. What happens inside each step is the code and the AI below.</p>')


def effort_svg(C):
    rs = C["rounds"]
    W_, H_, L_, R_, T_, B_ = 640, 300, 44, 120, 30, 40
    x = lambda i: L_ + i * (W_ - L_ - R_) / (len(rs) - 1)
    y = lambda v: T_ + (1 - v) * (H_ - T_ - B_)
    out = [f'<line class="ax" x1="{L_}" x2="{W_ - R_}" y1="{y(v)}" y2="{y(v)}"/><text class="tk" x="{L_ - 8}" y="{y(v) + 4}" text-anchor="end">{v:.0%}</text>'
           for v in (0, .5, 1)]
    for key, cls, lab in (("effort", "s1", "SEA sales effort"), ("hiring", "s2", "SEA hiring")):
        pts = " ".join(f"{x(i):.0f},{y(r[key]):.0f}" for i, r in enumerate(rs))
        out.append(f'<polyline class="ln {cls}" points="{pts}"/>')
        for i, r in enumerate(rs):
            out.append(f'<circle class="pt {cls} rd rd{i + 1}" cx="{x(i):.0f}" cy="{y(r[key]):.0f}" r="5"/>'
                       f'<text class="pl {cls} rd rd{i + 1}" x="{x(i) + (10 if i < len(rs) - 1 else 12):.0f}" y="{y(r[key]) + (-10 if key == "effort" else 18):.0f}">{r[key]:.0%}</text>')
        out.append(f'<text class="lg {cls}" x="{x(len(rs) - 1) + 14:.0f}" y="{y(rs[-1][key]) + (4 if key == "effort" else 22):.0f}">{lab}</text>')
    for i, r in enumerate(rs):
        out.append(f'<text class="tk" x="{x(i):.0f}" y="{H_ - 12}" text-anchor="middle">Round {r["round"]}</text>')
    out.append(f'<line class="mark" x1="{x(1):.0f}" x2="{x(1):.0f}" y1="{T_ - 10}" y2="{H_ - B_}"/>')
    return f'<svg class="chart effort" viewBox="0 0 {W_} {H_}" role="img" aria-label="Sales effort and hiring in Southeast Asia over three rounds">{"".join(out)}</svg>'


def found(C):
    sd, rl, h = C["sales_director"], C["realign"], C["hero"]
    words = "".join(f"<span>{E(w)} </span>" for w in f"“{sd['sentence']}”".split())
    rounds = ""
    for r in C["rounds"]:
        chain = "".join(f"<li>{E(c)}</li>" for c in r["chain"][:6]) or "<li>no notable changes</li>"
        rounds += (f'<article class="round" data-round="{r["round"]}"><div class="rh"><b>Round {r["round"]}</b><span>{E(r["date"])}</span>'
                   f'<span class="val">value <b>€{r["value"] / 1e6:.2f}M</b></span></div>'
                   f'{f"<p class=rev>Surprises: {E(chr(44).join(r[chr(114)+chr(101)+chr(118)+chr(101)+chr(97)+chr(108)+chr(101)+chr(100)]))}</p>" if r["revealed"] else ""}'
                   f'<ul class="chain">{chain}</ul><p class="resp"><span>AI CEO</span>{E(r["response"])}</p></article>')
    vmap = {v["id"]: v for v in C["rounds"][1]["voices"]}
    voices = "".join(f'<figure class="voice" data-reveal><blockquote>“{E(vmap[k]["quote"])}”</blockquote><figcaption>{E(lab)}, round 2</figcaption></figure>'
                     for k, lab in (("sea_team", "The AI SEA team"), ("ceo", "The AI CEO")) if k in vmap)
    saw = (f'<div class="saw" data-reveal><div class="saw-h">What the sales director saw, rebuilt from the recorded run</div>'
           f'<p><b>In its round-2 prompt:</b> “{E(sd["passage"])}”</p>'
           f'<p><b>All its standing brief says about pay:</b> “{E(sd["brief"])}”</p>'
           f'<ul class="saw-facts"><li><b>{sd["found"]} of {sd["cited"]}</b> numbers it cited were in its prompt</li>'
           f'<li><b>{"Not" if not sd["round1"] else ""} in round 1:</b> the plan only appears in round 2</li>'
           f'<li><b>{len(sd["outside_never"])} outside actors</b> never saw the plan</li></ul></div>')
    grid = (f'<div class="g400" data-reveal><div class="g400-h"><div><b class="g400-n">{h["cut"][0]}</b> of <span class="g400-d">{h["cut"][1]}</span> live worlds: '
            f'<span class="g400-t">the sales director cuts SEA effort</span></div>'
            f'<div class="tog" role="group" aria-label="Pay plan"><button class="on" data-plan="drafted">Pay plan as drafted</button>'
            f'<button data-plan="aligned">Realigned</button></div></div>'
            f'<div class="g400-grid" data-cut="{h["cut"][0]}" data-n="{h["cut"][1]}" data-acut="{h["cut_aligned"][0]}" data-an="{h["cut_aligned"][1]}"></div>'
            f'<p class="note">Each cell is one recorded live world (Qwen 3.8 27B on the CSC Roihu supercomputer).</p></div>')
    hk = C["haiku"]
    facts = [("Necessary, not sufficient", f"realigned SEA still falls 25% short in {hk['broken']['sea_aligned:hold'][0]} of {hk['broken']['sea_aligned:hold'][1]} Haiku worlds: the AI CEO holds €1M back as a US reserve in {hk['reserve']['sea_aligned:hold'][0]} of {hk['reserve']['sea_aligned:hold'][1]}, the hedge the quick check warns against"),
             (f"{rl['never'][0]} of {rl['never'][1]}", f"worlds break if nobody ever realigns ({rl['may'][0]} of {rl['may'][1]} if the AI CEO may)"),
             (f"−{rl['never_cost']}%", f"median value if nobody realigns ({rl['may'][2]} → {rl['never'][2]})"),
             (rl["per_week"], "of SEA margin lost per week the drafted plan runs (effort only)")]
    return (f'<div class="pull" data-lit><p class="eyebrow">Found by the AI, not told to it</p><blockquote>{words}</blockquote>'
            f'<p class="who">The AI sales director, round 2 ({E(sd["date"])}), the moment the drafted 2027 pay plan is announced. '
            f'Southeast Asia effort falls to {sd["effort"]:.0%} of full.</p></div>'
            f'<div class="split"><div class="txt" data-reveal><h3>The proposal\'s own pay plan breaks it.</h3><p>Nobody told the AI '
            f'that the pay plan works against the spearhead: it read the plan and worked it out. The plan rewards US bookings, so the '
            f'sales director moves effort to the US, hiring in Southeast Asia stalls, and the AI CEO realigns the plan in round 2.</p></div></div>'
            f'<div class="stage"><div class="stage-l"><div class="stick">{effort_svg(C)}<div class="stage-val">Value now <b data-stage-val>€{C["rounds"][0]["value"] / 1e6:.2f}M</b></div></div></div>'
            f'<div class="stage-r">{rounds}</div></div>'
            f'<div class="voices">{voices}</div>{saw}{grid}'
            f'<div class="facts4">{"".join(f"<div class=f4 data-reveal><b>{E(a)}</b><span>{E(b)}</span></div>" for a, b in facts)}</div>')


def cast(C):
    vs = C["rounds"][1]["voices"]
    cards = "".join(
        f'<article class="actor {v["side"]}{" saw" if v["saw_plan"] else ""}" data-side="{v["side"]}" data-saw="{int(v["saw_plan"])}">'
        f'<div class="ah"><span class="ano">{i + 1:02d}</span><span class="aside">{v["side"]}</span></div>'
        f'<h4>{E(v["name"])}</h4><div class="arole">{E(v["role"])}</div><blockquote>“{E(v["quote"][:240])}”</blockquote>'
        f'{"<span class=apay>saw the pay plan</span>" if v["saw_plan"] else ""}</article>' for i, v in enumerate(vs))
    return (f'<div class="filt" role="group" aria-label="Filter actors"><button class="on" data-f="all">All {len(vs)}</button>'
            f'<button data-f="inside">Inside Vireon</button><button data-f="outside">Outside</button><button data-f="saw">Saw the pay plan</button></div>'
            f'<div class="cast-row">{cards}</div><p class="note">Round 2 of the recorded live run (Claude Haiku 5.5 plays every actor). '
            f'Each sees only what its role would see: outside actors get public moves, never internal plans.</p>')


def watch(C):
    w = C["watcher"]
    data = json.dumps(w["steps"])
    labels = ["23 Nov · today", "15 Dec", "20 Jan", "15 Feb"]
    ticks = "".join(f'<button class="wt{" on" if i == 0 else ""}" data-i="{i}">{E(l)}</button>' for i, l in enumerate(labels))
    resp = {b["name"]: b for b in w["now"] + w["after"]}
    rows = "".join(f'<div class="br" data-name="{E(n)}"><span class="bs"></span><div><b>{E(n)}</b><p>{E(resp[n]["consequence"])}</p>'
                   f'{f"<p class=bresp><span>Pre-agreed</span>{E(resp[n][chr(114)+chr(101)+chr(115)+chr(112)+chr(111)+chr(110)+chr(115)+chr(101)])}</p>" if resp[n]["response"] else ""}</div></div>'
                   for n in [b["name"] for b in w["now"]])
    return (f'<div class="watch" data-steps=\'{E(data)}\'><div class="wtrack"><input type="range" min="0" max="3" step="1" value="0" aria-label="Date">'
            f'<div class="wticks">{ticks}</div></div><div class="wstat"><span class="wdate">23 Nov 2026</span><span class="wfired"></span></div>'
            f'<div class="branches">{rows}</div></div>'
            f'<p class="note">Rehearse once, recognise the branch later. The watcher re-reads every instrument from the data every 6 hours on '
            f'Maritime; later dates use the case\'s scenario feed. “Blind spot” = a rehearsed branch no instrument in the register can see.</p>')


def bets(C):
    rg = C["register"]
    rows = "".join(f'<div class="rc"><span>{E(r["statement"])}</span><em>{E(SHORT_OWNER(r["owner"]))}</em></div>' for r in rg["sample"])
    return (f'<div class="bets"><div class="bet-viz" data-reveal><div class="bet-q">US tariff on Vireon\'s equipment: <b class="bet-v">15%</b> '
            f'<span class="bet-today">(today)</span></div><input class="bet-r" type="range" min="0" max="20" step="0.5" value="15" aria-label="Tariff level">'
            f'<div class="bet-bar"><div class="zone a">0–10%: “stays below 10%” holds</div><div class="zone gap" title="10–12%: neither assumption holds"></div>'
            f'<div class="zone b">12%+: “stays high” holds</div></div>'
            f'<div class="bet-dec"><div class="dec da"><b>Hold US list prices</b><span class="st"></span></div>'
            f'<div class="dec db"><b>Put €6M into Southeast Asia</b><span class="st"></span></div></div>'
            f'<p class="bet-say">At any tariff level, at most one of the two decisions is safe.</p></div>'
            f'<div class="receipt" data-reveal><div class="rh2">DECISION REGISTER · NEW ROWS</div><div class="rbody">{rows}</div>'
            f'<div class="rtot"><span>{rg["assumptions"]} assumptions</span><span>{rg["instruments"]} instruments</span></div>'
            f'<p>In Atenos\'s own CSV columns: each assumption has an owner, each instrument has holding / weakened / not-holding bands.</p></div></div>')


def breaks(C):
    hm = C["heatmap"]
    head = "".join(f"<th>{E(l)}</th>" for _, l in hm["cols"])
    body = ""
    for r, rl in hm["rows"]:
        cells = ""
        for c, _ in hm["cols"]:
            v = hm["cells"].get(f"{r}:{c}")
            if not v:
                cells += "<td>–</td>"; continue
            lvl = 0 if v[0] < 10 else 1 if v[0] < 25 else 2 if v[0] < 50 else 3 if v[0] < 75 else 4 if v[0] < 90 else 5
            cells += (f'<td class="hc l{lvl}{" prop" if (r, c) == ("sea", "hold") else ""}" title="{v[0]}% (range {v[1]}–{v[2]}%)">'
                      f'<b data-count="{v[0]}">{v[0]}</b>%<i>{v[1]}–{v[2]}</i></td>')
        body += f"<tr><th>{E(rl)}</th>{cells}</tr>"
    return (f'<div class="heat" data-reveal><table><tr><td></td>{head}</tr>{body}</table></div>'
            f'<p class="note">Share of live worlds where the plan falls 25% short of its value if nobody reacts (Qwen, 50 live rehearsals per cell). '
            f'outlined: the proposal as drafted. Holding US prices beats any surcharge in every row.</p>')


def options(C):
    rows = ""
    for o in C["options"]:
        live = f'{o["live"][0]}%' if o["live"] else "–"
        d = "> 4" if o["distance"] is None else o["distance"]
        rows += (f'<tr data-reveal><td><b>{E(o["label"])}</b><small>Weakest point: {E(o["weak"])}</small></td>'
                 f'<td class="dn">{d}</td><td class="lv"><span class="bar" style="--w:{o["live"][0] if o["live"] else 0}%"></span>{live}</td>'
                 f'<td>{o["quick"]:.0%}</td><td>€{o["value"] / 1e6:.2f}M</td></tr>')
    st = ""
    lab = {f'{o["plan"]}': o["label"] for o in C["options"]}
    for p in C["strengthened"]:
        a, s = p["as_drafted"], p["strengthened"]
        lev = " + ".join({"realign": "realign the pay plan", "us_reserve": "€1M US option", "overtime": "Brno overtime"}.get(x, x) for x in s["levers"]) or "nothing helps"
        st += f'<li><b>{E(lab.get(p["plan"], p["plan"]))}</b><span>{a["broken"]:.0%} → {s["broken"]:.0%}</span><em>{E(lev)}</em></li>'
    return (f'<div class="opts"><table><tr><th>Option</th><th>Things that must go wrong</th><th>Falls short live</th><th>Quick check</th><th>Value if nobody reacts</th></tr>{rows}</table></div>'
            f'<div class="harden" data-reveal><h3>The strongest version of each plan</h3><p>Realigning the pay plan is the only response in the '
            f'strongest version of any plan. Holding €1M as a US option makes the realigned SEA plans more fragile; overtime never helps.</p>'
            f'<ul>{st}</ul><p class="note">Quick-check percentages: every combination of up to 4 reactions, no mid-course response.</p></div>')


def decide(C):
    dated = [d for d in C["decisions"] if d["date"] not in (None, "None") and not d["label"]]
    loose = [d for d in C["decisions"] if d["date"] not in (None, "None") and d["label"]]
    trig = [d for d in C["decisions"] if d["date"] in (None, "None")]
    import datetime as dt
    t0, t1 = dt.date(2026, 11, 23), dt.date(2027, 1, 6)
    pos = lambda s: (dt.date.fromisoformat(s) - t0).days / (t1 - t0).days * 100
    dots = "".join(f'<div class="tdot{" first" if i == 0 else ""}" style="--x:{pos(d["date"]):.1f}%"><span class="td">{dt.date.fromisoformat(d["date"]):%d %b}</span>'
                   f'<span class="tl">{E(d["decide"].replace("Renewal terms for ", "Renewal: ").split(" (")[0])}</span></div>' for i, d in enumerate(sorted(dated, key=lambda d: d["date"])))
    xmas = f'<div class="txmas" style="--a:{pos("2026-12-21"):.1f}%;--b:{pos("2027-01-03"):.1f}%"><span>Christmas: Brno at 58%</span></div>'
    cards = "".join(f'<div class="dcard" data-reveal><span class="dw">{E(d["label"] or d["date"])}</span><b>{E(d["decide"])}</b>'
                    f'<em>{E(SHORT_OWNER(d["owner"]))}</em><p>{E(d["why"][:220])}</p></div>' for d in sorted(dated, key=lambda d: d["date"]) + loose)
    trg = "".join(f'<li><span>When</span><b>{E(d["label"])}</b><em>{E(d["decide"])} · {E(SHORT_OWNER(d["owner"]))}</em></li>' for d in trig)
    return (f'<div class="tline" data-reveal><div class="tbar"></div><div class="ttoday">Today, 23 Nov</div>{xmas}{dots}</div>'
            f'<div class="dcards">{cards}</div><h3 class="trg-h">Triggers that reopen a decision</h3><ul class="trg">{trg}</ul>')


def trust(C):
    tiles = [("3 of 3", "outcome directions right when the actors rehearsed the case's (synthetic) 2025 surcharge, using only data from before it."),
             ("7.7 → 15–16", "of 18 problems hidden in the case data: a plain AI reading every file, then our analysis plus a fresh-eyes pass."),
             ("4 of 4", "new problems hidden in a copy of the data were found, in every run."),
             ("98%", "of the numbers the AI actors cite match the data or a shown calculation (a numeric check, not attribution).")]
    return (f'<div class="misses"><div class="miss" data-reveal><span class="mt">Miss</span><b>The AI rivals held prices</b><p>Replaying 2025, '
            f'the real rivals raised theirs 1.5 points.</p></div><div class="miss" data-reveal><span class="mt">Miss</span><b>Water utilities came out '
            f'too price-sensitive</b><p>The AI customers reacted to price more than the real ones did.</p></div><div class="miss" data-reveal>'
            f'<span class="mt">Model-dependent</span><b>The AI regulator</b><p>It behaves differently in two models, so the tool asks leadership a '
            f'question instead: how much SEA growth goes through public tenders?</p></div></div>'
            f'<div class="tiles">{"".join(f"<div class=tile data-reveal><b>{E(a)}</b><p>{E(b)}</p></div>" for a, b in tiles)}</div>'
            f'<p class="depth">Code computes every euro, hour and date; the AI only chooses how each actor reacts. Depth: 800 live worlds on '
            f'CSC Roihu plus a 150-world rerun on Claude Haiku 5.5 (what replicates and what does not is published), 134 automated checks, a backtest with a leakage guard.</p>')


def meeting(C):
    pr = "".join(f'<div class="pre" data-reveal><b>{E(SHORT_OWNER(p["person"]))}</b><p>{E(p["question"])}</p></div>' for p in C["prereads"])
    opp = "".join(f'<li><b>{E(o["title"])}.</b> {E(o["evidence"][:200])}</li>' for o in C["opportunities"])
    return (f'<div class="memo-cta" data-reveal><div><h3>Take one page into the meeting.</h3><p>The decision memo: what the rehearsal supports, '
            f'decide-by dates with owners, what to agree today and when it fires, the three easiest ways the proposal breaks, each '
            f'executive\'s question, and the caveats.</p></div><a class="btn" href="#">Open the decision memo</a></div>'
            f'<h3 class="pre-h">The one question only each executive can answer</h3><div class="pres">{pr}</div>'
            f'<h3 class="pre-h">Opportunities the rehearsal found</h3><ul class="opp">{opp}</ul>')


SECTIONS = [("move", "The move", "Two decisions, one budget, three months.", "Vireon is about to put its €6M 2027 spearhead budget into Southeast Asia while the 15% US tariff response is still open.", move),
            ("found", "Standout 1", "The AI found an inside problem nobody told it about.", "", found),
            ("cast", "The cast", "Eighteen actors and an AI CEO, in their own words.", "Every reply from round 2, the round the pay plan lands. Filter by who could see what.", cast),
            ("watch", "Standout 2", "The watcher recognises the branch.", "Drag the date. On the 15 Feb time leap the watcher flips from “Tariffs stay high” to “Tariff deal lands”, and the pay plan stays a blind spot.", watch),
            ("bets", "Standout 4", "One register that bets both ways.", "Vireon's register assumes the tariff stays below 10% for one decision and at 12% or more for the other. Move the tariff.", bets),
            ("breaks", "What breaks", "What breaks, and how often.", "Each cell is 50 live rehearsals in which customers, rivals, the distributor and Vireon's own people react round after round.", breaks),
            ("options", "Step 6", "The options compared, and how to strengthen each.", "The value assumes nobody reacts. Realigning the pay plan changes what happens when they do, so read the breaks, not the euros.", options),
            ("decide", "Decision points", "What to decide, and by when.", "The first deadline is a week away: the first US order ships on 30 November, to a customer that asked for price protection.", decide),
            ("trust", "Standout 3", "Where our AI was wrong, and why we still trust it.", "The misses first.", trust),
            ("meeting", "Standout 5", "How a leadership team uses it.", "Before the meeting a one-page pre-read each; in the meeting one memo; after it, new rows for the register and a watcher on them.", meeting)]


def body(C, wrap=default_wrap):
    return "".join(wrap(sid, i + 1, k, t, l, fn(C)) for i, (sid, k, t, l, fn) in enumerate(SECTIONS))


# ------------------------------------------------------------------ base CSS: layout and mechanics; styles set the look
BASE_CSS = r"""
*{box-sizing:border-box}html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font-family:var(--body);font-size:17px;line-height:1.5;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:inherit}button{font:inherit;color:inherit;cursor:pointer}
h1,h2,h3,h4{font-family:var(--display);font-weight:var(--dw,700);margin:0;text-wrap:balance;line-height:1.05}
p{margin:0}
.in{max-width:var(--maxw,1200px);margin:0 auto;padding:0 max(24px,4vw)}
.nav{position:fixed;top:0;left:0;right:0;z-index:50;display:flex;align-items:center;gap:22px;height:60px;padding:0 max(24px,4vw);transition:background .3s,transform .4s}
.nav .brand{white-space:nowrap;font-family:var(--display);font-weight:var(--dw,700);font-size:20px;text-decoration:none;margin-right:auto;letter-spacing:-.01em}
.nav .links{display:flex;gap:18px;font-size:13px}.nav .links a{text-decoration:none;opacity:.7;white-space:nowrap}.nav .links a.on,.nav .links a:hover{opacity:1}
.nav .cta{white-space:nowrap;font-size:13px;text-decoration:none;padding:9px 16px;border:1px solid currentColor;border-radius:var(--r,999px)}
.prog{position:fixed;left:0;top:0;height:2px;width:0;background:var(--accent);z-index:60}
.sec{position:relative;padding:var(--secpad,140px) 0;z-index:2}
.sec-head{margin-bottom:56px;max-width:900px}.sec-head .num{font-family:var(--mono);font-size:13px;margin-right:14px;color:var(--accent)}
.sec-head .kick{font-family:var(--mono);font-size:13px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
.sec-head h2{font-size:var(--h2,clamp(38px,5.4vw,76px));margin:18px 0 0;letter-spacing:var(--h2ls,-.02em)}
.lede{font-size:clamp(18px,1.6vw,22px);color:var(--muted);margin-top:22px;max-width:760px;line-height:1.45}
.note{font-size:13.5px;color:var(--muted);margin-top:18px;max-width:820px}
[data-reveal]{opacity:0;transform:translateY(24px);transition:opacity .8s cubic-bezier(.2,.7,.2,1),transform .8s cubic-bezier(.2,.7,.2,1)}
[data-reveal].in-v{opacity:1;transform:none}
.keys{display:grid;grid-template-columns:repeat(4,1fr);gap:var(--gap,28px)}
.key .kn{font-family:var(--display);font-weight:var(--dw,700);font-size:clamp(40px,4.4vw,64px);line-height:1;letter-spacing:-.03em}
.key .kn{white-space:nowrap}.key .ku{font-size:.5em;letter-spacing:-.01em}.key p{font-size:14.5px;color:var(--muted);margin-top:12px}
.facts{display:grid;grid-template-columns:repeat(5,1fr);gap:var(--gap,20px);margin-bottom:64px}
.fact b{display:block;font-family:var(--display);font-size:clamp(28px,3vw,44px);line-height:1;letter-spacing:-.02em}.fact span{font-size:14px;color:var(--muted)}
.steps{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:var(--gap,20px)}
.steps li{padding:24px;background:var(--card);border:1px solid var(--line);border-radius:var(--r2,16px);display:flex;flex-direction:column;gap:8px}
.steps .sn{font-family:var(--mono);color:var(--accent);font-size:13px}.steps b{font-size:19px;font-family:var(--display)}.steps li span:last-child{color:var(--muted);font-size:15px}
.pull{margin-bottom:90px}.eyebrow{font-family:var(--mono);font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--accent);margin-bottom:22px}
.pull blockquote{margin:0;font-family:var(--display);font-weight:var(--dw,700);font-size:clamp(40px,6.2vw,104px);line-height:1.02;letter-spacing:-.03em}
.pull blockquote span{opacity:.16;transition:opacity .35s}.pull blockquote span.lit{opacity:1}
.who{margin-top:26px;color:var(--muted);max-width:720px}
.split h3{font-size:clamp(28px,3vw,42px);margin-bottom:16px}.split p{max-width:760px;font-size:19px;color:var(--muted)}
.stage{display:grid;grid-template-columns:1.1fr 1fr;gap:56px;margin:70px 0}
.stick{position:sticky;top:110px}.stage-val{margin-top:14px;font-family:var(--mono);font-size:14px;color:var(--muted)}.stage-val b{color:var(--fg);font-size:22px;margin-left:8px}
.round{min-height:62vh;padding:28px;border:1px solid var(--line);border-radius:var(--r2,16px);background:var(--card);margin-bottom:28px;opacity:.35;transition:opacity .5s}
.round.act{opacity:1}.rh{display:flex;gap:14px;align-items:baseline;font-family:var(--mono);font-size:14px;margin-bottom:14px}.rh b{font-family:var(--display);font-size:24px}
.rh .val{margin-left:auto;color:var(--muted)}.rh .val b{font-size:16px;color:var(--fg)}
.rev{font-size:14px;color:var(--accent);margin-bottom:10px}.chain{padding-left:18px;margin:0 0 16px;font-size:15.5px}.chain li{margin:6px 0}
.resp{border-top:1px solid var(--line);padding-top:14px;font-size:16px}.resp span{display:block;font-family:var(--mono);font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin-bottom:4px}
.chart{width:100%;height:auto;overflow:visible}.chart .ax{stroke:var(--line);stroke-width:1}.chart .tk,.chart .lg,.chart .pl{fill:var(--muted);font:12px var(--mono)}
.chart .ln{fill:none;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}.chart .s1{stroke:var(--accent)}.chart .s2{stroke:var(--accent2)}
.chart circle.s1{fill:var(--accent)}.chart circle.s2{fill:var(--accent2)}.chart text.s1{fill:var(--accent)}.chart text.s2{fill:var(--accent2)}
.chart .rd{opacity:.25;transition:opacity .4s}.chart .rd.on{opacity:1}.chart .mark{stroke:var(--muted);stroke-dasharray:4 5}
.voices{display:grid;grid-template-columns:1fr 1fr;gap:var(--gap,24px);margin:20px 0 28px}
.voice{margin:0;padding:28px;background:var(--card);border:1px solid var(--line);border-radius:var(--r2,16px)}.voice blockquote{margin:0;font-size:21px;line-height:1.35;font-family:var(--display);font-weight:var(--qw,500)}
.voice figcaption{margin-top:14px;font-family:var(--mono);font-size:12.5px;color:var(--muted)}
.saw{padding:28px;border:1px solid var(--line);border-left:3px solid var(--accent);background:var(--card);border-radius:var(--r2,16px);font-size:15.5px}
.saw-h{font-family:var(--mono);font-size:12.5px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin-bottom:12px}.saw p{margin-bottom:12px}
.saw-facts{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;list-style:none;padding:0;margin:18px 0 0}.saw-facts li{font-size:14px;color:var(--muted)}.saw-facts b{display:block;color:var(--fg);font-size:18px}
.g400{margin:64px 0}.g400-h{display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;align-items:end;margin-bottom:20px;font-size:20px}
.g400-n{font-family:var(--display);font-size:56px;line-height:1;color:var(--accent)}
.tog,.filt{display:inline-flex;gap:4px;padding:4px;border:1px solid var(--line);border-radius:var(--r,999px)}
.tog button,.filt button{border:0;background:none;padding:8px 14px;border-radius:var(--r,999px);font-size:13.5px;opacity:.7}
.tog button.on,.filt button.on{background:var(--fg);color:var(--bg);opacity:1}
.g400-grid{display:grid;grid-template-columns:repeat(40,1fr);gap:3px}
.g400-grid i{aspect-ratio:1;background:var(--cell,rgba(127,127,127,.18));border-radius:var(--cr,2px);transition:background .25s,transform .25s}
.g400-grid i.cut{background:var(--accent)}.g400-grid i.none{opacity:0}
.facts4{display:grid;grid-template-columns:repeat(4,1fr);gap:var(--gap,24px)}.f4 b{display:block;font-family:var(--display);font-size:clamp(26px,2.6vw,38px);letter-spacing:-.02em}.f4 span{font-size:14px;color:var(--muted)}
.filt{margin-bottom:26px}
.cast-row{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(300px,22%);gap:var(--gap,18px);overflow-x:auto;padding-bottom:18px;scroll-snap-type:x mandatory}
.actor{scroll-snap-align:start;padding:22px;background:var(--card);border:1px solid var(--line);border-radius:var(--r2,16px);display:flex;flex-direction:column;gap:8px;transition:opacity .3s}
.actor.dim{opacity:.18}.ah{display:flex;justify-content:space-between;font-family:var(--mono);font-size:12px;color:var(--muted);text-transform:uppercase}
.actor.inside .aside{color:var(--accent)}.actor h4{font-size:20px}.arole{font-size:13px;color:var(--muted)}.actor blockquote{margin:8px 0 0;font-size:15px;line-height:1.45}
.apay{align-self:flex-start;margin-top:auto;font-family:var(--mono);font-size:11.5px;padding:4px 9px;border:1px solid var(--accent);color:var(--accent);border-radius:var(--r,999px)}
.wtrack{position:relative;margin-bottom:30px}.wtrack input{width:100%;accent-color:var(--accent)}
.wticks{display:flex;justify-content:space-between;margin-top:10px}.wt{border:0;background:none;font-family:var(--mono);font-size:13px;opacity:.55}.wt.on{opacity:1;color:var(--accent)}
.wstat{display:flex;gap:18px;align-items:baseline;margin-bottom:22px}.wdate{font-family:var(--display);font-size:clamp(30px,3.4vw,52px);letter-spacing:-.02em}.wfired{font-family:var(--mono);font-size:13px;color:var(--muted)}
.branches{display:grid;gap:12px}.br{display:grid;grid-template-columns:150px 1fr;gap:22px;padding:22px;border:1px solid var(--line);border-radius:var(--r2,16px);background:var(--card);transition:all .4s}
.br .bs{font-family:var(--mono);font-size:12.5px;text-transform:uppercase;letter-spacing:.06em;align-self:start;padding:6px 10px;border-radius:var(--r,999px);border:1px solid var(--line);text-align:center}
.br b{font-size:19px;font-family:var(--display)}.br p{font-size:14.5px;color:var(--muted);margin-top:6px}.bresp span{font-family:var(--mono);font-size:11.5px;text-transform:uppercase;margin-right:8px;color:var(--fg)}
.br.on{border-color:var(--accent)}.br.on .bs{background:var(--accent);color:var(--onaccent,#fff);border-color:var(--accent)}
.br.blind .bs{border-color:var(--warn);color:var(--warn);border-style:dashed}.br.part .bs{border-style:dashed}.br.off{opacity:.45}.br.flip{animation:flip .9s}
@keyframes flip{0%{transform:scale(1)}30%{transform:scale(1.015)}100%{transform:none}}
.bets{display:grid;grid-template-columns:1.4fr 1fr;gap:48px;align-items:start}
.bet-viz{padding:32px;border:1px solid var(--line);border-radius:var(--r2,16px);background:var(--card)}
.bet-q{font-size:18px;margin-bottom:18px}.bet-v{font-family:var(--display);font-size:44px;margin:0 6px;color:var(--accent)}.bet-today{color:var(--muted);font-size:14px}
.bet-r{width:100%;accent-color:var(--accent)}
.bet-bar{display:grid;grid-template-columns:50% 10% 40%;margin:10px 0 26px;font-size:12.5px;font-family:var(--mono)}
.zone{padding:12px 10px;border:1px solid var(--line)}.zone.a{border-right:0}.zone.gap{text-align:center;color:var(--muted);background:repeating-linear-gradient(45deg,transparent 0 6px,rgba(127,127,127,.15) 6px 8px)}.zone.b{border-left:0}
.bet-dec{display:grid;grid-template-columns:1fr 1fr;gap:14px}.dec{padding:18px;border:1px solid var(--line);border-radius:var(--r2,12px);display:flex;flex-direction:column;gap:8px;transition:all .3s}
.dec .st{font-family:var(--mono);font-size:13px;text-transform:uppercase}.dec.ok{border-color:var(--ok)}.dec.ok .st{color:var(--ok)}.dec.no .st{color:var(--warn)}.dec.no{opacity:.75}
.bet-say{margin-top:22px;font-family:var(--display);font-size:22px}
.receipt{background:var(--paper,#f4f1ea);color:#141414;padding:26px 24px 22px;font-family:var(--mono);font-size:12.5px;box-shadow:0 30px 60px rgba(0,0,0,.25);
 -webkit-mask:linear-gradient(#000,#000) top/100% calc(100% - 10px) no-repeat,radial-gradient(circle at 6px 0,transparent 6px,#000 6.5px) bottom/12px 10px repeat-x}
.rh2{letter-spacing:.14em;border-bottom:1px dashed #555;padding-bottom:10px;margin-bottom:10px}
.rc{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px dashed #bbb;opacity:0;transform:translateY(-8px);transition:all .4s}.rc.p{opacity:1;transform:none}.rc em{font-style:normal;white-space:nowrap;color:#555}
.rtot{display:flex;justify-content:space-between;font-weight:700;margin:14px 0 10px;font-size:14px}.receipt p{color:#444}
.heat{overflow-x:auto}.heat table{width:100%;border-collapse:separate;border-spacing:6px;min-width:720px}
.heat th{font-size:14px;font-weight:500;text-align:left;color:var(--muted);padding:6px}.heat tr th{max-width:220px}
.hc{text-align:center;padding:22px 8px;border-radius:var(--r3,10px);font-family:var(--display);font-size:30px;position:relative}
.hc i{display:block;font:12px var(--mono);font-style:normal;opacity:.7;margin-top:4px}.hc.prop{outline:3px solid var(--fg);outline-offset:-3px}
.hc.l0{background:var(--h0)}.hc.l1{background:var(--h1)}.hc.l2{background:var(--h2c)}.hc.l3{background:var(--h3);color:var(--hon,#fff)}.hc.l4{background:var(--h4);color:var(--hon,#fff)}.hc.l5{background:var(--h5);color:var(--hon,#fff)}
.opts{overflow-x:auto}.opts table{width:100%;border-collapse:collapse;min-width:820px}.opts th{font-family:var(--mono);font-size:12px;font-weight:500;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);text-align:left;padding:12px 12px 12px 0;border-bottom:1px solid var(--line)}
.opts td{padding:18px 12px 18px 0;border-bottom:1px solid var(--line);vertical-align:top;font-variant-numeric:tabular-nums}.opts td small{display:block;color:var(--muted);font-size:13px;margin-top:6px}
.opts .dn{font-family:var(--display);font-size:26px}.opts .lv{min-width:150px}.opts .bar{display:block;height:6px;width:var(--w);background:var(--accent);border-radius:3px;margin-bottom:6px}
.harden{margin-top:56px;padding:32px;border:1px solid var(--line);border-radius:var(--r2,16px);background:var(--card)}.harden h3{font-size:28px;margin-bottom:12px}.harden>p{color:var(--muted)}
.harden ul{list-style:none;padding:0;margin:22px 0 0;display:grid;gap:10px}.harden li{display:grid;grid-template-columns:1fr 130px 220px;gap:16px;padding:12px 0;border-bottom:1px solid var(--line);font-size:15px}
.harden li span{font-family:var(--mono)}.harden li em{font-style:normal;color:var(--accent)}
.tline{position:relative;height:170px;margin:30px 0 50px}.tbar{position:absolute;left:0;right:0;top:85px;height:2px;background:var(--line)}
.ttoday{position:absolute;left:0;top:96px;font-family:var(--mono);font-size:12px;color:var(--muted)}
.txmas{position:absolute;left:var(--a);width:calc(var(--b) - var(--a));top:60px;height:52px;background:rgba(127,127,127,.12);border-radius:8px}.txmas span{position:absolute;bottom:-22px;left:0;font:12px var(--mono);color:var(--muted);white-space:nowrap}
.tdot{position:absolute;left:var(--x);top:78px;transform:translateX(-50%);width:16px;height:16px;border-radius:50%;background:var(--accent2);border:3px solid var(--bg)}
.tdot.first{background:var(--accent)}.tdot .td,.tdot .tl{position:absolute;left:50%;transform:translateX(-50%);white-space:nowrap;font-size:13px}
.tdot .td{bottom:30px;font-weight:700;font-family:var(--mono)}.tdot .tl{bottom:48px;color:var(--muted)}.tdot:nth-child(even) .td{bottom:auto;top:28px}.tdot:nth-child(even) .tl{bottom:auto;top:46px}
.dcards{display:grid;grid-template-columns:repeat(3,1fr);gap:var(--gap,18px)}.dcard{padding:22px;background:var(--card);border:1px solid var(--line);border-radius:var(--r2,16px);display:flex;flex-direction:column;gap:6px}
.dw{font-family:var(--mono);font-size:12.5px;color:var(--accent)}.dcard b{font-size:18px;font-family:var(--display)}.dcard em{font-style:normal;font-size:13.5px}.dcard p{font-size:14px;color:var(--muted)}
.trg-h,.pre-h{font-size:24px;margin:56px 0 18px}.trg{list-style:none;padding:0;margin:0}.trg li{display:grid;grid-template-columns:70px 1fr 1fr;gap:16px;padding:16px 0;border-bottom:1px solid var(--line)}
.trg span{font-family:var(--mono);font-size:12px;text-transform:uppercase;color:var(--accent)}.trg em{font-style:normal;color:var(--muted)}
.misses{display:grid;grid-template-columns:repeat(3,1fr);gap:var(--gap,18px);margin-bottom:40px}.miss{padding:26px;border:1px solid var(--warn);border-radius:var(--r2,16px)}
.mt{font-family:var(--mono);font-size:12px;text-transform:uppercase;letter-spacing:.1em;color:var(--warn)}.miss b{display:block;font-size:22px;font-family:var(--display);margin:10px 0}.miss p{color:var(--muted);font-size:15px}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:var(--gap,18px)}.tile b{display:block;font-family:var(--display);font-size:clamp(26px,2.4vw,38px);letter-spacing:-.02em;white-space:nowrap}.tile p{font-size:14px;color:var(--muted);margin-top:8px}
.depth{margin-top:44px;font-family:var(--mono);font-size:13px;color:var(--muted);max-width:900px}
.memo-cta{display:flex;gap:40px;align-items:center;justify-content:space-between;padding:40px;border-radius:var(--r2,20px);background:var(--accent);color:var(--onaccent,#fff)}
.memo-cta h3{font-size:clamp(28px,3vw,44px);margin-bottom:10px}.memo-cta p{max-width:640px;opacity:.85}
.btn{display:inline-block;padding:14px 22px;border-radius:var(--r,999px);background:var(--fg);color:var(--bg);text-decoration:none;font-weight:600;white-space:nowrap}
.memo-cta .btn{background:var(--onaccent,#fff);color:var(--accent)}
.pres{display:grid;grid-template-columns:repeat(3,1fr);gap:var(--gap,18px)}.pre{padding:22px;border:1px solid var(--line);border-radius:var(--r2,16px);background:var(--card)}.pre b{font-family:var(--display);font-size:17px}.pre p{margin-top:8px;font-size:15px;color:var(--muted)}
.opp{padding-left:20px}.opp li{margin:10px 0;color:var(--muted)}.opp b{color:var(--fg)}
.foot{position:relative;z-index:2;padding:80px 0 50px;border-top:1px solid var(--line);font-size:13px;color:var(--muted)}.foot .in{display:flex;justify-content:space-between;gap:30px;flex-wrap:wrap}
@media (max-width:900px){.keys,.facts4,.tiles{grid-template-columns:1fr 1fr}.facts{grid-template-columns:1fr 1fr}.steps,.dcards,.pres,.misses,.voices{grid-template-columns:1fr}
.stage,.bets{grid-template-columns:1fr}.stick{position:static}.round{min-height:0}.nav .links{display:none}.br{grid-template-columns:1fr}.saw-facts{grid-template-columns:1fr}
.harden li{grid-template-columns:1fr}.g400-grid{grid-template-columns:repeat(20,1fr)}.cast-row{grid-auto-columns:80%}.memo-cta{flex-direction:column;align-items:flex-start}.trg li{grid-template-columns:1fr}
.tline{display:none}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important;scroll-behavior:auto!important}[data-reveal]{opacity:1;transform:none}.pull blockquote span{opacity:1}}
"""

# ------------------------------------------------------------------ interactions
JS = r"""
(function(){
const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in-v');io.unobserve(e.target);}}),{threshold:.15});
document.querySelectorAll('[data-reveal]').forEach(el=>io.observe(el));
// counters
const cio=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;const el=e.target,to=+el.dataset.count;cio.unobserve(el);
 if(rm||!isFinite(to)){el.textContent=to;return;}let t0=null;const step=t=>{t0=t0||t;const k=Math.min(1,(t-t0)/1100);el.textContent=Math.round(to*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(step);};requestAnimationFrame(step);}),{threshold:.6});
document.querySelectorAll('[data-count]').forEach(el=>cio.observe(el));
// scramble headings
const glyph='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#%&*';
const sio=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting||rm||!document.body.classList.contains('scramble'))return;sio.unobserve(e.target);
 const el=e.target,txt=el.textContent;let f=0;const tot=26;const run=()=>{el.textContent=txt.split('').map((c,i)=>c===' '||i<(f/tot)*txt.length?c:glyph[(Math.random()*glyph.length)|0]).join('');if(++f<=tot)setTimeout(run,32);else el.textContent=txt;};run();}),{threshold:.5});
document.querySelectorAll('[data-scramble]').forEach(el=>sio.observe(el));
// progress bar, nav state
const prog=document.querySelector('.prog'),nav=document.querySelector('.nav'),links=[...document.querySelectorAll('.nav .links a')];
const secs=[...document.querySelectorAll('.sec')];
function onScroll(){const h=document.documentElement;if(prog)prog.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight)*100)+'%';
 if(nav)nav.classList.toggle('solid',h.scrollTop>40);
 let cur=null;secs.forEach(s=>{if(s.getBoundingClientRect().top<innerHeight*.4)cur=s;});
 links.forEach(a=>a.classList.toggle('on',cur&&a.getAttribute('href')==='#'+cur.id));
 document.body.dataset.sec=cur?cur.id:'top';
 // lit quote
 document.querySelectorAll('[data-lit]').forEach(q=>{const r=q.getBoundingClientRect();const p=Math.min(1,Math.max(0,(innerHeight*.85-r.top)/(innerHeight*.6)));
  const sp=q.querySelectorAll('blockquote span');const n=Math.round(p*sp.length);sp.forEach((s,i)=>s.classList.toggle('lit',rm||i<n));});
 // rounds stage
 const rounds=[...document.querySelectorAll('.round')];let act=null;rounds.forEach(r=>{if(r.getBoundingClientRect().top<innerHeight*.55)act=r;});
 if(!act&&rounds.length)act=rounds[0];
 rounds.forEach(r=>r.classList.toggle('act',r===act));
 if(act){const k=act.dataset.round;document.querySelectorAll('.chart .rd').forEach(e=>e.classList.toggle('on',e.classList.contains('rd'+k)||+e.className.baseVal.match(/rd(\d)/)[1]<=+k));
  const v=act.querySelector('.val b');const sv=document.querySelector('[data-stage-val]');if(v&&sv)sv.textContent=v.textContent;}
 if(window.STYLE_SCROLL)window.STYLE_SCROLL(h.scrollTop,cur);}
addEventListener('scroll',onScroll,{passive:true});onScroll();
// 400 worlds grid
document.querySelectorAll('.g400').forEach(box=>{const g=box.querySelector('.g400-grid');const N=400;for(let i=0;i<N;i++)g.appendChild(document.createElement('i'));
 const cells=[...g.children];const order=cells.map((_,i)=>i).sort(()=>Math.random()-.5);
 function show(plan,anim){const cut=+(plan==='drafted'?g.dataset.cut:g.dataset.acut),n=+(plan==='drafted'?g.dataset.n:g.dataset.an);
  cells.forEach((c,i)=>{c.classList.toggle('none',i>=n);c.classList.remove('cut');});
  const pick=order.filter(i=>i<n).slice(0,cut);
  if(anim&&!rm){pick.forEach((i,k)=>setTimeout(()=>cells[i].classList.add('cut'),k*4));}else pick.forEach(i=>cells[i].classList.add('cut'));
  box.querySelector('.g400-n').textContent=cut;box.querySelector('.g400-d').textContent=n;}
 const gio=new IntersectionObserver(es=>{if(es[0].isIntersecting){show('drafted',true);gio.disconnect();}},{threshold:.3});gio.observe(g);
 box.querySelectorAll('.tog button').forEach(b=>b.onclick=()=>{box.querySelectorAll('.tog button').forEach(x=>x.classList.toggle('on',x===b));show(b.dataset.plan,true);});});
// cast filter
document.querySelectorAll('.filt').forEach(f=>f.querySelectorAll('button').forEach(b=>b.onclick=()=>{f.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));
 const k=b.dataset.f;document.querySelectorAll('.actor').forEach(a=>a.classList.toggle('dim',!(k==='all'||a.dataset.side===k||(k==='saw'&&a.dataset.saw==='1'))));}));
// watcher scrubber
document.querySelectorAll('.watch').forEach(w=>{const steps=JSON.parse(w.dataset.steps);const r=w.querySelector('input');const ticks=[...w.querySelectorAll('.wt')];
 const names={'on this branch':'on','blind spot':'blind','partly':'part','not on it':'off'};const lab={'on':'On this branch','blind':'Blind spot','part':'Partly','off':'Not on it'};
 let prev=null;function set(i){r.value=i;ticks.forEach((t,k)=>t.classList.toggle('on',k==i));const s=steps[i];
  w.querySelector('.wdate').textContent=new Date(s.date+'T12:00').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'});
  w.querySelector('.wfired').textContent=s.fired.length+' instruments firing';
  const order=s.branches.map(b=>b.name);
  s.branches.forEach(b=>{const el=[...w.querySelectorAll('.br')].find(x=>x.dataset.name===b.name);if(!el)return;const c=names[b.status];
   const was=el.dataset.st;el.className='br '+c;el.dataset.st=c;if(prev!==null&&was&&was!==c){void el.offsetWidth;el.classList.add('flip');}
   el.querySelector('.bs').textContent=lab[c];el.style.order=order.indexOf(b.name);});prev=i;}
 w.querySelector('.branches').style.display='flex';w.querySelector('.branches').style.flexDirection='column';
 r.oninput=()=>set(+r.value);ticks.forEach(t=>t.onclick=()=>set(+t.dataset.i));set(0);});
// two bets slider
document.querySelectorAll('.bet-viz').forEach(b=>{const r=b.querySelector('.bet-r'),v=b.querySelector('.bet-v'),td=b.querySelector('.bet-today'),a=b.querySelector('.da'),d=b.querySelector('.db');
 function set(){const x=+r.value;v.textContent=x+'%';td.style.visibility=x==15?'visible':'hidden';const okA=x<10,okB=x>=12;
  a.className='dec da '+(okA?'ok':'no');d.className='dec db '+(okB?'ok':'no');a.querySelector('.st').textContent=okA?'assumption holds':'assumption broken';d.querySelector('.st').textContent=okB?'assumption holds':'assumption broken';}
 r.oninput=set;set();});
// receipt prints row by row
const rio=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;rio.unobserve(e.target);[...e.target.querySelectorAll('.rc')].forEach((c,i)=>setTimeout(()=>c.classList.add('p'),rm?0:300+i*260));}),{threshold:.3});
document.querySelectorAll('.receipt').forEach(r=>rio.observe(r));
if(window.STYLE_INIT)window.STYLE_INIT();
})();
"""

SHADER_JS = r"""
function shaderBG(canvas,frag,scale){const g=canvas.getContext('webgl',{antialias:false});if(!g){canvas.style.display='none';return;}
 const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);return o;};const P=g.createProgram();
 g.attachShader(P,sh(g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));g.attachShader(P,sh(g.FRAGMENT_SHADER,frag));g.linkProgram(P);g.useProgram(P);
 const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);const l=g.getAttribLocation(P,'a');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
 const ur=g.getUniformLocation(P,'r'),ut=g.getUniformLocation(P,'t'),us=g.getUniformLocation(P,'s');const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const size=()=>{const d=Math.min(devicePixelRatio||1,1.5)*(scale||.6);canvas.width=canvas.clientWidth*d;canvas.height=canvas.clientHeight*d;g.viewport(0,0,canvas.width,canvas.height);};size();addEventListener('resize',size);
 const t0=performance.now();let vis=true;new IntersectionObserver(e=>{vis=e[0].isIntersecting;}).observe(canvas);
 const f=()=>{if(vis){g.uniform2f(ur,canvas.width,canvas.height);g.uniform1f(ut,rm?20:(performance.now()-t0)/1000+20);if(us)g.uniform1f(us,scrollY/innerHeight);g.drawArrays(g.TRIANGLES,0,3);}if(!rm)requestAnimationFrame(f);};f();}
"""
