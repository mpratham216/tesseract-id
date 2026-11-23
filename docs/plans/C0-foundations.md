# C0 · Foundations: Plan
*Status: **approved by Product Owner, 22 Nov 2026** (lit gate ② passed); **amended 22 Nov 2026** (C0-S8 added, ADRs 0001–0004, Boot 4.2 baseline), amendment approved by the PO with C0-S1 (PR #10, merged 22 Nov 2026) · Sprint 1 · Owner: Orchestrator*

## Story
> As the Tesseract team, we need a reproducible monorepo where both planes build, test and run locally behind automated gates, plus agent definitions and conventions, so that every later component starts from the same verified foundation.

**Out of scope:** the Identity IR schema (C1), any vendor connector, and Vault integration code (C2). C0 only *starts* Vault in dev mode.

## Prerequisites (you install these; I won't install software without your go-ahead)
| Tool | Why | Install (PowerShell) |
|---|---|---|
| **JDK 25** (Temurin) | You have Java 17; Spring Boot 4 + Java 25 LTS is the agreed stack | `winget install EclipseAdoptium.Temurin.25.JDK` |
| **uv** | Python packaging; it also installs Python 3.13 per project (you have 3.12) | `winget install astral-sh.uv` |
| **GitHub CLI** | Lets agents manage issues, the board and PRs | `winget install GitHub.cli`, then `gh auth login` |
| **Docker Desktop running** | Local stack (Postgres, Vault) and Testcontainers | Already installed; just start it |

Gradle is **not** needed globally, because the Gradle wrapper is committed to the repo.

## Decision: repo lives in `C:\dev\tesseract-id` (approved)
Builds create thousands of small files (`.gradle`, `build/`, `.venv`), and OneDrive syncing them causes file locks and failed builds. So the repo lives outside OneDrive, in `C:\dev\tesseract-id`. GitHub (private) is the backup.

Prerequisites installed and verified on 22 Nov 2026: JDK 25.0.5, uv 0.13.9, GitHub CLI 2.105.0 (signed in), Docker 28.3.2. Shell setup: [dev-setup-windows.md](../dev-setup-windows.md).

## Repository layout
```
tesseract-id/
├─ platform/          Java 25 · Spring Boot 4.x · Spring Modulith   (tesseract-platform)
├─ engine/            Python 3.13 · FastAPI · uv project             (tesseract-engine)
├─ contracts/         JSON Schema (Identity IR) + OpenAPI, filled in C1
├─ deploy/local/      docker-compose.yml: postgres, vault (dev), platform, engine
├─ .github/           workflows/ci.yml · PR template · issue templates
├─ .claude/agents/    one file per agent role
├─ CLAUDE.md          conventions · Definition of Done · lit/dark rules
├─ docs/              adr/ · plans/ · delivery plan
└─ diagrams/          draw.io sources + generators
```
Java base package: `com.tesseractid.platform`. Python package: `tesseract_engine`.

## Tasks (each one is a small story)
| ID | Task | Agent | Lit / dark |
|---|---|---|---|
| C0-S1 | `CLAUDE.md` (conventions, DoD, lit/dark map, "diagrams = draw.io", "no secrets in code or sandbox"); ADR template; **ADR-0001** Java/Python split; **ADR-0002** modular monolith; **ADR-0003** agent models; **ADR-0004** baseline versions; PR and issue templates; `docs/dev-setup-windows.md`. **Size exception by design:** a foundations docs story, well over the 400-line guide; reviewed once as a whole. | Architect | **Lit**: you review once |
| C0-S2 | Agent definitions in `.claude/agents/`: architect, project-manager, java-dev, python-dev, qa, code-reviewer (read-only), platform. Each sets model, tools and rubric; `.claude/settings.json` model pins (ADR-0003) | Orchestrator | **Lit**: you review once |
| C0-S3 | `platform/` skeleton: Spring Boot 4 app, Java toolchain 25, Gradle wrapper, actuator health, one Modulith module, Spotless formatting, ArchUnit + Modulith verification tests, Testcontainers Postgres smoke test | Java dev | Dark (scaffold), behind QA tests and review |
| C0-S4 | `engine/` skeleton: uv project (Python 3.13), FastAPI `/health`, pydantic-settings, ruff + pyright strict, pytest + Hypothesis wired up | Python dev | Dark, behind QA tests and review |
| C0-S5 | `deploy/local/docker-compose.yml`: Postgres 17, Vault dev mode, both services with health checks; one-command start and stop | Platform | Dark |
| C0-S6 | GitHub Actions CI: platform job (build, test, format), engine job (ruff, pyright, pytest), gitleaks secret scan, OSV-Scanner dependency vulnerability scan of engine/uv.lock (PO decision 2026-11-23: GitHub dependency review needs a dependency graph and paid Code Security on private repos; Gradle is not scanned until it has a lockfile) | Platform | **Lit**: CI config is a gate |
| C0-S7 | Local git hooks (pre-commit: format, lint, unit tests, gitleaks), because branch protection isn't available on a free private repo (see note) | Platform | Lit |
| C0-S8 | Engine `Settings` validation (issue #8): `log_level` and `env` restricted to allowed values; `Settings` loaded once at startup so a bad `TESSERACT_*` value fails fast; no secrets, no `env_file` | Python dev (QA tests first) | Dark |

## Tests first (QA writes these before any implementation; they must fail first)
1. `platform`: `GET /actuator/health` returns `UP` (Spring Boot integration test).
2. `platform`: `ApplicationModules.verify()` passes. An ArchUnit rule says only the future `credentials` module may use secret-store classes, which sets the precedent for C2.
3. `platform`: a Testcontainers Postgres connection plus a Flyway baseline migration apply cleanly.
4. `engine`: `GET /health` returns `{"status": "ok"}`. A Hypothesis property test runs in CI.
5. `deploy`: `docker compose up` brings both services to healthy within 90 s (smoke script).
6. Repo hygiene: gitleaks finds nothing, and `.env` files are ignored (a test asserts it).
7. CI: a formatting, lint or type error fails the pipeline.

## Workflow for C0 (the factory graph)
① Story (this doc) → ② **you approve this plan** → ③ QA writes the tests above (red) → ④ devs implement in their own worktrees → ⑤ CI and local gates green → ⑥ the Code Reviewer agent reviews → ⑦ **you review** S1, S2, S6 and S7 → ⑧ merge to `main` → ⑩ demo: a fresh clone runs `docker compose up` and both health checks are green.

## Definition of Done (C0)
- A fresh clone on Windows **and** in CI builds and tests both planes with one command each.
- The local stack starts with one command; both health endpoints are green.
- All 7 acceptance tests are green in CI; gitleaks is clean.
- `CLAUDE.md`, ADRs 0001–0004 and 7 agent definitions are merged and approved by you.
- The README explains how to run everything in under 10 lines.

## Notes and risks
- **GitHub Free + private repo:** branch protection and rulesets aren't available. We enforce gates through local hooks and process. GitHub Pro (about $4/month) would let the platform itself enforce "PR + green CI + your approval" on `main`.
- **Actions minutes:** a private repo on the free plan gets 2,000 CI minutes a month. That's enough for C0–C6 if we cache dependencies.
- **New-version risk:** Spring Boot 4 / Java 25 compatibility across libraries (Modulith, Testcontainers) gets checked at S3. If something lags, we pin versions in an ADR rather than downgrade silently. Baseline lines: [ADR-0004](../adr/0004-baseline-versions.md) (Boot 4.2.x, Modulith 2.2.x).
- **Estimate:** about one sprint (one week), mostly waiting on your review gates, by design.
