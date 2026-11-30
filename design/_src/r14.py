# Round 14 (TES-19): Storeys in time, animated; and the sign-in intro that rises through the tower into the left pane.
# Run: python design/_src/r14.py -> writes logo-r14.html, sign-in-r14.html, logo/r14-favicon.svg.
# Geometry: every storey is the one inside it scaled by 1/Q (a geometric, Droste-like stack). Moving up by one storey therefore
# lands on the same picture, so every motion here ends exactly on the still. Monument geometry and rhythm only; nothing from the film.
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r10 import ratio  # noqa: E402
import r13  # noqa: E402
from r13 import SKY, defs, f, fluted_ring, glow, mix  # noqa: E402

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Round 14b: quiet neutrals with one warm accent (the sky cell and its light). The stone is a hint, not the palette.
EDGE, SHADE, DUSK = "#1d1d1f", "#1a1a1c", "#0e0e10"
EDGE_DARK = "#d6d4d0"  # the mark's edge on dark grounds
RIM = "#f5f4f1"  # pale stone; the depth colour is multiplied over it
WALL = "#e7e4df"
r13.EDGE, r13.GOLD, r13.LAMP = EDGE, "#f2d29c", "#d99a4e"  # the accent, softened; r13's defs() and glow() read these
LAMP = r13.LAMP

# big: 64 px and up, fluted rims; small: 32 px and down, plain storeys, fewer of them, a bigger sky (the flutes turned to mud)
BIG = dict(name="b", q=.7, s0=112, k=24, lo=-2, hi=7, A=16, fine=True, vig=.78, edge=1.6)
SMALL = dict(name="s", q=.6, s0=106, k=0, lo=-2, hi=5, A=30, fine=False, vig=.5, edge=6)
TOWER = dict(BIG, name="t", lo=-5, hi=6, edge=0, fd=.035, k=32)  # the intro: the sky is part of the tower and comes closer
K_RISE, Z0 = 5.4, .62  # storeys climbed in the intro; starting zoom (further back than the mark, so more storeys show)
LIP = .86


def sizes(g):
    return [(i - g["lo"], g["s0"] * g["q"] ** i) for i in range(g["lo"], g["hi"])]


def drawn(g):
    """Storeys drawn: everything not hidden under the sky, plus the next one in, which a one-storey rise brings out."""
    return [(j, s) for j, s in sizes(g) if s > g["A"] * g["q"] * .9]


def bez(c, x):
    """y of a CSS cubic-bezier at progress x (bisection on t)."""
    lo, hi = 0.0, 1.0
    for _ in range(40):
        t = (lo + hi) / 2
        if 3 * (1 - t) ** 2 * t * c[0] + 3 * (1 - t) * t * t * c[2] + t ** 3 < x:
            lo = t
        else:
            hi = t
    return 3 * (1 - t) ** 2 * t * c[1] + 3 * (1 - t) * t * t * c[3] + t ** 3


def wall_defs(uid, g):
    """The wall of a round storey is a ring from its rim in to the next storey: dark where it meets the balcony, lit towards the sky."""
    return (f'<radialGradient id="{uid}w"><stop offset="{f(g["q"] / LIP)}" stop-color="{mix(WALL, SKY, .5)}"/>'
            f'<stop offset="1" stop-color="{mix(WALL, SHADE, .6)}"/></radialGradient>')


def circle(r):
    return f"M{f(-r)} 0A{f(r)} {f(r)} 0 1 1 {f(r)} 0A{f(r)} {f(r)} 0 1 1 {f(-r)} 0Z"


def storey(uid, s, g):
    """A round storey seen from below: a fluted balcony (round and angular flutes taking turns, as on the monument), its rail,
    and the wall ring up to the next storey. Every storey is drawn the same, only scaled, so a one-storey rise lands on the same picture."""
    h, l, k, fd = s / 2, s * LIP / 2, g["k"], g.get("fd", .045)
    out = []
    if g["fine"]:  # the balcony above casts a soft band of shade (no blur filter: the intro scales these to full screen)
        out.append(f'<path d="{fluted_ring(h * 1.05, k, h * fd, -math.pi / 2)}" fill="{SHADE}" opacity=".42"/>')
    rim = fluted_ring(h, k, h * fd, -math.pi / 2) if k else circle(h)
    out.append(f'<path d="{rim}" fill="{RIM}" stroke="{EDGE}" stroke-width="{f(s * .005)}"/>')
    if g["fine"]:
        out.append(f'<circle r="{f(s * .93 / 2)}" fill="none" stroke="{SKY}" '
                   f'stroke-width="{f(s * .008)}" stroke-dasharray="{f(s * .009)} {f(s * .018)}" opacity=".85"/>')
    out.append(f'<circle r="{f(l)}" fill="url(#{uid}w)" stroke="{EDGE}" stroke-width="{f(s * .003)}"/>')
    if g["fine"]:  # the angular flutes run on down the wall as faint ribs
        ribs = "".join(f"M{pt(l, a)}L{pt(s * g['q'] / 2, a)}" for a in (-math.pi / 2 + (i + .5) * 2 * math.pi / k for i in range(1, k, 2)))
        out.append(f'<path d="{ribs}" stroke="{EDGE}" stroke-width="{f(s * .003)}" opacity=".22"/>')
    return "".join(out)


def pt(r, a):
    return f"{f(r * math.cos(a))} {f(r * math.sin(a))}"


def sky_cell(uid, d):
    """The round opening at the top, with a small tesseract in it: the future, already there. The accent lives here."""
    h, c, e = d / 2, d / 5, d / 2 * math.sqrt(.5)
    return (f'<g class="sky"><circle r="{f(h)}" fill="url(#{uid}sky)" stroke="{EDGE}" stroke-width=".8"/>'
            f'<rect x="{f(-c)}" y="{f(-c)}" width="{f(2 * c)}" height="{f(2 * c)}" fill="{LAMP}"/>'
            f'<path d="M{f(-e)} {f(-e)}L{f(-c)} {f(-c)}M{f(e)} {f(-e)}L{f(c)} {f(-c)}M{f(e)} {f(e)}L{f(c)} {f(c)}M{f(-e)} {f(e)}L{f(-c)} {f(c)}" stroke="{LAMP}" stroke-width=".7" opacity=".8"/></g>')


TINT = [(0, "#ffffff"), (.1, "#fff8ec"), (.26, "#e8e5e0"), (.46, "#b8b5b0"), (.7, "#767470"), (1, "#3c3b39")]  # sky -> warm white -> stone greys


def vignette(uid, g, cls=""):
    """Depth shade fixed to the frame, not the storeys (multiplied over pale stone): as a storey moves out it darkens,
    so the loop seam holds. Neutral now; only the sky keeps a little warmth."""
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in TINT)
    return (f'<radialGradient id="{uid}v{cls}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="92">{st}</radialGradient>',
            f'<rect class="{cls}" x="-200" y="-200" width="400" height="400" fill="url(#{uid}v{cls})" style="mix-blend-mode:multiply"/>')


def mark(uid, g, size, opt="", still=False):
    """The mark: frame, the storeys (each in its own group so motions can move them), depth shading, the sky, the frame edge."""
    vd, vr = vignette(uid, g)
    dusk_d = (f'<radialGradient id="{uid}d" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="200"><stop offset="0" stop-color="{DUSK}" stop-opacity="0"/>'
              f'<stop offset=".47" stop-color="{DUSK}" stop-opacity="0"/><stop offset=".6" stop-color="{DUSK}" stop-opacity=".85"/></radialGradient>')
    st = "".join(f'<g class="st d{j}">{storey(uid, s, g)}</g>' for j, s in drawn(g))
    e = g["edge"]
    cls = "r14 still" if still else f"r14 anim {opt} {g['name']}"
    return (f'<svg class="{cls}" viewBox="-64 -64 128 128" width="{size}" height="{size}" aria-hidden="true">'
            f'<defs>{defs(uid)[6:-7]}{wall_defs(uid, g)}{vd}{dusk_d if opt == "B" else ""}'
            f'<clipPath id="{uid}c"><circle r="64"/></clipPath></defs>'
            f'<g clip-path="url(#{uid}c)"><circle r="64" fill="{SHADE}"/>'
            f'<g class="zoom">{st}</g>{vr}'
            + (f'<rect class="dusk" x="-200" y="-200" width="400" height="400" fill="url(#{uid}d)"/>' if opt == "B" else "")
            + f'{sky_cell(uid, g["A"])}<g class="glow">{glow(uid, g["A"] * 1.9)}</g></g>'
            f'<circle class="edge" r="{f(64 - e / 2)}" fill="none" stroke="var(--mk-edge,{EDGE})" stroke-width="{f(e)}"/></svg>')


def tower():
    """The intro's tower: the same storeys, but the sky is the top of this tower and grows as you rise to it.
    The depth colour stays fixed to the screen and lifts as you arrive; the small tesseract in the sky fades so the cell is pure light."""
    g, uid, A = TOWER, "tw", TOWER["A"]
    vu, ru = vignette(uid, g, "vu")
    st = "".join(f'<g>{storey(uid, s, g)}</g>' for _, s in sizes(g))
    h, c, e = A / 2, A / 5, A / 2 * math.sqrt(.5)
    fut = (f'<g class="fut"><rect x="{f(-c)}" y="{f(-c)}" width="{f(2 * c)}" height="{f(2 * c)}" fill="{LAMP}" opacity=".8"/>'
           f'<path d="M{f(-e)} {f(-e)}L{f(-c)} {f(-c)}M{f(e)} {f(-e)}L{f(c)} {f(-c)}M{f(e)} {f(e)}L{f(c)} {f(c)}M{f(-e)} {f(e)}L{f(-c)} {f(c)}" stroke="{LAMP}" stroke-width=".3" opacity=".7"/></g>')
    sky = f'<circle r="{f(h)}" fill="url(#{uid}sky)" stroke="{EDGE}" stroke-width=".25"/>'
    return (f'<svg class="tower" viewBox="-64 -64 128 128" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            f'<defs>{defs(uid)[6:-7]}{wall_defs(uid, g)}{vu}</defs><rect x="-200" y="-200" width="400" height="400" fill="{SHADE}"/>'
            f'<g class="zoom" transform="scale({Z0})">{st}</g>{ru}<g class="zoom2" transform="scale({Z0})">{sky}{fut}{glow(uid, A * 2.2)}</g></svg>')


# ---------------------------------------------------------------- motion (CSS, once, then rest on the still)
IO_EASE = (.45, 0, .55, 1)  # round 5's Calm easing, unchanged


def motion_css():
    css = [".r14 .zoom,.r14 .st,.r14 .dusk,.r14 .glow{transform-origin:0 0}.r14 .dusk{opacity:0}"]
    # A. Inside out: the whole stack moves out one storey; sampled so the zoom is geometric (even in depth) on round 5's clock
    n = 24
    fr = "".join(f"{f(100 * i / n)}%{{transform:scale({1 / BIG['q'] ** bez(IO_EASE, i / n):.4f})}}" for i in range(n + 1))
    css.append(f"@keyframes A-b{{{fr}}}")
    fr = "".join(f"{f(100 * i / n)}%{{transform:scale({1 / SMALL['q'] ** bez(IO_EASE, i / n):.4f})}}" for i in range(n + 1))
    css.append(f"@keyframes A-s{{{fr}}}.A.b.play .zoom{{animation:A-b 1.5s linear}}.A.s.play .zoom{{animation:A-s 1.5s linear}}")
    # B. Light from the top: dusk first, light enters at the sky and falls down the shaft to you
    css.append("@keyframes B-dusk{0%{transform:scale(.06);opacity:1}86%{transform:scale(1);opacity:1}100%{transform:scale(1);opacity:0}}"
               "@keyframes B-glow{0%{opacity:0;transform:scale(.4)}}"
               ".B.play .dusk{animation:B-dusk 1.4s cubic-bezier(.35,.4,.45,1)}.B.play .glow{animation:B-glow .5s ease-out both}")
    for g in (BIG, SMALL):
        ss = drawn(g)
        m = len(ss)
        for j, s in ss:
            inner = [jj for jj, _ in ss][::-1].index(j)
            # C. Future first: storeys come back from the sky towards you, nearest last
            d = .1 + .8 * inner / max(1, m - 1)
            css.append(f"@keyframes C-{g['name']}{j}{{0%{{transform:scale({f(g['A'] * .9 / s)});opacity:0}}30%{{opacity:1}}}}"
                       f".C.{g['name']}.play .d{j}{{animation:C-{g['name']}{j} .55s cubic-bezier(.2,.7,.3,1) {f(d)}s both}}")
            # D. Edges settle: the centre is steady; the outer storeys start turned and come into line last
            ang = 2.6 * inner * (8 / max(1, m - 1))
            css.append(f"@keyframes D-{g['name']}{j}{{0%{{transform:rotate({f(ang)}deg)}}}}"
                       f".D.{g['name']}.play .d{j}{{animation:D-{g['name']}{j} {f(.6 + .9 * inner / max(1, m - 1))}s cubic-bezier(.3,.6,.2,1) both}}")
    css.append(".C.play .sky,.C.play .glow{animation:B-glow .35s ease-out both}")
    css.append("html[data-still] .r14 *{animation:none!important}@media(prefers-reduced-motion:reduce){.r14 *{animation:none!important}}"
               "@media print{.r14 *{animation:none!important}}")
    return "".join(css)


OPTS = [
    ("A", "Inside out", True, "1.5 s",
     "Round 5's Inside out, applied to the tower. The frame stays, every storey grows into the one outside it, the outermost one becomes the frame, and a new storey opens under the sky. The last frame is the first.",
     "Same movement and Calm easing as round 5. Only the clock changes: 1.5 s once instead of a 6 s loop, because this brief asks for one short play."),
    ("B", "Light from the top", False, "1.4 s",
     "The tower starts at dusk. Light enters at the sky and falls down the shaft, storey by storey, until it reaches you.",
     "No storey moves; only the shade lifts. The sky is lit from the first frame."),
    ("C", "The future first", False, "1.45 s",
     "At first there is only the bright cell. The storeys come back out of it towards you, the nearest one last: a future that has already happened, reaching today.",
     "Each storey opens from the sky's size to its own, 0.1 s apart."),
    ("D", "Edges settle", False, "1.5 s",
     "The centre holds still. The outer storeys start turned, as if shaken, and come into line, the edges last: confidence that reaches the edges.",
     "Turns of up to 21 degrees at the edge, none at the centre. No overshoot. On a round plan only the flutes show the turn, so at 32 px and below (plain rings) D is nearly still."),
]


# ---------------------------------------------------------------- shared page pieces
V3 = open(os.path.join(OUT, "sign-in-v3.html"), encoding="utf-8").read()
WORD = re.search(r'<svg class="nm".*?</svg>', V3, re.S).group(0)
WORD_H = WORD.replace(' role="img" aria-label="Tesseract ID"', ' aria-hidden="true"')
TOK = {  # (light, dark): plain neutral surfaces; only the left pane (hero) keeps a soft warm tint
    "bg": ("#f6f6f5", "#121213"), "surface": ("#ffffff", "#1a1a1b"), "sunken": ("#efefee", "#0d0d0e"),
    "text": ("#1d1d1f", "#ededec"), "muted": ("#55555a", "#a9a9ad"), "line": ("#d4d4d6", "#3a3a3d"),
    "control": ("#76767b", "#8a8a90"), "focus": ("#1d1d1f", "#ededec"), "edge": (EDGE, EDGE_DARK),
    "fail": ("#a3191f", "#ff9a8f"), "pass": ("#1d6b3c", "#7dd8a0"), "risk": ("#8a4b00", "#f3bd5a"),
    "hero0": ("#fdfbf7", "#262320"), "hero1": ("#f5f2ed", "#1c1b19"), "hero2": ("#ece9e4", "#141413"),
}


def ld(k):
    return f"light-dark({TOK[k][0]},{TOK[k][1]})"


ROOT = (":root{color-scheme:light dark;" + "".join(f"--{k}:{ld(k)};" for k in TOK if not k.startswith("hero") and k != "edge")
        + f"--mk-edge:{ld('edge')};--hero:radial-gradient(130% 90% at 30% 0%,{ld('hero0')},{ld('hero1')} 55%,{ld('hero2')});"
        "--t0:12.5px;--t1:14px;--t2:17.5px;--t3:27px;--rule:1px solid var(--line)}"
        ":root[data-theme=light],.light{color-scheme:light}:root[data-theme=dark],.dark{color-scheme:dark}")
HEAD_JS = ("(function(){var r=document.documentElement,q=new URLSearchParams(location.search),t=q.get('theme'),m=q.get('motion');"
           "try{t=t||localStorage.getItem('theme');m=m||localStorage.getItem('motion')}catch(e){}"
           "if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';r.dataset.theme=t;r.toggleAttribute('data-still',m==='off')")


def check():
    """Text 4.5:1 on every ground it sits on, both themes; controls, focus and the mark's edge 3:1."""
    low = {}
    for t in (0, 1):
        grounds = [TOK[k][t] for k in ("bg", "surface", "sunken", "hero0", "hero1", "hero2")]
        for k in ("text", "muted"):
            for b in grounds:
                low[k] = min(low.get(k, 99), ratio(TOK[k][t], b))
        for k in ("fail", "pass", "risk"):
            low[k] = min(low.get(k, 99), ratio(TOK[k][t], TOK["surface"][t]))
        for k in ("control", "focus", "edge"):
            for b in grounds:
                low[k] = min(low.get(k, 99), ratio(TOK[k][t], b))
        low["button"] = min(low.get("button", 99), ratio(TOK["text"][t], TOK["surface"][t]))
    for k, v in low.items():
        assert v >= (3 if k in ("control", "focus", "edge") else 4.5), f"{k} {v:.2f}"
    return low


# ---------------------------------------------------------------- logo page
def panel(opt, theme, n):
    cls, lab = ("light", "Light") if theme == 0 else ("dark", "Dark")
    u = f"{opt}{n}"
    hdr = (f'<div class="hdr" role="img" aria-label="Tesseract ID, header at 24 px">{mark(u + "h", SMALL, 24, opt)}'
           f'{WORD_H}<span class="sp"></span><span class="fake">Overview</span></div>')
    row = (f'<div><div class="m64">{mark(u + "m", BIG, 64, opt)}</div><div class="cap">64 px, plays once</div></div>'
           f'<div>{mark(u + "s", BIG, 64, still=True)}<div class="cap">still: reduced motion, print</div></div>'
           f'<div class="fv">{mark(u + "f", SMALL, 32, still=True)}{mark(u + "g", SMALL, 16, still=True)}<div class="cap">favicon 32, 16</div></div>')
    return f'<div class="{cls} p"><h3>{lab}</h3>{hdr}<div class="row">{row}</div></div>'


def logo_page():
    secs = ""
    for n, (key, name, pick, dur, story, how) in enumerate(OPTS):
        badge = ' <span class="pick">My pick</span>' if pick else ""
        secs += (f'<section class="sec opt{" picked" if pick else ""}" aria-labelledby="h-{key}"><div class="p"><h2 id="h-{key}">{key}. {name}{badge}</h2>'
                 f'<p>{story}</p><p class="meta">{dur}, once, then rests on the still. {how}</p>'
                 f'<button class="btn rp" type="button" aria-describedby="h-{key}">Replay</button></div>'
                 f'<div class="two">{panel(key, 0, n * 2)}{panel(key, 1, n * 2 + 1)}</div></section>')
    big = "".join(f'<div class="{c} p"><h3>{c.title()}</h3><div class="row">{mark("hero" + c, BIG, 256, still=True)}'
                  f'<div>{mark("hb" + c, BIG, 128, still=True)}<div class="cap">128</div></div>'
                  f'<div>{mark("hs" + c, SMALL, 32, still=True)}<div class="cap">32, plain storeys</div></div>'
                  f'<div>{mark("ht" + c, SMALL, 16, still=True)}<div class="cap">16</div></div></div></div>' for c in ("light", "dark"))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Logo, round 14b - Tesseract ID</title>
<link rel="icon" href="logo/r14-favicon.svg">
<script>{HEAD_JS}}})()</script>
<style>
{ROOT}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.45 "Segoe UI Variable Text","Segoe UI",system-ui,sans-serif}}
main{{max-width:1440px;margin:auto}}h1,h2,h3,p{{margin:0}}h1{{font-size:var(--t3);font-weight:600}}h2{{font-size:var(--t2);font-weight:600}}h3{{font-size:12.5px;color:var(--muted);font-weight:600}}p{{max-width:96ch}}
a{{color:var(--text)}}:focus-visible{{outline:3px solid var(--focus);outline-offset:2px}}.p{{padding:16px 20px}}.p>*+*{{margin-top:8px}}
.sec{{border-top:2px solid var(--text)}}.meta,.cap{{color:var(--muted);font-size:12.5px}}.cap{{margin-top:4px}}
.btn{{font:inherit;min-height:32px;min-width:44px;padding:4px 14px;background:var(--surface);color:var(--text);border:1px solid var(--control);cursor:pointer}}.btn[aria-disabled=true]{{opacity:.6;cursor:not-allowed}}
.pick{{display:inline-block;margin-left:8px;padding:1px 8px;border:2px solid var(--text);font-size:12.5px;vertical-align:2px}}
.two{{display:grid;grid-template-columns:1fr 1fr}}.two>div,.three>div{{background:var(--bg);color:var(--text);min-width:0;border-top:1px solid var(--line)}}.two>div+div{{border-left:1px solid var(--line)}}
.row{{display:flex;flex-wrap:wrap;gap:16px 28px;align-items:end}}svg{{display:block;flex:none}}.fv{{display:grid;grid-template-columns:auto auto;gap:4px 12px;align-items:end}}.fv .cap{{grid-column:1/-1}}
.hdr{{display:flex;align-items:center;gap:10px;min-height:48px;padding:0 0 0 12px;background:var(--sunken);border:1px solid var(--line)}}.hdr .sp{{flex:1}}.hdr .fake{{padding:0 14px;font-size:12.5px;color:var(--muted)}}
.m64{{width:64px;height:64px}}ul{{margin:0;padding-left:20px}}li+li{{margin-top:4px}}
@media(max-width:760px){{.two{{grid-template-columns:minmax(0,1fr)}}.two>div+div{{border-left:0}}.p{{padding:14px 12px}}}}
@media(prefers-reduced-motion:reduce){{.rp,#pz,#all{{display:none}}}}
{motion_css()}
</style>
</head>
<body><main>
<header class="p"><h1>Logo, round 14b: Storeys in time, round</h1>
<p>Round 14's tower, now on a round plan: the storeys are concentric rings narrowing to the bright cell, the way the tower looks from inside looking up. Balconies take turns of round and angular flutes; at 32 px and below they are plain rings. The colour is quiet neutral stone with one warm accent, the sky and its small tesseract. As before: every storey is the one inside it, 1/0.7 times larger, as in a real shaft seen from below. Rising by one storey gives the same picture again, so every motion here ends exactly on the still. Light comes from the sky, and the depth shading is fixed to the frame, so a storey darkens as it comes towards you.</p>
<p>Each option plays once on load, in 1.5 s or less, then rests. Point at a mark or press Replay to play it again. Pause stops everything and is remembered. Under reduced motion, in print and without script you see the still. At 32 px and below a plain version runs: fewer rings, no flutes, a larger sky.</p>
<p><a href="index.html">Back to index</a> · <a href="sign-in-r14.html?intro=1">The sign-in intro</a> · <a href="logo-r13.html">Round 13</a></p>
<p><button class="btn" id="pz" type="button" aria-pressed="false">Pause motion</button> <button class="btn" id="all" type="button">Replay all</button></p></header>
<section class="sec" aria-labelledby="h-still"><div class="p"><h2 id="h-still">The still</h2><p>The rest frame of all four options. The edge is near-black on light pages and pale grey on dark ones, so the mark stays 3:1 or more from either ground.</p></div><div class="two">{big}</div></section>
{secs}
<section class="sec p" aria-labelledby="h-pick"><h2 id="h-pick">My pick: A. Inside out</h2><ul>
<li>It's the motion the PO already loves, and it is the same move as the sign-in intro: one storey up in the header, five storeys up on the way in. The brand has one gesture.</li>
<li>It ends exactly on the still, with no snap, because the stack is geometric. The other three end on the still too, but by stopping a change; this one ends by arriving.</li>
<li>Runner-up D, Edges settle: it tells the story best (certainty reaching the edges), but turning storeys at 24 px reads more as a wobble than as settling.</li>
<li>Unsure: whether 1.5 s is long enough for Inside out to feel calm in a header. Round 5 took 5 s to move.</li></ul></section>
</main>
<script>
(function(){{var r=document.documentElement,pz=document.getElementById('pz'),calm=matchMedia('(prefers-reduced-motion: reduce)'),all=[].slice.call(document.querySelectorAll('.anim'));
function off(){{return calm.matches||r.hasAttribute('data-still')}}
function play(s){{if(off())return;s.classList.remove('play');s.getBoundingClientRect();s.classList.add('play');s.dataset.t=Date.now()}}
all.forEach(function(s){{s.parentNode.addEventListener('mouseenter',function(){{if(Date.now()-(+s.dataset.t||0)>1600)play(s)}})}});
[].forEach.call(document.querySelectorAll('.rp'),function(b){{b.onclick=function(){{if(!off())[].forEach.call(b.closest('section').querySelectorAll('.anim'),play)}}}});
document.getElementById('all').onclick=function(){{all.forEach(play)}};
function lab(){{var p=r.hasAttribute('data-still');pz.textContent=p?'Play motion':'Pause motion';pz.setAttribute('aria-pressed',p);
[].forEach.call(document.querySelectorAll('.rp,#all'),function(b){{b.setAttribute('aria-disabled',p);b.title=p?'Motion is paused':''}})}}lab();
pz.onclick=function(){{var p=r.toggleAttribute('data-still');try{{localStorage.setItem('motion',p?'off':'on')}}catch(e){{}}lab()}};
all.forEach(play);
/* design check: ?at=ms holds every motion at that moment */
var at=new URLSearchParams(location.search).get('at');if(at!==null)document.getAnimations().forEach(function(a){{a.pause();a.currentTime=+at}})}})();
</script></body></html>
"""


def favicon():
    s = mark("f", SMALL, 0, still=True).replace(' class="r14 still"', ' xmlns="http://www.w3.org/2000/svg"').replace(' width="0" height="0" aria-hidden="true"', "")
    return s.replace(f"var(--mk-edge,{EDGE})", EDGE).replace("<defs>", f"<defs><style>@media(prefers-color-scheme:dark){{.edge{{stroke:{EDGE_DARK}}}}}</style>", 1) + "\n"


# ---------------------------------------------------------------- sign-in page
SIGN_CSS = """
*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;background:var(--surface);color:var(--text);font:var(--t1)/1.45 "Segoe UI Variable Text","Segoe UI",system-ui,sans-serif;display:flex;flex-direction:column;min-height:100vh}
h1,h2,p,ol,ul{margin:0}h1{font-size:var(--t3);font-weight:600;line-height:1.15}h1:focus{outline:none}
a{color:var(--text)}:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:var(--surface);padding:8px;z-index:9}
.mono,.ev{font-family:"Cascadia Mono",Consolas,monospace;font-size:var(--t0)}.mono{overflow-wrap:anywhere}
.btn{font:inherit;min-height:44px;width:100%;padding:4px 14px;background:var(--surface);color:var(--text);border:1px solid var(--control);border-radius:2px;cursor:pointer}
.btn:hover{background:var(--sunken)}.main{font-weight:700;background:var(--text);color:var(--surface);border-color:var(--text)}.main:hover{background:var(--text);text-decoration:underline}
.bar{display:flex;flex-wrap:wrap;align-items:stretch;min-height:48px;background:var(--sunken);border-bottom:var(--rule)}.bar .sp{flex:1}
.bar .dn{display:flex;align-items:center;padding:0 16px;font-weight:700}
.bar label{display:flex;align-items:center;gap:8px;padding:0 8px 0 16px;border-left:var(--rule);font-size:var(--t0);color:var(--muted)}
.bar select{font:inherit;font-size:var(--t1);min-height:32px;padding:2px 6px;background:var(--surface);color:var(--text);border:1px solid var(--control)}
.bar button{font:inherit;min-height:44px;padding:0 16px;background:none;color:var(--text);border:0;border-left:var(--rule);cursor:pointer}.bar button:hover{text-decoration:underline}.bar :focus-visible{outline-offset:-3px}
#motion svg{display:block;fill:currentColor}#motion .play,[data-still] #motion .pause{display:none}[data-still] #motion .play{display:block}
.si{flex:1;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,560px)}
.hero{background:var(--hero);border-right:var(--rule);display:flex;flex-direction:column;justify-content:center;gap:28px;padding:48px 64px}
.hero .big{width:184px;height:184px;border-radius:50%;box-shadow:0 18px 40px -20px rgba(0,0,0,.4)}.hero .nm{width:292px;height:48px;display:block}
.hero p{font-size:var(--t2);max-width:30ch;line-height:1.35}.hero .meta{font-size:var(--t0);max-width:52ch;color:var(--muted)}
.panel{padding:56px 56px 40px;display:flex;flex-direction:column;justify-content:center}
.panel section{display:grid;gap:16px;max-width:440px}
.fld{display:grid;gap:6px}.fld label{font-weight:700}
.fld input{font:inherit;font-size:16px;min-height:44px;padding:6px 10px;background:var(--surface);color:var(--text);border:1px solid var(--control);border-radius:2px;width:100%}
.fld input[aria-invalid=true]{border:2px solid var(--fail)}
.err{color:var(--fail);font-weight:600;display:flex;gap:6px;align-items:flex-start}.err:empty{display:none}.err svg{flex:none;width:18px;height:18px;margin-top:1px}
.row{display:flex;gap:10px;flex-wrap:wrap}.row .btn{width:auto;flex:1}a.btn{display:flex;align-items:center;justify-content:center;text-decoration:none}
.or{display:flex;align-items:center;gap:12px;color:var(--muted);font-size:var(--t0)}.or::before,.or::after{content:"";flex:1;border-top:var(--rule)}
.idea{display:inline-block;font-size:var(--t0);font-weight:700;padding:1px 6px;border:1px dashed var(--control);margin-left:8px;color:var(--muted)}
.fine{font-size:var(--t0);color:var(--muted)}
.hand{display:grid;grid-template-columns:auto minmax(40px,1fr) auto;align-items:center;margin:8px 0 4px}
.hand .us,.hand .idp{display:grid;justify-items:center;gap:4px;font-size:var(--t0);color:var(--muted)}.hand .us svg{width:40px;height:40px}
.hand .box{min-width:112px;min-height:40px;display:flex;align-items:center;justify-content:center;padding:0 12px;border:1px solid var(--control);color:var(--text);font-weight:700}
.hand .idp.at .box{border:2px solid var(--text);background:var(--sunken)}
.hand .tr{position:relative;height:40px;margin:0 8px;align-self:start}.hand .tr::before{content:"";position:absolute;left:0;right:0;top:19px;border-top:2px dashed var(--control)}
.hand .dot{position:absolute;left:0;top:13px;width:14px;height:14px;border-radius:50%;background:var(--focus);opacity:0}
.go{list-style:none;padding:0;display:grid;gap:6px;counter-reset:g}.go li{position:relative;padding-left:24px;counter-increment:g}.go li::before{content:counter(g);position:absolute;left:0;font-weight:700}
.go li.wait{visibility:hidden}.go li.done::before{content:"\\2713"}
.hd{display:flex;align-items:center;gap:12px}.hd svg{width:32px;height:32px;flex:none;fill:none;stroke:currentColor;stroke-width:2}
.ok{color:var(--pass)}.no{color:var(--fail)}.warn{color:var(--risk)}.hd .w{display:block;font-size:var(--t0);font-weight:700;letter-spacing:.04em}
.ask{border-left:3px solid var(--focus);padding-left:12px;display:grid;gap:4px}.ask h2{font-size:var(--t1);font-weight:700}
dl{display:grid;grid-template-columns:auto 1fr;gap:4px 16px;margin:0;font-size:var(--t0)}dt{color:var(--muted)}dd{margin:0}
@media(max-width:900px){.si{grid-template-columns:minmax(0,1fr);align-content:start}.hero{border-right:0;border-bottom:var(--rule);padding:20px;justify-content:flex-start;flex-direction:row;flex-wrap:wrap;align-items:center;gap:12px 16px}
 .hero .big{width:56px;height:56px;box-shadow:none}.hero .nm{width:170px;height:28px}.hero p{font-size:var(--t1);flex-basis:100%}.hero .meta{display:none}.panel{padding:24px 20px 32px;justify-content:start}}
@media(max-width:720px){.bar .dn{flex-basis:100%;min-height:36px;border-bottom:var(--rule)}.bar label{border-left:0;padding-left:16px}}
/* the intro: an overlay over the finished page, never in front of it for more than 2.45 s */
[data-intro] .si{opacity:0;animation:failsafe 0s 3s forwards}@keyframes failsafe{to{opacity:1}}
#intro{position:fixed;inset:0;z-index:50;overflow:hidden;cursor:pointer}
#intro .tower{position:absolute;inset:0;width:100%;height:100%;display:block}#intro .zoom,#intro .zoom2{transform-origin:0 0}
#intro .cell{position:fixed;left:0;top:0;width:0;height:0;opacity:0;background:var(--hero);pointer-events:none}#intro .cell .lit{position:absolute;inset:0;border-radius:inherit;background:radial-gradient(closest-side,#ffffff,#fff6e4 60%,#f6d08a);box-shadow:0 0 90px 30px rgba(246,208,138,.55)}
#intro .skipi{position:absolute;right:16px;bottom:16px;min-height:44px;min-width:44px;padding:0 18px;font:inherit;font-weight:600;color:#ffffff;background:rgba(20,20,22,.8);border:1px solid #d6d4d0;cursor:pointer}
#intro .skipi:focus-visible{outline:3px solid #ffffff}
@media(prefers-reduced-motion:reduce){#intro{display:none}}@media print{#intro{display:none}}
"""

INTRO_JS = """
(function(){var r=document.documentElement,q=new URLSearchParams(location.search),calm=matchMedia('(prefers-reduced-motion: reduce)'),Q=%(q)s,K=%(k)s,A=%(a)s,Z=%(z)s,cur=null;
function seen(){try{return sessionStorage.getItem('tid-intro')}catch(e){return '1'}}
function bez(c,x){var lo=0,hi=1,t,i;for(i=0;i<40;i++){t=(lo+hi)/2;if(3*(1-t)*(1-t)*t*c[0]+3*(1-t)*t*t*c[2]+t*t*t<x)lo=t;else hi=t}return 3*(1-t)*(1-t)*t*c[1]+3*(1-t)*t*t*c[3]+t*t*t}
function play(){
 if(cur)cur();r.removeAttribute('data-intro');
 if(calm.matches||r.hasAttribute('data-still')||document.hidden)return;
 try{sessionStorage.setItem('tid-intro','1')}catch(e){}
 var o=document.getElementById('intro-t').content.firstElementChild.cloneNode(true),anims=[],ev=['pointerdown','keydown','wheel','touchstart'];
 document.body.appendChild(o);
 function add(el,kf,opt){var a=el.animate(kf,Object.assign({fill:'backwards',easing:'linear'},opt));anims.push(a);return a}
 /* 1. rise four storeys: a geometric zoom, so each storey takes the same time to pass */
 var ez=[.5,0,.18,1],fr=[],i;
 for(i=0;i<=30;i++)fr.push({transform:'scale('+(Z*Math.pow(1/Q,K*bez(ez,i/30))).toFixed(4)+')'});
 [].forEach.call(o.querySelectorAll('.zoom,.zoom2'),function(g){add(g,fr,{duration:1500,fill:'forwards'})});
 /* light floods in as you arrive: the depth colour lifts and the small tesseract in the sky fades, so the cell is pure light */
 [].forEach.call(o.querySelectorAll('.vu,.fut'),function(g){add(g,[{opacity:1},{opacity:1,offset:.5},{opacity:0}],{duration:1500,fill:'forwards',easing:'ease-in'})});
 /* 2. the bright cell opens into the left pane; the tower dissolves and the page is behind it */
 var h=document.querySelector('.hero').getBoundingClientRect(),u=Math.max(innerWidth,innerHeight)/128,w=A*Z*Math.pow(1/Q,K)*u,
  x=(innerWidth-w)/2,y=(innerHeight-w)/2,cell=o.querySelector('.cell'),px=function(v){return v.toFixed(1)+'px'};
 var open=add(cell,[{left:px(x),top:px(y),width:px(w),height:px(w),borderRadius:'50%%',opacity:1},{left:px(h.left),top:px(h.top),width:px(h.width),height:px(h.height),borderRadius:'0',opacity:1}],
  {delay:1450,duration:500,easing:'cubic-bezier(.5,0,.2,1)',fill:'forwards'});
 add(cell.firstChild,[{opacity:1},{opacity:1,offset:.3},{opacity:0}],{delay:1450,duration:500,fill:'forwards'});
 add(o.querySelector('.tower'),[{opacity:1},{opacity:0}],{delay:1450,duration:300,fill:'forwards',easing:'ease-out'});
 add(document.querySelector('.panel'),[{opacity:0},{opacity:1}],{delay:1500,duration:450});
 /* 3. out of the cell: the tower you came through becomes the mark, and the name settles beside it */
 var E='cubic-bezier(.2,.7,.2,1)',hero=document.querySelector('.hero');
 add(hero.querySelector('.big'),[{opacity:0,transform:'scale(1.6)'},{opacity:1,transform:'none'}],{delay:1950,duration:450,easing:E});
 add(hero.querySelector('.nm'),[{opacity:0,transform:'translateY(14px)'},{opacity:1,transform:'none'}],{delay:2000,duration:400,easing:E});
 [].forEach.call(hero.querySelectorAll('p'),function(p){add(p,[{opacity:0},{opacity:1}],{delay:2150,duration:300})});
 function stop(){anims.forEach(function(a){a.cancel()});o.remove();ev.forEach(function(e){removeEventListener(e,stop,true)});cur=null}
 cur=stop;ev.forEach(function(e){addEventListener(e,stop,true)});
 open.finished.then(function(){o.remove()},function(){});
 Promise.all(anims.map(function(a){return a.finished})).then(stop,function(){});
 /* belt and braces: whatever the animation clock does (a throttled tab, a stalled frame), the page is never covered after 2.5 s */
 var at=q.get('at');if(at!==null)anims.forEach(function(a){a.pause();a.currentTime=+at});else{var tm=setTimeout(stop,2500);anims.push({cancel:function(){clearTimeout(tm)},finished:Promise.resolve()})}
}
document.getElementById('replay').onclick=function(e){e.stopPropagation();play()};
if(r.hasAttribute('data-intro')||q.get('intro')==='1'||q.has('at'))play();})();
"""


def sign_in():
    panel_html = re.search(r'(<p class="vh" id="say".*?)</div>\n</main>', V3, re.S).group(1)
    panel_html = re.sub(r'<div class="us"><svg class="mk".*?</svg>', lambda _: f'<div class="us">{mark("us", SMALL, 40, still=True)}', panel_html, flags=re.S)
    panel_html = panel_html.replace('href="sign-in-v3.html"', 'href="sign-in-r14.html"')
    logic = re.findall(r"<script>(.*?)</script>", V3, re.S)[1]
    head_js = HEAD_JS + (";var q2=new URLSearchParams(location.search),s=null;try{s=sessionStorage.getItem('tid-intro')}catch(e){s='1'}"
                         "if(!s&&!r.hasAttribute('data-still')&&!matchMedia('(prefers-reduced-motion: reduce)').matches&&!document.hidden&&!q2.has('state'))r.setAttribute('data-intro','')})();")
    js = INTRO_JS % {"q": TOWER["q"], "k": K_RISE, "a": TOWER["A"], "z": Z0}
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sign in - Tesseract ID</title>
<link rel="icon" href="logo/r14-favicon.svg">
<script>
/* before the first paint: theme and motion as in the console; and whether the intro plays (once per browser session) */
{head_js}
</script>
<style>
{ROOT}
{SIGN_CSS}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="bar">
<span class="dn">Design only, round 14b</span><span class="sp"></span>
<button id="replay" type="button">Replay intro</button>
<label>Show state (demo)<select id="pick">
<option value="email">Email</option><option value="look">Looking up and hand-off</option><option value="key">Passkey (idea)</option>
<option value="in">Signed in</option><option value="denied">Access denied by the organisation</option><option value="unassigned">Not assigned to Tesseract</option>
<option value="unknown">Domain not matched (neutral message)</option><option value="down">Provider unreachable</option><option value="expired">Session expired</option><option value="signed-out">Signed out</option></select></label>
<button id="show" type="button">Show</button>
<button id="motion" type="button"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path class="pause" d="M3 2H6.5V14H3ZM9.5 2H13V14H9.5Z"/><path class="play" d="M3 1.5L14 8L3 14.5Z"/></svg></button>
<button id="theme" type="button">Theme</button>
</header>
<main id="main" class="si" tabindex="-1">
<div class="hero">
{mark("hero", BIG, 184, still=True).replace('class="r14 still"', 'class="r14 still big"')}
{WORD}
<p>Check an identity change before it goes live.</p>
<p class="meta">You sign in with your organisation's own account. Tesseract never sees your password or your second factor.</p>
</div>
<div class="panel">
{panel_html}</div>
</main>
<template id="intro-t"><div id="intro">{tower()}<div class="cell"><div class="lit"></div></div><button class="skipi" type="button">Skip intro</button></div></template>
<script>{logic}</script>
<script>{js}</script>
</body>
</html>
"""


if __name__ == "__main__":
    files = {"logo-r14.html": logo_page(), "sign-in-r14.html": sign_in(), "logo/r14-favicon.svg": favicon()}
    for name, text in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        print(f"wrote {name} ({len(text) // 1024} KB)")
    print("lowest contrast:", ", ".join(f"{k} {v:.2f}" for k, v in check().items()))
