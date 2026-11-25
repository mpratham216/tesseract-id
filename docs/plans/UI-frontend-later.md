# Plan: web console, later stories (UI-5 to UI-10)

**Status: Proposed. Nothing in this file is approved to start.** Moved unchanged from [UI-frontend.md](UI-frontend.md) on 2026-11-25 to keep that plan within 200 lines. "Section N" and the P and D numbers refer to that plan. The dates below were written before the 2026-11-25 sequence change.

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
| W6 · 4 Jan | UI-6 | Generated client |
| L+1 (L = W6 and C2 `credentials` done) | UI-7a | Login on the local stack |
| L+2 | UI-7b | Full session journey |
| V+1 (V = L+2, C1, C2, C12 done) | UI-8a | Real verdict through the API |
| V+2 | UI-8b | Real verdict on screen |
| V+3 | UI-9 (may be dropped) | Finding graph |
| V+4 | UI-10 | **Pilot milestone** |

Between W6 and L, and between L+2 and V, **no UI work is planned**; PO time goes to C1-C12.
