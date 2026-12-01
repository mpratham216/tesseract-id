# Plan: web console (UI-2 to Pilot)

- **Issue:** TES-20 · **Date:** 2026-11-24, updated 2026-11-25 · **Author:** Architect (Claude Opus 5.5)
- **Status:** **Start approved by the PO:** UI-2a (TES-23, 2026-11-24); UI-2b (TES-26), UI-3a (TES-27), UI-3b (TES-28), UI-3c (TES-29), UI-4a (TES-30) and UI-4b (TES-31) (2026-11-25): one after another, tests first, mock data only, **PO review before each merge**. **UI-4c to UI-4e:** their content and motion were decided by the PO (2026-11-25, P12), mock data only; the story wording is Proposed and they start after UI-4b. **Not approved to start:** charts (UI-3d, UI-3e), login, real data and everything in [UI-frontend-later.md](UI-frontend-later.md). UI-3c was approved as "left navigation with the moving logo", so the start of its split UI-3f is covered; only UI-3f's keyframe size exception is open (P10). D1-D12 and P6 are decided; the other P items are open (section 10). **Read and accepted by the PO on 2026-11-30 (PR #39):** the PR #21 findings carried here and in ADR-0005, and the 2026-11-25 story detail.
- **Inputs:** [UI stack research](../research/ui-stack.md) (TES-17, PR #21; the link works once it merges) · [ADR-0005](../adr/0005-ui-stack.md) (Accepted) · [ADR-0004](../adr/0004-baseline-versions.md) web lines · **v3 design**: `design/verdict-fail-v3.html` and `design/logo-motion.html` on `tes-19-console-designs` (TES-19) · [delivery plan](../01-delivery-plan.md)
- **Evidence:** versions and product facts come from the research (read 2026-11-23), except Node, pnpm, Vite and Playwright, re-checked in ADR-0004. Everything else is a design choice or marked **UNVERIFIED**.

## 1. Goal and scope
**Goal:** a practitioner opens a verdict and can say in 10 seconds what changes, who is affected and why. First with synthetic data, then with real verdicts at the Pilot.

**"Pilot" is not defined in the delivery plan (UNVERIFIED).** Working definition, for the PO to confirm (P1): *an authenticated user of one pilot organisation reviews real C12 verdicts, read-only, on a same-origin console with no internet access at runtime.*

**In scope:** `web/`, its gates, design system, left-side task navigation, moving logo, mocked review with bars and lanes, six chart components (not approved), serving from the platform, API client, BFF login, real verdicts, one small explanatory graph, pilot readiness.
**Out of scope:** approve/reject or any write (decision workflow), tenant-wide graph exploration, an overview screen on real data (P9), admin screens, multi-organisation switching, localisation, mobile layouts beyond phone-width navigation and charts, AI chat, Chromatic, Figma.

**Change to the delivery plan:** it starts UI work at C15; this plan starts earlier (D9, D10). C15 remains the completion of the console. The delivery plan is updated on this branch (2026-11-25).

## 2. Decisions (D1-D12 accepted as recommended by the PO in chat, 2026-11-24)
| # | Decision | If it is reversed later |
|---|---|---|
| D1 | React 19 + Vite 8 SPA served by the platform | Re-plan everything |
| D2 | shadcn/ui on Base UI + Tailwind 4 | Carbon: UI-3 is rewritten |
| D3 | BFF login in the platform (OAuth2 client role). Secret, registration and token rules: ADR-0005 rules 5 and 7; login code lit | UI-7 is rewritten |
| D4 | Hey API, exact pin; fallback openapi-typescript | Only UI-6 changes |
| D5 | Code + Storybook is the design source of truth; no Figma | UI-3 adds a design step |
| D6 | Mobbin Pro ($120/year) when UI-3 starts. **Stays unpaid until the PO reads its terms** | No impact: UI-3 does not depend on it |
| D7 | AI UI generators: ideas only, synthetic content | None |
| D8 | Visual tests in our CI, not Chromatic | UI-2b changes |
| D9 | UI-2 and UI-3 now; UI-4 after the C1 draft if it is close (sequence only; UI-4's start on mock data is now approved and does not wait) | The sequence shifts |
| D10 | `ui-dev` agent added when UI-2 is approved | No agent may edit `web/` |
| D11 | Fully offline at runtime | UI-10 loses one check |
| D12 | 7-day wait for new npm versions, exception for urgent security fixes only with an OSV/GHSA id and PO approval (ADR-0005 rule 10) | One config line |

**Look (PO, 2026-11-25):** **v3 is approved "for now"** and replaces the direction B and round 3 screens where they differ; pages will be made more dynamic later. The v3 RISK and PASS screens are being drawn (pending PO review); until approved, RISK and PASS follow direction B, as does UNKNOWN, and the PO sees them in that story's review.
**Logo (PO, 2026-11-25):** Moved cell mark plus One bar name, motion **Inside out**, always moving. Navigation collapsed: mark only; open: mark and name.
**Navigation side (PO, 2026-11-24 evening):** on the **left**; the earlier "right side" is withdrawn.

## 3. Repository layout
Folders appear only when a story needs them. Rows first needed by UI-5 or later, and their risks and P items, are in [UI-frontend-later.md](UI-frontend-later.md).

| Path | Content | Owner | First story |
|---|---|---|---|
| `web/package.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml` | Exact pins; `minimumReleaseAge` 7 days; `trustPolicy: no-downgrade` | ui-dev | UI-2a |
| `web/src/app/` | Entry, routes, shell | ui-dev | UI-2a |
| `web/.storybook/` | Storybook (telemetry off) | ui-dev | UI-2a |
| `web/src/styles/tokens.css` | Semantic tokens: light/dark, two densities | ui-dev (lit) | UI-3a |
| `web/src/components/ui/` | Components copied from the official shadcn registry, plus ours; stories beside each | ui-dev | UI-3a |
| `web/src/features/verdict/` | Verdict review sections | ui-dev | UI-4a |
| `web/src/provisional/verdict.ts` | Provisional type; **deleted in UI-8b** | ui-dev (shape: section 6) | UI-4a |
| `web/tests/` | Playwright specs, synthetic fixtures, visual baselines | **QA** | UI-2a |

**Boundaries:** the browser calls only the platform, same origin, never the engine or a vendor. No verdict, diff or count is computed in the browser. Nothing in `web/` is a secret (Vite inlines `VITE_*`). Vendor and AI text is untrusted and renders as text only.

## 4. Prerequisites (lit, before UI-2a)
1. **Done:** D1-D12, P6 and the UI-2a start decided; ADR-0005 Accepted. PR #21: the PO decided on 2026-11-25 to merge it (the merge itself was not checked here). The other P items block only the story named in section 10.
2. Orchestrator adds `.claude/agents/ui-dev.md` and `ui-designer.md`. `ui-dev`'s tools list has no MCP tools and no shadcn or Storybook MCP is added; adopting one is lit with an exact pin (ADR-0005 rule 11).
3. **Done on this branch** (Architect): `CLAUDE.md` has the `web/` layout, `ui-dev` and `ui-designer` in the roster, web gates, QA may edit `web/tests/`, **QA owns visual baselines**. Orchestrator updates the QA and reviewer agent files.
4. **Done on this branch:** ADR-0004 web lines. Node 24.22.3 and pnpm 11.28.13 must be installed first: the local Node 22.17.1 is too old for Playwright's "latest 22.x" requirement.
5. PM creates one Linear issue per story. Existing: TES-23 and TES-26 to TES-31 (ids on the stories); the Orchestrator creates UI-3f's.

## 5. Gates for `web/` (added in UI-2, run separately, from `web/`)
`pnpm install --frozen-lockfile` · `pnpm format:check` · `pnpm lint` · `pnpm typecheck` · `pnpm build` · `pnpm test:stories` (Vitest + axe, from UI-3a) · `pnpm test:e2e` (Playwright, axe, CSP). `pnpm test:visual` runs only in the pinned Linux image.

CSP (response header, production build; `frame-ancestors` is not valid in a meta tag): `default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; connect-src 'self'`. Until UI-5, `vite preview` sends it. The Vite dev server is not a CSP target.

## 6. Stories
All are tests-first: QA's failing tests are the first commit. Size = changed lines excluding lockfiles, generated code and PNG baselines; **copied shadcn code counts** because it is reviewed. One UI story in flight. QA writes tests, Code Reviewer (opus) reviews; "agent" is the implementer.

**Lit rule:** code that renders a verdict or evidence is lit in every story, whatever its label; QA tests that an unknown, missing or misspelt verdict value never shows PASS wherever one is rendered.

**Required Storybook stories.** QA asserts each exists in the built Storybook's `index.json` and fails on a missing one. "Themes" = every story runs in light and dark.

| Component (plan story) | Required stories (all in both themes) |
|---|---|
| Button (3a) | default, disabled, focus, compact, long text |
| Badge, Panel (3a) | default, empty, long text |
| VerdictBadge (3a) | PASS, FAIL, RISK, UNKNOWN |
| Table (3b) | default, sorted, empty, error, long text, compact, 500 rows |
| Tabs, EmptyState (3b) | default, long text |
| Navigation rail (3c) | expanded, collapsed, phone menu open |
| Logo (3f) | moving with name, moving mark only, paused, still |
| Each chart (4e; 3d, 3e if approved) | default, empty, error, long labels, unknown value |
| Verdict sections (4a, 4b) and lanes (4c) | FAIL, RISK, PASS, unknown verdict or flag, missing data |
| State element, copy button (4d) | Reading, Simulating, Proven, Broken, Cannot say, disagree; copied, not copied |

### UI-2 Skeleton and gates
**UI-2a Skeleton** (TES-23, **start approved 2026-11-24**) · ui-dev · **lit** (first dependencies, security config) · ~300 lines · depends on section 4
- AC1 All section 5 gates that exist yet pass on an empty "Tesseract" page; TypeScript 6.0.x strict (TS 7 is incompatible with typescript-eslint today). AC2 Light and dark themes render with 0 axe and 0 CSP violations. AC3 Lint fails on `dangerouslySetInnerHTML` and on any remote URL import. AC4 All dependencies are exact pins; build scripts stay blocked unless listed; install settings match D12. AC5 No off-origin request; Storybook builds with telemetry off.
- **QA tests first:** `e2e/shell.spec.ts` (title, `main` landmark, themes, axe); `e2e/csp.spec.ts` (exact header; fails on any violation; a control page with an inline script **must** be blocked); `e2e/offline.spec.ts` (fails on any off-origin request); `config/` (lint control file must error; pin and pnpm-settings check). All under `web/tests/`. The runner does not exist at QA's commit, so "`web/` cannot install" is the accepted red state for this story only.

**UI-2b CI job** (TES-26, **start approved 2026-11-25**) · Platform · **lit** (`.github/workflows/`) · ~120 lines · depends on UI-2a
- AC1 A `web` job runs every gate as its own step, holds no secrets, uses SHA-pinned actions and read-only permissions, and sets `timeout-minutes: 15`. AC2 OSV-Scanner also scans `web/pnpm-lock.yaml` (gitleaks already scans the whole repository). AC3 Visual tests run in one digest-pinned Linux Playwright image; a deliberate visible control change fails. AC4 ADR-0004 lists the new actions and image. AC5 A budget check fails when the production package count in `web/pnpm-lock.yaml` exceeds the baseline, which is the count in UI-2a's merged lockfile and is written into ADR-0005. AC6 The PR records the web job's duration on CI.
- **CI minutes: batch the lint controls.** `config.spec.ts` (QA worktree, read 2026-11-25) starts ESLint 33 times, once per control file; about 8 minutes locally (reported, not measured here; CI time **UNVERIFIED**). GitHub Free includes $12 a month of Actions compute at $0.006 per Linux 2-core minute, about 2,000 minutes ([docs](https://docs.github.com/en/billing/concepts/product-billing/github-actions)); at 8 minutes, **about 250 runs spend it all**, before the four existing jobs. So QA (not the dev) batches in this story's first commit: **one ESLint run over all control files, read as JSON**, in one test with a soft assertion per file. Nothing is weakened: every listed file must appear in the output exactly once, keep its own `no-restricted-syntax` assertion (or, for the two original controls, at least one error), the clean file must have 0 errors, and the run must exit non-zero. One run cannot show a per-file exit code; a severity-2 error per file replaces it. Code Reviewer checks that the file list is unchanged. No path filter: it would let a gate be skipped.
- **QA tests first:** new cases in `tests/e2e/test_ci_workflow.py` (each gate its own step; lockfile in scan args; image digest; timeout; no `secrets.` in the job); budget check with a control (one extra package fails); `web/tests/visual/shell.spec.ts`; the batched lint test, with a control (a listed file missing from the output fails).

### UI-3 Design system
**UI-3a Tokens and status** (TES-27, **start approved 2026-11-25**) · ui-dev · **lit** (token design) · ~380 lines · depends on UI-2b, D6 optional
- Tokens; Button, Badge, VerdictBadge, Panel. Fonts and icons self-hosted (font: P11).
- **Taken from v3:** `--surface`, `--surface-sunken` (4% text mixed into surface), `--text`, `--text-muted`, `--line`, `--control`, `--accent` = ink (`#14202a` light, `#e6edf1` dark), `--focus` = accent, `--verdict-fail`, `--verdict-fail-bg`, `--verdict-risk`; radius **0**; 1 px hairlines; four type sizes (12.5, 14, 17.5, 27.3 px); 4 px unit. **Not in v3, from direction B:** `--verdict-pass`, `--verdict-pass-bg`, `--verdict-risk-bg`. The compact unit is proposed in the PR. **Not taken:** violet (the old logo colours), the blue and petrol accents, cards, shadows, the tuning panel. Panel is a flat, hairline-ruled section.
- AC1 Every semantic token has a light and a dark value; components contain no raw colours. AC2 VerdictBadge always shows icon + the word PASS, FAIL or RISK; an unknown value shows "UNKNOWN", never PASS. AC3 Stories for light, dark, empty, error and long text where they apply; 0 axe violations; text contrast meets WCAG 2.2 AA. AC4 Controls are at least 24 x 24 CSS px in compact density and work by keyboard with a visible focus. AC5 The tokens above have the v3 values; every component corner is square; accent and focus are ink.
- **QA tests first:** token parity check and v3 value check; raw-colour lint control; no radius or violet (`#4a3fa8`, `#b3a9ff`) in built CSS; VerdictBadge (three words, icon present, unknown value never PASS); story axe run; visual baselines in both themes; Button keyboard and target-size specs.

**UI-3b Data components** (TES-28, **start approved 2026-11-25**) · ui-dev · **dark** with green stories, axe and visual tests (the PO reviews before merge, per the 2026-11-25 decision) · ~380 lines · depends on UI-3a
- Table (TanStack Table 9), Tabs, EmptyState; density switch. v3 hairlines, no cards.
- AC1 Table: header cells, caption, sort state exposed to assistive technology, keyboard sorting, empty and error states. AC2 Tabs follow the WAI-ARIA keyboard pattern (arrows, Home, End). AC3 Both densities and themes have visual baselines; all 500 rows of a test table render without paging (TanStack Virtual only if measurably slow). AC4 The runtime package tree is recorded; growth beyond UI-2's baseline needs an ADR-0005 line. If Table or Tabs comes to render a verdict or evidence, that code is lit.
- **QA tests first:** Table sort and Tabs keyboard specs; compact target-size check; story axe run; visual baselines; 500-row render; dependency count.

**UI-3c Left-side task navigation** (TES-29, **start approved 2026-11-25**) · ui-dev · **lit** (screen design) · ~350 lines · depends on UI-3b; follows v3 (no logo: UI-3f)
- App shell: header, main, evidence register as a **bottom** dock (**PO, 2026-11-28**; empty slot, UI-4b fills it), full-height navigation rail on the **left**. Item names come from v3; the app links only to routes that exist. Until UI-3f the brand cell holds the text "Tesseract ID".
- AC1 The rail is 200 px expanded (icon and word) and 56 px collapsed (icon, name on hover **and** focus); collapsed by default below 1180 px. AC2 At 720 px and below the rail is a labelled Menu button in the header that opens the same list; Escape closes it and returns focus to the button. AC3 Items keep one fixed order on every page; the current page has `aria-current`, weight and a bar, not colour alone (v3 shows weight and background only; the bar is kept). AC4 Focus order is skip links, header, navigation, main, evidence register. AC5 The evidence register stays a bottom dock; opening it from an evidence id moves focus to that record, Escape returns focus to the id, and it never hides the focused element. AC6 No sideways page scroll at 320 CSS px; targets are at least 24 x 24 CSS px; 0 axe and 0 CSP violations in both themes.
- **QA tests first:** `nav.spec.ts` (widths, collapse, hover and focus names, order, `aria-current`, no dead links); `nav-phone.spec.ts` (Menu, Escape, focus return); `evidence-dock.spec.ts` (position, focus, Escape, no obscured focus); 320 px reflow; axe, CSP and visual baselines at 1440, 1024 and 390 px.

**UI-3f Moving logo** (split from UI-3c, **start approved 2026-11-25 as part of UI-3c**; size exception open: P10) · ui-dev · **lit** (brand, shell) · ~280 lines plus keyframes · depends on UI-3c
- **Why split:** UI-3c is already ~350 lines. The v3 motion is 8 keyframe sets of 25 stops, about 600 lines once formatted. **Size exception (Proposed, P10):** that keyframe file is copied unchanged from the approved design's output and counts as generated; everything else counts.
- Design: `.mk mv in small` in v3: 6 s cycle (5 s moving, 1 s still), depth 0.1, move 2.3, Calm. Keyframes in a stylesheet; `--paper` is the surface behind the mark. A small external script applies the saved pause before first paint and sets the hidden-tab flag; it never moves anything.
- AC1 **Collapsed** shows the mark only; **open** shows mark and name; phone header shows the mark, and the name where it fits (v3 hides it below 380 px). AC2 **CSS only:** the logo's keyframes change only `transform` and `opacity`; no SMIL, no script-driven motion, no inline `style` or script in the HTML, no `data:` URL; 0 CSP violations. AC3 A keyboard-operable **Pause motion / Play motion** button, at least 24 x 24 px, holds the current frame, is remembered across reloads, and still works when storage is blocked (WCAG 2.2.2). AC4 Under `prefers-reduced-motion` the still mark shows and nothing animates, whatever was saved. AC5 A hidden tab pauses the motion; returning resumes it only if the user had not paused it. AC6 Favicon and print show the still mark: the favicon is an SVG **file** that also reads on a dark tab (the mock's `data:` icon with its inner `<style>` cannot be copied as is). AC7 Opening or closing the rail moves neither the mark nor the header or rail icons, and does not restart the animation; the main area moves once to the new rail edge, as in v3. AC8 Mark and name expose exactly **one** accessible name, "Tesseract ID", in every state, and the SVG parts are hidden from assistive technology. AC9 The moving logo is visible on **all** pages, including error, empty and not-found pages (PO, 2026-11-25): it sits in the shell, outside the page error boundary; this story adds a minimal not-found and error page if none exists. Later pages (e.g. login) inherit this rule.
- **QA tests first:** `logo.spec.ts`: AC1 visibility in open, collapsed, 720 and 320 px; AC2 parse the logo's keyframes in the built CSS (control: a keyframe on `width` fails), CSP and no `data:`/`style=`/SMIL; AC3 keyboard, frozen `currentTime`, reload, storage-blocked; AC4 no running animation with reduced motion, even with a saved "on"; AC5 set the hidden state, dispatch `visibilitychange`, both resume cases; AC6 favicon content type and no `<style>`, print media has no running animation; AC7 bounding boxes and the same running animation before and after the toggle; AC8 exactly one named image in the accessibility tree; AC9 on every registered route (a route missing from the test's list fails), an unknown URL, an empty page and a page forced to throw, at 1440 and 320 px, the mark is in view and its animation is running. Visual baselines: the still frame in both themes, at 5 frozen times compared with the approved frames.

**UI-3d and UI-3e (queue and verdict charts): NOT approved to start**; rules and stories are in [UI-frontend-later.md](UI-frontend-later.md). The bars in UI-4e are approved for the verdict screen only and do not wait for them.

### UI-4 Verdict review (mocked)
**Depends on:** UI-3c (UI-4a, UI-4b); UI-4c to UI-4e also on UI-3f (Pause, P10); none on UI-3d or UI-3e. **v3 decides the layout:** one flat sheet, in the order verdict, why, what changes, who is affected, then Proof, Reach, Cause, Limits. **The FAIL screen is complete only when UI-4a to UI-4e have all merged** (PO, 2026-11-25). RISK and PASS follow `verdict-risk-v3.html` and `verdict-pass-v3.html` on `tes-19` (drafts, **pending PO review**; a block they add that is not listed here is not in scope). "Open impact graph" is left out until its route exists (UI-9). Not blocked by C2 or C12. The data below is **provisional and not a contract**.

Provisional shape: `verdict`, `title`, `changeId`, `verdictId`, `source`, `checkedAt`; `summary` (`why`, `what`, `who`, optional `next`: each text and evidence ids; untrusted AI text; `next` is v3's line under the answers, with its supplied label); `impactCounts` (gains, loses; supplied); `diff[]` (field, before, after, effect; supplied, never computed); `proof` (kind, ordered steps); `evidence[]` (id, time, user, app, network, outcome before and after); `records[]` (id, kind, detail: the register; several sign-ins share one id in v3); `approximations[]` (what, why, evidence ids); `completeness`. **Added for UI-4c to UI-4e:** `lanes` (title, `steps[]`: name, system; `rows[]`, today first, then one or more "after" rows, each with a label and one cell per step: text, detail, flag `same`/`changed`/`differs`/`couldDiffer`/`approximated`, evidence ids); `state` (value `reading`/`simulating`/`proven`/`broken`/`cannotSay`, step number and name, text, evidence ids); `bars[]` (question, unit, as-of time, period, run or snapshot id, evidence id, `scaleMax`, supplied totals, note, `rows[]`: label and `segments[]` of label, tone, value or a supplied reason for no value); `who[]` (who, gains, loses, users as supplied text, optional bar value, evidence ids; replaces `gains[]`/`loses[]`); `userNames[]` (every user name or id in the data, for the copy check).

Three synthetic fixtures: PingID skip on the corporate network (**FAIL**), Intune minimum OS 14.2 (**RISK**), phishing-resistant MFA for privileged roles (**PASS**). Names and counts are invented for display and labelled "Sample data".

**UI-4a Header, summary, impact** (TES-30, **start approved 2026-11-25**) · ui-dev · **lit** (screen design) · ~350 lines
- AC1 For each fixture the first 1280 x 800 view shows verdict, title, source, time, summary and gains/loses counts **taken from the fixture**. AC2 A RISK screen shows why and the evidence completeness above the fold; missing `approximations` or `completeness` shows an error state, not a clean verdict. AC3 HTML or script in any field renders as text. AC4 Fixtures ship only in `--mode mock`; the normal build contains none.
- **QA tests first:** `verdict-header.spec.ts` x3 (viewport check, v3 section order); `untrusted-text.spec.ts` (script, HTML, long and bidi text in every string field); `risk-honesty.spec.ts` (missing limits never look clean); `bundle.spec.ts` (no fixture marker in the normal build; control: present in the mock build).

**UI-4b Diff, proof, evidence, limits** (TES-31, **start approved 2026-11-25**) · ui-dev · **lit** · ~380 lines · depends on UI-4a
- AC1 Semantic diff shows field, before, after and effect without relying on colour. AC2 Proof or counterexample is an ordered list; each evidence row shows its id and sits in UI-3c's bottom register. AC3 "What we could not model exactly" is always present and says "Nothing reported" for an empty list; diff and limits never fold (v3). AC4 Everything built so far on the three screens can be reviewed by keyboard only; 0 axe and 0 CSP violations in both themes. AC5 An evidence id with no record shows an error, never an empty record. The PO 10-second check moved to UI-4e. **Changed 2026-11-25:** UI-4a and UI-4b stop at text and tables. UI-4a leaves the header slot (state, copy) and UI-4b the lane and Reach slots; nothing is built in a slot and then replaced.
- **QA tests first:** `verdict-review.spec.ts` (section content, keyboard-only walk x3, axe, CSP, visual baselines, empty limits list, unresolved evidence id).

**Motion rules for UI-4c to UI-4e** (PO, 2026-11-25; source: `design/BRIEF-motion.md` on `tes-19`). M1 The finished picture is the default CSS; script only adds a class that plays the entrance, so if it fails the final state shows. Verdict, reason, counts and all table text are at full opacity and final value **from the first frame**; numbers never count up. M2 Each group plays once when first seen, and one group at a time (the logo excepted); a **Replay** button per group is keyboard operable and at least 24 x 24 px. M3 UI-3f's **one Pause** stops all of it; a playing group jumps to its final state, because a held half-drawn bar or lane could be misread, and Replay does nothing while paused. M4 Reduced motion, print and a hidden tab show the final state. M5 CSS only changes `transform` and `opacity` (`stroke-dashoffset` for lines); no inline `style` in HTML, no flashing, nothing moves the layout. M6 Hover and focus on a row bring it forward in 150 to 250 ms and quiet the rest; focus does what the pointer does; text contrast still meets AA.
- **Motion QA set** (each story): computed final state equals the still with motion on, off, paused, reduced, printed and with the motion script blocked; text equals the fixture at first paint and at 5 sampled times; plays once, Replay, one group at a time; Pause mid-play; built-CSS property check (control: a keyframe on `width` fails); keyboard equals hover; contrast of quieted text.

**UI-4c Sign-in lanes** · ui-dev · **lit** · ~390 lines · depends on UI-4b, UI-3f. Includes the shared motion helper (M1 to M4) that UI-4e reuses.
- AC1 Lanes are one real table (caption, step and row headers, supplied step order, system under each step); below 720 px it reflows with labels, no sideways scroll at 320 px. AC2 The flag shows as supplied, in words ("Differs from here" on the first supplied `differs`, then "Differs"; "Changed, as intended"; "Could differ"; "Approximated") and by outline or hatching, not colour alone; the browser never compares the cell texts. AC3 A missing or unknown flag reads "Cannot say", never unflagged; a missing cell, an unequal cell count or no lanes shows an error state. AC4 Motion: today's connectors draw step by step, then each "after" lane; on FAIL it ends at the break outline, the last thing to land; under 3 s in all. Cell text and flag words never fade. AC5 M1 to M6; evidence ids open the register; 0 axe and 0 CSP violations in both themes.
- **QA tests first:** `lanes.spec.ts` (header associations, 2 and 3 rows, each flag, same text with `differs` and different text with `same` shown as supplied, unknown flag, unequal cells, empty, script/bidi text, 320 px, evidence focus and return); draw order ends at the break; motion QA set; axe, CSP, visual baselines of the final state.

**UI-4d State element and "Copy for the ticket"** · ui-dev · **lit** · ~370 lines · depends on UI-4b, UI-3f
- AC1 The five v3 states (Reading, Simulating, Proven, Broken, Cannot say) each have a **text equivalent** beside them (e.g. "Broken at step 2: second factor") and a still that tells them apart without colour or motion; the SVG is hidden from assistive technology. AC2 Only Reading and Simulating move (Storybook only: no verdict screen is in those states); Pause and reduced motion show their stills. AC3 An unknown or missing state shows "Cannot say"; a Broken without a step that exists in `lanes` shows an error. Allowed pairs are FAIL/Broken, RISK/Cannot say, PASS/Proven; any other pair, or an UNKNOWN verdict with anything but Cannot say, shows "State and verdict disagree", never Proven. The browser reads both and changes neither.
- AC4 Copy builds **plain text from supplied fields only** (v3's lines and labels: id, verdict, title, verdict id and time, why, what, who, next, limits' evidence ids, AI-wording note); no HTML, lane, proof or sign-in evidence text. Line breaks, control and bidi characters in a field become a space, so a field cannot forge a line. AC5 **Never user names (P8 open):** if any `userNames` entry occurs in the text (any case), or `userNames` is missing, nothing is copied and it says "Not copied: the text may contain a user name". AC6 A live status says "Copied" only after the clipboard resolves; if it is blocked or absent it says "Not copied" and shows the same text selected, as v3. An unknown verdict copies as UNKNOWN; a missing required field refuses. The text is never logged, stored or sent.
- **QA tests first:** `state.spec.ts` (five states, unknown, missing, step out of range, all verdict/state pairs, stills differ in greyscale, Pause, reduced motion); `copy.spec.ts` (exact clipboard text x3, forged newline, bidi, HTML, name in each field and case, missing `userNames`, rejected and absent clipboard, unknown verdict, missing field, no request and empty storage); axe, CSP, visual baselines.

**UI-4e Reach bars and complete screen** · ui-dev · **lit** · ~390 lines (over 400: the `who` table becomes UI-4f) · depends on UI-4c, UI-4d
- **Built once:** this story builds ChartFrame (question, as-of, run or snapshot id, evidence link, error state) and Bar in `components/ui/`. It needs nothing from UI-3d. UI-3d and UI-3e, if approved, reuse and extend them; UI-3e's before/after sign-ins chart is this one. Nothing else from them is built. No chart library; SVG width attributes instead of v3's inline `style`.
- AC1 The v3 FAIL blocks: sign-ins today and after (stacked, one scale, word key, outline against fill), apps, and the `who` table with bars; each bar sits in the row of a real table with its supplied value, unit and order. RISK and PASS use the same parts. AC2 **The browser counts nothing:** it prints every supplied value and total unchanged, even if they disagree, and only scales values by `scaleMax` from zero. No percentage or difference is derived. AC3 Zero draws no bar and prints 0; a missing value prints its supplied reason or "Not supplied", never 0. Negative, non-numeric, or a bar beyond `scaleMax`: the values stay, the bar is replaced by "Cannot draw", never clipped. Missing as-of, unit, run or snapshot id, evidence id or `scaleMax` shows the error state. An unknown tone is a plain outline. AC4 Motion: bars grow from zero once, each **under 600 ms**, staggered in reading order, by `transform`. AC5 M1 to M6; 320 px without sideways scroll; keyboard; 0 axe and 0 CSP violations in both themes. AC6 **Complete FAIL screen:** bars, lanes, state and copy are all present in v3's order; **PO 10-second check** for each fixture (what changes, who, why), recorded in the PR.
- **QA tests first:** `bars.spec.ts` (bar length to value property test, shared scale, inconsistent totals unchanged, zero against missing, negative/NaN/overflow, each missing field, unknown tone, injection); `fail-complete.spec.ts` (all four present, section order, keyboard walk); motion QA set; axe, CSP, reflow, visual baselines of the final state.

### UI-5 to UI-10
**Not approved.** Detail, dependencies and sequence: [UI-frontend-later.md](UI-frontend-later.md). The impact graph (UI-9) gets the same motion rules.

## 7. Dependency summary
| Story | UI before | C1 | C2 | C12 |
|---|---|---|---|---|
| UI-2a/b, UI-3a/b | section 4, then in order | no | no | no |
| UI-3c · UI-3f | UI-3b · UI-3c | no | no | no |
| UI-3d · UI-3e (not approved) | UI-3b, UI-3c, UI-4e · UI-3d | no | no | no |
| UI-4a · UI-4b | UI-3c · UI-4a | no (a draft helps with names) | no | no |
| UI-4c · UI-4d · UI-4e | UI-4b, UI-3f · UI-4b, UI-3f · UI-4c, UI-4d | no | no | no |

## 8. Sequence
Weeks start Monday. Dates assume every section 4 item is done by Sat 28 Nov 2026 and each PO review is in time; otherwise all shift. Estimates are judgement, about two small stories a week. Charts and later stories have no dates until approved.

| Week | Work | Saturday demo |
|---|---|---|
| W1 · 30 Nov | UI-2a, UI-2b | Empty page, both themes, gates red on control cases |
| W2 · 7 Dec | UI-3a, UI-3b | Storybook |
| W3 · 14 Dec | UI-3c, UI-3f | Left navigation and moving logo |
| W4 · 21 Dec | UI-4a, UI-4b | Three mocked verdicts in text and tables |
| W5 · 28 Dec | UI-4c, UI-4d | Lanes, state element, copy |
| W6 · 4 Jan | UI-4e | **Complete FAIL screen**; 10-second check |

## 9. Risks
| Risk | Response |
|---|---|
| Base UI, Tailwind and React Flow under CSP unproven | CSP spec from UI-2a; if a library fails, use its nonce/no-inline-style switch or replace it. Never `unsafe-*` for scripts; any style exception is lit |
| Mock shape differs from C12 | One provisional file, deleted in UI-8b; about one story of rework accepted |
| UI uses PO review time (most stories are lit) | One UI story in flight, inside the limit of 2; PO can pause after UI-4 |
| npm supply chain | D12, frozen lockfile, blocked scripts, OSV, no CI secrets, official shadcn registry only |
| Agents know older APIs | Lines in ADR-0004; local docs; exact pins |
| Flaky visual tests (Windows dev machines) | Baselines only from the pinned Linux image; QA owns them |
| A pretty screen hides uncertainty | `risk-honesty` and unknown-value tests; RISK reasons above the fold |
| Copy: a user name missing from `userNames` cannot be recognised in AI text; the clipboard API needs HTTPS or localhost | The producer must list every name (C12, P8); blocked clipboard falls back to selected text |
| Logo: designer says Inside out looks target-like at 24 px and briefly shrinks (recommended Breathe); likeness, trademark, GPU and battery cost **UNVERIFIED** | PO chose Inside out; only the keyframe file changes if reversed |

## 10. What the PO must decide (open unless marked)
| # | Decision | Recommendation | Needed by |
|---|---|---|---|
| P1 | What "Pilot" means | Working definition in section 1 | UI-10 (scope check now) |
| P2-P5, P7, P9 | Open; needed only by later stories | In the later file | UI-7a on |
| P6 | Start UI before C15, and is UI-4 on provisional data acceptable | **Decided: yes** (PO, 2026-11-24); PO may stop after UI-4 | Done |
| P8 | Verdict evidence shows user names (PII): who may see them, and retention | PO decision; no recommendation yet | UI-8a |
| P10 | New: is UI-3f's keyframe size exception accepted? (Its start is already covered by UI-3c's approval) | Yes | UI-3f, so also UI-4c to UI-4e (Pause) |
| P11 | New: v3 uses Windows' Segoe UI, absent on the Linux CI image: which self-hosted font? | **Proposed in UI-3a's PR:** A Selawik (metric-compatible, OFL 1.1, reserved name, TTFs from a release zip) or **B `@fontsource-variable/open-sans` 5.3.0 (recommended:** OFL 1.1, woff2, lockfile-hashed). Details: [ADR-0004](../adr/0004-baseline-versions.md#ui-3a-additions-tes-27-proposed-2026-12-01-lit-the-po-reads-them-with-the-pr) | UI-3a |
| P12 | v3's bars, lanes, state element and "Copy for the ticket" on the first FAIL screen | **Decided: include them** (PO, 2026-11-25: "Yes, include them"), UI-4c to UI-4e. **Still open:** the bottom evidence dock (recommended: yes) | Dock: UI-3c |
