# Round 12 (TES-19): logo options + Instrument PASS and RISK + animated traces. Run: python design/_src/r12.py
# Writes logo-r12.html, logo/r12-*.svg, verdict-pass-r12-instrument.html, verdict-risk-r12-instrument.html and
# rewrites only verdict-fail-r11-instrument.html and overview-r11-instrument.html (new logo, animated trace).
# Every number and digest is synthetic engine output; this script only lays it out.
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r10  # noqa: E402
import r11  # noqa: E402
from r10 import ICON, v, ev, table, register, ratio  # noqa: E402

OUT = r10.OUT
D = "instrument"
TOK = r11.DIRS[D]["tok"]
PROBE = ("#2f3f8f", "#9aa8f0")  # brand: the measuring channel. Not a verdict colour (fail orange, risk amber, pass green)
ASM = '<span class="asm">Assumed, not yet in the product: {}</span>'

# ================================================================ logo geometry, integer grid (24 for the mark, 16 for the favicon)
# Each builder returns SVG inner markup; k = ink, p = probe colour, g = muted. cls() maps a role to attributes.


def att(mode, role, x=""):
    if mode == "css":  # inline in pages: colours from the theme
        return f'class="{role} {x}"'.replace(' "', '"')
    ink, probe, muted = mode
    c = f' class="{x}"' if x else ""
    return {"k": f'stroke="{ink}"', "p": f'stroke="{probe}"', "pf": f'fill="{probe}"', "kf": f'fill="{ink}"', "g": f'stroke="{muted}"'}[role] + c


def m_offset(mode, ghost=False):
    """A tesseract face-on: frame, one cell moved two units up and right, four joins corner to corner."""
    g = (f'<path {att(mode, "g", "gh")} stroke-width="1" stroke-dasharray="1 1" d="M8.5 8.5H15.5V15.5H8.5Z"/>' if ghost else "")
    j = "".join(f'<path {att(mode, "k", "j")} pathLength="1" stroke-width="2" d="{d}"/>' for d in ("M10 6L1 1", "M18 6L23 1", "M18 14L23 23", "M10 14L1 23"))
    return (f'<g fill="none">{g}{j}<path {att(mode, "k", "fr")} pathLength="1" stroke-width="2" stroke-linecap="square" d="M1 1H23V23H1Z"/>'
            f'<path {att(mode, "p", "c")} stroke-width="2" d="M10 6H18V14H10Z"/></g>')


def inset_quad(q, sides, d):
    """Move the listed sides of a convex quad inwards by d and return the new corners (exact line intersections)."""
    n = len(q)
    cx, cy = sum(p[0] for p in q) / n, sum(p[1] for p in q) / n
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = q[i], q[(i + 1) % n]
        nx, ny = y2 - y1, x1 - x2
        ln = (nx * nx + ny * ny) ** 0.5
        nx, ny = nx / ln, ny / ln
        if (cx - x1) * nx + (cy - y1) * ny < 0:
            nx, ny = -nx, -ny
        o = d if i in sides else 0
        lines.append(((x1 + nx * o, y1 + ny * o), (x2 - x1, y2 - y1)))
    out = []
    for i in range(n):
        (p, r), (s, t) = lines[i - 1], lines[i]
        den = r[0] * t[1] - r[1] * t[0]
        u = ((s[0] - p[0]) * t[1] - (s[1] - p[1]) * t[0]) / den
        out.append((p[0] + r[0] * u, p[1] + r[1] * u))
    return out


def m_solid(mode, S=24, cell=(10, 6, 8), gap=2):
    """Four faces and a solid cell; every gap is the same width, measured square to its edge."""
    x, y, s = cell
    o = [(0, 0), (S, 0), (S, S), (0, S)]
    i = [(x - gap, y - gap), (x + s + gap, y - gap), (x + s + gap, y + s + gap), (x - gap, y + s + gap)]
    faces = ""
    for k in range(4):
        q = [o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]]
        pts = inset_quad(q, (1, 3), gap / 2)
        d = "M" + "L".join(f"{a:.3f} {b:.3f}".replace(".000", "") for a, b in pts) + "Z"
        faces += f'<path {att(mode, "kf", "f")} style="--i:{k}" d="{d}"/>'
    return faces + f'<path {att(mode, "pf", "c")} d="M{x} {y}h{s}v{s}h-{s}Z"/>'


def fav_offset(mode):
    """16 px: frame 2, solid cell 6, joins 1.5. The cell sits on whole pixels."""
    j = "".join(f'<path {att(mode, "k")} stroke-width="1.5" d="{d}"/>' for d in ("M6 4L1 1", "M12 4L15 1", "M12 10L15 15", "M6 10L1 15"))
    return (f'<g fill="none">{j}<path {att(mode, "k")} stroke-width="2" stroke-linecap="square" d="M1 1H15V15H1Z"/></g>'
            f'<path {att(mode, "pf")} d="M6 4h6v6h-6Z"/>')


def fav_solid(mode):
    return m_solid(mode, S=16, cell=(7, 3, 6), gap=1.5)


OPTS = {
    "offset": {"name": "Offset cell", "vb": 24, "mark": lambda m: m_offset(m), "fav": fav_offset,
               "says": "A tesseract face-on: the frame, one cell moved two units up and right, and the four joins that follow it. Line, 2 units everywhere.",
               "motion": "The frame is drawn once round (0 to 0.45 s). The cell lands where it was today, then steps to where it is now (0.55 to 0.95 s, no overshoot). Last, the joins are traced from the cell out to the frame (to 1.4 s). It rests."},
    "solid": {"name": "Solid faces", "vb": 24, "mark": lambda m: m_solid(m), "fav": fav_solid,
              "says": "The round 5 idea, rebuilt: four faces and a solid cell, every gap exactly 2 units and square to its edge, every corner on a whole unit.",
              "motion": "The four faces land clockwise (0 to 0.5 s). The cell lands where it was today and steps to where it is now (to 1.0 s). It rests."},
    "readings": {"name": "Two readings", "vb": 24, "mark": lambda m: m_offset(m, ghost=True), "fav": fav_offset,
                 "says": "Offset cell plus where the cell was today, dotted, like the dashed trace on the verdict page. The still keeps both readings.",
                 "motion": "The frame is drawn (0 to 0.45 s), today's cell lands dotted, the cell steps out of it to where it is now (to 0.95 s), the joins are traced (to 1.4 s). It rests."},
}
PICK = "offset"


def svg(opt, mode, size=None, fav=False, cls="mk", anim=False, label=None):
    O = OPTS[opt]
    vb = 16 if fav else O["vb"]
    inner = O["fav"](mode) if fav else O["mark"](mode)
    a = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true"'
    sz = f' width="{size}" height="{size}"' if size else ""
    da = f' data-anim id="{anim}"' if anim else ""
    return f'<svg class="{cls} o-{opt}" viewBox="0 0 {vb} {vb}"{sz}{a}{da}>{inner}</svg>'


def file_svg(opt, mode, fav=False):
    O = OPTS[opt]
    vb = 16 if fav else O["vb"]
    inner = O["fav"](mode) if fav else O["mark"](mode)
    inner = re.sub(r' class="(j|fr|c|gh|f)"| style="--i:\d"| pathLength="1"', "", inner)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb} {vb}">{inner}</svg>\n'


def favicon_file(opt):
    """One file for both themes: colours switch with the browser's scheme."""
    inner = OPTS[opt]["fav"]("css")
    st = (f"<style>.k{{stroke:{TOK['text'][0]}}}.kf{{fill:{TOK['text'][0]}}}.p{{stroke:{PROBE[0]}}}.pf{{fill:{PROBE[0]}}}"
          f"@media(prefers-color-scheme:dark){{.k{{stroke:{TOK['text'][1]}}}.kf{{fill:{TOK['text'][1]}}}.p{{stroke:{PROBE[1]}}}.pf{{fill:{PROBE[1]}}}}}</style>")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">{st}{inner}</svg>\n'


LIGHT = (TOK["text"][0], PROBE[0], TOK["muted"][0])
DARK = (TOK["text"][1], PROBE[1], TOK["muted"][1])
MONO = ("currentColor", "currentColor", "currentColor")

# motion: one play, 1.4 s or less, ease-out that settles without overshoot; transform, opacity and stroke-dashoffset only
MARKCSS = """
.mk .k{stroke:currentColor}.mk .kf{fill:currentColor}.mk .p{stroke:var(--probe)}.mk .pf{fill:var(--probe)}.mk .g{stroke:var(--muted)}
.mk.play .fr{stroke-dasharray:1;animation:mkd .45s cubic-bezier(.2,0,0,1) backwards}
.mk.play .j{stroke-dasharray:1;animation:mkd .4s cubic-bezier(.2,0,0,1) 1s backwards}
.mk.play .c{animation:mkin .1s linear .45s backwards,mkmv .4s cubic-bezier(.3,0,0,1) .55s backwards}
.mk.play .gh{animation:mkin .1s linear .45s backwards}
.mk.play .f{animation:mkin .12s linear calc(var(--i)*.12s) backwards}
.mk.o-solid.play .c{animation:mkin .1s linear .5s backwards,mkmv .4s cubic-bezier(.3,0,0,1) .6s backwards}
@keyframes mkd{from{stroke-dashoffset:1}}@keyframes mkin{from{opacity:0}}@keyframes mkmv{from{transform:translate(-2px,2px)}}
:root[data-paused] .play,:root[data-paused] .play *{animation-play-state:paused!important}
@media print{.play,.play *{animation:none!important}}
"""

# shared motion script: plays [data-anim] once on load, Replay per group, header Pause remembered
MJS = """(function(){var r=document.documentElement,K='tes-motion';
function off(){return r.dataset.motion==='reduce'||matchMedia('(prefers-reduced-motion: reduce)').matches}
function play(el){el.classList.remove('play');void el.getBoundingClientRect();el.classList.add('play')}
addEventListener('DOMContentLoaded',function(){var pz=document.getElementById('pz'),st=false;try{st=localStorage.getItem(K)==='off'}catch(e){}
function paused(){return r.hasAttribute('data-paused')}
function lab(){if(!pz)return;pz.hidden=off();pz.setAttribute('aria-pressed',paused());pz.textContent=paused()?'Play motion':'Pause motion'}
function set(p){if(p)r.setAttribute('data-paused','');else r.removeAttribute('data-paused');try{localStorage.setItem(K,p?'off':'on')}catch(e){}lab()}
if(st)r.setAttribute('data-paused','');lab();if(pz)pz.onclick=function(){set(!paused())};
[].forEach.call(document.querySelectorAll('[data-rp]'),function(b){b.hidden=off()});
if(!off()&&!st)[].forEach.call(document.querySelectorAll('[data-anim]'),play);
document.addEventListener('click',function(e){var b=e.target.closest('[data-rp]');if(!b||off())return;set(false);b.dataset.rp.split(' ').forEach(function(i){play(document.getElementById(i))})});
});})();"""


# ================================================================ logo page
def logo_page():
    tok = ";".join(f"--{k}:light-dark({a},{b})" for k, (a, b) in TOK.items()) + f";--probe:light-dark({PROBE[0]},{PROBE[1]})"
    cards = ""
    for o, O in OPTS.items():
        pk = ' <span class="pk">Designer\'s pick</span>' if o == PICK else ""
        tiles = ""
        for th in ("light", "dark"):
            tiles += (f'<div class="tile {th}"><p class="t">{th.capitalize()}</p><div class="row">{svg(o, "css", 96, label=f"{O["name"]}, {th}")}'
                      + "".join(f'<figure>{svg(o, "css", s, fav=True, cls="mk fv")}<figcaption>{s}</figcaption></figure>' for s in (16, 32, 64)) + "</div></div>")
        tiles += (f'<div class="tile mono"><p class="t">Mono, one ink</p><div class="row">{svg(o, MONO, 96, label=f"{O["name"]}, mono")}'
                  + "".join(f'<figure>{svg(o, MONO, s, fav=True, cls="mk fv")}<figcaption>{s}</figcaption></figure>' for s in (16, 32, 64)) + "</div></div>")
        cards += (f'<section class="opt" aria-labelledby="h-{o}"><h2 id="h-{o}">{O["name"]}{pk}</h2><p>{O["says"]}</p>'
                  f'<div class="stage"><div class="mv"><p class="t">Motion, one play</p>{svg(o, "css", 160, anim=f"a-{o}", label=f"{O["name"]}, moving")}'
                  f'<button class="btn" type="button" data-rp="a-{o}">Replay</button></div>'
                  f'<div class="mv"><p class="t">Reduced motion and print: the final state</p>{svg(o, "css", 160, label=f"{O["name"]}, final state")}</div>'
                  f'<div class="mv nm"><p class="t">With the name, header size</p><span class="lock">{svg(o, "css", 24, cls="mk hd")}Tesseract ID</span></div></div>'
                  f'<p class="cap">{O["motion"]}</p><div class="tiles">{tiles}</div></section>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Logo, round 12 - Tesseract ID</title>
<link rel="icon" href="logo/r12-favicon.svg">
<style>
:root,.light,.dark{{{tok}}}
:root{{color-scheme:light dark}}:root[data-theme=light],.light{{color-scheme:light}}:root[data-theme=dark],.dark{{color-scheme:dark}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.5 "Cascadia Mono",Consolas,ui-monospace,monospace}}
main{{max-width:1312px;margin:0 auto;padding:24px 32px 64px;display:grid;gap:24px}}
h1{{font-size:28px;margin:0}}h2{{font-size:18px;margin:0 0 4px}}p{{margin:0;max-width:96ch}}
.bar{{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;padding:12px 32px;border-bottom:1px solid var(--line)}}.bar .sp{{flex:1}}
:focus-visible{{outline:2px solid var(--focus);outline-offset:2px}}
.btn{{min-height:32px;min-width:32px;padding:4px 12px;font:inherit;border:1px solid var(--line);background:var(--well);color:var(--text);cursor:pointer}}
a{{color:inherit}}.m{{color:var(--muted)}}.opt{{background:var(--surface);border:1px solid var(--line);padding:24px;display:grid;gap:16px}}
.pk{{font-size:13px;border:1px solid var(--text);padding:0 6px;margin-left:8px;vertical-align:middle}}
.stage{{display:flex;flex-wrap:wrap;gap:16px}}.mv{{background:var(--well);border:1px solid var(--soft);padding:16px;display:grid;gap:12px;justify-items:start;align-content:start}}
.t{{font-size:12px;color:var(--muted)}}.cap{{font-size:13px;color:var(--muted)}}
.tiles{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}}
.tile{{background:var(--bg);color:var(--text);border:1px solid var(--soft);padding:16px;display:grid;gap:12px}}
.tile.mono{{background:#ffffff;color:#000000}}.tile.mono .t,.tile.mono figcaption{{color:#3a3a3a}}
.row{{display:flex;flex-wrap:wrap;gap:16px;align-items:end}}figure{{margin:0;display:grid;justify-items:center;gap:4px}}figcaption{{font-size:12px;color:var(--muted)}}
.lock{{display:inline-flex;align-items:center;gap:8px;font-weight:700}}
svg{{display:block}}
.notes{{background:var(--surface);border:1px solid var(--line);padding:24px}}.notes ul{{margin:8px 0 0;padding-left:20px}}
{MARKCSS}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}:root[data-motion=reduce] *{{animation:none!important}}
@media(max-width:900px){{.tiles{{grid-template-columns:minmax(0,1fr)}}main{{padding:16px}}.bar{{padding:12px 16px}}.opt{{padding:16px}}}}
</style>
<script>{r11.JS.replace("tes-r11-theme", "tes-r12-theme")}</script>
<script>{MJS}</script>
</head>
<body>
<header class="bar"><span class="lock">{svg(PICK, "css", 24, cls="mk hd", anim="hdr")}Tesseract ID</span><span class="sp"></span><button class="btn" id="pz" type="button" aria-pressed="false" hidden>Pause motion</button><button class="btn" id="kb" type="button" hidden>Go to</button><button class="btn" id="thm" type="button">Dark theme</button><dialog id="kd"><input id="kq"></dialog></header>
<main id="main">
<div><h1>Logo, round 12: three options in the Instrument palette</h1>
<p class="m">The colour is the probe, the measuring channel: ink {LIGHT[0]} / {DARK[0]} and probe {PROBE[0]} / {PROBE[1]}. It is no verdict colour, so the logo never reads as a result. Each motion plays once, 1.4 s or less, then rests; Replay plays it again and the header's Pause holds it. Add <code>?theme=dark</code> or <code>?motion=reduce</code> to force a state. <a href="index.html">Start page</a></p></div>
{cards}
<section class="notes" aria-labelledby="wh"><h2 id="wh">Why the round 5 mark felt sloppy, and what changed</h2><ul>
<li>Geometry: the four cuts ran to a point inside the cell, not to its corners, so the joins met the cell at four different, unrelated places. Now every join runs corner to corner.</li>
<li>Pixel grid: the cell sat on 5.95 to 10.99, so at 16 and 32 px every edge was a grey blur. Now every edge is on a whole unit, and the favicon is drawn again on a 16 grid.</li>
<li>Joins and weights: the cuts were masked strokes that left notches at the outer corners and looked thinner on the diagonal. Now one stroke weight, square caps on the frame, exact faces in Solid.</li>
<li>Timing: a 6 s loop that breathed for ever, with a symmetric ease. Now one play, ease-out, no overshoot, and it rests on the final state.</li>
</ul><p class="m" style="margin-top:8px">Pick: Offset cell. Exported as <code>logo/r12-mark-light.svg</code>, <code>-dark</code>, <code>-mono</code> and <code>logo/r12-favicon.svg</code>.</p></section>
</main>
</body>
</html>
"""


# ================================================================ trace figure with hop cells (FAIL, PASS, RISK)
TRACECSS = """
:root{--probe:light-dark(#2f3f8f,#9aa8f0)}
.bar .home{display:inline-flex;align-items:center;gap:8px}.bar .home svg{width:24px;height:24px;flex:none}
.asm{display:inline-block;font-size:var(--f0);color:var(--muted);border:1px dashed var(--line);padding:0 6px;margin:4px 0}
.figtop{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px 16px;align-items:start}
.btn[hidden]{display:none}
.plot{grid-column:2/-1;position:relative;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));height:var(--ph,64px)}
.plot .lv{z-index:1}
.hp{position:relative}
.hp>i{position:absolute;display:block}
.hp .pv{left:0;right:0;height:3px;margin-top:-1.5px;background:var(--text)}
.hp .ac{left:0;right:0;height:2px;margin-top:-1px;background:repeating-linear-gradient(90deg,var(--text) 0 6px,transparent 6px 10px)}
.hp .pvv{left:-1.5px;width:3px;background:var(--text)}
.hp .acv{left:-1px;width:2px;background:repeating-linear-gradient(180deg,var(--text) 0 4px,transparent 4px 7px)}
.hp .gap,.hp .ac{animation:none}
.hp .gap{left:0;right:0;background:repeating-linear-gradient(135deg,var(--fail) 0 2px,transparent 2px 6px);border-top:2px solid var(--fail)}
.hp .band{left:0;right:0;background:repeating-linear-gradient(135deg,var(--risk) 0 2px,transparent 2px 6px);border-top:2px dashed var(--risk);border-bottom:2px dashed var(--risk)}
.hp .mk1{top:0;bottom:0;width:3px;left:-1.5px}.hp .mk1.end{left:auto;right:-1.5px}
.hp .mk1.FAIL{background:var(--fail)}.hp .mk1.RISK{background:var(--risk)}.hp .mk1.PASS{background:var(--pass)}
.hp .tag1{top:2px;left:6px;font:700 var(--f0)/1 var(--sans);font-style:normal;background:var(--well);padding:2px 4px;white-space:nowrap}.hp .tag1.end{left:auto;right:6px}
.tag1.FAIL{color:var(--fail)}.tag1.RISK{color:var(--risk)}.tag1.PASS{color:var(--pass)}
.rd.r{color:var(--risk);font-weight:700}.rd.p{color:var(--pass);font-weight:700}
.gapnote.RISK{color:var(--risk)}.gapnote.PASS{color:var(--pass)}
/* motion: hop cells land one by one, today first; the changed trace ends on its marker */
.play .hp,.play .rd{animation:wipe .18s cubic-bezier(.2,0,0,1) var(--t) backwards}
.play .hp>.mk1,.play .hp>.tag1{animation:mkin .2s linear var(--m) backwards}
@keyframes wipe{from{clip-path:inset(-8px 100% -8px 0)}to{clip-path:inset(-8px -8px -8px -8px)}}
@keyframes mkin{from{opacity:0}}
.play .strip i{animation:mkin .14s linear var(--t) backwards}
.strip i{animation:none}
:root[data-paused] .play,:root[data-paused] .play *{animation-play-state:paused!important}
@media print{.play,.play *{animation:none!important}.btn[data-rp],#pz{display:none}}
@media(max-width:640px){.hp .tag1{display:none}.rd.r{white-space:normal}}
"""

BEAT, GAPROW = 150, 300  # ms between hops, pause between today and the changed row


def tracefig(fid, title, src, steps, rows, Y, H, kind, part, note, hop_ev, key_extra=""):
    """rows: [(name, sub, proven, accepted)]; a proven value of None at a hop is a band (cannot say: 2 or 3).
    part: hop index where the changed row parts (FAIL), is first approximated (RISK) or None (PASS: arrives)."""
    head = '<div class="rn" aria-hidden="true"></div>' + "".join(f'<div class="h"><b>{i + 1}<span class="nm"> {a}</span></b><span class="nm">{b}</span></div>' for i, (a, b) in enumerate(steps))
    lv = "".join(f'<span class="lv" style="top:{y / H * 100:.2f}%">{k}</span>' for k, y in Y.items())
    top = lambda y: f"{y / H * 100:.2f}%"  # noqa: E731
    out, t0, last = "", 0, 0
    lo, hi = min(Y), max(Y)
    for ri, (name, sub, pv, ac) in enumerate(rows):
        changed = ri == len(rows) - 1
        cells, rds = "", ""
        for i in range(5):
            # timing: today hop by hop; changed row hop by hop up to `part`, then the rest as one beat
            k = i if not (changed and part is not None) else min(i, part)
            t = t0 + k * BEAT
            last = max(last, t)
            ins = ""
            band = pv[i] is None
            if band:
                ins += f'<i class="band" style="top:{top(Y[ac[i]])};height:{(Y[ac[i] - 1] - Y[ac[i]]) / H * 100:.2f}%"></i>'
            elif ac[i] > pv[i]:
                ins += f'<i class="gap" style="top:{top(Y[ac[i]])};height:{(Y[pv[i]] - Y[ac[i]]) / H * 100:.2f}%"></i>'
            if not band:
                ins += f'<i class="pv" style="top:{top(Y[pv[i]])}"></i>'
                if i and pv[i - 1] is not None and pv[i - 1] != pv[i]:
                    a, b = sorted((Y[pv[i - 1]], Y[pv[i]]))
                    ins += f'<i class="pvv" style="top:{top(a)};height:{(b - a) / H * 100:.2f}%"></i>'
            ins += f'<i class="ac" style="top:{top(Y[ac[i]])}"></i>'
            if i and ac[i - 1] != ac[i]:
                a, b = sorted((Y[ac[i - 1]], Y[ac[i]]))
                ins += f'<i class="acv" style="top:{top(a)};height:{(b - a) / H * 100:.2f}%"></i>'
            if changed and ((part is not None and i == part) or (part is None and i == 4)):
                end = " end" if part is None else ""
                word = {"FAIL": "parts here", "RISK": "not exact from here", "PASS": "arrives"}[kind]
                ins += f'<i class="mk1 {kind}{end}"></i><i class="tag1 {kind}{end}">{word}</i>'
            cells += f'<div class="hp" style="--t:{t}ms">{ins}</div>'
            hot = changed and ((part is not None and i >= part))
            c = {"FAIL": " g", "RISK": " r", "PASS": ""}[kind] if hot else (" p" if changed and kind == "PASS" and i == 4 else "")
            val = "2 or 3" if band else str(pv[i])
            e = " <span class=nm>" + ev(*hop_ev[i].split()) + "</span>" if changed else ""
            rds += f'<div class="rd{c}" style="--t:{t}ms"><span class="sr">{name}, step {i + 1}: </span>{val} / {ac[i]}<span class="sr"> factors proven / accepted</span>{e}</div>'
        out += (f'<div class="rn">{name}<span>{sub}</span></div><div class="plot" aria-hidden="true">{lv}{cells}</div>'
                f'<div class="rn" aria-hidden="true"></div>{rds}')
        t0 = t0 + 5 * BEAT + GAPROW
    mark_t = last + 220
    out = out.replace("--t:", "--m:%dms;--t:" % mark_t)
    key = ('<ul class="key"><li><svg viewBox="0 0 32 12" aria-hidden="true"><path d="M0 6H32" stroke="currentColor" stroke-width="3"/></svg>Factors proven</li>'
           '<li><svg viewBox="0 0 32 12" aria-hidden="true"><path d="M0 6H32" stroke="currentColor" stroke-width="2" stroke-dasharray="6 4"/></svg>Factors the next system accepts</li>'
           + key_extra + '<li>Readouts: proven / accepted</li></ul>')
    return (f'<figure class="sig tr2" aria-labelledby="{fid}h"><div class="figtop"><figcaption><h3 id="{fid}h">{title}</h3><p class="src">{src}</p>{ASM.format("factors per step")}</figcaption>'
            f'<button class="btn" type="button" data-rp="{fid}" hidden>Replay</button></div>'
            f'{key}<div class="grid" id="{fid}" data-anim style="--ph:{H}px">{head}{out}</div>{note}</figure>')


GAPKEY = '<li><svg viewBox="0 0 32 12" aria-hidden="true"><rect width="32" height="12" fill="none" stroke="var(--fail)" stroke-width="2"/><path d="M4 12l8-12M12 12l8-12M20 12l8-12" stroke="var(--fail)" stroke-width="2"/></svg>Accepted with no proof</li>'
BANDKEY = '<li><svg viewBox="0 0 32 12" aria-hidden="true"><rect x="1" y="1" width="30" height="10" fill="none" stroke="var(--risk)" stroke-width="2" stroke-dasharray="4 2"/><path d="M4 12l8-12M12 12l8-12M20 12l8-12" stroke="var(--risk)" stroke-width="2"/></svg>Proven: cannot say, approximated</li>'


def sig_fail():
    P, A = r11.PROVEN, r11.ACCEPT
    return tracefig("t2", "Proof and trust at each step, counterexample CX-2041-1",
                    f'Engine values per step: factors proven {ev("EV-4106")} and factors the next system accepts {ev("EV-4103", "EV-4104")}. The same steps, with the evidence for each, are in the proof table below',
                    r11.STEPS, [("Today", "proof and trust agree at every step", P["today"], A["today"]), ("After the change", "they part at step 3", P["after"], A["after"])],
                    {2: 12, 1: 40}, 64, "FAIL", 2,
                    f'<p class="gapnote">From step 3, Entra accepts 2 factors where 1 was proven. 1,240 users, 17 privileged {ev("EV-4107")}</p>', r11.HOP_EV, GAPKEY)


# ================================================================ page shell (Instrument, with logo, Pause and Replay)
LINKS = [("overview-r11-instrument.html", "Overview"), ("verdict-fail-r11-instrument.html", "CHG-2041, FAIL"), ("verdict-risk-r12-instrument.html", "CHG-2040, RISK"),
         ("verdict-pass-r12-instrument.html", "CHG-2039, PASS"), ("logo-r12.html", "Logo, round 12"), ("index.html", "Start page"), ("#reg", "Evidence register")]


def page(d, title, h1, meta, action, body, ov=False):
    k = "".join(f'<li><a href="{u}">{t}</a></li>' for u, t in LINKS)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} - Tesseract ID (Instrument)</title>
<link rel="icon" href="logo/r12-favicon.svg">
<style>
{r11.css(D)}{TRACECSS}{MARKCSS}</style>
<script>{r11.JS}</script>
<script>{MJS}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="bar"><a class="home" href="index.html">{svg(PICK, "css", 24, cls="mk hd", anim="hdr")}Tesseract ID</a><h1>{h1}</h1><p class="meta">{meta}</p>{action}<button class="btn" id="pz" type="button" aria-pressed="false" hidden>Pause motion</button><button class="btn" id="kb" type="button" aria-keyshortcuts="Meta+K Control+K">Go to <kbd>⌘K</kbd></button><button class="btn" id="thm" type="button">Dark theme</button></header>
<dialog id="kd" aria-label="Go to"><form method="dialog"><label for="kq">Go to</label><input id="kq" type="search" autocomplete="off"><ul>{k}</ul><button class="btn" type="submit">Close</button></form></dialog>
<main id="main" tabindex="-1">
{r10.nw(body)}
</main>
</body>
</html>
"""


# ---------------------------------------------------------------- overview strips: same landing, row by row
def strip(code, row=[0]):  # noqa: B006  shortcut: a call counter orders rows; fine for one generated page
    r = row[0]
    row[0] += 1
    lab = "; ".join(f"step {i + 1} {r11.SWORD[c]}" for i, c in enumerate(code))
    first = next((i for i, c in enumerate(code) if c in "gu"), None)
    word = {"g": "Trust exceeds proof from step", "u": "Not exact from step"}[code[first]] if first is not None else ""
    base = r * 520
    cells = "".join(f'<i class="{c}" style="--t:{base + min(i, first if first is not None else 9) * 90}ms"></i>' for i, c in enumerate(code))
    return f'<span class="strip" role="img" aria-label="{lab}">{cells}</span><span class="parts">{word} {first + 1}</span>'


def overview():
    r11.strip = strip
    html = r11.overview(D)
    html = html.replace('<ul class="skey" aria-label="Key to the five-step strip">',
                        '<div class="figtop">' + ASM.format("factors per step, behind each strip") + '<button class="btn" type="button" data-rp="qt" hidden>Replay</button></div><ul class="skey" aria-label="Key to the five-step strip">', 1)
    return html.replace('<table role="table" class="r">', '<table role="table" class="r" id="qt" data-anim>', 1)  # the queue is the first table


def fail():
    r11.SIG[D] = sig_fail
    return r11.verdict(D)


# ================================================================ PASS, CHG-2039
PASS_REG = [
    ("EV-3901", "ChangeSet", "Entra CA-03, before and after; read 08:50:30"),
    ("EV-3902", "Snapshot SN-0196", "All connected tenants, state before the change; read 08:51:04"),
    ("EV-3903", "Access policy", "Entra CA-03 scope and exclusions; from SN-0196"),
    ("EV-3904", "Registered methods", "Entra authentication methods, 17 users; from SN-0196"),
    ("EV-3905", "Federation trust", "Entra domain corp.example; from SN-0196"),
    ("EV-3906", "Solver result UNSAT", "INV-014, INV-006, INV-022; 08:54:20"),
    ("EV-3907", "Replay RP-0517", "Privileged sign-ins, 25 Oct to 23 Nov 2026 (30 days); 08:53:11"),
    ("EV-3908", "Vendor oracle", "Entra What-If for CA-03; 08:54:41"),
    ("EV-3909", "Model coverage", "All parts on this path exact; 08:54:55"),
]
PASS_TICKET = """CHG-2039 PASS: Require phishing-resistant MFA for privileged roles
Verdict VR-2039, 24 Nov 2026, 08:55 IST
Why it passes: no counterexample exists for the 3 rules checked. Break-glass accounts stay excluded. EV-3903 EV-3906
What changes: CA-03 asks privileged roles for phishing-resistant MFA, not any MFA. EV-3901
Who is affected: 17 privileged users. All have a suitable method, so nobody is blocked. EV-3904 EV-3907
What PASS does not cover: a harm that none of the 3 rules describes is not checked. EV-3906
What we could not model exactly: none. EV-3909
Wording drafted by AI. Verdict, counts and diff come from the engine."""
PASS_STEPS = [("Password", "PingOne"), ("Second factor", "PingID or key"), ("MFA claim", "PingOne to Entra"), ("Access policy", "Entra CA-03"), ("Result", "Admin portal")]


def cells(items):
    return '<dl class="cells">' + "".join(f'<div><dt>{a}</dt><dd><span class="n">{b}</span><span class="d">{c}</span></dd></div>' for a, b, c in items) + "</dl>"


def steptable(steps, rows, word="Differs", word2=None):
    heads = [""] + [f"{i + 1} {a}<br><span class=muted>{b}</span>" for i, (a, b) in enumerate(steps)]
    th = "".join(f'<th role="columnheader" scope="col">{h}</th>' if h else '<td role="cell"></td>' for h in heads)
    body = ""
    for name, vals, hot in rows:
        tds = ""
        for i, (s, det, e) in enumerate(vals):
            h = i in hot
            mark = f'<span class="diff">{word if i == min(hot) or not word2 else word2}</span>' if h else ""
            tds += f'<td role="cell" data-l="{i + 1} {steps[i][0]}"{" class=hot" if h else ""}>{mark}<span class="s">{s}</span>{det} {ev(*e.split())}</td>'
        body += f'<tr role="row"><th role="rowheader" scope="row">{name}</th>{tds}</tr>'
    return f'<table role="table" class="r trace"><caption class="sr">The same sign-in, step by step</caption><thead role="rowgroup"><tr role="row">{th}</tr></thead><tbody role="rowgroup">{body}</tbody></table>'


def ticket(text):
    return f'<details class="card"><summary>Ticket text <span class="muted">what Copy for the ticket copies, folded</span></summary><textarea id="tk" readonly rows="9" aria-label="Verdict as ticket text" style="width:100%;font:var(--f0)/1.5 Consolas,monospace;background:var(--bg);color:var(--text);border:1px solid var(--line)">{text}</textarea></details>'


ACTION = '<button class="btn main" id="copy" type="button">Copy for the ticket</button><span id="said" role="status"></span>'


def verify(vr):
    return (f'<p class="cmd">Re-check it outside Tesseract <code>tesseract evidence verify {vr} --walk</code></p>{ASM.format("the verify command")}')


def pass_page():
    sig = tracefig("t2", "Proof and trust at each step, privileged sign-in to the Admin portal",
                   f'Engine values per step: factors proven {ev("EV-3906")} and factors the next system accepts {ev("EV-3903", "EV-3905")}. The same steps are in the proof table below',
                   PASS_STEPS, [("Today", "agree at every step", [1, 2, 2, 2, 2], [1, 2, 2, 2, 2]), ("After the change", "agree at every step, to step 5", [1, 2, 2, 2, 2], [1, 2, 2, 2, 2])],
                   {2: 12, 1: 40}, 64, "PASS", None,
                   f'<p class="gapnote PASS">Proof and trust agree at all 5 steps. The second factor must now be a security key or Windows Hello {ev("EV-3901", "EV-3904")}</p>',
                   ["EV-3906", "EV-3901 EV-3904", "EV-3905", "EV-3903 EV-3908", "EV-3906"])
    c = cells([("Rules checked", "3", f"no counterexample for any of them {ev('EV-3906')}"),
               ("Privileged users", "17", f"all have a suitable method {ev('EV-3904')}"),
               ("Blocked", "0", f"of 1,386 replayed sign-ins {ev('EV-3907')}"),
               ("Not modelled exactly", "None", f"every part on this path is exact {ev('EV-3909')}")])
    lead = f'<p class="lead">Proven for the 3 rules checked: privileged roles now need phishing-resistant MFA, and nobody loses access {ev("EV-3906", "EV-3904")}</p>'
    tail = f'<p class="note"><b>What PASS does not cover:</b> a harm that none of the 3 rules describes is not checked {ev("EV-3906")}. Wording drafted by AI; verdict, counts and diff come from the engine</p>'
    vb = f'<section class="card verdict" aria-labelledby="vh"><div class="vhead"><h2 id="vh" class="vword PASS"><span class="sr">Verdict: </span>{ICON["PASS"]}PASS</h2>{lead}</div>{sig}{c}{tail}</section>'

    rules = [["INV-014: every cloud app needs a second factor", "Holds", "Solver, no counterexample (UNSAT)", f'<span class="mono">{r11.digest("EV-3906")}</span>', ev("EV-3906")],
             ["INV-006: break-glass accounts are never blocked", "Holds; bg-01 and bg-02 stay excluded", "Solver, no counterexample (UNSAT)", f'<span class="mono">{r11.digest("EV-3903")}</span>', ev("EV-3903", "EV-3906")],
             ["INV-022: no user loses their only path to a business app", "Holds for all 17 users", "Solver, no counterexample (UNSAT)", f'<span class="mono">{r11.digest("EV-3904")}</span>', ev("EV-3904", "EV-3906")],
             ["CA-03 applies as modelled", "Confirmed", "Entra What-If", f'<span class="mono">{r11.digest("EV-3908")}</span>', ev("EV-3908")]]
    proof = (f'<section class="card" aria-labelledby="pfh"><h2 id="pfh">The proof: what was proved, and how to check it</h2><p class="src">Solver run 08:54:20 against snapshot SN-0196 {ev("EV-3902")}</p>'
             f'{table("What was proved", ["Rule", "Result", "How", "Record digest", "Evidence"], rules)}{ASM.format("record digests")}{verify("VR-2039")}</section>')
    today = [("Correct", "user-0031", "EV-3907"), ("PingID", "Any MFA accepted", "EV-3905"), ("Sent, true", "Second factor happened", "EV-3905"), ("Met", "CA-03 requires MFA", "EV-3903"), ("Opens", "as intended", "EV-3907")]
    after = [("Correct", "user-0031", "EV-3906"), ("Security key", "PingID is not enough", "EV-3901 EV-3904"), ("Sent, true", "Key used", "EV-3905"), ("Met", "Phishing-resistant MFA", "EV-3901 EV-3908"), ("Opens", "as intended", "EV-3906")]
    tr = (f'<section class="card" aria-labelledby="ph"><h2 id="ph">The same sign-in, today and after the change</h2><p class="src">A privileged sign-in to the Admin portal. Only step 2 changes, as intended {ev("EV-3906")}</p>'
          + steptable(PASS_STEPS, [("Today", today, ()), ("After the change", after, (1, 3))], "Changed, as intended")
          + "</section>")
    tr = tr.replace("class=hot>", 'class="hot ok">').replace('<span class="diff">Changed', '<span class="diff ok">Changed')
    diff = [['<span class="tag">Changed</span> Entra &rsaquo; CA-03 &rsaquo; grant', "Require MFA", "Require phishing-resistant MFA", "Key or Windows Hello needed", ev("EV-3901")],
            ['<span class="tag">Unchanged</span> Entra &rsaquo; CA-03 &rsaquo; excluded users', "bg-01, bg-02", "Same", "Break-glass accounts stay out", ev("EV-3903")],
            ['<span class="tag">Unchanged</span> Entra &rsaquo; corp.example &rsaquo; federation trust', "Accepts PingOne MFA", "Same", "That claim does not meet the new grant, so Entra asks for the key", ev("EV-3905")]]
    dif = f'<section class="card" aria-labelledby="dh"><h2 id="dh">Policy diff: one field changes</h2><p class="src">Compared with snapshot SN-0196 {ev("EV-3902")}</p>{table("Semantic policy diff", ["Field", "Before", "After", "Effect", "Evidence"], diff)}</section>'
    who = [["Privileged role holders", "Nothing", "PingID as a method; no access lost", "17", ev("EV-3904", "EV-3907")],
           ["Break-glass accounts", "Nothing", "Nothing", "2 accounts", ev("EV-3903")],
           ["Everyone else", "Nothing", "Nothing", "Not affected", ev("EV-3906")]]
    whosec = f'<section class="card" aria-labelledby="wgh"><h2 id="wgh">Who gains, who loses</h2><p class="src">Replay RP-0517: 182 privileged sign-ins used PingID; those users use their registered key instead {ev("EV-3907")}</p>{table("Who gains and who loses", ["Who", "Gains", "Loses", "Users", "Evidence"], who)}</section>'
    lim = [["Rules checked", "Only the 3 rules above. A harm no rule describes is not checked", ev("EV-3906")],
           ["Time of the snapshot", "State at 08:51 IST. A role granted later is not covered", ev("EV-3902")],
           ["People", "Assumes each user still has their registered key to hand", ev("EV-3904")],
           ["What we could not model exactly", "None. Every part on this path was modelled exactly", ev("EV-3909")]]
    limsec = f'<section class="card" aria-labelledby="lh"><h2 id="lh">What PASS does not cover</h2><p class="src">A PASS is a proof for the rules checked, on this snapshot {ev("EV-3906")}</p>{table("Limits of this verdict", ["Limit", "What it means", "Evidence"], lim)}</section>'
    body = "\n".join([vb, proof, tr, f'<div class="cols">{dif}{whosec}</div>', limsec, ticket(PASS_TICKET), register(PASS_REG)])
    meta = f"CHG-2039, Entra ID. Verdict VR-2039, 24 Nov 2026, 08:55 IST {ev('EV-3901')}"
    return page(D, "PASS: Require phishing-resistant MFA for privileged roles", f'{v("PASS")} Require phishing-resistant MFA for privileged roles', meta, ACTION, body)


# ================================================================ RISK, CHG-2040
RISK_REG = [
    ("EV-4001", "ChangeSet", "Intune policy MAC-03, before and after; read 08:57:10"),
    ("EV-4002", "Snapshot SN-0197", "All connected tenants, state before the change; read 08:58:02"),
    ("EV-4003", "Compliance policy", "Intune MAC-03, non-compliance actions; from SN-0197"),
    ("EV-4004", "Access policies", "Entra CA-12 and CA-13; from SN-0197"),
    ("EV-4005", "Device inventory", "Intune OS version and last check-in; from SN-0197"),
    ("EV-4006", "Solver result: both possible", "INV-022 and INV-014, device state left open; 09:01:12"),
    ("EV-4007", "Replay RP-0519", "Salesforce sign-ins, 25 Oct to 23 Nov 2026 (30 days); 09:00:31"),
    ("EV-4008", "Vendor oracle", "Entra What-If for CA-12 and CA-13; 09:01:40"),
    ("EV-4009", "Model coverage", "What was exact and what was approximated; 09:01:52"),
    ("EV-4010", "Reference check", "1 reference not found in SN-0197: group grp-mac-pilot; 09:01:55"),
]
RISK_TICKET = """CHG-2040 RISK: Raise minimum OS to 14.2
Verdict VR-2040, 24 Nov 2026, 09:02 IST
Why it is RISK: device state is not modelled exactly. Intune knows the OS version only from the last check-in, up to 30 days old. Both outcomes are possible for INV-022. EV-4005 EV-4009
What changes: Macs below macOS 14.2 become non-compliant at once. There is no grace period. EV-4001 EV-4003
Who could be affected: about 412 devices. 37 users could lose Salesforce: it is their only path. EV-4006 EV-4007
What would settle it, not yet verified: have the 37 users' devices check in, or add a grace period, then submit the change again. EV-4007
Wording drafted by AI. Verdict, counts and diff come from the engine."""
RISK_STEPS = [("Password", "Entra"), ("Second factor", "Entra MFA"), ("Device record", "Intune, last check-in"), ("Access policy", "Entra CA-12"), ("Result", "Salesforce")]


def risk_page():
    sig = tracefig("t2", "Proof and trust at each step, a Mac below 14.2 opening Salesforce",
                   f'Engine values per step: factors proven {ev("EV-4006")} and factors the next system accepts {ev("EV-4004")}. A compliant device counts as the third factor. The same steps are in the proof table below',
                   RISK_STEPS, [("Today", "agree at every step", [1, 2, 3, 3, 3], [1, 2, 3, 3, 3]), ("After the change", "cannot say from step 4", [1, 2, 3, None, None], [1, 2, 3, 3, 3])],
                   {3: 14, 2: 38, 1: 62}, 76, "RISK", 3,
                   f'<p class="gapnote RISK">From step 4 the engine cannot say if the device is compliant: its OS version is from the last check-in. If it was not updated, 37 users lose Salesforce {ev("EV-4005", "EV-4009", "EV-4007")}</p>',
                   ["EV-4007", "EV-4007", "EV-4005", "EV-4009 EV-4004", "EV-4006"], BANDKEY)
    c = cells([("Devices", "~412", f"below 14.2 at their last check-in {ev('EV-4005')}"),
               ("Could lose Salesforce", "37", f"users with no other path {ev('EV-4007')}"),
               ("Rule open", "INV-022", f"holds if every device updated; breaks for up to 37 users if not {ev('EV-4006')}"),
               ("Rests on", "3", f"approximations: 1 approximated fact, 1 coverage gap, 1 dangling reference {ev('EV-4009', 'EV-4010')}")])
    lead = f'<p class="lead">Cannot say from step 4: the device\'s OS version is only known from its last check-in, up to 30 days old. Both outcomes are possible for INV-022 {ev("EV-4005", "EV-4009")}</p>'
    tail = '<p class="note"><b>What would settle it, not yet verified:</b> have the 37 users\' devices check in, or add a grace period, then submit the change again. Wording drafted by AI; verdict, counts and diff come from the engine</p>'
    vb = f'<section class="card verdict" aria-labelledby="vh"><div class="vhead"><h2 id="vh" class="vword RISK"><span class="sr">Verdict: </span>{ICON["RISK"]}RISK</h2>{lead}</div>{sig}{c}{tail}</section>'

    rests = [["Approximated fact", "Device OS version between check-ins", "Took the last reported version and tried both outcomes", "<b>Yes.</b> This is why the verdict is RISK", ev("EV-4005", "EV-4009")],
             ["Coverage gap", "Devices with no check-in in 30 days", "Left out: no recent data", "No. But more than 37 users could be affected", ev("EV-4009")],
             ["Dangling reference", "MAC-03 is assigned to group <span class=mono>grp-mac-pilot</span>, which is not in snapshot SN-0197", "Treated as empty", "No. Its devices are also in the main Mac group", ev("EV-4010")],
             ["Exact, for reference", "Time Intune takes to apply the policy", "Treated as immediate", "No. It moves when access is lost, not whether", ev("EV-4009")]]
    restsec = (f'<section class="card" aria-labelledby="rsh"><h2 id="rsh">What this verdict rests on</h2><p class="src">Every part the engine could not model exactly, by kind. Only the first can change the verdict {ev("EV-4009", "EV-4010")}</p>'
               f'{table("Approximations behind this RISK", ["Kind", "Part", "What the engine did instead", "Can it change this verdict?", "Evidence"], rests)}{verify("VR-2040")}</section>')
    today = [("Correct", "user-0655", "EV-4007"), ("Met", "Entra MFA", "EV-4007"), ("14.0", "Received 20 Nov 18:22", "EV-4005"), ("Met", "Compliant, minimum 13.6", "EV-4003 EV-4004"), ("Opens", "user-0655", "EV-4007")]
    upd = [("Correct", "same", "EV-4006"), ("Met", "same", "EV-4006"), ("14.0", "Same record, 20 Nov 18:22", "EV-4005"), ("Met, if now 14.2 or later", "Not known until check-in", "EV-4009 EV-4004"), ("Opens", "no change", "EV-4006")]
    nup = [("Correct", "same", "EV-4006"), ("Met", "same", "EV-4006"), ("14.0", "Same record, 20 Nov 18:22", "EV-4005"), ("Not met, if still 14.0", "Non-compliant, no grace period", "EV-4009 EV-4003 EV-4008"), ("Blocked", "user-0655", "EV-4006")]
    tr = (f'<section class="card" aria-labelledby="ph"><h2 id="ph">The same sign-in: today, and the two possible outcomes</h2><p class="src">Step 4 is approximated: the engine tried both outcomes. The steps after it are exact for each case {ev("EV-4009")}</p>'
          + steptable(RISK_STEPS, [("Today", today, ()), ("After, if updated", upd, (3,)), ("After, if not updated", nup, (3, 4))], "Approximated", "Follows from it")
          + "</section>")
    tr = tr.replace("class=hot", "class=\"hot rk\"")
    diff = [['<span class="tag">Changed</span> Intune &rsaquo; MAC-03 &rsaquo; minimum OS version', "13.6", "14.2", "Older Macs become non-compliant", ev("EV-4001")],
            ['<span class="tag">Unchanged</span> Intune &rsaquo; MAC-03 &rsaquo; mark non-compliant', "After 0 days", "Same", "No grace period to update", ev("EV-4003")],
            ['<span class="tag">Unchanged</span> Entra &rsaquo; CA-12 &rsaquo; grant', "Require compliant device", "Same", "Blocks a non-compliant Mac", ev("EV-4004")]]
    dif = f'<section class="card" aria-labelledby="dh"><h2 id="dh">Policy diff: one field changes, two others now matter</h2><p class="src">Compared with snapshot SN-0197 {ev("EV-4002")}</p>{table("Semantic policy diff", ["Field", "Before", "After", "Effect", "Evidence"], diff)}</section>'
    who = [["Users with this device only", "Nothing", "Salesforce, until they update and check in", "37", ev("EV-4006", "EV-4007")],
           ["Users who also have virtual desktop", "Nothing", "Salesforce from the Mac; they keep it on virtual desktop", "361", ev("EV-4007", "EV-4008")],
           ["Users on 14.2 or later", "Nothing", "Nothing", "Not affected", ev("EV-4005")]]
    whosec = f'<section class="card" aria-labelledby="wgh"><h2 id="wgh">Who could gain, who could lose</h2><p class="src">Replay RP-0519. 398 users own the 412 devices {ev("EV-4007")}</p>{table("Who could gain and who could lose", ["Who", "Gains", "Could lose", "Users", "Evidence"], who)}</section>'
    age = [["Under 1 day", 96, 8], ["1 to 3 days", 148, 14], ["3 to 7 days", 101, 9], ["7 to 30 days", 67, 6]]
    ag = [[a, r10.bar([("RISK", n / 148 * 100)]), n, u] for a, n, u in age]
    agsec = f'<section class="card" aria-labelledby="agh"><h2 id="agh">How old is the data behind this verdict?</h2><p class="src">Devices below 14.2 by last check-in. Snapshot SN-0197, 08:58 IST {ev("EV-4005")}</p>{table("Devices by age of last check-in", ["Last check-in", "", "Devices", "Users with no other path"], ag, num=(2, 3))}</section>'
    body = "\n".join([vb, restsec, tr, f'<div class="cols">{dif}{agsec}</div>', whosec, ticket(RISK_TICKET), register(RISK_REG)])
    meta = f"CHG-2040, Intune. Verdict VR-2040, 24 Nov 2026, 09:02 IST {ev('EV-4001')}"
    return page(D, "RISK: Raise minimum OS to 14.2", f'{v("RISK")} Raise minimum OS to 14.2', meta, ACTION, body)


EXTRA = """
.vword.PASS{color:var(--pass)}.vword.RISK{color:var(--risk)}
.diff.ok{color:var(--pass)}.trace td.hot.rk{box-shadow:inset 0 4px 0 var(--risk)}.trace td.hot.rk .s,.trace td.hot.rk .diff{color:var(--risk)}
.trace td.hot.ok{box-shadow:inset 0 4px 0 var(--text)}.trace td.hot.ok .s{color:var(--text)}
.figtop>figcaption{flex:1 1 480px}
.cmd{margin:12px 0 0;display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;font-size:var(--f0);color:var(--muted)}
.cmd code{font:var(--f1)/1.4 "Cascadia Mono",Consolas,monospace;color:var(--text);background:var(--well);border:1px solid var(--soft);padding:4px 8px;user-select:all}
"""
TRACECSS += EXTRA


def check():
    """Probe colour: 3:1 against every Instrument background (graphic contrast), and distinct from the verdict colours."""
    low = []
    for ti in (0, 1):
        for b in ("bg", "surface", "well"):
            q = ratio(PROBE[ti], TOK[b][ti])
            low.append((q, ti, b))
            assert q >= 3, f"probe on {b}: {q:.2f}"
    for th in (0, 1):
        for vk in ("fail", "risk", "pass"):
            a, b = PROBE[th], TOK[vk][th]
            hue = lambda h: __import__("colorsys").rgb_to_hsv(*(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))[0] * 360  # noqa: E731
            dh = abs(hue(a) - hue(b))
            assert min(dh, 360 - dh) > 60, f"probe too close in hue to {vk}"
    return min(low)


r11.page = page  # r11's verdict and overview build with this shell


if __name__ == "__main__":
    files = {"logo-r12.html": logo_page(), "verdict-fail-r11-instrument.html": fail(), "overview-r11-instrument.html": overview(),
             "verdict-pass-r12-instrument.html": pass_page(), "verdict-risk-r12-instrument.html": risk_page()}
    files["logo/r12-mark-light.svg"] = file_svg(PICK, LIGHT)
    files["logo/r12-mark-dark.svg"] = file_svg(PICK, DARK)
    files["logo/r12-mark-mono.svg"] = file_svg(PICK, ("#000000", "#000000", "#000000"))
    files["logo/r12-favicon.svg"] = favicon_file(PICK)
    for name, html in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(html)
    q = check()
    print(f"lowest probe contrast {q[0]:.2f} ({'light' if q[1] == 0 else 'dark'} on {q[2]})")
