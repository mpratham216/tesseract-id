# Design round 2 brief (TES-19)

Product Owner feedback, 2026-11-24. Direction **B is chosen**. Round 2 builds on B; A stays only as a candidate for the exported report.

## What the Product Owner asked for
1. **More graphs.**
2. **Task navigation on the right side** (Changes, Change verdict, and so on).
3. **Easy to use**, backed by UI/UX research.
4. **A few more designs**, with inspiration from tools like **Maester** (the open-source Microsoft 365 security test framework).
5. **A logo** for Tesseract ID.

## Research first (Orchestrator does it; the designer has no web tools)
Write `design/research-round-2.md`, under 80 lines, with a source URL for each claim:
- Maester's report: how it shows results, filters, drill-down and trends. What to learn, what not to copy.
- Two or three comparable consoles (policy testing, posture, CI results).
- Right-side navigation: evidence for and against, and how to make it work (keyboard order, narrow screens, conflict with a right-hand detail panel).
- Which charts fit verdict data.

Learn patterns only. Our look, icons, layout and logo are original (`ui-designer` rules).

## Screens (static HTML, both themes, synthetic data)
| File | What |
|---|---|
| `overview.html` | Home with graphs: verdicts over time, what is waiting, where failures come from, coverage by vendor |
| `verdict-fail-v2.html` | Direction B with right navigation and graphs |
| `verdict-risk.html`, `verdict-pass.html` | The two verdicts not drawn in round 1 |
| `change-list-v2.html` | The change list with right navigation |

- Navigation items are the same on every screen, with the current one marked. Draw it expanded, collapsed and at phone width.
- Draw the evidence register so it does not compete with the right navigation.
- Each graph answers one named question, shows numbers the engine returned (the browser counts nothing), links to its evidence and has an equivalent table. No decorative graphs.
- Check by rendering: both themes, 1440 px and 390 px, keyboard order. Anything else is UNVERIFIED.

## Logo
- Three original concepts as SVG in `design/logo/`, each with: mark, mark plus name, one colour, light and dark, and 16 px.
- Product name as written on the logo: **Tesseract ID** (the PO wrote "Tesserat ID"; confirm spelling).
- A tesseract is a four-dimensional cube. Avoid anything close to other products called Tesseract. Trademark clearance is UNVERIFIED and is not the designer's call.
- Use no verdict colours (green, red, amber) in the mark.

## Not in scope
Frontend code, new product features, answers to the seven open questions in `README.md`.
