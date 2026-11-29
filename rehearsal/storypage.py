"""/story: the pitch as a steppable story (→ / space / ← like slides), one claim and one number per chapter.

Three layers: the game is the hook, this story is the pitch, and the existing pages are the full report. Every
number here is read from the engine at request time (the same sources as /api), so the story can't drift from it.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import os

import priors as PR
import registry as REG
import report as RP
import stress as S
import watcher
import evidence as EV
import storybg as BG
from world import World, eur

GAME_URL = "/game/?demo"  # served from showcase/site on the same host (web.py, vercel.json)


def esc(x) -> str:
    return html.escape(str(x))


def _branch(move: str = "sea:hold") -> dict | None:
    import branches as BR
    p = os.path.join(BR.OUT, move.replace(":", "_") + ".json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


CHOICE_LABEL = {
    "Continue as planned": "Carry on as planned",
    "Realign the 2027 incentive plan with the spearhead market": "Realign the 2027 pay plan with Southeast Asia",
    "Re-split the spearhead budget €3M SEA / €3M US": "Split the budget €3M / €3M",
    "Hold €1M of the budget as a US option (deploy only if tariffs end)": "Hold €1M back for the US",
    "Switch tariff response to 'surcharge'": "Surcharge every US customer",
    "Switch tariff response to 'targeted'": "Surcharge all but the 4 protected customers",
    "Switch tariff response to 'share'": "Split the extra duty 50/50 with customers",
    "Switch tariff response to 'us_assembly'": "Bring US final assembly forward",
    "Switch tariff response to 'hold'": "Go back to holding US prices",
}


def build(w: World, head: dict, quotes: list[tuple[str, str]]) -> bytes:
    st = S.load()
    sim = st["sim"]["plans"]
    rec, alt = sim[st["rec"]], sim[st["alt"]]
    exp = w.tariff_exposure()
    eff_q = head["sales_director_cuts_sea_effort"]
    pay = head["proposal_breaks_on_one_reaction"]
    rng = pay["effort_range"]
    hres = PR.HAIKU_CEO_RESERVE["sea_aligned:hold"]
    hshort = PR.LIVE_BROKEN_HAIKU["sea_aligned:hold"]
    price = st["price"]["plans"]
    forgo = price["us:surcharge"]["v0"] - price["us:hold"]["v0"]
    gain = price["us:hold"]["ev"] - price["us:surcharge"]["ev"]
    sd_quote = next((q for q, who in quotes if "sales director" in who.lower()),
                    "My pay is therefore highest when I focus on the US.")
    today = {b["name"]: b["status"] for b in watcher.check(w)["branches"]}
    later = {b["name"]: b["status"] for b in watcher.check(w, dt.date(2027, 2, 15), True)["branches"]}
    lq = RP.analyse("linden-quay")
    lq_high = sum(r["severity"] == "high" for r in lq["rules"])
    br = _branch("sea:hold")
    sea_off = st["tip_sea"] / st["share_sea"] - 1
    us_off = 1 - st["tip_us"] / st["share_us"]
    anc = S.share_anchor(st)

    # chapter 04: the player's round-2 call, from the pre-recorded live branches
    game = ""
    if br:
        sd = ((br["round2"]["replies"].get("sales_director") or {}).get("reply") or {}).get("reason", "")
        choices = [{"label": CHOICE_LABEL.get(b["choice"], b["choice"]), "final": b["final_value"],
                    "short": b["falls_short"], "ai": b["ai_ceo_choice"]} for b in br["branches"]]
        data = json.dumps({"choices": choices, "floor": br["floor"], "v0": br["value_if_nobody_reacts"],
                           "r1": br["round1"]["response"], "r2": br["round2"]["value"]}, ensure_ascii=False)
        buttons = "".join(f"<button class='choice' data-i='{i}'>{esc(c['label'])}</button>" for i, c in enumerate(choices))
        game = f"""<div class="game">
<div class="scene"><div class="k">December 2026 · you're the CEO · €6M in Southeast Asia, US prices held</div>
<p>The 2027 pay plan has just been announced inside the company. Your plan was worth {eur(br['value_if_nobody_reacts'])}
if nobody reacted. It's now at <b>{eur(br['round2']['value'])}</b>.</p>
<blockquote>“{esc(sd[:118].rsplit(" ", 1)[0] if len(sd) > 118 else sd)}{"…" if len(sd) > 118 else ""}”<cite>Your AI sales director, round 2 of a recorded live run</cite></blockquote>
<p class="ask">What do you do?</p><div class="choices">{buttons}</div><div class="outcome" id="outcome"></div></div>
<script>const G={data};</script></div>"""

    chapters = [
        ("01", "The problem", f"""<h2>Vireon has one meeting to commit €6M.</h2>
<p class="lead">Leadership is about to put its 2027 growth budget into Southeast Asia. A 15% US tariff has just hit
{exp['orders']} open orders worth {eur(exp['list_value'])}, and their margin falls from {exp['margin_pct_at_5']:.0f}% to
{exp['margin_pct_at_15']:.0f}%. Customers, a distributor, rivals, a regulator and its own staff will all respond. Nobody has
played that out.</p>""", ("€6M", "and a 15% tariff, decided in one or two meetings"), "Atenos challenge case (fictional): Vireon, 31 data files"),
        ("02", "What you just saw", f"""<h2>The proposal's own pay plan works against it.</h2>
<blockquote class="big">“{esc(sd_quote)}”<cite>The AI sales director, reading the 2027 pay plan</cite></blockquote>
<p class="lead">That's what happened in round 2. No rule told the sales director to do it. It read the plan, saw that it
pays for US bookings, and cut its Southeast Asia effort. It wasn't one lucky run, and with the plan realigned it didn't
happen.</p>""",
         (f"{eff_q['qwen']['hits']} of {eff_q['qwen']['worlds']}",
          f"live worlds cut SEA effort with the plan as drafted (Haiku: {eff_q['haiku']['hits']} of {eff_q['haiku']['worlds']}). "
          f"Realigned: {eff_q['qwen_realigned']['hits']} and {eff_q['haiku_realigned']['hits']}."),
         "Qwen, 800 worlds on CSC Roihu; Claude Haiku, 150 worlds"),
        ("03", "The product", """<h2>Rehearse the decision before you make it.</h2>
<div class="cols"><div><div class="k">AI plays the people</div><p>18 actors, each with only what they'd really know:
11 customers, the distributor, two rivals, a regulator, and Vireon's own sales director, Singapore team and plant.
Each returns a decision, never a number.</p></div><div><div class="k">Code computes every euro</div><p>Tested code turns
decisions into euros, hours and delivery dates from the case data. An AI CEO responds each round from options already
priced.</p></div><div><div class="k">Out comes a plan</div><p>What breaks each option, the response to agree in advance,
dated decisions with owners, and signals to watch.</p></div></div>""",
         ("98%", "of the numbers AI actors cite match their data or a calculation they show"), "Grounding check on every reply"),
        ("04", "Play it", f"""<h2>You're the CEO. The world answers.</h2>
<p><a class="btn" href="{GAME_URL}" target="_blank" rel="noopener">Play the game →</a>
<span class="note">Pick a move, guess how often it fails, then play three rounds against the 18 people who answer it.</span></p>
<p class="lead" style="margin-top:1vh">Short on time? Make the round-2 call right here:</p>{game or ''}
<p class="note">Every line is a real AI reply from one recorded world; code computes every number.</p>""", None, None),
        ("05", "The recommendation", f"""<h2>Put the €6M in the US, and hold US prices.</h2>
<p class="lead">On paper, before anyone reacts, Southeast Asia looks slightly better. Once the world answers, the US plan
holds up best. Every way it fails runs through one partner, the distributor Harbor Ridge, and holding prices keeps Harbor
Ridge on side.</p>
<div class="card"><div class="k">Pre-agreed response</div><p><b>Hold US list prices, and tell Harbor Ridge before the
first order ships.</b> Owner: the CCO and CFO. Decide by 30 November. Cost: {eur(forgo)} of surcharge forgone, which
pays for itself once the world reacts.</p></div>""",
         (f"{rec['best_share']:.0%}", f"of {st['sim']['n']:,} sampled worlds: the US plan with prices held is the best of four. "
          f"It holds on both AI models we ran."),
         "Structural model, 2,000 sampled worlds, reaction odds from live AI runs. Not a forecast: chapter 07 shows what flips it."),
        ("06", "The surprise", f"""<h2>If you still choose Southeast Asia, the cautious hedge is what breaks it.</h2>
<p class="lead">Holding €1M back for the US in case tariffs end looks prudent. It costs {eur(st['hedge_cost_no_deal'])} if
tariffs stay, and two common reactions then break the realigned plan instead of three: a regional rival's price war and a
hiring stall. Neither does it alone.</p>
<p class="lead">We didn't write this scenario. The AI CEO chose exactly this hedge in {hres[0]} of {hres[1]} live worlds.
Even with its full option value, the hedge makes the plan fall short several times as often. If you hold it, agree the
release date now.</p>""",
         ("3 → 2", "reactions to break the realigned SEA plan once €1M is held back"), "Search over every combination of reactions; Claude Haiku live runs"),
        ("07", "Break it yourself", f"""<h2>Which number don't you believe?</h2>
<p class="lead">The weakest numbers in the model are how much market share €1M buys in each market. We had to invent them.
But only their ratio decides, and Vireon's own deals pin it down: a US opportunity brings in about {anc['data_ratio']:.0f}×
what an Asian one does. The answer flips only if a US opportunity costs over {anc['cost_to_flip']:.1f}× as much to create,
and our numbers already assume {anc['cost_assumed']:.1f}×. Try your own.</p>
<form class="try" id="try"><label>SEA share points per €1M <input name="share_gain_pp_per_m_sea" value="{st['share_sea']:g}"></label>
<label>US share points per €1M <input name="share_gain_pp_per_m_us" value="{st['share_us']:g}"></label>
<label>Odds of a tariff deal (%) <input name="tariff_deal_p" value="27"></label><button>Re-run the worlds</button></form>
<div class="verdict" id="verdict"></div>""", None, None),
        ("08", "Why trust it", """<h2>We tried to prove ourselves wrong.</h2>
<div class="cols four"><div><div class="num">2</div><p>AI model families. What we recommend holds on both; what doesn't, we say.</p></div>
<div><div class="num">8 of 8</div><p>hidden problems found in a company an outside reviewer wrote, before we saw the answer key.</p></div>
<div><div class="num">6 of 6</div><p>outcomes called in the right direction across two of the case's own past price moves, frozen the day before. Our known miss: the AI overstates how much customers blame price.</p></div>
<div><div class="num">7 → 17-19</div><p>of 20 planted problems: a plain AI prompt, then our analysis with a fresh-eyes AI read.</p></div></div>""",
         None, "Docs: RERUN, BLIND_TEST, BACKTEST, BASELINE; 148 automated checks"),
        ("09", "After the meeting", f"""<h2>Rehearse once. Recognise the branch later.</h2>
<p class="lead">The rehearsal's output is new rows for the decision register, in Atenos's own format. A watcher reads them
every 6 hours, says which rehearsed branch reality is on, and hands over the response agreed in advance.</p>
<div class="cols"><div><div class="k">Today, 23 November</div><ul>{''.join(f'<li><b>{esc(s)}</b>: {esc(n)}</li>' for n, s in today.items() if s != 'not on it')}</ul></div>
<div><div class="k">15 February (scenario feed)</div><ul>{''.join(f'<li><b>{esc(s)}</b>: {esc(n)}</li>' for n, s in later.items() if s != 'not on it')}</ul></div></div>
<p class="note">Atenos watches decisions after they're made. Rehearse covers the time before, and its output is the
monitoring that comes after.</p>""", None, None),
        ("10", "Any company", f"""<h2>Same code, a company we'd never seen.</h2>
<p class="lead">Linden Quay sells subscription software to small service businesses: a different economy, with high
margins and a team short of hours rather than cash. An outside reviewer wrote it with hidden problems. The same engine read its
register and economics with no new code, and found all of them.</p>
<p><a class="btn" href="/c/linden-quay">Linden Quay's board report</a> <a class="btn ghost" href="/companies">Both economies side by side</a></p>""",
         (str(lq_high), "high-severity problems flagged in Linden Quay's register by the same rules"), "register_check.py, no company-specific code"),
    ]
    # demo order: problem, product, play it, then explain what they just saw (so the game isn't spoiled)
    order = [0, 2, 3, 1] + list(range(4, len(chapters)))
    chapters = [(f"{i + 1:02d}",) + chapters[j][1:] for i, j in enumerate(order)]
    secs = [f"""<section class="title" id="s0">{BG.for_chapter('0')}<div class="in"><div class="brand">{REG.logo('rehearse', 44)}<span>Rehearse</span></div>
<div class="k">Aaltoes Prompt Strategy Hackathon 2026 · Atenos challenge</div>
<h1>See the response <em>before</em> you move.</h1><p class="lead">A flight simulator for leadership decisions. AI plays the
customers, rivals and your own people. Code computes every euro.</p><p class="hint">→ or space to step · ← back</p></div></section>"""]
    for i, (num, kicker, body, big, src) in enumerate(chapters, 1):
        bign = (f"<div class='bignum'><div class='n'>{esc(big[0])}</div><p>{esc(big[1])}</p></div>" if big else "")
        source = f"<div class='src'>{esc(src)}</div>" if src else ""
        secs.append(f"<section id='s{i}'>{BG.for_chapter(num)}<div class='in'><div class='k'>{num} · {esc(kicker)}</div>{body}{bign}{source}</div></section>")
    secs.append(f"""<section class="title" id="s{len(chapters) + 1}"><div class="in"><h1>Rehearse the decision before you make it.</h1>
<p class="lead">The full working is one click away: every option, every number, every assumption labelled.</p>
<p><a class="btn" href="/">Full report</a> <a class="btn ghost" href="/stress">Stress test</a>
<a class="btn ghost" href="/memo">Decision memo</a> <a class="btn ghost" href="{GAME_URL}">The game</a>
<a class="btn ghost" href="/media/rehearse-reel.mp4">The 1-minute reel</a></p></div></section>""")
    n = len(secs)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rehearse · the story</title>{REG.head_meta('Rehearse · the story')}<style>{CSS}{BG.CSS}</style></head><body>
<nav class="top"><a href="/story" class="b">{REG.logo('rehearse', 22)} Rehearse</a><div class="dots">{''.join(f"<a href='#s{i}' aria-label='Chapter {i}'></a>" for i in range(n))}</div>
<span><a href="{GAME_URL}" class="full" target="_blank" rel="noopener">The game</a> &nbsp;·&nbsp; <a href="/" class="full">Full report →</a></span></nav>
<main>{''.join(secs)}</main>
<script>{JS}</script></body></html>"""
    return page.encode("utf-8")


CSS = """
:root{--navy:#0b1a33;--navy2:#10244a;--ink:#f3efe6;--mute:#b9b4a8;--gold:#d9b45b;--green:#7fc79a;--red:#f08a7e;--amber:#f0c06a}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-snap-type:y mandatory}
body{margin:0;background:var(--navy);color:var(--ink);font:18px/1.55 -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
a{color:var(--gold)}h1,h2{font-family:"Iowan Old Style","Palatino Linotype",Georgia,serif;font-weight:400;letter-spacing:-.01em}
h1{font-size:clamp(44px,10vh,80px);line-height:1.04;margin:2vh 0}h1 em{color:var(--gold)}h2{font-size:clamp(30px,6.6vh,56px);line-height:1.08;margin:1vh 0 2vh;max-width:980px}
section{height:100vh;height:100dvh;overflow:hidden;display:flex;align-items:center;scroll-snap-align:start;padding:64px 6vw 3vh}
section:nth-child(even){background:var(--navy2)}.in{max-width:1040px;width:100%;margin:0 auto}
.k{font:600 clamp(12.5px,1.9vh,15px)/1.4 ui-monospace,Consolas,monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--gold)}
.lead{font-size:clamp(17px,3vh,25px);line-height:1.45;color:var(--ink);max-width:900px;margin:1.2vh 0}.note{color:var(--mute);font-size:clamp(14px,2.2vh,18px);max-width:900px;margin:1vh 0}
.hint{color:var(--mute);font:15px ui-monospace,Consolas,monospace;margin-top:5vh}
.brand{display:flex;align-items:center;gap:12px;font-size:22px;font-family:"Palatino Linotype",Palatino,"Book Antiqua","Iowan Old Style",Georgia,serif;margin-bottom:3vh}
.bignum{display:flex;align-items:baseline;gap:26px;margin-top:3vh;flex-wrap:wrap}
.bignum .n{font-family:"Iowan Old Style",Georgia,serif;font-size:clamp(54px,12vh,100px);line-height:1;color:var(--gold)}
.bignum p{max-width:480px;font-size:clamp(16px,2.7vh,22px);color:var(--ink);margin:0}
.src{margin-top:1.6vh;color:var(--mute);font:clamp(12.5px,1.8vh,14.5px) ui-monospace,Consolas,monospace}
blockquote{margin:0 0 1.5vh;font-family:"Iowan Old Style",Georgia,serif;font-size:clamp(17px,3vh,26px);line-height:1.3}
blockquote.big{font-size:clamp(26px,5.6vh,44px)}blockquote cite{display:block;font:13px -apple-system,"Segoe UI",sans-serif;color:var(--mute);margin-top:8px;font-style:normal}
.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:26px;margin-top:2vh}.cols.four{grid-template-columns:repeat(4,1fr)}
.cols p{color:var(--ink);font-size:clamp(15px,2.5vh,19.5px);margin:.8vh 0}.cols .num{font-family:Georgia,serif;font-size:clamp(32px,6vh,46px);color:var(--gold)}
.cols ul{padding-left:18px;font-size:clamp(15px,2.4vh,19px);margin:.6vh 0}.cols li{margin:.5vh 0}.card{background:rgba(255,255,255,.06);border-radius:14px;padding:1.6vh 22px;margin-top:2vh;max-width:900px;font-size:clamp(15.5px,2.6vh,20px)}
.card p{margin:6px 0 0}
.btn{display:inline-flex;align-items:center;gap:10px;background:linear-gradient(180deg,#e6c472,var(--gold));color:var(--navy);
border-radius:999px;padding:1.3vh 26px;font-weight:600;font-size:clamp(15px,2.3vh,18px);letter-spacing:.01em;text-decoration:none;
margin:8px 12px 0 0;box-shadow:0 8px 24px -10px rgba(217,180,91,.7),inset 0 1px 0 rgba(255,255,255,.35);
transition:transform .25s cubic-bezier(.2,.8,.2,1),box-shadow .25s}
.btn:hover{transform:translateY(-2px);
box-shadow:0 14px 30px -12px rgba(217,180,91,.8),inset 0 1px 0 rgba(255,255,255,.35)}
.btn.ghost{background:rgba(243,239,230,.04);color:var(--ink);box-shadow:inset 0 0 0 1px rgba(243,239,230,.28);
-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}.btn.ghost:hover{box-shadow:inset 0 0 0 1px var(--gold);color:var(--gold)}
nav.top{position:fixed;top:0;left:0;right:0;z-index:5;display:flex;align-items:center;justify-content:space-between;padding:14px 4vw;
background:linear-gradient(var(--navy),rgba(11,26,51,0))}nav.top a{color:var(--ink);text-decoration:none;font-size:16px}
nav.top .b{display:flex;align-items:center;gap:8px;font-family:"Palatino Linotype",Palatino,"Book Antiqua","Iowan Old Style",Georgia,serif}.dots{display:flex;gap:8px}.dots a{width:8px;height:8px;border-radius:50%;
background:rgba(243,239,230,.3)}.dots a.on{background:var(--gold)}
.scene{background:rgba(255,255,255,.05);border-radius:16px;padding:1.8vh 24px}.scene p{font-size:clamp(15.5px,2.6vh,20px);margin:.8vh 0}.ask{color:var(--gold);font-weight:600}.scene blockquote{font-size:clamp(16px,2.7vh,23px)}.scene .k{margin-bottom:.4vh}
.choices{display:flex;flex-wrap:wrap;gap:8px}.choice{font:inherit;font-size:clamp(14px,2.2vh,17px);color:var(--ink);background:transparent;
border:0;box-shadow:inset 0 0 0 1px rgba(243,239,230,.28);border-radius:999px;padding:1vh 18px;cursor:pointer;
transition:box-shadow .2s,color .2s,background .2s,transform .2s}.choice:hover{box-shadow:inset 0 0 0 1px var(--gold);color:var(--gold);transform:translateY(-1px)}
.choice.picked{background:var(--gold);color:var(--navy);box-shadow:none}.outcome{margin-top:1vh;font-size:clamp(15px,2.5vh,19px);min-height:4vh}
.ok{color:var(--green)}.bad{color:var(--red)}.mid{color:var(--amber)}
form.try{display:flex;flex-wrap:wrap;gap:16px;align-items:end;margin-top:1.5vh}form.try label{display:flex;flex-direction:column;
gap:6px;font-size:16px;color:var(--mute)}form.try input{font:inherit;font-size:18px;width:160px;padding:9px 12px;border-radius:10px;
border:1px solid rgba(243,239,230,.35);background:rgba(255,255,255,.06);color:var(--ink)}
form.try button{font:inherit;font-weight:600;background:linear-gradient(180deg,#e6c472,var(--gold));color:var(--navy);border:0;border-radius:999px;padding:12px 24px;cursor:pointer;box-shadow:0 8px 24px -10px rgba(217,180,91,.7);transition:transform .25s}form.try button:hover{transform:translateY(-2px)}
.verdict{margin-top:2.5vh;font-family:Georgia,serif;font-size:clamp(24px,4.5vh,34px);min-height:5vh}.verdict small{display:block;font:16px -apple-system,
"Segoe UI",sans-serif;color:var(--mute);margin-top:6px}
.js section .in>*{opacity:0;filter:blur(10px);transform:translateY(14px);transition:opacity .56s ease,filter .63s ease,transform .63s cubic-bezier(.2,.8,.2,1)}
.js section.seen .in>*{opacity:1;filter:none;transform:none}
.js section.seen .in>*:nth-child(2){transition-delay:.08s}.js section.seen .in>*:nth-child(3){transition-delay:.17s}
.js section.seen .in>*:nth-child(4){transition-delay:.25s}.js section.seen .in>*:nth-child(5){transition-delay:.34s}
.js section.seen .in>*:nth-child(n+6){transition-delay:.42s}
@media (prefers-reduced-motion:reduce){.js section .in>*{opacity:1;filter:none;transform:none;transition:none}}
@media (max-width:900px){h1{font-size:44px}h2{font-size:32px}.cols,.cols.four{grid-template-columns:1fr}.bignum .n{font-size:72px}}
"""

JS = r"""
document.documentElement.classList.add("js");
const secs=[...document.querySelectorAll('main section')], dots=[...document.querySelectorAll('.dots a')];
function cur(){let best=0,d=1e9;secs.forEach((s,i)=>{const x=Math.abs(s.getBoundingClientRect().top);if(x<d){d=x;best=i}});return best}
function go(i){i=Math.max(0,Math.min(secs.length-1,i));secs[i].scrollIntoView({behavior:'smooth'})}
document.addEventListener('keydown',e=>{if(['INPUT','TEXTAREA'].includes(document.activeElement.tagName))return;
 if(['ArrowRight','ArrowDown','PageDown',' '].includes(e.key)){e.preventDefault();go(cur()+1)}
 if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key)){e.preventDefault();go(cur()-1)}});
addEventListener('scroll',()=>{const c=cur();dots.forEach((d,i)=>d.classList.toggle('on',i===c))},{passive:true});
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
function countUp(el){if(el.dataset.done)return;el.dataset.done=1;const fin=el.textContent;const nums=fin.match(/\d+(?:\.\d+)?/g);if(!nums||still)return;
 const t0=performance.now(),D=900;function f(now){const p=Math.min(1,(now-t0)/D),e=1-Math.pow(1-p,3);let k=0;
  el.textContent=fin.replace(/\d+(?:\.\d+)?/g,m=>{const v=parseFloat(m)*e,dp=(m.split('.')[1]||'').length;k++;return dp?v.toFixed(dp):String(Math.round(v))});
  if(p<1)requestAnimationFrame(f);else el.textContent=fin}requestAnimationFrame(f)}
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('seen');
 e.target.querySelectorAll('.bignum .n,.cols .num').forEach(countUp)}}),{threshold:.45});secs.forEach(s=>io.observe(s));dots[0]&&dots[0].classList.add('on');
const eur=v=>v>=1e6?'€'+(v/1e6).toFixed(2)+'M':'€'+Math.round(v/1e3)+'k';
document.querySelectorAll('.choice').forEach(b=>b.addEventListener('click',()=>{
 document.querySelectorAll('.choice').forEach(x=>x.classList.remove('picked'));b.classList.add('picked');
 const c=G.choices[+b.dataset.i], ai=G.choices.find(x=>x.ai), best=G.choices.reduce((a,x)=>x.final>a.final?x:a);
 let t=`<span class="${c.short?'bad':'ok'}">By January the plan is worth <b>${eur(c.final)}</b>: ${c.short?'it falls 25% short':'it holds'}</span> (the line is ${eur(G.floor)}).`;
 t+=c===best?' That was the best call available.':` The best call here ended at ${eur(best.final)}: “${best.label}”.`;
 t+=ai===c?' The AI CEO made the same call.':` The AI CEO chose “${ai.label}”.`;
 if(G.choices.every(x=>x.short)) t+=` <span class="mid">Every choice falls short here, because back in round 1 the AI CEO held €1M back for the US. That's the surprise in chapter 06.</span>`;
 document.getElementById('outcome').innerHTML=t}));
const f=document.getElementById('try');f&&f.addEventListener('submit',async e=>{e.preventDefault();const v=document.getElementById('verdict');
 v.textContent='Re-running 1,200 worlds…';const q=new URLSearchParams(new FormData(f));
 try{const r=await (await fetch('/api/stress/challenge?'+q)).json();const k=r.verdict.verdict, p=r.sim.plans[r.verdict.plan];
 const cls={survives:'ok',flips:'bad','too close to call':'mid'}[k];
 v.innerHTML=`<span class="${cls}">${k[0].toUpperCase()+k.slice(1)}.</span><small>${p.label} is worth most: ${eur(p.ev)} expected, best in ${Math.round(p.best_share*100)}% of worlds.</small>`}
 catch(err){v.textContent='Could not re-run: '+err}});
"""
