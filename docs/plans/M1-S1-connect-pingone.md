# Plan: M1-S1 Connect a PingOne tenant from the console

**Status:** Proposed, awaiting PO approval. **Lit** (secret handling, a new Vault write path, contracts, egress allow-list).
**Story:** Linear TES-83 `[M1-S1] Connect a PingOne tenant from the console`. First M1 slice, after VS-A1 (TES-65, PR 55). Proposed split (Q1): **S1-0** `egress` Vault write (new issue), **S1a** connect and check (TES-83), **S1b** status after reload (new issue).
**PO decisions (TES-73, 2026-12-06), not reopened:** client secret, client_credentials; custom read-only role without "Read application secret" + Identity Data Read-Only, no DaVinci role; write-only console field, `credentials` writes Vault, never returned/shown/logged/stored elsewhere, re-entry replaces; region dropdown -> fixed `api.`/`auth.pingone.<tld>` pair, no typed URLs; manual rotation, console shows "secret set on <date>" + last test; the PO creates the worker app, Tesseract never writes to PingOne. PO tenant: NA (`.com`).
**ADR:** [ADR-0011 connector credential write path](../adr/0011-connector-credential-write-path.md) (new, lit; amends [ADR-0008](../adr/0008-credential-broker-and-egress.md)). Respects [ADR-0005](../adr/0005-ui-stack.md), [ADR-0006](../adr/0006-contract-codegen.md), ADR-0010 (VS-A1).

## 1. Goal
The PO opens the console, picks a region, types the environment ID, client ID and client secret, and presses Connect. The platform asks PingOne for a token with that secret; only if PingOne issues one does `credentials` write the secret to Vault. The console shows "Secret set on <date> UTC" and "Last connection test: PingOne issued a token". The secret is never returned, shown again, logged or stored outside Vault, and entering it again replaces it.

## 2. Scope
**In (S1-0 + S1a):** `egress.vaultWrite()`; a real `credentials` module with the `connectPingOne` endpoint, `Secret`, the region table and the check; KV v2 data + metadata write (ADR-0011); a Connect form on the console page; the NA host pair on the compose allow-list.
**In (S1b):** `listConnections` from Vault metadata; the console loads status on open; CI stack smoke.
**Out (named so nobody adds them):** reading PingOne data, snapshots, the connector that strips secret fields from what it reads (PO decision 2; the read slice owns it); disconnect/delete; rotation reminders; `private_key_jwt`/certificates; Basic auth at the token endpoint (Q4); the C2 broker read path (S4/S5), token cache and authorizer; audit rows (Q2); login, CSRF tokens (UI-7); Vault TLS, AppRole (C16); the engine (never involved); DaVinci; other vendors.

## 3. Contracts (lit)
| File | What |
|---|---|
| `contracts/api/platform-connections.yaml` | **New staging file** (this PR): `PUT /api/connections/pingone/{environmentId}` (`connectPingOne`: 200 `Connection`, 400, 405, 413, 415, 422 `ConnectionCheckFailed`, 503) and `GET /api/connections` (`listConnections`, S1b). Secret only in `PingOneCredentialInput.clientSecret` (`writeOnly`, `format: password`); no response schema references it |
| `contracts/api/platform.yaml` | Not on main (PR 55). **Handling:** QA's S1a red commit, after PR 55 merges, copies the staging file's `paths` and `components` verbatim into `platform.yaml` and deletes the staging file in the same commit. If PR 55 changes `platform.yaml`'s shape first, the Architect re-checks the merge (lit) |

Why PUT with the environment ID in the path: one connection per PingOne environment, idempotent, "re-entry replaces" is the same call, and a cross-site PUT is always preflighted. A connection never changes region or environment, so the bound origin never changes (ADR-0009 rule 5 cannot trigger).

## 4. Files and modules per layer
Base path `platform/src/main/java/com/tesseractid/platform/`. All S1a platform classes sit in package `credentials`, package-private (no public API yet; C2-S4 adds `CredentialBroker`).

| Story | Layer | Path | Change | Owner | Lit/dark |
|---|---|---|---|---|---|
| S1-0 | Platform | `egress/EgressClients.java` | `vaultWrite()` -> `VaultPost.post(String path, String token, byte[] json)`: POST to Vault address + path exactly, JSON, one token68 `X-Vault-Token`, echo-scanned, returns `EgressResponse` with **status only** (ADR-0011 point 2) | Java dev | lit |
| S1a | Contracts | `contracts/api/platform.yaml` | merge from staging (section 3) | QA, red commit | lit |
| S1a | Platform | `credentials/package-info.java` | `@ApplicationModule(allowedDependencies = "egress")` | Java dev | lit |
| S1a | Platform | `credentials/Secret.java` | final class, `char[]`, redacted `toString`, package-private `reveal()`, not `Serializable` (C2 plan) | Java dev | lit |
| S1a | Platform | `credentials/VaultToken.java` | constructor-bound `@ConfigurationProperties("tesseract.vault")` class holding the token as `Secret` (not a record) | Java dev | lit |
| S1a | Platform | `credentials/PingOneRegion.java` | enum `NA com, CA ca, EU eu, AU com.au, SG sg, ASIA asia` | Java dev | lit (fact table) |
| S1a | Platform | `credentials/PingOneHosts.java` | seam: `URI api(region)`, `URI auth(region)`; the production bean derives `https://api.pingone.<tld>` / `https://auth.pingone.<tld>` from the enum; tests register a primary test bean (never a property) | Java dev | lit |
| S1a | Platform | `credentials/ConnectionController.java` | `PUT /api/connections/pingone/{environmentId}`, `consumes` JSON (else 415); env ID by regex then lower-case (not `UUID.fromString`, which accepts `1-1-1-1-1`); read <= 4 KiB + 1 from the `InputStream` (413); fixed empty bodies; never logs | Java dev | lit |
| S1a | Platform | `credentials/PingOneConnect.java` | strict parse from bytes with its own `JsonMapper` (rule 11; required fields, no extras, patterns as the contract); check through `egress.tokenEndpoint` (form, no retry, body dropped unparsed); outcome map (contract `CheckOutcome`); on `TOKEN_ISSUED`: metadata write, then data write (ADR-0011 points 3, 6); response `Connection` with `secretSetAt` = write time | Java dev | lit |
| S1a | Platform | `src/main/resources/application.yml` | `tesseract.vault.token: ${VAULT_TOKEN:}` | Java dev | lit |
| S1a | Deploy | `deploy/local/docker-compose.yml` | platform env `TESSERACT_EGRESS_ALLOWEDHOSTS: auth.pingone.com:443,api.pingone.com:443` (NA only; other regions give `HOST_NOT_ALLOWED`) | Platform | lit (allow-list) |
| S1a | Web | `web/src/api/generated/` | regenerated | UI dev | dark (generated) |
| S1a | Web | `web/src/features/connect-pingone/ConnectPage.tsx` (+ `App.tsx` renders it below the echo page; no router yet) | region `<select>` (six options, label shows the host suffix), env ID, client ID, secret `<input type="password" autocomplete="off">` kept **uncontrolled** (read once via `FormData`, never in React state, cleared after every response); generated `connectPingOne`; shows the 200 status or the 422 outcome text; dates as `YYYY-MM-DD HH:mm UTC` from the ISO string | UI dev | **lit** (holds a secret) |
| S1b | Platform | `credentials/PingOneConnections.java` (+ controller method) | `GET /api/connections`: `vault().get` LIST of `metadata/.../pingone?list=true` (404 = empty), then metadata per key (keys not matching the UUID regex are skipped); strict mapper; `secretSetAt` = current version `created_time` | Java dev | lit |
| S1b | Web | `ConnectPage.tsx` | load list on open; "Replace secret" pre-fills region, env, client ID, never the secret | UI dev | lit |

## 5. Seams (public; QA tests only through these)
| # | Seam | Used by |
|---|---|---|
| S1 | Platform on a random port (`@SpringBootTest`), real `egress`, Testcontainers Vault (compose's pinned `hashicorp/vault:1.20.4` digest, dev mode) and Postgres (as existing ITs); **fake PingOne** = the existing `egresstest.Stubs` https server, trusted as in `EgressTestSupport`; test beans `HostResolver` (public answer) and `PingOneHosts` (-> stub); allow-list = stub | tracer, platform tests |
| S2 | `EgressClients` in the egress-only context (`EgressTestSupport`) | S1-0 tests |
| S3 | Browser on `vite preview` with Playwright `page.route('/api/connections/**')` | console tests |
| S4 | Structural checks: Modulith, `ModuleRules`, generator drift | boundary tests |
| S5 | Real local stack (compose) + browser, empty Vault, no PingOne call | S1b smoke |

## 6. QA test list, TDD order (red before green)
**S1-0 (seam S2)**
E1. `vaultWrite().post` sends one POST to exactly address + path, body bytes unchanged, `Content-Type: application/json`, exactly one `X-Vault-Token`. E2. On 200 and 204 the response body is empty; 403 and 500 keep the status, body empty. E3. Nothing sent for: path without leading `/`, `//host`, token missing, empty or not token68 (`my!root`), null body. E4. Vault token echoed in body (verbatim, JSON-escaped, base64) or request-id header -> `CREDENTIAL_ECHO` alone. E5. `onlyCredentialsUsesTokenEndpointAndVault` covers `vaultWrite` (bad fixture: `wormhole` calls it); keep-nothing and public-API rules stay green.

**S1a**
1. **Tracer (S1):** PUT NA, synthetic env ID (upper case), client ID, sentinel secret -> 200 `Connection` {`PINGONE`, env lower case, NA, client ID, `secretSetAt`, `lastCheck` `TOKEN_ISSUED`}, no sentinel in the body. The fake got exactly one `POST /<env>/as/token`, form exactly `grant_type`, `client_id`, `client_secret`, no `Authorization`. Vault (read by the test with its root token): data exactly {`clientId`, `clientSecret`, `tokenUrl` `<auth>/<env>/as/token`, `apiOrigin` `<api>`, `scope` ""}; metadata `max_versions` 1, `custom_metadata` exactly {`vendor`, `region`, `clientId`, `checkedAt`, `checkOutcome`}. A second PUT with a new sentinel: data holds only the new secret; metadata lists one version and reading the old version number finds nothing.
2. **Check outcomes (S1):** fake 400, 401, 403, 404 -> `CREDENTIAL_REJECTED`; 429, 500, 503, refused connection, timeout (`exchange-timeout` 1 s) -> `PINGONE_UNAVAILABLE`; stub not on the allow-list -> `HOST_NOT_ALLOWED`; 302 -> `UNEXPECTED_RESPONSE`. Each: 422 `{outcome}`, at most one request at the fake, no Vault data or metadata; when a connection was stored before, data and metadata are unchanged.
3. **Input (S1):** 400, empty body, nothing sent to the fake or Vault, for: malformed JSON, trailing text, BOM, invalid UTF-8, root not an object, duplicate key, extra property, missing field, `null`, region `na` or unknown, client ID with `/`, space or 129 chars, secret empty, 257 chars, with space, control or non-ASCII character, env ID `../x`, `1-1-1-1-1`, 35 chars.
4. **Size and type (S1):** 4 KiB + 1 with honest `Content-Length` and streamed (`getContentLength()` -1, as VS-A1 test 7) -> 413; `text/plain` and no `Content-Type` -> 415; POST, GET, DELETE on the PUT path -> 405. Nothing sent.
5. **Vault fails (S1):** wrong Vault token (403) and Vault stopped -> 503, empty body; a test Vault token whose policy allows `metadata/` but denies `data/` -> 503, metadata written, data unchanged (proves the order of ADR-0011 point 6).
6. **Nothing echoes the secret (S1):** root log level TRACE (`OutputCaptureExtension`); run test 1, one failed check, a body with the sentinel unquoted (`{"clientSecret": <sentinel>}`), the sentinel as an unknown key, and Vault 403. The sentinel, raw, JSON-escaped, base64 and URL-encoded, is in no log line, response body or header. Control: the scanner finds a planted line.
7. **Actuator:** only `health`, without details; `env`, `configprops`, `heapdump`, `threaddump`, `httpexchanges`, `loggers`, `mappings`, `beans` -> 404.
8. **Printing:** `Secret` and `VaultToken` via `toString`, `String.valueOf`, `%s` and Jackson show no value.
9. **Region table:** `PingOneRegion` x `PingOneHosts` production bean gives exactly the six pairs of section 3 of the TES-79 research.
10. **Boundaries (S4):** `credentials` declares `allowedDependencies = {"egress"}`; existing rules stay green with a real `credentials` package (only `wormhole` depends on it; HTTP types only in `egress` and `verification.HttpEngineClient`; Vault token setting only in `credentials`).
11. **Console (S3):** Connect sends exactly one `PUT /api/connections/pingone/<env>`, body exactly `{region, clientId, clientSecret}`, `Content-Type: application/json`; no other request and no URL holds the sentinel.
12. **Console (S3):** after a routed 200, 422 and 500 the secret input is empty; `localStorage`, `sessionStorage`, `document.cookie`, `location.href` and console messages hold no sentinel; the input is `type=password`, `autocomplete=off`.
13. **Console (S3):** 200 shows "Secret set on <YYYY-MM-DD HH:mm> UTC" and "Last connection test: PingOne issued a token"; each 422 outcome shows its fixed text; 500 shows the generic error; the region select has exactly six options and no field accepts a host or URL; axe passes.
14. **(S4)** Generator drift covers the new operations; existing CSP, offline, budget and config tests stay green.

**HITL H1 (PO, after S1a merges; real NA sandbox, never in CI):** create the worker app (custom role + Identity Data Read-Only; Token Endpoint Authentication Method **Client Secret Post**, Q4); `docker compose up`; console: North America, env ID, client ID, secret -> "PingOne issued a token"; then a wrong secret -> "PingOne refused ..." and the next correct connect still works; search `docker compose logs platform vault` for the first 6 characters of the secret: no hit. Report which outcome a wrong env ID gives.

**S1b (outline; its own red commit):** B1 stack smoke (S5): empty Vault, the page shows "No PingOne connection yet" and makes no PingOne call. B2 (S1): after test 1's PUT, `listConnections` returns it with `secretSetAt` = Vault's `created_time`; metadata without a data version gives no `secretSetAt`; a non-UUID key is skipped; a malformed Vault body -> 503; the data path is never read (stub Vault records paths). B3 (S3): status on load; "Replace secret" pre-fills all but the secret.

## 7. Tasks
| # | Task | Agent | Lit/dark |
|---|---|---|---|
| T0 | This plan, ADR-0011, staging contract | Architect | lit |
| T1 | After approval: ADR-0008 status line "amended by ADR-0011"; C2 plan binding/least-privilege/rotation lines point to ADR-0011; `CLAUDE.md` security sentence (ADR-0011 point 8); `diagrams/_src/c2_wormhole_core.py` adds console -> `credentials` -> Vault write and `credentials` -> `egress` -> `auth.pingone` (Orchestrator runs the generator) | Architect | lit |
| T2-T3 | S1-0: QA red E1-E5; Java dev `vaultWrite` | QA, Java dev | lit |
| T4 | S1a red: tests 1-14 + contract merge (after PR 55 and S1-0 merge) | QA | lit (contract), tests dark |
| T5 | `credentials` module (section 4) | Java dev | lit |
| T6 | Compose allow-list | Platform | lit |
| T7 | Regenerate client, `ConnectPage` | UI dev | lit |
| T8 | Reviews (Greptile + code-reviewer), PO reads the diff, merge; then H1 | Orchestrator, PO | HITL |
| T9 | S1b: red B1-B3, then Java dev + UI dev | QA, devs | lit |

Order: S1-0 can start now (needs only `egress`); S1a after VS-A1 and S1-0 merge; T5-T7 in parallel worktrees on the story branch; S1b after S1a. **No C2 story blocks S1a** (the check uses the secret in hand, ADR-0011 point 4).

## 8. Size estimate and exception
Excluding generated code, lockfiles and T0/T1 docs and contracts: **S1-0** ~25 + tests ~70 = **~95**. **S1a** platform ~175 + tests ~230, web ~70 + tests ~80, compose ~2 = **~555 (range 500-620)**. **S1b** platform ~70 + tests ~90, web ~40 + tests ~60, stack test ~25 = **~285**.
**Exception requested for S1a (Q1):** a tracer through every layer plus a security test list. If the diff passes ~620 the dev stops and reports; fallback: move T7 and tests 11-13 into S1b (S1a becomes the platform write path, tested at S1; S1b becomes "console Connect + status").

## 9. Risks
| Risk | Mitigation |
|---|---|
| PingOne worker apps default to `CLIENT_SECRET_BASIC` (**VERIFIED**, ADR-0011); egress posts the secret in the form body | Q4: PO sets Client Secret Post; otherwise every check is `CREDENTIAL_REJECTED` |
| PingOne status codes for a wrong secret or env ID (**UNVERIFIED**) | All 4xx except 429 map to one outcome; H1 reports the real one |
| Client ID or secret character set wider than the contract (**UNVERIFIED**) | Patterns are permissive (unreserved / printable ASCII); H1 shows a 400 if not; widening is a lit contract change |
| Vault dev mode forgets secrets on restart | Status is read from Vault (S1b), so it never claims a lost secret; the PO re-enters; durable Vault is C16 |
| KV v2 behaviour on the pinned image (mount at `secret/`, metadata before data, `max_versions` removal) **UNVERIFIED** | Tracer test 1 decides; stop and report if old versions survive |
| Spring/Tomcat TRACE logging of the body (**UNVERIFIED**) | Controller reads the raw stream, no converter; test 6 decides |
| Unauthenticated write endpoint before UI-7 (DNS rebinding could plant another tenant's secret) | Q5; local stack on 127.0.0.1, JSON required (no simple cross-site POST), PUT preflighted, no CORS |
| No audit row for connect-time calls (C2-S3 not built) | Q2 |
| Browser password manager may offer to save the secret (**UNVERIFIED** that `autocomplete=off` stops it) | Uncontrolled field, cleared after send; the PO declines the prompt; accepted |
| Each connect leaves an unused PingOne token valid up to 60 min (research TES-79) | Dropped unread in `credentials`; accepted |
| Testcontainers Vault + https stub + default `SSLContext` in one Spring test | QA moves the needed `egresstest` helpers to a shared test package (test code only) |

## 10. Open questions for the PO (one at a time)
1. **Size.** (a) Three stories: S1-0 (~95), S1a (~555, exception), S1b (~285) **(recommended: S1a is one tracer; the egress handle starts now in parallel)**; (b) four stories, each <= 400, using section 8's fallback (S1a platform only, console moves to S1b); (c) one story ~935.
2. **Audit.** No `audit` module exists, and ADR-0008 audits every Vault read and token exchange. (a) Ship S1a without audit rows; when C2-S3 lands it adds a `VAULT_WRITE` purpose and records connect checks as `TOKEN` rows **(recommended: no vendor data is read; the call is user-started; status records the outcome)**; (b) build C2-S3 first and block S1a on it.
3. **Check before store.** (a) Write to Vault only after PingOne issues a token; a failed check stores nothing **(recommended: no wrong secret in Vault, no half state, no broker needed)**; (b) store always and show the failed result.
4. **Token auth method.** Worker apps default to Client Secret Basic. (a) The PO sets the worker app to Client Secret Post in H1 **(recommended: one setting, no code)**; (b) add HTTP Basic to `egress.tokenEndpoint` (lit egress change, ~40 lines).
5. **Unauthenticated connect endpoint until UI-7.** (a) Accept on the local stack, with the residual written in ADR-0011 **(recommended)**; (b) add a `Host` header allow-list now (~15 lines + tests; blocks DNS rebinding; must also allow the vite proxy's host); (c) block S1a on UI-7 login.

## 11. Definition of Done
S1-0: E1-E5 green. S1a: tests 1-14 green locally and in CI; gates green; ADR-0011 accepted and T1 done; H1 passed by the PO; PO read the lit diff. S1b: B1-B3 green, including the CI `stack` job. Changed diagram regenerated in draw.io.
