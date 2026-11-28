# Round 12 (TES-19): Instrument it is; a logo that belongs to it
PO, 2026-11-28, on round 11: "I like everything on Instrument." Also: "make our tesseract animation instrumental and give the logo a colour; it feels very sloppy."

## 1. The logo (first)
The Moved cell mark (round 5: `logo-motion.html`, `logo/moved-cell-*.svg`) feels sloppy to the PO and has no colour.
- **Diagnose first.** In `research-round-12.md`, say in 5 lines or fewer what makes it feel sloppy: geometry, stroke weights, joins, optical size, alignment to the pixel grid, timing or easing. Then fix the causes, not just the look.
- **Make it instrumental.** The idea stays Tesseract's own: a tesseract, with one cell moved by a change. Its motion should behave like Instrument's proof and trust traces: drawn exactly, timed, settling on a measured final state. It should read as precise, never playful. Don't borrow instrument props (dials, needles, lamps or meters). The same rule as round 11: the mood is the material, the idea is ours.
- **Colour.** Give it colour taken from the Instrument palette and its meanings. A verdict colour (pass, fail or risk) must never be the brand colour, because the logo can't look like a result. Do both themes. Also make a mono version, and a favicon that is still legible at 16 and 32 px.
- **Show 2 or 3 options** in `logo-r12.html`. For each: the still, the motion (one play of 1.5 s or less, then it rests; Replay button), the favicon at 16, 32 and 64 px, light, dark and mono, and the reduced-motion final state. Mark your pick. Export the pick's SVGs to `logo/` with an `r12-` prefix.

## 2. Instrument across the verdicts
Round 11's Instrument FAIL and Overview are the base, so keep what works. Add `verdict-pass-r12-instrument.html` and `verdict-risk-r12-instrument.html` in the same language. A PASS must show its proof, and a RISK must show which approximations it rests on (coverage gaps, approximated facts, dangling references). Put the round 12 logo in the header of all four Instrument pages, the r11 FAIL and Overview included, and update those two in place.

## 2b. Animate the trace (PO, 2026-11-28: "I want this animated")
The "Where proof and trust part" row on the Instrument FAIL page is the row of hop cells: empty, dot, then the hatched and orange "accepted with no proof" cells. Animate it with the same Instrument motion as the logo:
- the cells land hop by hop, in reading order, today's trace first;
- then the changed trace, which stops on the cell where proof and trust part; that is the last thing to land;
- each cell's final colour and pattern show from the first frame, without script, under reduced motion and in print;
- no counting up and no pulsing; Replay and Pause work as in `BRIEF-motion.md`.

Use the same motion on the PASS and RISK pages' traces: PASS arrives at the last hop, and RISK lands on its first approximated cell.

## 3. Your three open data questions
The PO has not answered them yet. Keep designing on your assumptions (evidence digests, a verify command, factors per hop), and label each one on screen as "assumed, not yet in the product", so nobody reads it as built.

## Rules (unchanged)
- Every round 11 rule still applies:
  - accessibility; no remote anything; synthetic data only;
  - a verdict always has an icon and a word; every claim has an evidence id;
  - both themes; reduced motion; checks at 1440 and 390 px.
- Motion follows `BRIEF-motion.md`: it explains, never decorates, the Pause stops it, and the final state shows without script.
- Unslop's slop list still applies.
- Link the new pages from `index.html`. Leave the round 11 files alone, except for the two logo swaps above.

## Hand-back
Push one or more commits, each with a trailer naming the model you ran on. Hand back in under 10 lines: what made the logo sloppy, your logo pick and why, what changed on the verdict pages, and what is UNVERIFIED.
