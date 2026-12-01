# ADR-0001: Java control plane, Python reasoning plane

- **Status:** Proposed (becomes Accepted when the Product Owner approves C0-S1)
- **Date:** 2026-11-22
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [C0-S1] https://github.com/mpratham216/tesseract-id/issues/1 · [C0 plan](../plans/C0-foundations.md) · [delivery plan section 2](../01-delivery-plan.md)
- **Lit:** yes (security boundary)

## Context
Tesseract reads live identity tenants (Entra, PingOne, Saviynt, Intune, CyberArk) with vendor credentials, and reasons over what it reads (CA evaluation, replay, Z3 proofs, AI-drafted invariants, code-mode scripts written by agents). Those two jobs have opposite risk profiles:
- The credential-holding side must be boring, auditable, least-privilege and long-lived.
- The reasoning side changes fast, runs solver and analytics libraries that are strongest in Python, and executes semi-trusted code (code-mode scripts, AI output).

If both live in one process, any bug or prompt-injected script on the reasoning side sits next to vendor secrets. The code-mode rule "keys never enter the sandbox" would then depend on discipline instead of architecture.

## Decision
We will build two planes with a hard trust boundary between them:

1. **Control plane: `platform/` (Java 25, Spring Boot 4, Spring Modulith).** The **only** component that holds vendor credentials. Vendor credentials live only in Vault and are read only by the `credentials` module (plain `RestClient` through `egress`, no Spring Cloud Vault; amended 2026-11-25, C2 D1, [ADR-0008](0008-credential-broker-and-egress.md)); they never appear in `.env`, compose env files or config. It hosts the Wormhole connectors (read-only by default, paging, throttling, retries, audit of every vendor call), snapshots, intake, decisions, evidence and the public API.
2. **Reasoning plane: `engine/` (Python 3.13, FastAPI, Pydantic v2).** IR normalisation, vendor-semantics evaluators, replay, Z3, verdicts, the code-mode runner and AI edges. It **never** holds vendor credentials and has no vendor SDKs. It reaches vendor data only through **bindings**: typed Python functions that call the Wormhole broker in `platform/`. Code-mode scripts run in a sandbox with no network and can only call those bindings.
3. **Contracts are the seam.**
   - The Identity IR is defined once in **JSON Schema** (`contracts/ir/`). Java records and Pydantic v2 models are **generated** from it (dark loop); the schema itself is lit.
     *Amended by [ADR-0006](0006-contract-codegen.md) (D1, 2026-11): only the Pydantic models are generated; Java IR records are hand-written sealed records + Jackson, guarded by a structural contract test against the schema.*
   - Service APIs in both directions are **OpenAPI** (`contracts/api/`).
   - Contract tests run in CI on both sides; golden IR files must round-trip in both languages (C1).
   - Code generators are chosen in C1 with their own ADR.
4. **Engine-to-platform authentication** uses a Tesseract-internal, narrowly scoped service credential, never a vendor credential. Its design is part of C2/C4 (lit).

## Consequences
- **Positive**
  - The credential boundary is enforced by process and network topology, not by convention: a compromised engine or sandbox **cannot obtain vendor credentials or write to vendors**. Its binding calls are read-only, audited and rate-limited.
  - **What it does not protect:** a compromised engine can still read, and potentially exfiltrate, any snapshot or vendor data the bindings expose (identities, group memberships, policies, sign-in logs). The engine is therefore a **sensitive-data component**: egress restrictions, least-privilege binding scopes, audit of binding calls and no PII in logs apply to it as well (designed in C2/C4, lit).
  - Each language does what it is best at: Spring for enterprise security, long support lines and buyer comfort; Python for Z3, Polars/DuckDB and LLM tooling.
  - Typed, generated models on both sides make the seam machine-checkable. *(Amended by [ADR-0006](0006-contract-codegen.md), D1: Java side hand-written, checked by the structural contract test.)*
- **Negative / costs (honest)**
  - **Two toolchains:** Gradle + JDK and uv + Python, two lint/format setups, two dependency-update streams.
  - **Two CI jobs** plus a contracts job; more CI minutes on a 2,000-minute free plan.
  - **Contract tests are mandatory**, and schema evolution needs discipline (versioning, backward compatibility, nullable and date-time semantics that differ between Java and Python).
  - A network hop between planes: latency, serialisation cost, and one more failure mode to test.
  - Two specialist dev agents instead of one.
- **Follow-ups**
  - C0-S3: ArchUnit rule "only `credentials` may use secret-store classes" (sets the precedent).
  - C1: JSON Schema IR + codegen ADR + round-trip contract tests.
  - C2: credential broker; test that secrets never appear in logs or responses.
  - C4: sandbox penetration tests (no network, no secret leakage).

## Alternatives considered
| Option | Why not (or why later) |
|---|---|
| Java only (Z3 has Java bindings) | Feasible, and the fallback if the split proves too costly. Rejected for now: slower iteration on solver, analytics and LLM work. |
| Python only | Credentials would share a runtime with the code-mode runner and AI-driven code; the boundary would be convention only. Weaker enterprise-security story. |
| Python engine embedded in the JVM (GraalPy) | One deployable, but no real isolation boundary, immature native-library support (Z3, Polars). |
| Protobuf/gRPC instead of JSON Schema + OpenAPI | IR is document-shaped and stored as JSONB; JSON Schema feeds Pydantic and OpenAPI directly. Revisit if payload size or latency becomes a measured problem. |

## Verification
- ArchUnit: only the `credentials` module may depend on secret-store classes (C0-S3 test 2). That rule names `org.springframework.vault..` and guards nothing without spring-vault; C2-S2 and S4 replace it ([ADR-0008](0008-credential-broker-and-egress.md)).
- `ApplicationModules.verify()` passes (C0-S3).
- Engine has no vendor SDK or vendor-credential dependency: proposed check for the reviewer rubric and a later CI rule (UNVERIFIED that a tool exists for it; a simple dependency allow-list test in `engine/tests/` would do).
- gitleaks in CI and pre-commit (C0-S6, C0-S7).
- C2 secret-leak tests, C4 sandbox penetration tests.

## Revisit when
- Contract-test and two-toolchain overhead exceeds roughly 20% of story effort over two sprints, or
- the engine needs data access patterns the bindings cannot serve without leaking credentials.
