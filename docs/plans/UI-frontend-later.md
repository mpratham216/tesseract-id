# Plan: web console, later stories (UI-3d, UI-3e, UI-5 to UI-10)

**Status: Proposed. Nothing in this file is approved to start.** Moved from [UI-frontend.md](UI-frontend.md) on 2026-11-25 to keep that plan within 200 lines; changed since: UI-3d and UI-3e reuse UI-4e's ChartFrame and Bar, and UI-9 has motion. "Section N" and the P and D numbers refer to that plan. The dates below were written before the 2026-11-25 sequence change: UI-4e now fills W6 (4 Jan), so UI-6 is W7 at the earliest.

**Rules for both chart stories (UI-3d, UI-3e: NOT approved to start).** Synthetic data in Storybook, labelled "Sample data", on a **provisional** prop shape, not a contract. No chart library: HTML tables and SVG (Recharts would need an ADR line). Every value, total, percentage, age band and order is supplied. **The browser counts nothing:** it only scales supplied values to lengths, on a zero-based axis. Missing as-of time, run id or evidence link, or missing data, shows an error state, never zero or PASS. UI-4's motion rules and motion QA set apply to both.

### UI-3d Queue charts
ui-dev · **lit** (design) · ~380 lines before reuse (re-estimate if approved) · depends on UI-3b, UI-4e; UI-3c for the evidence link target
- **Reuses ChartFrame and Bar from UI-4e** and adds a short description; **stacked verdicts per week**; **waiting by age**; **failures by check**.
- AC1 Each chart shows its as-of time, run id and evidence link, and an equivalent table with the same values in the same order, visible to everyone. AC2 Every printed value equals the supplied value, even when supplied totals do not match their parts. AC3 Verdict segments use word and pattern as well as colour (FAIL on the baseline); zero draws no bar; an unknown verdict is "UNKNOWN", never PASS. AC4 Age bands and checks link to the supplied filtered list; order is as supplied. AC5 Empty, error and long-label states exist; no sideways page scroll at 320 px; keyboard reachable; 0 axe and 0 CSP violations in both themes.
- **QA tests first:** chart/table equivalence property test; value-pass-through test (inconsistent totals shown unchanged); missing-metadata and zero-versus-missing specs; unknown verdict; text injection; keyboard, axe, CSP, reflow, visual baselines.

### UI-3e Verdict charts
ui-dev · **lit** (design) · ~350 lines before reuse · depends on UI-3d
- **Vendor coverage matrix**; **before/after sign-ins** (already built in UI-4e: reuse); **RISK step strip**.
- AC1 UI-3d AC1, AC2 and AC5 hold for all three. AC2 The matrix says exact, approximated or not modelled **in words**; a missing cell is "Unknown", never exact. AC3 Before and after bars share one scale and one supplied unit; the difference is shown only if supplied. AC4 The step strip is an ordered list that names every approximated step and its supplied reason, with hatching as well as text; a RISK with no approximated step shows an error state.
- **QA tests first:** the UI-3d set for each chart; missing-cell spec; shared-scale spec; no-derived-difference spec; step order and missing-reason specs.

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
- AC1 Draws the engine's path only; edges are never inferred. AC2 An equivalent list is always present with the same nodes and order. AC3 Keyboard reachable; 0 axe and 0 CSP violations (React Flow under our CSP is **UNVERIFIED**). AC4 200 nodes are usable; above the limit it shows the list only, with a message. AC5 **Motion (PO, 2026-11-25):** UI-4's M1 to M6; edges draw outwards from the change, then one dot travels the engine's path at most 3 times and stops at the break (FAIL), splits (RISK) or arrives (PASS); an unknown verdict has no dot; hover or focus on a node brings its path forward; nodes never drift.
- **QA tests first:** UI-4's motion QA set, dot count and end point per verdict, unknown verdict; graph/list equivalence property test, keyboard and axe spec, CSP spec, 200 and 201 node specs. **If CSP fails:** keep the list, drop the graph; do not loosen CSP. The Pilot does not depend on it.

### UI-10 Pilot readiness
QA and Platform, fixes by ui-dev · **lit** (release) · ~200 lines · depends on UI-8b (UI-9 optional), P1
- AC1 Full journey login → list → review → logout passes on the pilot environment (local stack if C16 is not there). AC2 Runs with internet egress blocked. AC3 Manual keyboard and screen-reader pass recorded; blockers fixed. AC4 OSV and gitleaks clean; licences of shipped packages listed. AC5 The PO repeats the 10-second check on real verdicts. AC6 Architecture diagram updated in draw.io.
- **QA tests first:** `pilot-journey.spec.ts`, egress-blocked stack run, licence allow-list check.

## Layout rows (from section 3)
| Path | Content | Owner | First story |
|---|---|---|---|
| `web/src/api/generated/` | Generated client, committed, never hand-edited | generated (dark) | UI-6 |
| `contracts/api/console-v1.yaml` | Console API; its C12 schemas reference C1/C12 contracts | Architect (lit) | UI-6 |
| `platform/.../console/` | New Modulith module: login, session, SPA serving, read API (name indicative) | Java dev (lit) | UI-5 |

## Risks (from section 9)
| Risk | Response |
|---|---|
| C12 slips, so the Pilot slips | UI-2 to UI-6 are independent; we stop rather than invent verdict shapes |
| Login story over size or wrong | Split 7a/7b, opus, negative tests first; split again if over 400 |
| In-memory sessions end on restart and allow one instance | Accepted for the Pilot (P4); revisit at C16 |
| No data source for the charts yet (weekly history, replay totals) | Storybook only until a contract supplies every number (P9) |

## Open PO decisions (from section 10)
| # | Decision | Recommendation | Needed by |
|---|---|---|---|
| P2 | Which IdP signs console users in, and which role may read verdicts | PO names one test IdP; one read-only role for the Pilot | UI-7a |
| P3 | Confirm: the console's OIDC client secret lives only in Vault, read through `credentials`, with the login registration separate from connector credentials | Yes (PR #21 finding 1; ADR-0005 rule 5) | UI-7a |
| P4 | Session store: server memory or Postgres | Memory, single instance; no tokens at rest | UI-7a |
| P5 | Pilot console is read-only (no approve/reject) | Yes | UI-8a |
| P7 | May the Pilot ship without the graph | Yes, list version is enough | UI-9 |
| P9 | Which real screens show the charts, and is stored verdict history promised? | Decide with the C12 contract; add a story after UI-8b | Before any chart uses real data |

## Dependency summary (from section 7)
| Story | UI before | C1 | C2 | C12 |
|---|---|---|---|---|
| UI-5 · UI-6 | UI-2b · UI-4b | no | no | no |
| UI-7a/b | UI-5, UI-6 | no | **yes** (`credentials`) | no |
| UI-8a/b | UI-7b | **yes** | **yes** | **yes** |
| UI-9 · UI-10 | UI-8b | yes | yes | **yes** (UI-9 needs the path) |

## Sequence (from section 8)
| Week | Work | Saturday demo |
|---|---|---|
| W7 at the earliest | UI-6 | Generated client |
| L+1 (L = UI-6 and C2 `credentials` done) | UI-7a | Login on the local stack |
| L+2 | UI-7b | Full session journey |
| V+1 (V = L+2, C1, C2, C12 done) | UI-8a | Real verdict through the API |
| V+2 | UI-8b | Real verdict on screen |
| V+3 | UI-9 (may be dropped) | Finding graph |
| V+4 | UI-10 | **Pilot milestone** |

Between UI-6 and L, and between L+2 and V, **no UI work is planned**; PO time goes to C1-C12.
