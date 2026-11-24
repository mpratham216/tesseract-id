# Design round 3 brief (TES-19)

Product Owner, 2026-11-24. Spelling **Tesseract ID** is confirmed. The UI stack (PR #21) is approved.

## 1. Navigation moves to the LEFT
The right-side request in round 2 is withdrawn.
- Move it on all five round 2 screens, and give `impact-graph.html` the same navigation as `impact-graph-v2.html`.
- Full-height rail at the left edge; product mark and name at its top. Expanded, collapsed and phone (Menu button) as now.
- Tab order: skip links, header, navigation, main, evidence.
- The evidence register may stay a bottom dock. Compare it once with a right-hand panel on the FAIL screen and recommend one.
- Make the shared change once (one template or script in the scratchpad), not by hand in six files.

## 2. Logo, second round
Read `research-logo.md`. Round 1 concepts (Overlap, Shift, Ties) did not settle it.
- Start wide: about 12 small black sketches on one page, grouped by idea, with the weak ones crossed out and why.
- Develop **five** into full concepts, at least three of them new. Overlap may return improved: today it can read as a hexagon chain.
- For each: the one-sentence meaning, construction grid, mark, mark plus name, stacked, one colour, light, dark, 16 and 32 px, clear space, minimum size.
- Show each in use: navigation rail, browser tab, report header.
- Score each against the six tests in `research-logo.md` in a table; say where it fails. Recommend one, plus a runner-up.

## Output
Update `logo.html`, `logo/`, `README.md`, renders in `png/` (fewer: one wide render per screen per theme, one phone). Delete only files these replace. Trademark likeness stays UNVERIFIED.
