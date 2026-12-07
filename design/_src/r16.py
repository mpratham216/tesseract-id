# Round 16 (TES-19): one look everywhere. Puts round 14b's palette, round mark (Inside out, once) and favicon on the console pages,
# and writes TOKENS-r16.md. Run after r14.py: python design/_src/r16.py. Safe to run again (it replaces what it wrote before).
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r14 import EDGE, EDGE_DARK, GOLD, LAMP, OUT, SKY, SMALL, TOK, mark, motion_css, ratio  # noqa: E402

# Console tokens: round 14b's neutrals. Verdict colours stay distinct (icon + word always carry the meaning); their tints are quiet.
PAL = {
    "surface": TOK["surface"], "text": TOK["text"], "text-muted": TOK["muted"], "line": TOK["line"], "control": TOK["control"],
    "verdict-fail": TOK["fail"], "verdict-fail-bg": ("#fbeceb", "#2e1a19"),
    "verdict-risk": TOK["risk"], "verdict-risk-bg": ("#fbf1e3", "#2b2316"),
    "verdict-pass": TOK["pass"], "verdict-pass-bg": ("#e9f3ec", "#17261c"),
}


def check():
    """Text 4.5:1 on surface and on its own tint, both themes; controls 3:1. Sunken is text mixed 4 % into surface."""
    low = {}
    for t in (0, 1):
        s = PAL["surface"][t]
        sunk = "#" + "".join(f"{round(int(PAL['text'][t][i:i + 2], 16) * .04 + int(s[i:i + 2], 16) * .96):02x}" for i in (1, 3, 5))
        for k in ("text", "text-muted"):
            low[k] = min(low.get(k, 99), ratio(PAL[k][t], s), ratio(PAL[k][t], sunk))
        for v in ("fail", "risk", "pass"):
            k = f"verdict-{v}"
            low[k] = min(low.get(k, 99), ratio(PAL[k][t], s), ratio(PAL[k][t], PAL[k + "-bg"][t]), ratio(PAL["text"][t], PAL[k + "-bg"][t]))
        low["control"] = min(low.get("control", 99), ratio(PAL["control"][t], s), ratio(PAL["control"][t], sunk))
    for k, v in low.items():
        assert v >= (3 if k == "control" else 4.5), f"{k} {v:.2f}"
    return low


def css():
    p = os.path.join(OUT, "v3.css")
    s = open(p, encoding="utf-8").read()
    for k, (a, b) in PAL.items():
        s, n = re.subn(rf"--{k}:light-dark\([^)]*\)", f"--{k}:light-dark({a},{b})", s, count=1)
        assert n == 1, k
    s = re.sub(r"--accent:light-dark\([^)]*\)", "--accent:var(--text)", s, count=1)  # links and controls in ink; the warm accent is the mark's alone
    s = s.replace("/* Tesseract ID v3:", "/* Tesseract ID console (round 16: round 14b look):", 1)
    # the old square mark and its 6 s loop go; the round mark plays Inside out once (rules from r14.py)
    s = re.sub(r"\n\.mk\.mv \*\{animation:6s.*\Z", "\n", s, flags=re.S)
    s = s.replace(".mk.mv *{animation:none!important}", "")
    s = s.replace(".brand .mk{width:18px;height:18px}", ".brand .r14{width:18px;height:18px}")
    s = re.sub(r"\n/\* r16 mark \*/.*?/\* /r16 mark \*/", "", s, flags=re.S)
    s = s.rstrip("\n") + (f"\n/* r16 mark */.brand .r14{{border-radius:50%;--mk-edge:light-dark({EDGE},{EDGE_DARK})}}{motion_css()}"
                          "[data-hidden] .r14 *{animation-play-state:paused}/* /r16 mark */\n")
    open(p, "w", encoding="utf-8", newline="\n").write(s)


def js():
    p = os.path.join(OUT, "v3.js")
    s = open(p, encoding="utf-8").read()
    m = mark("hd", SMALL, 24, opt="A")
    assert "'" not in m  # it goes inside a single-quoted JS string
    s, n = re.subn(r'(<span class="brand" role="img" aria-label="Tesseract ID">)<svg class="(?:mk|r14)[^"]*".*?</svg>(<svg class="nm")',
                   lambda x: x.group(1) + m + x.group(2), s, count=1, flags=re.S)
    assert n == 1
    s = s.replace("sign-in-v3.html?state=signed-out", "sign-in-r14.html?state=signed-out")
    # the theme switch is a sun or moon icon (the theme you switch to), named for screen readers and in a tooltip
    s = s.replace("b.innerHTML=(t==='dark'?'Light':'Dark')+'<span class=\"o\"> theme</span>';b.setAttribute('aria-label',t==='dark'?'Light theme':'Dark theme');",
                  "b.innerHTML=t==='dark'?SUN:MOON;b.setAttribute('aria-label',t==='dark'?'Switch to light theme':'Switch to dark theme');b.title=b.getAttribute('aria-label');")
    if "var SUN=" not in s:
        s = s.replace("function theme(t){", f"var SUN='{SUN}',MOON='{MOON}';function theme(t){{", 1)
    if "/* r16: the round mark plays once */" not in s:
        s = s.replace("document.addEventListener('visibilitychange'",
                      "/* r16: the round mark plays once */var mk=document.querySelector('.brand .r14');if(mk)requestAnimationFrame(function(){mk.classList.add('play')});\n"
                      "document.addEventListener('visibilitychange'", 1)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


# 18 px, drawn in currentColor; no CSS needed
MOON = '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path d="M15.5 12.6A6.5 6.5 0 0 1 7.4 4.5 6.5 6.5 0 1 0 15.5 12.6Z" fill="currentColor"/></svg>'
SUN = ('<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round">'
       '<circle cx="10" cy="10" r="3.6"/><path d="M10 1.5V4M10 16V18.5M1.5 10H4M16 10H18.5M4 4L5.8 5.8M14.2 14.2L16 16M4 16L5.8 14.2M14.2 5.8L16 4"/></svg>')


def favicons():
    for p in glob.glob(os.path.join(OUT, "*.html")):
        s = open(p, encoding="utf-8").read()
        t = re.sub(r'<link rel="icon" href="logo/[^"]*">', '<link rel="icon" href="logo/tesseract-favicon.svg">', s)
        t = t.replace("sign-in-v3.html", "sign-in-r14.html")
        if t != s:
            open(p, "w", encoding="utf-8", newline="\n").write(t)


def tokens():
    it = [f"--{k}: light-dark({a}, {b});" for k, (a, b) in PAL.items()]
    rows = "\n".join("  " + " ".join(it[i:i + 2]) for i in range(0, len(it), 2))
    return f"""# Tokens, round 16 (the round 14b look)
Light and dark from one set; `color-scheme: light dark` picks the side. Text is 4.5:1 or more, controls 3:1, both themes.
```css
:root {{ color-scheme: light dark;
  --bg: light-dark({TOK['bg'][0]}, {TOK['bg'][1]}); --sunken: light-dark({TOK['sunken'][0]}, {TOK['sunken'][1]});
{rows}
  --focus: var(--text);
  /* the one warm accent: only the mark's sky cell and its light, never text, buttons, borders or bars */
  --accent-sky: {SKY}; --accent-gold: {GOLD}; --accent-lamp: {LAMP};
  --mark-edge: light-dark({EDGE}, {EDGE_DARK});
  --hero: radial-gradient(130% 90% at 30% 0%, light-dark({TOK['hero0'][0]}, {TOK['hero0'][1]}), light-dark({TOK['hero1'][0]}, {TOK['hero1'][1]}) 55%, light-dark({TOK['hero2'][0]}, {TOK['hero2'][1]})); /* sign-in left pane only */
}}
```
Assets: `logo/tesseract-mark-{{light,dark,mono}}.svg`, `logo/tesseract-favicon.svg`. Motion: Inside out, 1.5 s once, Calm easing (.45,0,.55,1); none under reduced motion.
"""


if __name__ == "__main__":
    low = check()
    css()
    js()
    favicons()
    with open(os.path.join(OUT, "TOKENS-r16.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(tokens())
    print("lowest contrast:", ", ".join(f"{k} {v:.2f}" for k, v in low.items()))
