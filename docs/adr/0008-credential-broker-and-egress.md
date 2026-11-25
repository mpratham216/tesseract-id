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

1. **`credentials` returns `VendorAuthorizer`**, an interface extending Spring's `ClientHttpRequestInterceptor` plus `URI origin()`. `apiOrigin` is the only binding field that leaves (it is not a secret). It is held with the cached token, so the failure table still holds when Vault is down.
2. **`egress` exposes its own small types, never Spring or JDK client types:** `vendor(origin, authorizer).get(uri)`, `tokenEndpoint(uri).post(form)`, `vault().get(path, token)`. `EgressResponse` is a final class with a redacted `toString`: status, capped body, `Retry-After`, the sanitised vendor request id and nothing else (no request, no other header). `RestClient` is built inside `egress` from the static builder, without Boot's builder or an observation registry.
3. **The authorizer is the only interceptor.** `VendorClient` audits in plain code around `get`, so nothing runs after the authorizer, and the guards in the request factory still see the final request.
4. **Origin check twice:** the authorizer adds `Authorization` only for its bound origin; `egress` independently rejects any other origin or host not on the allow-list, for every request and next link.
5. **401:** the authorizer only drops the token it used; `wormhole` makes the one retry, so it is audited as its own attempt.
6. **Audit:** `VAULT_READ` and `TOKEN` rows carry the connection id and no sync run id (one exchange can serve several callers).
7. **Vault settings:** only `credentials` reads the Vault token; only `egress` reads the Vault address. `vault()` is exempt from the https and public-address rules (local `http://vault:8200`) and sends only to that address.
8. **Errors:** `egress` throws only its own exception (category, status), with no message, URI, body or cause from the HTTP client.

### What each module may touch
| Module | May hold, in memory only | May never hold | May never log, store or return |
|---|---|---|---|
| `credentials` | Vault token, Vault payload, client secret, token response, access token (cached until expiry minus 60 s) | n/a | Any of them. Returns only `VendorAuthorizer` and reason enums |
| `egress` | Vault token, token-request form, token or Vault response bytes, `Authorization` header: for one exchange; no field, cache or queue keeps them | Credential cache, client secret as a named value | Header, body, query string, full URI. Returns Vault and token bodies only to `credentials` |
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
| `egress` keeps nothing between exchanges | ArchUnit: final fields, no field of type `byte[]`, `char[]`, `String` or collection except configuration | S2 |
| Vault token setting only in `credentials`, address only in `egress` | Source scan (splits plan rule 4) | S2, S4 |
| `Secret`, `VendorAuthorizer`, `EgressResponse` print nothing | `toString`, format, Jackson, exception | S2, S4, S5 |
| Header goes only to the bound origin, on every page and after a 302 | Stub servers record received headers | S2, S5, S6 |
| No value in logs at TRACE, exceptions, HTTP responses or any table (encoded forms too) | Sentinel sweep with a control leak | S9 |

## Consequences
- **Positive:** one sentence of truth about where a token may be; a connector or `wormhole` bug cannot read a header by accident; one module to review for HTTP.
- **Negative / costs:** a small response type to own; large bodies (32 MB cap) are buffered; no HTTP metrics until added deliberately (lit).
- **Accepted residual risk:** heap dumps and short-lived `String` copies; reflection or a malicious dependency; a vendor that echoes the token it received, in a body (stored in `snapshots`) or in a request id; the DNS check-then-connect gap (C16); whoever controls the Vault address setting receives the Vault token.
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
- The table above. ArchUnit checks bytecode dependencies, not data flow: the sentinel sweep (S9) is the only runtime proof, and reflection is out of reach of both.
- JDK 25 `HttpRequest` timeout stops at the response headers; covering the body is fixed only in JDK 26: **VERIFIED**, https://bugs.openjdk.org/browse/JDK-8208693 (search excerpt of the issue). So `egress` needs its own whole-exchange deadline; whether Spring's factory timeout covers the body is **UNVERIFIED** (S2 test 4 decides).
- JDK 25 client never follows redirects by default, and uses the system proxy selector unless `NO_PROXY` is set: **VERIFIED**, https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/java/net/http/HttpClient.Builder.html. `egress` sets both explicitly.
- `allowedDependencies`, where an empty array allows none: **VERIFIED** for Modulith 2.1.1, https://docs.spring.io/spring-modulith/docs/current/api/org/springframework/modulith/ApplicationModule.html; on 2.2.0 **UNVERIFIED** until S2 builds.
- KV v2 policies target the `data/` path segment: **VERIFIED**, https://developer.hashicorp.com/vault/docs/secrets/kv/kv-v2/setup; on the pinned Vault image, S4 test 1 proves it.
- **UNVERIFIED:** what Spring and the JDK log at TRACE; interceptor behaviour on Framework 7; the resolved Spring/Jackson classpath (S2, S7 record it); all spike results (reported, not re-run).

## Revisit when
A vendor needs a read-style POST, certificate client auth (C3/C7) does not fit an interceptor, the broker moves out of process, or the sentinel sweep finds a leak that code cannot cap.
