# Plan: web console (UI-2 to Pilot)

- **Issue:** TES-20 · **Date:** 2026-11-24 · **Author:** Architect (Claude Opus 5.5)
- **Status:** **Only the start of UI-2a (TES-23) is approved** (PO in chat, 2026-11-24). Every other story is Proposed and needs its own PO approval before it starts. D1-D12 and P6 are decided; P1-P5, P7 and P8 are open, and P9 is new (section 10). **2026-11-25:** the PO asked to carry 7 findings from PR #21's review; they are in this plan and ADR-0005, **wording Proposed until the PO reads it**.
- **Inputs:** [UI stack research](../research/ui-stack.md) (TES-17, PR #21; the link works once it merges) · [ADR-0005](../adr/0005-ui-stack.md) (Accepted) · [ADR-0004](../adr/0004-baseline-versions.md) web lines · round 2 design, direction B (TES-19) · [delivery plan](../01-delivery-plan.md)
- **Evidence:** versions and product facts come from the research (read 2026-11-23), except Node, pnpm, Vite and Playwright, re-checked in ADR-0004. Everything else is a design choice or marked **UNVERIFIED**.

## 1. Goal and scope
**Goal:** a practitioner opens a verdict and can say in 10 seconds what changes, who is affected and why. First with synthetic data, then with real verdicts at the Pilot.

**"Pilot" is not defined in the delivery plan (UNVERIFIED).** Working definition, for the PO to confirm (P1): *an authenticated user of one pilot organisation reviews real C12 verdicts, read-only, on a same-origin console with no internet access at runtime.*

**In scope:** `web/`, its gates, design system, left-side task navigation, six chart components, mocked review, serving from the platform, API client, BFF login, real verdicts, one small explanatory graph, pilot readiness.
**Out of scope:** approve/reject or any write (decision workflow), tenant-wide graph exploration, an overview screen on real data (P9), admin screens, multi-organisation switching, localisation, mobile layouts beyond phone-width navigation and charts, AI chat, Chromatic, Figma.

**Change to the delivery plan:** it starts UI work at C15; this plan starts earlier (D9, D10). C15 remains the completion of the console. The delivery plan is updated on this branch (2026-11-25).

## 2. Decisions (accepted as recommended by the PO in chat, 2026-11-24)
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
| D9 | UI-2 and UI-3 now; UI-4 after the C1 draft if it is close (sequence only; each story still needs approval) | The sequence shifts |
| D10 | `ui-dev` agent added when UI-2 is approved | No agent may edit `web/` |
| D11 | Fully offline at runtime | UI-10 loses one check |
| D12 | 7-day wait for new npm versions, exception for urgent security fixes only with an OSV/GHSA id and PO approval (ADR-0005 rule 10) | One config line |

**Navigation side (PO, 2026-11-24 evening):** navigation goes on the **left**; the earlier "right side" is withdrawn. This does not approve the round 3 screens or UI-3c.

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
5. PM creates one Linear issue per story below (UI-2a is TES-23).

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
| Each chart (3d, 3e) | default, empty, error, long labels, unknown value |
| Verdict sections (4a, 4b) | FAIL, RISK, PASS, unknown verdict, missing data |

### UI-2 Skeleton and gates
**UI-2a Skeleton** (TES-23, **start approved 2026-11-24**) · ui-dev · **lit** (first dependencies, security config) · ~300 lines · depends on section 4
- AC1 All section 5 gates that exist yet pass on an empty "Tesseract" page; TypeScript 6.0.x strict (TS 7 is incompatible with typescript-eslint today). AC2 Light and dark themes render with 0 axe and 0 CSP violations. AC3 Lint fails on `dangerouslySetInnerHTML` and on any remote URL import. AC4 All dependencies are exact pins; build scripts stay blocked unless listed; install settings match D12. AC5 No off-origin request; Storybook builds with telemetry off.
- **QA tests first:** `e2e/shell.spec.ts` (title, `main` landmark, themes, axe); `e2e/csp.spec.ts` (exact header; fails on any violation; a control page with an inline script **must** be blocked); `e2e/offline.spec.ts` (fails on any off-origin request); `config/` (lint control file must error; pin and pnpm-settings check). All under `web/tests/`. The runner does not exist at QA's commit, so "`web/` cannot install" is the accepted red state for this story only.

**UI-2b CI job** · Platform · **lit** (`.github/workflows/`) · ~120 lines · depends on UI-2a
- AC1 A `web` job runs every gate as its own step, holds no secrets, uses SHA-pinned actions and read-only permissions. AC2 OSV-Scanner also scans `web/pnpm-lock.yaml` (gitleaks already scans the whole repository). AC3 Visual tests run in one digest-pinned Linux Playwright image; a deliberate visible control change fails. AC4 ADR-0004 lists the new actions and image. AC5 A budget check fails when the production package count in `web/pnpm-lock.yaml` exceeds the baseline, which is the count in UI-2a's merged lockfile and is written into ADR-0005.
- **QA tests first:** new cases in `tests/e2e/test_ci_workflow.py` (each gate its own step; lockfile in scan args; image digest; no `secrets.` in the job); budget check with a control (one extra package fails); `web/tests/visual/shell.spec.ts`.

### UI-3 Design system
**UI-3a Tokens and status** · ui-dev · **lit** (token design) · ~380 lines · depends on UI-2b, D6 optional
- Tokens; Button, Badge, VerdictBadge, Panel. Fonts and icons self-hosted.
- AC1 Every semantic token has a light and a dark value; components contain no raw colours. AC2 VerdictBadge always shows icon + the word PASS, FAIL or RISK; an unknown value shows "UNKNOWN", never PASS. AC3 Stories for light, dark, empty, error and long text where they apply; 0 axe violations; text contrast meets WCAG 2.2 AA. AC4 Controls are at least 24 x 24 CSS px in compact density and work by keyboard with a visible focus.
- **QA tests first:** token parity check; raw-colour lint control; VerdictBadge (three words, icon present, unknown value never PASS); story axe run; visual baselines in both themes; Button keyboard and target-size specs.

**UI-3b Data components** · ui-dev · **dark** with green stories, axe and visual tests (PO may look) · ~380 lines · depends on UI-3a
- Table (TanStack Table 9), Tabs, EmptyState; density switch.
- AC1 Table: header cells, caption, sort state exposed to assistive technology, keyboard sorting, empty and error states. AC2 Tabs follow the WAI-ARIA keyboard pattern (arrows, Home, End). AC3 Both densities and themes have visual baselines; all 500 rows of a test table render without paging (TanStack Virtual only if measurably slow). AC4 The runtime package tree is recorded; growth beyond UI-2's baseline needs an ADR-0005 line. If Table or Tabs comes to render a verdict or evidence, that code is lit.
- **QA tests first:** Table sort and Tabs keyboard specs; compact target-size check; story axe run; visual baselines; 500-row render; dependency count.

**UI-3c Left-side task navigation** · ui-dev · **lit** (screen design) · ~350 lines · depends on UI-3b and PO approval of the round 3 screens (TES-19, `tes-19-console-designs` 3bfcfd1)
- App shell: header, main, evidence register as a **bottom** dock (designer's recommendation, PO not yet asked; empty slot, UI-4b fills it), full-height navigation rail on the **left**. Item names come from the approved design; the app links only to routes that exist.
- AC1 The rail is 200 px expanded (icon and word) and 56 px collapsed (icon, name on hover **and** focus); collapsed by default below 1180 px. AC2 At 720 px and below the rail is a labelled Menu button in the header that opens the same list; Escape closes it and returns focus to the button. AC3 Items keep one fixed order on every page; the current page has `aria-current`, weight and a bar, not colour alone. AC4 Focus order is skip links, header, navigation, main, evidence register. AC5 The evidence register stays a bottom dock; opening it from an evidence id moves focus to that record, Escape returns focus to the id, and it never hides the focused element. AC6 No sideways page scroll at 320 CSS px; targets are at least 24 x 24 CSS px; 0 axe and 0 CSP violations in both themes.
- **QA tests first:** `nav.spec.ts` (widths, collapse, hover and focus names, order, `aria-current`, no dead links); `nav-phone.spec.ts` (Menu, Escape, focus return); `evidence-dock.spec.ts` (position, focus, Escape, no obscured focus); 320 px reflow; axe, CSP and visual baselines at 1440, 1024 and 390 px.

**Rules for both chart stories.** Synthetic data in Storybook, labelled "Sample data", on a **provisional** prop shape, not a contract. No chart library: HTML tables and SVG (Recharts would need an ADR line). Every value, total, percentage, age band and order is supplied. **The browser counts nothing:** it only scales supplied values to lengths, on a zero-based axis. Missing as-of time, run id or evidence link, or missing data, shows an error state, never zero or PASS.

**UI-3d Queue charts** · ui-dev · **lit** (design) · ~380 lines · depends on UI-3b; UI-3c for the evidence link target
- ChartFrame (question as title, short description, as-of time, run id, evidence link, equivalent table); **stacked verdicts per week**; **waiting by age**; **failures by check**.
- AC1 Each chart shows its as-of time, run id and evidence link, and an equivalent table with the same values in the same order, visible to everyone. AC2 Every printed value equals the supplied value, even when supplied totals do not match their parts. AC3 Verdict segments use word and pattern as well as colour (FAIL on the baseline); zero draws no bar; an unknown verdict is "UNKNOWN", never PASS. AC4 Age bands and checks link to the supplied filtered list; order is as supplied. AC5 Empty, error and long-label states exist; no sideways page scroll at 320 px; keyboard reachable; 0 axe and 0 CSP violations in both themes.
- **QA tests first:** chart/table equivalence property test; value-pass-through test (inconsistent totals shown unchanged); missing-metadata and zero-versus-missing specs; unknown verdict; text injection; keyboard, axe, CSP, reflow, visual baselines.

**UI-3e Verdict charts** · ui-dev · **lit** (design) · ~350 lines · depends on UI-3d
- **Vendor coverage matrix**; **before/after sign-ins**; **RISK step strip**.
- AC1 UI-3d AC1, AC2 and AC5 hold for all three. AC2 The matrix says exact, approximated or not modelled **in words**; a missing cell is "Unknown", never exact. AC3 Before and after bars share one scale and one supplied unit; the difference is shown only if supplied. AC4 The step strip is an ordered list that names every approximated step and its supplied reason, with hatching as well as text; a RISK with no approximated step shows an error state.
- **QA tests first:** the UI-3d set for each chart; missing-cell spec; shared-scale spec; no-derived-difference spec; step order and missing-reason specs.

### UI-4 Verdict review (mocked)
**Depends on:** UI-3c (not on the charts, UI-3d and UI-3e); **C1 draft if close (D9)** for names. Not blocked by C2 or C12. The data below is **provisional and not a contract**.

Provisional shape: `verdict`, `title`, `source`, `checkedAt`; `summary` (untrusted AI text); `impactCounts` (gains, loses; supplied); `gains[]`, `loses[]` (subject, resource, effect); `diff[]` (field, before, after, effect; supplied, never computed); `proof` (kind, ordered steps); `evidence[]` (id, time, user, app, outcome before and after); `approximations[]` (what, why); `completeness`.

Three synthetic fixtures: PingID skip on the corporate network (**FAIL**), Intune minimum OS 14.2 (**RISK**), phishing-resistant MFA for privileged roles (**PASS**). Names and counts are invented for display and labelled "Sample data".

**UI-4a Header, summary, impact** · ui-dev · **lit** (screen design) · ~350 lines
- AC1 For each fixture the first 1280 x 800 view shows verdict, title, source, time, summary and gains/loses counts **taken from the fixture**. AC2 A RISK screen shows why and the evidence completeness above the fold; missing `approximations` or `completeness` shows an error state, not a clean verdict. AC3 HTML or script in any field renders as text. AC4 Fixtures ship only in `--mode mock`; the normal build contains none.
- **QA tests first:** `verdict-header.spec.ts` x3 (viewport check); `untrusted-text.spec.ts` (script, HTML, long and bidi text in every string field); `risk-honesty.spec.ts` (missing limits never look clean); `bundle.spec.ts` (no fixture marker in the normal build; control: present in the mock build).

**UI-4b Diff, proof, evidence, limits** · ui-dev · **lit** · ~380 lines · depends on UI-4a
- AC1 Semantic diff shows field, before, after and effect without relying on colour. AC2 Proof or counterexample is an ordered list; each evidence row shows its id and sits in UI-3c's bottom register. AC3 "What we could not model exactly" is always present and says "Nothing reported" for an empty list. AC4 All three screens can be fully reviewed by keyboard only; 0 axe and 0 CSP violations in both themes. AC5 **PO 10-second check:** for each fixture the PO states what changes, who and why; recorded in the PR.
- **QA tests first:** `verdict-review.spec.ts` (section content, keyboard-only walk x3, axe, CSP, visual baselines, empty limits list).

### UI-5 Serve the console from the platform
Java dev (routes, headers), Platform (image build stage) · **lit** (security headers, Dockerfile) · ~300 lines · depends on UI-2b, C0
- Design: a Node **build** stage copies `dist/` into the platform image as static resources. No Node at runtime; the Gradle gate stays Java-only.
- AC1 On the local stack `/` and a deep link return the SPA; unknown `/api/**` returns 404 JSON, not the SPA; hashed assets are cacheable, `index.html` is not. AC2 The platform sends the section 5 CSP; UI-2a's CSP and offline specs pass against it. AC3 The `console` module passes `ApplicationModules.verify()` and ArchUnit; existing health endpoints are unchanged; no source maps in the image.
- **QA tests first:** `ConsoleStaticIT` (routes, headers, 404), local-stack case in `tests/e2e/test_local_stack.py`, the e2e specs re-targeted by base URL.

### UI-6 API contract and client
Architect (contract, **lit**, approved first), then ui-dev (generator config; generated code **dark**) · ~250 lines · depends on UI-4b. Not blocked by C1, C2 or C12: v1 starts with `GET /api/session` and `POST /api/logout` plus one error shape.
- AC1 Regenerating gives no git diff in CI. AC2 Hey API is pinned exactly; its tree and advisories are recorded (D4 confirmed or fallback used). AC3 One client instance: same-origin, CSRF header on unsafe methods, 401 goes to login, any other error shows the error state. AC4 A response with a missing required verdict-critical field is an error, never a default.
- **QA tests first:** contract lint, drift check, Playwright route mocks for 200/401/403/500/network failure, CSRF header present on POST and absent on GET.

### UI-7 BFF login
**Depends on:** UI-5, UI-6, **C2 `credentials` module** (OIDC client secret read from Vault, P3), P2, P4.
**UI-7a Platform login** · Java dev, label `model:opus` (dev and reviewer then share a model, so PO review is mandatory; it is lit anyway) · **lit** · ~380 lines
- AC1 OIDC authorisation code login with PKCE on Spring Security's OAuth2 client; unauthenticated `/api/**` returns 401 (no redirect); the resource-server role is untouched.
- AC2 The browser receives only a `Secure`, `HttpOnly`, `SameSite` session cookie; no token appears in any response, storage or log. (`Lax`, because the IdP redirects back cross-site: **UNVERIFIED**, prove in test.) AC3 CSRF enforced for unsafe methods (Spring's SPA setup); session id changes at login; logout and idle timeout end the session server-side. AC4 Wrong issuer, audience, nonce, state or an expired token is refused. A user without the pilot role gets 403. No open redirect after login.
- AC5 Only `credentials` reads the client secret, from Vault (ArchUnit); it is in no env var, config or compose file, and the engine receives nothing. The login registration has its own Vault path, policy and type: login code cannot obtain a connector credential, nor a connector the login secret. AC6 Tokens stay in the server-side session, never at rest unless P4 chooses persistence, and then encrypted with a Vault key (ADR-0005 rule 7).

**UI-7b Web session** · ui-dev · **lit** · ~200 lines · depends on UI-7a
- AC1 Signed-out, loading, signed-in, forbidden and expired states; AC2 `localStorage`, `sessionStorage` and IndexedDB hold no token; AC3 logout clears cached queries, so Back shows no data.
- **QA tests first (7a):** `ConsoleLoginIT` with a stub OIDC provider (each bad-token case, cookie flags, CSRF, fixation, logout, timeout, redirect), log-capture test for tokens, ArchUnit rules (secret access, login/connector separation), no-`offline_access` check, token-at-rest test if P4 persists sessions. **(7b):** `session.spec.ts` for all states, storage scan, Back after logout.

### UI-8 Real verdicts
**Depends on:** UI-7b, **C1** (IR names), **C2** (snapshots, audit), **C12** (verdict format, evidence store; C12 itself needs C5, C10 and C11).
**UI-8a Verdict read API** · Architect (contract v1.1, **lit**), Java dev · **lit** · ~350 lines
- AC1 List (paged) and detail are read-only and return C12 verdicts unchanged. AC2 Access is checked per verdict: another organisation's id returns 404. AC3 Evidence returns only contract fields; reads are audited; logs hold no PII. AC4 Contract tests pass; no engine endpoint is reachable from the browser.
- **QA tests first:** contract test against C12 golden files, cross-organisation test, paging bounds, log-PII test, round-trip equality with the stored verdict.

**UI-8b Verdict list and real review** · ui-dev · **lit** · ~380 lines
- AC1 List with verdict, title, source, time and filter. AC2 The UI-4 screens use generated types; `web/src/provisional/` is gone. AC3 C12 goldens replace the three fixtures; UI-4 behaviour tests still pass (QA updates data, not intent). AC4 Loading, empty, error, stale-snapshot and partial-evidence states never resemble PASS. AC5 Every displayed count equals the API value.
- **QA tests first:** list and review specs on C12 goldens, state specs, unknown-enum spec, value-equality property test.

### UI-9 Finding graph
ui-dev · **lit** (screen design) · ~350 lines · depends on UI-8b and a path in the C12 format. React Flow 12.12.x (13 only after it settles), dagre 3.1.
- AC1 Draws the engine's path only; edges are never inferred. AC2 An equivalent list is always present with the same nodes and order. AC3 Keyboard reachable; 0 axe and 0 CSP violations (React Flow under our CSP is **UNVERIFIED**). AC4 200 nodes are usable; above the limit it shows the list only, with a message.
- **QA tests first:** graph/list equivalence property test, keyboard and axe spec, CSP spec, 200 and 201 node specs. **If CSP fails:** keep the list, drop the graph; do not loosen CSP. The Pilot does not depend on it.

### UI-10 Pilot readiness
QA and Platform, fixes by ui-dev · **lit** (release) · ~200 lines · depends on UI-8b (UI-9 optional), P1
- AC1 Full journey login → list → review → logout passes on the pilot environment (local stack if C16 is not there). AC2 Runs with internet egress blocked. AC3 Manual keyboard and screen-reader pass recorded; blockers fixed. AC4 OSV and gitleaks clean; licences of shipped packages listed. AC5 The PO repeats the 10-second check on real verdicts. AC6 Architecture diagram updated in draw.io.
- **QA tests first:** `pilot-journey.spec.ts`, egress-blocked stack run, licence allow-list check.

## 7. Dependency summary
| Story | UI before | C1 | C2 | C12 |
|---|---|---|---|---|
| UI-2a/b, UI-3a/b (only UI-2a approved) | section 4, then in order | no | no | no |
| UI-3c · UI-3d · UI-3e | UI-3b · UI-3b, UI-3c · UI-3d | no | no | no |
| UI-4a/b | UI-3c | draft preferred (D9) | no | no |
| UI-5 · UI-6 | UI-2b · UI-4b | no | no | no |
| UI-7a/b | UI-5, UI-6 | no | **yes** (`credentials`) | no |
| UI-8a/b | UI-7b | **yes** | **yes** | **yes** |
| UI-9 · UI-10 | UI-8b | yes | yes | **yes** (UI-9 needs the path) |

## 8. Sequence
Weeks start Monday. Dates assume every section 4 item is done by Sat 28 Nov 2026 and each later story is approved in time; otherwise all shift. The new stories move UI-4 and later by about one week. C1, C2 and C12 have **no dates** in the delivery plan, so later weeks count from an event. Estimates are judgement, about two small stories a week.

| Week | Work | Saturday demo |
|---|---|---|
| W1 · 30 Nov | UI-2a, UI-2b | Empty page, both themes, gates red on control cases |
| W2 · 7 Dec | UI-3a, UI-3b | Storybook |
| W3 · 14 Dec | UI-3c, UI-3d | Left navigation; three charts in Storybook |
| W4 · 21 Dec | UI-3e, UI-4a (hold UI-4 if the C1 draft is close but not there; do UI-5 first) | All six charts; verdict header |
| W5 · 28 Dec | UI-4b, UI-5 | Three mocked verdicts; 10-second check; console on the local stack |
| W6 · 4 Jan | UI-6 | Generated client |
| L+1 (L = W6 and C2 `credentials` done) | UI-7a | Login on the local stack |
| L+2 | UI-7b | Full session journey |
| V+1 (V = L+2, C1, C2, C12 done) | UI-8a | Real verdict through the API |
| V+2 | UI-8b | Real verdict on screen |
| V+3 | UI-9 (may be dropped) | Finding graph |
| V+4 | UI-10 | **Pilot milestone** |

Between W6 and L, and between L+2 and V, **no UI work is planned**; PO time goes to C1-C12.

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

## 10. What the PO must decide
D1-D12 are decided (section 2). Open unless marked:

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
| P9 | New: which real screens show the charts, and is stored verdict history promised? | Decide with the C12 contract; add a story after UI-8b | Before any chart uses real data |
