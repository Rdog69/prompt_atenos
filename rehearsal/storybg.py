"""Background art for /story, drawn in code: simplified map outlines (lon/lat, hand-simplified) and an actor network.

Each function returns an inline SVG. Lines carry pathLength="1" so CSS can draw them in when a chapter arrives
(section.seen). Nothing here is data the page relies on; it's decoration that names the place each chapter is about.
"""
from __future__ import annotations

import math
import random

# Contiguous United States, clockwise from the Pacific north-west (lon, lat).
USA = [[(-124.7, 48.4), (-123.0, 49.0), (-95.2, 49.0), (-94.8, 49.3), (-94.6, 48.7), (-93.0, 48.6), (-89.6, 48.0),
        (-87.0, 46.5), (-84.6, 46.5), (-83.6, 45.8), (-82.5, 43.0), (-82.5, 42.6), (-79.0, 42.8), (-79.0, 43.2),
        (-76.5, 43.6), (-75.0, 44.9), (-71.5, 45.0), (-70.0, 46.7), (-69.2, 47.4), (-67.8, 47.1), (-67.8, 45.7),
        (-67.0, 44.8), (-70.2, 43.6), (-70.6, 42.6), (-70.0, 41.8), (-71.5, 41.3), (-73.9, 40.6), (-74.0, 39.5),
        (-75.0, 38.8), (-75.9, 37.0), (-76.0, 36.5), (-75.5, 35.2), (-77.0, 34.5), (-78.9, 33.6), (-80.0, 32.5),
        (-81.4, 31.0), (-80.6, 28.5), (-80.0, 26.5), (-80.4, 25.2), (-81.1, 25.1), (-81.8, 26.5), (-82.7, 28.0),
        (-82.8, 29.2), (-84.0, 30.0), (-85.4, 29.7), (-87.5, 30.3), (-89.0, 30.3), (-89.4, 29.2), (-90.2, 29.1),
        (-91.5, 29.4), (-93.8, 29.7), (-95.0, 29.3), (-96.6, 28.0), (-97.4, 27.2), (-97.2, 25.9), (-99.1, 26.4),
        (-99.5, 27.5), (-100.3, 28.3), (-101.4, 29.8), (-102.4, 29.8), (-103.1, 29.0), (-104.4, 29.6), (-106.5, 31.8),
        (-108.2, 31.8), (-108.2, 31.3), (-111.0, 31.3), (-114.8, 32.5), (-117.1, 32.5), (-118.5, 34.0), (-120.6, 34.6),
        (-121.9, 36.6), (-122.5, 37.8), (-123.8, 39.8), (-124.3, 41.0), (-124.5, 42.8), (-124.0, 46.2)]]

# Southeast Asia: mainland (north edge runs off the crop), Sumatra, Java, Borneo, Sulawesi, Luzon, Mindanao, Palawan.
SEA = [
    [(91.5, 24.0), (112.0, 24.0), (110.3, 21.0), (108.0, 21.5), (106.6, 20.3), (105.7, 18.8), (106.5, 17.5),
     (108.2, 16.0), (109.2, 13.8), (109.3, 11.9), (108.0, 10.9), (106.7, 10.4), (105.0, 8.7), (104.8, 9.6),
     (104.4, 10.4), (103.5, 10.6), (102.6, 12.2), (100.9, 12.7), (100.5, 13.5), (99.9, 12.6), (99.2, 10.3),
     (99.9, 9.2), (100.4, 7.3), (101.3, 6.9), (102.2, 6.2), (103.4, 4.6), (103.4, 2.6), (104.2, 1.4), (103.5, 1.3),
     (101.0, 2.8), (100.4, 4.4), (100.2, 5.6), (98.4, 7.9), (98.6, 10.2), (98.7, 11.8), (97.8, 14.9), (97.6, 16.5),
     (95.4, 15.8), (94.3, 16.1), (94.6, 17.5), (93.8, 19.4), (92.4, 20.7), (92.2, 21.5), (91.5, 22.5)],
    [(95.3, 5.6), (97.5, 5.2), (100.3, 2.4), (103.7, -0.9), (104.6, -2.3), (105.9, -5.8), (104.6, -5.9),
     (102.3, -4.0), (100.4, -1.0), (98.6, 1.7), (96.0, 3.9)],
    [(105.2, -6.8), (106.2, -6.0), (108.3, -6.3), (110.4, -6.9), (112.6, -6.9), (114.5, -7.8), (114.4, -8.7),
     (111.0, -8.2), (108.0, -7.8), (106.4, -7.4)],
    [(109.0, 1.7), (111.0, 1.6), (113.0, 3.2), (115.4, 5.0), (116.8, 6.9), (119.2, 5.4), (118.0, 4.4), (117.9, 1.8),
     (119.0, 0.9), (116.5, -1.5), (116.0, -3.8), (114.6, -4.0), (113.0, -3.2), (110.2, -2.9), (109.0, -0.5)],
    [(119.4, -5.5), (120.4, -5.5), (120.3, -2.9), (121.0, -2.6), (122.0, -4.5), (122.8, -4.6), (121.3, -1.9),
     (123.3, -0.9), (121.0, -1.0), (120.0, 0.5), (124.6, 1.5), (125.2, 1.6), (120.9, 1.3), (119.8, 0.2),
     (118.8, -2.6)],
    [(120.6, 18.5), (122.2, 18.5), (122.0, 17.0), (121.6, 15.8), (122.0, 14.0), (124.0, 13.0), (123.0, 13.5),
     (121.0, 13.8), (120.6, 14.6), (120.0, 16.0)],
    [(122.0, 7.0), (123.5, 8.6), (125.4, 9.8), (126.6, 7.3), (125.5, 5.6), (124.0, 6.9)],
    [(117.2, 8.4), (119.8, 10.9), (119.5, 11.4), (117.0, 8.6)],
]
# The Singapore team today; the proposal's new offices.
SEA_SITES = [((103.8, 1.35), "Singapore", True), ((106.8, -6.2), "Jakarta", False), ((106.7, 10.8), "Ho Chi Minh City", False)]


def _proj(polys, bbox, width=1000):
    """Equirectangular, x scaled by cos(mid-latitude). bbox = (lon0, lat0, lon1, lat1). Returns (paths, height, f)."""
    lon0, lat0, lon1, lat1 = bbox
    k = math.cos(math.radians((lat0 + lat1) / 2))
    sx = width / ((lon1 - lon0) * k)
    height = (lat1 - lat0) * sx

    def f(lon, lat):
        return ((lon - lon0) * k * sx, (lat1 - lat) * sx)

    paths = []
    for poly in polys:
        pts = [f(*p) for p in poly]
        paths.append("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z")
    return paths, height, f


def map_svg(which: str) -> str:
    if which == "usa":
        paths, h, f = _proj(USA, (-126, 24, -66, 50))
        sites = []
    else:
        paths, h, f = _proj(SEA, (91, -10, 128, 24))
        sites = SEA_SITES
    body = "".join(f"<path class='land' pathLength='1' d='{d}' style='--d:{i * .12:.2f}s'/>" for i, d in enumerate(paths))
    for (lon, lat), name, now in sites:
        x, y = f(lon, lat)
        body += (f"<circle class='site{'' if now else ' plan'}' cx='{x:.1f}' cy='{y:.1f}' r='{9 if now else 7}'/>"
                 f"<text class='lbl' x='{x + 16:.1f}' y='{y + 5:.1f}'>{name}</text>")
    return (f"<svg class='map {which}' viewBox='0 0 1000 {h:.0f}' preserveAspectRatio='xMaxYMid meet' "
            f"aria-hidden='true'>{body}</svg>")


def network_svg(n: int = 18, seed: int = 7) -> str:
    """The move at the centre and the 18 people who answer it, inside the company (inner ring) and outside (outer)."""
    rng = random.Random(seed)
    cx, cy = 500, 500
    inner, outer = 4, n - 4
    nodes = []
    for i in range(inner):
        a = 2 * math.pi * i / inner + .4
        nodes.append((cx + 170 * math.cos(a), cy + 170 * math.sin(a), True))
    for i in range(outer):
        a = 2 * math.pi * i / outer + rng.uniform(-.12, .12)
        r = 360 + rng.uniform(-40, 40)
        nodes.append((cx + r * math.cos(a), cy + r * math.sin(a), False))
    lines = "".join(f"<path class='ln' pathLength='1' d='M{cx},{cy} L{x:.0f},{y:.0f}' style='--d:{.05 * i:.2f}s'/>"
                    for i, (x, y, _) in enumerate(nodes))
    # a few reactions that set off another (customers watching each other)
    for i in range(6):
        a, b = nodes[inner + rng.randrange(outer)], nodes[inner + rng.randrange(outer)]
        lines += f"<path class='ln faint' pathLength='1' d='M{a[0]:.0f},{a[1]:.0f} L{b[0]:.0f},{b[1]:.0f}' style='--d:{.9 + .1 * i:.2f}s'/>"
    dots = "".join(f"<circle class='nd{' in' if inside else ''}' cx='{x:.0f}' cy='{y:.0f}' r='{7 if inside else 5}' "
                   f"style='--d:{.3 + .05 * i:.2f}s'/>" for i, (x, y, inside) in enumerate(nodes))
    return (f"<svg class='net' viewBox='0 0 1000 1000' aria-hidden='true'>{lines}{dots}"
            f"<circle class='nd core' cx='{cx}' cy='{cy}' r='12' style='--d:0s'/></svg>")


def tree_svg() -> str:
    """Rounds of a rehearsal: one move, reactions, responses, branching three times."""
    paths, dots, k = [], [], 0
    level = [(120, 500)]
    for depth, (dx, spread) in enumerate([(260, 330), (250, 170), (230, 80)]):
        nxt = []
        for (x, y) in level:
            for j in (-1, 1) if depth else (-1, 0, 1):
                nx, ny = x + dx, y + j * spread
                paths.append(f"<path class='ln' pathLength='1' d='M{x},{y} C{x + dx * .55},{y} {nx - dx * .55},{ny} {nx},{ny}' "
                             f"style='--d:{.15 + depth * .45 + k * .02:.2f}s'/>")
                nxt.append((nx, ny)); k += 1
        for (x, y) in nxt:
            dots.append(f"<circle class='nd' cx='{x}' cy='{y}' r='6' style='--d:{.5 + depth * .45:.2f}s'/>")
        level = nxt
    return (f"<svg class='net tree' viewBox='0 0 1000 1000' aria-hidden='true'>{''.join(paths)}{''.join(dots)}"
            f"<circle class='nd core' cx='120' cy='500' r='11' style='--d:0s'/></svg>")


def dial_svg() -> str:
    """A cost-ratio scale: what our numbers assume (1.5x) and where the answer flips (2.3x)."""
    x0, x1, y = 80, 920, 520
    def X(v): return x0 + (v - 0.5) / (3.5 - 0.5) * (x1 - x0)
    ticks = "".join(f"<path class='ln faint' pathLength='1' d='M{X(v):.0f},{y - 14} L{X(v):.0f},{y + 14}' style='--d:{.2 + .05 * i:.2f}s'/>"
                    f"<text class='lbl dim' x='{X(v) - 14:.0f}' y='{y + 52}'>{v:g}x</text>"
                    for i, v in enumerate([0.5, 1, 1.5, 2, 2.5, 3, 3.5]))
    return (f"<svg class='net dial' viewBox='0 0 1000 1000' aria-hidden='true'>"
            f"<path class='ln' pathLength='1' d='M{x0},{y} L{x1},{y}' style='--d:0s'/>{ticks}"
            f"<rect class='zone' x='{X(2.33):.0f}' y='{y - 60}' width='{x1 - X(2.33):.0f}' height='120'/>"
            f"<circle class='nd in' cx='{X(1.47):.0f}' cy='{y}' r='13' style='--d:.9s'/>"
            f"<text class='lbl' x='{X(1.47) - 60:.0f}' y='{y - 34}'>we assume</text>"
            f"<path class='ln' pathLength='1' d='M{X(2.33):.0f},{y - 80} L{X(2.33):.0f},{y + 80}' style='--d:1.1s'/>"
            f"<text class='lbl' x='{X(2.33) + 14:.0f}' y='{y - 90}'>flips</text></svg>")


def clusters_svg(seed: int = 11) -> str:
    """Two companies, one engine: two clusters wired to the same core."""
    rng = random.Random(seed)
    out, k = [], 0
    for cx, cy in ((330, 330), (330, 690)):
        for i in range(9):
            a = 2 * math.pi * i / 9 + rng.uniform(-.2, .2)
            x, y = cx + 130 * math.cos(a), cy + 130 * math.sin(a)
            out.append(f"<path class='ln faint' pathLength='1' d='M{cx},{cy} L{x:.0f},{y:.0f}' style='--d:{.3 + .03 * k:.2f}s'/>"
                       f"<circle class='nd' cx='{x:.0f}' cy='{y:.0f}' r='5' style='--d:{.5 + .03 * k:.2f}s'/>")
            k += 1
        out.append(f"<path class='ln' pathLength='1' d='M{cx},{cy} C{cx + 260},{cy} {700},{510} {760},510' style='--d:.1s'/>"
                   f"<circle class='nd in' cx='{cx}' cy='{cy}' r='10' style='--d:.2s'/>")
    out.append("<circle class='nd core' cx='760' cy='510' r='16' style='--d:.9s'/>")
    return f"<svg class='net' viewBox='0 0 1000 1000' aria-hidden='true'>{''.join(out)}</svg>"


CSS = """
section{position:relative}.in{position:relative;z-index:1}
.bg{position:absolute;inset:0;pointer-events:none;z-index:0;overflow:hidden}
.bg svg{position:absolute;top:50%;transform:translateY(-50%);height:auto}
.bg .map{right:-24vw;width:min(80vw,1300px);opacity:.85;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 38%);
mask-image:linear-gradient(90deg,transparent 0,#000 38%)}
.bg .map.sea{right:-21vw;width:min(60vw,980px)}
.land{fill:rgba(255,255,255,0);stroke:rgba(255,255,255,.26);stroke-width:1.3;stroke-linejoin:round;stroke-dasharray:1;
stroke-dashoffset:1;transition:stroke-dashoffset 2.2s cubic-bezier(.2,.7,.2,1) var(--d,0s),fill 1.4s ease calc(var(--d,0s) + 1s)}
section.seen .land{stroke-dashoffset:0;fill:rgba(255,255,255,.055)}
.site{fill:var(--gold);opacity:0;transition:opacity .8s ease 1.6s}.site.plan{fill:none;stroke:var(--gold);stroke-width:2.4}
.lbl{fill:var(--gold);font:600 22px ui-monospace,Consolas,monospace;letter-spacing:.06em;opacity:0;transition:opacity .8s ease 1.9s}
section.seen .site,section.seen .lbl{opacity:.85}
.bg .net{right:-10vw;width:min(70vh,780px);opacity:.5;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 45%);
mask-image:linear-gradient(90deg,transparent 0,#000 45%)}
.net .ln{stroke:var(--gold);stroke-width:1.4;fill:none;stroke-dasharray:1;stroke-dashoffset:1;opacity:.55;
transition:stroke-dashoffset 1.4s cubic-bezier(.2,.7,.2,1) var(--d,0s)}.net .ln.faint{opacity:.25;stroke-dasharray:1}
section.seen .net .ln{stroke-dashoffset:0}
.net .nd{fill:var(--ink);opacity:0;transform-box:fill-box;transform-origin:center;transform:scale(.2);
transition:opacity .6s ease var(--d,0s),transform .9s cubic-bezier(.3,1.6,.5,1) var(--d,0s)}
.net .nd.in,.net .nd.core{fill:var(--gold)}section.seen .net .nd{opacity:.9;transform:none}
.net .zone{fill:rgba(240,138,126,.10);opacity:0;transition:opacity 1s ease 1.2s}section.seen .net .zone{opacity:1}
.net .lbl.dim{fill:rgba(243,239,230,.5);font-size:20px}.bg .dial{width:min(52vw,760px);right:-4vw;top:auto;bottom:-14vh;transform:none;opacity:.9}
.dial .ln{stroke-width:2.4;opacity:.8}.dial .lbl{font-size:26px}.dial .lbl.dim{font-size:22px}
.bg .tree{opacity:.42}
@media (max-width:900px){.bg .map,.bg .net{opacity:.45}}
@media (prefers-reduced-motion:reduce){.land,.site,.lbl,.net .ln,.net .nd{transition:none}}
"""

# chapter number -> background (title is "0")
PLACE = {"0": network_svg, "01": lambda: map_svg("usa"), "04": lambda: map_svg("sea"),
         "05": lambda: map_svg("usa"), "06": lambda: map_svg("sea"),
         "03": tree_svg, "07": dial_svg, "10": clusters_svg}


def for_chapter(num: str) -> str:
    fn = PLACE.get(num)
    return f"<div class='bg'>{fn()}</div>" if fn else ""
