# Tesseract: project rules (loaded into every agent session)

## Product
Tesseract is a vendor-neutral verifier for enterprise identity changes (Ping, Entra ID, Saviynt, Intune, CyberArk, cloud). Before a change goes live it reads the real tenants, simulates the change across the whole identity stack and returns **PASS / FAIL / RISK** with a plain-English diff and proof. **"AI proposes, math disposes":** AI drafts mappings, invariants and explanations; only deterministic evaluators and the solver decide a verdict.
Key docs: [delivery plan](docs/01-delivery-plan.md) · `docs/plans/` · `docs/adr/` · `diagrams/`.

## Repo layout
| Path | What |
|---|---|
| `platform/` | Java 25, Spring Boot 4, Spring Modulith, Gradle (Kotlin DSL, wrapper committed). Package `com.tesseractid.platform`, main class `TesseractPlatformApplication`. Control plane: credentials, Wormhole connectors, snapshots, intake, evidence. |
| `engine/` | Python 3.13, FastAPI, Pydantic v2, uv. Package `tesseract_engine`, app `tesseract_engine.main:app`. Reasoning plane: IR, evaluators, replay, Z3, verdicts, code-mode runner. |
| `web/` | Web console: React 19, TypeScript, Vite 8, pnpm ([ADR-0005](docs/adr/0005-ui-stack.md)). `src/app/` shell and routes, `src/components/ui/` components with stories, `src/features/` screens, `src/styles/` tokens, `src/api/generated/` (never hand-edited), `.storybook/`, `tests/` (QA). The browser calls only the platform and never computes a verdict, diff or count. |
| `contracts/` | `ir/` JSON Schema (Identity IR), `api/` OpenAPI. Source of truth; Pydantic models are generated from it; Java IR records are hand-written sealed records + Jackson, guarded by the structural contract test ([ADR-0006](docs/adr/0006-contract-codegen.md)). |
| `deploy/local/` | Docker Compose: Postgres 17, Vault (dev mode only), both services. |
| `.github/` | `workflows/` (CI), PR template, issue templates. |
| `.claude/` | `agents/` (one file per role), `settings.json` (model pins, ADR-0003). |
| `.greptile/`, `.mcp.json` | Greptile review config + rules; project MCP servers (Linear, Playwright). |
| `docs/adr/`, `docs/plans/` | ADRs (`NNNN-title.md`, template `0000-template.md`) and story plans. |
| `diagrams/` | draw.io sources; generators in `diagrams/_src/`. |

## Security boundary (non-negotiable)
- **Vendor credentials live only in Vault** and are read only by the platform's `credentials` module ([ADR-0008](docs/adr/0008-credential-broker-and-egress.md); enforced by ArchUnit from C2-S2/S4). No other module may read, keep, log, store or return a vendor credential, and the engine never receives one (not via env vars, compose `env_file`, config or API responses). The only passage is in memory: `egress` carries it for one exchange, as a request header, token-request body or Vault/token response; `wormhole` holds only an opaque authorizer, never the value. The engine also never receives the Vault address or any Vault token, and has no network route to Vault.
- `.env` (git-ignored; `.env.example` has placeholders) holds **only local infrastructure values**, e.g. the Postgres password and the Vault dev token (given to the platform only). Never vendor credentials.
- `engine` code and code-mode scripts reach vendors **only through bindings** to the Wormhole broker. The sandbox has no network access and no secrets.
- Connectors are **read-only** unless a write is approved by the Product Owner in the story's plan (lit).
- **No secrets** in code, config, logs, exceptions, fixtures, issues, PRs or the sandbox. Fixtures are synthetic. Vendor input is untrusted; never log tokens or PII.

## Factory workflow (every story)
1. **Story:** Linear issue (team TES) with acceptance criteria (Project Manager).
2. **Plan:** `docs/plans/<id>.md` + ADRs + contracts (Architect). **Every plan needs Product Owner approval** before step 3.
3. **Tests first:** QA writes failing tests from the plan as the **first commit** on the story branch `tes-<N>-<slug>` (cut from `main`) and pushes it.
4. **Implement:** dev works in its **own worktree** on the same story branch, adding commits after QA's, until QA's tests pass.
5. **Automated gates:** see "Gates" below, plus gitleaks and CI green.
6. **Code review, two reviewers.** Nothing reaches `main` (no merge, no direct push) until both have reviewed the PR's latest commit; branches are pushed for CI and review.
   - **Greptile** (AI review GitHub App, external) comments on every PR on open and push, using `.greptile/config.json` and `.greptile/rules.md`. `@greptileai` in a PR comment re-runs it.
   - **Backup only when Greptile cannot review** (out of credits, or an outage it reports; PO, 2026-11-26). If Greptile has just not finished the latest commit, wait or re-run it with `@greptileai`; do not substitute. The Orchestrator runs Claude Code's built-in **`/code-review`** skill on the PR (`/code-review high <PR#>` for lit or security changes, `medium` otherwise), passing `.greptile/rules.md` as rules to check, and puts its findings on the PR. They are handled exactly like Greptile's. The backup runs on Claude, so it runs on a model different from the author where possible; where not, PO review (step 7) is mandatory for that PR. When Greptile can review again, it is the second reviewer again.
   - **`code-reviewer`** (Opus, read-only) returns APPROVE / REQUEST_CHANGES and answers every Greptile (or backup) finding: agree (fix required) or dismiss with a reason. The dev replies on the PR thread for each finding it fixes.
   - The reviewer runs on a different model from the dev where possible; **when dev and code-reviewer share a model, PO review (step 7) is mandatory**, even for dark stories. Neither Greptile nor the backup replaces that rule.
7. **Human review:** Product Owner reads the diff if the story is lit (or per step 6).
8. **Merge:** story PR into `main` with a merge commit (never squash, so QA's commit stays visible); the branch is deleted automatically. **AFK slice:** the Orchestrator merges without asking the PO once CI is green on the latest commit, code-reviewer returns APPROVE with HUMAN REVIEW REQUIRED: no, and Greptile (or the backup) has reviewed the latest commit with no open finding (PO, 2026-12-02). **HITL slice:** merge only after its named human step (and step 7 when it applies).
9. **Regression:** QA runs the full suite and the local stack; exploratory testing.
10. **Sprint review:** weekly demo every **Saturday 2:00 PM IST**, run by the Project Manager (scheduled task `weekly-sprint-demo`): a run-through of every agent's work that week, the report `docs/sprints/sprint-NN.md` (PR into `main`), and next week's goals.

**Definition of Ready:** acceptance criteria, an approved plan, named contracts.
**Definition of Done:** QA's tests pass · gates and CI green · code review passed (code-reviewer APPROVE, no open Greptile or backup finding, plus PO review if lit or same-model) · deployed to the local (or non-prod) stack · changed diagrams updated in draw.io.

## Slicing: vertical tracer bullets (PO, 2026-12-01)
- Break every PRD, component or plan into **tracer-bullet stories**. Each story is a thin **vertical slice** that cuts end to end through every layer the feature reaches (contract, platform, engine, web) and leaves something that runs and can be tested. Never slice horizontally: no "all schemas" story, then "all endpoints", then "all screens".
- The first slice is the thinnest path that works end to end; later slices widen it. A slice over the size limits is split into thinner vertical slices, never into layers.
- Every slice is **AFK** or **HITL**:
  - **AFK:** implemented, reviewed and merged with no human input beyond the gates and the two reviewers.
  - **HITL:** needs a human during the work, such as an architectural decision, a design review or a PO read. Anything lit, any `model:opus` or same-model story (step 6), and any PR the code-reviewer marks HUMAN REVIEW REQUIRED is HITL, whatever its label. PO approval of the plan (step 2) alone does not make a slice HITL.
  - **Prefer AFK.** Settle decisions once in the approved plan so the slices after it can run AFK.
- Stories planned before this rule keep their slicing; new plans and the Orchestrator's `/triage` and `/wayfinder` (user-level Pocock skills) follow it.

## Lit / dark map (single source; other docs link here)
| Dark: machine-verified only | Lit: Product Owner reads it before it ships |
|---|---|
| Code generated from schemas (Pydantic IR models, API clients); hand-written Java IR records covered by the structural contract test ([ADR-0006](docs/adr/0006-contract-codegen.md)) | Every plan; Identity IR schema and every contract change |
| Formatting and lint fixes | Vendor-semantics evaluators (CA, PingOne, federation trust, Intune, Saviynt) |
| Dependency **patch** bumps, and minors of semver libraries per ADR-0004, with green CI | Dependency **line** changes as defined in ADR-0004 (minor for frameworks/toolchains/0.x, major for other libraries) |
| Test scaffolding, fixtures | SMT encoding, invariant library, verdict rules |
| Refactors fully covered by property and contract tests | Credential broker, code-mode sandbox, anything that holds secrets |
| Docs regenerated from code | Architecture and ADRs; `CLAUDE.md`; `.claude/agents/`; `.claude/settings.json` and model changes |
| | CI config (`.github/workflows/`), git hooks, anything that writes to a customer system |
| | Console login code; any `web/` code that renders a verdict or evidence, even in an otherwise dark story; D12 exceptions ([ADR-0005](docs/adr/0005-ui-stack.md) rule 10: a dependency younger than 7 days, with an OSV/GHSA id + PO approval); adding an MCP server |

Back pressure: a loop only gets as much autonomy as we can cheaply and reliably verify. When unsure, it is lit.

## Test ownership
- QA owns acceptance and property tests. **Devs never change QA's assertions** and never skip, weaken or delete a QA test.
- **QA owns visual baselines** (`web/tests/`): they are assertions. Only QA updates them, from the pinned Linux image.
- **Only allowed edit: an `import` line** when a framework API moved (e.g. Spring Boot 4 relocations, ADR-0004). The imported simple name must stay identical; only its package changes. The dev lists every edit in the hand-back and PR as `old.FQN -> new.FQN`; the reviewer verifies the diff is exactly that.
- A wrong test is reported, not fixed. If a requirement changes, the plan changes first, then QA updates the test.

## Branching and commits
Trunk-based (PO decision 2026-11-23, TES-16):
- **`main` is the only long-lived branch** and must always be green. It runs the local stack now and auto-deploys to non-prod from C16. **Prod = a version tag** `vX.Y.Z` on a green `main` commit. Nobody commits to `main` directly.
- **One short-lived branch per story:** `tes-<N>-<slug>` (Linear key first, e.g. `tes-11-git-hooks`), cut from `main`; chores without an issue use `chore/<slug>`. QA's failing-test commit is the first commit; the dev adds commits after it and never rewrites or force-pushes QA's commit.
- PRs target `main`, say `Closes TES-N`, and merge with a merge commit. GitHub deletes the head branch on merge; close an abandoned PR with `--delete-branch`.
- A component is a Linear project plus a tag when it completes (e.g. `c0-done`), not a branch.
- Agent worktrees: QA starts with `git switch -c tes-<N>-<slug> origin/main`; the dev starts with `git fetch` then `git switch tes-<N>-<slug>` after QA has pushed.
- Conventional Commits with the story id as scope: `test(c0-s3): ...`, `feat(c0-s3): ...`, `docs(c0-s1): ...`.
- The commit trailer names the model the agent **actually ran on**: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` or `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- GitHub Free cannot protect branches on a private repo: local hooks + CI + this process are the gates.

## Size limits
- A story is about **<= 400 changed lines** (excluding generated code and lockfiles) and **<= 10 agent steps**; bigger means split it. Any exception is stated in the story.
- At most **2 dev stories in flight**; one story per developer at a time.

## Agent roster
| Role | Model alias | Can edit |
|---|---|---|
| Orchestrator (main session) | PO's session model | Coordinates; commits for agents without a shell (Architect); `.claude/agents/`, `.claude/settings.json` |
| Project Manager | `sonnet` | Linear issues, projects, labels (Linear MCP); `docs/sprints/` |
| Architect | `opus` | `docs/`, `contracts/`, `CLAUDE.md`, `diagrams/`, `.github/pull_request_template.md`, `.github/ISSUE_TEMPLATE/` |
| Java dev | `sonnet` | `platform/` (non-test) in its own worktree |
| Python dev | `sonnet`; `opus` when the issue has label `model:opus` | `engine/` (non-test) in its own worktree |
| UI dev (`ui-dev`) | `sonnet` | `web/` except `web/tests/`, in its own worktree |
| UI designer (`ui-designer`) | `opus` | `design/` (static mock-ups, synthetic data) |
| QA | `sonnet` | `platform/src/test/`, `engine/tests/`, `tests/e2e/`, `web/tests/` |
| Code Reviewer | `opus` | Nothing (read-only; may run tests and linters) |
| Greptile (GitHub App, not an agent) | Greptile's own | Nothing (PR comments only) |
| Platform | `sonnet` | `.github/workflows/`, `deploy/`, `scripts/`, git hooks, CI tooling |

Per-story model override: label `model:opus` on the Linear issue; the Orchestrator spawns the dev with model `opus`, and step 6's same-model rule applies. Aliases are pinned in `.claude/settings.json` ([ADR-0003](docs/adr/0003-agent-model-versions.md)). Library versions: [ADR-0004](docs/adr/0004-baseline-versions.md).

## Tracker
- **Linear** is the only tracker: workspace `tesseract-id`, team **TES**, one Linear project per component (`C0 Foundations`, ...). GitHub Issues are not used (#1-#9 are historical and point to Linear).
- Story title `[CN-SM] Short title`; body per `.github/ISSUE_TEMPLATE/story.md` (kept as the story format).
- Labels: group **Lights** (`Lit` / `Dark`), group **Slice** (`AFK` / `HITL`), group **Agent** (`<role>`), and `model:opus` (override).
- Statuses: Backlog -> Todo (= Ready: plan approved) -> In Progress -> In Review -> Done (DoD met). PO reviews are Linear issues assigned to the PO.

## Diagrams
draw.io only, generated from Python in `diagrams/_src/` using `drawio_lib.py`; commit `.drawio`, `.drawio.svg` and `.png`. **No ASCII-art or Mermaid diagrams.**

## Gates (run each command separately; any failure fails the gate)
- Platform, from `platform/`: `.\gradlew.bat spotlessCheck build` (CI: `./gradlew spotlessCheck build`).
- Engine, from `engine/`: `uv lock --check` · `uv run --locked ruff format --check .` · `uv run --locked ruff check .` · `uv run --locked pyright` · `uv run --locked pytest`.
- Web, from `web/` (each applies once the story that adds it merges): `pnpm install --frozen-lockfile` · `pnpm format:check` · `pnpm lint` · `pnpm typecheck` · `pnpm build` · `pnpm test:stories` (from UI-3a) · `pnpm test:e2e`. `pnpm test:visual` runs only in the pinned Linux image.
- Never chain gate commands with `;` (it hides failures). Hand-backs give exact commands plus output tail; anything unchecked is **UNVERIFIED**.

## Environment
Windows: set JDK 25 per shell (the user-level `JAVA_HOME` is still 17).
See [docs/dev-setup-windows.md](docs/dev-setup-windows.md) for JDK, uv, gh and Docker notes.
