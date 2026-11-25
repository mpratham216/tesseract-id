# Plan: web console (UI-2 to Pilot)

- **Issue:** TES-20 · **Date:** 2026-11-24, updated 2026-11-25 · **Author:** Architect (Claude Opus 5.5)
- **Status:** **Start approved by the PO:** UI-2a (TES-23, 2026-11-24); UI-2b (TES-26), UI-3a (TES-27), UI-3b (TES-28), UI-3c (TES-29), UI-4a (TES-30) and UI-4b (TES-31) (2026-11-25): one after another, tests first, mock data only, **PO review before each merge**. **Not approved to start:** charts (UI-3d, UI-3e), login, real data and everything in [UI-frontend-later.md](UI-frontend-later.md). UI-3c was approved as "left navigation with the moving logo", so the start of its split UI-3f is covered; only UI-3f's keyframe size exception is open (P10). D1-D12 and P6 are decided; the other P items are open (section 10). **Wording Proposed until the PO reads it:** the PR #21 findings carried here and in ADR-0005, and the 2026-11-25 story detail.
- **Inputs:** [UI stack research](../research/ui-stack.md) (TES-17, PR #21; the link works once it merges) · [ADR-0005](../adr/0005-ui-stack.md) (Accepted) · [ADR-0004](../adr/0004-baseline-versions.md) web lines · **v3 design**: `design/verdict-fail-v3.html` and `design/logo-motion.html` on `tes-19-console-designs` (TES-19) · [delivery plan](../01-delivery-plan.md)
- **Evidence:** versions and product facts come from the research (read 2026-11-23), except Node, pnpm, Vite and Playwright, re-checked in ADR-0004. Everything else is a design choice or marked **UNVERIFIED**.

## 1. Goal and scope
**Goal:** a practitioner opens a verdict and can say in 10 seconds what changes, who is affected and why. First with synthetic data, then with real verdicts at the Pilot.

**"Pilot" is not defined in the delivery plan (UNVERIFIED).** Working definition, for the PO to confirm (P1): *an authenticated user of one pilot organisation reviews real C12 verdicts, read-only, on a same-origin console with no internet access at runtime.*

**In scope:** `web/`, its gates, design system, left-side task navigation, moving logo, six chart components, mocked review, serving from the platform, API client, BFF login, real verdicts, one small explanatory graph, pilot readiness.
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

**Look (PO, 2026-11-25):** **v3 is approved "for now"** and replaces the direction B and round 3 screens where they differ; pages will be made more dynamic later. v3 draws only the FAIL screen: what it does not draw (PASS, RISK, UNKNOWN) follows direction B and the PO sees it in that story's review.
**Logo (PO, 2026-11-25):** Moved cell mark plus One bar name, motion **Inside out**, always moving. Navigation collapsed: mark only; open: mark and name.
**Navigation side (PO, 2026-11-24 evening):** on the **left**; the earlier "right side" is withdrawn.

## 3. Repository layout
Folders appear only when a story needs them.

| Path | Content | Owner | First story |
|---|---|---|---|
| `web/package.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml` | Exact pins; `minimumReleaseAge` 7 days; `trustPolicy: no-downgrade` | ui-dev | UI-2a |
| `web/src/app/` | Entry, routes, shell | ui-dev | UI-2a |
| `web/.storybook/` | Storybook (telemetry off) | ui-dev | UI-2a |
| `web/src/styles/tokens.css` | Semantic tokens: light/dark, two densities | ui-dev (lit) | UI-3a |
| `web/src/components/ui/` | Components copied from the official shadcn registry, plus ours; stories beside each | ui-dev | UI-3a |
| `web/src/features/verdict/` | Verdict review sections | ui-dev | UI-4a |
| `web/src/provisional/verdict.ts` | Provisional type; **deleted in UI-8b** | ui-dev (shape: section 6) | UI-4a |
| `web/src/api/generated/` | Generated client, committed, never hand-edited | generated (dark) | UI-6 |
| `web/tests/` | Playwright specs, synthetic fixtures, visual baselines | **QA** | UI-2a |
| `contracts/api/console-v1.yaml` | Console API; its C12 schemas reference C1/C12 contracts | Architect (lit) | UI-6 |
| `platform/.../console/` | New Modulith module: login, session, SPA serving, read API (name indicative) | Java dev (lit) | UI-5 |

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
| Each chart (3d, 3e) | default, empty, error, long labels, unknown value |
| Verdict sections (4a, 4b) | FAIL, RISK, PASS, unknown verdict, missing data |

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
- App shell: header, main, evidence register as a **bottom** dock (**designer's recommendation, PO not yet asked**; empty slot, UI-4b fills it), full-height navigation rail on the **left**. Item names come from v3; the app links only to routes that exist. Until UI-3f the brand cell holds the text "Tesseract ID".
- AC1 The rail is 200 px expanded (icon and word) and 56 px collapsed (icon, name on hover **and** focus); collapsed by default below 1180 px. AC2 At 720 px and below the rail is a labelled Menu button in the header that opens the same list; Escape closes it and returns focus to the button. AC3 Items keep one fixed order on every page; the current page has `aria-current`, weight and a bar, not colour alone (v3 shows weight and background only; the bar is kept). AC4 Focus order is skip links, header, navigation, main, evidence register. AC5 The evidence register stays a bottom dock; opening it from an evidence id moves focus to that record, Escape returns focus to the id, and it never hides the focused element. AC6 No sideways page scroll at 320 CSS px; targets are at least 24 x 24 CSS px; 0 axe and 0 CSP violations in both themes.
- **QA tests first:** `nav.spec.ts` (widths, collapse, hover and focus names, order, `aria-current`, no dead links); `nav-phone.spec.ts` (Menu, Escape, focus return); `evidence-dock.spec.ts` (position, focus, Escape, no obscured focus); 320 px reflow; axe, CSP and visual baselines at 1440, 1024 and 390 px.

**UI-3f Moving logo** (split from UI-3c, **start approved 2026-11-25 as part of UI-3c**; size exception open: P10) · ui-dev · **lit** (brand, shell) · ~280 lines plus keyframes · depends on UI-3c
- **Why split:** UI-3c is already ~350 lines. The v3 motion is 8 keyframe sets of 25 stops, about 600 lines once formatted. **Size exception (Proposed, P10):** that keyframe file is copied unchanged from the approved design's output and counts as generated; everything else counts.
- Design: `.mk mv in small` in v3: 6 s cycle (5 s moving, 1 s still), depth 0.1, move 2.3, Calm. Keyframes in a stylesheet; `--paper` is the surface behind the mark. A small external script applies the saved pause before first paint and sets the hidden-tab flag; it never moves anything.
- AC1 **Collapsed** shows the mark only; **open** shows mark and name; phone header shows the mark, and the name where it fits (v3 hides it below 380 px). AC2 **CSS only:** keyframes change only `transform` and `opacity`; no SMIL, no script-driven motion, no inline `style` or script in the HTML, no `data:` URL; 0 CSP violations. AC3 A keyboard-operable **Pause motion / Play motion** button, at least 24 x 24 px, holds the current frame, is remembered across reloads, and still works when storage is blocked (WCAG 2.2.2). AC4 Under `prefers-reduced-motion` the still mark shows and nothing animates, whatever was saved. AC5 A hidden tab pauses the motion; returning resumes it only if the user had not paused it. AC6 Favicon and print show the still mark: the favicon is an SVG **file** that also reads on a dark tab (the mock's `data:` icon with its inner `<style>` cannot be copied as is). AC7 Opening or closing the rail moves neither the mark nor the header or rail icons, and does not restart the animation; the main area moves once to the new rail edge, as in v3. AC8 Mark and name expose exactly **one** accessible name, "Tesseract ID", in every state, and the SVG parts are hidden from assistive technology. AC9 The moving logo is visible on **all** pages, including error, empty and not-found pages (PO, 2026-11-25): it sits in the shell, outside the page error boundary; this story adds a minimal not-found and error page if none exists. Later pages (e.g. login) inherit this rule.
- **QA tests first:** `logo.spec.ts`: AC1 visibility in open, collapsed, 720 and 320 px; AC2 parse the built CSS (control: a keyframe on `width` fails), CSP and no `data:`/`style=`/SMIL; AC3 keyboard, frozen `currentTime`, reload, storage-blocked; AC4 no running animation with reduced motion, even with a saved "on"; AC5 set the hidden state, dispatch `visibilitychange`, both resume cases; AC6 favicon content type and no `<style>`, print media has no running animation; AC7 bounding boxes and the same running animation before and after the toggle; AC8 exactly one named image in the accessibility tree; AC9 on every registered route (a route missing from the test's list fails), an unknown URL, an empty page and a page forced to throw, at 1440 and 320 px, the mark is in view and its animation is running. Visual baselines: the still frame in both themes, at 5 frozen times compared with the approved frames.

**Rules for both chart stories (UI-3d, UI-3e: NOT approved to start).** Synthetic data in Storybook, labelled "Sample data", on a **provisional** prop shape, not a contract. No chart library: HTML tables and SVG (Recharts would need an ADR line). Every value, total, percentage, age band and order is supplied. **The browser counts nothing:** it only scales supplied values to lengths, on a zero-based axis. Missing as-of time, run id or evidence link, or missing data, shows an error state, never zero or PASS.

**UI-3d Queue charts** · ui-dev · **lit** (design) · ~380 lines · depends on UI-3b; UI-3c for the evidence link target
- ChartFrame (question as title, short description, as-of time, run id, evidence link, equivalent table); **stacked verdicts per week**; **waiting by age**; **failures by check**.
- AC1 Each chart shows its as-of time, run id and evidence link, and an equivalent table with the same values in the same order, visible to everyone. AC2 Every printed value equals the supplied value, even when supplied totals do not match their parts. AC3 Verdict segments use word and pattern as well as colour (FAIL on the baseline); zero draws no bar; an unknown verdict is "UNKNOWN", never PASS. AC4 Age bands and checks link to the supplied filtered list; order is as supplied. AC5 Empty, error and long-label states exist; no sideways page scroll at 320 px; keyboard reachable; 0 axe and 0 CSP violations in both themes.
- **QA tests first:** chart/table equivalence property test; value-pass-through test (inconsistent totals shown unchanged); missing-metadata and zero-versus-missing specs; unknown verdict; text injection; keyboard, axe, CSP, reflow, visual baselines.

**UI-3e Verdict charts** · ui-dev · **lit** (design) · ~350 lines · depends on UI-3d
- **Vendor coverage matrix**; **before/after sign-ins**; **RISK step strip**.
- AC1 UI-3d AC1, AC2 and AC5 hold for all three. AC2 The matrix says exact, approximated or not modelled **in words**; a missing cell is "Unknown", never exact. AC3 Before and after bars share one scale and one supplied unit; the difference is shown only if supplied. AC4 The step strip is an ordered list that names every approximated step and its supplied reason, with hatching as well as text; a RISK with no approximated step shows an error state.
- **QA tests first:** the UI-3d set for each chart; missing-cell spec; shared-scale spec; no-derived-difference spec; step order and missing-reason specs.

### UI-4 Verdict review (mocked)
**Depends on:** UI-3c (not on UI-3d, UI-3e or UI-3f). **v3 decides the layout:** one flat sheet, in the order verdict, why it fails, what changes, who is affected, then Proof, Reach, Cause, Limits. Until P12, v3's bars, state element, sign-in lanes and "Copy for the ticket" are left out; their values show as tables and text. Not blocked by C2 or C12. The data below is **provisional and not a contract**.

Provisional shape: `verdict`, `title`, `source`, `checkedAt`; `summary` (untrusted AI text); `impactCounts` (gains, loses; supplied); `gains[]`, `loses[]` (subject, resource, effect); `diff[]` (field, before, after, effect; supplied, never computed); `proof` (kind, ordered steps); `evidence[]` (id, time, user, app, outcome before and after); `approximations[]` (what, why); `completeness`.

Three synthetic fixtures: PingID skip on the corporate network (**FAIL**), Intune minimum OS 14.2 (**RISK**), phishing-resistant MFA for privileged roles (**PASS**). Names and counts are invented for display and labelled "Sample data".

**UI-4a Header, summary, impact** (TES-30, **start approved 2026-11-25**) · ui-dev · **lit** (screen design) · ~350 lines
- AC1 For each fixture the first 1280 x 800 view shows verdict, title, source, time, summary and gains/loses counts **taken from the fixture**. AC2 A RISK screen shows why and the evidence completeness above the fold; missing `approximations` or `completeness` shows an error state, not a clean verdict. AC3 HTML or script in any field renders as text. AC4 Fixtures ship only in `--mode mock`; the normal build contains none.
- **QA tests first:** `verdict-header.spec.ts` x3 (viewport check, v3 section order); `untrusted-text.spec.ts` (script, HTML, long and bidi text in every string field); `risk-honesty.spec.ts` (missing limits never look clean); `bundle.spec.ts` (no fixture marker in the normal build; control: present in the mock build).

**UI-4b Diff, proof, evidence, limits** (TES-31, **start approved 2026-11-25**) · ui-dev · **lit** · ~380 lines · depends on UI-4a
- AC1 Semantic diff shows field, before, after and effect without relying on colour. AC2 Proof or counterexample is an ordered list; each evidence row shows its id and sits in UI-3c's bottom register. AC3 "What we could not model exactly" is always present and says "Nothing reported" for an empty list; diff and limits never fold (v3). AC4 All three screens can be fully reviewed by keyboard only; 0 axe and 0 CSP violations in both themes. AC5 **PO 10-second check:** for each fixture the PO states what changes, who and why; recorded in the PR.
- **QA tests first:** `verdict-review.spec.ts` (section content, keyboard-only walk x3, axe, CSP, visual baselines, empty limits list).

### UI-5 to UI-10
**Not approved.** Detail, dependencies and sequence, text unchanged: [UI-frontend-later.md](UI-frontend-later.md).

## 7. Dependency summary
| Story | UI before | C1 | C2 | C12 |
|---|---|---|---|---|
| UI-2a/b, UI-3a/b | section 4, then in order | no | no | no |
| UI-3c · UI-3f | UI-3b · UI-3c | no | no | no |
| UI-3d · UI-3e (not approved) | UI-3b, UI-3c · UI-3d | no | no | no |
| UI-4a/b | UI-3c | no (a draft helps with names) | no | no |

## 8. Sequence
Weeks start Monday. Dates assume every section 4 item is done by Sat 28 Nov 2026 and each PO review is in time; otherwise all shift. Estimates are judgement, about two small stories a week. Charts and later stories have no dates until approved.

| Week | Work | Saturday demo |
|---|---|---|
| W1 · 30 Nov | UI-2a, UI-2b | Empty page, both themes, gates red on control cases |
| W2 · 7 Dec | UI-3a, UI-3b | Storybook |
| W3 · 14 Dec | UI-3c, UI-3f | Left navigation and moving logo |
| W4 · 21 Dec | UI-4a, UI-4b | Three mocked verdicts; 10-second check |

## 9. Risks
| Risk | Response |
|---|---|
| Base UI, Tailwind and React Flow under CSP unproven | CSP spec from UI-2a; if a library fails, use its nonce/no-inline-style switch or replace it. Never `unsafe-*` for scripts; any style exception is lit |
| C12 slips, so the Pilot slips | UI-2 to UI-6 are independent; we stop rather than invent verdict shapes |
| Mock shape differs from C12 | One provisional file, deleted in UI-8b; about one story of rework accepted |
| UI uses PO review time (most stories are lit) | One UI story in flight, inside the limit of 2; PO can pause after UI-4 |
| npm supply chain | D12, frozen lockfile, blocked scripts, OSV, no CI secrets, official shadcn registry only |
| Agents know older APIs | Lines in ADR-0004; local docs; exact pins |
| Flaky visual tests (Windows dev machines) | Baselines only from the pinned Linux image; QA owns them |
| Login story over size or wrong | Split 7a/7b, opus, negative tests first; split again if over 400 |
| In-memory sessions end on restart and allow one instance | Accepted for the Pilot (P4); revisit at C16 |
| A pretty screen hides uncertainty | `risk-honesty` and unknown-value tests; RISK reasons above the fold |
| No data source for the charts yet (weekly history, replay totals) | Storybook only until a contract supplies every number (P9) |
| Logo: designer says Inside out looks target-like at 24 px and briefly shrinks (recommended Breathe); likeness, trademark, GPU and battery cost **UNVERIFIED** | PO chose Inside out; only the keyframe file changes if reversed |

## 10. What the PO must decide (open unless marked)
| # | Decision | Recommendation | Needed by |
|---|---|---|---|
| P1 | What "Pilot" means | Working definition in section 1 | UI-10 (scope check now) |
| P2 | Which IdP signs console users in, and which role may read verdicts | PO names one test IdP; one read-only role for the Pilot | UI-7a |
| P3 | Confirm: the console's OIDC client secret lives only in Vault, read through `credentials`, with the login registration separate from connector credentials | Yes (PR #21 finding 1; ADR-0005 rule 5) | UI-7a |
| P4 | Session store: server memory or Postgres | Memory, single instance; no tokens at rest | UI-7a |
| P5 | Pilot console is read-only (no approve/reject) | Yes | UI-8a |
| P6 | Start UI before C15, and is UI-4 on provisional data acceptable | **Decided: yes** (PO, 2026-11-24); PO may stop after UI-4 | Done |
| P7 | May the Pilot ship without the graph | Yes, list version is enough | UI-9 |
| P8 | Verdict evidence shows user names (PII): who may see them, and retention | PO decision; no recommendation yet | UI-8a |
| P9 | Which real screens show the charts, and is stored verdict history promised? | Decide with the C12 contract; add a story after UI-8b | Before any chart uses real data |
| P10 | New: is UI-3f's keyframe size exception accepted? (Its start is already covered by UI-3c's approval) | Yes | UI-3f |
| P11 | New: v3 uses Windows' Segoe UI, absent on the Linux CI image: which self-hosted font? | An open-licence sans close to it; proposed in UI-3a's PR | UI-3a |
| P12 | New: v3's bars (a chart), state element, lanes and "Copy for the ticket" need fields the mock lacks: add to UI-4 or a later story? Also confirm the bottom evidence dock | A later story; dock yes | UI-4a; dock UI-3c |
