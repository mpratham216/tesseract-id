# Round 12b (TES-19): round 5's Inside out motion, unchanged, in colour. Run: python design/_src/r12b.py
# Writes logo-r12b.html and logo/r12b-*.svg, and rebuilds the four Instrument pages through r12's shell with this mark in the header.
# The motion is not redrawn here: keyframes and SVG body are copied verbatim from logo-motion.html (round 5, chosen by the PO).
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r12  # noqa: E402
from r10 import ratio  # noqa: E402

OUT = r12.OUT
TOK, PROBE = r12.TOK, r12.PROBE
SRC = open(os.path.join(OUT, "logo-motion.html"), encoding="utf-8").read()
KF = re.search(r'<style id="kf">(.*?)</style>', SRC, re.S).group(1).replace(".mk", ".io")  # .mk is r12's class on the same pages
BODY = re.search(r'<svg class="mk mv in big"[^>]*>(.*?)</svg>', SRC, re.S).group(1)

# Colour by role. Frame, growing cell and new cell must share a colour at the loop seam (the cell ends as the frame,
# the new cell ends as the cell), so a cell can only differ from the frame if its colour hands over with the same clock.
CW = {
    "probe": {"name": "Probe solid", "css": ".io.probe{--io-k:var(--probe)}",
              "says": "The whole solid in the measuring-channel indigo; the gaps stay the page. One colour, so it reads like round 5, only cooler and more exact.",
              "k": (PROBE[0], PROBE[1]), "c": (PROBE[0], PROBE[1]), "cut": None},
    "cuts": {"name": "Probe cuts", "css": ".io.cuts{--io-k:var(--text);--io-cut:light-dark(%s,%s)}" % (PROBE[1], PROBE[0]),
             "says": "Ink solid; the joins and the gap round the cell are drawn in indigo, the light tint on light pages and the deep one on dark. The tesseract's edges are the measuring channel.",
             "k": (TOK["text"][0], TOK["text"][1]), "c": (TOK["text"][0], TOK["text"][1]), "cut": (PROBE[1], PROBE[0])},
    "handover": {"name": "Hand-over", "css": ".io.handover{--io-k:var(--text);--io-c:var(--probe)}.io.mv.handover.big .C{animation-name:bigC,hoC}.io.mv.handover.small .C{animation-name:smallC,hoC}"
                 "@keyframes hoC{0%,16.667%{fill:var(--probe);animation-timing-function:cubic-bezier(.45,0,.55,1)}100%{fill:var(--text)}}",
                 "says": "Ink frame, indigo cell: the change is indigo, today is ink. As the cell grows into the frame its colour becomes the frame's, on the motion's own clock and easing, and the new cell appears indigo.",
                 "k": (TOK["text"][0], TOK["text"][1]), "c": (PROBE[0], PROBE[1]), "cut": None},
}
PICK = "cuts"

IOCSS = (KF + ".io{--paper:var(--bar-bg,var(--surface))}.io .k{fill:var(--io-k,currentColor)}.io .C,.io .Y{fill:var(--io-c,var(--io-k,currentColor))}"
         ".io .w{fill:var(--io-cut,var(--paper))}.io .ln{stroke:var(--io-cut,var(--paper))}" + "".join(c["css"] for c in CW.values())
         + ":root[data-paused] .io.mv *{animation-play-state:paused}"
         "@media(prefers-reduced-motion:reduce){.io.mv *{animation:none!important}}:root[data-motion=reduce] .io.mv *{animation:none!important}@media print{.io.mv *{animation:none!important}}\n")
assert "smallC" in KF and "bigC" in KF, "round 5 keyframe names changed"


def mark(cw, size):
    """The animated mark: round 5's body, unchanged; at 32 px and below round 5's simpler timeline runs."""
    t = "big" if size > 32 else "small"
    return f'<svg class="io mv in {t} {cw}" viewBox="0 0 14 14" width="{size}" height="{size}" aria-hidden="true">{BODY}</svg>'


def still(k, c, cut, uid, fav=False):
    """Round 5's still frame (the rest state). Paper gaps are cut with a mask; coloured gaps are painted and clipped to the frame."""
    D = "M-1 -1L9.3 4.7L15 -1M-1 15L9.3 4.7L15 15"
    W, C = "translate(8.472,5.528) scale(3.52)", "translate(8.472,5.528) scale(2.52)"
    u = "M-1 -1H1V1H-1Z"
    if cut is None:
        inner = (f'<mask id="{uid}" maskUnits="userSpaceOnUse" x="0" y="0" width="14" height="14"><path fill="#fff" d="M0 0H14V14H0Z"/>'
                 f'<path fill="none" stroke="#000" stroke-width="1" d="{D}"/><path transform="{W}" d="{u}"/></mask>'
                 f'<path {k} mask="url(#{uid})" d="M0 0H14V14H0Z"/><path {c} transform="{C}" d="{u}"/>')
    else:
        inner = (f'<clipPath id="{uid}"><path d="M0 0H14V14H0Z"/></clipPath><g clip-path="url(#{uid})"><path {k} d="M0 0H14V14H0Z"/>'
                 f'<path fill="none" {cut.replace("fill", "stroke")} stroke-width="1" d="{D}"/><path {cut} transform="{W}" d="{u}"/><path {c} transform="{C}" d="{u}"/></g>')
    return inner, ("-1 -1 16 16" if fav else "0 0 14 14")


def still_svg(cw, theme, size, uid, fav=False):
    """Inline still: theme 0 light, 1 dark, None mono (currentColor, paper gaps)."""
    C = CW[cw]
    if theme is None:
        k = c = 'fill="currentColor"'
        cut = None
    else:
        k, c = f'fill="{C["k"][theme]}"', f'fill="{C["c"][theme]}"'
        cut = f'fill="{C["cut"][theme]}"' if C["cut"] else None
    inner, vb = still(k, c, cut, uid, fav)
    return f'<svg viewBox="{vb}" width="{size}" height="{size}" aria-hidden="true">{inner}</svg>'


def file_svg(cw, theme, fav=False):
    s = still_svg(cw, theme, 0, "m", fav).replace(' width="0" height="0" aria-hidden="true"', ' xmlns="http://www.w3.org/2000/svg"')
    return s.replace('="currentColor"', '="#000000"') + "\n"


def favicon_file(cw):
    """One file for both themes: colours switch with the browser's scheme."""
    C = CW[cw]
    inner, vb = still('class="k"', 'class="c"', 'class="x"' if C["cut"] else None, "m", True)
    inner = inner.replace('fill="none" class="x"', 'class="xl"')
    st = "".join(
        (("@media(prefers-color-scheme:dark){" if t else "") + f".k{{fill:{C['k'][t]}}}.c{{fill:{C['c'][t]}}}"
         + (f".x{{fill:{C['cut'][t]}}}.xl{{fill:none;stroke:{C['cut'][t]}}}" if C["cut"] else "") + ("}" if t else "")) for t in (0, 1))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><style>{st}</style>{inner}</svg>\n'


def check():
    """Every solid 3:1 on every Instrument background; painted gaps 3:1 against the solid they cut."""
    low = 99.0
    for C in CW.values():
        for t in (0, 1):
            for col in {C["k"][t], C["c"][t]}:
                for b in ("bg", "surface", "well"):
                    q = ratio(col, TOK[b][t])
                    assert q >= 3, f"{C['name']} {col} on {b}: {q:.2f}"
                    low = min(low, q)
            if C["cut"]:
                q = ratio(C["cut"][t], C["k"][t])
                assert q >= 3, f"{C['name']} gap against solid: {q:.2f}"
                low = min(low, q)
    r12.check()  # brand hue stays away from fail, risk and pass
    return low


# ================================================================ logo page
def panel(cw, theme, n):
    cls, lab = {0: ("light", "Light"), 1: ("dark", "Dark"), None: ("light mono", "Mono")}[theme]
    io = "" if theme is None else cw  # mono: round 5's single ink
    motion = "".join(f'<div>{mark(io, s)}<div class="cap">{s} px</div></div>' for s in (96, 48, 24))
    st = f'<div>{still_svg(cw, theme, 96, f"s{n}")}<div class="cap">still</div></div>'
    fav = "".join(f'<div>{still_svg(cw, theme, s, f"f{n}{s}", True)}<div class="cap">{s}</div></div>' for s in (64, 32, 16))
    return f'<div class="{cls} p"><h4>{lab}</h4><div class="row">{motion}</div><div class="row">{st}<div class="fv" role="group" aria-label="Favicon at 64, 32 and 16 px">{fav}</div></div></div>'


def logo_page():
    secs, n = "", 0
    for key, C in CW.items():
        pick = " <b>Pick.</b>" if key == PICK else ""
        ps = ""
        for t in (0, 1, None):
            n += 1
            ps += panel(key, t, n)
        secs += f'<section class="sec" aria-labelledby="h-{key}"><div class="p"><h2 id="h-{key}">{C["name"]}{" (pick)" if key == PICK else ""}</h2><p>{C["says"]}{pick}</p></div><div class="three">{ps}</div></section>'
    L, Dk = TOK, TOK
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Logo, round 12b - Tesseract ID</title>
<link rel="icon" href="logo/r12b-favicon.svg">
<style>
:root,.light,.dark{{--bg:light-dark({L['bg'][0]},{Dk['bg'][1]});--surface:light-dark({L['surface'][0]},{Dk['surface'][1]});--text:light-dark({L['text'][0]},{Dk['text'][1]});--muted:light-dark({L['muted'][0]},{Dk['muted'][1]});--line:light-dark({L['line'][0]},{Dk['line'][1]});--probe:light-dark({PROBE[0]},{PROBE[1]});--focus:var(--text)}}
:root{{color-scheme:light dark}}.light{{color-scheme:light}}.dark{{color-scheme:dark}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.45 "Cascadia Mono",Consolas,ui-monospace,monospace}}
main{{max-width:1440px;margin:auto}}h1,h2,h4,p{{margin:0}}h1{{font-size:28px;font-weight:600}}h2{{font-size:18px;font-weight:600}}h4{{font-size:13px;color:var(--muted);font-weight:600}}p{{max-width:100ch}}
:focus-visible{{outline:2px solid var(--focus);outline-offset:2px}}.p{{padding:16px 20px}}.sec{{border-top:2px solid var(--line)}}
.btn{{font:inherit;min-height:32px;padding:4px 12px;background:var(--surface);color:var(--text);border:1px solid var(--line);cursor:pointer}}
.three{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))}}.three>div{{background:var(--bg);color:var(--text);border-top:1px solid var(--line)}}.three>div+div{{border-left:1px solid var(--line)}}
.row{{display:flex;flex-wrap:wrap;gap:16px 24px;align-items:end;margin-top:12px}}.fv{{display:flex;gap:16px;align-items:end}}svg{{display:block;flex:none}}.io{{overflow:hidden}}.cap{{font-size:12px;color:var(--muted);margin-top:4px}}
ul{{margin:8px 0 0;padding-left:20px}}code{{font:inherit;overflow-wrap:anywhere}}
@media(max-width:1000px){{.three{{grid-template-columns:minmax(0,1fr)}}.three>div+div{{border-left:0}}.p{{padding:14px 12px}}}}
{IOCSS}</style>
<script>{r12.MJS}</script>
</head>
<body><main>
<header class="p"><h1>Logo, round 12b: Inside out, in colour</h1>
<p>The motion is round 5's Inside out, unchanged: the same keyframes and shapes, copied from <code>logo-motion.html</code>, with the same 6 s loop and the simpler timeline at 32 px and below. Only colour changes. The brand colour is the measuring-channel indigo, never a verdict colour. Each colourway is shown in light, dark and mono, with the still (used under reduced motion, in print and in the tab) and the favicon at 64, 32 and 16 px.</p>
<p style="margin-top:8px">The frame, the growing cell and the new cell must match at the loop's seam, because the cell ends as the frame. So a cell can differ from the frame only by handing its colour over on the motion's own clock (Hand-over). The round 12 marks (Offset cell, Solid faces, Two readings) are off every page; <a href="logo-r12.html">logo-r12.html</a> stays as history.</p>
<div class="row"><button class="btn" id="pz" type="button" aria-pressed="false" hidden>Pause motion</button></div></header>
{secs}
<section class="sec p"><h2>Pick: Probe cuts</h2><ul><li>It looks drawn, not filled: ink solid, indigo edges. The two colours are 3:1 or more apart in both themes, so the joins stay sharp at 16 px.</li><li>It adds no timing at all. Hand-over says more (change versus today) but adds a colour change the PO did not ask for.</li><li>Exported: <code>logo/r12b-mark-light.svg</code>, <code>-dark</code>, <code>-mono</code> and <code>logo/r12b-favicon.svg</code> (follows the browser's theme). It is in the header of the four Instrument pages.</li></ul></section>
</main></body></html>
"""


# ================================================================ Instrument pages: r12's shell, this mark in the header
_svg = r12.svg
r12.svg = lambda *a, **k: mark(PICK, 24) if k.get("cls") == "mk hd" else _svg(*a, **k)
r12.MARKCSS += IOCSS
r12.LINKS[:] = [(u if u != "logo-r12.html" else "logo-r12b.html", t if u != "logo-r12.html" else "Logo, round 12b") for u, t in r12.LINKS]
_page = r12.page


def page(*a, **k):
    return _page(*a, **k).replace("logo/r12-favicon.svg", "logo/r12b-favicon.svg")


r12.r11.page = r12.page = page

if __name__ == "__main__":
    files = {"logo-r12b.html": logo_page(), "verdict-fail-r11-instrument.html": r12.fail(), "overview-r11-instrument.html": r12.overview(),
             "verdict-pass-r12-instrument.html": r12.pass_page(), "verdict-risk-r12-instrument.html": r12.risk_page(),
             "logo/r12b-mark-light.svg": file_svg(PICK, 0), "logo/r12b-mark-dark.svg": file_svg(PICK, 1),
             "logo/r12b-mark-mono.svg": file_svg(PICK, None), "logo/r12b-favicon.svg": favicon_file(PICK)}
    for name, html in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(html)
    print(f"lowest mark contrast {check():.2f}")
