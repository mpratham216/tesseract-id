# Design round 4 brief (TES-19)
PO, 2026-11-25: take UI/UX and logo inspiration from @buildwithomar. Read `research-round-4.md` first. The PO likes none of the logos so far. Learn the method; copy nothing of his (his dashed isometric glass cube and dot orb are his).

## Part A: the console look
1. `verdict-fail-v3.html`: the FAIL screen, left navigation, same content and facts as v2. Remove every generic-AI fault; one type scale, one card style at most (prefer none), grouped hierarchy with the main action at the top, flat technical navigation in cells, raw evidence folded. Keep: verdict shapes with words, evidence dock, lanes as a table, graphs titled by their question, no counting in the browser.
2. **Tuning panel** on that page (clearly a design tool, hidden when printing): sliders for density, type scale, corner radius, line weight, contrast of surfaces; a choice of three accents that are not violet and not a verdict colour; light or dark. A "Copy settings" button gives the numbers as text. Every setting must keep text contrast at 4.5:1 or say it does not.
3. A **state element** (small, inline SVG and CSS only): reading, simulating, proven, broken at a step, cannot say. Original. Meaningful as a still; `prefers-reduced-motion` shows the still.

## Part B: logo, one page `logo-round-4.html`, one ink, shown first **inside** the v3 header and as a browser tab, then alone
Six marks, two per direction:
- **Tesseract itself.** The old ban on cubes is lifted, but not a plain cube, a box icon or his dashed cube. A cube moved through time is our change.
- **The name as the logo.** A drawn "Tesseract ID" with one deliberate intervention, plus a short form for 16 px.
- **The state element as the mark.** A still of the proven state.
Each: 96, 24 and 16 px, light and dark, one line of meaning, and the honest worst reading. Cross out weak ones; do not pad to six if an idea is dead. Same tuning panel idea where it helps (weight, gap, size of the inner shape).

## Rules
Only `design/`; static HTML, no remote assets, synthetic data, system fonts. Keep old files. Verify in headless Chrome at 1440 and 390 px, both themes; say what is UNVERIFIED (trademark, likeness, other people's reactions). PNGs for the new pages. Commit each part on its own as `design(tes-19): ...`; no push, no PR. At most about 50 tool calls. Hand back in under 30 lines.
