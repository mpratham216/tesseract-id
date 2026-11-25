# Design round 5 brief (TES-19): the moving logo
PO, 2026-11-25: likes **Moved cell** (1st) and **One bar** (3rd, the name). Combine them and animate. The tesseract must always be moving, coming inwards and outwards. **Navigation collapsed:** the moving tesseract alone. **Opened:** the moving tesseract plus "Tesseract ID" in the One bar lettering. PO also **approved the v3 look** for now; pages will be improved later.

## Build
1. `design/logo-motion.html`: the mark as one inline SVG, animated, in two versions side by side so the PO can choose:
   - **Breathe:** the inner cell comes forward and goes back; the four sides follow it, so it reads as depth and not as a square changing size.
   - **Inside out:** the inner cell grows to become the outer frame while a new inner cell appears, without a jump at the loop: how a turning tesseract really looks.
   Dials: speed, depth, offset ("Move"), pause between cycles, easing. "Copy settings" as before. Default: slow and calm (about 4 to 6 s a cycle); the copied number must equal what is drawn.
2. The combined logo: mark plus One bar name, aligned to one grid; heights 24, 32 and 48 px; light and dark; one ink. Try whether the bar of the name can share the mark's top edge. Check the name still reads "Tesseract ID" and that the mark and the pi-like TT are not both shouting.
3. Put it in `verdict-fail-v3.html`: collapsed 56 px rail (mark only), open 200 px rail (mark and name), phone header, browser tab (a still SVG favicon). Opening and closing must move smoothly between the two, with no jump in the running animation.
4. Still frame for 16 px, print and favicon.

## Rules
- It moves for longer than 5 seconds beside content, so WCAG 2.2.2 needs a way to stop it: a small, remembered "Pause motion" control, and `prefers-reduced-motion` shows the still. Pause when the tab is hidden. Nothing else on a verdict screen may move at the same time except the state element.
- No script for the motion itself if SVG/CSS can do it. It must work under the console's CSP (`default-src 'self'`, no inline styles or scripts in the final build): say what the build must do differently from this static page. No filter, blur or glow; only cheap properties; state the CPU cost you measured or UNVERIFIED.
- Test at 16 px that no frame looks like a target, a camera shutter closing or a loading spinner; say if any does. It must not look like "loading".
- Only `design/`; keep old files; headless Chrome at 1440 and 390 px, both themes, frames captured at 5 points of the cycle into one PNG strip; a short README note. Commit `design(tes-19): moving logo`; no push. **This machine is low on memory: never run two browsers at once, and close each.** At most about 45 tool calls. Hand back in under 25 lines: which version you recommend and why.
