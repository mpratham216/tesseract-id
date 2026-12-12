# Plan: M1-S1 Connect a PingOne tenant from the console

**Status:** Proposed; PO answered section 10 on 2026-12-07 (decisions 1-7), plan approval at merge of PR 58. **Lit** (secret handling, a new Vault write path, contracts, egress allow-list, inbound `Host` allow-list).
**Story:** Linear TES-83 `[M1-S1] Connect a PingOne tenant from the console`. First M1 slice; VS-A1 (TES-65) is merged on main, so `contracts/api/platform.yaml` exists. Split (PO decisions 1, 6): **S1-0** `egress` Vault write (new issue) and **S1-h** inbound `Host` allow-list (new issue), both start now in parallel; **S1a** connect and check (TES-83), after both merge; **S1b** status after reload (new issue).
**PO decisions (TES-73, 2026-12-06), not reopened:** client secret, client_credentials; custom read-only role without "Read application secret" + Identity Data Read-Only, no DaVinci role; write-only console field, `credentials` writes Vault, never returned/shown/logged/stored elsewhere, re-entry replaces; region dropdown -> fixed `api.`/`auth.pingone.<tld>` pair, no typed URLs; manual rotation, console shows "secret set on <date>" + last test; the PO creates the worker app, Tesseract never writes to PingOne. PO tenant: NA (`.com`).
**ADR:** [ADR-0011 connector credential write path](../adr/0011-connector-credential-write-path.md) (new, lit; amends [ADR-0008](../adr/0008-credential-broker-and-egress.md)). Respects [ADR-0005](../adr/0005-ui-stack.md), [ADR-0006](../adr/0006-contract-codegen.md), ADR-0010 (VS-A1).

## 1. Goal
The PO opens the console, picks a region, types the environment ID, client ID and client secret, and presses Connect. The platform asks PingOne for a token with that secret; only if PingOne issues one does `credentials` write the secret to Vault. The console shows "Secret set on <date> UTC" and "Last connection test: PingOne issued a token". The secret is never returned, shown again, logged or stored outside Vault, and entering it again replaces it.

## 2. Scope
**In (S1-0):** `egress.vaultWrite()`.
**In (S1-h):** an inbound `Host` header allow-list for every platform request (PO decisions 5, 6, 7; section 4a), its config, the 421 response on `verifySnapshot`, the compose healthcheck `Host` line.
**In (S1a):** a real `credentials` module with the `connectPingOne` endpoint, `Secret`, the region table and the check; KV v2 data + metadata write (ADR-0011); a Connect form on the console page; the NA host pair on the compose egress allow-list.
**In (S1b):** `listConnections` from Vault metadata; the console loads status on open; CI stack smoke.
**Out (named so nobody adds them):** reading PingOne data, snapshots, the connector that strips secret fields from what it reads (PO decision 2; the read slice owns it); disconnect/delete; rotation reminders; `private_key_jwt`/certificates; Basic auth at the token endpoint (decision 4); the C2 broker read path (S4/S5), token cache and authorizer; audit rows (decision 2); login, CSRF tokens, `Origin` checks (UI-7); a port in the `Host` allow-list, IPv6 literals, `X-Forwarded-Host` support; Vault TLS, AppRole (C16); the engine (never involved); DaVinci; other vendors.

## 3. Contracts (lit)
| File | What |
|---|---|
| `contracts/api/platform-connections.yaml` | **Staging file** (this PR): `PUT /api/connections/pingone/{environmentId}` (`connectPingOne`: 200 `Connection`, 400, 405, 413, 415, 421, 422 `ConnectionCheckFailed`, 503) and `GET /api/connections` (`listConnections`, S1b; 200, 421, 503). Shared response `components.responses.HostNotAllowed` (421, empty body). Secret only in `PingOneCredentialInput.clientSecret` (`writeOnly`, `format: password`); no response schema references it |
| `contracts/api/platform.yaml` | On main since VS-A1 (`verifySnapshot` only, `info.version` 0.1.0, no `components` yet). **S1-h's QA red commit** adds a top-level `components.responses.HostNotAllowed` copied verbatim from the staging file, adds `"421": {$ref: "#/components/responses/HostNotAllowed"}` to `verifySnapshot`, sets `info.version` 0.2.0. **S1a's QA red commit** copies the staging file's two `paths` and `components.schemas` verbatim (its `HostNotAllowed` must equal the one already there), sets 0.3.0 and deletes the staging file, all in that one commit. Any other shape difference: stop and ask the Architect (lit) |

Why PUT with the environment ID in the path: one connection per PingOne environment, idempotent, "re-entry replaces" is the same call, and a cross-site PUT is always preflighted. A connection never changes region or environment, so the bound origin never changes (ADR-0009 rule 5 cannot trigger).

## 4. Files and modules per layer
Base path `platform/src/main/java/com/tesseractid/platform/`. All S1a platform classes sit in package `credentials`, package-private (no public API yet; C2-S4 adds `CredentialBroker`).

| Story | Layer | Path | Change | Owner | Lit/dark |
|---|---|---|---|---|---|
| S1-0 | Platform | `egress/EgressClients.java` | `vaultWrite()` -> `VaultPost.post(String path, String token, byte[] json)`: POST to Vault address + path exactly, JSON, one token68 `X-Vault-Token`, echo-scanned, returns `EgressResponse` with **status only** (ADR-0011 point 2) | Java dev | lit |
| S1-h | Contracts | `contracts/api/platform.yaml` | `HostNotAllowed` + 421 on `verifySnapshot` (section 3) | QA, red commit | lit |
| S1-h | Platform | `system/HostAllowList.java` + `system/HostAllowListConfig.java` | inbound `Host` filter and its registration (section 4a) | Java dev | lit (security boundary) |
| S1-h | Platform | `src/main/resources/application.yml` | `tesseract.inbound.allowed-host-names: localhost,127.0.0.1` | Java dev | lit |
| S1-h | Deploy | `deploy/local/docker-compose.yml` | platform healthcheck sends `Host: localhost` (today it sends an HTTP/1.0 request with no `Host`, which the filter rejects) | Platform | lit |
| S1-h | Web | `web/src/api/generated/` | regenerated if the 421 changes the output (the existing drift test decides) | UI dev | dark (generated) |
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

## 4a. S1-h: inbound `Host` allow-list (PO decisions 5, 6, 7)
Blocks DNS rebinding: a page on `evil.example` that rebinds its name to 127.0.0.1 reaches the platform with `Host: evil.example[:port]`, a name it cannot avoid sending. **Vertical slice on its own:** contract (421 on `verifySnapshot`), platform filter, compose healthcheck, generated client; it protects VS-A1's echo endpoint and Actuator the moment it merges, and the CI `stack` job proves the compose platform stays healthy and the console's echo path still works with it on. S1a's endpoint inherits it (S1a test 15).
- **Where:** module `system` (platform-level concern, `allowedDependencies = {}` unchanged). `HostAllowList` is a plain servlet `Filter` (no `@Component`); `HostAllowListConfig` (`@Configuration`) registers it with a `FilterRegistrationBean`, URL pattern `/*`, order `Ordered.HIGHEST_PRECEDENCE`, so it runs before Spring MVC, the error page and any controller reads the body. Not a scanned component, so `@WebMvcTest` slices (VS-A1's `VerificationControllerTest`, `EngineFailureTest`) do not load it and stay unchanged (**UNVERIFIED** on Boot 4.2; if they pick it up, the dev stops and reports, never edits QA's tests).
- **Covers every path:** today `/api/verifications` and `/actuator/**`; from S1a `/api/connections/**`. One rule is simpler to test than a list of paths, and a rebinding page could otherwise use the echo endpoint as a free local oracle. The cost is one compose healthcheck line (section 4).
- **Config:** `tesseract.inbound.allowed-host-names`, a constructor-bound `@ConfigurationProperties` list, default `localhost,127.0.0.1` (direct `localhost:8080`, the compose healthcheck, `vite preview` on `127.0.0.1:4173`, `vite dev` on `localhost:5173`; the proxy forwards either the browser's host or `localhost:8080`, both allowed). Host **names only, no port**: the attacker controls the name, not which port we listen on, and random-port ITs keep working. Startup fails if the list is empty or an entry is not a lower-case DNS name or dotted IPv4 (`^[a-z0-9.-]{1,253}$`), so `*`, `:port`, `[::1]` or a blank entry never load.
- **Check:** exactly one `Host` header (`getHeaders("Host")`, the raw header, never `getServerName()`, which falls back to the connector's name); split an optional `:<1-5 digits>`; compare lower-cased, exactly. `X-Forwarded-Host` is ignored (`server.forward-headers-strategy` stays unset).
- **Reject (PO decision 7):** `421 Misdirected Request` with `setStatus` (not `sendError`, so no Boot error body), empty body, nothing logged with the header value, the request goes no further.

**Acceptance criteria (S1-h):** (1) allowed names pass on every path; (2) unknown, missing or empty `Host` -> 421, empty body, no controller or engine call; duplicated or malformed `Host` -> 400 (Tomcat) or 421, no controller or engine call (PO 2026-12-08); (3) VS-A1's stack test (echo through `vite preview`, CI `stack` job), `HealthEndpointIT` and the `@WebMvcTest` slices stay green unchanged; (4) the compose platform turns healthy; (5) `platform.yaml` documents the 421 on `verifySnapshot` and the generated client has no drift.

## 5. Seams (public; QA tests only through these)
| # | Seam | Used by |
|---|---|---|
| S1 | Platform on a random port (`@SpringBootTest`), real `egress`, Testcontainers Vault (compose's pinned `hashicorp/vault:1.20.4` digest, dev mode) and Postgres (as existing ITs); **fake PingOne** = the existing `egresstest.Stubs` https server, trusted as in `EgressTestSupport`; test beans `HostResolver` (public answer) and `PingOneHosts` (-> stub); allow-list = stub | S1a tracer, platform tests |
| S2 | `EgressClients` in the egress-only context (`EgressTestSupport`) | S1-0 tests |
| S3 | Browser on `vite preview` with Playwright `page.route('/api/connections/**')` | console tests |
| S4 | Structural checks: Modulith, `ModuleRules`, generator drift | boundary tests |
| S5 | Real local stack (compose) + browser, empty Vault, no PingOne call | S1-h N3, S1b smoke |
| S6 | Platform on a random port (`@SpringBootTest`, Postgres as existing ITs), raw socket client (`java.net.http` refuses to set `Host`), test `EngineClient` bean that records calls | S1-h tests |

## 6. QA test list, TDD order (red before green)
**S1-0 (seam S2)**
E1. `vaultWrite().post` sends one POST to exactly address + path, body bytes unchanged, `Content-Type: application/json`, exactly one `X-Vault-Token`. E2. On 200 and 204 the response body is empty; 403 and 500 keep the status, body empty. E3. Nothing sent for: path without leading `/`, `//host`, token missing, empty or not token68 (`my!root`), null body. E4. Vault token echoed in body (verbatim, JSON-escaped, base64) or request-id header -> `CREDENTIAL_ECHO` alone. E5. `onlyCredentialsUsesTokenEndpointAndVault` covers `vaultWrite` (bad fixture: `wormhole` calls it); keep-nothing and public-API rules stay green.

**S1-h**
N1. **Filter (S6):** for `POST /api/verifications` and `GET /actuator/health`: `Host: localhost:<port>`, `127.0.0.1:<port>` and `LOCALHOST` pass the filter (reach the endpoint's own status). 421, empty body, no engine call, for: `Host: evil.example` and `evil.example:<port>` (rebinding), `localhost.evil.example`, `127.0.0.1.nip.io`, `[::1]:<port>`, empty `Host:`, `Host: evil.example` with `X-Forwarded-Host: localhost`, and an HTTP/1.0 request without `Host`. HTTP/1.1 without `Host`, `Host: localhost:abc` and two `Host` headers -> 400 or 421 (Tomcat answers 400 before any filter; PO 2026-12-08), any body, and no engine call. Log sweep: `evil.example` appears in no log line.
N2. **Config (`ApplicationContextRunner` on `HostAllowListConfig`):** startup fails for an empty list, `*`, `localhost:8080`, `[::1]`, `Localhost`; succeeds for the default.
N3. **Stack (S5, existing):** VS-A1's stack test through `vite preview` -> platform stays green unchanged in the CI `stack` job, and the compose platform turns healthy (proves the proxy's `Host` and the healthcheck line are allowed).
N4. **(S4)** Generator drift covers the 421 on `verifySnapshot`; existing web tests stay green.

**S1a**
1. **Tracer (S1):** PUT NA, synthetic env ID (upper case), client ID, sentinel secret -> 200 `Connection` {`PINGONE`, env lower case, NA, client ID, `secretSetAt`, `lastCheck` `TOKEN_ISSUED`}, no sentinel in the body. The fake got exactly one `POST /<env>/as/token`, form exactly `grant_type`, `client_id`, `client_secret`, no `Authorization`. Vault (read by the test with its root token): data exactly {`clientId`, `clientSecret`, `tokenUrl` `<auth>/<env>/as/token`, `apiOrigin` `<api>`, `scope` ""}; metadata `max_versions` 1, `custom_metadata` exactly {`vendor`, `region`, `clientId`, `checkedAt`, `checkOutcome`}. A second PUT with a new sentinel: data holds only the new secret; metadata lists one version and reading the old version number finds nothing.
2. **Check outcomes (S1):** fake 400, 401, 403, 404 -> `CREDENTIAL_REJECTED`; 429, 500, 503, refused connection, timeout (`exchange-timeout` 1 s) -> `PINGONE_UNAVAILABLE`; stub not on the allow-list -> `HOST_NOT_ALLOWED`; 302 -> `UNEXPECTED_RESPONSE`. Each: 422 `{outcome}`, at most one request at the fake, no Vault data or metadata; when a connection was stored before, data and metadata are unchanged.
3. **Input (S1):** 400, empty body, nothing sent to the fake or Vault, for: malformed JSON, trailing text, BOM, invalid UTF-8, root not an object, duplicate key, extra property, missing field, `null`, region `na` or unknown, client ID with `/`, space or 129 chars, secret empty, 257 chars, with space, control or non-ASCII character, env ID `../x`, `1-1-1-1-1`, 35 chars.
4. **Size and type (S1):** 4 KiB + 1 with honest `Content-Length` and streamed (`getContentLength()` -1, as VS-A1's `VerificationControllerTest`) -> 413; `text/plain` and no `Content-Type` -> 415; POST, GET, DELETE on the PUT path -> 405. Nothing sent.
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
15. **Host filter covers the new path (S1, raw socket as N1):** `PUT /api/connections/pingone/<env>` with `Host: evil.example` -> 421, empty body, nothing at the fake PingOne or Vault; with `Host: localhost:<port>` it reaches the controller.

**HITL H1 (PO, after S1a merges; real NA sandbox, never in CI):** create the worker app (custom role + Identity Data Read-Only; Token Endpoint Authentication Method **Client Secret Post**, decision 4); `docker compose up`; console: North America, env ID, client ID, secret -> "PingOne issued a token"; then a wrong secret -> "PingOne refused ..." and the next correct connect still works; search `docker compose logs platform vault` for the first 6 characters of the secret: no hit. Report which outcome a wrong env ID gives.

**S1b (outline; its own red commit):** B1 stack smoke (S5): empty Vault, the page shows "No PingOne connection yet" and makes no PingOne call. B2 (S1): after test 1's PUT, `listConnections` returns it with `secretSetAt` = Vault's `created_time`; metadata without a data version gives no `secretSetAt`; a non-UUID key is skipped; a malformed Vault body -> 503; the data path is never read (stub Vault records paths). B3 (S3): status on load; "Replace secret" pre-fills all but the secret.

## 7. Tasks
| # | Task | Agent | Lit/dark |
|---|---|---|---|
| T0 | This plan, ADR-0011, staging contract | Architect | lit |
| T1 | After approval: ADR-0008 status line "amended by ADR-0011"; C2 plan binding/least-privilege/rotation lines point to ADR-0011; `CLAUDE.md` security sentence (ADR-0011 point 9); `diagrams/_src/c2_wormhole_core.py` adds console -> `system` Host filter -> `credentials` -> Vault write and `credentials` -> `egress` -> `auth.pingone` (Orchestrator runs the generator) | Architect | lit |
| T2-T3 | S1-0: QA red E1-E5; Java dev `vaultWrite` | QA, Java dev | lit |
| T4 | S1-h red: N1-N4 + `platform.yaml` 421 (section 3) | QA | lit (contract), tests dark |
| T5 | S1-h: `system` Host allow-list (section 4a), `application.yml`, compose healthcheck `Host`; regenerate the web client if N4 needs it | Java dev, Platform, UI dev | lit (generated client dark) |
| T6 | S1-h reviews (Greptile + code-reviewer), PO reads the diff, merge | Orchestrator, PO | HITL |
| T7 | S1a red: tests 1-15 + contract fold (section 3; after S1-0 and S1-h merge) | QA | lit (contract), tests dark |
| T8 | `credentials` module (section 4) | Java dev | lit |
| T9 | Compose egress allow-list | Platform | lit |
| T10 | Regenerate client, `ConnectPage` | UI dev | lit |
| T11 | S1a reviews (Greptile + code-reviewer), PO reads the diff, merge; then H1 | Orchestrator, PO | HITL |
| T12 | S1b: red B1-B3, then Java dev + UI dev | QA, devs | lit |

Order: S1-0 and S1-h start now, in parallel (S1-0 needs only `egress`, S1-h only `system`; they touch no common file); that is the 2-dev-stories-in-flight limit. S1a after both merge (VS-A1 is already on main); T8-T10 in parallel worktrees on the story branch; S1b after S1a. **No C2 story blocks S1a** (the check uses the secret in hand, ADR-0011 point 4).
**HITL:** every slice is lit, so each is HITL; the human step is the PO reading the lit diff before merge (S1-0: `vaultWrite`; S1-h: filter, config, contract, compose healthcheck; S1a: credentials, contract, compose, `ConnectPage`, then H1 on the real sandbox; S1b: Vault list read and console status).

## 8. Size estimate and exception
Excluding generated code, lockfiles and T0/T1 docs and contracts: **S1-0** ~25 + tests ~70 = **~95**. **S1-h** filter + config ~45, `application.yml` 1, compose 1, tests ~75 = **~125** (range 110-150). **S1a** platform ~175 + tests ~235 (test 15 ~5), web ~70 + tests ~80, compose ~2, `application.yml` 1 = **~560 (range 510-620)**. **S1b** platform ~70 + tests ~90, web ~40 + tests ~60, stack test ~25 = **~285**.
**Exception (PO decision 1, granted at ~555; decision 6 moved the Host filter out):** if the S1a diff passes 620 lines (PO confirmed 2026-12-07) the dev stops and reports; fallback: move T10 and tests 11-13 into S1b (S1a becomes the platform write path, tested at S1; S1b becomes "console Connect + status").

## 9. Risks
| Risk | Mitigation |
|---|---|
| PingOne worker apps default to `CLIENT_SECRET_BASIC` (**VERIFIED**, ADR-0011); egress posts the secret in the form body | Decision 4: PO sets Client Secret Post in H1; otherwise every check is `CREDENTIAL_REJECTED` |
| PingOne status codes for a wrong secret or env ID (**UNVERIFIED**) | All 4xx except 429 map to one outcome; H1 reports the real one |
| Client ID or secret character set wider than the contract (**UNVERIFIED**) | Patterns are permissive (unreserved / printable ASCII); H1 shows a 400 if not; widening is a lit contract change |
| Vault dev mode forgets secrets on restart | Status is read from Vault (S1b), so it never claims a lost secret; the PO re-enters; durable Vault is C16 |
| KV v2 behaviour on the pinned image (mount at `secret/`, metadata before data, `max_versions` removal) **UNVERIFIED** | Tracer test 1 decides; stop and report if old versions survive |
| Spring/Tomcat TRACE logging of the body (**UNVERIFIED**) | Controller reads the raw stream, no converter; test 6 decides |
| Unauthenticated write endpoint before UI-7 (DNS rebinding could plant another tenant's secret) | Decision 5: `Host` allow-list (S1-h, 4a), merged **before** S1a, so the write endpoint never ships without it; plus local stack on 127.0.0.1, JSON required (no simple cross-site POST), PUT preflighted, no CORS. Residual: any local process can still call it (ADR-0011) |
| `Host` filter breaks a caller that sends no or another `Host` (compose healthcheck today; `@WebMvcTest` slices if they load it) | S1-h: healthcheck sends `Host: localhost`; filter not a scanned component; S1-h acceptance criteria 3-4, N3 |
| Vite proxy `changeOrigin` default (**UNVERIFIED**: [docs](https://vite.dev/config/server-options.html) give no default) | Both outcomes (`127.0.0.1:4173` or `localhost:8080`) are allowed; N3 decides |
| S1-h and S1a both edit `platform.yaml`, `application.yml` and compose | S1a starts only after S1-h merges and folds the contract on top of it (section 3) |
| No audit row for connect-time calls (C2-S3 not built) | Decision 2 |
| Browser password manager may offer to save the secret (**UNVERIFIED** that `autocomplete=off` stops it) | Uncontrolled field, cleared after send; the PO declines the prompt; accepted |
| Each connect leaves an unused PingOne token valid up to 60 min (research TES-79) | Dropped unread in `credentials`; accepted |
| Testcontainers Vault + https stub + default `SSLContext` in one Spring test | QA moves the needed `egresstest` helpers to a shared test package (test code only) |

## 10. Decided by the PO (2026-12-07)
1. **Size: (a)** three stories: S1-0 (~95, starts now in parallel), S1a (size exception granted at ~555), S1b (~285). Decision 6 adds S1-h.
2. **Audit: (a)** S1a ships without audit rows; C2-S3 later adds a `VAULT_WRITE` purpose and records connect checks as `TOKEN` rows.
3. **Check before store: (a)** write to Vault only after PingOne issues a token; a failed check stores nothing.
4. **Token auth: (a)** the PO sets the worker app to Client Secret Post in H1; no egress change.
5. **Unauthenticated endpoint: (b)** add a `Host` header allow-list now (section 4a), changed from the Architect's recommendation (a).
6. **Split the Host allow-list** into its own story **S1-h** (~125: filter + config + tests), in parallel with S1-0 now; S1a goes back to ~555 (the granted exception) and depends on S1-0 and S1-h.
7. **421 Misdirected Request** for a `Host` not on the list: kept.

## 11. Definition of Done
S1-0: E1-E5 green. S1-h: N1-N4 green locally and in CI (N3 in the `stack` job); gates green; compose platform healthy with the filter on; `platform.yaml` 0.2.0 merged; PO read the lit diff. S1a: tests 1-15 green locally and in CI; gates green; ADR-0011 accepted and T1 done; H1 passed by the PO; PO read the lit diff. S1b: B1-B3 green, including the CI `stack` job. Changed diagram regenerated in draw.io.
