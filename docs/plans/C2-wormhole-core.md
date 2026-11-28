# C2 · Wormhole core: Plan
*Linear TES-22 · 2026-11-24 · status: **Approved (PO, 2026-11-25); C2-S1 amendments approved (PO, 2026-11-26)**, including ADR-0008 rules 10 and 11, the story split (S2b, S2c, S5b, S7b) and D10 · Lit* · **Approval does not cover:** the backlog (TES-18), reading a real tenant, or login. Each needs its own PO approval.

## Goal
The platform can read a vendor safely: fetch a credential from Vault, make read-only calls to an allow-listed host, audit every call, and store the result as a versioned, hashed snapshot. **Done when** ([delivery plan](../01-delivery-plan.md), C2): a snapshot from a **mock** vendor is stored and versioned, and tests prove that secrets never appear in logs or responses.

**Out of scope:** real connectors and certificate or private-key client auth (C3/C7), engine bindings (C4) and the guard on everything the platform sends to the engine (ADR-0008 rule 12; a C4 story, must land before C4 sends data), any vendor write, HTTP endpoints, a scheduler, sign-in logs (event data, not snapshot objects; C3/C6), IR normalisation, retention and purge jobs, encryption at rest and network-level egress rules (C16).

**Contracts:** none change. C2 adds no HTTP API; module APIs are Java. Snapshots hold *vendor-native* JSON, so C2 does not need C1's IR.

## Evidence used
Spike report `spike/REPORT.md` (branch `chore/spike-c2-vault`, 10 tests reported green). I read the report plus its HTTP and ArchUnit tests; I did not run them, and the spike code is not reused.

| Spike finding | What this plan does |
|---|---|
| Plain `RestClient` does Vault KV v2 in about 6 lines; spring-vault 4.0.0 also works | Use `RestClient`; no spring-vault |
| `RestClient` on the JDK `HttpClient` handles paging, 429, timeouts and no redirects | Use it |
| Default records leak secrets via `toString`; a `Secret` holder does not | `Secret` holder, package-private to `credentials` |
| Modulith alone does not restrict *callers* of `credentials`; ArchUnit does | Both. Use `onlyHaveDependentClassesThat`: the spike's `onlyBeAccessed` covers member access, not type references such as fields and signatures |
| A non-GET interceptor is bypassable | Enforce in the request factory, where every request is created, plus read-only vendor scopes |

**Not proven by the spike (tests below must prove it):** error bodies leaking through exceptions, `Retry-After` dates and caps, slow-drip response bodies, body size caps, Vault outage and token expiry, log cleanliness at TRACE. **Gap found in C0:** `ArchitectureRulesTest` guards only `org.springframework.vault..`. With plain `RestClient` that rule passes vacuously, so S2 and S4 replace it with the rules under "Module boundaries".

## Modules and public APIs
All under `com.tesseractid.platform`. Public types sit in the module's base package; everything else is in sub-packages, hidden by Modulith. Every module declares `allowedDependencies`.

| Module | Public API (indicative) | May depend on | Owns schema |
|---|---|---|---|
| `egress` (new, smallest) | `EgressClients.vendor(origin, authorizer).get(uri)` · `.tokenEndpoint(uri).post(form)` one exact URI · `.vault().get(path, token)`; all return `EgressResponse`; echo guard inside (ADR-0008) | none | none |
| `audit` | `VendorCallAudit.attempt(call) -> CallId`, `.outcome(callId, result)` | none | `audit` |
| `credentials` | `CredentialBroker.authorizer(ConnectionId) -> VendorAuthorizer` (`ClientHttpRequestInterceptor` + `URI origin()`); `CredentialUnavailableException` (reason enum only) | `egress`, `audit` | none (Vault) |
| `snapshots` | `SnapshotWriter` (`begin`, `stage` (each object's original bytes, ADR-0008 rule 11), `publish`, `abort`), `SnapshotReader` (`latest`, `read`, `changes`) | none | `snapshots` |
| `wormhole` | `VendorClient.pages(Operation, NextLink)`, `SyncService.sync(ConnectionId, Connector)`, `Connector` SPI | `egress`, `audit`, `credentials`, `snapshots` | none |

Why a fifth module: both `credentials` (token endpoint) and `wormhole` (reads) need guarded HTTP. One owner means one place to review. `ConnectionId` is a UUID type, so it cannot traverse a Vault path. C3 connectors depend only on `wormhole`.

### Module boundaries (tests, all stories; each rule has a bad fixture proving that it can fail)
1. `ApplicationModules.verify()` passes, with explicit `allowedDependencies` on every module.
2. Only `wormhole` depends on `credentials`; only `wormhole` and `credentials` depend on `egress`; only `credentials` may call `tokenEndpoint` or `vault`.
3. Only `egress` uses `java.net.http..`, `java.net.URL#openConnection`, sockets, any `ClientHttpRequestFactory`, or `RestClient`/`RestTemplate`/`WebClient`. Exception: `credentials` may name the `ClientHttpRequestInterceptor` SPI types. Only `egress` calls `intercept` or implements `ClientHttpRequestExecution`; only `credentials` implements `VendorAuthorizer` (test stubs exempt). `egress`'s public API exposes no Spring or JDK client type except the authorizer parameter.
4. A source scan finds the Vault token setting only in `credentials`, the Vault address setting only in `egress`, and both otherwise only in `application.yml`.
5. Each module's SQL names only its own schema (source scan).
6. From S4: JSON is read with Jackson 3 from bytes only, no `JsonReadFeature` is named, and the only `StreamReadFeature` used is `STRICT_DUPLICATE_DETECTION`, on in every mapper (ArchUnit; ADR-0008 rule 11).

## Credential broker
- **Who may call:** `wormhole` only. Connectors, the engine and scripts never can.
- **What never leaves:** Vault token, client secret, Vault payload, token response. `wormhole` receives an opaque `VendorAuthorizer`, not a value; only `origin()` is readable. `wormhole` asks for one before **every** attempt, outside `egress`, after any wait and holding the permit, immediately before the READ ATTEMPT; all Vault and token I/O happens there, never inside `intercept` (ADR-0008 rule 1). It adds `Authorization` only when the request origin equals the bound origin, and is the only interceptor (audit is plain code around `get`). The header exists in request memory inside the JVM: accepted, and covered by the leak tests.
- **Binding in Vault:** KV v2 `secret/tesseract/connections/<uuid>` holds `clientId`, `clientSecret`, `tokenUrl`, `apiOrigin`, `scope`. Where a secret may be sent has the same trust level as the secret, so DB or config edits cannot redirect it. Both hosts must **also** be in `tesseract.egress.allowed-hosts`.
- **Least privilege:** the platform's Vault policy is `read` on `secret/data/tesseract/connections/*` only. The broker never writes; an operator loads secrets with the Vault CLI.
- **`Secret`:** final class, private `char[]`, redacted `toString`, not `Serializable`, package-private `reveal()`. No records hold secrets. Short-lived `String` copies in heap are unavoidable (JSON, headers): accepted.
- **OAuth:** `client_credentials` with client secret in C2. The token is cached in memory only, until expiry minus 60 s. At most one exchange is in flight per connection. The secret is re-read from Vault on each exchange and never cached.
- **Rotation:** the operator writes a new KV version. It is picked up at the next exchange with no restart. On a vendor 401 the authorizer drops the token it used and `wormhole` retries **once** with a new authorizer, audited as its own attempt. Old vendor secrets need an overlap of at least one token lifetime. Removing a secret stops new exchanges; an issued token stays valid until expiry, so emergency revocation happens at the vendor.

| Failure | Behaviour (always fail closed, no fallback credential) |
|---|---|
| Vault down, sealed, 403 or timeout | Cached token usable until expiry, then `VAULT_UNAVAILABLE` or `VAULT_DENIED`; the platform still starts |
| Entry missing, malformed, host not allowed, or `apiOrigin` differs from the running sync's pinned origin | `NOT_CONFIGURED` / `BINDING_REJECTED`; no vendor call |
| Token endpoint 4xx / 5xx | `REJECTED` (no retry) / retry policy below, then `UNAVAILABLE` |
| Vault or token endpoint 2xx whose body is not strict JSON or has no object root (empty, whitespace, `null`, array, scalar) | Vault `NOT_CONFIGURED`, token `UNAVAILABLE`; no retry, nothing cached. Audit category `MALFORMED_BODY`, a "response" category: status and bytes kept, object count and request id empty |
| Vendor or Vault response contains the token just sent, verbatim (any status, body or returned header), JSON-escaped once (body, valid JSON or not), or from S2c in base64, hex or percent form (ADR-0008 rule 9) | `CREDENTIAL_ECHO`, no status, no retry; nothing of the response is stored, logged or returned; the sync aborts and publishes nothing (Vault: the exchange fails). The same for a 2xx body that is not strict UTF-8 or holds a raw NUL, as `UNSUPPORTED_ENCODING` (an echo wins) |
| Any other exception | Rethrown with reason and status only. No body, no cause chain from the HTTP client |

## Vendor HTTP host
| Concern | Rule (defaults are configuration) |
|---|---|
| Read-only | Request factory rejects everything but GET. The only POST is the broker's exact `tokenUrl`. Second layer: read-only vendor scopes granted by the operator (C3 documents them). Read-style POSTs (Graph `$batch`) stay blocked; needing one is a lit plan change |
| Egress allow-list | Exact `https` host and port, no wildcards, no userinfo, empty by default. Checked on **every** request, including `nextLink` and delta links, which must keep the bound origin |
| SSRF | Redirects `NEVER`; no ambient proxy; all resolved addresses must be public (reject loopback, any-local, link-local incl. 169.254.169.254, private, ULA, CGNAT, multicast). The test exception is a test-only bean, never a property |
| DNS rebinding | The check-then-connect gap remains: accepted because hosts are exact and TLS names are verified. Network-level egress comes in C16 |
| Timeouts | Connect 5 s; **whole exchange** 30 s including the body, for each HTTP exchange on its own: a vendor exchange starts after the token is in hand. Token retries and waits count only towards the sync's 2 h |
| Size | Uncompressed responses only (`Content-Encoding` is refused, so the echo guard scans what is parsed), 2xx bodies strict UTF-8 and strict JSON, other bodies dropped in `egress`; body 32 MB, 10,000 pages, repeated-link detection; a breach fails the sync, never truncates |
| Paging | Connector supplies the next-link extractor; pages are streamed, not all held in memory |
| Throttling | One request in flight per connection. Honour `Retry-After` (seconds or date). If it exceeds 120 s, stop with `THROTTLED`; never retry early |
| Retries | 429, 502, 503, 504 and I/O errors: at most 5 attempts, exponential backoff with jitter. 401 once (see above). Other 4xx, `CREDENTIAL_ECHO`, `UNSUPPORTED_ENCODING`, `MALFORMED_BODY`, `BINDING_REJECTED` and `CredentialUnavailableException` (its reason kept) never. No Resilience4j: a loop and a semaphore (D2) |
| Errors | `VendorCallException`: category, status (none for an echo, a refused encoding or an unscanned response), operation name. The response body is discarded |

## Audit log
Append-only `audit.vendor_call`, **two rows per attempt**: ATTEMPT before the call, OUTCOME after. Each commits in its own transaction, so a rolled-back sync keeps its trail. If ATTEMPT cannot be written, **the call is not made**. ATTEMPT leaves every result column empty; `outcome` copies the identity columns from the ATTEMPT row (ADR-0009 rule 6). If OUTCOME cannot be written, the result is discarded and the sync fails. ATTEMPT without OUTCOME means "unknown". No DB transaction is open during a vendor call. A trigger rejects UPDATE, DELETE and TRUNCATE. This stops accidents and application bugs, not a DB owner (separate DB roles and tamper evidence: C12/C16).

| Recorded | Never recorded (or logged) |
|---|---|
| call id, phase, time, connection id; vendor (connector constant) and sync run id (both required for `READ`, empty for `VAULT_READ` and `TOKEN`) | `Authorization`, cookies, any other request header |
| purpose (`VAULT_READ`, `TOKEN`, `READ`), method, host (`tokenUrl` host for `TOKEN`; empty for `VAULT_READ`) | raw path and query string (hold ids, UPNs, cursors) |
| operation name (code constant, e.g. `users.list`, `vault.read`, `token.exchange`) | request and response bodies, or hashes of them |
| attempt number, duration; status, bytes (of the returned body, so 0 outside 2xx), object count (`READ` only); all three empty for an echo, a refused encoding or an unscanned response (`TOKEN`: an incomplete one) | object ids, names, e-mails, IPs, delta tokens |
| vendor request id (`[A-Za-z0-9-]`, max 64, else dropped; `READ` only; empty for an echo, a refused encoding or an unscanned response) | exception messages, Vault path, secret version |
| error category (enum) | anything free-text from the vendor |

## Snapshot store
- **Ownership (resolves the ADR-0002 follow-up):** one Postgres **schema per module**, one Flyway history, no cross-schema foreign keys or joins. Pre-assigned: V2 `audit`, V3 `snapshots`, V4 `snapshots` cursors.
- **Tables:** `sync_run` (lease), `snapshot` (connection, seq, FULL/DELTA, window start and end, manifest hash), `object_version` (connection, type, object id, hash, body `jsonb`, `valid_from_seq`, `valid_to_seq`), `staged_object`, `sync_cursor`.
- **Versions:** an unchanged object adds no row; a change closes one interval and opens another. Bodies and hashes are immutable; only `valid_to_seq` is set, once. Any past snapshot can be read by seq. All keys start with connection id; there is no dedupe across connections.
- **Content hash:** SHA-256 over canonical JSON (keys sorted, numbers normalised as decimals, array order kept (C3 connectors sort known sets), UTF-8), prefixed with the algorithm version (`v1:`). Duplicate keys, `\u0000`, lone surrogates, and numbers with more than 1,000 digits or an exponent beyond ±1,000 are rejected and fail the sync. The hash is computed at `stage` from each object's original bytes; the `jsonb` body equals them as a JSON value, not as text (ADR-0009 rule 3). It is our own form, not RFC 8785. **Manifest hash:** SHA-256 over an unambiguous, length-prefixed encoding of sorted (type, id, hash). Connection id is excluded, so equal states compare equal.
- **Publish:** pages go to staging, then one transaction publishes entries, snapshot and cursors. A failed or partial sync publishes nothing. FULL marks missing objects deleted **only** for types fully paged in this run. One running sync per connection (unique index, lease). The run id is a fencing token: an expired run cannot publish.
- **Delta:** cursor per (connection, type), advanced only by publish. Items are complete objects or removals; replay is idempotent. An expired cursor (410) triggers a full sync of that type. A vendor that reports expiry with another 4xx (check Graph `syncStateNotFound`) is a C3 check: `egress` drops that body, so the cursor would be reused (ADR-0008 costs; no fix designed here). Each cursor stores its origin; if any differs from the run's pinned origin, all types sync in full. Cursors are treated as sensitive: never logged or audited. Vendors whose delta returns *partial* objects must re-fetch in the connector (Graph behaviour: UNVERIFIED, C3).
- **Honesty:** a snapshot is a *window*, not a point in time; readers get start and end so later verdicts can flag drift or staleness as RISK.
- **Sensitive data:** bodies hold PII and stay in the `snapshots` schema; never in logs, exceptions or `toString`. Tests use synthetic data only.

## Threat model (short)
Assets: vendor credentials, Vault token, customer directory data, audit integrity, snapshot truth. Trusted: compiled platform code, Vault, Postgres. Untrusted: **all vendor input**, the engine, scripts.

| Threat | Control | Residual |
|---|---|---|
| Secret in log, exception, health or DB | `Secret`, body-free errors, TRACE sentinel sweep (S9) | Heap dumps; `jdk.httpclient.HttpClient.log` (S2 refuses to start if set) |
| Malicious `nextLink` or redirect steals the bearer (SSRF) | Origin binding, allow-list, no redirects, address check | DNS timing gap |
| Vendor echoes the token into a body or request id | Echo guard and strict UTF-8 in `egress` (S2b), encoded forms (S2c), strict JSON from bytes (S4, S5b, S7) | Double-escaped or double-encoded, mixed-case hex, split, hashed or different tokens (ADR-0008 limits; accepted for C3, PO 2026-11-26, revisited before prod); engine guarded from C4 (rule 12) |
| Config or DB edit redirects a secret | Binding lives in Vault **and** allow-list | Vault admin compromise |
| Connector bug writes to the customer | GET-only factory, ArchUnit, read-only scopes | A vendor GET with side effects |
| Other module takes credentials | ArchUnit dependents rule, Modulith | Reflection, malicious dependency (SCA and review) |
| Engine reaches Vault or secrets | No API in C2; separate compose networks | Engine has general internet access locally: closed for scripts in C4 |
| Vendor exhausts memory or time | Size, page, time caps | Slow but legal syncs |
| Truncated sync hides objects, giving a false PASS | Publish only complete types; caps fail the sync | Vendor lies, or lacks permission to list everything (C3 checks scopes) |
| Audit gap or tampering | Write-ahead, fail closed, append-only trigger | DB owner |
| Over-privileged Vault token | Scoped token (S10) | Static token until AppRole or workload identity (C16) |

## Stories (QA's failing tests are the first commit of each)
All estimates are at most 400 changed lines and 10 steps, tests included; a story that overruns is split (S6 is the tightest). **All are lit** unless noted. Java dev on `sonnet`, reviewer on `opus`. S4 adds `CredentialBroker`'s signature; S5 completes it. Test scaffolding and fixtures inside a story remain dark; the story diff is still lit.

| Story | Agent | Lines | Depends on |
|---|---|---|---|
| **S1** ADR-0008 (broker and egress), ADR-0009 (data ownership and snapshots), ADR-0002/0004 notes, draw.io C2 diagram | Architect | docs | plan approval |
| **S2** `egress` guarded clients and boundary rules | Java | 380 | S1 |
| **S2b** `egress` echo guard, JSON escapes and strict UTF-8 included (split: S2 is full) | Java | 340 | S2 |
| **S2c** `egress` encoded echo: base64, hex, percent (D10; must land before C3) | Java | 300 | S2b |
| **S2d** `egress` echo scan bounded by the exchange deadline; token cap 8,192 (TES-59, PR 34 follow-up; before C3) | Java | 60 + tests | S2c |
| **S3** `audit` append-only log | Java | 255 | S1 |
| **S4** `credentials`: Vault read, `Secret`, binding checks, strict JSON and boundary rule 6 | Java | 400 | S2b, S3 |
| **S5** `credentials`: token exchange, cache, rotation, authorizer | Java | 365 | S4 |
| **S5b** `wormhole` strict JSON page reader, object root, original byte range per object (split: S6 is full) | Java | 150 | S4 |
| **S6** `wormhole` `VendorClient`: paging, throttling, retries, audit (stub broker and authorizer in tests) | Java | 400 | S2b, S3, S4, S5b |
| **S7** `snapshots`: canonical hash, full publish, read | Java | 340 | S1 |
| **S7b** `snapshots`: number caps, reader limits (split: S7 passed 400) | Java | 90 | S7 |
| **S8** `snapshots`: delta, cursors, leases | Java | 300 | S7 |
| **S9** `SyncService`, mock-vendor end-to-end, leak sweep | Java | 375 | S5, S6, S7b, S8 |
| **S10** Local stack: scoped Vault token replaces the root token for the platform | Platform | 80 | S4 |

### Acceptance criteria and tests first
**S2 (egress)**
1. `vendor()`: POST, PUT, PATCH, DELETE, HEAD, OPTIONS and custom methods throw, including when an interceptor rewrites the request; the stub server receives none.
2. Rejected before connecting: `http`, other host or port, userinfo, sub-domain and suffix lookalikes, trailing-dot and encoded hosts, empty allow-list, every blocked address class in IPv4 and IPv6, a host with one public and one private address.
3. A 302 is not followed; an ambient proxy is ignored; a TLS name mismatch fails.
4. Slow headers **and** slow-drip body end at the exchange timeout; a 32 MB + 1 byte body fails.
5. `tokenEndpoint` accepts POST to that exact URI only. Startup fails if JDK HTTP logging is set. Boundary rules 1-5 with bad fixtures. Every S2 authorizer stub sets one valid Bearer header (S2b refuses to send without it).
6. **S2b (echo guard):** the six S2b rows of ADR-0008's test table ("keeps nothing", "echoes the sent token", "JSON-escaped echo", "another encoding", "cannot be blinded", "unscanned response"). 7. **S2c (encoded echo):** ADR-0008's "encoded echo" row. 8. **S2d (echo scan deadline, TES-59; lit):** *Contract* (package-private, named so QA can write against it): `EchoGuard.echoes(byte[] body, String token, BooleanSupplier expired)` and `echoes(String header, String token, BooleanSupplier expired)`, which throw `EgressException(TIMEOUT)` when `expired` is true at a check; `static final int WINDOW_CHARS` (`W`); `Exchange` passes its own supplier and checks it once more after the UTF-8 check. *AC:* (a) ADR-0008's "echo scan stops at the deadline" row; (b) precedence as rule 9 says: a finding wins over the clock, the clock over a pass, an echo never comes out either way; (c) no other behaviour changes (S2b and S2c suites green, no new field). *Measurement* (QA writes it as `EchoScanMeasureTest`, run only when env `TESSERACT_MEASURE=1`, so CI skips it; the dev runs it on JDK 25 and pastes the output in the PR): synthetic token `A` × 8,191 + `B`; five bodies of exactly 32 MiB, each with at least one `\` and one `%` so all four views exist: `A` repeated, `41` repeated (hex), `QUFB` repeated (base64), `%41` repeated, `A` repeated. The injected clock never expires and records `System.nanoTime()` at each call; the gap is the longest time between scan start, consecutive calls and return. Three warm-up runs, then five measured runs per body. **The number that decides:** the largest gap over all bodies and runs must be at most **250 ms**. Start with `W` = 256 Ki and halve it until that holds; if it does not hold at 64 Ki, stop and report (lit). The PR also records each body's whole-scan time and `W`.

**S3 (audit)** 1. ATTEMPT and OUTCOME survive rollback of a surrounding transaction. 2. UPDATE, DELETE and TRUNCATE fail. 3. A hostile vendor request id is dropped. 4. The API has no free-text parameter, and the columns equal the approved list exactly. 5. A failed write throws to the caller. 6. `VAULT_READ` and `TOKEN` rows are accepted only without sync run id, vendor, object count and vendor request id, `READ` only with sync run id and vendor; `host` is refused for `VAULT_READ` and required for the others; an ATTEMPT with any result column is rejected (direct SQL). 7. For every category without a response, an OUTCOME with a status, bytes, object count or request id is rejected (direct SQL, each column alone); `MALFORMED_BODY` keeps its status, and with an object count is rejected. 8. Per purpose, OUTCOME's identity columns equal the ATTEMPT's; an unknown call id or a second OUTCOME throws and writes nothing.

**S4 (Vault; Testcontainers, the pinned image, a read-only policy)**
1. Reads a KV v2 entry; a write, or a read of another path, with that token gets 403. 2. Each failure-table row gives its reason; a sentinel echoed in Vault's error body never appears in the message, causes or logs. 3. A binding to a host not on the allow-list makes no vendor call. 4. `Secret` is clean in `toString`, format, exception, Jackson and Java serialisation. 5. Every Vault read is audited. 6. The platform context starts with Vault down. 7. ADR-0008's "JSON is read strictly" row for the Vault mapper, root cases and a repeated key in `data` included (empty, whitespace, `null`, `[]`, bare string, repeated key: `NOT_CONFIGURED`, audit `MALFORMED_BODY` with status), and boundary rule 6 with bad fixtures.

**S5 (tokens)**
1. 20 parallel callers cause one exchange. 2. A KV change is used at the next exchange without restart; if it changes secret and `apiOrigin`, an issued authorizer keeps the old pair and a new one has the new pair. 3. A 401 drops only the token that was used; the next call makes exactly one exchange. 4. With Vault down, a valid token works; an expired one fails. 5. The authorizer refuses a different origin and adds no header. 6. The token 4xx body never leaks; every exchange is audited. 7. Missing, zero, negative or huge `expires_in` is not cached. 8. Token endpoint 503 with `Retry-After: 60`, then 200 (fake clock): `authorizer` waits and succeeds for every waiting caller. 9. An issued authorizer does no I/O: with Vault and the token endpoint down it still sets its header. 10. A token response is parsed with S4's mapper; one that is not strict JSON, or a 200 that is empty, whitespace, `null`, `[]`, a bare string or repeats `expires_in`, gives `UNAVAILABLE`, no retry, nothing cached, audit `MALFORMED_BODY` with status.

**S5b (page reader)** 1. ADR-0008's "JSON is read strictly" row for the vendor-page mapper. 2. A body cut after its first object gives `MALFORMED_BODY` and no object; so does a 200 that is empty, whitespace only, `null`, `[]` or a bare string, or repeats `value`, `@odata.nextLink` or a key inside an object. 3. Control: valid UTF-8 JSON, with and without BOM, is read. 4. Each object comes out as its exact original byte range (byte compare), with odd whitespace, escapes, a BOM before the page, a 21-digit fraction and `1e400` left untouched. 5. The reader's `maxNumberLength` is 1,005: a page holding `0.` plus 1,000 digits with `e-1000` (1,005 Jackson characters) is read; one holding a number of 1,006 Jackson characters is `MALFORMED_BODY`.

**S6 (vendor client)**
1. Three pages arrive in order; a foreign-origin or repeated link and the page cap fail. 2. `Retry-After` in seconds, date, malformed and above-cap form behaves as specified (fake clock, no sleeping tests). 3. Each retryable status stops at 5 attempts; 400, 403, 404, `CREDENTIAL_ECHO`, `UNSUPPORTED_ENCODING` and `MALFORMED_BODY` are tried once; a second 401 fails. 4. N attempts give N ATTEMPT + N OUTCOME rows; a failed ATTEMPT write means zero vendor calls; a failed OUTCOME write discards the page. 5. A sentinel in the body, query or header is absent from audit rows, logs and exceptions. 6. Concurrent calls on one connection never overlap. 7. The authorizer is the only interceptor. 8. An echo gives one ATTEMPT and one OUTCOME with category and duration only; the page never reaches the caller. 9. The broker fails before page 2, once per reason: zero further vendor sends, no READ ATTEMPT, one broker call, reason kept. 10. The broker waits 60 s (fake clock): the vendor GET still has its full deadline. 11. A later authorizer with another origin gives `BINDING_REJECTED` and neither origin receives a request. 12. Each attempt, retries included, asks the broker exactly once. 13. Fake clock, a broker stub that renews at 60 s left: with 61 s left, a 429 with `Retry-After: 120` makes the next send use a new token; a caller waiting for the permit asks only once it holds it.

**S7 (store)** 1. Property (seeded generator): key order and whitespace never change the hash; any value change does; the hash recomputed from the stored `jsonb` matches. 2. Number edge cases (`1`, `1.0`, `1e0`, large integers); duplicate keys, `\u0000`, lone surrogates and the "JSON is read strictly" cases rejected. 3. Unchanged re-sync adds no `object_version` rows; snapshot N stays readable and identical after N+1. 4. A crash before publish leaves readers unchanged. 5. Types not fully paged are never deleted. 6. Connection A never reads B's objects.

**S7b (number caps; split from S7)** 1. Our own cap check (ADR-0009 rule 3) at the boundary, each number as an integer and as `0.` plus digits, with `e1000`, `e-1000`, `e1001` and `e-1001`: 1,000 counted digits with `e±1000` accepted; 1,001 digits or `e±1001` rejected, without expanding the number. 2. A 1,001-digit integer with `e100` (1,004 Jackson characters) is rejected by our check, not Jackson's limit; the `stage` reader is set to 1,005, the re-hash reader to 2,100. 3. The hash re-computed from the stored `jsonb` matches for `1e1000` and for the worst cases, 1,000 digits with `e1000` and `0.` plus 1,000 digits with `e-1000`, which `jsonb` may write out in full (UNVERIFIED).

**S8 (delta)** 1. Property: full, then random deltas, gives the same manifest hash as a fresh full of the final state. 2. Replaying a delta page is idempotent; delete-then-recreate works. 3. The cursor moves only with publish. 4. 410 falls back to full for that type only. 5. A second sync is refused; an expired run cannot publish after takeover. 6. `begin` with another origin than the cursors' returns no cursor of any type; its full publish leaves no old-origin object live and stores the new origin; if it fails, the old snapshot and cursors stay.

**S9 (end to end; C2 done-when)** 1. Full, change and delta against the mock vendor with paging, 429 and token expiry give two versions and correct `changes`; after an `apiOrigin` change the next sync is full and sends no old cursor. 2. With root logging at TRACE, plant unique sentinels (client secret, Vault token, access token, cursor, user e-mail) on success and **every** failure path. Scan logs, exceptions, HTTP responses and all `audit` rows (none found); the e-mail and cursor may exist only in `snapshots`; secrets and tokens in no table. A control test proves that the scanner finds a planted leak, including base64 and URL-encoded forms. 3. The only exposed HTTP endpoint is health, without details. 4. No DB transaction is open during a vendor call. 5. A token echoed on page 2 fails the sync: no new snapshot, no staged rows left, the previous snapshot still readable, the token nowhere. 6. ADR-0009 rule 3 through the whole path: a mock page holding `{"e":true,"e":false}` fails the sync (`MALFORMED_BODY`) and publishes nothing; a 21-digit fraction and `1e400` are hashed from the bytes as sent, a next sync that changes only the last fraction digit, or `1e400` to `1e401`, gives a new hash and a new version, and the stored `jsonb` equals the input as a JSON value (compared by value, not as text).

**S10 (local stack)** 1. A one-shot init creates the read-only policy and a scoped token from `.env`; the platform has no root token. 2. That token cannot write, list or read elsewhere. 3. The engine has no Vault address, token or route. 4. The init never prints a token and is safe to re-run. This updates `CLAUDE.md`'s "Vault dev token (given to the platform only)" wording (Architect).

## Order and parallelism with C1
- No C2 story consumes C1 output, so **all can overlap C1**. Best first: **S1, S2, S2b, S2c, S3, S7** (no dependencies between S2, S3 and S7), and S8 after S7. Suggested order: S1 → S2 → S2b → S2c → S2d → S3 → S4 → S7 → S7b → S5 → S5b → S6 → S8 → S9; S10 (Platform) beside S5. Do S2 to S5 serially because each defines the next security boundary.
- Limits: 2 dev stories in flight across C1 + C2, and **one** Java dev. While C1 has a Java codegen story running, C2 Java work waits; C1 contract and Python stories overlap freely.
- Conflict points: `platform/build.gradle.kts` (C1 codegen; C2 should not need it), `application.yml`, `ArchitectureRulesTest`, and ADR numbers (fixed: C1 has 0006 and 0007, C2 has 0008 and 0009; 0005 is the UI stack).

## Dependencies and ADR-0004
- **New runtime dependencies: none expected.** `RestClient` (spring-web), `JdbcClient` (Boot JDBC starter) and Jackson 3 should already be on the platform classpath; the platform classpath itself is **UNVERIFIED** and S2 and S7 record what resolves. If Jackson is only transitive, the Boot-managed starter is declared and recorded. **Test:** Testcontainers `GenericContainer` with the already pinned Vault image digest; mock vendor on the JDK `HttpServer`. No new library.
- **ADR-0004 lines to add in S1:** "not used in C2": spring-vault (4.0.0 worked in the spike), Spring Cloud Vault, Resilience4j, Spring Data JDBC, jqwik (JUnit 6 compatibility still UNVERIFIED). Adopting any later is a lit change.

## Risks
| Risk | Response |
|---|---|
| Whole-exchange timeout is hard on JDK `HttpClient` (the read timeout may not bound the body; UNVERIFIED) | S2 test 4 first; fallback is a deadline that cancels the exchange. Stop and report if it needs a new client |
| Spring or JDK TRACE logs print headers (UNVERIFIED) | The S9 scan decides; cap those loggers in code if found |
| On-prem PingFederate (C7) has private addresses | Per-host exception in C7 with its own lit review; not built now |
| Publishing 100k+ objects is slow | Measure in S9 (synthetic 100k); optimise only on evidence |
| `client_secret` is weaker than certificates | Dev and mock only; C3 plan decides on certificates for Entra |
| Delivery plan puts IR normalisation in both C3 (Java) and the engine | Not C2's to fix; D6 |

## PO decisions
| # | Decision | Answer (PO, 2026-11-25) |
|---|---|---|
| D1 | Vault client | **Decided:** plain `RestClient`, no spring-vault (spike agrees) |
| D2 | Retries without Resilience4j and data access without Spring Data JDBC (delivery plan names both) | **Decided:** yes, use neither; revisit on a measured need |
| D3 | Data ownership | **Decided:** one Postgres schema per module |
| D4 | Extra `egress` module | **Decided:** yes, add it |
| D5 | Scoped Vault token locally (S10) | **Decided:** yes, replace the root token the platform holds today |
| D6 | Snapshots store vendor-native JSON; where normalisation to IR lives | **Decided:** store native now; the C3 plan decides the place |
| D7 | Retention of snapshots and audit | **Decided for synthetic data only:** keep everything. **Open condition:** the PO must set retention before C3 reads a real tenant |
| D8 | Property tests | **Decided:** seeded generators in JUnit now; jqwik only once verified on JUnit 6 |
| D9 | C2-S1 questions: `VendorAuthorizer`; audit rows without sync run id; token echo; number caps | **Decided:** yes; yes; echo risk **not accepted**, `egress` refuses it, JSON-escaped copies too ("add it"); yes |
| D10 | Token copies in base64, URL or hex form inside vendor fields (ADR-0008 limits; Greptile 4699108668): (a) before C3 reads a real tenant, accept storing them or require a scan for encoded forms; (b) before C4, a guard on what reaches the engine, or explicit acceptance | **Decided (PO, 2026-11-26):** (a) `egress` also scans for base64, hex and percent-encoded copies (ADR-0008 rule 9), story S2c, before C3 reads a real tenant; (b) nothing the platform sends to the engine may hold a vendor secret, verbatim, escaped or encoded (ADR-0008 rule 12), owned by a C4 story; it does not grow C2 |
