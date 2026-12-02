# ADR-0005: Web console stack (React SPA, platform as BFF)

- **Status:** Accepted by the PO in chat, 2026-11-24. **Amended 2026-11-25** with the PR #21 review findings the PO asked to carry (rules 4, 5, 7 to 11 and the D3 and D12 rows). **The PO read and accepted the amended wording on 2026-11-30 (PR #39).**
- **Date:** 2026-11-24
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** TES-20 (Linear) · [UI plan](../plans/UI-frontend.md) · [research](../research/ui-stack.md) (TES-17, PR #21)
- **Lit:** yes (every ADR is read by the Product Owner)

## Context
The delivery plan names React + TypeScript (Vite) for the console and places it at C15. TES-17 compared options and recommends a stack; the PO accepted its decisions D1 to D12 as recommended on 2026-11-24. Constraints: only the platform holds credentials, customers may run with no internet access (D11), vendor and AI text is untrusted, and npm is the riskiest ecosystem we will use. Without a decision, each UI story would choose its own libraries and the login boundary would be chosen late.

## Decision
We will build the console as a **static React + TypeScript + Vite single-page app in `web/`, served by the Java platform from the same origin, with the platform as the backend-for-frontend (BFF)**.

| Area | Decision | Research # |
|---|---|---|
| App | React 19, Vite 8, **TypeScript 6.0.x** strict, React Router 8, TanStack Query 5. No Node in production | D1 |
| Components | shadcn/ui on **Base UI**, Tailwind 4, official registry only; source copied into `web/`. Semantic tokens, light/dark, two densities | D2 |
| Login | Platform does OIDC (Spring Security OAuth2 client role, added to the resource-server role). Browser holds one `Secure`, `HttpOnly`, `SameSite` cookie and no token. CSRF protection on. Secret and token handling: rules 5 and 7 | D3 |
| API client | Generated from `contracts/api` with **Hey API**, exact pin, committed, never hand-edited. Fallback: openapi-typescript | D4 |
| Data views | TanStack Table 9; our own semantic diff drawn from engine output; React Flow 12.12.x + dagre only when the graph story starts. Charts (UI-3d, UI-3e) are HTML tables and SVG, no chart library | (section 4) |
| Design | Code + Storybook is the source of truth. No Figma. Mobbin for reference, unpaid until the PO reads its terms. AI generators: ideas only, synthetic content | D5, D6, D7 |
| Quality | Storybook 10.6 + Vitest, Playwright 1.65 + axe, visual baselines in our CI from one pinned Linux image, owned by QA | D8 |
| Supply chain | pnpm, frozen lockfile, exact pins, `minimumReleaseAge` 7 days (exception: rule 10), `trustPolicy: no-downgrade`, OSV scan, no secrets in the CI job, runtime tree budget from UI-2's lockfile (rule 9) | D12 |
| Runtime | No CDN, remote fonts, telemetry or third-party calls | D11 |

D9 (start UI-2 and UI-3 now) and D10 (add `ui-dev` now) are sequencing decisions in the plan. Accepting this ADR approves the stack, not the stories: the plan's status line records which starts the PO has approved.

Rules:
1. The browser talks only to the platform. It never computes a verdict, diff or count.
2. CSP header on the production build: `default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; connect-src 'self'`. No `unsafe-inline` or `unsafe-eval` for scripts; any style exception is lit.
3. Untrusted text renders as text; `dangerouslySetInnerHTML` is a lint error.
4. Verdicts show icon + word + colour; unknown or incomplete data never looks like PASS. **Code that renders a verdict or evidence is always lit**, even inside an otherwise dark story, and QA tests that an unknown value never shows PASS. Every graph has an equivalent list, and every chart an equivalent table.
5. No secret in `web/` or `VITE_*`. The OIDC client secret lives **only in Vault** and is read only through the platform's `credentials` module: never in `.env`, config or compose. The **login registration is separate from connector credentials**: its own Vault path, policy and type, so login code cannot obtain a connector credential and a connector cannot obtain the login secret (ArchUnit). P3 asks the PO to confirm.
6. Versions live in `web/pnpm-lock.yaml`; lines, and the exact Node and pnpm versions, are recorded in [ADR-0004](0004-baseline-versions.md#web-plane-ui-2a).
7. Tokens stay in the server-side session, are never logged, and are never sent to the browser or the engine. No `offline_access`; keep no token the console does not use. In-memory sessions write nothing to disk. If sessions are ever persisted (P4), tokens are encrypted by the application with a key held in Vault and read through `credentials`; the database never holds a plaintext token. **All login code is lit.**
8. The plan lists the Storybook stories each component must have; QA asserts they exist, so a missing story cannot pass the axe or visual run.
9. **Dependency budget:** the baseline is the runtime (production) package count in `web/pnpm-lock.yaml` when UI-2a merges, not the research's 89 (a scratch install with libraries we defer). Growth needs a line in this ADR. **Baseline: 3** production packages (`react`, `react-dom`, `scheduler`), from UI-2a's merged lockfile (`06049ba`), checked by `scripts/web_dep_budget.py`.
   - **Growth, UI-3a (TES-27), approved by the PO 2026-12-01: 3 -> 14** (+11). Direct: `@base-ui/react`, `lucide-react`, `@fontsource-variable/open-sans` (lines in [ADR-0004](0004-baseline-versions.md#ui-3a-additions-tes-27-approved-by-the-po-2026-12-01-with-font-option-b-lit-the-po-reads-the-pr)). Transitive via `@base-ui/react` 1.9.0 (manifests read with `npm view`, 2026-12-01): `@base-ui/utils`, `@babel/runtime`, `@floating-ui/react-dom`, `@floating-ui/dom`, `@floating-ui/core`, `@floating-ui/utils`, `reselect`, `use-sync-external-store`. `BASELINE` in `scripts/web_dep_budget.py` is set to the count the script prints on UI-3a's lockfile only if every package it finds is named here; any other package needs a line here first.
   - **Growth, UI-3a lockfile (PO, 2026-12-01): 14 -> 16.** `@types/react` 19.3.0 and `csstype` 3.2.4 are counted through `@base-ui/react`'s optional peer `@types/react`; types only, erased at build, never shipped. `BASELINE` = 16.
10. **D12 exception:** a version younger than 7 days is allowed only for a fix with an **OSV or GHSA id** and **PO approval**, both recorded in the PR; it names one exact package version and is removed once the version is 7 days old.
11. **MCP:** `ui-dev` has an explicit tools list with no MCP tools, so adding a server to `.mcp.json` alone gives it nothing. No shadcn or Storybook MCP now. Adopting one is lit: exact-pinned package in `.mcp.json` (never `@latest`), dev only, official registry only, and its tools named in the `ui-dev` list.

## Consequences
- **Positive:** one origin and no second production server; tokens stay server-side; components are local code agents can read, test and change; the generator and the primitives (Radix) have named fallbacks.
- **Negative / costs:** a third toolchain and CI job; we own component accessibility fixes; Base UI is younger than Radix; Hey API is pre-1.0; the platform gains session state and a login role; UI starts before C1 and C12, so some rework.
- **Follow-ups:** stories UI-2 to UI-10; `CLAUDE.md`, agent files and ADR-0004 updates (lit); a session-store choice (P4, in the UI-7a plan); an elkjs licence check only if dagre is not enough.

## Alternatives considered
| Option | Why not (or why later) |
|---|---|
| Next.js 16 | Adds a Node server to secure in each deployment; static export removes its main value |
| Angular 22, SvelteKit 3 | Angular is second choice (smaller choice of components and graphs); Svelte has a smaller enterprise ecosystem |
| shadcn/ui on Radix | Fallback; larger tree (82 vs 17 packages) and no longer shadcn's default |
| IBM Carbon 11 | Best off-the-shelf choice if the PO prefers not to own component code |
| MUI, Mantine, Ant Design | Material look and paid grid features; third choice; strong visual identity to undo |
| Orval, openapi-fetch | Orval has the most advisories; openapi-fetch is in announced maintenance mode |
| Tokens in the browser | RFC 10017 strongly recommends BFF for business and sensitive apps |
| AG Grid, Sigma.js, Cytoscape.js | Not needed yet; benchmark when a story needs them |
| Chromatic, Figma | Upload our UI to a vendor / second source of truth; not now |

## Verification
- **Enforced by machine (planned):** CSP, offline and axe specs (UI-2a); lint control cases; pin and pnpm-settings check; OSV, CI-workflow and dependency-budget tests (UI-2b); required-stories check (UI-3a on); generator drift check (UI-6); login negative tests, storage scan and ArchUnit on `credentials` (UI-7); `ApplicationModules.verify()` (UI-5).
- **Facts:** all version, licence, advisory and package-count facts are the research's (npm and OSV, read 2026-11-23, with sources there); **not re-checked in this ADR** (Node, pnpm, Vite and Playwright: see ADR-0004).
- **UNVERIFIED:** Base UI, Tailwind and React Flow under our CSP; bundle size and graph speed; library accessibility by hand; Mobbin terms for AI use; `SameSite=Lax` with the OIDC redirect; Vite build served from the platform image.

## Revisit when
A library cannot run under the CSP, Hey API breaks or stays without a release when UI-6 starts, typescript-eslint supports TypeScript 7, the PO chooses Carbon, or a deployment needs more than one platform instance.
