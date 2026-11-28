# Round 10 (TES-19): audit and three directions

Method: Unslop (heydamir/unslop, CC BY 4.0, Damir Sokolovsky), used as written instructions only. None of its scripts or image tools were run. buildwithomar's method comes from `research-round-4.md`: we take the method only, never his layouts or visuals.

Files: `overview-{print,editorial,instrument}.html`, `verdict-fail-{print,editorial,instrument}.html`, `directions-r10.html`. The generator is `_src/r10.py`. It lays out the synthetic engine numbers and checks text contrast. Run it with `python design/_src/r10.py`.

## 1. Audit of `overview-v3.html` and `verdict-fail-v3.html`

| # | Finding | Where | Slop sign |
|---|---|---|---|
| 1 | No fixed command bar. The page opens with a heading and a sentence, and the main action sits inside the content, so it scrolls away | both | "feels like a document" |
| 2 | Headings are questions ("What needs a look first?", "Which rule did the failures break?") and the answers are paragraphs. You read it like a report | overview | document copy |
| 3 | Counts stand alone ("2 waiting") with no comparison | overview `.ans` | bare numbers, no "vs last run" |
| 4 | Equal columns in a row: `.two` gives 1fr/1fr pairs twice; `.ans` gives three answer columns | both | equal cards in a row |
| 5 | Hover scale on bars: `tr:hover .b{transform:scaleY(1.2)}` | v3.css | hover scale |
| 6 | The logo mark loops (`6s ... infinite`) on every page, but it is not live | v3.css | looping motion on a non-live thing |
| 7 | Spacing is off the scale: 2, 6, 10, 14, 18, 20 and 28 px, plus `calc(var(--u)*2.5)` and `*5` | v3.css | off-scale spacing |
| 8 | The verdict word is tracked out (`letter-spacing:.03em`). It is not uppercase-wide, but it drifts that way | v3.css `.verdict` | tracked label (minor) |
| 9 | The verdict on the FAIL page is one cell in a four-cell strip, the same weight as the "Copy" cell. It is not the strongest object | verdict-fail | weak hierarchy |
| 10 | Clean on these: no hue gradients, glows, gradient text, emoji, 800/900 weights or `transition: all`. The RISK stripe is a hard-stop pattern, not a hue gradient | both | none |

Top 5 for the hand-back: 1, 2, 3, 4, 5.

## 2. Five lines per direction

**Tactile print**
- Product: a run sheet for one change review, printed and pinned to the board.
- Character: blunt, physical, honest about what was checked.
- World: risograph run sheets, rubber stamps, hairline rules, two inks on uncoated paper.
- Moments: the FAIL stamp lands once; the hard shadow says "this is a thing you press".
- Signature: the verdict stamp, with the second ink printed slightly off register.

**Warm editorial notebook**
- Product: the reviewer's own notebook for this change.
- Character: careful, personal, calm under pressure.
- World: a well-kept lab notebook: warm paper, a red margin line, faint rules, fountain-pen notes.
- Moments: a pen circle around the FAIL count, a margin note beside the verdict, an underline under what changed. Each is drawn once.
- Signature: the margin note in ink beside the verdict, with its evidence id.

**Instrument panel**
- Product: the console you check before you let a change go.
- Character: exact, quiet until something is wrong, then unmistakable.
- World: cockpit annunciator panels, gauges with tick marks, bone and grey bezels, monospace readouts.
- Moments: the needle settles on the engine value once; then the FAIL lamp lights and stays lit.
- Signature: the PASS / RISK / FAIL annunciator strip, where only the verdict's lamp is lit.

## 3. Build order and checks

Each direction was built in this order: spacing (4, 8, 12, 16, 24, 32, 48 and 64 only), colour (tokens, checked in code), icons (the three v3 verdict shapes), copy ("vs last run", "vs today", no trailing periods on labels or buttons), type (one six-step scale per direction), layout, details, visuals, motion. The script rendered the pages in three passes:
1. Dark at 1440 px. The annunciator's unlit icons had no size, the command bar wrapped, the chart had empty headroom and ids broke at their hyphen.
2. Light at 1440 px and 390 px with reduced motion. The pages overflowed sideways at 390 px.
3. Re-checked 390 px inside a 390 px iframe. Headless Chrome cannot make a window narrower than about 500 px, so the earlier shots were misleading. This pass found no overflow; the one target under 24 px was then fixed.

Contrast is checked in `_src/r10.py` and the build fails below 4.5:1. The check covers both themes, every text token on every ground, and text on verdict fills. For print it also covers the worst grain pixel (the ground darkened or lightened by the full grain opacity) and the pen colour. The lowest is 4.70:1 (print, light, PASS green on paper plus grain).

## 4. Fonts the real app could self-host later (all SIL OFL)

| Direction | Now (system stack) | Self-host later |
|---|---|---|
| Print | Bahnschrift / DIN Alternate, Segoe UI | Barlow Semi Condensed or Archivo (heads and figures), IBM Plex Sans (body) |
| Editorial | Iowan Old Style / Palatino Linotype / Georgia; system-ui; Ink Free / Segoe Print | Newsreader or Fraunces (heads, tabular figures), Source Sans 3 (body), Caveat or Kalam (pen, at most 3 per screen) |
| Instrument | Cascadia Mono / Consolas | IBM Plex Mono or JetBrains Mono; B612 (designed for cockpit displays) for the large readouts |

## 5. Decisions and why

- **The command bar is the same in all three.** It shows the title, one main action (Open the first FAIL / Copy for the ticket), Go to ⌘K (Ctrl K also works) and the theme. Only the skin changes, so the PO compares styles, not features.
- **One main action per screen.** Every other action is a link or sits in the palette.
- **Evidence is folded by default:** the register, the counterexample steps, the sign-in rows, coverage and the ticket text. An evidence id opens the register at its record, and Escape returns to the id.
- **Each direction has one living element, which runs once.** Print: the stamp. Editorial: the pen marks. Instrument: the needle, then the lamp. Reduced motion (the OS setting or `?motion=reduce`) shows the final state, because every keyframe only defines its start.
- **Instrument colour rule.** The signal colour is the FAIL colour. RISK amber and PASS green are the two small accents. Links and focus use the text colour, so nothing else competes.
- **The gauge shows engine values.** The 62.2 % share and the 15 h 55 min age come from the evidence records (EV-4107, QR-0092). The UI only turns them into a needle angle. The "vs last run" differences come from QR-0090, also from the engine.
- **The FAIL count gets weight from its width,** a wider cell and a pen circle, not from a larger off-scale size. Each direction keeps one type scale.
