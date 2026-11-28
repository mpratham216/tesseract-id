# Round 10 (TES-19): three style directions, side by side
PO, 2026-11-28: the v3 console "feels more like a document". Try three new styles on the same two screens and let the PO pick (or mix). Design only.

## Method (read first)
- **Unslop** (heydamir/unslop, CC BY 4.0, by Damir Sokolovsky): use its method as instructions only. Run none of its scripts and no image tools.
  1. Audit `overview-v3.html` and `verdict-fail-v3.html` against the slop signs below. List what you find in `design/research-round-10.md`.
  2. For each direction, write five lines in that file: Product, Character, World, Moments, Signature.
  3. Build in this order: spacing, colour, icons, copy, type, layout, details, visuals, motion. Then check the result; re-render at most 3 times.
- **Slop signs to remove:** purple or hue gradients; glows and coloured shadows; gradient text; emoji or sparkle icons; uppercase wide-tracked labels; weight 800/900; off-scale spacing (use 4, 8, 12, 16, 24, 32, 48, 64); `transition: all`; hover scale; looping motion on things that are not live; rainbow charts; a sparkline on every card; equal cards in a row; greetings or hype in copy; trailing periods on labels and buttons.
- **buildwithomar** (`research-round-4.md`): learn the method only. Never copy his layouts, cube, orb, colours or text. That means: draw from the subject's own discipline; one living element with states; one main action per screen, at the top; fold raw evidence; one card style and one type scale per direction.

## Fixing "feels like a document"
Each direction must make the screen read as an **instrument you operate, not a page you read**:
- A fixed command bar at the top: the page title, the one main action, and a ⌘K hint.
- Data in aligned cells and tabular figures, not paragraphs.
- The verdict is the strongest object on the screen.
- Evidence is folded by default.
- Labels say "vs last run", not bare numbers.

## The three directions
Each direction gets two files. Use the same synthetic data as v3. Each file is self-contained, so it has its own inline CSS (v3.css may stay as it is).

1. **Tactile print**: `overview-print.html`, `verdict-fail-print.html`.
   - A grainy paper ground: an inline SVG `feTurbulence` noise at low opacity, "felt more than seen".
   - Sharp corners (radius 0) and hairline rules.
   - Hard offset shadows (for example 3px 3px 0 ink), never blurred.
   - Flat, bold, limited colours, like a riso or screen print: two inks on paper, plus the verdict colours.
2. **Warm editorial / notebook**: `overview-editorial.html`, `verdict-fail-editorial.html`.
   - A clean, well-kept notebook page: mostly black on a warm white, generous margins, a faint ruled or margin line.
   - A classic serif for headings and for large numbers (tabular). A sans for the body.
   - A hand-drawn ink font only for a few highlights, at most 2-3 per screen: a margin note on the verdict, a circled count, an underline on what changed.
   - It should feel personal, like opening your own diary.
3. **Instrument / avionics**: `overview-instrument.html`, `verdict-fail-instrument.html`.
   - Analog instrument panels: bezels, gauges or dials with tick marks, an annunciator strip for PASS / FAIL / RISK.
   - Mostly monospace.
   - Neutral greys and bone, with **one bold signal colour**, plus at most two small accents.
   - The "living element" can be a needle or an annunciator lamp that settles on the verdict once, then stays still.

Then add `directions-r10.html`: one page that links the six files, with a one-line pitch per direction. Link it from `index.html`.

## Rules (same as before)
- No remote fonts, CDN or images. Use system font stacks with fallbacks:
  - serif: `"Iowan Old Style", "Palatino Linotype", Georgia, serif`
  - ink: `"Ink Free", "Segoe Print", "Bradley Hand", cursive`
  - mono: `"Cascadia Mono", Consolas, ui-monospace, monospace`
  - Name in the research file the free fonts the real app could self-host later (for example Fraunces, Newsreader, IBM Plex Mono).
- A verdict is never colour alone: always an icon plus the word. RISK says what could not be modelled.
- The UI shows engine results; it never computes them. Every claim shows its evidence id.
- WCAG 2.2 AA: contrast (the grain and the ink font must not drop it), visible focus, keyboard path, targets of at least 24 px.
- Light and dark themes for each direction (for print, dark can be "ink on black paper"). Reduced motion shows the final state.
- No password, secret, key or token field. No vendor logos. Fictional organisations only.
- Check each file at 1440 and 390 px, in both themes, and with reduced motion.

## Hand-back
One commit or more; push. In under 12 lines:
- the audit's top 5 findings;
- your pick of the three, and why;
- what to mix (for example the instrument verdict on the editorial page);
- what is UNVERIFIED.
