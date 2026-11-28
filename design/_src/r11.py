# Round 11 (TES-19): four FAIL verdict directions + one overview + directions-r11.html. Run: python design/_src/r11.py
# Every number and digest is synthetic engine output; this script only lays it out (positions, widths).
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r10  # noqa: E402  (helpers and the shared synthetic data; round 10 files are not rewritten)
from r10 import ICON, FAIL_REG, TICKET, QUEUE, OV_REG, WEEKS, WEEK_TOTALS, v, ev, bar, table, register, nw, ratio, mix  # noqa: E402

OUT = r10.OUT

# tokens: name -> (light, dark). Text pairs are checked in check() below.
DIRS = {
    "print": {
        "name": "Tactile print: the floor plan",
        "idea": "The sign-in is a building: each system is a room and each check is a door, printed in two inks, today in teal and after the change in navy",
        "sig": "The door that now stands open is drawn with its swing, and the people who walk through it are counted beside it",
        "mood": "Two-ink risograph prints on uncoated paper (the material only); the plan is the convention architects use for door swings, not a dashboard device",
        "tok": {
            "bg": ("#f2eee3", "#141519"), "surface": ("#f8f5ec", "#1c1d22"), "text": ("#1b2340", "#ece5d3"),
            "muted": ("#474c5c", "#b3ad9e"), "line": ("#1b2340", "#ece5d3"), "soft": ("#b9b4a6", "#4a4a50"),
            "ink2": ("#0a6266", "#4fc3c6"), "fail": ("#b0121b", "#ff8b84"), "risk": ("#874800", "#f0b65a"),
            "pass": ("#1b6a37", "#7dd39a"), "onv": ("#f8f5ec", "#141519"), "track": ("#e3ddcd", "#2a2b31"),
            "focus": ("#0a6266", "#4fc3c6"),
        },
        "fonts": {"head": '"Bahnschrift","DIN Alternate","Segoe UI",system-ui,sans-serif', "sans": '"Segoe UI",system-ui,sans-serif', "num": '"Bahnschrift","DIN Alternate","Segoe UI",system-ui,sans-serif'},
        "scale": (12, 14, 16, 20, 32, 48), "grain": 0.07,
    },
    "editorial": {
        "name": "Warm editorial: the forked sentence",
        "idea": "The verdict is one sentence about one sign-in; where today and the change disagree, the sentence forks into two readings, one above the other",
        "sig": "A typeset passage whose words split exactly at the hops where the two paths split, each fork with its step number and evidence id",
        "mood": "The variant readings of a critical edition, and book typography: serif figures, warm paper, generous measure",
        "tok": {
            "bg": ("#fbf8f1", "#1b1a17"), "surface": ("#fffdf8", "#22211d"), "text": ("#1c1b19", "#ede8de"),
            "muted": ("#57524a", "#b3ab9c"), "line": ("#1c1b19", "#ede8de"), "soft": ("#ddd5c6", "#3d3a33"),
            "fail": ("#a1131b", "#ff908a"), "risk": ("#874800", "#efb963"), "pass": ("#1e6b3a", "#85d4a1"),
            "onv": ("#fffdf8", "#1b1a17"), "track": ("#eee8dc", "#2e2c27"), "focus": ("#1e3a8a", "#a9c1ff"),
        },
        "fonts": {"head": '"Iowan Old Style","Palatino Linotype",Georgia,serif', "sans": 'system-ui,"Segoe UI",sans-serif', "num": '"Iowan Old Style","Palatino Linotype",Georgia,serif'},
        "scale": (13, 15, 17, 22, 32, 56),
    },
    "instrument": {
        "name": "Instrument: proof and trust, two traces",
        "idea": "Two traces run along the five hops: the factors actually proven, and the factors the next system accepts; a safe path keeps them together",
        "sig": "The hatched gap where accepted trust rises above proof, at the exact hop it opens, with the readout under every hop",
        "mood": "Bench measurement: a two-channel trace, monospace readouts, bone and grey, one signal colour used only for the gap",
        "tok": {
            "bg": ("#d8d4c8", "#161819"), "surface": ("#efebe1", "#202326"), "text": ("#1b1d1f", "#e7e2d4"),
            "muted": ("#43474a", "#aaa598"), "line": ("#6f6b62", "#6a6d70"), "soft": ("#bdb8ab", "#34383b"),
            "well": ("#e3dfd3", "#191b1d"),
            "fail": ("#9c2f08", "#ff7b47"), "risk": ("#6c4d00", "#e6c063"), "pass": ("#2b623a", "#8ad09b"),
            "onv": ("#f6f3ea", "#161819"), "track": ("#d6d1c4", "#2c2f32"), "focus": ("#1b1d1f", "#e7e2d4"),
        },
        "fonts": {"head": '"Cascadia Mono",Consolas,ui-monospace,monospace', "sans": '"Cascadia Mono",Consolas,ui-monospace,monospace', "num": '"Cascadia Mono",Consolas,ui-monospace,monospace'},
        "scale": (12, 13, 14, 18, 28, 40),
    },
    "wild": {
        "name": "Wildcard, custody: the evidence tree",
        "idea": "A verdict is only as good as what it stands on, so the page is built from its proof upwards: every claim hangs from a record you can check",
        "sig": "The custody tree: the verdict, the records it was built from and their digests, walkable back to the tenant read, with the command to re-check it outside Tesseract",
        "mood": "An archive's accession register and a lab's chain-of-custody form: quiet, numbered, nothing claimed without a record",
        "tok": {
            "bg": ("#eef1ee", "#121715"), "surface": ("#f8faf8", "#1a201d"), "text": ("#18211d", "#e4ebe6"),
            "muted": ("#4a5650", "#a4b1aa"), "line": ("#5d6b64", "#6c7a73"), "soft": ("#c9d2cc", "#34403a"),
            "accent": ("#11615a", "#6cc7bb"), "fail": ("#a3161c", "#ff8c85"), "risk": ("#7d4a00", "#f0b862"),
            "pass": ("#1d6a3a", "#84d49e"), "onv": ("#f8faf8", "#121715"), "track": ("#e1e7e2", "#26302b"),
            "focus": ("#11615a", "#6cc7bb"),
        },
        "fonts": {"head": 'system-ui,"Segoe UI",sans-serif', "sans": 'system-ui,"Segoe UI",sans-serif', "num": '"Cascadia Mono",Consolas,ui-monospace,monospace'},
        "scale": (12, 14, 16, 20, 28, 44),
    },
}
PICK = "instrument"

# shared additions to round 10's base CSS
BASE11 = r10.BASE + """
.verdict{display:grid;gap:24px}
.vhead{display:grid;grid-template-columns:auto minmax(0,1fr);gap:24px;align-items:center}
.vword{display:flex;align-items:center;gap:12px;margin:0;color:var(--fail);font:700 var(--f5)/1 var(--head)}.vword svg{width:1em;height:1em;flex:none}
.lead{margin:0;font:600 var(--f3)/1.35 var(--head)}
.cells{margin:0}
.sig h3{margin:0}.sig .src{margin-top:4px}
@media(max-width:640px){.vhead{grid-template-columns:minmax(0,1fr);gap:12px}.vword{font-size:var(--f4)}}
"""

DOOR = {  # plan glyphs, wall vertical at x=12; the words beside each door carry the meaning
    "shut": '<path class="w" d="M12 0v6M12 34v6"/><path class="lf" d="M12 6v28"/>',
    "open": '<path class="w" d="M12 0v6M12 34v6"/><path class="lf" d="M12 6h28"/><path class="sw" d="M40 6A28 28 0 0 1 12 34"/>',
    "ajar": '<path class="w" d="M12 0v6M12 34v6"/><path class="lf" d="M12 6l14 24"/><path class="sw" d="M26 30A28 28 0 0 1 12 34"/>',
}

DIRCSS = {
    "print": """
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:var(--grain);background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
:root[data-theme=dark] body::before{filter:invert(1)}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]) body::before{filter:invert(1)}}
body{background:transparent}
.bar{--bar-bg:var(--bg);border-bottom:2px solid var(--line)}
.card,.reg{border:1px solid var(--line)}
.btn.main{background:var(--ink2);border-color:var(--ink2);color:var(--onv)}
.ev{border:1px solid var(--soft);color:var(--text)}
.verdict{border-width:2px}
.cells>div{border-left:1px solid var(--soft);padding-left:12px}
.trace td.hot{background:var(--track)}
/* the plan: rooms joined by doors; today in the second ink, after in the first */
.plan{margin:0;display:grid;gap:16px}
.run h3{font:700 var(--f2)/1.3 var(--head);margin:0 0 8px;display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline}.run h3 span{font:var(--f0)/1.4 var(--sans);color:var(--muted)}
.rooms{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:minmax(0,1fr) 96px minmax(0,1fr) 96px minmax(0,1fr) 96px minmax(0,1fr) 96px minmax(0,1fr);align-items:stretch}
.room{border:2px solid var(--ink);padding:12px;display:grid;gap:4px;align-content:start;background:var(--surface)}
.room b{font:700 var(--f1)/1.3 var(--head)}
.room .who{color:var(--fail);font-weight:600}
.door{display:grid;justify-items:center;align-content:center;gap:4px;text-align:center;font-size:var(--f0);padding:0 4px;color:var(--ink)}
.door svg{width:48px;height:40px;overflow:visible}
.door .w{stroke:var(--ink);stroke-width:3}.door .lf{stroke:var(--ink);stroke-width:4}.door .sw{fill:none;stroke:var(--ink);stroke-width:1.5;stroke-dasharray:3 3}
.door.x{color:var(--fail);font-weight:600}.door.x .lf,.door.x .sw{stroke:var(--fail)}
.door .lf{animation:swing .6s ease-out .3s backwards}
@keyframes swing{from{opacity:0}}
.today{--ink:var(--ink2)}.after{--ink:var(--line)}
@media(max-width:960px){.rooms{grid-template-columns:minmax(0,1fr)}.door{grid-template-columns:48px minmax(0,1fr);justify-items:start;text-align:left;padding:4px 12px}.door svg{transform:rotate(90deg)}}
""",
    "editorial": """
.bar{--bar-bg:var(--bg)}
.bar .home{font-family:var(--head);font-style:italic;font-weight:600}
.card,.reg{background:var(--surface);border-top:1px solid var(--line)}
h2{font-weight:600;font-size:var(--f4)}
.ev{color:var(--muted)}.ev:hover{color:var(--text)}
.verdict{background:var(--surface);padding:32px 48px;border-top:3px double var(--line)}
.vword{font-weight:600}
.lead{font-weight:400}
.cells .n{font-weight:400}
.trace td.hot{box-shadow:inset 0 2px 0 var(--fail)}
/* the forked sentence */
.passage{margin:0;max-width:60em;font:400 var(--f3)/2.4 var(--head)}
.hop{font:600 var(--f0)/1 var(--sans);color:var(--muted);vertical-align:super;margin-right:4px}
.fork{display:inline-grid;vertical-align:middle;line-height:1.3;border-left:1px solid var(--text);padding:4px 0 4px 8px;margin:0 4px}
.fork .t{color:var(--muted)}
.fork .a{color:var(--fail);font-weight:600;border-top:1px solid var(--soft)}
.fork i{font:italic var(--f0)/1.4 var(--head);color:var(--muted);margin-right:8px;font-weight:400}
.fork.first{border-left-width:3px}
.split{font:italic var(--f0)/1.4 var(--head);color:var(--fail);white-space:nowrap}
.legend{margin:0;color:var(--muted);font:italic var(--f1)/1.5 var(--head)}
.then{margin:0;font:600 var(--f3)/1.5 var(--head)}
.fork .a{animation:part .5s ease-out .3s backwards}
@keyframes part{from{opacity:0;transform:translateY(-8px)}}
@media(max-width:640px){.verdict{padding:16px}.passage{line-height:2.2;font-size:var(--f2)}}
""",
    "instrument": """
.bar{--bar-bg:var(--bg)}
.card,.reg{background:var(--surface);border:1px solid var(--line)}
h2{font-size:var(--f2);font-weight:700}
.btn{background:var(--well)}.btn.main{background:var(--text);color:var(--surface)}
.ev{border:1px solid var(--line);background:var(--well)}
.cells>div{background:var(--well);border:1px solid var(--soft);padding:8px 12px;margin:0 8px 8px 0}
.cells .n{font-weight:700}
.vword{font-size:var(--f5)}
.lead{font-size:var(--f2)}
.trace td.hot{background:var(--well);box-shadow:inset 0 4px 0 var(--fail)}
/* two traces: proven (solid) and accepted (dashed); the signal colour is only the gap */
.tr2{margin:0;background:var(--well);border:1px solid var(--soft);padding:16px}
.key{margin:8px 0 16px}.key li{display:inline-flex;align-items:center;gap:8px}
.key svg{width:32px;height:12px}
.grid{display:grid;grid-template-columns:144px repeat(5,minmax(0,1fr));column-gap:0}
.grid .h{font-size:var(--f0);color:var(--muted);padding:0 8px 8px;border-left:1px solid var(--soft)}
.grid .h b{display:block;color:var(--text)}
.grid .rn{font-size:var(--f0);font-weight:700;padding:8px 8px 0 0;align-self:start}.grid .rn span{display:block;font-weight:400;color:var(--muted)}
.plot{grid-column:2/-1;position:relative;height:64px;border-left:1px solid var(--soft);border-bottom:1px solid var(--soft);background:linear-gradient(var(--soft),var(--soft)) 0 18.75%/100% 1px no-repeat,linear-gradient(var(--soft),var(--soft)) 0 62.5%/100% 1px no-repeat}
.plot svg{position:absolute;inset:0;width:100%;height:100%}
.plot .pv{fill:none;stroke:var(--text);stroke-width:3}.plot .ac{fill:none;stroke:var(--text);stroke-width:2;stroke-dasharray:6 4}
.plot .ac{animation:trace 1s ease-out .2s backwards}@keyframes trace{from{stroke-dashoffset:200;opacity:0}}
.plot .gap{position:absolute;background:repeating-linear-gradient(135deg,var(--fail) 0 2px,transparent 2px 6px);border-top:2px solid var(--fail);animation:open .4s ease-out 1.1s backwards}
@keyframes open{from{opacity:0}}
.plot .lv{position:absolute;left:4px;padding:0 4px;background:var(--well);font-size:var(--f0);color:var(--muted);transform:translateY(-50%)}
.rd{grid-column:auto;font-size:var(--f1);padding:4px 8px 16px;border-left:1px solid var(--soft)}
.rd.g{color:var(--fail);font-weight:700}
.gapnote{margin:0;color:var(--fail);font-weight:700}
@media(max-width:640px){.grid{grid-template-columns:64px repeat(5,minmax(0,1fr))}.grid .h{padding:0 4px 8px}.grid .nm{display:none}.rd{padding:4px 2px 12px;font-size:var(--f0);white-space:nowrap}.tr2{padding:12px}.grid .rn span{display:none}}
/* overview: the five-hop strip per change */
.counts{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr) minmax(0,1fr) minmax(0,1.4fr);gap:16px}
.counts li{border:1px solid var(--line);background:var(--well);padding:12px;display:grid;gap:4px;align-content:start}
.counts a:not(.ev){text-decoration:none;display:grid;gap:4px}.counts a:hover .w{text-decoration:underline}
.counts .n{font:700 var(--f5)/1 var(--num)}.counts .d{font-weight:700}.counts .w{color:var(--muted);font-size:var(--f0)}
.strip{display:inline-flex;gap:4px;vertical-align:middle}
.strip i{display:block;width:16px;height:16px;border:2px solid var(--text);box-sizing:border-box}
.strip .d{background:radial-gradient(circle,var(--text) 0 3px,transparent 3.5px)}
.strip .g{background:var(--fail);border-color:var(--fail)}
.strip .u{border-color:var(--risk);background:repeating-linear-gradient(135deg,var(--risk) 0 2px,transparent 2px 5px)}
.strip i{animation:open .3s ease-out backwards}
.skey{display:flex;flex-wrap:wrap;gap:4px 16px;list-style:none;margin:0 0 8px;padding:0;font-size:var(--f0)}.skey li{display:inline-flex;gap:8px;align-items:center}
.parts{display:block;font-size:var(--f0);margin-top:4px}
@media(max-width:1100px){.counts{grid-template-columns:minmax(0,2fr) minmax(0,1fr) minmax(0,1fr)}.counts .old{grid-column:1/-1}}
@media(max-width:640px){.counts{grid-template-columns:1fr 1fr}.counts .FAIL{grid-column:1/-1}}
""",
    "wild": """
.bar{--bar-bg:var(--surface)}
.card,.reg{background:var(--surface);border:1px solid var(--soft)}
.btn.main{background:var(--accent);border-color:var(--accent);color:var(--onv)}
.ev{color:var(--accent);font-weight:600}
h2{font-weight:600}
.verdict{border-left:4px solid var(--fail)}
.cells>div{border-top:1px solid var(--soft);padding-top:8px}
.trace td.hot{box-shadow:inset 0 3px 0 var(--fail)}
/* the custody tree */
.cmd{margin:0;display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;font-size:var(--f0);color:var(--muted)}
.cmd code{font:var(--f1)/1.4 "Cascadia Mono",Consolas,monospace;color:var(--text);background:var(--track);padding:4px 8px;user-select:all}
.tree,.tree ul{list-style:none;margin:0;padding:0}
.tree ul{margin-left:12px;padding-left:24px;border-left:1px solid var(--line)}
.tree li{position:relative}
.tree ul>li::before{content:"";position:absolute;left:-24px;top:24px;width:16px;border-top:1px solid var(--line)}
.node{display:grid;grid-template-columns:96px minmax(0,1fr) minmax(0,auto);gap:4px 16px;align-items:baseline;padding:12px 0;border-bottom:1px solid var(--soft)}
.node .ev{justify-self:start}
.node .says b{display:block}
.node .dg{font:var(--f0)/1.5 "Cascadia Mono",Consolas,monospace;color:var(--muted);text-align:right;white-space:nowrap}
.node .dg span{color:var(--accent);font-weight:600}
.node.top .says b{color:var(--fail)}
.node.top{border-bottom:2px solid var(--line)}
.root{margin:12px 0 0;font-size:var(--f0);color:var(--muted)}
.tree li{animation:grow .3s ease-out backwards}.tree ul li{animation-delay:.15s}.tree ul ul li{animation-delay:.3s}
@keyframes grow{from{opacity:0}}
@media(max-width:760px){.node{grid-template-columns:minmax(0,1fr)}.node .dg{text-align:left;white-space:normal}.tree ul{padding-left:12px;margin-left:4px}.tree ul>li::before{left:-12px;width:8px}}
""",
}


def css(d):
    D = DIRS[d]
    tok = ";".join(f"--{k}:light-dark({a},{b})" for k, (a, b) in D["tok"].items())
    f = ";".join(f"--{k}:{x}" for k, x in D["fonts"].items())
    sc = ";".join(f"--f{i}:{x}px" for i, x in enumerate(D["scale"]))
    extra = f";--grain:{D['grain']}" if "grain" in D else ""
    return f":root{{{tok};{f};{sc}{extra}}}\n" + BASE11 + DIRCSS[d]


JS = r10.JS.replace("tes-r10-theme", "tes-r11-theme")


def page(d, title, h1, meta, action, body, ov=False):
    D = DIRS[d]
    links = [(f"verdict-fail-r11-{x}.html", f"CHG-2041 FAIL, {DIRS[x]['name']}") for x in DIRS]
    links += [(f"overview-r11-{PICK}.html", "Overview"), ("directions-r11.html", "Round 11 directions"), ("#reg", "Evidence register")]
    k = "".join(f'<li><a href="{u}">{t}</a></li>' for u, t in links)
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
<header class="bar"><a class="home" href="directions-r11.html">Tesseract ID</a><h1>{h1}</h1><p class="meta">{meta}</p>{action}<button class="btn" id="kb" type="button" aria-keyshortcuts="Meta+K Control+K">Go to <kbd>⌘K</kbd></button><button class="btn" id="thm" type="button">Dark theme</button></header>
<dialog id="kd" aria-label="Go to"><form method="dialog"><label for="kq">Go to</label><input id="kq" type="search" autocomplete="off"><ul>{k}</ul><button class="btn" type="submit">Close</button></form></dialog>
<main id="main" tabindex="-1">
{nw(body)}
</main>
</body>
</html>
"""


# ---------------------------------------------------------------- signatures
STEPS = [("Password", "PingOne"), ("Second factor", "PingOne, PingID"), ("MFA claim", "PingOne to Entra"), ("Access policy", "Entra trust, CA-07"), ("Result", "Exchange Online")]


def sig_print():
    rooms = [("PingOne sign-on", "EV-4101"), ("PingID", "EV-4101"), ("Hand-off to Entra", "EV-4103"), ("Entra, CA-07", "EV-4104 EV-4105"), ("Exchange Online", "EV-4107")]
    today = [("shut", "Checks the password", "EV-4107"), ("shut", "Checks PingID", "EV-4101"), ("shut", "Claim true: PingID ran", "EV-4103"), ("shut", "CA-07 met with two factors", "EV-4105")]
    after = [("shut", "Checks the password", "EV-4106"), ("open", "Stands open: PingID skipped", "EV-4101"), ("ajar", "Passes on an untrue claim", "EV-4103"), ("ajar", "CA-07 met anyway", "EV-4104 EV-4108")]

    def run(cls, name, note, doors, last):
        li = ""
        for i, (r, e) in enumerate(rooms):
            extra = last if i == 4 else ""
            li += f'<li class="room"><b>{r}</b>{extra}<span>{ev(*e.split())}</span></li>'
            if i < 4:
                k, t, de = doors[i]
                li += f'<li class="door{" x" if k != "shut" else ""}"><svg viewBox="0 0 48 40" aria-hidden="true">{DOOR[k]}</svg><span>Door {i + 1}: {t} {ev(*de.split())}</span></li>'
        return f'<div class="run {cls}"><h3>{name}<span>{note}</span></h3><ol class="rooms" aria-label="{name}: rooms and doors in order">{li}</ol></div>'

    who = f'<span class="who">1,240 users walk in with a password only, 17 of them privileged {ev("EV-4107")}</span>'
    return (f'<figure class="sig plan" aria-labelledby="plh"><figcaption><h3 id="plh">Checkpoint plan of the sign-in, counterexample CX-2041-1</h3><p class="src">Each system is a zone; each trust check is a door into the next zone. Today is printed in teal, after the change in navy, and a door that no longer holds in red. The same steps are in the proof table below {ev("EV-4106")}</p></figcaption>'
            + run("today", "Today", "every door checks something true", today, '<span>Opens with two factors</span>')
            + run("after", "After the change", "door 2 stands open; doors 3 and 4 pass on an untrue claim", after, who)
            + "</figure>")


def sig_editorial():
    cl = [
        (1, "user-0417 enters a correct password on the corporate network.", None, "EV-4106"),
        (2, "PingOne", ("asks for PingID", "skips PingID"), "EV-4101"),
        (3, "PingOne tells Entra that MFA happened, which is", ("true", "no longer true"), "EV-4103"),
        (4, "Entra trusts the claim, so CA-07 is", ("met", "met anyway"), "EV-4104 EV-4105"),
        (5, "Exchange Online opens", ("with two factors", "with a password only"), "EV-4106"),
    ]
    s = ""
    for n, text, fk, e in cl:
        f = ""
        if fk:
            first = n == 2
            lt = '<i aria-hidden="true">today</i>' if first else ""
            la = '<i aria-hidden="true">after</i>' if first else ""
            f = f' <span class="fork{" first" if first else ""}"><span class="t">{lt}<span class="sr">today: </span>{fk[0]}</span><span class="a">{la}<span class="sr">after the change: </span>{fk[1]}</span></span>.'
            if first:
                f += ' <span class="split">the paths split here</span>'
        s += f'<span class="cl"><span class="hop" aria-hidden="true">{n}</span><span class="sr">Step {n}: </span>{text}{f} {ev(*e.split())}</span> '
    return (f'<div class="sig" role="group" aria-labelledby="fsh"><h3 id="fsh" class="sr">The sign-in, read today and after the change</h3>'
            f'<p class="legend">One sign-in, counterexample CX-2041-1. Where the sentence forks, the upper reading is today and the lower is after the change. Small numbers are the steps in the proof table</p>'
            f'<p class="passage">{s}</p>'
            f'<p class="then">After the change, 1,240 people on that network, 17 of them privileged, open cloud apps with a password only {ev("EV-4107")}</p></div>')


PROVEN = {"today": [1, 2, 2, 2, 2], "after": [1, 1, 1, 1, 1]}  # factors proven at each hop, CX-2041-1 (EV-4106)
ACCEPT = {"today": [1, 2, 2, 2, 2], "after": [1, 1, 2, 2, 2]}  # factors the next system accepts (EV-4103, EV-4104)
HOP_EV = ["EV-4106", "EV-4101", "EV-4103", "EV-4104", "EV-4106"]


def sig_instrument():
    Y = {1: 40, 2: 12}  # svg y of each level, drawing only

    def path(vals):
        p = f"M0 {Y[vals[0]]}"
        for i, x in enumerate(vals):
            p += f"H{100 * (i + 1)}"
            if i + 1 < len(vals) and vals[i + 1] != x:
                p += f"V{Y[vals[i + 1]]}"
        return p

    head = '<div class="rn" aria-hidden="true"></div>' + "".join(f'<div class="h"><b>{i + 1}<span class="nm"> {a}</span></b><span class="nm">{b}</span></div>' for i, (a, b) in enumerate(STEPS))
    rows = ""
    for run, name in (("today", "Today"), ("after", "After the change")):
        pv, ac = PROVEN[run], ACCEPT[run]
        gap = [i for i in range(5) if ac[i] > pv[i]]
        g = ""
        if gap:
            l, r = gap[0] * 20, (gap[-1] + 1) * 20
            g = f'<span class="gap" style="left:{l}%;width:{r - l}%;top:{Y[2] / 64 * 100:.2f}%;height:{(Y[1] - Y[2]) / 64 * 100:.2f}%"></span>'
        note = "proof and trust agree at every step" if not gap else f"they part at step {gap[0] + 1}"
        rows += (f'<div class="rn">{name}<span>{note}</span></div><div class="plot" aria-hidden="true"><span class="lv" style="top:{Y[2] / 64 * 100:.2f}%">2</span><span class="lv" style="top:{Y[1] / 64 * 100:.2f}%">1</span>{g}'
                 f'<svg viewBox="0 0 500 64" preserveAspectRatio="none"><path class="pv" vector-effect="non-scaling-stroke" d="{path(pv)}"/><path class="ac" vector-effect="non-scaling-stroke" d="{path(ac)}"/></svg></div>'
                 '<div class="rn" aria-hidden="true"></div>'
                 + "".join(f'<div class="rd{" g" if i in gap else ""}"><span class="sr">{name}, step {i + 1}: </span>{pv[i]} / {ac[i]}<span class="sr"> factors proven / accepted</span>{" <span class=nm>" + ev(HOP_EV[i]) + "</span>" if run == "after" else ""}</div>' for i in range(5)))
    key = ('<ul class="key"><li><svg viewBox="0 0 32 12" aria-hidden="true"><path d="M0 6H32" stroke="currentColor" stroke-width="3"/></svg>Factors proven</li>'
           '<li><svg viewBox="0 0 32 12" aria-hidden="true"><path d="M0 6H32" stroke="currentColor" stroke-width="2" stroke-dasharray="6 4"/></svg>Factors the next system accepts</li>'
           '<li><svg viewBox="0 0 32 12" aria-hidden="true"><rect width="32" height="12" fill="none" stroke="var(--fail)" stroke-width="2"/><path d="M4 12l8-12M12 12l8-12M20 12l8-12" stroke="var(--fail)" stroke-width="2"/></svg>Accepted with no proof</li>'
           '<li>Readouts: proven / accepted</li></ul>')
    return (f'<figure class="sig tr2" aria-labelledby="t2h"><figcaption><h3 id="t2h">Proof and trust at each step, counterexample CX-2041-1</h3><p class="src">Engine values per step: factors proven {ev("EV-4106")} and factors the next system accepts {ev("EV-4103", "EV-4104")}. The same steps, with the evidence for each, are in the proof table below</p></figcaption>'
            f'{key}<div class="grid">{head}{rows}</div>'
            f'<p class="gapnote">From step 3, Entra accepts 2 factors where 1 was proven. 1,240 users, 17 privileged {ev("EV-4107")}</p></figure>')


def digest(i):  # synthetic display digest; stands in for the engine's stored record hash
    h = hashlib.sha256(("tes-r11-" + i).encode()).hexdigest()
    return f"sha256 <span>{h[:4]}</span> {h[4:8]} &hellip; {h[-4:]}"


TREE = ("VR-2041", "Verdict: FAIL", "Built from 3 records; digests checked by the engine at 09:14:05", [
    ("EV-4106", "Solver result SAT, steps 1 to 5", "Counterexample CX-2041-1 breaks INV-014: a password alone opens Exchange Online", [
        ("EV-4101", "ChangeSet, proves step 2", "PingID is skipped on 203.0.113.0/24, the corporate network", []),
        ("EV-4103", "Claim mapping, proves step 3", "The MFA claim is a constant: it is sent even when PingID did not run. Read from <span class=\"nw\">EV-4102</span>", []),
        ("EV-4104", "Federation trust, proves step 4", "Entra accepts MFA done by the federated provider. Read from <span class=\"nw\">EV-4102</span>", []),
        ("EV-4105", "Access policy, proves step 4", "CA-07 requires MFA for 4 cloud apps. Read from <span class=\"nw\">EV-4102</span>", []),
        ("EV-4108", "Vendor oracle, confirms step 4", "Entra What-If confirms that CA-07 applies to this sign-in", []),
    ]),
    ("EV-4107", "Replay RP-0522, who passes step 5", "1,240 users and 38,214 of 61,480 sign-ins would pass with a password only", [
        ("EV-4109", "Group membership", "Saviynt to Entra groups: 1,102 employees, 121 contractors, 17 privileged. Read from <span class=\"nw\">EV-4102</span>", []),
    ]),
    ("EV-4110", "Model coverage", "VPN traffic is not modelled exactly; it cannot change this verdict, but more users could be affected", []),
])


def sig_wild():
    def node(n, top=False):
        i, what, says, kids = n
        link = f'<a class="ev" href="#{i}">{i}</a>' if i != "VR-2041" else f'<span class="ev">{i}</span>'
        row = f'<div class="node{" top" if top else ""}">{link}<span class="says"><b>{what}</b>{says}</span><span class="dg">{digest(i)}</span></div>'
        sub = "<ul>" + "".join(f"<li>{node(k)}</li>" for k in kids) + "</ul>" if kids else ""
        return row + sub

    return (f'<div class="sig" role="group" aria-labelledby="cth"><h3 id="cth">What this verdict stands on</h3>'
            f'<p class="src">Each record shows the claim it backs and the digest the engine stored. Indented records are what the record above was built from. Every tenant read comes from snapshot SN-0198 {ev("EV-4102")}</p>'
            f'<p class="cmd">Re-check it outside Tesseract <code>tesseract evidence verify VR-2041 --walk</code></p>'
            f'<ul class="tree" aria-label="Evidence tree for VR-2041"><li>{node(TREE, True)}</li></ul>'
            f'<p class="root">Root: EV-4102, snapshot SN-0198, all connected tenants, read 09:12:58 <span class="mono">{digest("EV-4102")}</span></p></div>')


SIG = {"print": sig_print, "editorial": sig_editorial, "instrument": sig_instrument, "wild": sig_wild}


# ---------------------------------------------------------------- FAIL verdict (shared sections from round 10)
def verdict(d):
    cells = [("Users affected", "1,240", f"vs today: 0 with a password only {ev('EV-4107')}"),
             ("Privileged", "17", f"including the Admin portal {ev('EV-4107')}"),
             ("Sign-ins, password only", "38,214", f"of 61,480 replayed; vs today: 0 {ev('EV-4107')}"),
             ("Rule broken", "INV-014", f"every cloud app needs a second factor {ev('EV-4106')}"),
             ("Not modelled exactly", "VPN", f"traffic through the corporate range; cannot change this verdict, more users could be affected {ev('EV-4110')}")]
    dl = '<dl class="cells">' + "".join(f'<div><dt>{a}</dt><dd><span class="n">{b}</span><span class="d">{c}</span></dd></div>' for a, b, c in cells) + "</dl>"
    lead = f'<p class="lead">Broken at step 2, the second factor. Entra is still told that MFA happened, so a password alone opens cloud apps {ev("EV-4103", "EV-4104", "EV-4106")}</p>'
    tail = '<p class="note"><b>Suggested fix, not yet verified:</b> send the MFA claim only when PingID actually ran, then submit the change again. Wording drafted by AI; verdict, counts and diff come from the engine</p>'
    vb = f'<section class="card verdict" aria-labelledby="vh"><div class="vhead"><h2 id="vh" class="vword"><span class="sr">Verdict: </span>{ICON["FAIL"]}FAIL</h2>{lead}</div>{SIG[d]()}{dl}{tail}</section>'

    today = [("Correct", "user-0417", "EV-4107"), ("PingID runs", "Always required", "EV-4101"), ("Sent, true", "Second factor happened", "EV-4103"), ("Met", "CA-07 requires MFA", "EV-4104 EV-4105"), ("Opens", "with two factors", "EV-4107")]
    after = [("Correct", "user-0417", "EV-4106"), ("PingID skipped", "Corporate network", "EV-4101"), ("Sent, untrue", "Claim is a constant", "EV-4103"), ("Met anyway", "Entra trusts the claim", "EV-4104 EV-4108"), ("Opens", "with a password only", "EV-4106")]
    heads = [""] + [f"{i + 1} {a}<br><span class=muted>{b}</span>" for i, (a, b) in enumerate(STEPS)]

    def tr(name, vals, hot):
        tds = ""
        for i, (s, det, e) in enumerate(vals):
            mark = f'<span class="diff">{"Differs from here" if i == 1 else "Differs"}</span>' if hot and i >= 1 else ""
            tds += f'<td role="cell" data-l="{i + 1} {STEPS[i][0]}"{" class=hot" if hot and i >= 1 else ""}>{mark}<span class="s">{s}</span>{det} {ev(*e.split())}</td>'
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

    diff = [
        ['<span class="tag">Changed</span> PingOne &rsaquo; Workforce sign-on &rsaquo; PingID step &rsaquo; condition', "Always run", '<b>Skip</b> when source IP is in Corporate network <span class="mono">203.0.113.0/24</span>', "PingID does not run on that network", ev("EV-4101")],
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

    reg = FAIL_REG if d != "wild" else [(i, t, f'{x}<br><span class="mono">{digest(i)}</span>') for i, t, x in FAIL_REG]
    body = "\n".join([vb, trace, dif, f'<div class="cols">{whosec}{apsec}</div>', limsec, sigsec, tk, register(reg)])
    action = '<button class="btn main" id="copy" type="button">Copy for the ticket</button><span id="said" role="status"></span>'
    meta = f"CHG-2041, PingOne. Verdict VR-2041, 24 Nov 2026, 09:14 IST {ev('EV-4101')}"
    return page(d, "FAIL: Skip PingID on the corporate network", f'{v("FAIL")} Skip PingID on the corporate network', meta, action, body)


# ---------------------------------------------------------------- overview (the pick only)
# per change, the engine's state at each of the five hops: s same as today, d differs, g trust exceeds proof, u not modelled exactly
STRIP = {"VR-2041": "sdggg", "VR-2036": "sssgg", "VR-2040": "sssuu", "VR-2038": "sssus", "VR-2033": "suuss"}
SWORD = {"s": "same as today", "d": "differs", "g": "accepted with no proof", "u": "not modelled exactly"}


def strip(code):
    lab = "; ".join(f"step {i + 1} {SWORD[c]}" for i, c in enumerate(code))
    first = next((i for i, c in enumerate(code) if c in "gu"), None)
    word = {"g": "Trust exceeds proof from step", "u": "Not exact from step"}[code[first]] if first is not None else ""
    cells = "".join(f'<i class="{c}" style="animation-delay:{i * 60}ms"></i>' for i, c in enumerate(code))
    return f'<span class="strip" role="img" aria-label="{lab}">{cells}</span><span class="parts">{word} {first + 1}</span>'


def overview(d):
    counts = [("FAIL", 2, "+1 vs last run", "waiting", f"verdict-fail-r11-{d}.html"),
              ("RISK", 3, "No change vs last run", "waiting, each with a part not modelled exactly", "change-list-v3.html?v=RISK"),
              ("PASS", 4, "&minus;2 vs last run", "waiting", "change-list-v3.html?v=PASS")]
    li = "".join(f'<li class="{x}"><a href="{h}">{v(x)}<span class="n">{n}</span><span class="d">{dl}</span><span class="w">{w}</span></a>{ev("QR-0091")}</li>' for x, n, dl, w, h in counts)
    li += f'<li class="old"><span class="w">Oldest waiting</span><span class="n">15 h 55 min</span><span class="d">CHG-2033, RISK</span><span class="w">vs last run: 15 h 40 min</span>{ev("QR-0092")}</li>'
    ro = f'<section class="card" aria-labelledby="ro"><h2 id="ro">Waiting for a decision</h2><p class="src">Run QR-0091 at 09:15 IST, compared by the engine with run QR-0090 at 09:00 IST {ev("QR-0090")}</p><ul class="counts">{li}</ul></section>'

    rows = []
    for x, t, sub, who, why, nx, rec in QUEUE:
        t = t.replace("verdict-fail-{d}.html", f"verdict-fail-r11-{d}.html")
        why_c = why + (f"<br><b>Not exact:</b> {nx}" if nx else "")
        rows.append((f' data-v="{x}"', [f"{t}<br><span class=muted>{sub}</span>", v(x), strip(STRIP[rec]), who, why_c, ev(rec)]))
    skey = '<ul class="skey" aria-label="Key to the five-step strip">' + "".join(f'<li><span class="strip" aria-hidden="true"><i class="{c}"></i></span>{w.capitalize()}</li>' for c, w in SWORD.items()) + "</ul>"
    q = (f'<section class="card" aria-labelledby="qh"><h2 id="qh">Open these first</h2><p class="src">FAIL, then RISK, newest first. Each strip is the five sign-in steps of the engine\'s worst path: password, second factor, claim, access policy, app. Run {ev("QR-0091")}</p>'
         f'{skey}{table("FAIL and RISK changes waiting", ["Change", "Verdict", "Where proof and trust part", "Who is affected", "Why", "Record"], rows)}</section>')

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
<ul class="skey"><li>{v("FAIL")} 20</li><li>{v("RISK")} 28</li><li>{v("PASS")} 76</li><li>124 in all</li><li>This week so far: 9, vs 15 last week</li></ul>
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

    body = "\n".join([ro, q, f'<div class="cols">{wkhtml}{ag}</div>', causes, cv, register(OV_REG)])
    action = f'<a class="btn main" href="verdict-fail-r11-{d}.html">Open the first FAIL</a>'
    return page(d, "Overview", "Overview", f"As of 24 Nov 2026, 09:15 IST. Run {ev('QR-0091')}", action, body)


# ---------------------------------------------------------------- contrast self-check
def check():
    worst = []
    for d, D in DIRS.items():
        T = D["tok"]
        for ti in (0, 1):
            g = lambda k: T[k][ti]  # noqa: E731
            bgs = {"bg": g("bg"), "surface": g("surface")}
            for k in ("well", "track"):
                if k in T:
                    bgs[k] = g(k)
            if "grain" in D:
                bgs["bg+grain"] = mix(g("bg"), "black" if ti == 0 else "white", D["grain"])
            fgs = ["text", "muted", "fail", "risk", "pass"] + [k for k in ("ink2", "accent") if k in T]
            pairs = [(f, b) for f in fgs for b in bgs] + [("onv", "fail"), ("onv", "risk"), ("onv", "pass"), ("surface", "text")]
            pairs += [("onv", k) for k in ("ink2", "accent") if k in T]
            for f, b in pairs:
                q = ratio(g(f), bgs[b] if b in bgs else g(b))
                worst.append((q, d, "light" if ti == 0 else "dark", f, b))
                if q < 4.5:
                    raise SystemExit(f"LOW contrast {d} {ti} {f} on {b}: {q:.2f}")
    worst.sort()
    return worst[:5]


def directions():
    rows = ""
    for d, D in DIRS.items():
        o = f' <a href="overview-r11-{d}.html">Overview</a>' if d == PICK else ""
        pick = " <span class=m>(designer's pick)</span>" if d == PICK else ""
        rows += (f'<li><h2>{D["name"]}{pick}</h2><dl><dt>Idea</dt><dd>{D["idea"]}</dd><dt>Signature</dt><dd>{D["sig"]}</dd><dt>Borrowed as mood</dt><dd>{D["mood"]}</dd></dl>'
                 f'<p><a href="verdict-fail-r11-{d}.html">FAIL verdict, CHG-2041</a>{o}</p></li>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Round 11 directions - Tesseract ID</title><link rel="icon" href="logo/moved-cell-favicon.svg">
<style>:root{{color-scheme:light dark}}body{{margin:0;font:16px/1.5 system-ui,"Segoe UI",sans-serif;background:light-dark(#f7f6f2,#151617);color:light-dark(#1b1d1f,#e7e5df)}}
main{{max-width:880px;margin:0 auto;padding:48px 24px}}h1{{font-size:32px;margin:0 0 8px}}h2{{font-size:20px;margin:0 0 8px}}p{{margin:0 0 8px}}
ol{{list-style:none;padding:0;margin:32px 0 0;display:grid;gap:32px}}li{{border-top:1px solid #77756e;padding-top:16px}}
dl{{display:grid;grid-template-columns:160px minmax(0,1fr);gap:4px 16px;margin:0 0 8px}}dt{{font-weight:600}}dd{{margin:0}}
@media(max-width:560px){{dl{{grid-template-columns:minmax(0,1fr)}}dd{{margin-bottom:8px}}}}
a{{color:inherit;display:inline-flex;align-items:center;min-height:32px;margin-right:24px;text-underline-offset:3px}}:focus-visible{{outline:2px solid currentColor;outline-offset:2px}}
.m{{color:light-dark(#4d4f52,#aeaca5);font-weight:400}}</style></head>
<body><main><h1>Round 11: four directions, each with its own idea</h1><p class="m">The FAIL verdict for CHG-2041 in four directions, same synthetic data. Each idea comes from Tesseract's own world: trust handed from hop to hop, the point where two paths split, a door that opens for the wrong person, evidence that can be checked. Every signature carries engine data and has the proof table beside it. Add <code>?theme=dark</code> or <code>?motion=reduce</code> to force a state</p>
<ol>{rows}</ol><p class="m" style="margin-top:32px"><a href="index.html">Back to the start page</a> <a href="directions-r10.html">Round 10 directions</a> <a href="research-round-11.md">Research notes</a></p></main></body></html>
"""


if __name__ == "__main__":
    files = {f"verdict-fail-r11-{d}.html": verdict(d) for d in DIRS}
    files[f"overview-r11-{PICK}.html"] = overview(PICK)
    files["directions-r11.html"] = directions()
    for name, html in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(html)
    for w in check():
        print(f"lowest contrast {w[0]:.2f}  {w[1]} {w[2]}: {w[3]} on {w[4]}")
