# ADR-0008: Credential broker and guarded egress

- **Status:** Proposed (becomes Accepted when the Product Owner approves C2-S1)
- **Date:** 2026-11-25
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [C2-S1] TES-36 · [C2 plan](../plans/C2-wormhole-core.md) (approved 2026-11-25; decisions D1, D2, D4, D5)
- **Lit:** yes (security boundary)

## Context
The platform must call vendors with credentials that only `credentials` may read. A bearer token must still travel in an HTTP request header, so "no other module receives a vendor value" is not literally achievable. This ADR states exactly where a value may exist. The C0 ArchUnit rule guards only `org.springframework.vault..`; with plain `RestClient` (D1) it guards nothing.

An interceptor alone is a weak wall: whoever holds it can call `intercept` with a capturing execution, and whoever holds a `RestClient` may be able to read the request's headers in an `exchange` callback (UNVERIFIED) or add interceptors with `mutate()`. The approved plan's `authorizer(...) -> ClientHttpRequestInterceptor` also gives `wormhole` no way to learn the bound origin, which is in Vault.

## Decision
We will keep every credential value inside `credentials`, let it pass in memory through `egress` as a request header or token-request body, and give `wormhole` only an opaque authorizer it hands to `egress`.

1. **`credentials` returns `VendorAuthorizer`**, an interface extending Spring's `ClientHttpRequestInterceptor` plus `URI origin()`. `apiOrigin` is the only binding field that leaves (it is not a secret). It is cached with the token, so the failure table still holds when Vault is down.
   - **Token first:** `wormhole` calls `authorizer(id)` before **every** attempt, outside `egress`: after any wait (backoff, `Retry-After`, permit), holding the permit, immediately before the READ ATTEMPT. Any Vault read and token exchange, with its retries, happens there, before the READ ATTEMPT row and the vendor deadline. `intercept` does no I/O: it sets the header and may drop a token. So `CredentialUnavailableException` reaches `wormhole` directly, reason unchanged; `wormhole` never retries it and the sync aborts.
   - **One token, one origin:** an authorizer is immutable and holds a token and an `apiOrigin` from the same Vault read. `SyncService` asks the broker once before any cursor is read and pins that origin: `VendorClient` (one per sync) and `SnapshotWriter.begin` get it. A later authorizer with another origin fails `BINDING_REJECTED`: nothing is sent. The next sync uses the new binding, as a full sync of all types (ADR-0009 rule 5).
2. **`egress` exposes its own small types, never Spring or JDK client types:** `vendor(origin, authorizer).get(uri)`, `tokenEndpoint(uri).post(form)`, `vault().get(path, token)`. `EgressResponse` is a final class with a redacted `toString`: status, capped body (bytes only; empty unless 2xx, rule 10), `Retry-After`, the sanitised vendor request id and nothing else (no request, no other header). `RestClient` is built inside `egress` from the static builder, without Boot's builder or an observation registry.
3. **The authorizer is the only interceptor.** `VendorClient` audits in plain code around `get`, so nothing runs after the authorizer, and the guards in the request factory still see the final request.
4. **Origin check twice:** the authorizer adds `Authorization` only for its bound origin; `egress` independently rejects any other origin or host not on the allow-list, for every request and next link.
5. **401:** the authorizer only drops the token it used; `wormhole` makes the one retry with a new authorizer, so it is audited as its own attempt.
6. **Audit:** `VAULT_READ` and `TOKEN` rows carry the connection id and no sync run id (one exchange can serve several callers). `vendor` is empty for both (the binding has none); `host` is empty for `VAULT_READ` (only `egress` knows it) and the `tokenUrl` host for `TOKEN`.
7. **Vault settings:** only `credentials` reads the Vault token; only `egress` reads the Vault address. `vault()` is exempt from the https and public-address rules (local `http://vault:8200`) and sends only to that address.
8. **Errors:** `egress` throws only its own exception (category, status), with no message, URI, body or cause from the HTTP client. A refusal by the authorizer is `BINDING_REJECTED`, never an I/O error, so it is never retried.
9. **Echo guard** (PO, 2026-11-25): `egress` refuses any response that contains the token it just sent, verbatim or, in the body, JSON-escaped.
   - **Where the token comes from:** nobody passes it in. The authorizer sets the header; the request factory, below it, reads the final request. `vendor()` requires exactly one `Authorization: Bearer <token68>` (RFC 6750 characters, not empty), else it does not send. `vault()` uses its `X-Vault-Token` the same way (exactly one, token68, else not sent), so with a Vault token that is not token68 (e.g. a custom dev token `my!root`) every Vault read fails closed.
   - **What is compared:** the token value without `Bearer `, as exact, case-sensitive bytes, against the whole buffered body after content decoding and before any parsing, and against the raw values of the headers that survive (vendor request id, `Retry-After`) before they are sanitised.
   - **JSON-escaped copies** (PO, 2026-11-25: "add it"): if the raw body passes and holds a backslash, `egress` undoes escapes in a copy and searches the copy the same way, for `vendor()` and `vault()`. No parser, no notion of keys, values or valid JSON: one left-to-right pass over all the bytes.
     - `\"`, `\\`, `\/`, `\b`, `\f`, `\n`, `\r`, `\t` and `\uXXXX` (hex in any case) up to U+007F become one byte. Any other backslash, including a malformed or cut-off `\u`, is copied as is and the pass goes on at the very next byte, so it never swallows a later escape or reads past the end. Output never exceeds input.
     - Escapes above U+007F, surrogate halves and pairs included, are therefore copied, not decoded. That loses nothing: both tokens are token68, so ASCII.
     - One level only, as a parser would: `\\u0041` gives the escape itself as text (one backslash, then `u0041`), not `A`.
     - The copy is a local variable of the exchange, never returned. `EgressResponse` carries the original bytes.
   - **When:** every status, including 3xx, 401, 429 and 5xx, before the authorizer, the retry logic or any parser sees the response.
   - **Content coding:** Spring's decompression is switched off, `egress` asks for `identity`, and a response with any other `Content-Encoding` is refused (`UNSUPPORTED_ENCODING`, no retry). So the scanned bytes are the bytes parsed. A parser can still turn them into other values by undoing escapes (the escape pass), by another character encoding (rule 10) or by leniency (rule 11).
   - **Precedence:** only a complete response is scanned. A refused `Content-Encoding`, the size cap, the deadline or a cut connection comes first and gives its own category **alone**: no status, no header, body dropped unscanned. So nothing leaks, and the usual retry rule applies (I/O errors are retried, to the same origin that already had the token). "Never retried" is about a detected echo.
   - **State:** the token is a local variable of one exchange, in the request `egress` already holds. No field, cache or digest of it, so "keeps nothing between exchanges" stands.
   - **On refusal:** `CREDENTIAL_ECHO` alone, without status. The body and headers are dropped. The audit OUTCOME has the category and duration; status, bytes, object count and vendor request id are empty. It is never retried. The sync aborts, its staged pages are dropped and nothing is published. A Vault echo fails the exchange with the same reason.
   - **`tokenEndpoint()`** sends a client secret, not a token, so the guard does not apply. Its body goes only to `credentials`, and its `EgressResponse` never carries a vendor request id, so an echo cannot reach `audit`.
10. **Strict UTF-8 body** (recommended; PO approval pending):
    - **Check:** a 2xx body of `vendor()` or `vault()` must be strict UTF-8 with no raw `0x00` byte. Overlong forms, encoded surrogates, values above U+10FFFF and cut sequences are refused. It runs in `egress` on the same buffer that is scanned and returned, and looks only at bytes: a `charset` in `Content-Type` is ignored. A leading UTF-8 BOM is valid, stays in the returned bytes, and is scanned like the rest. An empty body passes.
    - **Order:** after both echo scans, so an echo wins. Either refusal gives its category alone, so the order leaks nothing.
    - **On refusal:** `UNSUPPORTED_ENCODING`, with the same consequences as rule 9's refusal: no status, body and headers dropped, four audit columns empty, never retried, the sync (or Vault exchange) fails.
    - **Other statuses:** the body is echo-scanned (rule 9; not for `tokenEndpoint()`), then dropped inside `egress`; `EgressResponse` has an empty body. It is not checked for UTF-8, so a Latin-1 error page keeps its status and `Retry-After`, and the 429, 502, 503 and 504 retries work. Audited bytes count the returned body, so 0.
11. **Strict JSON, from bytes** (recommended; PO approval pending): `credentials` (Vault and token responses), `wormhole` (vendor pages) and `snapshots` (canonical form) parse with Jackson 3 from bytes, never from a `String`, `char[]` or `Reader`. Each builds its own `JsonMapper`, so no Boot property can loosen it, and enables no `JsonReadFeature`; trailing text is refused. `wormhole` parses the whole page before any of it is used. A page that does not parse is `MALFORMED_BODY`: a "response" category for audit (the body was scanned, so the status stays), never retried, the sync aborts, nothing of it is staged.

### What each module may touch
| Module | May hold, in memory only | May never hold | May never log, store or return |
|---|---|---|---|
| `credentials` | Vault token, Vault payload, client secret, token response, access token (cached until expiry minus 60 s) | n/a | Any of them. Returns only `VendorAuthorizer` and reason enums |
| `egress` | Vault token, token-request form, token or Vault response bytes, `Authorization` header: for one exchange; no field, cache or queue keeps them | Credential cache, client secret as a named value | Header, body, query string, full URI; anything of a response refused by the echo guard. Returns Vault and token bodies only to `credentials` |
| `wormhole` | `VendorAuthorizer` (opaque), vendor response bodies | Any header or credential value; Spring/JDK client types | Vendor bodies in logs, audit or exceptions; may store them only through `snapshots` |
| `audit` | The plan's approved columns | Credential values, headers, bodies, URIs | Anything outside those columns |
| `snapshots` | Vendor bodies, cursors | Credential values | Bodies, cursors or ids in logs, exceptions or `toString` |
| connectors, engine, scripts | Vendor bodies through the owning API (engine: from C4) | Authorizer, any credential, Vault address or token | n/a |

`ConnectionId` (a UUID type) lives in `credentials`. `audit` and `snapshots` take `java.util.UUID`, so they need no dependency on `credentials`.

### Tests that prove it (QA, failing first; each rule has a bad fixture)
| Claim | Test | Story |
|---|---|---|
| Only `wormhole` depends on `credentials`; only `wormhole` and `credentials` on `egress` | Modulith `allowedDependencies`; ArchUnit `onlyHaveDependentClassesThat` | S2, S4 |
| Only `credentials` calls `tokenEndpoint` and `vault` | ArchUnit | S2 |
| HTTP and socket client types only in `egress` | ArchUnit; exception: `credentials` implements `ClientHttpRequestInterceptor` and may name that SPI's types | S2, S4 |
| Nobody outside `egress` calls `intercept` or implements `ClientHttpRequestExecution`; nobody outside `credentials` implements `VendorAuthorizer` | ArchUnit (production code; test stubs are exempt) | S2, S4 |
| `egress` public API exposes no Spring or JDK client type except the authorizer parameter | ArchUnit on signatures | S2 |
| `egress` keeps nothing between exchanges | ArchUnit field allow-list. Exempt: the per-exchange types, each named in the test, and the configuration record. Every other field, static or not, is final and is a compile-time constant, primitive, enum, `URI`, `Duration`, `Logger`, `HttpClient`, `RestClient`, `JdkClientHttpRequestFactory`, `ClientHttpRequestInterceptor`, the configuration record, or another checked `egress` type (never a per-exchange one). Bad fixtures: `AtomicReference<String>`, `ThreadLocal`, `Map`, `ByteBuffer`, a per-exchange type | S2, S2b |
| A response that echoes the sent token is refused | Stub echoes it in the body (start, middle, end, across network chunks), each surviving header, and on 200, 302, 401, 404, 429, 503, for `vendor` and `vault`. Only the enum comes out; one request received. Controls: the word `Bearer`, or another token, passes | S2b |
| A JSON-escaped echo is refused | For `vendor` and `vault`: token escaped fully, partly, in one character; `/` as `\/`; upper, lower and mixed-case hex; as a value and as an object key; on 200, 401 and 503; in invalid JSON (truncated, plain text, after an unknown escape `\x`, after a malformed `\u00`); split across network chunks; after a surrogate pair. Raw scan first: token `nABC` directly after a backslash in plain text (`\nABC`), which only the raw scan finds. Only the enum comes out; one request received. Controls (on 200) pass with the original bytes unchanged: the same text with another token, every escape form without the token, the token with its `A` written `Ł` (not cast to a byte), a lone surrogate, a body ending in `\` or `\u00`, and the double-escaped token (documents the limit) | S2b |
| A body in another encoding is refused | For `vendor` and `vault` on 200, one case each, with the token in JSON: UTF-16LE, UTF-16BE, UTF-32LE, UTF-32BE (each with and without BOM); one token character as an overlong 2-byte (`C1 85`), 3-byte (`E0 81 85`) and 4-byte form. Without the token: raw NUL, encoded surrogate, above U+10FFFF, cut sequence at the end. `UNSUPPORTED_ENCODING` alone; one request received. An invalid byte plus the verbatim token: `CREDENTIAL_ECHO`. Latin-1 HTML on 302, 404, 429, 503: status and `Retry-After` kept, body empty; the same with the token: `CREDENTIAL_ECHO`. Controls pass unchanged: UTF-8 BOM, 2- to 4-byte characters, `\u0000` as an escape, empty body, `Content-Type` with another `charset` | S2b |
| JSON is read strictly, from bytes | Each module's real mapper rejects `\A`, `\u00` followed by U+0134 U+0131 (bytes `C4 B4 C4 B1`, valid UTF-8, so `egress` passes it), comments, single quotes, `NaN` and trailing text. A vendor page like that: one attempt, `MALFORMED_BODY`, the page never reaches the caller (S6). ArchUnit: no production class calls a `tools.jackson..` read or `createParser` method with a `String`, `char[]` or `Reader`, names `JsonReadFeature`, or uses `com.fasterxml.jackson.core..` or `databind..` (bad fixture each; S4) | S4, S5b, S6, S7 |
| The guard cannot be blinded | gzip, deflate, mixed-case, stacked or unknown `Content-Encoding` is refused; a missing, second, empty or non-Bearer `Authorization`, or such an `X-Vault-Token` (missing, second, empty, not token68), is not sent; a token-endpoint request id is never returned; a trailer that is named like the request id, or holds the token, never comes out | S2b |
| An unscanned response gives its category alone | Token in body and request id, then: cut connection, cap + 1, slow drip past the deadline. No status, header or body comes out | S2b |
| A credential failure keeps its reason | Broker fails before page 2: zero further vendor sends, no READ ATTEMPT, one broker call, reason unchanged (S6). An issued authorizer does no I/O with Vault and token endpoint down (S5) | S5, S6 |
| A wait never ages the token | Fake clock: token with 61 s left, 429 with `Retry-After: 120`: the next send uses a new token | S6 |
| Token and origin never separate | KV entry gets a new secret and `apiOrigin`: an old authorizer keeps the old pair, a new one has the new pair (S5). Mid-sync: `BINDING_REJECTED`, neither origin receives a request (S6) | S5, S6 |
| An echo fails the sync closed | Vault echo: reason enum only (S4). Vendor echo: one attempt, sparse OUTCOME row, page never reaches the caller (S6). Echo on page 2: nothing published, sentinel in no log, exception or table (S9) | S4, S6, S9 |
| Vault token setting only in `credentials`, address only in `egress` | Source scan (splits plan rule 4) | S2, S4 |
| `Secret`, `VendorAuthorizer`, `EgressResponse` print nothing | `toString`, format, Jackson, exception | S2, S4, S5 |
| Header goes only to the bound origin, on every page and after a 302 | Stub servers record received headers | S2, S5, S6 |
| No value in logs at TRACE, exceptions, HTTP responses or any table (encoded forms too) | Sentinel sweep with a control leak | S9 |

## Consequences
- **Positive:** one sentence of truth about where a token may be; a connector or `wormhole` bug cannot read a header by accident; one module to review for HTTP.
- **Negative / costs:** a small response type to own; large bodies (32 MB cap) are buffered; no HTTP metrics until added deliberately (lit).
- **Accepted residual risk:** heap dumps and short-lived `String` copies; reflection or a malicious dependency; the DNS check-then-connect gap (C16); whoever controls the Vault address setting receives the Vault token.
- **Limit of the echo guard (it finds verbatim and once-JSON-escaped copies only):** it cannot see a token that is encoded inside a JSON string (base64, URL, hex), JSON-escaped twice or more (e.g. `\\/` in JSON text inside a JSON string), hashed, encrypted, split over fields or pages, shortened, changed in case, or (all digits) written as another form of the same number; nor a different token (an earlier one, another connection's, the client secret). Such a copy could be stored in `snapshots`, and a reader that decodes it again, or joins its parts, can restore the token. With rules 10 and 11, the platform's own single parse cannot produce a string (key or value) that contains the token. In a body that is not JSON the escape pass may misread a backslash directly before a copy that is itself escaped (`\\u0041`); a strict reader (rule 11) rejects such a 2xx body, and any other status has its body dropped, so it is never stored. ArchUnit does not see a parser other than Jackson, or a `JsonMapper` loosened by other means than `JsonReadFeature`; the mapper tests do, for the listed cases. A very short token may match by chance: the sync then fails, which is safe.
- **Cost of the echo guard:** a vendor whose 2xx bodies are not UTF-8, or not strict JSON, cannot be read (C3 checks). A vendor that ignores `identity` and compresses cannot be read until decoding is added inside `egress` before the scan (lit; C3 checks real vendors). A body with a backslash needs a second buffer, at most 32 MB, for one exchange.
- **Follow-ups:** S2 to S6 and S9 as above; S10 replaces the root token; AppRole or workload identity and Vault TLS in C16.

## Alternatives considered
| Option | Why not (or why later) |
|---|---|
| Plain interceptor plus `RestClient` handed to `wormhole` | Readable headers, `mutate()`; and plan rule 3 forbids builders outside `egress`, so it could not be attached |
| `credentials` makes the vendor calls itself | Puts vendor traffic and untrusted parsing in the most sensitive module |
| spring-vault or Spring Cloud Vault | D1: one GET does not need it; its HTTP client would bypass `egress` |
| Resilience4j | D2: a loop and a semaphore are enough; revisit on a measured need |
| Separate broker process | Stronger (also against reflection); ADR-0002 trigger 1, candidate for C16 |

## Verification
- The table above. ArchUnit checks bytecode dependencies and field types, not data flow or lambda captures: the sentinel sweep (S9) is the only runtime proof, and reflection is out of reach of both.
- JDK 25 `HttpRequest` timeout stops at the response headers; covering the body is fixed only in JDK 26: **VERIFIED**, https://bugs.openjdk.org/browse/JDK-8208693 (search excerpt of the issue). So `egress` needs its own whole-exchange deadline; whether Spring's factory timeout covers the body is **UNVERIFIED** (S2 test 4 decides).
- JDK 25 client never follows redirects by default, and uses the system proxy selector unless `NO_PROXY` is set: **VERIFIED**, https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/java/net/http/HttpClient.Builder.html. `egress` sets both explicitly.
- Spring Framework 7 `JdkClientHttpRequestFactory` can decompress gzip and deflate (`enableCompression`, since 7.0): **VERIFIED** (search excerpt of the Javadoc), https://docs.spring.io/spring-framework/docs/current/javadoc-api/org/springframework/http/client/JdkClientHttpRequestFactory.html. That it is on by default is **UNVERIFIED**; `egress` sets it off explicitly.
- `allowedDependencies`, where an empty array allows none: **VERIFIED** for Modulith 2.1.1, https://docs.spring.io/spring-modulith/docs/current/api/org/springframework/modulith/ApplicationModule.html; on 2.2.0 **UNVERIFIED** until S2 builds.
- KV v2 policies target the `data/` path segment: **VERIFIED**, https://developer.hashicorp.com/vault/docs/secrets/kv/kv-v2/setup; on the pinned Vault image, S4 test 1 proves it.
- Jackson 3 from bytes auto-detects UTF-16/32, accepts overlong UTF-8 in values, and by default rejects `\A` and trailing text: reported by the code-reviewer (Jackson 3.1.8, run outside the project), not re-run; **UNVERIFIED** against official Jackson 3 docs and on the platform classpath (the S4 and S5b tests decide).
- **UNVERIFIED:** what Spring and the JDK log at TRACE; interceptor behaviour on Framework 7; the resolved Spring/Jackson classpath (S2, S7 record it); all spike results (reported, not re-run).

## Revisit when
A vendor needs a read-style POST, compressed responses or a non-Bearer scheme, certificate client auth (C3/C7) does not fit an interceptor, the broker moves out of process, or the sentinel sweep finds a leak that code cannot cap.
