# Tesseract: project rules (loaded into every agent session)

## Product
Tesseract is a vendor-neutral verifier for enterprise identity changes (Ping, Entra ID, Saviynt, Intune, CyberArk, cloud). Before a change goes live it reads the real tenants, simulates the change across the whole identity stack and returns **PASS / FAIL / RISK** with a plain-English diff and proof. **"AI proposes, math disposes":** AI drafts mappings, invariants and explanations, but only deterministic evaluators and the solver decide a verdict.
Key docs: [delivery plan](docs/01-delivery-plan.md) · plans in `docs/plans/` · ADRs in `docs/adr/` · diagrams in `diagrams/`.

## Repo layout
| Path | What |
|---|---|
| `platform/` | Java 25, Spring Boot 4, Spring Modulith, Gradle (Kotlin DSL, wrapper committed). Base package `com.tesseractid.platform`, main class `TesseractPlatformApplication`. Control plane: credentials, Wormhole connectors, snapshots, intake, evidence. |
| `engine/` | Python 3.13, FastAPI, Pydantic v2, uv. Package `tesseract_engine`, app object `tesseract_engine.main:app`. Reasoning plane: IR, evaluators, replay, Z3, verdicts, code-mode runner. |
| `contracts/` | `ir/` JSON Schema (Identity IR), `api/` OpenAPI. Source of truth; Java records and Pydantic models are generated from it. |
| `deploy/local/` | Docker Compose: Postgres 17, Vault (dev mode only), both services. |
| `.github/` | CI workflows, PR template, issue templates. |
| `.claude/agents/` | One file per agent role. |
| `docs/adr/`, `docs/plans/` | ADRs (`NNNN-title.md`, template `0000-template.md`) and story plans. |
| `diagrams/` | draw.io sources; generators in `diagrams/_src/`. |

## Security boundary (non-negotiable)
- **Only Java `platform` holds vendor credentials**, and inside it only the `credentials` module touches the secret store (enforced by ArchUnit).
- `engine` code and code-mode scripts reach vendors **only through bindings** to the Wormhole broker. The sandbox has no network access and no secrets.
- Connectors are **read-only** unless a change has been explicitly approved.
- **No secrets** in code, config, logs, exceptions, test fixtures, issues, PRs or the sandbox. Use `.env.example` placeholders; real values live in a git-ignored `.env` or a secret store. Fixtures are synthetic.
- Vendor input is untrusted. Never log tokens or PII.

## Factory workflow (every story)
1. **Story:** GitHub issue with acceptance criteria (Project Manager).
2. **Plan:** `docs/plans/<id>.md` + ADRs + contracts (Architect). **Lit: Product Owner approves.**
3. **Tests first:** QA writes failing tests from the plan (`test(<id>): failing acceptance tests`).
4. **Implement:** dev works in its **own worktree** and story branch until QA's tests pass.
5. **Automated gates:** format, lint, type-check, unit/integration/architecture tests, gitleaks, CI green.
6. **Code review:** `code-reviewer` (read-only, different model) returns APPROVE / REQUEST_CHANGES.
7. **Human review if lit:** Product Owner reads the diff.
8. **Merge:** story PR into the component branch; component PR into `main`.
9. **Regression:** QA runs the full suite and the local stack; exploratory testing.
10. **Sprint review:** Friday demo and report (`docs/sprints/sprint-NN.md`).

**Definition of Ready:** acceptance criteria, an approved plan, named contracts.
**Definition of Done:** QA's tests pass · CI gates green · code review passed (plus PO review if lit) · deployed to the local (or non-prod) stack · changed diagrams updated in draw.io.

## Lit / dark map
| Dark: machine-verified only | Lit: Product Owner reads it before it ships |
|---|---|
| Code generated from schemas (IR models, API clients) | Identity IR schema and every contract change |
| Formatting, lint fixes, dependency bumps with green CI | Vendor-semantics evaluators (CA, PingOne, federation trust, Intune, Saviynt) |
| Test scaffolding, fixtures | SMT encoding, invariant library, verdict rules |
| Refactors fully covered by property and contract tests | Credential broker, code-mode sandbox, anything that holds secrets |
| Docs regenerated from code | Architecture, ADRs, CI config, anything that writes to a customer system |

Back pressure: a loop only gets as much autonomy as we can cheaply and reliably verify. When unsure, it is lit.

## Test ownership
- QA owns acceptance and property tests. **Devs never change QA's assertions**, never skip, weaken or delete a QA test.
- **Only allowed edit:** an import or package statement when a framework API moved (e.g. Spring Boot 4 module relocations, see ADR-0004). The dev must list every such edit in the hand-back, and the reviewer must confirm the diff is import-only.
- A wrong test is reported, not fixed. If a requirement changes, the plan changes first, then QA updates the test.

## Branching and commits
- Component branch `cN-<name>` (e.g. `c0-foundations`); story branch `cN-sM-<slug>` (e.g. `c0-s3-platform-skeleton`) cut from it.
- **Agent worktrees start from `main`, not from the component branch.** First command in any agent worktree: `git switch -c <story-branch> <component-or-tests-branch>`.
- PR story -> component branch; PR component -> `main`. Nobody commits to `main` directly. PR bodies say `Closes #N`.
- Conventional Commits with the story id as scope: `feat(c0-s3): ...`, `test(c0-s3): ...`, `docs(c0-s1): ...`.
- Agent-authored commits end with the trailer: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- GitHub Free cannot protect branches on a private repo: local hooks + CI + this process are the gates.

## Size limits
- A story is about **<= 400 changed lines** (excluding generated code and lockfiles) and **<= 10 agent steps**. Bigger means split it.
- At most **2 dev stories in flight**; one story per developer at a time.

## Agent roster
| Role | Model alias | Can edit |
|---|---|---|
| Orchestrator (main session) | PO's session model | Coordinates; commits on behalf of agents without a shell (Architect) |
| Project Manager | `sonnet` | GitHub issues, board, milestones (via `gh`); `docs/sprints/` |
| Architect | `opus` | `docs/`, `contracts/`, `CLAUDE.md`, `diagrams/`. No production code or tests |
| Java dev | `sonnet` | `platform/` (non-test) in its own worktree |
| Python dev | `sonnet` (`opus` for vendor-semantics and solver stories) | `engine/` (non-test) in its own worktree |
| QA | `sonnet` | `platform/src/test/`, `engine/tests/`, `tests/e2e/` |
| Code Reviewer | `opus` | Nothing (read-only; may run tests and linters) |
| Platform | `sonnet` | `.github/workflows/`, `deploy/`, `scripts/`, git hooks, CI tooling |

Model aliases and the upgrade policy: [ADR-0003](docs/adr/0003-agent-model-versions.md). Pinned library versions: [ADR-0004](docs/adr/0004-baseline-versions.md).

## Tracker
- GitHub Issues + GitHub Project **"Tesseract delivery"** on `mpratham216/tesseract-id`.
- Story title `[CN-SM] Short title`; body: Story, Acceptance criteria, Tests first, Out of scope, Links (template: `.github/ISSUE_TEMPLATE/story.md`).
- Labels: `type:story`, `component:Cn`, `lit` or `dark`, `agent:<role>`. Milestones C0 to C16, one per component.
- Board: Backlog -> Ready (plan approved) -> In progress -> In review -> Done (DoD met).

## Diagrams
draw.io only, generated from Python in `diagrams/_src/` using `drawio_lib.py`; commit the `.drawio`, `.drawio.svg` and exported `.png`. **No ASCII-art or Mermaid diagrams** in docs.

## Gates (run before every hand-back)
- Platform (from `platform/`): `.\gradlew.bat spotlessCheck build` (Linux CI: `./gradlew spotlessCheck build`).
- Engine (from `engine/`): `uv run ruff format --check . ; uv run ruff check . ; uv run pyright ; uv run pytest`.
- Hand-backs are evidence, not claims: exact commands plus output tail; anything unchecked is marked **UNVERIFIED**.

## Windows environment notes
- PowerShell 5.1 and Git Bash. Repo lives in `C:\dev\tesseract-id` (outside OneDrive, on purpose).
- JDK 25 is installed but the user-level `JAVA_HOME` still points to JDK 17. Every shell that builds Java must set:
  ```powershell
  $env:JAVA_HOME = 'C:\Program Files\Eclipse Adoptium\jdk-25.0.5.10002-hotspot'
  $env:Path = "$env:JAVA_HOME\bin;$env:Path"
  ```
- uv is not on every PATH. Use the full path or prepend its folder:
  `C:\Users\Pratham\AppData\Local\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\uv.exe`
- GitHub CLI: `C:\Program Files\GitHub CLI\gh.exe`. It works from agent shells but not from the Claude app's Terminal panel.
- Docker Desktop must be running for Testcontainers and `deploy/local`.
