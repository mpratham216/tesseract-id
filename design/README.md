# Tesseract console: design directions (TES-19)

Static mock-ups with synthetic data. Open any `.html` file in a browser. Add `?theme=light` or `?theme=dark` to force a theme. Renders are in `png/`.
Evidence ids and field names are **provisional**: `contracts/` does not exist yet.

| File | What |
|---|---|
| `direction-a.html` | Verdict review, direction A |
| `direction-b.html` | Verdict review, direction B (recommended) |
| `change-list.html` | Home: queue of changes, direction B |
| `impact-graph.html` | Identity graph and the same graph as a table, direction B |

**Round 2** (direction B chosen). Add `?nav=collapsed` or `?nav=expanded` to force the navigation.

| File | What |
|---|---|
| `overview.html` | Home: what needs a look first, four graphs, coverage by vendor |
| `verdict-fail-v2.html` | Direction B with graphs; `?evidence=panel` shows the rejected right panel |
| `verdict-risk.html`, `verdict-pass.html` | The two verdicts not drawn in round 1 |
| `change-list-v2.html` | The queue; no graphs, they are on the overview |
| `impact-graph-v2.html` | The impact graph in the same shell (round 3) |
| `logo.html`, `logo/` | Sketches, five logo concepts and scores (round 3); each as mark, with name and stacked, in light, dark and one colour |
| `logo-fit.html`, `logo/fit2-*.svg` | Fit refined in one ink: four cuts, one developed ("Fine step"), in light, dark and mono. |

`png/overview-collapsed.png` and `png/overview-menu.png` show the navigation collapsed and at phone width; `png/evidence-dock.png` and `png/evidence-panel.png` compare the evidence register at the bottom and on the right. Round 1 pages keep the old top navigation.

**Round 4** (25 Nov 2026). `verdict-fail-v3.html` (add `?tune=open` for the dials) and `logo-round-4.html`.

**Round 5** (25 Nov 2026). `logo-motion.html`; the moving logo is also in `verdict-fail-v3.html`. Still files: `logo/moved-cell-still.svg`, `logo/moved-cell-favicon.svg`.

**Round 12** (28 Nov 2026, Instrument). Run `python design/_src/r12.py`. `logo-r12.html` (three options; pick Offset cell, exported as `logo/r12-mark-{light,dark,mono}.svg` and `logo/r12-favicon.svg`), `verdict-pass-r12-instrument.html`, `verdict-risk-r12-instrument.html`; `verdict-fail-r11-instrument.html` and `overview-r11-instrument.html` regenerated with the new logo and the animated trace.

**Round 12b** (28 Nov 2026). Run `python design/_src/r12b.py` (after `r12.py`, which would otherwise put the Offset cell back). `logo-r12b.html`: round 5's Inside out motion, keyframes copied unchanged from `logo-motion.html`, in three colourways; pick Probe cuts, exported as `logo/r12b-mark-{light,dark,mono}.svg` and `logo/r12b-favicon.svg`, and in the header of the four Instrument pages.

**Round 14** (28 Nov 2026). Run `python design/_src/r14.py`. `logo-r14.html`: Storeys in time redrawn as a geometric stack (each storey 1/0.7 of the one outside it) with four once-only motions, under 1.5 s each; pick Inside out. Favicon `logo/r14-favicon.svg` (plain storeys at 32 px and below). `sign-in-r14.html`: the intro rises through the tower and the sky cell opens into the left pane, in 2.45 s, once per browser session (`?intro=1` replays it, `?dir=down` falls instead, `?at=ms` holds a frame). A click, key, wheel, touch or Skip ends it, and a 2.5 s timer ends it whatever happens. Under reduced motion, Pause, print or no script, the finished page shows. Frames are in `png/sign-in-r14-*.png`.

## Round 12 decisions
- **Logo colour is the probe** (indigo #2f3f8f / #9aa8f0): the measuring channel, never a verdict colour; ink frame, coloured cell. A script check keeps it at least 3:1 on every Instrument background and 60 degrees of hue away from fail, risk and pass.
- **Geometry on whole units:** 24 grid for the mark, a separate 16 grid for the favicon (frame, solid cell, joins).
- **Motion plays once** (1.4 s), ease-out with no overshoot, then rests. Header Pause holds it, remembered; Replay per figure. Without script, under reduced motion and in print the final state shows.
- **Trace landing:** hop cells wipe in one by one, today first; the changed row lands hop by hop to where it parts (FAIL) or is first approximated (RISK), the rest of that row lands as one beat, and the marker on the parting hop lands last. PASS ends on "arrives" at step 5.
- **Assumed data** (factors per step, record digests, the verify command) is labelled "Assumed, not yet in the product" on screen.

## Round 5 decisions
- **The Product Owner chose Inside out** (25 Nov 2026; Breathe was the designer's pick and stays for reference): 5 s moving, 1 s still. Four joins grow from the corners and never cross, the outer size is constant, and the loop does not jump. At 32 px and below a simpler timeline closes the old gap before the new cell opens. Weak at 16 px: around 54% it is nearly a plain square.
- **Depth, not resizing:** the frame stays; the cell scales towards one off-centre point. Only CSS `transform`.
- **The bar sits on the mark's top edge but does not join it.** Joined, the mark cannot stand alone.
- **Pause** is in the header, remembered, and holds the frame. Reduced motion and print show the still. A hidden tab pauses.
- **Build under CSP:** external styles and scripts, a favicon file, no `style` attributes; set `--paper` to the colour behind the mark.

Checked: no dial setting pushes the cell out of the frame in Breathe; the running animation is the same object before and after the navigation closes, and the mark stays at 16 px. Main-thread load was about 1% moving or paused, so the cost is below the noise; GPU and battery cost UNVERIFIED.

## Round 4 decisions
- **One flat sheet, no cards.** Hairlines, four type sizes, one family. Verdict, reason and main action come first, then Proof, Reach, Cause, Limits. "Why it fails" leads.
- **Ink is the default accent,** so only a verdict has colour. Blue and petrol are on the dial.
- **Main action copies the verdict text for the ticket.** It records no decision (question 1 stays open).
- **Folded:** the step list and the sign-in rows; printing opens them. Policy diff and Limits never fold.
- **State element:** upper line is today, lower line is the change, a rung means they agree. Proven is ink, not green: it is not PASS.
- **Logo:** Moved cell is the pick, One bar the runner-up; True shadow and Rungs are crossed out.

Checked in headless Chrome: FAIL v3 at 1440, 1100, 1024, 768, 390 and 320 px, logo page at 1440 and 390 px, both themes, no sideways scroll; dial extremes; Tab order and Escape; reduced motion.
UNVERIFIED: printed pages by eye, a successful clipboard copy, screen readers, other browsers, touch, trademark, likeness, other people's reactions.

## Round 3 decisions
- **Navigation is on the left**, full height, mark and name at its top. The order is fixed: 200 px with words, 56 px with icons (name on hover and focus), collapsed by default below 1180 px, a Menu button at 720 px and below. Tab order: skip links, header, navigation, main, evidence.
- **Evidence stays a bottom dock (recommended).** On the FAIL screen at 1440 x 900, both show all 10 records, and Escape returns from both. The right panel narrows the content from 1240 to 920 px, makes the lanes 17% taller (48% at 1280 px) and moves the selected id 62 px as it opens. It falls back to the dock below 1181 px, so it is two patterns to learn. Its advantage: it covers no page height, where the open dock covers 270 of 900 px. Reconsider it for wide screens if records get long.
- **Logo: Overlap II recommended, Fit runner-up.** Overlap II is on the screens as a placeholder. The test scores are the designer's own judgement.
- **Fit refined (25 Nov 2026):** the Product Owner chose Fit. "Fine step" is the pick, one ink; a faint S remains and "proof" is weak. Likeness, trademark and reactions are UNVERIFIED.
- **Impact graph on a phone** scrolls sideways inside its own box; the table below has the same content.

## Round 2 decisions
- **Evidence register** is a dock at the bottom of the page. Selecting an id opens it on that record; Escape returns to the id. On very short windows it sits at the end of the page.
- **Each graph is titled with its question** and shows its time, run and evidence id. Horizontal bars are drawn inside a real table, so the table is the equivalent; the weekly chart has one under it. Zero draws no bar.
- **FAIL is solid, RISK is hatched, PASS is pale with an outline**, always with numbers in text.
- **RISK splits into both possible outcomes** and hatches the step we could not model. PASS outlines the intended change in blue and says what PASS does not cover.
- **Phone:** every table becomes a labelled list; nothing scrolls sideways except the graph drawing.
- **Logo colours**, logo only: `#4a3fa8` on light, `#b3a9ff` on dark.

Checked in headless Chrome, every screen: both themes at 1440, 1024, 768, 390 and 320 px (no sideways scroll, text contrast at least 4.5:1 on flat backgrounds, no target under 24 px except three inline text links), Tab order, focus never hidden by the dock at 1440 and 390 px, dock and menu with Escape, 320 x 256 px. `logo.html`: no sideways scroll at 1440, 390 and 320 px.
UNVERIFIED: screen readers, Firefox, Safari, forced colours, text spacing, real touch, users' reaction to the navigation, logo recall and meaning with other people, logo likeness and trademark, vendor details in the synthetic data.

## The two directions

**A, written opinion.** Reads like a signed audit finding. The headline is the consequence, in serif type. Sections are questions, and each has its evidence in the right margin. Good for sharing, printing and people outside IAM. Weak for daily work: about a quarter longer at 1440 px, and before and after are only compared in a table.

**B, trace bench.** Works like a test bench. The same sign-in runs on two lanes, today and after the change, and the lanes split at the step that breaks. Dense sans-serif type, three answers at the top (what, who, why), and an evidence register that stays in view. The lanes are a real table, so screen readers get the same content.

**Recommendation: B.** The reader is an engineer checking *where* the chain breaks, and the lanes show that without reading. The pattern should also suit RISK (mark the approximated step) and PASS (identical lanes), but those are not drawn yet. Keep A's layout as a candidate for an exported report.

## Decisions
- **Unchanged settings appear in the diff.** One field changes, but the failure comes from three unchanged ones.
- **"Who loses" includes apps.** No user loses access here; the apps lose their second factor.
- **Gaps answer one question:** "Can it change this verdict?" RISK rows in the queue name the approximated part.
- **Verdict shapes differ** (octagon, triangle, circle), always with the word. Graph lines also differ by weight and dash.
- **The browser counts nothing.** Filters hide rows; totals stay as the engine returned them, labelled "before filtering".
- **The suggested fix says "not yet verified"**, and AI wording is labelled.
- **No approve or reject buttons** until the Product Owner decides question 1.
- Local system fonts only. The built console needs self-hosted fonts.

## Tokens
Each token is one `light-dark()` variable. All four pages use the same names.

| Token | B light | B dark | A light | A dark |
|---|---|---|---|---|
| `--bg` | `#e9eef0` | `#0f161b` | `#f6f2ea` | `#1b1916` |
| `--surface` | `#ffffff` | `#182128` | `#fffdf8` | `#24211d` |
| `--surface-sunken` | `#f3f6f7` | `#121a20` | `#eee8dc` | `#2e2a25` |
| `--text` | `#14202a` | `#e6edf1` | `#231f1a` | `#ede7dc` |
| `--text-muted` | `#4c5b66` | `#a5b4be` | `#5e554a` | `#b8ad9d` |
| `--line` | `#c9d2d7` | `#33424c` | `#d5cbbb` | `#453f37` |
| `--control` | `#6d7c86` | `#7d8f9b` | `#857a6a` | `#938776` |
| `--link` | `#1d4f8f` | `#8cbcff` | `#5b2f6e` | `#d7b0e8` |
| `--focus` | `#1d4f8f` | `#8cbcff` | `#5b2f6e` | `#d7b0e8` |
| `--verdict-pass` | `#0b6b3a` | `#6bd699` | `#14603a` | `#7dd3a0` |
| `--verdict-pass-bg` | `#e0f4e8` | `#12301f` | `#e3f0e4` | `#1b3325` |
| `--verdict-fail` | `#b00020` | `#ff8f98` | `#9e1b1b` | `#ff9d90` |
| `--verdict-fail-bg` | `#fde8ea` | `#3a1a20` | `#fae6e0` | `#43201b` |
| `--verdict-risk` | `#854800` | `#f5b94d` | `#7d4600` | `#f0bb60` |
| `--verdict-risk-bg` | `#fff1d6` | `#35280f` | `#fbedd0` | `#3b2c12` |

Type: B uses Bahnschrift headings, Segoe UI body at 14 px and Cascadia Mono ids; A uses Georgia at 17 px. All have generic fallbacks.
Computed contrast: text at least 4.5:1 on the surfaces it uses (lowest 5.6), control borders at least 3:1 (lowest 3.4).

## Open questions for the Product Owner
1. Does the console **record a decision** (approve, reject, exception), or only show the verdict while decisions stay in the change tool?
2. May reviewers see **real user names**, or pseudonyms by default with an audited reveal?
3. Is **FAIL** final, or can a named role override it?
4. Which is the home order: verdict first (as drawn), deadline first, or "assigned to me"?
5. Is the plain-English summary **AI-drafted and labelled** (as drawn), or template text only?
6. How should a change with **no verdict yet** (running, engine error, stale snapshot) look? Not drawn.
7. When no vendor simulator exists for a step (the trusted claim here), is FAIL still right? Drawn as FAIL, following "confirmed where one exists".
8. Which logo concept goes forward, and who clears the name and mark? (Spelling **Tesseract ID** is confirmed.)
9. Is **Overview** the home page, or the change list? (Round 1 question 4 decides the order inside the list.)
10. Are the **weekly, rule and gap graphs** a promise? They need stored verdict history and one deciding rule or gap per verdict.
11. Is **PASS limited to the rules checked**, stated on the page as drawn?
12. When **both outcomes are possible** (device state), is the verdict RISK, as drawn, or FAIL for the worst case?
