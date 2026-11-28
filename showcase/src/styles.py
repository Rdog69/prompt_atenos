"""Eight full styles. Each: fonts, theme CSS, hero, section wrapper, background effect and its own interactions."""
from core import E, NAV, SECTIONS, default_wrap, key_numbers

NOISE = """precision highp float;uniform vec2 r;uniform float t;uniform float s;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<5;i++){v+=a*n(p);p=p*2.02+vec2(1.7,9.2);a*=.5;}return v;}"""

HERO_LEDE = ("Vireon is about to put €6M into Southeast Asia and still has to answer a 15% US tariff. The rehearsal plays both "
             "moves against the customers, rivals, distributor and staff who will respond, then shows what breaks and what to agree first.")
CODELINE = "AI plays the people; code computes every euro, hour and date from Vireon's 31 files. 98% of the numbers the actors cite match the data."


def nav(brand="Rehearse", sub="Vireon '26", cta="Open the app"):
    links = "".join(f'<a href="#{i}">{E(l)}</a>' for i, l in NAV)
    return (f'<div class="prog"></div><header class="nav"><a class="brand" href="#top">{E(brand)}<small> {E(sub)}</small></a>'
            f'<nav class="links">{links}</nav><a class="cta" href="#meeting">{E(cta)}</a></header>')


def foot(extra=""):
    return (f'<footer class="foot"><div class="in"><div><b>Rehearse</b> · Team Mi Bomba · Atenos challenge, Aaltoes Prompt Strategy '
            f'Hackathon 2026</div><div>Vireon is fictional; all case data is the challenge\'s mock data. Code computes every number; AI plays the actors.{extra}</div></div></footer>')


# =========================================================================== 1 SIGNAL
SIGNAL = dict(
    title="Signal", fonts="family=Outfit:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500",
    local=[("HK Grotesk Wide", "HKGroteskWide-Bold.otf"), ("HK Grotesk Wide Light", "HKGroteskWide-Light.otf")],
    body_class="scramble",
    css="""
:root{--bg:#070b12;--fg:#e8f1f6;--muted:#8a9bab;--line:rgba(120,190,220,.18);--card:rgba(13,22,33,.72);--accent:#5fd4e6;--accent2:#ffb347;
--onaccent:#04121a;--warn:#ff6b5b;--ok:#5fd4e6;--display:'HK Grotesk Wide',sans-serif;--body:Outfit,sans-serif;--mono:'JetBrains Mono',monospace;
--r:4px;--r2:6px;--r3:4px;--h0:#0f2a33;--h1:#164552;--h2c:#3d5a3a;--h3:#a5602a;--h4:#d0542f;--h5:#e8333a;--paper:#e9f3f5;--cell:rgba(95,212,230,.10)}
.nav{background:rgba(7,11,18,0)}.nav.solid{background:rgba(7,11,18,.86);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.nav .brand small{font-family:var(--mono);font-size:11px;color:var(--accent);font-weight:400}
#bg{position:absolute;top:0;left:0;width:100%;height:110vh;z-index:0;-webkit-mask-image:linear-gradient(#000 55%,transparent);mask-image:linear-gradient(#000 55%,transparent)}
.hero{position:relative;z-index:2;min-height:100vh;display:grid;grid-template-columns:1.35fr 1fr;gap:48px;align-items:end;padding:130px max(24px,4vw) 70px;max-width:1400px;margin:0 auto}
.hero h1{font-size:clamp(46px,6vw,96px);letter-spacing:-.035em;line-height:.98}
.hero h1 em{font-style:normal;color:var(--accent)}.hero .lede{color:var(--muted);max-width:640px}
.ctas{display:flex;gap:14px;margin-top:34px;flex-wrap:wrap}.ctas a{text-decoration:none;padding:13px 20px;border:1px solid var(--line);border-radius:4px;font-size:15px}
.ctas a.p{background:var(--accent);color:var(--onaccent);border-color:var(--accent);font-weight:600}
.code{font-family:var(--mono);font-size:12.5px;color:var(--muted);margin-top:28px;max-width:620px;border-left:2px solid var(--accent);padding-left:14px}
.hud{border:1px solid var(--line);background:rgba(7,11,18,.7);backdrop-filter:blur(8px);font-family:var(--mono);font-size:12.5px;position:relative}
.hud:before,.hud:after{content:"";position:absolute;width:14px;height:14px;border:2px solid var(--accent)}.hud:before{top:-2px;left:-2px;border-right:0;border-bottom:0}.hud:after{bottom:-2px;right:-2px;border-left:0;border-top:0}
.hud .hh{display:flex;justify-content:space-between;padding:12px 16px;border-bottom:1px solid var(--line);color:var(--accent)}
.hud .hr{display:grid;grid-template-columns:1fr auto;padding:11px 16px;border-bottom:1px solid var(--line)}.hud .hr b{color:var(--fg);font-weight:500}
.hud .live{width:8px;height:8px;border-radius:50%;background:var(--accent);display:inline-block;margin-right:8px;animation:bl 1.4s infinite}@keyframes bl{50%{opacity:.2}}
.keysband{position:relative;z-index:2;max-width:1400px;margin:0 auto;padding:0 max(24px,4vw) 60px}
.keys .key{border-top:1px solid var(--accent);padding-top:18px}
.sec-head h2{font-weight:700}.steps li,.round,.voice,.saw,.actor,.br,.bet-viz,.dec,.harden,.dcard,.pre{position:relative}
.round.act{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent),0 0 40px rgba(95,212,230,.12)}
.sec:before{content:attr(data-sec);position:absolute;right:max(24px,4vw);top:60px;font-family:var(--mono);font-size:11px;color:var(--muted);letter-spacing:.2em}
.memo-cta{border-radius:6px}.receipt{--paper:#e9f3f5}
@media (max-width:900px){.hero{grid-template-columns:1fr}}""",
    hero=lambda C: f"""<canvas id="bg" aria-hidden="true"></canvas><div class="hero" id="top"><div>
<p class="eyebrow">Strategic response simulation · Vireon</p><h1>Rehearse the decision <em>before</em> you make it.</h1>
<p class="lede" style="margin-top:26px">{E(HERO_LEDE)}</p><div class="ctas"><a class="p" href="#found">See what it found</a><a href="#watch">See what's firing today</a></div>
<p class="code">{E(CODELINE)}</p></div>
<div class="hud" aria-label="Live readout"><div class="hh"><span><i class="live"></i>REHEARSAL · LIVE READOUT</span><span id="clock">--:--:--</span></div>
<div class="hr"><span>Worlds rehearsed</span><b data-count="800">800</b></div><div class="hr"><span>Actors per world</span><b>18 + AI CEO</b></div>
<div class="hr"><span>US + hold falls short</span><b>{C['hero']['broken_us_hold'][0]}% · {C['haiku']['broken']['us:hold'][0]}/{C['haiku']['broken']['us:hold'][1]}</b></div><div class="hr"><span>SEA as drafted falls short</span><b>{C['hero']['broken_drafted'][0]}% · {C['haiku']['broken']['sea:hold'][0]}/{C['haiku']['broken']['sea:hold'][1]}</b></div>
<div class="hr"><span>Tripwires firing today</span><b>{len(C['watcher']['steps'][0]['fired'])}</b></div><div class="hr"><span>Blind spots</span><b style="color:var(--warn)">1</b></div></div></div>
<div class="keysband">{key_numbers(C)}</div>""",
    frag=NOISE + """void main(){vec2 uv=gl_FragCoord.xy/r;vec2 p=uv*vec2(r.x/r.y,1.);
 float w=fbm(p*1.6+vec2(t*.04,0.));float y=p.y*9.+w*4.5+sin(p.x*2.+t*.15)*.4;
 float l=smoothstep(.09,0.,abs(fract(y)-.5)-.02);float glow=smoothstep(.45,0.,abs(fract(y)-.5))*.18;
 vec3 c=mix(vec3(.37,.83,.9),vec3(1.,.70,.28),smoothstep(.35,.95,uv.x+w*.3));
 float fade=smoothstep(0.,.35,uv.x)*(.35+.65*smoothstep(.0,.6,uv.y));
 vec3 col=vec3(.027,.043,.07)+(l*.55+glow)*c*fade;gl_FragColor=vec4(col,1.);}""",
    js="""window.STYLE_INIT=()=>{shaderBG(document.getElementById('bg'),document.getElementById('fs').textContent,.6);
const c=document.getElementById('clock');const tick=()=>{c.textContent=new Date().toLocaleTimeString('en-GB')};tick();setInterval(tick,1000);};""")

# =========================================================================== 2 LIQUID GLASS
GLASS = dict(
    title="Liquid Glass", fonts="family=Outfit:wght@300;400;500;600&family=JetBrains+Mono:wght@400",
    local=[("Dela Gothic One", "DelaGothicOne-Regular.ttf")],
    css="""
:root{--bg:#0a0b1f;--fg:#f4f2ff;--muted:#b7b4d8;--line:rgba(255,255,255,.14);--card:rgba(255,255,255,.06);--accent:#ff5c8a;--accent2:#8fb0ff;
--onaccent:#fff;--warn:#ffb070;--ok:#7ef0c8;--display:'Dela Gothic One',sans-serif;--dw:400;--qw:400;--body:Outfit,sans-serif;--mono:'JetBrains Mono',monospace;
--r:999px;--r2:26px;--r3:16px;--h0:rgba(143,176,255,.16);--h1:rgba(143,176,255,.32);--h2c:rgba(200,120,255,.42);--h3:rgba(255,92,138,.6);--h4:rgba(255,72,120,.82);--h5:#ff2d6b;--cell:rgba(255,255,255,.12);--paper:#f6f3ff}
#bg{position:fixed;inset:0;width:100%;height:100%;z-index:0}
.nav .brand small{display:none}.nav{margin:14px auto 0;left:50%;right:auto;transform:translateX(-50%);width:min(1180px,calc(100% - 28px));border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.07);backdrop-filter:blur(24px) saturate(160%)}
.prog{display:none}
.steps li,.round,.voice,.saw,.actor,.br,.bet-viz,.dec,.harden,.dcard,.pre,.miss,.g400,.heat,.opts,.tile,.key,.fact,.f4{background:var(--card);border:1px solid var(--line);border-radius:var(--r2);backdrop-filter:blur(26px) saturate(150%);-webkit-backdrop-filter:blur(26px) saturate(150%);
box-shadow:inset 0 1px 0 rgba(255,255,255,.18),0 20px 60px rgba(0,0,0,.25);position:relative;overflow:hidden}
.key,.fact,.f4,.tile{padding:24px}.g400,.heat,.opts{padding:26px}
.steps li:after,.voice:after,.actor:after,.key:after,.pre:after{content:"";position:absolute;inset:0;pointer-events:none;background:radial-gradient(400px circle at var(--mx,50%) var(--my,0%),rgba(255,255,255,.14),transparent 45%)}
.hero{position:relative;z-index:2;min-height:100vh;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:140px max(24px,4vw) 60px}
.hero h1{font-size:clamp(48px,7.2vw,118px);line-height:1;letter-spacing:-.02em;max-width:1100px;font-weight:400}
.hero .lede{margin:28px auto 0}.ctas{display:flex;gap:14px;margin-top:36px;justify-content:center;flex-wrap:wrap}
.ctas a{text-decoration:none;padding:15px 26px;border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.08);backdrop-filter:blur(20px)}.ctas a.p{background:#fff;color:#14113a;font-weight:600}
.code{font-family:var(--mono);font-size:12.5px;color:var(--muted);margin-top:30px}
.keysband{position:relative;z-index:2;max-width:1200px;margin:0 auto;padding:0 max(24px,4vw) 40px}
.pull blockquote{font-weight:400}.sec-head h2{font-weight:400}.memo-cta{background:linear-gradient(120deg,#ff5c8a,#7a5cff);border-radius:32px}
.hc{backdrop-filter:blur(10px)}.bet-viz .zone{border-color:var(--line)}""",
    hero=lambda C: f"""<canvas id="bg" aria-hidden="true"></canvas><div class="hero" id="top"><p class="eyebrow">Strategic response simulation · Vireon</p>
<h1>Rehearse the decision before you make it.</h1><p class="lede">{E(HERO_LEDE)}</p>
<div class="ctas"><a class="p" href="#found">See what it found</a><a href="#watch">What's firing today</a></div><p class="code">{E(CODELINE)}</p></div>
<div class="keysband">{key_numbers(C)}</div>""",
    frag=NOISE + """void main(){vec2 uv=gl_FragCoord.xy/r;vec2 p=uv*vec2(r.x/r.y,1.)*1.4+vec2(0.,s*.35);
 vec2 q=vec2(fbm(p+t*.03),fbm(p+vec2(5.2,1.3)-t*.025));float f=fbm(p+3.*q+vec2(t*.02,0.));
 vec3 a=vec3(.04,.04,.12),b=vec3(.36,.29,1.),c=vec3(.18,.48,1.),d=vec3(1.,.36,.55);
 vec3 col=mix(a,b,smoothstep(.2,.75,f));col=mix(col,c,smoothstep(.45,.9,q.y)*.6);col=mix(col,d,smoothstep(.62,.95,f*q.x*1.6)*.55);
 gl_FragColor=vec4(col*.8,1.);}""",
    js="""window.STYLE_INIT=()=>{shaderBG(document.getElementById('bg'),document.getElementById('fs').textContent,.5);
document.addEventListener('pointermove',e=>{const el=e.target.closest('.steps li,.voice,.actor,.key,.pre');if(!el)return;const r=el.getBoundingClientRect();
el.style.setProperty('--mx',(e.clientX-r.left)+'px');el.style.setProperty('--my',(e.clientY-r.top)+'px');});};""")

# =========================================================================== 3 TERRAIN
TERRAIN_COORD = ["60.17°N 24.94°E", "49.19°N 16.61°E", "1.35°N 103.82°E", "6.21°S 106.85°E", "10.82°N 106.63°E",
                 "41.88°N 87.63°W", "61.50°N 23.79°E", "50.08°N 14.43°E", "52.52°N 13.40°E", "60.20°N 24.66°E"]


def terrain_wrap(sid, num, kicker, title, lede, inner):
    return (f'<section class="sec" id="{sid}" data-sec="{num}"><div class="in"><div class="sec-head" data-reveal>'
            f'<div class="coord"><span>ELEV. {num * 120:04d} M</span><span>{TERRAIN_COORD[num - 1]}</span><span>{E(kicker)}</span></div>'
            f'<h2>{E(title)}</h2>{f"<p class=lede>{lede}</p>" if lede else ""}</div>{inner}</div></section>')


TERRAIN = dict(
    title="Terrain", fonts="family=Manrope:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500",
    local=[("BBH Bartle", "BBHBartle-Regular.ttf")], wrap=terrain_wrap,
    css="""
:root{--bg:#0b120e;--fg:#efe9da;--muted:#a7ab98;--line:rgba(227,176,74,.2);--card:rgba(16,26,20,.78);--accent:#e3b04a;--accent2:#d9603b;
--onaccent:#121a0f;--warn:#e8704f;--ok:#b9d27a;--display:'BBH Bartle',serif;--dw:400;--qw:400;--body:Manrope,sans-serif;--mono:'IBM Plex Mono',monospace;
--h2:clamp(32px,4.2vw,62px);--r:2px;--r2:3px;--r3:2px;--h0:#1c2a1f;--h1:#3b4a2a;--h2c:#7a6a2c;--h3:#b8792e;--h4:#c9562f;--h5:#a8291f;--cell:rgba(227,176,74,.1);--paper:#efe7d2}
#bg{position:fixed;inset:0;width:100%;height:100%;z-index:0;opacity:.9}
.nav.solid{background:rgba(11,18,14,.85);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}.nav .brand small{font-family:var(--mono);font-size:11px;color:var(--accent)}
.coord{display:flex;gap:22px;font-family:var(--mono);font-size:12px;color:var(--accent);letter-spacing:.08em;border-top:1px solid var(--line);padding-top:12px}
.coord span:last-child{margin-left:auto;color:var(--muted);text-transform:uppercase}
.hero{position:relative;z-index:2;min-height:100vh;padding:120px max(24px,4vw) 60px;max-width:1400px;margin:0 auto;display:flex;flex-direction:column;justify-content:flex-end}
.hero h1{font-size:clamp(40px,5.6vw,96px);line-height:.98;letter-spacing:-.01em;font-weight:400;max-width:1200px}
.hero .meta{display:flex;justify-content:space-between;gap:40px;align-items:end;margin-top:36px;flex-wrap:wrap}.hero .lede{max-width:600px;margin:0}
.ctas{display:flex;gap:12px}.ctas a{text-decoration:none;padding:14px 20px;border:1px solid var(--accent);color:var(--accent);font-family:var(--mono);font-size:13px;text-transform:uppercase;letter-spacing:.08em}.ctas a.p{background:var(--accent);color:var(--onaccent)}
.code{font-family:var(--mono);font-size:12.5px;color:var(--muted);margin-top:24px}
.legend{position:absolute;top:110px;right:max(24px,4vw);font-family:var(--mono);font-size:11px;color:var(--muted);text-align:right;line-height:1.9}
.keysband{position:relative;z-index:2;max-width:1400px;margin:0 auto;padding:0 max(24px,4vw) 40px}.keys .key{border-left:1px solid var(--accent);padding-left:18px}
.sec{background:linear-gradient(transparent,rgba(11,18,14,.55) 12%,rgba(11,18,14,.55) 88%,transparent)}
.pull blockquote{font-weight:400}.memo-cta{border-radius:2px}
.round.act{border-color:var(--accent)}.rh b{font-size:17px;white-space:nowrap}.actor{border-top:3px solid var(--line)}.actor.inside{border-top-color:var(--accent)}""",
    hero=lambda C: f"""<canvas id="bg" aria-hidden="true"></canvas><div class="hero" id="top"><div class="legend">CONTOUR INTERVAL: 1 REACTION<br>DATUM: VIREON, 23 NOV 2026<br>SCALE: 800 WORLDS</div>
<p class="eyebrow">Strategic response simulation · Vireon</p><h1>Rehearse the decision before you make it.</h1>
<div class="meta"><p class="lede">{E(HERO_LEDE)}</p><div class="ctas"><a class="p" href="#found">Survey the findings</a><a href="#watch">Today's readings</a></div></div>
<p class="code">{E(CODELINE)}</p></div><div class="keysband">{key_numbers(C)}</div>""",
    frag=NOISE + """void main(){vec2 uv=gl_FragCoord.xy/r;vec2 p=uv*vec2(r.x/r.y,1.)*2.2+vec2(0.,s*.25);
 float e=fbm(p+vec2(t*.012,t*.008))*1.2+fbm(p*.5-t*.006)*.6;
 float k=e*18.;float minor=smoothstep(.07,0.,abs(fract(k)-.5)-.44);float major=smoothstep(.1,0.,abs(fract(k/5.)-.5)-.47);
 vec3 base=mix(vec3(.04,.07,.05),vec3(.08,.11,.08),e);
 vec3 col=base+minor*vec3(.89,.69,.29)*.09+major*mix(vec3(.89,.69,.29),vec3(.85,.38,.23),smoothstep(.55,.95,e))*.38;gl_FragColor=vec4(col,1.);}""",
    js="""window.STYLE_INIT=()=>{shaderBG(document.getElementById('bg'),document.getElementById('fs').textContent,.5);};""")

# =========================================================================== 4 EDITIONS
ED_COLORS = ["#1729d6", "#0f1a8f", "#5b2bd9", "#8f1fc2", "#c4166e", "#d9420f", "#0b7a5a", "#0c5fa8", "#24224f", "#1729d6"]


def editions_wrap(sid, num, kicker, title, lede, inner):
    return (f'<section class="sec" id="{sid}" data-sec="{num}" data-color="{ED_COLORS[num - 1]}"><div class="in">'
            f'<div class="sec-head" data-reveal><span class="kick">{num:02d} · {E(kicker)}</span><h2>{E(title)}</h2>'
            f'{f"<p class=lede>{lede}</p>" if lede else ""}</div>{inner}</div></section>')


EDITIONS = dict(
    title="Editions", fonts="family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,400..800&family=Inter+Tight:wght@400;500;600&family=JetBrains+Mono:wght@400;500",
    wrap=editions_wrap, body_class="scramble",
    css="""
:root{--bg:#1729d6;--fg:#fff;--muted:rgba(255,255,255,.72);--line:rgba(255,255,255,.28);--card:rgba(255,255,255,.07);--accent:#fff;--accent2:#ffd23f;
--onaccent:#1729d6;--warn:#ffd23f;--ok:#9dffcf;--display:'Bricolage Grotesque',sans-serif;--dw:800;--body:'Inter Tight',sans-serif;--mono:'JetBrains Mono',monospace;
--r:0;--r2:0;--r3:0;--h0:rgba(255,255,255,.08);--h1:rgba(255,255,255,.2);--h2c:rgba(255,210,63,.45);--h3:#ffb020;--h4:#ff6a2b;--h5:#ff2d55;--hon:#10124a;--cell:rgba(255,255,255,.16);--paper:#fff}
body{transition:background-color .8s ease}
#net{position:fixed;inset:0;width:100%;height:100%;z-index:0;opacity:.55;pointer-events:none}
.nav{border-bottom:1px solid var(--line);background:inherit}.nav .brand small{opacity:.6;font-weight:500;font-family:var(--body);font-size:14px}.nav .cta{background:#fff;color:#1729d6;border:0}
.index{position:fixed;left:max(14px,1.4vw);top:50%;transform:translateY(-50%);z-index:5;opacity:0;transition:opacity .4s;font-family:var(--mono);font-size:11px;list-style:none;padding:0;margin:0}
.index li{display:flex;gap:10px;align-items:center;opacity:.45;transition:opacity .3s;line-height:2}.index li.on{opacity:1}.index li.on:before{content:"";width:18px;height:1px;background:#fff}
.in{padding-left:max(140px,9vw)}
.hero{position:relative;z-index:2;min-height:100vh;display:grid;grid-template-columns:auto 1fr;gap:0;padding-top:60px;border-bottom:1px solid var(--line)}
.vt{position:relative;width:min(24vw,250px);border-right:1px solid var(--line)}
.vt h1{position:absolute;left:0;bottom:0;transform-origin:left bottom;transform:rotate(-90deg) translate(0,100%);font-size:min(23vw,250px);line-height:.8;font-variation-settings:'wdth' 75;letter-spacing:-.04em;white-space:nowrap}
.hr{display:flex;flex-direction:column;justify-content:space-between;padding:48px max(24px,4vw) 40px}
.hr .big{font-family:var(--display);font-weight:700;font-size:clamp(34px,3.8vw,60px);line-height:1.02;letter-spacing:-.02em;max-width:900px;font-variation-settings:'wdth' 90}
.hr .lede{color:var(--muted)}.ctas{display:flex;gap:14px;margin-top:28px}.ctas a{padding:14px 22px;border:1px solid #fff;text-decoration:none;font-size:15px}.ctas a.p{background:#fff;color:#1729d6}
.code{font-family:var(--mono);font-size:12px;color:var(--muted);margin-top:22px}
.keys .key{border-top:1px solid var(--line);padding-top:16px}.keys{margin-top:40px}
.sec-head h2{font-variation-settings:'wdth' 82;font-size:clamp(44px,6.4vw,104px);letter-spacing:-.035em;line-height:.95}
.sec-head .kick{color:#fff;opacity:.75}
.steps li,.round,.voice,.saw,.actor,.br,.bet-viz,.dec,.harden,.dcard,.pre,.miss{background:rgba(255,255,255,.06);border:1px solid var(--line)}
.pull blockquote{font-variation-settings:'wdth' 80}.round.act{background:rgba(255,255,255,.14)}
.tog button.on,.filt button.on{background:#fff;color:var(--bg)}.memo-cta{background:#fff;color:#1729d6}.memo-cta .btn{background:#1729d6;color:#fff}
.hc.prop{outline-color:#fff}.br.on .bs{color:#1729d6}
@media (max-width:900px){.index{display:none}.in{padding-left:max(24px,4vw)}.hero{grid-template-columns:1fr}.vt{width:auto;height:150px;border-right:0;border-bottom:1px solid var(--line)}.vt h1{transform:none;position:static;font-size:96px}}""",
    hero=lambda C: (f'<canvas id="net" aria-hidden="true"></canvas><ol class="index">{"".join(f"<li data-i={i}>{i + 1:02d} {E(k)}</li>" for i, (_, k, *_r) in enumerate(SECTIONS))}</ol>'
                    f'<div class="hero" id="top"><div class="vt"><h1>Rehearse</h1></div><div class="hr"><div><p class="eyebrow" style="color:#fff">Edition · Vireon · Winter \'26</p>'
                    f'<p class="big">See how customers, rivals, regulators and your own people respond, before you commit €6M.</p>'
                    f'<p class="lede">{E(HERO_LEDE)}</p><div class="ctas"><a class="p" href="#found">Read the edition</a><a href="#watch">What\'s firing today</a></div>'
                    f'<p class="code">{E(CODELINE)}</p></div>{key_numbers(C)}</div></div>'),
    js="""window.STYLE_INIT=()=>{const cv=document.getElementById('net'),g=cv.getContext('2d');let W,H;const N=19;const nodes=[];
for(let i=0;i<N;i++){const a=i/N*Math.PI*2;nodes.push({a,r:.26+.12*((i*7)%5)/5,x:0,y:0,inside:[4,5,17,18].includes(i)});}
const size=()=>{W=cv.width=innerWidth*devicePixelRatio;H=cv.height=innerHeight*devicePixelRatio;};size();addEventListener('resize',size);
let focus='all',t=0;const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
function draw(){t+=rm?0:.002;g.clearRect(0,0,W,H);const cx=W*.62,cy=H*.5,R=Math.min(W,H);
nodes.forEach((n,i)=>{n.x=cx+Math.cos(n.a+t)*n.r*R;n.y=cy+Math.sin(n.a+t)*n.r*R*.8;});
g.lineWidth=devicePixelRatio;nodes.forEach((n,i)=>{const hot=focus==='all'||(focus==='inside'&&n.inside)||(focus==='outside'&&!n.inside);
g.strokeStyle=hot?'rgba(255,255,255,.45)':'rgba(255,255,255,.08)';g.beginPath();g.moveTo(cx,cy);g.lineTo(n.x,n.y);g.stroke();
const m=nodes[(i+5)%N];g.strokeStyle='rgba(255,255,255,.07)';g.beginPath();g.moveTo(n.x,n.y);g.lineTo(m.x,m.y);g.stroke();
g.fillStyle=hot?(n.inside?'#ffd23f':'#fff'):'rgba(255,255,255,.25)';g.beginPath();g.arc(n.x,n.y,(hot?4:2.5)*devicePixelRatio,0,7);g.fill();});
g.strokeStyle='#fff';g.beginPath();g.arc(cx,cy,22*devicePixelRatio,0,7);g.stroke();g.fillStyle='#fff';g.beginPath();g.arc(cx,cy,5*devicePixelRatio,0,7);g.fill();
requestAnimationFrame(draw);}draw();
const items=[...document.querySelectorAll('.index li')];
window.STYLE_SCROLL=(y,cur)=>{document.querySelector('.index').style.opacity=cur?1:0;const c=cur?cur.dataset.color:'#1729d6';document.body.style.backgroundColor=c;document.documentElement.style.setProperty('--bg',c);
items.forEach(li=>li.classList.toggle('on',cur&&+li.dataset.i===(+cur.dataset.sec-1)));
focus=cur&&cur.id==='found'?'inside':cur&&cur.id==='cast'?'all':cur&&cur.id==='watch'?'outside':'all';};
items.forEach(li=>li.onclick=()=>document.querySelectorAll('.sec')[+li.dataset.i].scrollIntoView({behavior:'smooth'}));};""")

# =========================================================================== 5 BOOT (retro OS)
BOOT_NAMES = ["MOVE.TXT", "FOUND.EXE", "CAST.DIR", "WATCHER.LOG", "BETS.XLS", "BREAKS.MAP", "OPTIONS.TBL", "DECIDE.CAL", "TRUST.DOC", "MEETING.PPT"]


def boot_wrap(sid, num, kicker, title, lede, inner):
    return (f'<section class="sec" id="{sid}" data-sec="{num}"><div class="in"><div class="win" data-reveal>'
            f'<div class="tb"><span class="tbt">{BOOT_NAMES[num - 1]} · {E(kicker)}</span><span class="tbb"><i>_</i><i>□</i><i>×</i></span></div>'
            f'<div class="menu"><span>File</span><span>Edit</span><span>View</span><span>Rehearse</span><span>Help</span></div>'
            f'<div class="wb"><div class="sec-head"><h2>{E(title)}</h2>{f"<p class=lede>{lede}</p>" if lede else ""}</div>{inner}</div>'
            f'<div class="sb"><span>{num:02d} of 10</span><span>Ready</span></div></div></div></section>')


BOOT = dict(
    title="Boot", fonts="family=IBM+Plex+Mono:wght@400;500;700", wrap=boot_wrap,
    css="""
:root{--bg:#3a12c8;--fg:#0b0630;--muted:#3b3566;--line:#0b0630;--card:#d9dcf3;--accent:#ff2d55;--accent2:#1b0a63;--onaccent:#fff;--warn:#d0001f;--ok:#0a7a3a;
--display:Arial,'Helvetica Neue',Helvetica,sans-serif;--body:Arial,'Helvetica Neue',Helvetica,sans-serif;--mono:'IBM Plex Mono',monospace;--dw:700;--qw:700;
--r:0;--r2:0;--r3:0;--h0:#e6e8f7;--h1:#c7c9ef;--h2c:#9e95e6;--h3:#6b50d8;--h4:#4a1fbf;--h5:#1b0a63;--cell:#b8bce4;--paper:#fffef2;--maxw:1160px;--secpad:60px}
body{font-weight:700;background:#3a12c8;color:#fff;font-size:15px}.key .kn{font-size:34px}.keys{grid-template-columns:repeat(4,minmax(0,1fr))}
body:before{content:"";position:fixed;inset:0;background:radial-gradient(#5634e0 1px,transparent 1px) 0 0/18px 18px;z-index:0;pointer-events:none}
.nav{background:#9aa6d4;color:#0b0630;height:40px;border-bottom:2px solid #0b0630;box-shadow:inset 0 -2px 0 #fff}.nav .links a{opacity:1}.nav .cta{border-radius:0;border:2px solid #0b0630;background:#d9dcf3;box-shadow:2px 2px 0 #0b0630}
.prog{top:40px;height:4px;background:#ff2d55}
.win{background:#9aa6d4;border:2px solid #0b0630;box-shadow:6px 6px 0 #0b0630;color:#0b0630}
.tb{display:flex;justify-content:space-between;align-items:center;background:#0b0630;color:#fff;padding:6px 10px;font-size:13px;letter-spacing:.04em}
.tbb i{display:inline-grid;place-items:center;width:20px;height:18px;margin-left:4px;background:#9aa6d4;color:#0b0630;font-style:normal;font-size:12px;border:1px solid #fff}
.menu{display:flex;gap:18px;padding:5px 12px;font-size:12.5px;border-bottom:2px solid #0b0630;background:#c4cbe9}.menu span:first-letter{text-decoration:underline}
.wb{padding:30px;background:#e6e8f7;margin:8px;border:2px inset #fff}.sb{display:flex;justify-content:space-between;padding:4px 12px;font:12px var(--mono);border-top:2px solid #0b0630}
.sec-head{margin-bottom:34px}.sec-head h2{font-size:clamp(28px,3.6vw,48px);letter-spacing:-.01em}.lede{color:#3b3566}
.steps li,.round,.voice,.saw,.actor,.br,.bet-viz,.dec,.harden,.dcard,.pre,.miss{background:#fff;border:2px solid #0b0630;box-shadow:3px 3px 0 #0b0630}
.chart .ax{stroke:#9aa6d4}.round.act{background:#fffef2;box-shadow:5px 5px 0 #ff2d55}
.tog,.filt{border:2px solid #0b0630;border-radius:0;background:#fff}.tog button,.filt button{border-radius:0}.tog button.on,.filt button.on{background:#0b0630;color:#fff}
.hero{position:relative;z-index:2;min-height:100vh;display:grid;place-items:center;padding:90px 20px 60px}
.hero .win{max-width:980px;width:100%}.hero h1{font-size:clamp(34px,5vw,68px);letter-spacing:-.02em;line-height:1.02}
.ctas{display:flex;gap:12px;margin-top:24px}.ctas a{padding:8px 22px;border:2px solid #0b0630;background:#d9dcf3;box-shadow:2px 2px 0 #0b0630;text-decoration:none;color:#0b0630}.ctas a:active{box-shadow:none;transform:translate(2px,2px)}
.code{font:13px var(--mono);margin-top:18px;color:#3b3566}.keys{margin-top:28px}.key{background:#fff;border:2px solid #0b0630;padding:14px}
.blocks{font-family:var(--mono);letter-spacing:-1px;color:#1b0a63}
#loader{position:fixed;inset:0;z-index:100;display:grid;place-items:center;background:#000}#loader .win{width:min(520px,92vw)}#loader .wb{font-size:14px}
#loader table{width:100%;border-collapse:collapse}#loader td{padding:3px 0}#loader td:last-child{text-align:right;font-family:var(--mono)}
#loader .barx{height:18px;border:2px solid #0b0630;margin-top:12px;background:#fff}#loader .barx i{display:block;height:100%;width:0;background:repeating-linear-gradient(90deg,#1b0a63 0 12px,transparent 12px 14px)}
#loader button{margin-top:14px;width:100%;padding:8px;border:2px solid #0b0630;background:#d9dcf3;box-shadow:2px 2px 0 #0b0630;visibility:hidden}
.task{position:fixed;left:0;right:0;bottom:0;height:38px;z-index:60;background:#9aa6d4;border-top:2px solid #fff;display:flex;gap:4px;align-items:center;padding:0 6px;font-size:12px;color:#0b0630;overflow-x:auto}
.task a{padding:5px 9px;border:2px solid #0b0630;background:#d9dcf3;text-decoration:none;white-space:nowrap}.task a.on{background:#fff;box-shadow:inset 2px 2px 0 #9aa6d4}.task .clk{margin-left:auto;font-family:var(--mono);padding:0 10px}
.foot{color:#fff;border-top-color:#fff;padding-bottom:80px}.memo-cta{background:#ff2d55;border:2px solid #0b0630;box-shadow:4px 4px 0 #0b0630}.memo-cta .btn{border-radius:0;border:2px solid #0b0630}
.hc{border:2px solid #0b0630}.receipt{box-shadow:4px 4px 0 #0b0630}""",
    hero=lambda C: f"""<div id="loader" role="dialog" aria-label="Loading"><div class="win"><div class="tb"><span>Rehearsal in progress</span><span class="tbb"><i>×</i></span></div>
<div class="wb"><b>REHEARSE.EXE · VIREON 2026</b><table><tr><td>Worlds rehearsed:</td><td id="lw">0</td></tr><tr><td>Actor replies recorded:</td><td id="la">0</td></tr>
<tr><td>Plans compared:</td><td id="lp">0</td></tr><tr><td>Problems found in the data:</td><td id="li">0</td></tr></table>
<div class="barx"><i id="lb"></i></div><div id="lt" style="margin-top:8px;font-size:12px">Rehearsing until the site is done loading (0%)</div>
<button id="lgo">Press HERE to enter</button></div></div></div>
<div class="hero" id="top"><div class="win"><div class="tb"><span class="tbt">REHEARSE.EXE</span><span class="tbb"><i>_</i><i>□</i><i>×</i></span></div>
<div class="wb"><p class="eyebrow" style="color:#ff2d55">Strategic response simulation · Vireon</p><h1>Rehearse the decision before you make it.</h1>
<p class="lede" style="margin-top:16px">{E(HERO_LEDE)}</p><div class="ctas"><a href="#found">OK, show me</a><a href="#watch">Today's tripwires</a></div>
<p class="code">C:\\&gt; {E(CODELINE)}</p>{key_numbers(C)}</div><div class="sb"><span>800 worlds</span><span>19 actors · 3 rounds</span></div></div></div>
<nav class="task" aria-label="Sections">{''.join(f'<a href="#{s[0]}">{n}</a>' for s, n in zip(SECTIONS, BOOT_NAMES))}<span class="clk" id="clk"></span></nav>""",
    js="""window.STYLE_INIT=()=>{const L=document.getElementById('loader');const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const tgt={lw:800,la:15200,lp:20,li:20};let k=0;const go=()=>{L.remove();sessionStorage.setItem('booted','1');};
if(rm||sessionStorage.getItem('booted')){L.remove();}else{const step=()=>{k=Math.min(1,k+.012);for(const id in tgt)document.getElementById(id).textContent=Math.round(tgt[id]*k).toLocaleString('en');
document.getElementById('lb').style.width=(k*100)+'%';document.getElementById('lt').textContent=k<1?'Rehearsing until the site is done loading ('+Math.round(k*100)+'%)':'Rehearsal complete';
if(k<1)requestAnimationFrame(step);else{const b=document.getElementById('lgo');b.style.visibility='visible';b.focus();b.onclick=go;}};step();}
const c=document.getElementById('clk');const tick=()=>c.textContent=new Date().toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit'});tick();setInterval(tick,15000);
const tl=[...document.querySelectorAll('.task a')];window.STYLE_SCROLL=(y,cur)=>tl.forEach(a=>a.classList.toggle('on',cur&&a.getAttribute('href')==='#'+cur.id));};""")

# =========================================================================== 6 WORDMARK
WORDMARK = dict(
    title="Wordmark", fonts="family=Archivo:wdth,wght@62..125,400..900&family=Space+Mono:wght@400;700&family=Inter+Tight:wght@400;500;600",
    body_class="scramble",
    css="""
:root{--bg:#141414;--fg:#f2f0eb;--muted:#9a978f;--line:rgba(242,240,235,.14);--card:rgba(242,240,235,.04);--accent:#ff4a1c;--accent2:#f2f0eb;
--onaccent:#141414;--warn:#ff4a1c;--ok:#d7ff3a;--display:Archivo,sans-serif;--dw:800;--body:'Inter Tight',sans-serif;--mono:'Space Mono',monospace;
--r:0;--r2:0;--r3:0;--h0:#1f1f1f;--h1:#2e2a27;--h2c:#5a3324;--h3:#9b3b1e;--h4:#d4441c;--h5:#ff4a1c;--cell:rgba(242,240,235,.1);--paper:#f2f0eb}
#bg{position:fixed;inset:0;width:100%;height:100%;z-index:0;opacity:.75}
.nav{mix-blend-mode:difference;color:#fff}.nav .links a{font-family:var(--mono);font-size:11px;text-transform:uppercase}.nav .brand{font-stretch:125%;text-transform:uppercase}.nav .brand small{font-family:var(--mono);font-size:10px}
.nav .cta{border-radius:0;font-family:var(--mono);text-transform:uppercase;font-size:11px}
.hero{position:relative;z-index:2;height:100vh;min-height:680px;display:flex;flex-direction:column;justify-content:space-between;overflow:hidden}
.wm{font-family:Archivo;font-weight:900;font-stretch:125%;font-size:15.2vw;line-height:.74;letter-spacing:-.045em;white-space:nowrap;text-transform:uppercase;user-select:none}
.wm.top{margin-top:-1.6vw;padding-left:1vw;font-size:13.6vw}.wm.bot{margin-bottom:-2.8vw;text-align:right;padding-right:1vw;color:var(--accent)}
.wm span{display:inline-block;transition:transform .2s}
.mid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:30px;padding:0 max(24px,3vw);font-family:var(--mono);font-size:12.5px;text-transform:uppercase;align-items:end}
.mid p{max-width:420px;line-height:1.6}.mid .typed:after{content:"▮";animation:bl 1s steps(1) infinite;color:var(--accent)}@keyframes bl{50%{opacity:0}}
.brk{display:inline-block;position:relative;padding:12px 18px;text-decoration:none;font-family:var(--mono);font-size:12px;text-transform:uppercase;margin-right:8px}
.brk:before,.brk:after{content:"";position:absolute;width:9px;height:9px;border:1px solid currentColor}.brk:before{top:0;left:0;border-right:0;border-bottom:0}.brk:after{bottom:0;right:0;border-left:0;border-top:0}
.brk.p{background:var(--accent);color:#141414}
.vlab{position:absolute;right:max(16px,1.4vw);top:50%;writing-mode:vertical-rl;font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.2em;color:var(--muted)}
#pix{position:absolute;inset:0;z-index:3;pointer-events:none}
.keysband{position:relative;z-index:2;padding:90px max(24px,4vw) 30px;max-width:1300px;margin:0 auto}
.keys .key{border-top:1px solid var(--accent);padding-top:14px}.key .kn{font-stretch:110%}
.sec-head h2{font-stretch:112%;text-transform:uppercase;letter-spacing:-.035em;font-size:clamp(40px,6.6vw,110px);line-height:.88}
.sec-head .kick,.sec-head .num{font-family:var(--mono)}
.sec:after{content:"";position:absolute;left:0;right:0;bottom:0;height:24px;background:linear-gradient(90deg,var(--accent) 0 3%,transparent 3% 9%,var(--accent) 9% 11%,transparent 11% 31%,var(--accent) 31% 33%,transparent 33% 70%,var(--accent) 70% 72%,transparent 72% 93%,var(--accent) 93% 96%,transparent 96%);opacity:.75}
.pull blockquote{text-transform:uppercase;font-stretch:115%;letter-spacing:-.04em;font-size:clamp(40px,7vw,120px);line-height:.92}
.pull blockquote span{opacity:.12}
.round.act{border-color:var(--accent)}.btn{border-radius:0}.memo-cta{background:var(--accent);color:#141414}.memo-cta .btn{background:#141414;color:var(--fg)}
.tog button.on,.filt button.on{background:var(--accent);color:#141414}
@media (max-width:900px){.mid{grid-template-columns:1fr}.mid p:nth-child(3){display:none}.wm{font-size:22vw}}""",
    hero=lambda C: f"""<canvas id="bg" aria-hidden="true"></canvas><div class="hero" id="top"><div class="wm top" aria-hidden="true">Rehearse</div>
<div class="mid"><p class="typed" data-type="{E('Rehearse the decision before you make it. ' + HERO_LEDE)}"></p>
<p>{E(CODELINE)}</p><div><a class="brk p" href="#found">See what it found</a><a class="brk" href="#watch">Today</a></div></div>
<div class="wm bot" id="wm" aria-label="Rehearse Vireon 26"><span>V</span><span>i</span><span>r</span><span>e</span><span>o</span><span>n</span><span>&nbsp;</span><span>'</span><span>2</span><span>6</span></div>
<div class="vlab">Strategic response simulation · 800 worlds</div><canvas id="pix" aria-hidden="true"></canvas></div>
<div class="keysband">{key_numbers(C)}</div>""",
    frag=NOISE + """void main(){vec2 uv=gl_FragCoord.xy/r;vec2 p=uv*vec2(r.x/r.y,1.)*1.2;
 float f=fbm(p*1.5+vec2(t*.03,-t*.01)+fbm(p*2.+t*.02));float m=smoothstep(.35,.95,f)*smoothstep(1.,.2,uv.y);
 vec3 col=vec3(.078)+m*vec3(.16,.15,.14);gl_FragColor=vec4(col,1.);}""",
    js="""window.STYLE_INIT=()=>{shaderBG(document.getElementById('bg'),document.getElementById('fs').textContent,.45);
const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const ty=document.querySelector('.typed');const full=ty.dataset.type;let i=0;const tw=()=>{ty.textContent=full.slice(0,i);if(i++<full.length)setTimeout(tw,rm?0:14);};tw();
const cv=document.getElementById('pix'),g=cv.getContext('2d');const B=26;let cells=[];
const size=()=>{cv.width=cv.clientWidth;cv.height=cv.clientHeight;cells=[];for(let y=0;y<cv.height;y+=B)for(let x=0;x<cv.width;x+=B)cells.push({x,y,d:Math.random()*900+(y/cv.height)*500});};size();
if(!rm){const t0=performance.now();const f=()=>{const e=performance.now()-t0;g.clearRect(0,0,cv.width,cv.height);let live=0;
cells.forEach(c=>{if(e<c.d){live++;g.fillStyle=Math.random()<.04?'#ff4a1c':'#141414';g.fillRect(c.x,c.y,B,B);}});if(live)requestAnimationFrame(f);else cv.remove();};f();}else cv.remove();
const wm=document.getElementById('wm');addEventListener('pointermove',e=>{if(rm)return;const dx=(e.clientX/innerWidth-.5),dy=(e.clientY/innerHeight-.5);
[...wm.children].forEach((s,k)=>{s.style.transform=`translateY(${dy*-14*Math.sin(k)}px) skewX(${dx*-8}deg)`;});});};""")

# =========================================================================== 7 GRID
GRID = dict(
    title="Grid", fonts="family=Manrope:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500",
    css="""
:root{--bg:#fff;--fg:#1e1919;--muted:#637282;--line:#d7dde4;--card:#fff;--accent:#0061fe;--accent2:#ff8c19;--onaccent:#fff;--warn:#e5342b;--ok:#0f8a4b;
--display:Manrope,sans-serif;--dw:800;--body:Manrope,sans-serif;--mono:'JetBrains Mono',monospace;--r:0;--r2:0;--r3:0;
--h0:#eaf2ff;--h1:#c4dafe;--h2c:#86b4fe;--h3:#3d8bfe;--h4:#0061fe;--h5:#002f8a;--cell:#eef1f5;--paper:#fff;--gap:0px}
body:before{content:"";position:fixed;inset:0;pointer-events:none;z-index:1;background:linear-gradient(90deg,rgba(0,97,254,.13) 1px,transparent 1px) 0 0/calc(100%/12) 100%}
.nav{background:#fff;border-bottom:1px solid var(--line)}.nav .brand{font-weight:800}.nav .brand small{font-weight:500;color:var(--muted);font-size:14px}.nav .cta{background:var(--accent);color:#fff;border:0;border-radius:0}
.hero{position:relative;z-index:2;padding:120px max(24px,4vw) 60px;max-width:1400px;margin:0 auto;display:grid;grid-template-columns:repeat(12,1fr);gap:0}
.hero .ht{grid-column:1/8;padding:30px 30px 30px 0}.hero h1{font-size:clamp(48px,6.4vw,104px);letter-spacing:-.045em;line-height:.95;color:var(--accent)}
.hero .lede{color:var(--fg)}.ctas{display:flex;gap:10px;margin-top:30px}.ctas a{padding:14px 22px;text-decoration:none;border:1.5px solid var(--fg);font-weight:600}.ctas a.p{background:var(--accent);color:#fff;border-color:var(--accent)}
.code{font-family:var(--mono);font-size:12.5px;color:var(--muted);margin-top:24px}
.mosaic{grid-column:8/13;display:grid;grid-template-columns:repeat(4,1fr);grid-auto-rows:minmax(90px,auto);gap:0}
.mosaic div{padding:14px;font-weight:700;font-size:14px;display:flex;flex-direction:column;justify-content:space-between;transform:translate(var(--tx,0),var(--ty,0));opacity:0;transition:transform 1s cubic-bezier(.2,.7,.2,1),opacity .6s}
.mosaic.go div{transform:none;opacity:1}.mosaic b{font-size:34px;letter-spacing:-.03em}
.m1{grid-column:span 2;grid-row:span 2;background:#0061fe;color:#fff}.m2{grid-column:span 2;background:#fad24b}.m3{background:#ff8c19}.m4{background:#1e1919;color:#fff}
.m5{grid-column:span 2;background:#b4dc19}.m6{grid-column:span 2;background:#c8aff0}.m7{grid-column:span 2;background:#ff5a5f;color:#fff}
.keysband{position:relative;z-index:2;max-width:1400px;margin:0 auto;padding:0 max(24px,4vw) 40px}
.keys{border:1px solid var(--line)}.keys .key{padding:24px;border-right:1px solid var(--line)}.keys .key:last-child{border-right:0}.key .kn{color:var(--accent)}
.sec{border-top:1px solid var(--line)}.sec-head h2{letter-spacing:-.045em}.sec-head .num{color:var(--accent)}
.steps,.dcards,.pres,.misses,.tiles,.facts,.facts4,.voices{border-left:1px solid var(--line);border-top:1px solid var(--line)}
.steps li,.dcard,.pre,.miss,.tile,.fact,.f4,.voice{border:0;border-right:1px solid var(--line);border-bottom:1px solid var(--line);padding:24px;background:#fff}
.steps li:nth-child(1){background:#0061fe;color:#fff}.steps li:nth-child(1) span{color:#dce8ff!important}.steps li:nth-child(4){background:#fad24b}.steps li:nth-child(6){background:#1e1919;color:#fff}
.tile:nth-child(1){background:#b4dc19}.tile:nth-child(4){background:#c8aff0}.miss{border-color:var(--line)}.misses .miss:first-child{background:#ff5a5f;color:#fff}.misses .miss:first-child .mt,.misses .miss:first-child p{color:#fff}
.round,.saw,.actor,.br,.bet-viz,.dec,.harden{border:1px solid var(--line)}.round.act{border-color:var(--accent);box-shadow:inset 4px 0 0 var(--accent)}
.actor.inside{background:#eaf2ff}.memo-cta{background:#0061fe}.memo-cta .btn{border-radius:0}.tog,.filt{border-radius:0}.tog button,.filt button{border-radius:0}
@media (max-width:900px){.hero .ht,.mosaic{grid-column:1/13}}""",
    hero=lambda C: f"""<div class="hero" id="top"><div class="ht"><p class="eyebrow">Strategic response simulation · Vireon</p><h1>Rehearse the decision before you make it.</h1>
<p class="lede" style="margin-top:24px">{E(HERO_LEDE)}</p><div class="ctas"><a class="p" href="#found">See what it found</a><a href="#watch">Today's readings</a></div><p class="code">{E(CODELINE)}</p></div>
<div class="mosaic" id="mos"><div class="m1" style="--tx:-40px;--ty:30px"><span>Live worlds</span><b>800</b></div><div class="m2" style="--ty:-40px"><span>Actors</span><b>19</b></div>
<div class="m3" style="--tx:40px"><span>Rounds</span><b>3</b></div><div class="m4" style="--ty:40px"><span>Plans</span><b>8</b></div>
<div class="m5" style="--tx:-30px"><span>Pay plan cuts effort</span><b>{round(C['hero']['cut'][0] / C['hero']['cut'][1] * 100)}%</b></div><div class="m6" style="--ty:30px"><span>Problems in the data</span><b>20</b></div>
<div class="m7" style="--tx:30px;--ty:20px"><span>Tariff levels that keep both decisions safe</span><b>0</b></div></div></div>
<div class="keysband">{key_numbers(C)}</div>""",
    js="""window.STYLE_INIT=()=>{requestAnimationFrame(()=>setTimeout(()=>document.getElementById('mos').classList.add('go'),120));};""")

# =========================================================================== 8 ATENOS (editorial, in the judges' own register)
ATENOS = dict(
    title="Atenos", fonts="family=Newsreader:ital,opsz,wght@0,6..72,300..600;1,6..72,300..500&family=Public+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400",
    css="""
:root{--bg:#f7f6f2;--fg:#131a2e;--muted:#5d6478;--line:#dcdacf;--card:#fff;--accent:#0d1b3d;--accent2:#b8873a;--onaccent:#fff;--warn:#b3261e;--ok:#1e6b47;
--display:Newsreader,serif;--dw:400;--qw:400;--body:'Public Sans',sans-serif;--mono:'IBM Plex Mono',monospace;--r:999px;--r2:4px;--r3:2px;
--h0:#eef0f5;--h1:#d5dae6;--h2c:#aab4cc;--h3:#6b7aa0;--h4:#33456f;--h5:#0d1b3d;--cell:#e6e4dc;--paper:#fffdf7;--maxw:1120px}
.nav{color:#fff}.nav.solid{background:#0d1b3d}.nav .brand{font-weight:500}.nav .brand small{font-family:var(--body);font-size:13px;opacity:.6}.nav .cta{border-color:rgba(255,255,255,.5)}
.hero{position:relative;z-index:2;min-height:96vh;background:radial-gradient(1200px 600px at 70% -10%,#2a3f7a,transparent 60%),linear-gradient(#0a1530,#0d1b3d);color:#fff;
display:flex;flex-direction:column;justify-content:flex-end;padding:140px max(24px,6vw) 80px;overflow:hidden}
#stars{position:absolute;inset:0;width:100%;height:100%;z-index:-1}
.hero h1{font-size:clamp(50px,7vw,112px);line-height:1;font-weight:300;letter-spacing:-.02em;max-width:1050px}.hero h1 i{font-weight:300}
.hero .lede{color:rgba(255,255,255,.75);margin-top:28px}.hero .eyebrow{color:#d7b46a}
.ctas{display:flex;gap:16px;margin-top:34px}.ctas a{color:#fff;text-decoration:none;padding:13px 22px;border:1px solid rgba(255,255,255,.4);border-radius:999px}.ctas a.p{background:#fff;color:#0d1b3d}
.code{font-family:var(--mono);font-size:12.5px;color:rgba(255,255,255,.55);margin-top:28px}
.question{margin-top:60px;max-width:820px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.05);padding:22px 26px;font-family:var(--display);font-size:22px;line-height:1.35}
.question small{display:block;font-family:var(--body);font-size:12px;text-transform:uppercase;letter-spacing:.1em;color:#d7b46a;margin-bottom:8px}
.keysband{max-width:1120px;margin:0 auto;padding:70px max(24px,4vw) 0}.keys .key{border-top:1px solid var(--fg);padding-top:16px}.key .kn{font-weight:400}
.sec-head h2{font-weight:300;letter-spacing:-.015em}.sec-head .num,.sec-head .kick{color:var(--accent2)}
.pull blockquote{font-weight:300;font-style:italic;letter-spacing:-.02em}.pull blockquote span{opacity:.2}
.voice blockquote{font-style:italic}.round.act{border-color:var(--accent)}.memo-cta{background:#0d1b3d;border-radius:4px}
.tog button.on,.filt button.on{background:var(--accent);color:#fff}""",
    hero=lambda C: f"""<div class="hero" id="top"><canvas id="stars" aria-hidden="true"></canvas><p class="eyebrow">Atenos challenge · Strategic Response Simulation</p>
<h1>See the response <i>before</i> you move.</h1><p class="lede" style="max-width:720px">{E(HERO_LEDE)}</p>
<div class="ctas"><a class="p" href="#found">What the rehearsal found</a><a href="#meeting">Take it into the meeting</a></div><p class="code">{E(CODELINE)}</p>
<div class="question"><small>The question</small>How might AI help a leadership team find out how others, outside and inside the company, will respond to a strategic move, before they commit to it?</div></div>
<div class="keysband">{key_numbers(C)}</div>""",
    js="""window.STYLE_INIT=()=>{const cv=document.getElementById('stars'),g=cv.getContext('2d');const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
let S=[];const size=()=>{cv.width=cv.clientWidth*devicePixelRatio;cv.height=cv.clientHeight*devicePixelRatio;S=Array.from({length:220},()=>({x:Math.random()*cv.width,y:Math.random()*cv.height,r:Math.random()*1.3+.2,p:Math.random()*6}));};size();addEventListener('resize',size);
const f=t=>{g.clearRect(0,0,cv.width,cv.height);S.forEach(s=>{g.globalAlpha=.25+.35*Math.sin(s.p+t/1400);g.fillStyle='#fff';g.beginPath();g.arc(s.x,s.y,s.r*devicePixelRatio,0,7);g.fill();});if(!rm)requestAnimationFrame(f);};f(0);};""")

STYLES = {"signal": SIGNAL, "glass": GLASS, "terrain": TERRAIN, "editions": EDITIONS, "boot": BOOT, "wordmark": WORDMARK, "grid": GRID, "atenos": ATENOS}

# =========================================================================== 9 CHAUFFEUR: Editions layout, a premium private-driver palette
CH_THEMES = [("#0f1319", "dark"), ("#0f63bd", "dark"), ("#fbf8f2", "light"), ("#0c4481", "dark"), ("#0f1319", "dark"),
             ("#eef1f3", "light"), ("#0f63bd", "dark"), ("#fbf8f2", "light"), ("#0f1319", "dark"), ("#0c4481", "dark")]


def chauffeur_wrap(sid, num, kicker, title, lede, inner):
    bg, th = CH_THEMES[num - 1]
    return (f'<section class="sec" id="{sid}" data-sec="{num}" data-color="{bg}" data-theme="{th}"><div class="in">'
            f'<div class="sec-head" data-reveal><span class="kick">{num:02d} · {E(kicker)}</span><h2>{E(title)}</h2>'
            f'{f"<p class=lede>{lede}</p>" if lede else ""}</div>{inner}</div></section>')


CHAUFFEUR = dict(EDITIONS)
CHAUFFEUR.update(
    title="Chauffeur", wrap=chauffeur_wrap,
    fonts="family=Geist:wght@300;400;500;600&family=Geist+Mono:wght@400;500&family=Instrument+Serif:ital@0;1",
    css=EDITIONS["css"].replace("'Bricolage Grotesque',sans-serif;--dw:800;--body:'Inter Tight',sans-serif;--mono:'JetBrains Mono',monospace;",
                                "'Instrument Serif',serif;--dw:400;--qw:400;--body:Geist,sans-serif;--mono:'Geist Mono',monospace;")
    + """
:root{--bg:#0f1319;--accent:#aecff3;--accent2:#7aabe1;--onaccent:#0f1319;--warn:#ff6a4d;--ok:#7fdd9b;
--h0:rgba(174,207,243,.10);--h1:rgba(174,207,243,.24);--h2c:#7aabe1;--h3:#0f63bd;--h4:#0c4481;--h5:#e02900;--hon:#fff}
body{transition:background-color .8s ease,color .8s ease}
body[data-theme=light]{--fg:#0f1319;--muted:#6e6e73;--line:rgba(15,19,25,.16);--card:rgba(255,255,255,.7);--accent:#0f63bd;--accent2:#0c4481;--onaccent:#fff;
 --warn:#e02900;--ok:#1b945a;--cell:rgba(15,19,25,.1);--h0:#e7f0ff;--h1:#b4d2ff;--h2c:#7aabe1;--h3:#0f63bd;--h4:#0c4481;--h5:#0f1319;color:#0f1319}
body[data-theme=light] .nav .cta{background:#0f1319;color:#fbf8f2}body[data-theme=light] #net{opacity:.25;filter:invert(1)}
.nav .cta{background:#fbf8f2;color:#0f1319}
.vt h1{font-family:'Instrument Serif',serif;font-weight:400;font-style:italic;font-variation-settings:normal;letter-spacing:-.02em}
.hr .big{font-family:'Instrument Serif',serif;font-weight:400;font-variation-settings:normal;font-size:clamp(40px,4.6vw,74px);line-height:1}
.sec-head h2{font-variation-settings:normal;letter-spacing:-.015em;line-height:1;font-size:clamp(46px,6.6vw,108px)}
.sec-head h2,.pull blockquote,.voice blockquote,.hr .big{font-feature-settings:"liga","dlig"}
.pull blockquote{font-variation-settings:normal;font-style:italic;letter-spacing:-.02em;line-height:1}
.key .kn,.fact b,.f4 b,.tile b,.dn,.hc,.g400-n,.wdate,.bet-v{font-family:Geist,sans-serif;font-weight:300;letter-spacing:-.04em}
.ctas a.p{background:#fbf8f2;color:#0f1319;border-color:#fbf8f2}.ctas a{border-color:rgba(251,248,242,.5)}
.memo-cta{background:#0f63bd;color:#fff}.memo-cta .btn{background:#fbf8f2;color:#0f1319}
.tog button.on,.filt button.on{background:var(--fg);color:var(--bg)}.hc.prop{outline-color:var(--fg)}.br.on .bs{color:var(--onaccent)}
.hero{background:radial-gradient(900px 500px at 75% 30%,rgba(15,99,189,.35),transparent 60%)}
.sec-head .kick,.index,.eyebrow{color:var(--fg)!important}.index li.on:before{background:var(--fg)}""",
    hero=lambda C: EDITIONS["hero"](C).replace("Edition · Vireon · Winter '26", "Vireon · Winter '26 · A rehearsal"),
    js=EDITIONS["js"].replace("const c=cur?cur.dataset.color:'#1729d6';document.body.style.backgroundColor=c;",
                              "const c=cur?cur.dataset.color:'#0f1319';document.body.style.backgroundColor=c;document.body.dataset.theme=cur?cur.dataset.theme:'dark';")
                     .replace("'#ffd23f'", "'#aecff3'"))
STYLES["chauffeur"] = CHAUFFEUR
