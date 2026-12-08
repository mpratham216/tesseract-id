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
| `.claude/` | `agents/` (one file per role), `settings.json` (model pins, ADR-0003; the PreToolUse hook), `hooks/` (command guard + its test: `node --test .claude/hooks/guard-commands.test.mjs`). |
| `.greptile/`, `.mcp.json` | Greptile review config + rules; project MCP servers (Linear, Playwright). |
| `docs/adr/`, `docs/plans/` | ADRs (`NNNN-title.md`, template `0000-template.md`) and story plans. |
| `diagrams/` | draw.io sources; generators in `diagrams/_src/`. |

## Security boundary (non-negotiable)
- **Vendor credentials live only in Vault** and are read only by the platform's `credentials` module ([ADR-0008](docs/adr/0008-credential-broker-and-egress.md); enforced by ArchUnit from C2-S2/S4). No other module may read, keep, log, store or return a vendor credential, and the engine never receives one (not via env vars, compose `env_file`, config or API responses). The only passage is in memory: `egress` carries it for one exchange, as a request header, token-request body, Vault write body or Vault/token response ([ADR-0011](docs/adr/0011-connector-credential-write-path.md): the console's write-only field reaches only `credentials`); `wormhole` holds only an opaque authorizer, never the value. The engine also never receives the Vault address or any Vault token, and has no network route to Vault.
- `.env` (git-ignored; `.env.example` has placeholders) holds **only local infrastructure values**, e.g. the Postgres password and the Vault dev token (given to the platform only). Never vendor credentials.
- `engine` code and code-mode scripts reach vendors **only through bindings** to the Wormhole broker. The sandbox has no network access and no secrets.
- Connectors are **read-only** unless a write is approved by the Product Owner in the story's plan (lit).
- **No secrets** in code, config, logs, exceptions, fixtures, issues, PRs or the sandbox. Fixtures are synthetic. Vendor input is untrusted; never log tokens or PII.

## Workflow
Every story runs the 10-step factory in [docs/process/factory.md](docs/process/factory.md): story, approved plan, QA's failing tests first, dev in its own worktree, gates, two code reviews, PO review if lit or same-model, merge commit, regression, sprint review. The branching rules, the agent roster (who may edit what) and the Linear tracker rules are there too: read it before you plan, branch, commit, review or hand back.
- Branch `tes-<N>-<slug>` from `main` (chores: `chore/<slug>`). `main` changes only by a PR with a merge commit. QA's commit is first and is never rewritten.
- Conventional Commits with the story id as scope (`feat(c0-s3): ...`). The `Co-Authored-By` trailer names the model you actually ran on.
- `.claude/hooks/guard-commands.mjs` blocks pushes to `main`, force-pushes, `--no-verify` and gate commands followed by `;` or a new line (setup before a gate is fine). If it blocks you, change the command; never work around the hook.

**Definition of Ready:** acceptance criteria, an approved plan, named contracts.
**Definition of Done:** QA's tests pass · gates and CI green · code review passed (code-reviewer APPROVE, no open Greptile or backup finding, plus PO review if lit or same-model) · deployed to the local (or non-prod) stack · changed diagrams updated in draw.io.

## Slicing: vertical tracer bullets (PO, 2026-12-01)
- Break every PRD, component or plan into **tracer-bullet stories**. Each story is a thin **vertical slice** that cuts end to end through every layer the feature reaches (contract, platform, engine, web) and leaves something that runs and can be tested. Never slice horizontally: no "all schemas" story, then "all endpoints", then "all screens".
- The first slice is the thinnest path that works end to end; later slices widen it. A slice over the size limits is split into thinner vertical slices, never into layers.
- Every slice is **AFK** or **HITL**:
  - **AFK:** implemented, reviewed and merged with no human input beyond the gates and the two reviewers.
  - **HITL:** needs a human during the work, such as an architectural decision, a design review or a PO read. Anything lit, any `model:opus` or same-model story (factory step 6), and any PR the code-reviewer marks HUMAN REVIEW REQUIRED is HITL, whatever its label. PO approval of the plan (factory step 2) alone does not make a slice HITL.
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
| Docs regenerated from code | Architecture and ADRs; `CLAUDE.md`; `.claude/agents/`; `.claude/settings.json`, `.claude/hooks/` and model changes |
| | CI config (`.github/workflows/`), git hooks, anything that writes to a customer system |
| | Console login code; any `web/` code that renders a verdict or evidence, even in an otherwise dark story; D12 exceptions ([ADR-0005](docs/adr/0005-ui-stack.md) rule 10: a dependency younger than 7 days, with an OSV/GHSA id + PO approval); adding an MCP server |

Back pressure: a loop only gets as much autonomy as we can cheaply and reliably verify. When unsure, it is lit.

## Test ownership
- QA owns acceptance and property tests. **Devs never change QA's assertions** and never skip, weaken or delete a QA test.
- **QA owns visual baselines** (`web/tests/`): they are assertions. Only QA updates them, from the pinned Linux image.
- **Only allowed edit: an `import` line** when a framework API moved (e.g. Spring Boot 4 relocations, ADR-0004). The imported simple name must stay identical; only its package changes. The dev lists every edit in the hand-back and PR as `old.FQN -> new.FQN`; the reviewer verifies the diff is exactly that.
- A wrong test is reported, not fixed. If a requirement changes, the plan changes first, then QA updates the test.

## Size limits
- A story is about **<= 400 changed lines** (excluding generated code and lockfiles) and **<= 10 agent steps**; bigger means split it. Any exception is stated in the story.
- At most **2 dev stories in flight**; one story per developer at a time.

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
