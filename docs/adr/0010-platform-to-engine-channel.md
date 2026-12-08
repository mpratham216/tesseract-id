# ADR-0010: Platform-to-engine channel

- **Status:** Accepted (PO, 2026-12-06)
- **Date:** 2026-12-02
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** VS-A1 · [VS-A1 plan](../plans/VS-A1-echo-end-to-end.md)
- **Lit:** yes (security boundary and module boundary)

## Context
VS-A1 is the first call from the platform to the engine. [ADR-0008](0008-credential-broker-and-egress.md) makes `egress` the only outbound HTTP path for **vendor** traffic: it carries a credential for one exchange, allow-lists vendor origins and refuses private addresses, so it cannot and must not reach `http://engine:8000`. Routing engine traffic through `egress` would either weaken its address rule or mix the credential path with a path that must never carry one. The engine must never receive a vendor credential, the Vault address or any token (`CLAUDE.md`, security boundary).

## Decision
We will give the platform **one small internal channel to the engine, owned by a new Spring Modulith module `verification`, separate from `egress`**.

1. **Port and adapter.** `verification` declares a port `EngineClient` (one method per engine operation; A1: send snapshot bytes, get echo) and one adapter `HttpEngineClient` built on Spring's `RestClient`. Tests replace the adapter with a stub bean (port seam) and test the adapter itself with Spring's `MockRestServiceServer` (spring-test, no new dependency).
2. **One URL.** The adapter calls exactly one base URL from `tesseract.engine.url` (env `TESSERACT_ENGINE_URL`; compose `http://engine:8000`). No other class can call the engine, because no other class outside `egress` may hold an HTTP client (point 8); `verification` has `allowedDependencies = {"ir"}` and must not depend on `egress`, `credentials` or `wormhole` (ArchUnit).
3. **Nothing secret crosses.** The adapter builds a fresh request: the IR bytes, `Content-Type: application/json`, `Accept: application/json`. No inbound header (cookie, authorization, forwarded headers) is copied; no credential, Vault address or token is ever added. A test asserts the outbound header set on the adapter built from **Boot's auto-configured `RestClient.Builder`** (so customizers such as observation/tracing are included), not a plain `RestClient.builder()`. Boot 4 ships that auto-configuration in its own module, which the platform does not have yet (QA, TES-65), so the dev adds `spring-boot-starter-restclient` at the Boot-managed version (PO, 2026-12-06; ADR-0004).
4. **Bytes, unchanged.** The platform forwards the bytes it accepted (after its size cap and `IrJson` check), not a re-serialised document, so the engine reads what the caller sent (and A2's `contentHash` will cover it).
5. **Bounded.** Connect and read timeouts and a response size cap: **1 MiB** (one constant), set in VS-A2b, so a RISK verdict can list its approximations ([VS-A2 plan](../plans/VS-A2-verdict-end-to-end.md) Q6, PO 2026-12-08; was 64 KiB in A1). In A1 the echo bytes pass through after that cap and a `Content-Type` check; from A2 (TES-66) the response is read with `IrJson` into hand-written records ([ADR-0006](0006-contract-codegen.md)). A bad reply's status is fixed in A2 (502); error bodies and the engine-down and timeout mapping are VS-A3.
6. **The engine trusts nothing.** It re-reads every body with `strict_loads` and the generated model, whatever the platform checked.
7. **No caller authentication in the local stack.** The engine is reachable only on the compose `engine` network and on host `127.0.0.1:8000`. Before any shared environment (C16 non-prod), this ADR is revisited (mTLS or a workload token that is not a vendor credential).
8. **Amends ADR-0008** (its rule "HTTP and socket client types only in `egress`"; C2 plan module-boundary rule 3; ArchUnit `CLIENT_TYPES` in `ModuleRules`). PO, 2026-12-02: a carve-out for **one class only**, `com.tesseractid.platform.verification.HttpEngineClient`. It takes a `RestClient.Builder` by constructor (Boot's auto-configured builder in production) and adds only the base URL. Every other class outside `egress`, including any other class in `verification`, stays forbidden; bad fixtures prove both cases.

## Consequences
- **Positive:** `egress` keeps its address and credential rules untouched; the engine call is one class behind one interface, easy to stub and to audit; the no-secret rule is a test, not a convention.
- **Negative / costs:** a second outbound HTTP client in the platform to own; no authentication between planes until C16.
- **Follow-ups:** VS-A2 adds the verdict to the same port; VS-A3 maps engine failures; VS-A1 updates `CLIENT_TYPES` with the point 8 carve-out and its bad fixtures; revisit point 7 before C16.

## Alternatives considered
| Option | Why not (or why later) |
|---|---|
| Call the engine through `egress` | `egress` refuses private addresses and exists to carry vendor credentials; mixing the two paths weakens both rules |
| Generated Java client from `engine.yaml` | New dependency and generated code for one operation; ADR-0006 keeps Java hand-written |
| Message queue between planes | Infrastructure we do not need for a synchronous echo |
| Browser calls the engine directly | Breaks ADR-0005: the browser calls only the platform |

## Verification
- Platform tests: outbound request has only the allowed headers and the exact inbound bytes; ArchUnit/Modulith: `verification` depends only on `ir`; stub-port controller tests.
- Stack e2e (CI `stack` job): browser -> platform -> engine returns the golden echo.
- **QA, TES-65 (2026-12-06):** `MockRestServiceServer.bindTo(RestClient.Builder)` works on Spring Framework 7 (VERIFIED against throwaway stubs). Test 9 binds it to a plain test builder bean instead of the Boot slice, which is not on the classpath; the headers Boot's customizers add stay UNVERIFIED until the starter is in.
- **UNVERIFIED:** the Boot 4.2 test slice that binds `MockRestServiceServer` to the injected builder (recalled as `@RestClientTest`, moved to its own Boot test module in Boot 4); `RestClient` timeout configuration on Boot 4.2 (`JdkClientHttpRequestFactory`).

## Revisit when
The engine is reachable from anything but the platform (C16 non-prod), a second platform module needs the engine, or traffic volume calls for async.
