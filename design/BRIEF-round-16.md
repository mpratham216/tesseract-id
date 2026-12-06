# Round 16: one look everywhere (round 14b), nothing else left

The PO decided (2026-12-07): the round 14b look is the only look. Every page in `design/` uses it, and every older round goes. Git keeps the history, so delete files instead of hiding them.

**The look (from `BRIEF-round-14b.md`, Decision):** the round tower mark (option A) with the Inside out motion played once in 1.5 s; quiet neutral greys with one restrained warm accent (mark and bright cell only); plain near-white / near-black surfaces in light and dark; only the sign-in left pane may carry a soft tint. All round 14 rules still apply (contrast 4.5:1 text, 3:1 mark, both themes, 16/32 px favicon, 1440 and 390 px).

**Keep and restyle** (one shared `v3.css` / `v3.js`, header mark and favicon from round 14b on every page): overview, changes, connections, connect a tool, wormhole, engine, FAIL / RISK / PASS verdicts, impact graph (the `-v3` pages), `sign-in-r14.html` (it now also carries the signed-out state; drop `sign-in-v3.html`), `verify-echo-r15.html`, and `logo-r14.html` cut down to option A only.

**Fix first: the sign-in intro glitches (PO, 2026-12-07).** `sign-in-r14.html?intro=1` must play smooth from the first frame to the sign-in form: no jump, flash, stutter or layout shift, and no snap where the rise hands over to the left pane. Find the cause before changing anything (for example animating layout properties instead of `transform` / `opacity`, a timer racing the animation, fonts or SVG loading mid-play, a hard cut between two elements). Keep the motion itself (rise up through the tower, Inside out once, 1.5 s, skip on any key or click, still under reduced motion). Prove it: frames at a steady interval across the whole intro in light and dark, and say in the hand-back what caused the glitch.

**Delete:** every other page (v1, v2, directions, editorial / instrument / print, round 10 to 13, `logo*.html` except `logo-r14.html`, `logo-motion.html`), their PNGs, every logo SVG that is not round 14b, `_src` scripts for deleted rounds, and old briefs and research notes (keep `README.md`, `BRAND-story.md`, `BRIEF-round-14b.md`, `BRIEF-round-15.md`, this brief). `index.html` lists only what is left.

**Hand to the console:** export the final assets as `design/logo/tesseract-mark-{light,dark,mono}.svg` and `design/logo/tesseract-favicon.svg`, plus `design/TOKENS-r16.md`: the palette (light and dark) and the accent as CSS custom properties, under 20 lines. ui-dev will put these into `web/` in a separate story.

**Deliver:** PNGs refreshed for the kept pages at 1440 light and dark. Commit on `tes-19-console-designs` with `design(tes-19): round 16, the round 14b look everywhere, older rounds removed` and push. Hand back in under 8 lines: what caused the intro glitch and how you fixed it, pages kept, files deleted (count), what is UNVERIFIED. End with `[r16-done]`.
