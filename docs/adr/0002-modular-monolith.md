# ADR-0002: Modular monolith (Spring Modulith) plus one Python service

- **Status:** Proposed (becomes Accepted when the Product Owner approves C0-S1)
- **Date:** 2026-11-22
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [C0-S1] https://github.com/mpratham216/tesseract-id/issues/1 · [C0 plan](../plans/C0-foundations.md)
- **Lit:** yes (architecture, module boundaries)

## Context
ADR-0001 fixes two planes. Inside each plane we must choose how many deployables to run. The team is one Product Owner plus agents; review bandwidth is the bottleneck. Microservices add network failure modes, distributed transactions, per-service CI and deployment work, none of which is verifiable cheaply at this stage. But a "big ball of mud" monolith would let module boundaries (especially around credentials) erode silently.

## Decision
We will ship **exactly two application deployables**, plus infrastructure (Postgres, Vault):

1. **`tesseract-platform`:** one Spring Boot application structured as a **Spring Modulith modular monolith**.
   - Base package `com.tesseractid.platform`; each direct sub-package is an application module (e.g. `credentials`, `wormhole`, `snapshots`, `intake`, `decisions`, `evidence`, `api`). Modules are introduced by the component that needs them; names above are indicative. C2 adds `egress` and `audit` ([ADR-0008](0008-credential-broker-and-egress.md)).
   - Modules talk through their public API package or through Spring application events. No reaching into another module's internals.
   - Each module owns its tables (one Postgres schema per module, decided 2026-11-25, C2 D3, [ADR-0009](0009-data-ownership-and-snapshots.md)), so a later split does not need data untangling.
   - Boundaries are verified in tests: `ApplicationModules.verify()` plus ArchUnit rules (e.g. only `credentials` reads secrets; `egress` makes the Vault HTTP call for it, ADR-0008).
2. **`tesseract-engine`:** one FastAPI service (`tesseract_engine.main:app`) with internal packages per concern (IR, evaluators, replay, solver, verdicts, codemode, ai). Pure functions for evaluation logic; I/O at the edges.

The code-mode **sandbox runner** is expected to run as a separate isolated process or container (no network). That is an isolation mechanism for untrusted scripts, decided in the C4 spike with its own ADR; it does not change this two-deployable rule for application code.

## When we would split a module out
We split only with a new ADR, and only on a concrete, measured trigger:
1. **Trust boundary:** a module must run with different privileges or isolation (the C4 sandbox is the known example; possibly the credential broker in hardened prod, C16).
2. **Independent scaling with evidence:** e.g. connector sync load degrades API latency and bulkheads (semaphores, separate executors) did not fix it.
3. **Failure isolation:** a module's failures (vendor throttling, memory spikes in replay) take down unrelated work, and in-process isolation has been tried.
4. **Release cadence or ownership:** a separate team owns it, or it must ship on a different cadence (e.g. per-vendor connector updates).
5. **Regulatory or customer deployment needs:** e.g. a connector that must run inside the customer network.

## How a split works (so microservices stay possible)
Because every module already has a public API, events and its own tables, moving one out is mechanical, not a rewrite:
1. Move the module's package into a new Spring Boot app (same code, new `main`).
2. Replace in-process calls to its API with HTTP, described by an OpenAPI contract in `contracts/api/`.
3. Publish its Spring application events to a broker using Spring Modulith event externalization (Kafka, AMQP or JMS) instead of in-process delivery.
4. Move its tables to their own database. Other modules never touched them, so nothing else changes.
The Modulith and ArchUnit tests are what keep this cheap: a module that reaches into another's internals fails the build today, so it cannot become a hidden dependency that blocks a split later.

## Consequences
- **Positive**
  - Two things to build, run, monitor and review. One `docker compose up` for everything.
  - In-process calls inside the platform: simple transactions, short call stacks, easy debugging.
  - Module boundaries are machine-checked, so a later split is cheap: modules already have APIs, events and their own tables.
- **Negative / costs**
  - The platform scales as one unit; a heavy module scales everything.
  - One JVM failure domain for all platform modules.
  - Discipline cost: every story must keep `ApplicationModules.verify()` green; the reviewer checks it.
- **Follow-ups:** C0-S3 creates the first module and the verification tests; C2 decides the per-module data ownership convention (done: ADR-0009).

## Alternatives considered
| Option | Why not (or why later) |
|---|---|
| Microservices from day one (connector service, snapshot service, etc.) | Network and deployment complexity with no measured need; much more to review. |
| Plain layered monolith without Modulith | Boundaries would not be verified; credentials isolation would depend on convention. |
| Multiple Python services (evaluator, solver, runner) | Same costs as microservices; only the sandbox runner has a real isolation reason (C4). |
| Gradle multi-project with one subproject per module | Possible later inside the same deployable; Modulith verification gives the boundary check with less build overhead now. |

## Verification
- `ApplicationModules.verify()` test in `platform/` (C0-S3 test 2), run in CI on every PR.
- ArchUnit rule: only `credentials` may call `egress`'s Vault client (ADR-0008).
- Spring Modulith 2.x targets Spring Boot 4: **VERIFIED**, https://spring.io/blog/2025/11/21/spring-modulith-2-0-ga-1-4-5-and-1-3-11-released/ (versions in ADR-0004).
- Reviewer rubric item 5 (architecture) checks no cross-module internals and no new deployable without an ADR.

## Revisit when
Any trigger in "When we would split" is observed and measured, or at C16 (non-prod and prod environments).
