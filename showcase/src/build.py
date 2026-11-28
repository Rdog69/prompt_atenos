"""Build out/<style>/index.html for every style, plus out/index.html (the picker). Fonts are copied next to the pages."""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from core import BASE_CSS, JS, SHADER_JS, body, default_wrap  # noqa: E402
from styles import STYLES, foot, nav  # noqa: E402

C = json.load(open(os.path.join(HERE, "content.json"), encoding="utf-8"))
OUT = os.path.join(HERE, "..", "site")  # the deployable folder (also holds game/)
FONTS = os.path.expanduser("~/Library/Fonts/")
os.makedirs(os.path.join(OUT, "fonts"), exist_ok=True)

DESC = {"signal": "Dark cockpit, signal-line shader, live readout", "glass": "Liquid violet shader under frosted glass",
        "terrain": "Topographic contours, survey coordinates", "editions": "Chapters change colour, actor network behind",
        "boot": "Retro OS: every section is a window", "wordmark": "Giant cropped type, pixel reveal, mist",
        "grid": "Visible blue grid, colour mosaic", "atenos": "Editorial navy and serif, in Atenos's own register",
        "chauffeur": "Editions layout in a premium private-driver palette: black, cream, blue"}

for key, S in STYLES.items():
    faces = ""
    for fam, f in S.get("local", []):
        shutil.copy(FONTS + f, os.path.join(OUT, "fonts", f))
        fmt = "opentype" if f.endswith(".otf") else "truetype"
        faces += f"@font-face{{font-family:'{fam}';src:url('../fonts/{f}') format('{fmt}');font-display:swap}}"
    shader = f'<script id="fs" type="x-shader/x-fragment">{S["frag"]}</script>' if S.get("frag") else ""
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Rehearse · {S['title']}</title><meta name="description" content="Rehearse: a strategic response simulation for Vireon (Atenos challenge).">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{S['fonts']}&display=swap">
<style>{faces}{BASE_CSS}{S['css']}</style></head><body class="{S.get('body_class', '')}">
{nav()}<main>{S['hero'](C)}{body(C, S.get('wrap', default_wrap))}</main>{foot()}
{shader}<script>{SHADER_JS}{S.get('js', '')}</script><script>{JS}</script></body></html>"""
    os.makedirs(os.path.join(OUT, key), exist_ok=True)
    open(os.path.join(OUT, key, "index.html"), "w", encoding="utf-8").write(page)
    print(f"{key:9s} {len(page) // 1024} KB")

cards = "".join(f'<a href="{k}/"><span>{i + 1:02d}</span><b>{STYLES[k]["title"]}</b><em>{DESC[k]}</em></a>' for i, k in enumerate(STYLES))
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Rehearse · nine styles</title>
<style>body{{margin:0;background:#0e0e10;color:#f2f0eb;font:16px/1.5 system-ui,sans-serif;padding:8vh 6vw}}h1{{font-size:clamp(40px,6vw,84px);margin:0 0 10px;letter-spacing:-.03em}}
p{{color:#9a978f;max-width:640px}}.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;margin-top:40px}}
a{{display:flex;flex-direction:column;gap:6px;padding:22px;border:1px solid #2a2a2e;color:inherit;text-decoration:none;border-radius:10px;transition:.2s}}a:hover{{border-color:#ff4a1c;transform:translateY(-2px)}}
a span{{font:12px monospace;color:#ff4a1c}}.feat{{margin-bottom:48px;border-color:#e9c46a;background:linear-gradient(120deg,rgba(233,196,106,.14),transparent)}}.feat b{{font-size:34px}}a b{{font-size:24px}}a em{{font-style:normal;color:#9a978f;font-size:14px}}</style></head>
<body><a class="feat" href="game/"><span>New · 3D</span><b>The Board: play Vireon's CEO</b><em>Pick a move, guess how often it fails, then watch 18 AI actors react in their recorded words.</em></a><h1>Rehearse, nine styles.</h1><p>The same full site (ten sections, every number from the engine) in nine visual directions. Pick one.</p><div class="g">{cards}</div></body></html>""")
print("picker ok")
