# Tesseract: Delivery Plan v0.1
*22 Nov 2026 · status: proposed, awaiting Product Owner approval*

This plan answers three questions:
1. How the agents are organised.
2. Which frameworks to use.
3. Which components we build, one at a time.

Every component goes through the same agile loop, using the software-factory method and code mode we agreed.

---

## 1. The agent team

![Tesseract software factory](../diagrams/tesseract-factory-workflow.png)

*Source: [diagrams/tesseract-factory-workflow.drawio](../diagrams/tesseract-factory-workflow.drawio)*

### Your proposed list vs what I recommend to start with

| # | Your proposal | Recommendation | Why |
|---|---|---|---|
| 7 | Manager of all agents, including you | **The Orchestrator is the main Claude session.** You stay above it as **Product Owner and final approver**. | In Claude Code, sub-agents can't launch other sub-agents, so the "manager" must be the main session. You own the outer loop: priorities, plan approval, and core-code review. |
| 3 | Project Manager | **Keep.** It's a lightweight agent. | Writes stories and acceptance criteria, keeps the backlog, writes the sprint report. |
| — | *(missing)* | **Add an Architect agent** | Osmani's main point is that human judgment moves *upstream*. Every story starts with a short plan, an ADR and the contracts. The Architect drafts them and you approve them. This is the most important "lit" gate. |
| 1 | 2 Developer agents | **Keep two, specialised: one Java dev and one Python dev.** Each works in its own git worktree. | Two languages means two specialists. Each story gets an isolated branch, so they never overwrite each other. |
| 2 | Tester / QA (manual + automation) | **Keep.** QA writes the tests *before* the code exists. | Tests written from the spec by a *different* agent are a hard-to-fake check. That's what lets us leave the implementation loop dark. |
| 4 | Code Reviewer | **Keep, read-only, on a different model from the devs.** | A reviewer that can edit tends to "fix" things instead of judging them. Its rubric covers correctness, security and simplicity, plus IAM-specific checks. |
| 5, 6 | UI/UX Developer, Designer | **Changed (PO decisions D9, D10, 2026-11-24): `ui-dev` and `ui-designer` start before C15.** One UI story in flight, inside the limit of 2 dev stories. | First UI stories use synthetic data and do not wait for C1–C12 ([UI plan](plans/UI-frontend.md), [ADR-0005](adr/0005-ui-stack.md)). Start approved: UI-2a (2026-11-24); UI-2b, UI-3a, UI-3b, UI-3c (with the moving logo, split as UI-3f), UI-4a and UI-4b (2026-11-25), one after another, mock data only, PO review before each merge. Charts, login and real data are not approved; each later story needs its own approval. |
| 8, 9 | Infrastructure Engineer, DevOps Engineer | **One Platform agent now. Split it when non-prod and prod both exist.** | Early on the work is a repo, CI and a local Docker stack, which is one person's job. |

**Active from day one:** you, the Orchestrator, Project Manager, Architect, Java dev, Python dev, QA, Code Reviewer and Platform (7 agents plus you).

### How the agents are actually built (Claude Code)
- **Definitions:** each role is a file in `.claude/agents/<role>.md`. The file sets the agent's purpose, tools, model and rubric.
- **Models:**
  - Architect and Code Reviewer: **Opus**, because their judgment matters most.
  - Developers, QA and Platform: **Sonnet**. The Python dev switches to **Opus** for vendor-semantics and solver stories.
  - Project Manager: **Sonnet** (`sonnet`; see ADR-0003).
- **Tool limits:**
  - Code Reviewer: **read-only**. It can read files and run tests, but can't edit.
  - Developers: write access **only inside their own worktree**.
  - Platform: the only agent that touches CI and infrastructure files.
- **Project rules:** shared rules live in `CLAUDE.md`: conventions, Definition of Done, "diagrams = draw.io", and "never put credentials in code or in the sandbox".
- **Automatic gates:** hooks enforce them, e.g. no commit unless format, lint and unit tests pass.
- **Parallelism cap:** at most **2 dev stories in flight**. The real bottleneck is how fast *you* can review, not how fast agents can type.

### Lit vs dark (where a human must read it)
| Dark: machine-verified only | Lit: you read it before it ships |
|---|---|
| Code generated from schemas (Pydantic IR models, API clients); hand-written Java IR records covered by the structural contract test ([ADR-0006](adr/0006-contract-codegen.md)) | Identity IR schema and every contract change |
| Formatting, lint fixes, dependency bumps with green CI | Vendor-semantics evaluators (CA, PingOne, federation trust, Intune, Saviynt) |
| Test scaffolding, fixtures | SMT encoding, invariant library, verdict rules |
| Refactors fully covered by property and contract tests | Credential broker, code-mode sandbox, anything that holds secrets |
| Docs regenerated from code | Architecture, ADRs, anything that writes to a customer system |

**Rule (back pressure):** a loop only gets as much autonomy as we can cheaply and reliably verify. Stories stay small (about ≤ 400 changed lines), because agents get unreliable on long tasks.

### Agile rhythm
- **1-week sprints.** Monday: plan. Saturday 2:00 PM IST: demo and review with you, run by the Project Manager.
- **Definition of Ready:** the story has acceptance criteria, an approved plan, and named contracts.
- **Definition of Done:**
  - QA's tests pass.
  - CI gates are green.
  - Code review has passed, plus your review if the story is lit.
  - It's deployed to the local or non-prod stack.
  - Any changed diagrams are updated in draw.io.

---

## 2. Frameworks and stack

### The split: Java holds the keys, Python does the thinking

| Plane | Language | Responsibilities |
|---|---|---|
| **Control plane** (`tesseract-platform`) | **Java 25 LTS + Spring Boot 4.x** (latest GA at setup) | Tenants and credential broker; **Wormhole** connector host (calls vendor APIs, paging, throttling, retries, audit of every call); snapshot store; intake (CI-gate API, verification proxy, change feed); decision workflow; evidence store; public API; authentication and authorisation. |
| **Reasoning plane** (`tesseract-engine`) | **Python 3.13 + FastAPI** | Identity IR normalisation; vendor-semantics evaluators; accuracy harness; replay engine; Z3 solver engine; invariant compiler; verdict engine; code-mode sandbox runner; AI at the edges. |

**Why this split:**
- **It gives a clean security boundary.** Only the Java plane ever holds vendor credentials. Python, including code-mode scripts, reaches vendors only through bindings that call the Java broker. That is the code-mode rule ("keys never enter the sandbox") enforced by the architecture itself.
- **Each language does what it's best at.** Spring is the most mature option for an enterprise security product: security libraries, the enterprise-buyer comfort level, and long support lifetimes. Python is faster for solver work (Z3), log analytics (Polars/DuckDB) and LLM tooling.
- **Honest cost:** two toolchains, two CIs and contract tests between them. Z3 also has Java bindings, so a Java-only build is possible. I still recommend the split for speed of iteration on the engine.

### Recommended libraries

**Java (`tesseract-platform`)**
- **Spring Boot 4.x** and **Spring Modulith**: a *modular monolith* whose module boundaries are verified in tests. No microservices yet.
- **Spring Security:** OAuth2 resource server, method security; plus OAuth2 client for console login ([ADR-0005](adr/0005-ui-stack.md), D3).
- **`JdbcClient`** (no Spring Data JDBC; C2 D2) + **Flyway** on **PostgreSQL** (snapshots stored as JSONB with content hashes).
- Retries and rate limits on vendor APIs: a small loop and a semaphore (no Resilience4j; C2 D2).
- Secrets: **HashiCorp Vault** (or Azure Key Vault) through plain `RestClient` (no Spring Cloud Vault; C2 D1).
- **Gradle (Kotlin DSL)**.
- Tests: **JUnit Jupiter + AssertJ + Testcontainers + ArchUnit**, plus seeded generators in JUnit for property tests (jqwik only once verified on JUnit 6; C2 D8).

**Python (`tesseract-engine`)**
- **FastAPI + Pydantic v2** (strictly typed models generated from the IR schema).
- **uv** for packaging and builds; **ruff** and **pyright (strict)** for linting and type-checking.
- Solver and graph: **z3-solver** and **networkx**.
- Replay analytics: **Polars / DuckDB**.
- AI edges: **Anthropic Python SDK**.
- Tests: **pytest + Hypothesis** (property tests are our cheapest hard-to-fake check).

**Contracts between the two**
- The Identity IR is defined once in **JSON Schema**. Pydantic models are *generated* from it; Java IR records are hand-written sealed records + Jackson, guarded by a structural contract test against the schema ([ADR-0006](adr/0006-contract-codegen.md), C1 D1). Both are dark loops (lit/dark map in `CLAUDE.md`).
- Service APIs use **OpenAPI**. Contract tests run in CI on both sides.

**Code-mode runtime** (decided in a spike at C4, with an ADR):
- Recommended: **Python scripts in an isolated runner** with no network access. Options: a gVisor/nsjail container or WASM (Pyodide on wasmtime). Scripts can only call a **typed Python SDK** whose functions are RPC bindings to the Java Wormhole broker.
- Large APIs such as MS Graph are exposed as a **search + execute** pair, as in Cloudflare's Code Mode.
- Vendor MCP servers become *one optional backend*, not a dependency.

**Web console:** **React + TypeScript (Vite)**, the only place a third language appears; it starts before C15 ([UI plan](plans/UI-frontend.md)) and completes at C15. Local infrastructure runs on **Docker Compose** (Postgres, Vault, both services). Non-prod and prod come later, with **Terraform** and **GitHub Actions**.

---

## 3. Components, built one at a time

The first milestone (**M1, after C0–C6**) is a thin, real proof: *"Tesseract reads a real Entra tenant, evaluates Conditional Access itself, and matches Entra's own decisions on X% of real sign-ins."* Everything later builds on that truth.

| # | Component | Plane | Done when | Lit/dark |
|---|---|---|---|---|
| **C0** | **Foundations:** monorepo layout, Gradle + uv builds, CI skeleton, `CLAUDE.md`, agent definitions, ADR template, Docker Compose (Postgres, Vault) | both | An empty "hello" service on each side builds, tests and runs locally, and CI is green | Lit (one-off setup) |
| **C1** | **Identity IR v0 (contract):** JSON Schema for identities, groups, CA policies, named locations, auth strengths and methods, domain federation, devices; Pydantic codegen and hand-written Java records guarded by a structural contract test ([ADR-0006](adr/0006-contract-codegen.md)); golden example files | contract | Both sides round-trip the golden files; contract tests are in CI | **Lit** |
| **C2** | **Wormhole core:** credential broker (Vault), vendor HTTP host (paging, throttling, retries), read-only scopes, audit log of every vendor call, snapshot store with content hashes and delta sync | Java | Can store and version a snapshot from a mock vendor; secrets never appear in logs or responses (tested) | **Lit** (secrets) |
| **C3** | **Wormhole: Entra connector (read):** CA policies, named locations, auth strengths, auth-methods policy, domain federation (`federatedIdpMfaBehavior`), users, groups and membership, devices, sign-in logs | Java | A full read-only snapshot of a dev tenant, normalised to IR | Lit mapping · dark generated clients |
| **C4** | **Code-mode runtime:** typed Python SDK over Wormhole, sandbox runner (no network, bindings only), search + execute | Python + Java | An agent script can query the snapshot or Graph through bindings; penetration tests prove no network access and no secret leakage | **Lit** (security boundary) |
| **C5** | **Entra CA evaluator:** CA evaluation semantics over the IR, for S0 | Python | Unit and property tests pass for every CA condition and grant type we support | **Lit** |
| **C6** | **Accuracy harness:** replays real sign-ins through C5 and compares against Entra's logged `appliedConditionalAccessPolicies` and result | Python | An accuracy score runs in CI; every mismatch is a reported model bug. **→ Milestone M1** | Lit design · then dark refinement loops |
| C7 | **PingOne / PingFederate connector + evaluator** and the **federation-trust seam** (Ping MFA claim, external MFA) | both | Ping↔Entra MFA trust is evaluated end to end | Lit |
| C8 | **Intune + hybrid-join seam:** compliance policies, device state, Ping WS-Trust claims | both | Device conditions are evaluated; device predictions are flagged as RISK | Lit |
| C9 | **Saviynt connector + role → group model** | both | Saviynt rules predict Entra/Ping group membership; opaque rules are marked as approximated | Lit |
| C10 | **ChangeSet + diff + replay engine** (S0 vs S1, per-user outcomes) | Python | "Who gains or loses what" for a proposed change | Lit |
| C11 | **SMT engine (Z3) + invariant library v1:** break-glass, admin MFA strength, MFA bypass | Python | Proofs and counterexamples on golden scenarios, cross-checked with the What-If API | **Lit** |
| C12 | **Verdict engine + evidence store:** PASS/FAIL/RISK rules and plain-English explanations | both | Verdicts are reproducible and auditable | Lit |
| C13 | **Intake:** CI gate first, then the verification proxy, then the change feed | Java | A Terraform PR gets a verdict comment | Lit |
| C14 | **AI at the edges:** explanations, English → invariant drafts, mapping assist (always checked by the solver) | Python | AI output never reaches a verdict without being checked | Lit |
| C15 | **Web console + design system** (work starts earlier: UI-2 on synthetic data, real verdicts after C12; [UI plan](plans/UI-frontend.md)) | TypeScript | A practitioner can review a verdict end to end | Lit design, login, verdict and evidence rendering · dark other component code |
| C16 | **Environments:** non-prod and prod, observability, hardening, pentest | infra | Real environments with release gates | Lit |

---

## 4. What I need from you before C0
1. **Approve or adjust** the agent roster and the Java/Python split.
2. **Git hosting:** a private GitHub repository (needed for issues, the board, PRs and CI). I can't create accounts or repos on your behalf without your go-ahead.
3. **Dev tenants:** a free Entra test tenant (M365 Developer Program) and a PingOne trial environment. **You** create the accounts; I'll then only use read-only app registrations.
4. **Cloud for non-prod later:** Azure is the natural fit given the Entra focus. Confirm when we get there.
