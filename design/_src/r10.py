# Round 10 (TES-19): writes the six direction files + directions-r10.html. Run: python design/_src/r10.py
# Every number below is synthetic engine output; this script only lays it out (bar sizes, needle angles).
import os
import re

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ICON = {
    "FAIL": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 1h8l5 5v8l-5 5H6l-5-5V6z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M7 7l6 6M13 7l-6 6" stroke="currentColor" stroke-width="2.2"/></svg>',
    "RISK": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.5L19 18H1z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M10 7v5M10 14v2" stroke="currentColor" stroke-width="2.2"/></svg>',
    "PASS": '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M5.5 10.5l3 3 6-7" fill="none" stroke="currentColor" stroke-width="2.2"/></svg>',
}


def v(x):
    return f'<span class="v {x}">{ICON[x]}{x}</span>'


def ev(*ids):
    return " ".join(f'<a class="ev" href="#{i}">{i}</a>' for i in ids)


def bar(parts):  # parts: [(verdict class, percent)] as drawn widths
    return '<div class="b" aria-hidden="true">' + "".join(f'<i class="{c}" style="width:{w:.2f}%"></i>' for c, w in parts) + "</div>"


def table(cap, heads, rows, cls="r", num=()):
    h = "".join(
        f'<th role="columnheader" scope="col"{" class=num" if i in num else ""}>{x or "<span class=sr>Bar</span>"}</th>'
        for i, x in enumerate(heads)
    )
    body = ""
    for r in rows:
        tr_attr = ""
        if isinstance(r, tuple):
            tr_attr, r = r
        cells = f'<th role="rowheader" scope="row">{r[0]}</th>'
        for i, c in enumerate(r[1:], 1):
            lab = heads[i] or "Bar"
            cells += f'<td role="cell" data-l="{lab}"{" class=num" if i in num else ""}>{c}</td>'
        body += f'<tr role="row"{tr_attr}>{cells}</tr>\n'
    return f'<table role="table" class="{cls}"><caption class="sr">{cap}</caption><thead role="rowgroup"><tr role="row">{h}</tr></thead><tbody role="rowgroup">{body}</tbody></table>'


def register(items):
    li = "".join(f'<li id="{i}" tabindex="-1"><b class="mono">{i}</b> {t}<br><span class="muted">{d}</span></li>\n' for i, t, d in items)
    return f'<details class="card reg" id="reg"><summary>Evidence register <span class="muted">{len(items)} records, folded. Select an id to open its record; Escape returns</span></summary><ul>{li}</ul></details>'


# ---------------------------------------------------------------- directions
# tokens: name -> (light, dark). Text pairs are checked in check() below.
DIRS = {
    "print": {
        "name": "Tactile print",
        "pitch": "Two inks on grainy paper, sharp corners, hard offset shadows: a run sheet you can hold",
        "tok": {
            "bg": ("#f2eee3", "#141519"), "surface": ("#f8f5ec", "#1c1d22"), "text": ("#1b2340", "#ece5d3"),
            "muted": ("#474c5c", "#b3ad9e"), "line": ("#1b2340", "#ece5d3"), "soft": ("#b9b4a6", "#4a4a50"),
            "ink2": ("#0a6266", "#4fc3c6"), "fail": ("#b0121b", "#ff8b84"), "risk": ("#874800", "#f0b65a"),
            "pass": ("#1b6a37", "#7dd39a"), "onv": ("#f8f5ec", "#141519"), "track": ("#e3ddcd", "#2a2b31"),
            "focus": ("#0a6266", "#4fc3c6"),
        },
        "fonts": {"head": '"Bahnschrift","DIN Alternate","Segoe UI",system-ui,sans-serif', "sans": '"Segoe UI",system-ui,sans-serif', "num": '"Bahnschrift","DIN Alternate","Segoe UI",system-ui,sans-serif'},
        "scale": (12, 14, 16, 20, 32, 48), "grain": 0.09,
    },
    "editorial": {
        "name": "Warm editorial notebook",
        "pitch": "Black ink on warm white, a serif for figures, a margin line, and three pen marks where it matters",
        "tok": {
            "bg": ("#fbf8f1", "#1b1a17"), "surface": ("#fffdf8", "#22211d"), "text": ("#1c1b19", "#ede8de"),
            "muted": ("#57524a", "#b3ab9c"), "line": ("#1c1b19", "#ede8de"), "soft": ("#ddd5c6", "#3d3a33"),
            "rule": ("#ebe4d6", "#2a2824"), "margin": ("#e3a5a0", "#7a4646"), "pen": ("#1e3a8a", "#a9c1ff"),
            "fail": ("#a1131b", "#ff908a"), "risk": ("#874800", "#efb963"), "pass": ("#1e6b3a", "#85d4a1"),
            "onv": ("#fffdf8", "#1b1a17"), "track": ("#eee8dc", "#2e2c27"), "focus": ("#1e3a8a", "#a9c1ff"),
        },
        "fonts": {"head": '"Iowan Old Style","Palatino Linotype",Georgia,serif', "sans": 'system-ui,"Segoe UI",sans-serif', "num": '"Iowan Old Style","Palatino Linotype",Georgia,serif', "ink": '"Ink Free","Segoe Print","Bradley Hand",cursive'},
        "scale": (13, 15, 17, 22, 32, 56),
    },
    "instrument": {
        "name": "Instrument panel",
        "pitch": "Bone and grey bezels, monospace readouts, one signal colour: the verdict lamp lights once and stays",
        "tok": {
            "bg": ("#d8d4c8", "#161819"), "surface": ("#efebe1", "#202326"), "text": ("#1b1d1f", "#e7e2d4"),
            "muted": ("#43474a", "#aaa598"), "line": ("#6f6b62", "#6a6d70"), "soft": ("#bdb8ab", "#34383b"),
            "well": ("#e3dfd3", "#191b1d"), "off": ("#cfcabd", "#2a2d30"),
            "fail": ("#9c2f08", "#ff7b47"), "risk": ("#6c4d00", "#e6c063"), "pass": ("#2b623a", "#8ad09b"),
            "onv": ("#f6f3ea", "#161819"), "track": ("#d6d1c4", "#2c2f32"), "focus": ("#1b1d1f", "#e7e2d4"),
        },
        "fonts": {"head": '"Cascadia Mono",Consolas,ui-monospace,monospace', "sans": '"Cascadia Mono",Consolas,ui-monospace,monospace', "num": '"Cascadia Mono",Consolas,ui-monospace,monospace'},
        "scale": (12, 13, 14, 18, 28, 40),
    },
}

BASE = """*{box-sizing:border-box}
:root{color-scheme:light dark}:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
html{background:var(--bg)}
body{margin:0;color:var(--text);font:var(--f1)/1.5 var(--sans);font-variant-numeric:tabular-nums lining-nums}
a{color:inherit;text-underline-offset:3px}
:focus-visible{outline:2px solid var(--focus);outline-offset:2px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.mono{font-family:"Cascadia Mono",Consolas,ui-monospace,monospace}
.muted{color:var(--muted)}
.skip{position:absolute;left:8px;top:-64px;z-index:9;background:var(--surface);padding:8px 12px}.skip:focus{top:8px}
.bar{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;padding:12px 32px;background:var(--bar-bg,var(--surface));border-bottom:1px solid var(--line)}
.bar .home{font-weight:700;text-decoration:none;min-height:24px;display:inline-flex;align-items:center}
.bar h1{margin:0;font:600 var(--f3)/1.2 var(--head);min-width:0}
.bar .meta{margin:0;color:var(--muted);font-size:var(--f0);flex:1 1 160px;min-width:0}
.btn{min-height:32px;padding:4px 12px;font:inherit;font-size:var(--f1);border:1px solid var(--line);background:var(--surface);color:var(--text);cursor:pointer;display:inline-flex;align-items:center;gap:8px;text-decoration:none;border-radius:var(--rad,0)}
.btn.main{background:var(--text);color:var(--surface);border-color:var(--text);font-weight:600}
kbd{font:var(--f0)/1.4 "Cascadia Mono",Consolas,monospace;border:1px solid currentColor;padding:0 4px;border-radius:var(--rad,0)}
#said{font-size:var(--f0);color:var(--muted)}#said:empty{display:none}
main{max-width:1312px;margin:0 auto;padding:24px 32px 64px;display:grid;grid-template-columns:minmax(0,1fr);gap:24px}
h2{font:600 var(--f3)/1.25 var(--head);margin:0 0 4px}
h3{font:600 var(--f2)/1.3 var(--head);margin:0 0 4px}
.src{margin:0 0 12px;color:var(--muted);font-size:var(--f0)}
.note{margin:12px 0 0;color:var(--muted);font-size:var(--f0)}
.ev{font:var(--f0)/1 "Cascadia Mono",Consolas,monospace;display:inline-flex;align-items:center;min-height:24px;padding:0 4px;vertical-align:baseline;white-space:nowrap}
.v{display:inline-flex;align-items:center;gap:4px;font-weight:700;white-space:nowrap}.v svg{width:1em;height:1em;flex:none}
.v.FAIL{color:var(--fail)}.v.RISK{color:var(--risk)}.v.PASS{color:var(--pass)}
.card{background:var(--surface);padding:24px}
table{width:100%;border-collapse:collapse;font-size:var(--f1)}
th,td{text-align:left;vertical-align:top;padding:8px 12px 8px 0;border-bottom:1px solid var(--soft)}
thead th{font-size:var(--f0);color:var(--muted);font-weight:600;border-bottom:1px solid var(--line);vertical-align:bottom}
tbody th{font-weight:600}tbody th a{display:inline-block;padding:4px 0}
.num{text-align:right}
.b{height:12px;display:flex;background:var(--track);min-width:64px}.b i{display:block;height:100%}
.FAIL>.b i,.b .FAIL{background:var(--fail)}.b .RISK{background:var(--risk)}.b .PASS{background:var(--pass)}.b .o{background:var(--muted)}
details>summary{cursor:pointer;min-height:32px;display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;font:600 var(--f2)/1.3 var(--head)}
details>summary span{font:var(--f0)/1.4 var(--sans)}
details[open]>summary{margin-bottom:12px}
.reg ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:8px 24px}
.nw{white-space:nowrap}.counts li>.ev{justify-self:start}
.reg li{padding:8px;font-size:var(--f1)}.reg li.on{outline:2px solid var(--focus)}
.cols{display:grid;gap:24px;grid-template-columns:minmax(0,2fr) minmax(0,1fr)}
.cols.c32{grid-template-columns:minmax(0,3fr) minmax(0,2fr)}
.wk{display:flex;align-items:flex-end;gap:12px;border-bottom:1px solid var(--line);padding-top:16px}
.wk>div{flex:1;display:flex;flex-direction:column-reverse;align-items:stretch}
.wk b{order:9;text-align:center;font:600 var(--f1)/1.6 var(--num)}
.wk i{display:flex;align-items:center;justify-content:center;font:var(--f0)/1 var(--num);font-style:normal;color:var(--onv)}
.wk .FAIL{background:var(--fail)}.wk .RISK{background:var(--risk)}.wk .PASS{background:var(--pass)}
.wk .part i{opacity:1;outline:2px dashed var(--line);outline-offset:-2px}
.wx{display:flex;gap:12px;font-size:var(--f0);color:var(--muted)}.wx span{flex:1;text-align:center}
.key{display:flex;flex-wrap:wrap;gap:4px 16px;list-style:none;margin:0 0 8px;padding:0;font-size:var(--f0)}
dialog{border:1px solid var(--line);background:var(--surface);color:var(--text);padding:16px;width:min(480px,92vw);border-radius:var(--rad,0)}
dialog::backdrop{background:rgb(0 0 0/.4)}
dialog input{width:100%;min-height:32px;font:inherit;padding:4px 8px;margin:4px 0 12px;background:var(--bg);color:var(--text);border:1px solid var(--line);border-radius:var(--rad,0)}
dialog ul{list-style:none;margin:0 0 12px;padding:0}dialog li a{display:flex;min-height:32px;align-items:center;padding:0 8px}
.cells{display:grid;grid-template-columns:repeat(auto-fit,minmax(144px,1fr));gap:0;margin:16px 0 0}
.cells>div{padding:8px 16px 8px 0}
.cells dt{font-size:var(--f0);color:var(--muted)}
.cells dd{margin:0}.cells .n{display:block;font:600 var(--f4)/1.1 var(--num)}.cells .d{font-size:var(--f0);color:var(--muted)}
.diff{font-size:var(--f0);font-weight:700;color:var(--fail)}
.tag{font-size:var(--f0);font-weight:700;padding:0 4px;border:1px solid currentColor;margin-right:4px;white-space:nowrap}
.trace td.hot{box-shadow:inset 0 3px 0 var(--fail)}.trace .s{display:block;font-weight:700}.trace td.hot .s{color:var(--fail)}
.steps{margin:0;padding-left:24px}.steps li{padding:4px 0}
@media(max-width:960px){.cols,.cols.c32{grid-template-columns:minmax(0,1fr)}}
@media(max-width:640px){.bar{padding:8px 16px;gap:8px}.bar h1{flex-basis:100%}.bar .meta{flex-basis:100%}main{padding:16px 16px 48px;gap:16px}.card{padding:16px}
 table.r thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
 table.r tr{display:block;border-bottom:1px solid var(--line);padding:8px 0}
 table.r th,table.r td{display:block;border:0;padding:4px 0}
 table.r td[data-l]::before{content:attr(data-l);display:block;font-size:var(--f0);color:var(--muted)}
 table.r td[data-l=Bar]::before{content:none}
 table.r .num{text-align:left}
 .wk{gap:4px}.wx{gap:4px}.wx span:nth-child(even){visibility:hidden}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important}}
:root[data-motion=reduce] *,:root[data-motion=reduce] *::before{animation:none!important}
@media print{.bar{position:static}.btn,#kb{display:none}}
"""

DIRCSS = {
    "print": """
/* grain: felt more than seen; behind every surface, so text never sits on it */
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:var(--grain);background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
:root[data-theme=dark] body::before{filter:invert(1)}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]) body::before{filter:invert(1)}}
body{background:transparent}
.bar{--bar-bg:var(--bg);border-bottom:2px solid var(--line)}
.bar .home{font-family:var(--head)}
.card,.reg{border:1px solid var(--line);box-shadow:3px 3px 0 var(--line)}
.btn{box-shadow:2px 2px 0 var(--line)}.btn:active{box-shadow:none;transform:translate(2px,2px)}
.btn.main{background:var(--ink2);border-color:var(--line);color:var(--onv)}
h2{font-weight:700}
.ev{border:1px solid var(--soft);color:var(--text)}
.b{height:12px}.b .RISK,.wk .RISK{background:repeating-linear-gradient(135deg,var(--risk) 0 4px,var(--track) 4px 6px)}
.wk .RISK{color:transparent}
/* overview tickets */
.counts{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:2fr 1fr 1fr;gap:16px}
.counts li{background:var(--surface);border:1px solid var(--line);box-shadow:3px 3px 0 var(--line);padding:16px;display:grid;gap:4px;border-top:8px solid var(--c)}
.counts .FAIL{--c:var(--fail)}.counts .RISK{--c:var(--risk)}.counts .PASS{--c:var(--pass)}
.counts a:not(.ev){text-decoration:none;display:grid;gap:4px}.counts a:hover .n{text-decoration:underline}
.counts .n{font:600 var(--f5)/1 var(--num)}
.counts .d{font-weight:600}.counts .w{color:var(--muted);font-size:var(--f0)}
/* the stamp: the one living element, pressed once */
.vword{display:flex;align-items:center;justify-content:center}
.stamp{display:inline-flex;align-items:center;gap:12px;border:4px solid var(--fail);color:var(--fail);padding:12px 24px;font:700 var(--f5)/1 var(--head);transform:rotate(-2deg);text-shadow:3px 2px 0 var(--ink2);box-shadow:3px 3px 0 var(--line);background:var(--surface);animation:press .5s cubic-bezier(.2,.8,.3,1) .2s backwards}
.stamp svg{width:40px;height:40px}
@keyframes press{from{opacity:0;transform:rotate(-2deg) translate(-8px,-8px);box-shadow:12px 12px 0 var(--line)}}
.verdict{display:grid;grid-template-columns:auto minmax(0,1fr);gap:32px;align-items:center;border-width:2px}
.lead{font:600 var(--f3)/1.35 var(--head);margin:0}
.cells>div{border-left:1px solid var(--soft);padding-left:12px}
.trace td.hot{background:var(--track)}
@media(max-width:640px){.counts{grid-template-columns:1fr 1fr}.counts .FAIL{grid-column:1/-1}.verdict{grid-template-columns:minmax(0,1fr);gap:16px}.stamp{font-size:var(--f4)}}
""",
    "editorial": """
html{background:var(--bg) repeating-linear-gradient(to bottom,transparent 0 31px,var(--rule) 31px 32px)}
.bar{--bar-bg:var(--bg);border-bottom:1px solid var(--line)}
.bar .home{font-family:var(--head);font-style:italic;font-weight:600}
main{position:relative;padding-left:64px}
main::before{content:"";position:absolute;left:40px;top:0;bottom:0;border-left:1px solid var(--margin)}
.card,.reg{background:var(--surface);border-top:1px solid var(--line)}
h2{font-weight:600;font-size:var(--f4)}
.ev{color:var(--muted)}.ev:hover{color:var(--text)}
.ink{font-family:var(--ink);color:var(--pen);font-size:var(--f3);line-height:1.3}
.ink .ev{color:var(--pen)}
/* overview figures */
.counts{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:auto auto auto minmax(160px,1fr);gap:16px 48px;align-items:end}
.counts li{display:grid;gap:4px}
.counts a:not(.ev){text-decoration:none;display:grid;gap:4px}.counts a:hover .w{text-decoration:underline}
.counts .n{font:400 var(--f5)/1 var(--num);position:relative;justify-self:start}
.counts .d{font-size:var(--f0)}.counts .w{color:var(--muted);font-size:var(--f0)}
.circ{position:absolute;left:-20px;top:-4px;width:calc(100% + 40px);height:calc(100% + 12px);overflow:visible;pointer-events:none}
.circ path,.uline path{fill:none;stroke:var(--pen);stroke-width:2.5;stroke-linecap:round;stroke-dasharray:400;animation:draw .9s ease-out .3s backwards}
@keyframes draw{from{stroke-dashoffset:400}}
.mnote{align-self:center;transform:rotate(-2deg);max-width:240px;margin:0}
.u{position:relative;white-space:nowrap}.uline{position:absolute;left:-2px;right:-2px;bottom:-4px;width:calc(100% + 4px);height:8px;overflow:visible}
/* verdict */
.verdict{display:grid;grid-template-columns:auto minmax(0,1fr) 220px;gap:32px;align-items:start;border-top:3px double var(--line);padding-top:24px}
.vword{display:flex;align-items:center;gap:12px;font:600 var(--f5)/1 var(--head);color:var(--fail)}.vword svg{width:48px;height:48px}
.lead{font:400 var(--f3)/1.4 var(--head);margin:0}
.cells .n{font-weight:400}
.trace td.hot{box-shadow:inset 0 2px 0 var(--fail)}
@media(max-width:960px){.verdict{grid-template-columns:auto minmax(0,1fr)}.verdict .mnote{grid-column:1/-1}}
@media(max-width:640px){main{padding-left:32px}main::before{left:16px}.counts{grid-template-columns:1fr 1fr;gap:16px 24px}.counts .FAIL{grid-column:1/-1}.counts .mnote{grid-column:1/-1}.verdict{grid-template-columns:minmax(0,1fr);gap:16px}.vword{font-size:var(--f4)}}
""",
    "instrument": """
.bar{--bar-bg:var(--bg);border-bottom:1px solid var(--line)}
/* one panel style: a face inside a bezel */
.card,.reg{background:var(--surface);border:1px solid var(--line);box-shadow:inset 0 0 0 4px var(--bg),inset 0 0 0 5px var(--line)}
.card{padding:24px}
h2{font-size:var(--f2);font-weight:700;display:flex;gap:12px;align-items:center}h2::after{content:"";flex:1;border-top:1px solid var(--line)}
.btn{background:var(--well)}
.btn.main{background:var(--text);color:var(--surface)}
.ev{border:1px solid var(--line);background:var(--well)}
.cells>div{background:var(--well);border:1px solid var(--soft);padding:8px 12px;margin:0 8px 8px 0}
.cells .n{font-weight:700}
/* annunciator */
.ann{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border:1px solid var(--line);list-style:none;margin:0;padding:0}
.ann li{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:4px 8px;padding:12px 8px;background:var(--off);color:var(--muted);font-weight:700;font-size:var(--f2)}
.ann li+li{border-left:1px solid var(--line)}
.ann li.on{animation:lamp .2s steps(1) 1.1s backwards}
.ann li.on.FAIL{background:var(--fail);color:var(--onv)}.ann li.on.RISK{background:var(--risk);color:var(--onv)}.ann li.on.PASS{background:var(--pass);color:var(--onv)}
.ann li .v{color:inherit}.ann svg{width:1em;height:1em;flex:none}.ann .st{font-size:var(--f0);font-weight:400}
@keyframes lamp{from{background:var(--off);color:var(--muted)}}
.ann.big li.on{font-size:var(--f5)}.ann.big li.on svg{width:36px;height:36px}
/* overview counters */
.counts{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr) minmax(0,1fr) 240px;gap:16px}
.counts li{border:1px solid var(--line);background:var(--well);padding:12px;display:grid;gap:4px;align-content:start}
.counts a:not(.ev){text-decoration:none;display:grid;gap:4px}.counts a:hover .w{text-decoration:underline}
.counts .lampbar{height:8px;background:var(--c)}.counts .FAIL{--c:var(--fail)}.counts .RISK{--c:var(--risk)}.counts .PASS{--c:var(--pass)}
.counts .n{font:700 var(--f5)/1 var(--num)}
.counts .d{font-weight:700}.counts .w{color:var(--muted);font-size:var(--f0)}
/* gauge: the needle settles once, then stays */
.gauge{display:grid;gap:4px;justify-items:center;text-align:center}
.gauge svg{width:100%;max-width:240px;height:auto;overflow:visible}
.gauge .arc{fill:none;stroke:var(--line);stroke-width:1.5}.gauge .tk{stroke:var(--text);stroke-width:1.5}.gauge .tk.m{stroke-width:1}
.gauge .zone{fill:none;stroke:var(--fail);stroke-width:4}
.gauge text{fill:var(--muted);font:12px "Cascadia Mono",Consolas,monospace}
.gauge .nd{stroke:var(--text);stroke-width:3;stroke-linecap:round;transform-origin:120px 120px;transform:rotate(var(--a));animation:needle 1.1s cubic-bezier(.3,1.35,.5,1) .1s backwards}
.gauge .hub{fill:var(--text)}
@keyframes needle{from{transform:rotate(-90deg)}}
.gauge .rd{font:700 var(--f4)/1 var(--num)}.gauge p{margin:0;font-size:var(--f0);color:var(--muted)}
.verdict{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:24px;align-items:start}
.lead{font:700 var(--f3)/1.35 var(--head);margin:16px 0 0}
.trace td.hot{background:var(--well);box-shadow:inset 0 4px 0 var(--fail)}
@media(max-width:1100px){.counts{grid-template-columns:minmax(0,2fr) minmax(0,1fr) minmax(0,1fr)}.counts .dial{grid-column:1/-1}}
@media(max-width:640px){.counts{grid-template-columns:1fr 1fr}.counts .FAIL{grid-column:1/-1}.verdict{grid-template-columns:minmax(0,1fr)}.ann.big li.on{font-size:var(--f3)}.ann.big li.on svg{width:24px;height:24px}.ann li{font-size:var(--f1);padding:8px 4px}}
""",
}

JS = """(function(){var r=document.documentElement,q=new URLSearchParams(location.search),K='tes-r10-theme',t=q.get('theme');
try{t=t||localStorage.getItem(K)}catch(e){}if(t)r.dataset.theme=t;if(q.get('motion')==='reduce')r.dataset.motion='reduce';
addEventListener('DOMContentLoaded',function(){var $=function(i){return document.getElementById(i)},tb=$('thm'),back=null;
function dark(){return r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches}
function lab(){tb.textContent=dark()?'Light theme':'Dark theme'}lab();
tb.onclick=function(){r.dataset.theme=dark()?'light':'dark';try{localStorage.setItem(K,r.dataset.theme)}catch(e){}lab()};
document.addEventListener('click',function(e){var a=e.target.closest('a.ev');if(!a)return;var li=$(a.hash.slice(1));if(!li)return;e.preventDefault();
li.closest('details').open=true;[].forEach.call(document.querySelectorAll('.reg li.on'),function(x){x.classList.remove('on')});li.classList.add('on');back=a;li.focus()});
var dlg=$('kd'),inp=dlg.querySelector('input');function filt(){var s=inp.value.toLowerCase();[].forEach.call(dlg.querySelectorAll('li'),function(li){li.hidden=s&&li.textContent.toLowerCase().indexOf(s)<0})}
function openK(){inp.value='';filt();dlg.showModal();inp.focus()}$('kb').onclick=openK;inp.oninput=filt;
document.addEventListener('keydown',function(e){if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();openK()}
else if(e.key==='Escape'&&back&&document.activeElement.closest&&document.activeElement.closest('.reg')){back.focus();back=null}});
var c=$('copy');if(c)c.onclick=function(){var s=$('said');navigator.clipboard.writeText($('tk').value).then(function(){s.textContent='Copied for the ticket'},function(){s.textContent='Copy failed: the text is under Ticket text'})};
});})();"""


def css(d):
    D = DIRS[d]
    s = D["scale"]
    tok = ";".join(f"--{k}:light-dark({a},{b})" for k, (a, b) in D["tok"].items())
    f = ";".join(f"--{k}:{x}" for k, x in D["fonts"].items())
    sc = ";".join(f"--f{i}:{x}px" for i, x in enumerate(s))
    extra = f";--grain:{D['grain']}" if "grain" in D else ""
    return f":root{{{tok};{f};{sc}{extra}}}\n" + BASE + DIRCSS[d]


def page(d, title, h1, meta, action, body, extra_head=""):
    D = DIRS[d]
    body = nw(body)
    k = "".join(
        f'<li><a href="{u}">{t}</a></li>'
        for u, t in [
            (f"overview-{d}.html", "Overview"), (f"verdict-fail-{d}.html", "CHG-2041, FAIL verdict"),
            ("change-list-v3.html", "Changes (v3)"), ("directions-r10.html", "Round 10 directions"),
            ("#reg", "Evidence register"),
        ]
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} - Tesseract ID ({D['name']})</title>
<link rel="icon" href="logo/moved-cell-favicon.svg">
<style>
{css(d)}</style>
<script>{JS}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="bar"><a class="home" href="directions-r10.html">Tesseract ID</a><h1>{h1}</h1><p class="meta">{meta}</p>{action}<button class="btn" id="kb" type="button" aria-keyshortcuts="Meta+K Control+K">Go to <kbd>⌘K</kbd></button><button class="btn" id="thm" type="button">Dark theme</button></header>
<dialog id="kd" aria-label="Go to"><form method="dialog"><label for="kq">Go to</label><input id="kq" type="search" autocomplete="off"><ul>{k}</ul><button class="btn" type="submit">Close</button></form></dialog>
<main id="main" tabindex="-1">
{body}
</main>
{extra_head}
</body>
</html>
"""


def nw(html):
    out = re.split(r"(<textarea.*?</textarea>|<[^>]*>)", html, flags=re.S)
    return "".join(x if x.startswith("<") else re.sub(r"\b((?:INV|CHG|CA)-\d+)", r'<span class="nw">\1</span>', x) for x in out)


# ---------------------------------------------------------------- overview
def gauge(a_deg, lo, hi, ticks, zone=None):
    # a_deg: needle angle drawn from the engine value; -90 = left end, 90 = right end
    import math
    t = ""
    for i in range(ticks + 1):
        ang = math.radians(-180 + 180 * i / ticks)
        major = i % (ticks // 2 if ticks % 2 == 0 else ticks) == 0
        r1 = 88 if major else 94
        x1, y1 = 120 + r1 * math.cos(ang), 120 + r1 * math.sin(ang)
        x2, y2 = 120 + 100 * math.cos(ang), 120 + 100 * math.sin(ang)
        t += f'<line class="tk{"" if major else " m"}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>'
    z = ""
    if zone:
        a0, a1 = (math.radians(-180 + 180 * f) for f in zone)
        z = f'<path class="zone" d="M{120 + 106 * math.cos(a0):.1f} {120 + 106 * math.sin(a0):.1f}A106 106 0 0 1 {120 + 106 * math.cos(a1):.1f} {120 + 106 * math.sin(a1):.1f}"/>'
    return (
        f'<svg viewBox="0 0 240 140" aria-hidden="true"><path class="arc" d="M20 120A100 100 0 0 1 220 120"/>{z}{t}'
        f'<text x="20" y="138" text-anchor="middle">{lo}</text><text x="220" y="138" text-anchor="middle">{hi}</text>'
        f'<line class="nd" style="--a:{a_deg:.1f}deg" x1="120" y1="120" x2="120" y2="32"/><circle class="hub" cx="120" cy="120" r="6"/></svg>'
    )


QUEUE = [
    ("FAIL", '<a href="verdict-fail-{d}.html">Skip PingID on the corporate network</a>', "CHG-2041, PingOne", "1,240 users", "Password alone opens cloud apps. Breaks INV-014", "", "VR-2041"),
    ("FAIL", "Exclude service desk from CA-07", "CHG-2036, Entra ID", "58 users", "Service desk reaches the Admin portal with one factor. Breaks INV-014", "", "VR-2036"),
    ("RISK", "Raise minimum OS to 14.2", "CHG-2040, Intune", "About 412 devices; 37 users could lose Salesforce", "Their only path to Salesforce is device-based access", "Device state is a prediction: check-ins can be days old", "VR-2040"),
    ("RISK", "Add cost-centre rule to finance role", "CHG-2038, Saviynt", "64 users could gain Finance reporting", "A wider group membership is possible", "Saviynt SQL rule is approximated", "VR-2038"),
    ("RISK", "New step-up flow for contractors", "CHG-2033, PingOne", "121 contractors", "Step-up might be missed on one branch", "DaVinci custom node is approximated", "VR-2033"),
]
WEEKS = [("5 Oct", 3, 4, 9), ("12 Oct", 2, 3, 11), ("19 Oct", 4, 5, 8), ("26 Oct", 1, 4, 12), ("2 Nov", 3, 2, 10), ("9 Nov", 2, 4, 13), ("16 Nov", 3, 3, 9), ("23 Nov", 2, 3, 4)]
WEEK_TOTALS = [16, 16, 17, 17, 15, 19, 15, 9]  # engine totals, QR-0093
OV_REG = [
    ("QR-0090", "Waiting queue, previous run", "09:00 IST: 1 FAIL, 3 RISK, 6 PASS. The engine reports the difference to QR-0091"),
    ("QR-0091", "Waiting queue", "9 changes with no decision; 24 Nov 2026, 09:15 IST"),
    ("QR-0092", "Waiting by age", "Same 9 changes, by time since verdict; oldest 15 h 55 min; 09:15 IST"),
    ("QR-0093", "Verdicts per week", "124 verdict records, 5 Oct to 24 Nov 2026; 09:15 IST"),
    ("QR-0094", "FAIL by first broken rule", "20 verdict records, with change ids; 09:15 IST"),
    ("QR-0095", "RISK by deciding gap", "28 verdict records; 09:15 IST"),
    ("CV-0014", "Model coverage, PingOne", "Coverage record; 24 Nov 2026, 06:00 IST"),
    ("CV-0015", "Model coverage, Entra ID", "Coverage record; 24 Nov 2026, 06:00 IST"),
    ("CV-0016", "Model coverage, Saviynt", "Coverage record; 24 Nov 2026, 06:00 IST"),
    ("CV-0017", "Model coverage, Intune", "Coverage record; 24 Nov 2026, 06:00 IST"),
    ("CV-0018", "Model coverage, CyberArk", "Coverage record; 24 Nov 2026, 06:00 IST"),
    ("CV-0019", "Model coverage, cloud", "Coverage record; 24 Nov 2026, 06:00 IST"),
    ("VR-2041", "Verdict record", "FAIL for CHG-2041; today 09:14 IST"),
    ("VR-2036", "Verdict record", "FAIL for CHG-2036; today 08:31 IST"),
    ("VR-2040", "Verdict record", "RISK for CHG-2040; today 09:02 IST"),
    ("VR-2038", "Verdict record", "RISK for CHG-2038; today 08:47 IST"),
    ("VR-2033", "Verdict record", "RISK for CHG-2033; yesterday 17:20 IST"),
]

CIRCLE = '<svg class="circ" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="M58 6C26 2 4 22 6 52c2 30 30 44 56 40 26-4 36-26 32-48C90 18 70 4 44 8"/></svg>'
ULINE = '<svg class="uline" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><path d="M2 6C30 2 60 9 98 4"/></svg>'


def overview(d):
    counts = [("FAIL", 2, "+1 vs last run", "waiting", f"verdict-fail-{d}.html"),
              ("RISK", 3, "No change vs last run", "waiting, each with a part not modelled exactly", "change-list-v3.html?v=RISK"),
              ("PASS", 4, "&minus;2 vs last run", "waiting", "change-list-v3.html?v=PASS")]
    li = ""
    for x, n, dl, w, href in counts:
        nn = f'<span class="n">{n}{CIRCLE if (d == "editorial" and x == "FAIL") else ""}</span>'
        lb = '<span class="lampbar" aria-hidden="true"></span>' if d == "instrument" else ""
        li += f'<li class="{x}">{lb}<a href="{href}">{v(x)}{nn}<span class="d">{dl}</span><span class="w">{w}</span></a>{ev("QR-0091")}</li>'
    if d == "instrument":
        li += f'<li class="dial"><div class="gauge">{gauge(-90 + 180 * 15.92 / 24, "0 h", "24 h", 8, (2 / 3, 1))}<span class="rd">15 h 55 min</span><p>Oldest change waiting, CHG-2033 {ev("QR-0092")}</p></div></li>'
    if d == "editorial":
        li += f'<li class="mnote ink">both FAILs break INV-014 {ev("QR-0094")}</li>'
    ro = f'<section class="card readout" aria-labelledby="ro"><h2 id="ro">Waiting for a decision</h2><p class="src">Run QR-0091 at 09:15 IST, compared by the engine with run QR-0090 at 09:00 IST {ev("QR-0090")}</p><ul class="counts">{li}</ul></section>'

    rows = []
    for x, t, sub, who, why, nx, rec in QUEUE:
        t = t.replace("{d}", d)
        why_c = why + (f'<br><b>Not exact:</b> {nx}' if nx else "")
        rows.append((f' data-v="{x}"', [f"{t}<br><span class=muted>{sub}</span>", v(x), who, why_c, ev(rec)]))
    q = f'<section class="card" aria-labelledby="qh"><h2 id="qh">Open these first</h2><p class="src">FAIL, then RISK, newest first. Run {ev("QR-0091")}</p>{table("FAIL and RISK changes waiting", ["Change", "Verdict", "Who is affected", "Why", "Record"], rows)}</section>'

    age = [("Under 1 hour", 2, 2, 2, 6), ("1 to 8 hours", 0, 0, 1, 1), ("8 to 24 hours", 0, 1, 1, 2), ("Over 24 hours", 0, 0, 0, 0)]
    ar = [[a, bar([("FAIL", f / 6 * 100), ("RISK", r_ / 6 * 100), ("PASS", p / 6 * 100)]), f, r_, p, n] for a, f, r_, p, n in age]
    ag = f'<section class="card" aria-labelledby="ah"><h2 id="ah">Waiting, by age</h2><p class="src">Time since the verdict. As of 09:15 IST {ev("QR-0092")}</p>{table("Changes waiting, by age and verdict", ["Waiting for", "", "FAIL", "RISK", "PASS", "All"], ar, num=(2, 3, 4, 5))}<p class="note">None has waited over 24 hours</p></section>'

    U = 9  # px per verdict, drawing only
    bars = ""
    for (wk, f, r_, p), tot in zip(WEEKS, WEEK_TOTALS):
        seg = "".join(f'<i class="{c}" style="height:{n * U}px">{n if n >= 2 else ""}</i>' for c, n in (("FAIL", f), ("RISK", r_), ("PASS", p)))
        bars += f'<div{" class=part" if wk == "23 Nov" else ""}><b>{tot}</b>{seg}</div>'
    wt = table("Verdicts per week", ["Week from", "FAIL", "RISK", "PASS", "All"], [[w + (" (not complete)" if w == "23 Nov" else ""), f, r_, p, t] for (w, f, r_, p), t in zip(WEEKS, WEEK_TOTALS)], num=(1, 2, 3, 4))
    wkhtml = f'''<section class="card" aria-labelledby="wh"><h2 id="wh">Verdicts per week</h2><p class="src">5 Oct to 24 Nov 2026. FAIL at the bottom. The week of 23 Nov is not complete (dashed) {ev("QR-0093")}</p>
<ul class="key"><li>{v("FAIL")} 20</li><li>{v("RISK")} 28</li><li>{v("PASS")} 76</li><li>124 in all</li><li>This week so far: 9, vs 15 last week</li></ul>
<div class="wk" aria-hidden="true">{bars}</div><div class="wx" aria-hidden="true">{"".join(f"<span>{w[0]}</span>" for w in WEEKS)}</div>
<details><summary>Show this chart as a table</summary>{wt}</details></section>'''

    rules = [("INV-014", "Every cloud app needs a second factor", 8, "CHG-2041, CHG-2036, CHG-2021, CHG-2010, CHG-1994, CHG-1983, CHG-1977, CHG-1959"),
             ("INV-006", "Break-glass accounts are never blocked", 5, "CHG-2027, CHG-2004, CHG-1988, CHG-1969, CHG-1951"),
             ("INV-021", "Only approved groups reach production", 4, "CHG-2018, CHG-1999, CHG-1980, CHG-1962"),
             ("INV-009", "Leavers lose access the same day", 2, "CHG-2008, CHG-1973"),
             ("INV-030", "No one both requests and approves payments", 1, "CHG-1966")]
    rr = [[f"{a}<br><span class=muted>{b}</span>", bar([("FAIL", n / 8 * 100)]), n, f'<span class="muted">{c}</span>'] for a, b, n, c in rules]
    gaps = [("Device state is a prediction", "Intune", 12), ("DaVinci custom node", "PingOne", 9), ("SQL rule", "Saviynt", 5), ("VPN address data not connected", "PingOne", 2)]
    gr = [[f"{a}<br><span class=muted>{b}</span>", bar([("RISK", n / 12 * 100)]), n] for a, b, n in gaps]
    causes = f'''<div class="cols c32"><section class="card" aria-labelledby="rh"><h2 id="rh">Rules the failures broke</h2><p class="src">20 FAIL verdicts, first broken rule of each, 5 Oct to 24 Nov {ev("QR-0094")}</p>{table("FAIL verdicts by broken rule", ["Broken rule", "", "FAIL", "Changes"], rr, num=(2,))}</section>
<section class="card" aria-labelledby="gh"><h2 id="gh">Gaps behind the RISK verdicts</h2><p class="src">28 RISK verdicts, by the part not modelled exactly {ev("QR-0095")}</p>{table("RISK verdicts by approximated part", ["Part not modelled exactly", "", "RISK"], gr, num=(2,))}</section></div>'''

    cov = [("PingOne", "Sign-on policies, PingID step, claim mappings", "DaVinci custom nodes", "Live risk score (solver tries every value); VPN address data", "None used", "CV-0014"),
           ("Entra ID", "Conditional Access, federation trust, groups", "Nothing", "Live sign-in risk (solver tries every value)", "What-If, except federation claims", "CV-0015"),
           ("Saviynt", "Roles, entitlements, group feeds", "SQL rules in roles", "Custom connector code", "None used", "CV-0016"),
           ("Intune", "Compliance and assignment policies", "Device state: taken from the last check-in", "Devices with no check-in in 30 days", "None used", "CV-0017"),
           ("CyberArk", "Safe ownership and membership", "Nothing", "Dual-control approval chains", "None used", "CV-0018"),
           ("Cloud (AWS, Azure, GCP)", "Nothing", "Nothing", "Everything: not connected yet", "None used", "CV-0019")]
    cv = f'<details class="card"><summary>Model coverage by vendor <span class="muted">6 vendors, as of 06:00 IST, folded</span></summary>{table("Model coverage by vendor", ["Vendor", "Exact", "Approximated", "Not modelled", "Vendor simulator", "Evidence"], [list(c[:5]) + [ev(c[5])] for c in cov])}</details>'

    body = "\n".join([ro, f'<div class="cols">{q}{ag}</div>', wkhtml, causes, cv, register(OV_REG)])
    action = f'<a class="btn main" href="verdict-fail-{d}.html">Open the first FAIL</a>'
    return page(d, "Overview", "Overview", f"As of 24 Nov 2026, 09:15 IST. Run {ev('QR-0091')}", action, body)


# ---------------------------------------------------------------- verdict FAIL
FAIL_REG = [
    ("EV-4101", "ChangeSet", "PingOne sign-on policy, before and after; read 09:12:40"),
    ("EV-4102", "Snapshot SN-0198", "All connected tenants, state before the change; read 09:12:58"),
    ("EV-4103", "Claim mapping", "PingOne to Entra attribute mapping; from SN-0198"),
    ("EV-4104", "Federation trust", "Entra domain corp.example; from SN-0198"),
    ("EV-4105", "Access policy", "Entra Conditional Access CA-07; from SN-0198"),
    ("EV-4106", "Solver result SAT", "Counterexample CX-2041-1, against INV-014; 09:13:51"),
    ("EV-4107", "Replay RP-0522", "Sign-ins, 25 Oct to 23 Nov 2026 (30 days); share password only after the change: 62.2 %; 09:13:20"),
    ("EV-4108", "Vendor oracle", "Entra What-If run for CX-2041-1; 09:14:02"),
    ("EV-4109", "Group membership", "Saviynt to Entra groups; from SN-0198"),
    ("EV-4110", "Model coverage", "What was exact and what was approximated; 09:14:05"),
]
TICKET = """CHG-2041 FAIL: Skip PingID on the corporate network
Verdict VR-2041, 24 Nov 2026, 09:14 IST
Why it fails: Entra is still told that MFA happened, so a password alone opens cloud apps. Breaks INV-014. EV-4103 EV-4104 EV-4106
What changes: PingOne stops asking for PingID on the corporate network. EV-4101
Who is affected: 1,240 users seen on that network in 30 days, 17 of them privileged. EV-4107
Suggested fix, not yet verified: send the MFA claim only when PingID actually ran, then submit the change again.
What we could not model exactly: VPN traffic through the corporate range. EV-4110
Wording drafted by AI. Verdict, counts and diff come from the engine."""


def verdict(d):
    cells = [("Users affected", "1,240", f"vs today: 0 with a password only {ev('EV-4107')}"),
             ("Privileged", "17" if d != "editorial" else '<span class="u">17' + ULINE + "</span>", f"including the Admin portal {ev('EV-4107')}"),
             ("Sign-ins, password only", "38,214", f"of 61,480 replayed; vs today: 0 {ev('EV-4107')}"),
             ("Rule broken", "INV-014", f"every cloud app needs a second factor {ev('EV-4106')}"),
             ("Not modelled exactly", "VPN", f"traffic through the corporate range; cannot change this verdict, more users could be affected {ev('EV-4110')}")]
    dl = '<dl class="cells">' + "".join(f'<div><dt>{a}</dt><dd><span class="n">{b}</span><span class="d">{c}</span></dd></div>' for a, b, c in cells) + "</dl>"
    lead = f'<p class="lead">Broken at step 2, the second factor. Entra is still told that MFA happened, so a password alone opens cloud apps. {ev("EV-4103", "EV-4104", "EV-4106")}</p>'
    tail = f'<p class="note"><b>Suggested fix, not yet verified:</b> send the MFA claim only when PingID actually ran, then submit the change again. Wording drafted by AI; verdict, counts and diff come from the engine</p>'
    if d == "print":
        vb = f'<section class="card verdict" aria-labelledby="vh"><h2 id="vh" class="sr">Verdict</h2><div class="vword"><span class="stamp">{ICON["FAIL"]}FAIL</span></div><div>{lead}{dl}{tail}</div></section>'
    elif d == "editorial":
        vb = f'<section class="verdict" aria-labelledby="vh"><h2 id="vh" class="sr">Verdict</h2><div class="vword">{ICON["FAIL"]}FAIL</div><div>{lead}{dl}{tail}</div><p class="mnote ink">a password alone is enough here: see step 2 {ev("EV-4106")}</p></section>'
    else:
        ann = f'<ul class="ann big" aria-label="Verdict lamps"><li class="PASS" aria-hidden="true">{ICON["PASS"]}PASS<span class="st">off</span></li><li class="RISK" aria-hidden="true">{ICON["RISK"]}RISK<span class="st">off</span></li><li class="FAIL on"><span class="v">{ICON["FAIL"]}FAIL</span><span class="sr">: this verdict</span></li></ul>'
        g = f'<div class="gauge">{gauge(-90 + 180 * 0.622, "0 %", "100 %", 10, (0.0, 1.0))}<span class="rd">62.2 %</span><p>Replayed sign-ins with a password only, after the change; today 0 % {ev("EV-4107")}</p></div>'
        vb = f'<section class="card verdict" aria-labelledby="vh"><div><h2 id="vh">Verdict</h2>{ann}{lead}{dl}{tail}</div>{g}</section>'

    steps = [("Password", "PingOne"), ("Second factor", "PingOne, PingID"), ("MFA claim", "PingOne to Entra"), ("Access policy", "Entra trust, CA-07"), ("Result", "Exchange Online")]
    today = [("Correct", "user-0417", "EV-4107"), ("PingID runs", "Always required", "EV-4101"), ("Sent, true", "Second factor happened", "EV-4103"), ("Met", "CA-07 requires MFA", "EV-4104 EV-4105"), ("Opens", "with two factors", "EV-4107")]
    after = [("Correct", "user-0417", "EV-4106"), ("PingID skipped", "Corporate network", "EV-4101"), ("Sent, untrue", "Claim is a constant", "EV-4103"), ("Met anyway", "Entra trusts the claim", "EV-4104 EV-4108"), ("Opens", "with a password only", "EV-4106")]
    heads = [""] + [f"{a}<br><span class=muted>{b}</span>" for a, b in steps]

    def tr(name, vals, hot):
        tds = ""
        for i, (s, det, e) in enumerate(vals):
            mark = ""
            if hot and i >= 1:
                mark = f'<span class="diff">{"Differs from here" if i == 1 else "Differs"}</span>'
            tds += f'<td role="cell" data-l="{steps[i][0]}"{" class=hot" if hot and i >= 1 else ""}>{mark}<span class="s">{s}</span>{det} {ev(*e.split())}</td>'
        return f'<tr role="row"><th role="rowheader" scope="row">{name}</th>{tds}</tr>'

    th = "".join(f'<th role="columnheader" scope="col">{h}</th>' if h else '<td role="cell"></td>' for h in heads)
    trace = f'<section class="card" aria-labelledby="ph"><h2 id="ph">Proof: the same sign-in, today and after the change</h2><p class="src">From the corporate network. Counterexample CX-2041-1 {ev("EV-4106")}</p><table role="table" class="r trace"><caption class="sr">The same sign-in, step by step, today and after the change</caption><thead role="rowgroup"><tr role="row">{th}</tr></thead><tbody role="rowgroup">{tr("Today", today, False)}{tr("After the change", after, True)}</tbody></table>'
    cx = ["<b>user-0417</b> enters a correct password on the corporate network. " + ev("EV-4106"),
          "<b>PingOne</b> matches the new condition and <b>skips PingID</b>. " + ev("EV-4101"),
          "<b>PingOne</b> still sends the MFA claim, because the mapping is a constant. " + ev("EV-4103"),
          "<b>Entra federation trust</b> accepts the claim as proof of MFA. " + ev("EV-4104"),
          "<b>CA-07 &ldquo;Require MFA&rdquo;</b> counts as met. " + ev("EV-4105", "EV-4108"),
          "<b>Exchange Online opens</b> with one factor. This breaks <b>INV-014</b>. " + ev("EV-4106")]
    trace += '<details><summary>Counterexample CX-2041-1, step by step <span class="muted">6 steps, folded</span></summary><ol class="steps">' + "".join(f"<li>{x}</li>" for x in cx) + "</ol></details></section>"

    skip = '<span class="u"><b>Skip</b>' + ULINE + "</span>" if d == "editorial" else "<b>Skip</b>"
    diff = [
        ['<span class="tag">Changed</span> PingOne &rsaquo; Workforce sign-on &rsaquo; PingID step &rsaquo; condition', "Always run", f'{skip} when source IP is in Corporate network <span class="mono">203.0.113.0/24</span>', "PingID does not run on that network", ev("EV-4101")],
        ['<span class="tag">Unchanged</span> PingOne &rsaquo; Entra mapping &rsaquo; MFA claim', "Constant: always sent", "Same", "<b>Now untrue</b> when PingID was skipped", ev("EV-4103")],
        ['<span class="tag">Unchanged</span> Entra &rsaquo; corp.example &rsaquo; <span class="mono">federatedIdp&shy;MfaBehavior</span>', '<span class="mono">acceptIfMfa&shy;DoneBy&shy;FederatedIdp</span>', "Same", "Entra trusts the claim, so it does not ask for a second factor", ev("EV-4104")],
        ['<span class="tag">Unchanged</span> Entra &rsaquo; CA-07 &rsaquo; grant', "Require MFA", "Same", "Counts as met, with no second factor", ev("EV-4105", "EV-4108")],
    ]
    dif = f'<section class="card" aria-labelledby="dh"><h2 id="dh">Policy diff: one field changes, three others now matter</h2><p class="src">Compared with snapshot SN-0198 {ev("EV-4102")}</p>{table("Semantic policy diff", ["Field", "Before", "After", "Effect", "Evidence"], diff)}</section>'

    apps = [("Exchange Online", 18902), ("SharePoint", 11340), ("HR portal", 7516), ("Admin portal", 456)]
    ap = [[a, bar([("FAIL", n / 18902 * 100)]), f"{n:,}"] for a, n in apps]
    apsec = f'<section class="card" aria-labelledby="aph"><h2 id="aph">Apps that open with a password only</h2><p class="src">Replay RP-0522, 25 Oct to 23 Nov. Sign-ins, not users; VPN not counted {ev("EV-4107", "EV-4110")}</p>{table("Password-only sign-ins after the change, by app", ["App", "", "Sign-ins"], ap, num=(2,))}</section>'
    who = [["Employees", "Sign in with a password only, from the corporate network", "1,102", ev("EV-4107", "EV-4109")],
           ["Contractors", "Same", "121", ev("EV-4107", "EV-4109")],
           ["Privileged role holders", "Same, <b>including the Admin portal</b>", "17", ev("EV-4107", "EV-4109")],
           ["Anyone holding a stolen password", "Opens cloud apps from the corporate network", "Not counted: a possible scenario, not history", ev("EV-4106")],
           ["Cloud apps under CA-07", "Lose <b>the second factor</b> on the corporate network", "4 apps", ev("EV-4105", "EV-4106")]]
    whosec = f'<section class="card" aria-labelledby="wgh"><h2 id="wgh">Who gains access, and how many</h2><p class="src">Nobody loses access. Replay RP-0522 {ev("EV-4107")}</p>{table("Who gains access", ["Who", "Gains", "Users", "Evidence"], who, num=(2,))}</section>'

    lim = [["VPN traffic leaving through the corporate range", "Not counted: VPN address data is not connected", "No. But <b>more than 1,240 users</b> could be affected", ev("EV-4110")],
           ["PingOne live risk score", "Solver allowed every value", "No. The counterexample holds for every value", ev("EV-4106", "EV-4110")],
           ["DaVinci custom node &ldquo;Helpdesk step-up&rdquo;", "Treated as unknown", "No. It is not on the counterexample path", ev("EV-4110")],
           ["Trusted-claim step in Entra", "Modelled exactly; Entra What-If does not test federation claims", "No. What-If confirmed that CA-07 applies", ev("EV-4104", "EV-4108")]]
    limsec = f'<section class="card" aria-labelledby="lh"><h2 id="lh">What we could not model exactly</h2><p class="src">None of these can change this verdict {ev("EV-4110")}</p>{table("What we could not model exactly", ["Part", "What we did instead", "Can it change this verdict?", "Evidence"], lim)}</section>'

    sig = [["23 Nov 17:42", "user-0417 (employee)", "Exchange Online", "Corporate", "Password + PingID", "<b>Password only</b>", ev("EV-4107")],
           ["23 Nov 16:08", "user-2290 (contractor)", "SharePoint", "Corporate", "Password + PingID", "<b>Password only</b>", ev("EV-4107")],
           ["23 Nov 11:31", "user-0031 (privileged)", "Admin portal", "Corporate", "Password + PingID", "<b>Password only</b>", ev("EV-4107")],
           ["22 Nov 09:05", "user-1178 (employee)", "HR portal", "Corporate", "Password + PingID", "<b>Password only</b>", ev("EV-4107")],
           ["22 Nov 08:57", "user-0417 (employee)", "Exchange Online", "Home", "Password + PingID", "No change", ev("EV-4107")]]
    sigsec = f'<details class="card"><summary>Sign-in evidence <span class="muted">5 rows chosen by the engine from replay RP-0522, folded</span></summary>{table("Sign-in evidence", ["Sign-in (2026, IST)", "User", "App", "Network", "Today", "After", "Evidence"], sig)}</details>'
    tk = f'<details class="card"><summary>Ticket text <span class="muted">what Copy for the ticket copies, folded</span></summary><textarea id="tk" readonly rows="9" aria-label="Verdict as ticket text" style="width:100%;font:var(--f0)/1.5 Consolas,monospace;background:var(--bg);color:var(--text);border:1px solid var(--line)">{TICKET}</textarea></details>'

    body = "\n".join([vb, trace, dif, f'<div class="cols">{whosec}{apsec}</div>', limsec, sigsec, tk, register(FAIL_REG)])
    action = '<button class="btn main" id="copy" type="button">Copy for the ticket</button><span id="said" role="status"></span>'
    meta = f"CHG-2041, PingOne. Verdict VR-2041, 24 Nov 2026, 09:14 IST {ev('EV-4101')}"
    return page(d, "FAIL: Skip PingID on the corporate network", f'{v("FAIL")} Skip PingID on the corporate network', meta, action, body)


# ---------------------------------------------------------------- contrast self-check
def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def mix(h, to, a):
    c = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    t = 0 if to == "black" else 255
    return "#" + "".join(f"{round(x * (1 - a) + t * a):02x}" for x in c)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def check():
    worst = []
    for d, D in DIRS.items():
        T = D["tok"]
        for ti in (0, 1):
            g = lambda k: T[k][ti]
            bgs = {"bg": g("bg"), "surface": g("surface")}
            if "grain" in D:  # grain darkens (light) or lightens (dark) the ground at most by its opacity
                bgs["bg+grain"] = mix(g("bg"), "black" if ti == 0 else "white", D["grain"])
            if "rule" in T:
                bgs["rule"] = g("rule")
            if "well" in T:
                bgs["well"] = g("well")
            fgs = ["text", "muted", "fail", "risk", "pass"] + [k for k in ("ink2", "pen") if k in T]
            pairs = [(f, b) for f in fgs for b in bgs] + [("onv", "fail"), ("onv", "risk"), ("onv", "pass"), ("surface", "text")]
            if "off" in T:
                pairs.append(("muted", "off"))
            if "track" in T and d == "print":
                pairs.append(("text", "track"))
            for f, b in pairs:
                fb = bgs.get(b, g(b) if b in T else None)
                q = ratio(g(f), fb)
                worst.append((q, d, "light" if ti == 0 else "dark", f, b))
                if q < 4.5:
                    raise SystemExit(f"LOW contrast {d} {ti} {f} on {b}: {q:.2f}")
    worst.sort()
    return worst[:6]


def directions():
    rows = "".join(
        f'<li><h2>{D["name"]}</h2><p>{D["pitch"]}</p><p><a href="overview-{d}.html">Overview</a> <a href="verdict-fail-{d}.html">FAIL verdict, CHG-2041</a></p></li>'
        for d, D in DIRS.items()
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Round 10 directions - Tesseract ID</title><link rel="icon" href="logo/moved-cell-favicon.svg">
<style>:root{{color-scheme:light dark}}body{{margin:0;font:16px/1.5 system-ui,"Segoe UI",sans-serif;background:light-dark(#f7f6f2,#151617);color:light-dark(#1b1d1f,#e7e5df)}}
main{{max-width:880px;margin:0 auto;padding:48px 24px}}h1{{font-size:32px;margin:0 0 8px}}h2{{font-size:20px;margin:0 0 4px}}p{{margin:0 0 8px}}
ol{{list-style:none;padding:0;margin:32px 0 0;display:grid;gap:24px}}li{{border-top:1px solid light-dark(#77756e,#77756e);padding-top:16px}}
a{{color:inherit;display:inline-flex;align-items:center;min-height:32px;margin-right:24px;text-underline-offset:3px}}:focus-visible{{outline:2px solid currentColor;outline-offset:2px}}
.m{{color:light-dark(#4d4f52,#aeaca5)}}</style></head>
<body><main><h1>Round 10: three style directions</h1><p class="m">Same two screens, same synthetic data, three styles. Each page has light and dark themes, a fixed command bar with one main action and a Go to palette (⌘K or Ctrl K), and folded evidence. Add <code>?theme=dark</code> or <code>?motion=reduce</code> to any address to force a state</p>
<ol>{rows}</ol><p class="m" style="margin-top:32px"><a href="index.html">Back to the v3 start page</a> <a href="research-round-10.md">Audit and method notes</a></p></main></body></html>
"""


if __name__ == "__main__":
    for d in DIRS:
        for name, fn in ((f"overview-{d}.html", overview), (f"verdict-fail-{d}.html", verdict)):
            with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(fn(d))
    with open(os.path.join(OUT, "directions-r10.html"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(directions())
    for w in check():
        print(f"lowest contrast {w[0]:.2f}  {w[1]} {w[2]}: {w[3]} on {w[4]}")
