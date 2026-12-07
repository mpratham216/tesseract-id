# Round 15 (TES-19): the first real screen, VS-A1 echo. Hand Tesseract a snapshot; see what it read.
# Run: python design/_src/r15.py -> writes verify-echo-r15.html. Reuses round 14b's mark, palette and Inside out motion unchanged.
# The page only displays the echo (irVersion + counts, engine order); it never sums, ranks or scales a number.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r14 import BIG, HEAD_JS, OUT, ROOT, SMALL, WORD_H, check, mark, motion_css  # noqa: E402

# Synthetic: the contract's golden echo (contracts/ir/v0/golden/echo-full.json on tes-65-vs-a1-echo), keys in the engine's order.
ECHO = {"counts": {"authMethodPolicy": 1, "authStrength": 1, "caPolicy": 3, "device": 1, "domain": 2, "group": 1,
                   "groupMembership": 1, "namedLocation": 2, "roleAssignment": 1, "user": 2, "userAuthMethods": 1}, "irVersion": "0.1"}
# Display names for the IR's EntityType enum; an unknown key is shown as the key alone.
LABEL = {"authMethodPolicy": "Authentication method policy", "authStrength": "Authentication strength", "caPolicy": "Conditional access policy",
         "device": "Device", "domain": "Domain", "group": "Group", "groupMembership": "Group membership", "namedLocation": "Named location",
         "roleAssignment": "Role assignment", "user": "User", "userAuthMethods": "User authentication methods"}

CSS = """
*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--text);font:var(--t1)/1.45 "Segoe UI Variable Text","Segoe UI",system-ui,sans-serif}
h1,h2,h3,p,ol,dl{margin:0}h1{font-size:var(--t3);font-weight:600;line-height:1.15}h2{font-size:var(--t2);font-weight:600}h2:focus,h1:focus{outline:none}
a{color:var(--text)}:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:var(--surface);padding:8px;z-index:9}
.mono{font-family:"Cascadia Mono",Consolas,monospace;font-size:var(--t0);overflow-wrap:anywhere}
.demo{display:flex;flex-wrap:wrap;align-items:stretch;min-height:40px;background:var(--sunken);border-bottom:var(--rule);font-size:var(--t0);color:var(--muted)}
.demo .dn{display:flex;align-items:center;padding:0 16px;font-weight:700}.demo .sp{flex:1}
.demo label{display:flex;align-items:center;gap:8px;padding:0 8px 0 16px;border-left:var(--rule)}
.demo select{font:inherit;min-height:32px;padding:2px 6px;background:var(--surface);color:var(--text);border:1px solid var(--control)}
.demo button{font:inherit;min-height:40px;padding:0 14px;background:none;color:var(--text);border:0;border-left:var(--rule);cursor:pointer}.demo button:hover{text-decoration:underline}.demo :focus-visible{outline-offset:-3px}
#motion svg{display:block;fill:currentColor}#theme{min-width:44px;display:grid;place-items:center}#theme svg{display:block;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}#theme .moon path{fill:currentColor;stroke:none}#theme .sun,[data-theme=dark] #theme .moon{display:none}[data-theme=dark] #theme .sun{display:inline}#motion .play,[data-still] #motion .pause{display:none}[data-still] #motion .play{display:block}
.top{display:flex;align-items:center;gap:12px;min-height:56px;padding:0 24px;background:var(--surface);border-bottom:var(--rule)}
.top .r14{width:32px;height:32px;border-radius:50%}.top .nm{width:150px;height:25px;display:block}.top .here{padding-left:12px;border-left:var(--rule);font-weight:600}
main{max-width:1180px;margin:0 auto;padding:28px 24px 56px;display:grid;gap:20px}
.steps{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:4px 24px;font-size:var(--t0);color:var(--muted)}
.steps li{display:flex;align-items:center;gap:8px}.steps b{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;border:1px solid var(--control);font-weight:600}
.steps .now{color:var(--text);font-weight:600}.steps .now b{background:var(--text);color:var(--surface);border-color:var(--text)}
.lede{color:var(--muted);max-width:68ch}
.work{display:grid;grid-template-columns:minmax(0,380px) minmax(0,1fr);gap:24px;align-items:start}
.card{background:var(--surface);border:var(--rule);padding:20px 22px}
/* the hand-in: a round opening, the tower you hand the state into */
.drop{display:grid;justify-items:center;gap:10px;text-align:center;padding:26px 16px 22px;border:1px dashed var(--control);border-radius:4px;cursor:pointer}
.drop:hover,.drop.over{background:var(--sunken)}.drop:focus-within{outline:3px solid var(--focus);outline-offset:2px}
.drop input{position:absolute;opacity:0;width:1px;height:1px}
.drop .r14{width:104px;height:104px;border-radius:50%;box-shadow:0 10px 26px -16px rgba(0,0,0,.45)}
.drop strong{font-size:var(--t2);font-weight:600}.drop .fine{font-size:var(--t0);color:var(--muted);max-width:34ch}
.drop .pick{display:inline-flex;align-items:center;min-height:36px;padding:0 14px;border:1px solid var(--control);background:var(--surface)}
[aria-disabled=true] .drop,.drop.off{cursor:not-allowed;opacity:.7}
.chosen{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;align-items:center;margin-top:14px;padding:10px 12px;border:var(--rule);background:var(--bg)}
.chosen svg{grid-row:span 2;width:22px;height:28px;fill:none;stroke:var(--muted);stroke-width:1.5}.chosen .mono{font-size:var(--t1);color:var(--text)}.chosen .sz{font-size:var(--t0);color:var(--muted)}
.btn{font:inherit;min-height:44px;padding:4px 16px;background:var(--surface);color:var(--text);border:1px solid var(--control);border-radius:2px;cursor:pointer}
.btn:hover{text-decoration:underline}.main{font-weight:700;background:var(--text);color:var(--surface);border-color:var(--text)}
.btn[aria-disabled=true]{cursor:not-allowed;background:var(--surface);color:var(--muted);border:1px dashed var(--control);text-decoration:none}
.acts{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}.acts .main{flex:1}.prob .acts .main{flex:none}
.wait{height:2px;margin-top:12px;background:var(--line);overflow:hidden}.wait i{display:block;width:30%;height:100%;background:var(--text);animation:sweep 1.4s cubic-bezier(.45,0,.55,1) infinite}
@keyframes sweep{from{transform:translateX(-100%)}to{transform:translateX(340%)}}
@media(prefers-reduced-motion:reduce){.wait i{animation:none;width:100%;opacity:.35}}[data-still] .wait i{animation:none;width:100%;opacity:.35}
#status{margin-top:12px;font-size:var(--t0);color:var(--muted);min-height:1.45em}
/* the reply side */
.reply{min-height:420px;display:grid;align-content:start;gap:14px}
.empty{display:grid;gap:8px;color:var(--muted);max-width:52ch}.empty h2{color:var(--text)}
.ghost{list-style:none;padding:0;margin-top:6px;display:grid;gap:0;border-top:1px dashed var(--line)}.ghost li{height:33px;border-bottom:1px dashed var(--line)}
.head{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:6px 16px}
.meta{display:grid;grid-template-columns:auto 1fr;gap:4px 18px;font-size:var(--t0)}.meta dt{color:var(--muted)}.meta dd{margin:0}.meta .v{font-size:var(--t1);font-weight:600}
table{border-collapse:collapse;width:100%}caption{text-align:left;font-size:var(--t0);color:var(--muted);padding-bottom:6px}
th,td{text-align:left;padding:6px 10px 6px 0;border-bottom:var(--rule);vertical-align:baseline}thead th{font-size:var(--t0);color:var(--muted);font-weight:600;border-bottom:1px solid var(--control)}
tbody th{font-weight:400}tbody th .mono{margin-left:10px;color:var(--muted)}td.n,th.n{text-align:right;padding-right:0;font-variant-numeric:tabular-nums}td.n{font-size:var(--t2);font-weight:600}
.note{font-size:var(--t0);color:var(--muted);max-width:68ch}
/* errors: neutral, never a verdict colour */
.prob{display:grid;gap:8px;border-left:3px solid var(--text);padding:2px 0 2px 14px}
.prob .hd{display:flex;align-items:center;gap:10px}.prob svg{width:24px;height:24px;flex:none;fill:none;stroke:currentColor;stroke-width:1.8}
.prob .code{font-size:var(--t0);color:var(--muted)}
@media(max-width:900px){.work{grid-template-columns:minmax(0,1fr)}.reply{min-height:0}main{padding:20px 16px 40px}.top{padding:0 16px}.top .nm{width:120px;height:20px}}
@media(max-width:600px){.demo .dn{flex-basis:100%;min-height:32px;border-bottom:var(--rule)}.demo label{border-left:0}}
"""

ICON_FILE = '<svg viewBox="0 0 22 28" aria-hidden="true"><path d="M2 1H14L20 7V27H2Z M14 1V7H20"/></svg>'
ICON_STOP = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 6.5V13.5M12 16.5V17.5"/></svg>'

# (state, heading, body, status code shown as returned, actions)
PROBLEMS = [
    ("too-big", "This file is too big to read", "Tesseract reads at most 4 MiB in one snapshot. The engine was not called and nothing was stored.",
     "413 Payload Too Large", [("choose", "Choose another file", True)]),
    ("invalid", "This is not an Identity IR v0 snapshot", "Tesseract checked the file and could not read it as a snapshot. The engine was not called and nothing was stored. "
     "Export the snapshot again, or check it against the IR v0 snapshot schema.", "400 Bad Request", [("choose", "Choose another file", True)]),
    ("unreachable", "The engine did not reply", "Your file was not read and nothing was stored. This is on Tesseract's side, not your file. Try again in a moment; "
     "if it keeps happening, the engine may be down.", "502 Bad Gateway", [("again", "Send again", True), ("choose", "Choose another file", False)]),
    ("bad-reply", "The reply could not be shown", "A reply came back, but it was not a snapshot echo, so nothing is shown rather than something wrong. "
     "Nothing was stored. Try again; if it repeats, report it with the time.", "200 OK, body is not an echo", [("again", "Send again", True), ("choose", "Choose another file", False)]),
]


def rows():
    return "".join(f'<tr><th scope="row">{LABEL.get(k, "")}<span class="mono">{k}</span></th><td class="n">{v}</td></tr>' for k, v in ECHO["counts"].items())


def problem(s, h, body, code, acts):
    b = "".join(f'<button type="button" class="btn{" main" if m else ""}" data-do="{a}">{t}</button>' for a, t, m in acts)
    return (f'<div class="prob" data-show="{s}" hidden><div class="hd">{ICON_STOP}<h2 tabindex="-1">{h}</h2></div><p>{body}</p>'
            f'<p class="code">Platform replied <span class="mono">{code}</span></p><div class="acts">{b}</div></div>')


JS = """
(function(){var r=document.documentElement,$=function(s){return document.querySelector(s)},all=function(s){return document.querySelectorAll(s)},
inp=$('#f'),send=$('#send'),st=$('#status'),demo={name:'lab-tenant-a.snapshot.json',size:18406},big={name:'lab-tenant-a.full-export.json',size:6291456},file=null,tm=0;
var SAY={idle:'',chosen:'File chosen, not sent yet.',sending:'Sending. Waiting for the engine to reply.',result:'Reply received: the engine read the snapshot.'};
function bytes(n){return n.toLocaleString('en-GB')+' bytes'}
function show(s,move){
 clearTimeout(tm);r.dataset.state=s;var err=!(s in SAY),busy=s==='sending';
 if(s==='too-big'&&(!file||file.size<=4194304))file=big;if(s!=='idle'&&!file)file=demo;
 $('#chosen').hidden=s==='idle';$('#fn').textContent=file?file.name:'';$('#fs').textContent=file?bytes(file.size)+(s==='chosen'?', chosen in this browser, not sent':s==='result'?', sent and read':''):'';
 [].forEach.call(all('[data-show]'),function(e){e.hidden=e.dataset.show.split(' ').indexOf(s)<0});
 $('#pane').setAttribute('aria-disabled',busy);inp.disabled=busy;$('.drop').classList.toggle('off',busy);
 send.setAttribute('aria-disabled',s!=='chosen');send.textContent=busy?'Sending\\u2026':'Send to Tesseract';
 $('#reply').setAttribute('aria-busy',busy);$('.wait').hidden=!busy;
 $('#fr').textContent=file?file.name:'';st.textContent=SAY[s]||'';
 var mk=$('.drop .r14');mk.classList.remove('play');if(s==='result'){void mk.offsetWidth;mk.classList.add('play')}
 var h=err?$('[data-show="'+s+'"] h2'):s==='result'?$('#res'):null;if(move&&h)h.focus();
 if(s==='sending'&&move)tm=setTimeout(function(){show(file.size>4194304?'too-big':'result',true)},1400);
}
inp.onchange=function(){if(inp.files[0]){file=inp.files[0];show('chosen',false)}};
var d=$('.drop');['dragenter','dragover'].forEach(function(e){d.addEventListener(e,function(v){v.preventDefault();d.classList.add('over')})});
['dragleave','drop'].forEach(function(e){d.addEventListener(e,function(){d.classList.remove('over')})});
d.addEventListener('drop',function(v){v.preventDefault();if(r.dataset.state!=='sending'&&v.dataTransfer.files[0]){file=v.dataTransfer.files[0];show('chosen',false)}});
send.onclick=function(){if(send.getAttribute('aria-disabled')!=='true')show('sending',true)};
[].forEach.call(all('[data-do]'),function(b){b.onclick=function(){if(b.dataset.do==='again')show('sending',true);else{show('idle',false);inp.click()}}});
$('#another').onclick=function(){file=null;show('idle',false);inp.focus()};
var pick=$('#pick');$('#show').onclick=function(){show(pick.value,true)};
$('#theme').onclick=function(){var t=r.dataset.theme==='dark'?'light':'dark';r.dataset.theme=t;try{localStorage.setItem('theme',t)}catch(e){}lab()};
$('#motion').onclick=function(){r.toggleAttribute('data-still');try{localStorage.setItem('motion',r.hasAttribute('data-still')?'off':'on')}catch(e){}lab()};
function lab(){var tl=r.dataset.theme==='dark'?'Switch to light theme':'Switch to dark theme';$('#theme').setAttribute('aria-label',tl);$('#theme').title=tl;var ml=r.hasAttribute('data-still')?'Play motion':'Stop motion';$('#motion').setAttribute('aria-label',ml);$('#motion').title=ml}
var q=new URLSearchParams(location.search).get('state'),ok=[].map.call(pick.options,function(o){return o.value});
if(ok.indexOf(q)<0)q='idle';pick.value=q;lab();show(q,false);})();
"""


def page():
    opts = [("idle", "Idle"), ("chosen", "File chosen"), ("sending", "Sending"), ("result", "Reply: what Tesseract read"),
            ("too-big", "Error: over 4 MiB (413)"), ("invalid", "Error: not a snapshot (400)"), ("unreachable", "Error: engine unreachable (5xx)"),
            ("bad-reply", "Error: reply is not an echo")]
    sel = "".join(f'<option value="{v}">{t}</option>' for v, t in opts)
    drop_mark = mark("hand", BIG, 104, opt="A")
    top_mark = mark("top", SMALL, 32, still=True)
    probs = "".join(problem(*p) for p in PROBLEMS)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Read a snapshot - Tesseract ID</title>
<link rel="icon" href="logo/tesseract-favicon.svg">
<script>{HEAD_JS}}})();</script>
<style>
{ROOT}
{motion_css()}
{CSS}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="demo"><span class="dn">Design only, round 15. Synthetic data</span><span class="sp"></span>
<label>Show state (demo)<select id="pick">{sel}</select></label><button id="show" type="button">Show</button>
<button id="motion" type="button"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path class="pause" d="M3 2H6.5V14H3ZM9.5 2H13V14H9.5Z"/><path class="play" d="M3 1.5L14 8L3 14.5Z"/></svg></button>
<button id="theme" type="button"><svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><g class="moon"><path d="M15.5 12.6A6.5 6.5 0 0 1 7.4 4.5 6.5 6.5 0 1 0 15.5 12.6Z"/></g><g class="sun"><circle cx="10" cy="10" r="3.6"/><path d="M10 1.5V4M10 16V18.5M1.5 10H4M16 10H18.5M4 4L5.8 5.8M14.2 14.2L16 16M4 16L5.8 14.2M14.2 5.8L16 4"/></g></svg></button></div>
<header class="top">{top_mark}{WORD_H}<span class="vh">Tesseract ID</span><span class="here">Verify</span></header>
<main id="main" tabindex="-1">
<ol class="steps" aria-label="Verification steps">
<li class="now" aria-current="step"><b>1</b>Read the tenant's state</li><li><b>2</b>Describe the change <span>(not built yet)</span></li><li><b>3</b>Simulate it <span>(not built yet)</span></li></ol>
<div><h1>Hand Tesseract a snapshot</h1>
<p class="lede">Tesseract reads the snapshot and tells you what it found. Nothing is checked or judged yet, and nothing is stored.</p></div>
<div class="work">
<section class="card" id="pane" aria-labelledby="hin">
<h2 id="hin" class="vh">Your snapshot</h2>
<label class="drop">{drop_mark}
<strong>Drop a snapshot here</strong><span class="fine">An Identity IR v0 snapshot, as JSON, up to 4 MiB</span>
<span class="pick">Choose file</span><input id="f" type="file" accept=".json,application/json"></label>
<div class="chosen" id="chosen" hidden>{ICON_FILE}<span class="mono" id="fn"></span><span class="sz" id="fs"></span></div>
<div class="acts"><button id="send" type="button" class="btn main" aria-disabled="true">Send to Tesseract</button></div>
<div class="wait" hidden><i></i></div>
<p id="status" role="status" aria-live="polite"></p>
</section>
<section class="card reply" id="reply" aria-labelledby="rh" aria-busy="false">
<div class="empty" data-show="idle chosen sending"><h2 id="rh">What Tesseract read</h2>
<p data-show="idle chosen">The engine's reply appears here: the IR version it read and a count for each entity type, as the engine returns them.</p>
<p data-show="sending">Waiting for the engine. This usually takes a few seconds.</p>
<ul class="ghost" aria-hidden="true">{"<li></li>" * 6}</ul></div>
<div data-show="result" hidden style="display:grid;gap:14px">
<div class="head"><h2 id="res" tabindex="-1">What Tesseract read</h2><span class="mono" id="fr"></span></div>
<dl class="meta"><dt>IR version</dt><dd class="v mono">{ECHO["irVersion"]}</dd>
<dt>Evidence id</dt><dd>None yet. This reply has no snapshot reference; it arrives in VS-A2.</dd></dl>
<table><caption>Entities read, by type, in the engine's order</caption>
<thead><tr><th scope="col">Entity type</th><th scope="col" class="n">Count</th></tr></thead><tbody>{rows()}</tbody></table>
<p class="note">Counts are the engine's, shown as returned. No change has been checked, so there is nothing to pass or fail yet.</p>
<div class="acts" style="margin-top:0"><button id="another" type="button" class="btn">Send another snapshot</button></div></div>
{probs}
</section>
</div>
</main>
<script>{JS}</script>
</body>
</html>
"""


if __name__ == "__main__":
    text = page()
    with open(os.path.join(OUT, "verify-echo-r15.html"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    assert json.dumps(list(ECHO["counts"])) == json.dumps(sorted(ECHO["counts"])), "engine order"  # the golden lists keys sorted
    print(f"wrote verify-echo-r15.html ({len(text) // 1024} KB); lowest contrast:", ", ".join(f"{k} {v:.2f}" for k, v in check().items()))
