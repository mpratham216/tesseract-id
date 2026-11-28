# Round 12b (TES-19): the old animation, in colour
PO, 2026-11-28, on round 12's logos: "I don't like any logo animation. Let's keep the old animation, but give a better colour to the whole feel and look of the animation."

## What stays
- **The motion is round 5's Inside out** (`logo-motion.html`, the one marked "Chosen by the PO"): the same geometry, the same movement, the same timing and loop. Don't redesign it, retime it or replace it.
- The round 12 Offset cell, Solid faces and Two readings marks are dropped. Keep their files in the repo as history, but take them off every page.
- Everything else from round 12 stays: the PASS and RISK pages, the trace animation, Pause and Replay.

## What changes: colour only
Today Inside out is one ink (`currentColor`). Give it colour, so that the whole animation looks and feels considered rather than plain.
- Colour its parts (frame, the cell that grows, the new cell, the joins and the gap) from the Instrument palette. You may use round 12's "measuring channel" indigo. A verdict colour (pass, fail or risk) must never be the brand colour, because the logo can't look like a result.
- Colour can help the motion read: which cell is today, which is the change. It should never add a new movement, glow, gradient sweep or pulse.
- Do both themes, a mono version, and a favicon still frame that is legible at 16 and 32 px.
- **Show 2 or 3 colourways** of the same Inside out motion in `logo-r12b.html`, each in light, dark and mono, with the still and the favicon at 16, 32 and 64 px. Mark your pick. Export the pick's SVGs to `logo/` with an `r12b-` prefix.

## Pages
Put the picked colourway of Inside out in the header of all four Instrument pages (FAIL, Overview, PASS, RISK), in place of the Offset cell. Link `logo-r12b.html` from `index.html`.

## Rules (unchanged)
Every round 11 and 12 rule still applies: accessibility (3:1 for the mark on every background), no remote anything, both themes, reduced motion shows the still, Pause stops it, the final state shows without script, checks at 1440 and 390 px, and Unslop's slop list.

## Hand-back
Push your commits, each with a trailer naming the model you ran on. Hand back in under 8 lines: the colourways, your pick and why, and what is UNVERIFIED.
