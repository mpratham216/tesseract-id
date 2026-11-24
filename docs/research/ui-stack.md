# UI/UX stack for the Tesseract console: research and recommendation

- **Issue:** TES-17 · **Date:** 2026-11-23 · **Author:** Architect (Claude Opus 5.5)
- **Status:** Proposed. Lit (architecture): needs Product Owner (PO) review. A lit ADR follows if the PO agrees.
- **Scope:** research only. No UI code and no dependencies are added here.

## 1. Recommendation

Build the console as a **React + TypeScript + Vite single-page app (SPA)**, served by the Java platform from the same origin. The **platform acts as the BFF** (backend-for-frontend): it does the OIDC login and keeps the tokens, and the browser holds only a session cookie. Use **shadcn/ui on Base UI with Tailwind CSS** for components and tokens, **TanStack Query and TanStack Table** for data, **React Flow** for small explanatory graphs, and **our own semantic diff view**. Generate the API client from `contracts/api` with **Hey API**. Test with **Storybook, Playwright and axe**, and keep visual snapshots in our own CI. Use **code and Storybook as the design source of truth**, with **Mobbin Pro** for reference patterns. Do not buy Figma seats yet, and do not give AI UI generators any repository or customer data. This keeps the delivery plan's "React + TypeScript (Vite)" choice.

### How to read the evidence
- **[npm]** = the npm registry, read on 2026-11-23 (latest version, licence, release dates).
- **[OSV]** = the OSV advisory database, queried on 2026-11-23.
- **[tree]** = our own measurement on 2026-11-23: the number of packages in a lockfile-only install in a scratch folder, **including React**. The React-only baseline is 3. It includes optional and platform-specific packages, so it overstates what ships to the browser. Use it to compare options.
- **Judgement** = the Architect's opinion. All "fit" and "agent-friendliness" ratings are judgement.
- **UNVERIFIED** = we could not confirm it.

## 2. Framework

| Option | Fit for us | Maturity | Licence / cost | Agent-friendliness | Verdict |
|---|---|---|---|---|---|
| **React 19 + TS + Vite 8 SPA** | High. It builds to static files that Java can serve, so there is no Node server in production. | React 19.3.1, Vite 8.3.8 [npm]. Vite 8 moved to the Rolldown bundler in March 2026 [1]. | MIT / free | High: most examples, and most UI libraries here are React | **Choose** |
| Next.js 16 | Low. Its main value is server rendering, which needs a Node server beside Java. Static export works, but anything that needs a Node server is unsupported [2]. | 16.4.6 [npm] | MIT / free | High, but agents easily add server features we do not want | Reject |
| Angular 22 | Medium. Complete and well structured. Spring's CSRF cookie defaults even come from Angular [3]. | 22.3.0 [npm] | MIT / free | Medium: few copy-in components, smaller graph choice | Second choice |
| SvelteKit 3 | Medium. Small and pleasant. | 3.4.0 [npm] | MIT / free | Medium: smaller enterprise component ecosystem | Reject |

**Why not Next.js, in one line:** it adds a second server to secure in every customer deployment. That risk is real: React2Shell (CVE-2025-55182, CVSS 10.0) was remote code execution in React Server Components and affected Next.js App Router apps, self-hosted ones too [4]. A static SPA does not run React Server Components on a server.

**Toolchain warning:** npm `latest` TypeScript is 7.0.2, but `typescript-eslint` 8.73 only accepts `<6.1.0` [npm], and TypeScript 7.0 has no stable programmatic API yet [5]. **Start on TypeScript 6.0.x.** Node is a build tool only.

### API client and data fetching

| Option | What it gives | Health | Advisories [OSV] | Packages [tree] | Verdict |
|---|---|---|---|---|---|
| **Hey API** (`@hey-api/openapi-ts`) | Types, SDK and TanStack Query plugin [6] | 0.99.0, June 2026; no stable release since, repo active (pushed 8 Nov 2026), pre-1.0 | 1, fixed in 0.97.3 | 55 (with TypeScript 6) | **Choose**, exact pin |
| openapi-typescript | Types only, nothing at runtime [7] | 7.13.0, Feb 2026; peer range still `typescript ^5` [npm] | 0 | 36 (with TypeScript 5) | **Fallback**, with a small fetch wrapper of our own |
| openapi-fetch | Small typed client | Its maintainers announced **maintenance mode** for 2026 [8] | 0 | n/a | Avoid |
| Orval | Types, client, TanStack Query hooks, MSW mocks [9] | 8.49.0, weekly releases | **12** on `orval`, plus 4 on `@orval/core`, `mcp` and `mock`. The ones we read are code injection from a malicious spec | 345 | Avoid for now |

Our spec is our own, so spec injection is a lower risk for us, but a security product should not pick the option with the longest list of it. Hey API is a close call because it is pre-1.0. Generated output is committed and never hand-edited, so a swap is contained to one folder.

Also: **TanStack Query** 5 for server state (MIT) and **React Router** 8 for routing (MIT). No global state library until a screen needs one.

## 3. Design system and components

| Option | Fit | Maturity [npm] | Licence / cost | Packages [tree] | Agent-friendliness | Verdict |
|---|---|---|---|---|---|---|
| **shadcn/ui + Base UI + Tailwind 4** | High: dense custom look, tokens as CSS variables, code lives in our repo | shadcn CLI 4.23; Base UI 1.9.0 (renamed package, first published 2025); Tailwind 4.3.5 | MIT / free | **17** | Highest: source is local; official MCP server [10] and skills | **Choose** |
| shadcn/ui + Radix | High; older and longer proven | `radix-ui` 1.8.1 | MIT / free | 82 | Highest | Fallback |
| MUI 9 + MUI X | Medium: complete, but Material look | 9.6.0 | Core MIT. Data Grid: row grouping and Excel export are Premium ($599/dev/year) [11][12] | 91 | High | Reject |
| Mantine 9 | High: complete and light | 9.8.2 | MIT / free | 23 | High | Third choice |
| Ant Design 6 | Medium-high: strong enterprise tables and forms | 6.7.2 | MIT / free | 71 | High | Reject: strong visual identity to undo |
| IBM Carbon 11 | High for dense enterprise apps; has a Carbon MCP [13] | 1.121.0 | Apache-2.0 / free | 64 | Medium-high | **Best off-the-shelf option** if the PO prefers not to own component code |

**An important change:** TES-17 asked about "shadcn + Radix". Since July 2026, **shadcn's default is Base UI**. Radix is still supported, with no forced migration [14]. For a new project we should start on Base UI.

**How security and identity consoles look.** Vendors publish their systems, so we can study the patterns:
- **Microsoft Fluent UI** (9.75, MIT) is Microsoft's React system.
- **AWS Cloudscape** (3.0, Apache-2.0) supports dark mode and content density modes [15].
- **Elastic EUI** is dense and analytics-focused, **but its default licence is SSPL / Elastic License** [16], so we must not copy its code.
- **Red Hat PatternFly** (6.7, MIT).

Shared patterns to adopt (judgement): left navigation, filterable table first, detail panel on the right, status shown by **icon + word + colour**, compact rows, evidence one click away. We did not find a reliable public source for the design systems of CrowdStrike or Datadog (UNVERIFIED).

### Tokens and theming
- One set of semantic CSS variables (`--surface`, `--text-muted`, `--verdict-pass`, `--verdict-fail`, `--verdict-risk`, and so on), each with a light and a dark value.
- **Verdict never by colour alone:** always icon + the word PASS, FAIL or RISK.
- Two densities (compact by default, comfortable as an option).
- Self-host fonts and icons: on-prem customers may have no internet access.

### Accessibility (WCAG 2.2 AA)
- Base UI follows the WAI-ARIA Authoring Practices for keyboard use, and manages focus, but **colour contrast and labels are still our job** [17].
- WCAG 2.2 adds Target Size (Minimum), 2.5.8 [18]. Dense tables must still meet it (24 x 24 CSS px, or an allowed exception).
- **Every graph needs an equivalent table or list.** This is a product rule, not an option.

## 4. Data-heavy views

| Need | Options | Licence / cost | Recommendation |
|---|---|---|---|
| **Tables** | TanStack Table 9.3.1 (headless) | MIT / free | **Choose**, with TanStack Virtual when rows need it. We own the markup and must test its accessibility. |
| | AG Grid 36.3.0 | Community MIT, free in production; row grouping, server-side rows, master/detail and Excel export are Enterprise [19], from $999 per developer [20] | Later option, only if the free feature set is enough |
| **Graph: explain one finding** (tens to low hundreds of nodes) | React Flow (`@xyflow/react`) | MIT. Keeping the small attribution link, or subscribing if we remove it, is a support expectation and not a legal duty [21] | **Choose.** Nodes are React components, with keyboard focus by default and WCAG 2.1 AA features [22]. **13.0.0 is only a week old:** start on 12.12.x, or wait for 13.x to settle. |
| **Graph: explore a tenant** (thousands of nodes) | Sigma.js 4 (WebGL, thousands of nodes [23]); Cytoscape.js 3.35 (canvas, graph algorithms, zero dependencies [24]) | Both MIT | **Not yet.** Benchmark both when a story needs it. Our engine computes paths, so we need drawing more than browser algorithms. |
| **Graph layout** | dagre 3.1 (MIT); elkjs 0.12 (EPL-2.0 or GPL-3.0+) [npm] | | **dagre** first. elkjs needs a licence check before we ship it to customers. |
| **Policy diff** | Own semantic diff; react-diff-view 3.3 (MIT); Monaco 0.58 (MIT, heavy) | | **Own semantic diff:** field, before, after, effect. The engine computes it; the UI only draws it. Add react-diff-view later for raw JSON. |
| **Charts, sign-in timeline** | Recharts 3.11 (MIT); ECharts 6.1 (Apache-2.0) | | A **table grouped by time** first. Add Recharts when a screen needs a chart. |

**Rule from "AI proposes, math disposes":** the browser never computes a verdict, a diff or a count. It displays what the deterministic engine returned, with the evidence id.

## 5. Design tooling

| Tool | Cost (checked Nov 2026) | Real help to an agent team | Risk | Verdict |
|---|---|---|---|---|
| **Code + Storybook** | Free | Agents read, change and test it. Design and code cannot drift. | PO reviews running screens, not mock-ups | **Source of truth** |
| **Mobbin** (Pro) | $10/month billed yearly, or $15/month billed quarterly; MCP is included from Pro up [25] | Official MCP: agents search real screens and flows [26] | Reference only, never copy a design. Mostly consumer and SaaS apps, so weak on IAM consoles (judgement). Its terms for AI use are UNVERIFIED. | **Yes**, when the first design story starts |
| **Figma** (Professional) | Full seat $16, Dev seat $12 per month [27] | Read and write MCP. Full/Dev seats get 200 read calls/day; free or View seats get 20/month [28] | Second source of truth; vendor cloud | **Wait** until a human designer joins |
| **Penpot** | Open source (MPL-2.0), self-hostable [29]; official MCP can be self-hosted [30] | Good if we need a canvas and privacy | One more service to run | **First choice if we need a canvas** |
| **v0** | Free; Plus $30, Business $100 per user/month. Training opt-out is the default only from Business up [31] | Fast ideas in React | Prompts leave our control; generated code skips our factory | Ideas only, with synthetic content |
| **Figma Make** | Uses Figma AI credits | Fast prototypes | Same as above | Not needed |
| **Lovable** | Not compared | Full app generator, so it overlaps our factory | In Feb 2026 a researcher reported 16 flaws, 6 critical, in one Lovable-hosted app that exposed 18,000+ people [32] | **No** |

Claude Code already generates React from a plan. An extra generator adds a data-sharing path, and code nobody planned, for little gain.

## 6. Quality

| Layer | Tool | Notes |
|---|---|---|
| Types and lint | TypeScript 6 strict, ESLint with `typescript-eslint`, Prettier | See the TypeScript 7 warning in section 2 |
| Components | Storybook 10.6 + Vitest add-on + a11y add-on | The **Storybook MCP** lets agents reuse components and run tests. Its AI features are still **in preview** [33]; Storybook 11 is in beta [npm]. |
| End to end | Playwright 1.65 | We already have the MCP |
| Accessibility | `@axe-core/playwright` (MPL-2.0, dev only) | Playwright's docs say automated checks find only some problems [34], so QA also does a keyboard and screen-reader pass |
| Visual regression | **Playwright screenshots in CI** | Free and private. Rendering differs per OS [35], so baselines come **only from one pinned Linux image**, never from a Windows laptop. |
| Visual regression (paid) | Chromatic | Free 5,000 billed snapshots/month on Chrome; Starter $179/month [36]. Uploads our UI to a vendor. Not now. |
| Mocked API | Storybook args and Playwright route mocks | Add MSW only if those are not enough |

Baseline image updates need an owner: **QA owns visual baselines, like assertions**; the dev never refreshes one to go green.

## 7. Security

1. **BFF, no tokens in the browser.** RFC 10017 (BCP 212, August 2026) covers OAuth for browser apps. It says the BFF architecture is "strongly recommended" for business and sensitive applications [37]. The platform runs the OIDC login with Spring Security. The browser gets a `Secure`, `HttpOnly`, `SameSite` session cookie and nothing else: no tokens in `localStorage`.
   - **This changes the delivery plan:** it lists Spring Security as a *resource server* only. The console also needs the *OAuth2 client* (login) role and a session store.
2. **CSRF.** Cookies need CSRF protection. Spring Security documents a single-page-app setup [3].
3. **CSP from day one.** Proposed start: `default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; connect-src 'self'`, with no `unsafe-inline` and no `unsafe-eval` for scripts. Base UI offers a nonce provider or a switch to drop its inline style tags [38]. **To verify in the first slice:** React Flow and Tailwind under this policy. A Playwright test must fail on any CSP violation.
4. **Untrusted content.** Vendor names and policies are untrusted input. Render as text only; ban `dangerouslySetInnerHTML` with a lint rule. The plain-English explanation is AI output, so it is untrusted too.
5. **No secrets in the bundle.** Vite inlines `VITE_*` values, so none may be secret. gitleaks also scans `web/`.
6. **Supply chain.** npm is the riskiest ecosystem we will use. On 11 May 2026 attackers published 84 bad versions across 42 `@tanstack/*` packages. TanStack says **only Router/Start was affected, and Query, Table and Virtual were not** [39]. Controls:
   - **pnpm**, frozen lockfile, exact pins. Dependency build scripts are blocked unless allowed, and new versions wait 1 day by default. We set `minimumReleaseAge` to **7 days** and `trustPolicy: no-downgrade` [40].
   - OSV-Scanner on the pnpm lockfile, and CI jobs with no secrets.
   - A dependency budget: **measured runtime tree for the proposed stack is 89 packages** [tree] (that measurement also included Recharts, React Flow 13, react-diff-view and elkjs, which we defer or avoid, so the first slice is smaller). Growing it needs an ADR line.
   - shadcn components are copied in by an agent: review them like any other code, and use **only the official registry**.
7. **On-prem.** No CDN, remote fonts, telemetry or third-party calls at runtime. Turn Storybook telemetry off.

## 8. Trade-offs and risks

| Trade-off / risk | Impact | What we do |
|---|---|---|
| Third language and toolchain | More CI and upgrades | Static build only; a small, separate CI job |
| Owning shadcn code | Accessibility fixes do not arrive by package update | Few components, axe on every story, changes reviewed as a diff |
| Base UI is younger than Radix | Breaking changes | Pin; both use the same shadcn component API, so we can switch |
| New majors this year (React Flow 13, TypeScript 7, Storybook 11 beta, Vitest 5) | Agents' training data is older than the APIs | Record lines in ADR-0004; agents read local docs and MCP servers |
| Hey API is pre-1.0 | Output may change | Exact pin, generated folder only, fallback named |
| UI starts before the data model exists | Rework when C1 and C12 land | Small slice and provisional fixtures (section 9) |
| UI work uses PO review time | Slower C1 to C6 | One UI story in flight, inside the limit of 2 dev stories |
| Colour-coded verdicts | Excludes some users, misread under stress | Icon + word + colour |
| Pretty UI hides uncertainty | A wrong PASS destroys trust | RISK always shows *why* (approximated parts) and how complete the evidence is |

## 9. Proposed first slice (after PO approval)

**Goal:** the PO opens a mocked **Verdict review** screen and can say in 10 seconds what changes, who is affected and why.

**Dependency to know:** `contracts/` does not exist yet. IR v0 is **C1** and the verdict format is **C12**. So "sample IR JSON" must be **synthetic and marked provisional**. We replace it with C1's golden files when they land. The Architect drafts the provisional shape; it is **not** a contract.

Three stories keep us under about 400 changed lines each:

| Story | Content | Done when |
|---|---|---|
| **UI-2** Skeleton and gates | `web/` with Vite, strict TypeScript, lint, Storybook, Playwright, axe, CSP test, CI job | Empty page green in CI in both themes |
| **UI-3** Design-system skeleton | Tokens (light/dark, 2 densities); Button, Badge, VerdictBadge, Table, Tabs, Panel, EmptyState | Every component has stories; 0 axe violations; visual baselines |
| **UI-4** Verdict review (mocked) | See below | Playwright passes for PASS, FAIL and RISK fixtures, keyboard only |

**Verdict review screen:** header (verdict, change title, source, time) → plain-English summary → "who gains / who loses" table → semantic policy diff → proof or counterexample (with the list version of the graph) → sign-in evidence table → "what we could not model exactly".

Use the three examples in [Tesseract-research.md](../../Tesseract-research.md) as fixtures: PingID skip on the corporate network (**FAIL**), Intune minimum OS (**RISK**), phishing-resistant MFA for privileged roles (**PASS**). All names are synthetic. React Flow comes in a later story. There is no login or real API in this slice.

**Later:** generated API client, then BFF login, then the real verdict API (C12), then the graph.

## 10. Proposed agent setup

One merged **UI/UX dev** agent, as the delivery plan says. This text is a proposal; `.claude/agents/` is lit and is not changed here.

```markdown
---
name: ui-dev
description: Tesseract UI/UX developer (React, TypeScript, Vite, shadcn/ui, Storybook). Use at step 4 to implement an approved UI story in web/ in its own git worktree until QA's failing tests pass and all gates are green.
tools: Read, Grep, Glob, Edit, Write, Bash, PowerShell
model: sonnet
---
```

Body rules:
- Read `CLAUDE.md`, the plan and existing stories first; reuse a component before adding one.
- Edit `web/` only (not its tests), in its own worktree. Never hand-edit generated code.
- Use tokens only: no raw colours. Each component has stories for light, dark, empty, error and long text.
- No verdict logic in the browser, no `dangerouslySetInnerHTML`, no remote assets, no secrets, no new dependency without an ADR line.
- Hand back screenshots of both themes, axe results and gate output.

Other changes needed, all lit:
- **`CLAUDE.md`:** `web/` in the layout, `ui-dev` in the roster, web gates, and visual baselines under test ownership.
- **QA:** may edit `web/tests/` and the visual baselines.
- **Code Reviewer:** UI rubric (accessibility, CSP, untrusted content, dependency budget).
- **`.mcp.json`:** add shadcn and Storybook MCP when `web/` exists; Mobbin if the PO approves the cost.
- **Lit/dark:** token and screen design = lit; component code with green stories, axe and visual tests = dark, as the plan already says for C15.

## 11. Open decisions for the PO

| # | Decision | Recommendation |
|---|---|---|
| D1 | React + Vite SPA served by the platform? | Yes |
| D2 | shadcn/ui on **Base UI** (not Radix, not Carbon)? | Yes. Choose Carbon if you prefer not to own component code |
| D3 | BFF login in the platform (adds the OAuth2 client role)? | Yes |
| D4 | Hey API as client generator (fallback openapi-typescript)? | Yes, confirm in the first API story |
| D5 | Design source of truth = code + Storybook; no Figma now? | Yes |
| D6 | Pay for Mobbin Pro ($120/year)? | Yes, when UI-3 starts, after you read its terms |
| D7 | AI UI generators: ideas only, synthetic content? | Yes |
| D8 | Visual tests in our CI, not Chromatic? | Yes |
| D9 | Start UI-2 to UI-4 now with provisional fixtures, or wait for C1? | Start UI-2 and UI-3 now; UI-4 after the C1 draft if it is close |
| D10 | Add the `ui-dev` agent now (the plan says C15)? | Yes, when UI-2 is approved |
| D11 | On-prem: is fully offline (no internet) a requirement? | Assume yes until a customer says otherwise |
| D12 | 7-day wait for new npm versions? | Yes, with an exception for urgent security fixes |

## 12. What we did not verify
- Base UI, React Flow and Tailwind running together under our CSP. The UI-2 to UI-4 stories must prove it.
- Real bundle size and graph speed: no code was built.
- Mobbin's terms for AI agents; Figma Make and Lovable data-training terms.
- Accessibility conformance of each library by hand. Vendor statements only.
- The details of every Orval advisory; we counted them in OSV and read several.
- Prices can change; check before buying.

## Sources
Registry, advisory and package-count data: [npm registry](https://registry.npmjs.org/), [OSV](https://osv.dev/), read 2026-11-23.

1. [Vite 8 announcement](https://vite.dev/blog/announcing-vite8)
2. [Next.js static exports](https://nextjs.org/docs/app/guides/static-exports)
3. [Spring Security CSRF, including single-page apps](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html)
4. [Next.js advisory, CVE-2025-66478](https://nextjs.org/blog/CVE-2025-66478) · [Vercel React2Shell bulletin](https://vercel.com/react2shell) (read through search summaries)
5. [TypeScript 7.0 announcement](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/) (read through a search summary)
6. [Hey API get started](https://heyapi.dev/openapi-ts/get-started) · [repository](https://github.com/hey-api/hey-api)
7. [openapi-typescript](https://openapi-ts.dev/introduction)
8. [openapi-typescript 2026 roadmap](https://github.com/openapi-ts/openapi-typescript/discussions/2559)
9. [Orval](https://orval.dev/) · [OSV GHSA-h526-wf6g-67jv](https://osv.dev/vulnerability/GHSA-h526-wf6g-67jv) · [OSV GHSA-2h9g-j24r-h63g](https://osv.dev/vulnerability/GHSA-2h9g-j24r-h63g)
10. [shadcn MCP server](https://ui.shadcn.com/docs/mcp)
11. [MUI X licensing](https://mui.com/x/introduction/licensing/)
12. [MUI pricing](https://mui.com/pricing/)
13. [IBM Carbon (accessibility; site lists Carbon MCP)](https://carbondesignsystem.com/guidelines/accessibility/overview/)
14. [shadcn: Base UI as the default, July 2026](https://ui.shadcn.com/docs/changelog/2026-07-base-ui-default)
15. [AWS Cloudscape](https://cloudscape.design/about/) (read through a search summary)
16. [Elastic EUI licence](https://github.com/elastic/eui/blob/main/LICENSE.txt)
17. [Base UI accessibility](https://base-ui.com/react/overview/accessibility)
18. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
19. [AG Grid Community vs Enterprise](https://www.ag-grid.com/javascript-data-grid/community-vs-enterprise.md)
20. [AG Grid pricing](https://www.ag-grid.com/license-pricing/) (read through a search summary)
21. [xyflow README: licence and attribution](https://github.com/xyflow/xyflow)
22. [React Flow accessibility](https://reactflow.dev/learn/advanced-use/accessibility)
23. [Sigma.js README](https://github.com/jacomyal/sigma.js) · [site](https://www.sigmajs.org/)
24. [Cytoscape.js](https://js.cytoscape.org/)
25. [Mobbin pricing](https://mobbin.com/pricing.md)
26. [Mobbin MCP](https://mobbin.com/mcp.md)
27. [Figma pricing](https://www.figma.com/pricing/)
28. [Figma MCP rate limits and access](https://developers.figma.com/docs/figma-mcp-server/rate-limits-access/)
29. [Penpot repository](https://github.com/penpot/penpot)
30. [Penpot MCP server](https://penpot.app/penpot-mcp-server)
31. [v0 pricing](https://v0.app/pricing)
32. [The Register on a Lovable-hosted app, Feb 2026](https://www.theregister.com/2026/02/27/lovable_app_vulnerabilities) (read through a search summary)
33. [Storybook MCP](https://storybook.js.org/docs/ai/mcp/overview)
34. [Playwright accessibility testing](https://playwright.dev/docs/accessibility-testing)
35. [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots)
36. [Chromatic pricing](https://www.chromatic.com/pricing)
37. [RFC 10017, OAuth 2.0 for Browser-Based Applications](https://www.rfc-editor.org/rfc/rfc10017.txt)
38. [Base UI CSP provider](https://base-ui.com/react/utils/csp-provider)
39. [TanStack postmortem, May 2026](https://tanstack.com/blog/npm-supply-chain-compromise-postmortem)
40. [pnpm supply-chain security](https://pnpm.io/supply-chain-security)
