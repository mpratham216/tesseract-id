# ADR-0004: Baseline versions for C0 and Spring Boot 4 test APIs

- **Status:** Decisions D2 (Spring Boot 4.2.x, Spring Modulith 2.2.x) and D3 (ruff 0.17.x) taken by the Product Owner on 2026-11-22; the ADR as a whole becomes Accepted when the PO approves C0-S1. Versions resolved in C0-S3/C0-S4 are recorded below. **2026-11-23 (C0-S5, TES-9):** added container images, the image upgrade rule (decision 7) and uvicorn. **2026-11-23 (C0-S6, TES-10):** CI actions and rule 8. **2026-11-24 (TES-20):** web plane (lit: the PO reads it with the UI plan). **2026-11-25 (TES-23, PR #24 review):** web lint, format and type lines, Proposed until the PO reads them. **2026-12-01 (UI-3a, TES-27):** UI-3a web lines, approved by the PO 2026-12-01 (font option B); versions, licences and peers VERIFIED with `npm view` on 2026-12-01.
- **Date:** 2026-11-22
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [C0-S1] https://github.com/mpratham216/tesseract-id/issues/1 · [C0 plan](../plans/C0-foundations.md)
- **Lit:** yes (library choices are hard to reverse)

## Context
C0 sets up both planes on new major lines (Java 25, Spring Boot 4, Spring Framework 7, JUnit 6, Testcontainers 2). Several libraries moved packages or artifacts in these majors, and agents' training data mostly predates them. Guessed versions or imports make QA's tests-first step fail for the wrong reason. The C0 plan says: if something lags, we pin in an ADR rather than downgrade silently.

**Evidence labels.** **VERIFIED** = confirmed on an official source (project site, official docs of a released version, Maven Central / PyPI metadata, or our own lockfile/build), with the URL or file given. **UNVERIFIED** = third-party, milestone/snapshot docs, conflicting sources, or not found.

## Decision
1. This ADR fixes **release lines**. Exact versions live in the build files and lockfiles (`platform/` Gradle build, `engine/uv.lock`).
2. **Spring Boot 4.2.x and Spring Modulith 2.2.x (D2).** Where Boot manages a dependency (Testcontainers, Flyway, JUnit, AssertJ), **use the Boot-managed version**; overriding it needs an amendment here.
3. **Python** uses compatible-release floors in `pyproject.toml`: `~=X.Y.Z` (= `>=X.Y.Z, ==X.Y.*`) for packages whose minor version is a line under rule 4, and `~=X.Y` (= `>=X.Y, ==X.*`) for the others. `uv.lock` pins exact versions; gates run with `uv lock --check` and `uv run --locked`.
4. **Upgrades:** patch bumps with green CI are dark. A **line change** is lit, happens at the start of a component, and is recorded here. The line is the **minor** version for frameworks, toolchains and 0.x packages (Java, Python, Spring Boot, Spring Modulith, Gradle, FastAPI, ruff, pydantic), and the **major** version for other semver libraries (pytest, hypothesis, pydantic-settings, httpx2, Testcontainers, ArchUnit, Flyway), whose minors are dark with green CI. pyright is pinned only by `uv.lock`; its bumps are dark with green CI (a bump can tighten or relax checks; CI catches new failures, and loosening a type checker is low-risk). (Lit/dark map: [CLAUDE.md](../../CLAUDE.md#lit--dark-map-single-source-other-docs-link-here).)
5. Merge order: C0-S4 (#4) and C0-S3 (#3) merge into `c0-foundations` before C0-S1, so this ADR never describes files the component branch lacks.
6. Story hand-backs that change dependencies list the resolved versions (`.\gradlew.bat dependencies --configuration testRuntimeClasspath` tail; `uv tree` or `uv.lock` excerpt); the Architect then updates this ADR.
7. **Container images** are pinned as `name:tag@sha256:digest`. A digest refresh on the same tag line is dark with green CI; a **tag line change** (e.g. Postgres 17 -> 18, Vault 1.20 -> 1.21, Temurin 25 -> 26, Python 3.13 -> 3.14) is lit and recorded here. The uv version in the engine Dockerfile follows rule 4 as a 0.x toolchain (minor = line).
8. **CI actions** are pinned to a full commit SHA with a version comment (`uses: owner/repo@<sha> # vX.Y.Z`). A SHA refresh within the same major version is dark with green CI; a **major version change** is lit and recorded here.

## Java plane
| Item | Line to use | Status | Source |
|---|---|---|---|
| JDK | Temurin 25 (25.0.5 installed), Gradle toolchain 25 | **VERIFIED** (installed and checked per C0 plan) | [C0 plan](../plans/C0-foundations.md) |
| Spring Boot | **4.2.x**; 4.2.0 resolved and built in C0-S3 | Version **VERIFIED** on Maven Central; GA date approximate (metadata `lastUpdated` 2026-11-19) | https://repo1.maven.org/maven2/org/springframework/boot/spring-boot/maven-metadata.xml |
| Spring Modulith | **2.2.x**; 2.2.0 resolved and built in C0-S3 | Version **VERIFIED** on Maven Central; GA date approximate (metadata `lastUpdated` 2026-11-19) | https://repo1.maven.org/maven2/org/springframework/modulith/spring-modulith-core/maven-metadata.xml |
| Modulith 2.x is the Boot 4 line | yes | **VERIFIED** | https://spring.io/blog/2025/11/21/spring-modulith-2-0-ga-1-4-5-and-1-3-11-released/ |
| Modulith 2.2 pairs with Boot 4.2 | yes | **VERIFIED** by C0-S3 clean build (`c0-s3-platform` f868bb9, story in review) | own build |
| Boot 4.2 supports Java 25 | yes | **VERIFIED** by C0-S3 build on Temurin 25.0.5 | https://docs.spring.io/spring-boot/4.2/system-requirements.html |
| Boot 4.2 Gradle plugin supports Gradle 9.x | yes (Gradle 9.9.2) | **VERIFIED** by C0-S3 build | https://docs.spring.io/spring-boot/4.2/system-requirements.html |
| Gradle | 9.9.x wrapper; C0-S3 uses **9.9.2** with `distributionSha256Sum` equal to the official `gradle-9.9.2-bin.zip.sha256`; Java 25 supported since 9.1.0 | **VERIFIED** | https://docs.gradle.org/9.9.1/release-notes.html · https://docs.gradle.org/9.1.0/release-notes.html |
| JUnit | JUnit 6, Boot-managed: Boot 4.2.0 resolves **6.1.3** | **VERIFIED** (C0-S3 resolved classpath) | https://docs.junit.org/6.1.0/release-notes/ |
| Testcontainers | 2.0.x, Boot-managed. Artifacts prefixed `testcontainers-` (`org.testcontainers:testcontainers-postgresql`); container classes moved (`org.testcontainers.postgresql.PostgreSQLContainer`); no JUnit 4 | **VERIFIED** by C0-S3: Boot 4.2.0 manages **2.0.5**; `testcontainers-junit-jupiter` + `testcontainers-postgresql`; `org.testcontainers.postgresql.PostgreSQLContainer` compiles and runs | own build |
| ArchUnit | 1.4.1+ reportedly supports Java 25; 1.5.0 reportedly adds `archunit-junit6`. Prefer 1.5.x + `archunit-junit6` if on Maven Central, else 1.4.x + `archunit-junit5` | C0-S3 uses **`archunit-junit6` 1.5.1** on JUnit 6.1.3: **VERIFIED** (own build, `c0-s3-platform` 312e878, after review) | own build; Maven Central |
| jqwik (not used in C2, see below) | 1.10.x (user guide "current" is 1.10.1) | Version **VERIFIED**; JUnit Platform 6 compatibility **UNVERIFIED** (risk) | https://jqwik.net/docs/current/user-guide |
| Spotless Gradle plugin | id `com.diffplug.spotless`, 8.x | 8.x **VERIFIED**; exact latest **UNVERIFIED** | https://plugins.gradle.org/plugin/com.diffplug.spotless |
| Flyway | Boot-managed. Needs Boot's `spring-boot-flyway` module (or its starter) **and** `org.flywaydb:flyway-database-postgresql` | Module requirement **VERIFIED**; Boot 4.2.0 manages Flyway **12.11.0**, which works on JDK 25: **VERIFIED** (C0-S3) | https://docs.spring.io/spring-boot/4.1/how-to/data-initialization.html |
| PostgreSQL | 17 (17.11 released 2026-08-13). Image: see [Container images](#container-images-local-stack-c0-s5) | Server version **VERIFIED** | https://www.postgresql.org/docs/release/17.11 |

### Not used in C2 (PO, 2026-11-25; C2 plan D1, D2, D8)
Adopting any of these later is a lit change, recorded here.

| Library | Used instead | Notes |
|---|---|---|
| Spring Cloud Vault, spring-vault | `RestClient` inside `egress` | spring-vault 4.0.0 worked in the spike (reported, not re-run: UNVERIFIED) |
| Resilience4j | Retry loop and semaphore | Revisit on a measured need |
| Spring Data JDBC | `JdbcClient` (`spring-boot-starter-jdbc`, already declared) | Revisit on a measured need |
| jqwik | Seeded generators in JUnit | Only once JUnit 6 support is verified |

C2 expects no new runtime dependency. **VS-A1 (TES-65, PO 2026-12-06):** `spring-boot-starter-restclient`, Boot-managed (no version of its own, so no new line and no D12 age question), for the auto-configured `RestClient.Builder` used by `verification.HttpEngineClient` ([ADR-0010](0010-platform-to-engine-channel.md) point 3). Whether Jackson 3 is already on the platform classpath is UNVERIFIED until S2/S7 record it.

## Python plane (resolved in C0-S4, story #4, approved by review)
Versions: `engine/uv.lock` and `engine/pyproject.toml` on the C0-S4 branch (**VERIFIED**, own lockfile). Behaviour and provenance claims cite the installed package files, checked by the Orchestrator and the Code Reviewer on 2026-11-22: Starlette 1.10.0 `starlette/testclient.py` (imports `httpx2` first, warns on `httpx`) and `httpx2-2.16.2.dist-info/METADATA` (github.com/pydantic/httpx2, author Tom Christie). `pyproject.toml` uses `~=` floors at these lines.

The exact constraint strings are in `pyproject.toml`; the column below shows the line each `~=` floor allows.

| Package | Resolved | Line allowed | Notes |
|---|---|---|---|
| Python | 3.13.18 | 3.13 | installed by uv |
| fastapi | 0.165.0 | 0.165.x | pulls `opentelemetry-api` 1.45.2: API only, inert without an SDK; no telemetry is exported. Adding an OTel SDK/exporter is a lit decision. |
| starlette | 1.10.0 | via fastapi | `starlette.testclient` imports `httpx2` first and falls back to `httpx` with a deprecation warning |
| pydantic | 2.14.4 | 2.14.x | |
| pydantic-settings | 2.16.3 | 2.x (`~=2.16`) | |
| pytest | 9.2.0 | 9.x (`~=9.2`) | |
| hypothesis | 6.170.17 | 6.x (`~=6.170`) | |
| ruff | 0.17.6 | `ruff~=0.17.6` = `>=0.17.6, <0.18` (D3) | 0.x minors can change rules; 0.18 is a lit line change |
| pyright | 1.1.414 | 1.1.x per `pyproject.toml` | strict mode; pyright ships rule changes in patch releases, so `uv.lock` is the real pin |
| **httpx2** | 2.16.2 | 2.x (`~=2.16`) | **Required** test client transport for Starlette 1.10. Provenance: PyPI `httpx2`, source github.com/pydantic/httpx2, author Tom Christie. Do not add the legacy `httpx` (it only triggers the deprecated fallback). |
| uvicorn | 0.54.0 (C0-S5) | `uvicorn~=0.54.0` = `>=0.54.0, <0.55` | ASGI server for the engine container (`deploy/local/engine.Dockerfile` CMD); 0.55 is a lit line change |
| **jsonschema** (C1-S2a, TES-41) | 4.26.0 (unchanged at C1-S3) | 4.x (`~=4.26`) | **Dev only** (IR contract tests). Licence MIT, **VERIFIED**: https://pypi.org/project/jsonschema/ |
| **datamodel-code-generator** (C1-S3, TES-48) | 0.101.0 | exact `==0.101.0` | **Dev only.** Exact pin, not `~=`: generated bytes depend on the version, so any bump is a codegen change ([ADR-0006](0006-contract-codegen.md) rules 2 and 7). Licence MIT, **VERIFIED** in ADR-0006 |
| pathspec | 1.1.1 | via datamodel-code-generator | **Dev only.** Licence **MPL-2.0**: **PO exception (2026-11-27)**, accepted because it is dev only, unmodified and in no image ([ADR-0006](0006-contract-codegen.md), Tool licences). Any other non-permissive licence still needs a PO decision |
| attrs | 26.1.0 | via jsonschema | MIT, **VERIFIED**: https://pypi.org/project/attrs/ |
| jsonschema-specifications | 2025.9.1 | via jsonschema | MIT, **VERIFIED**: https://pypi.org/project/jsonschema-specifications/ |
| referencing | 0.37.0 | via jsonschema | MIT, **VERIFIED**: https://pypi.org/project/referencing/ (also imported directly by the contract tests) |
| rpds-py | 2026.9.1 | via referencing | MIT, **VERIFIED** on the PyPI project page (https://pypi.org/project/rpds-py/); the licence of this exact version was not read: **UNVERIFIED** |

## Web plane (UI-2a)
Checked by web search on 2026-11-24 (official pages read through search summaries); lockfile rows added 2026-11-25. No build output has been seen here. Exact library versions live in `web/pnpm-lock.yaml`; UI-2a's hand-back lists them and this table is updated (decision 6). Later stories add their own lines.

| Item | Use | Status | Source |
|---|---|---|---|
| Node.js (build and test only) | **24.22.3** exact (LTS, security release 2026-11-11); line 24.22.x | Release **VERIFIED**; end of life 2028-04-30 | https://nodejs.org/en/blog/release/v24.22.3 · https://github.com/nodejs/release |
| pnpm | **11.28.13** exact (`packageManager`); line 11.28.x. Released 2026-11-17; fixes skipped `minimumReleaseAge` and `trustPolicy` checks, so nothing older. 11.29.0 (2026-11-22) is inside our 7-day wait; npm `latest` is still the 11 line, so not 12 | Release **VERIFIED** | https://github.com/pnpm/pnpm/releases/tag/v11.28.13 · https://pnpm.io/blog/releases/12.0 |
| pnpm 11 on Node 24 | yes: needs Node 22 or newer | **VERIFIED**; the exact 22.13 floor is **UNVERIFIED** (third-party) | https://pnpm.io/blog/releases/11.0 |
| Vite | 8.3.x (8.3.8 is npm `latest`). Vite 8 needs Node 20.19+ or 22.12+ | Node floor **VERIFIED**; the `engines` field of 8.3.8 was not read | https://vite.dev/blog/announcing-vite8 · https://github.com/vitejs/vite/releases |
| Playwright | 1.65.x. Needs the **latest** 22.x, 24.x or 26.x; Windows 11 supported | **VERIFIED** (the page's date is unclear; 1.65 notes agree on 22, 24, 26) | https://playwright.dev/docs/intro · https://playwright.dev/docs/release-notes |
| TypeScript, React, Storybook | 6.0.x · 19.3.x · 10.6.x; resolved **6.0.3 · 19.3.1 · 10.6.7** | Resolved versions **VERIFIED** (branch lockfile) | lockfile |
| ESLint | 10.x; resolved **10.15.0** | **VERIFIED** (branch lockfile). Declares Node `^20.19.0 \|\| ^22.13.0 \|\| >=24` | lockfile |
| @eslint/js | 10.x; resolved **10.0.1** | **VERIFIED** (branch lockfile) | lockfile |
| typescript-eslint | 8.x; resolved **8.73.0** | **VERIFIED** (branch lockfile). Declares Node `>=21.1.0` among others, ESLint `^10.0.0`, TypeScript `<6.1.0`: so TypeScript 6.1 and 7 are blocked | lockfile |
| eslint-plugin-react-hooks | 7.x; resolved **7.1.1** | **VERIFIED** (branch lockfile); accepts ESLint `^10.0.0` | lockfile |
| Prettier | 3.x; resolved **3.10.1** | **VERIFIED** (branch lockfile). A minor can change formatting; `format:check` catches it | lockfile |
| @types/node | **24.x** (must match Node 24.22.3); resolved **24.19.2**; a 25 or 26 major is a lit change | **VERIFIED** (branch `package.json` and lockfile, commit 9105638). Newest 24.x on npm, published 2026-10-09 (checked by the reviewer) | lockfile |
| @types/react | **19.x** (major must match React 19); exact pin and resolved **19.3.0**; a 20 major is a lit change | **VERIFIED** (branch `package.json` and lockfile). Newest on npm **UNVERIFIED** | lockfile |
| @types/react-dom | **19.x** (major must match React 19); exact pin and resolved **19.3.0**; a 20 major is a lit change | **VERIFIED** (branch `package.json` and lockfile). Declares peer `@types/react ^19.3.0`. Newest on npm **UNVERIFIED** | lockfile |
| @vitejs/plugin-react | 6.x; exact pin and resolved **6.3.0** | **VERIFIED** (branch `package.json` and lockfile). Declares Vite `^8.0.0` and Node `^20.19.0 \|\| >=22.12.0`. Newest on npm **UNVERIFIED** | lockfile |
| @axe-core/playwright | 4.x; exact pin and resolved **4.14.0** | **VERIFIED** (branch `package.json` and lockfile). Declares Node `>=22.12.0` and peer `playwright-core >= 1.0.0` (resolved with 1.65.1). Newest on npm **UNVERIFIED** | lockfile |
| @hey-api/openapi-ts (VS-A1, TES-65) | **0.99.0** exact, **dev only**; 0.x, so a minor is a lit line change (decision 4) and generated bytes depend on the version (like datamodel-code-generator). MIT, published 2026-09-30, peer `typescript`. Generates `web/src/api/generated/` from `contracts/api/platform.yaml` | npm facts from the Orchestrator (2026-12-02), not re-read here: **UNVERIFIED** until the lockfile is read. Runtime package: **UNVERIFIED** (VS-A1 plan section 4) | https://www.npmjs.com/package/@hey-api/openapi-ts |
| Storybook and typescript-eslint on Node 24 | n/a | Declared support: typescript-eslint **VERIFIED** (row above); Storybook: its lockfile entry declares no Node range, and a search summary of the Storybook 10 launch post says 24+ (page not read). ui-dev ran `pnpm lint` and `pnpm storybook:build` on Node 24.22.3 with exit 0 (hand-back 2026-11-25, not re-run by the Orchestrator) | lockfile · https://storybook.js.org/blog/storybook-10/ |

"Lockfile" = `web/pnpm-lock.yaml` on the UI-2a branch (`ui-dev-web` worktree, commit 9105638), read on 2026-11-25; not yet merged. Lint and format tools are semver libraries: line = major (decision 4).

- **Local Node 22.17.1:** meets Vite's floor and pnpm's "22 or newer", but not Playwright's "latest 22.x" (22.23.5 on 2026-11-11), and it misses later security releases. Install 24.22.3 before UI-2a.
- **UI-2b:** Playwright 1.65 Docker images ship Node 26, so that image must be given Node 24.22.3, or the difference recorded here.
- Playwright asks for the latest 24.x, so Node security patches should be taken promptly (patch = dark, minor = lit, decision 4).

### UI-3a additions (TES-27, approved by the PO 2026-12-01 with font option B; lit, the PO reads the PR)
The smallest set for tokens, four components, stories in Vitest with axe, one font and one icon set. Drafted by the Architect; versions, licences, dependencies and peer ranges **VERIFIED** with `npm view` by the Orchestrator on 2026-12-01. **Version rule:** newest stable version published **on or before 2026-11-24** (7 days, D12), except Storybook addons, which match `storybook` 10.6.7. Exact pins in `package.json`; later bumps follow decision 4.

| Package | Dev / prod | Pin | Published | Licence | Why |
|---|---|---|---|---|---|
| `tailwindcss` | dev (compiled to static CSS at build) | 4.3.5 (line 4.3, framework) | 2026-11-06 | MIT | D2 |
| `@tailwindcss/vite` | dev | 4.3.5 | 2026-11-06 | MIT | Vite plugin; peer `vite ^5.2.0 \|\| ^6 \|\| ^7 \|\| ^8` (Vite 8 OK) |
| `@base-ui/react` | **prod** | 1.9.0 (line 1.x) | 2026-10-09 | MIT | D2 primitives (Button, `useRender`). Optional peers `date-fns`, `@date-fns/tz` not installed |
| `lucide-react` | **prod** | 1.79.0 (line 1.x) | 2026-11-24 | ISC | The one icon set; no dependencies; tree-shaken per icon |
| `vitest` | dev | 5.1.1 (line 5.1, toolchain; **not 4.1** as first drafted) | 2026-11-18 | MIT | `test:stories` runner; peer `vite ^6.4 \|\| ^7 \|\| ^8` |
| `@vitest/browser-playwright` | dev | 5.1.1 | 2026-11-18 | MIT | Browser provider (real Chromium); brings `@vitest/browser` 5.1.1 |
| `@storybook/addon-vitest` | dev | 10.6.7 (= `storybook`) | — | MIT | Stories as Vitest tests; peer `vitest ^4 \|\| ^5` |
| `@storybook/addon-a11y` | dev | 10.6.7 (= `storybook`) | — | MIT | axe per story; brings `axe-core` (MPL-2.0, already in the lockfile, dev only) |
| `playwright` | dev | 1.65.1 (= `@playwright/test` and the CI image) | 2026-11-13 | Apache-2.0 | Peer of the browser provider |

- **Font (P11, PO decides).** Option A **Selawik** (Microsoft's metric-compatible Segoe UI replacement, SIL OFL 1.1). VERIFIED 2026-12-01 via the GitHub API: the repo has no font files, only `Selawik_Release.zip` as a release asset; the licence **reserves the font name "Selawik"**, so a converted (e.g. woff2) file may not keep the name. We would commit the unmodified TTFs from the zip plus `LICENSE.txt` under `web/src/assets/fonts/` and record their SHA-256 here. Option B **`@fontsource-variable/open-sans` 5.3.0** (OFL-1.1, no dependencies, published 2026-07-19): woff2 via npm with a lockfile integrity hash, prod, +1 package. **PO chose B (2026-12-01).**
- **Skipped (each is a later line here if a story needs it):** `class-variance-authority`, `clsx`, `tailwind-merge` (copied shadcn code is adapted: variants as a plain object, classes joined by hand), `tw-animate-css` and any animation library, `@storybook/addon-docs`, `@vitest/coverage-v8`, `jsdom`/`happy-dom` (browser mode instead), `@testing-library/*`, a second icon set.
- **Install scripts:** `@tailwindcss/oxide` 4.3.5 has no install or postinstall script (native binaries come as optional platform packages), so `allowBuilds` needs no new entry. If pnpm asks for one, stop: that is a lit line.

## Container images (local stack, C0-S5)
Pinned in `deploy/local/`. Digests **VERIFIED**: read from `docker pull` by the Platform engineer on 2026-11-23. Upgrade rule: decision 7.

| Image | Pinned as | Used in |
|---|---|---|
| PostgreSQL | `postgres:17.11@sha256:ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f` | `docker-compose.yml` (`postgres`) |
| Vault (dev mode only) | `hashicorp/vault:1.20.4@sha256:268bb80aa9c6d13d65fcfa05c0c268caca068952240a8087291a6ce0b66e3a10` | `docker-compose.yml` (`vault`) |
| Temurin JDK (build stage) | `eclipse-temurin:25-jdk@sha256:ce2ef9d2d67a68de5e196d4de9d743327c44a10b57fe02ec39f572c652cacfd3` | `platform.Dockerfile` |
| Temurin JRE (runtime) | `eclipse-temurin:25-jre@sha256:4ed132f6832e9804b123e89a849a7b4502756ae64a4ee08ebab939d9d5d0a9fa` | `platform.Dockerfile` |
| Python (build and runtime) | `python:3.13.18-slim@sha256:e48f59cdba69a3cbd9ed2cf0f348d90d45a8d350d98134cf1070bc106ee9ed90` | `engine.Dockerfile` |
| uv (installed in build stage) | `uv==0.13.9` via `pip install` (version pin, no hash) | `engine.Dockerfile`; CI pins the same version in `setup-uv` |
| gitleaks (CI secret scan, C0-S6) | `ghcr.io/gitleaks/gitleaks:v8.30.1@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f` | `ci.yml` (`gitleaks`, full history) |
| Playwright (web CI job, UI-2b) | `mcr.microsoft.com/playwright:v1.65.1-noble@sha256:1507cbfc550a63a6b7396791ca4f00df17beb56342d2447b3f106c306f525579` (multi-arch index) | `ci.yml` (`web`, job container) |

- **Playwright image digest:** checked by the Platform agent (UI-2b) via the anonymous MCR registry API: the SHA-256 of the manifest body equals its `Docker-Content-Digest`. **UNVERIFIED** by `docker pull`; CI run 46474905186 (PR 48) pulled it by this digest and ran every web gate green. The image ships Node 26; the job pins Node 24.22.3 with `setup-node`.

## CI actions (C0-S6)
Pinned in `.github/workflows/ci.yml`. SHAs **VERIFIED**: read with `git ls-remote` by the Platform engineer on 2026-11-23 (peeled SHAs for annotated tags). Upgrade rule: decision 8.

| Action | Tag | Pinned SHA | Used in job |
|---|---|---|---|
| `actions/checkout` | v7.0.1 | `3d3c42e5aac5ba805825da76410c181273ba90b1` | all |
| `actions/setup-java` | v6.3.0 | `d1374f8ac74474200d16ef8ecee22c7ae7a51880` | `platform` |
| `gradle/actions/setup-gradle` | v6.4.1 | `8da46b539cd8fe6ab27ca75128919a18d757604c` | `platform` |
| `astral-sh/setup-uv` | v10.4.0 | `1db35dd8eee11c5894872e0b383ae6c406cf738d` | `engine` |
| `google/osv-scanner-action/osv-scanner-action` | v2.7.1 | `32d3cd482bdadfb38b186c0ad1b031902d55d932` | `osv-scan` |
| `actions/setup-node` | v7.1.0 | `949feb2413d6458794dcd2491c4babbbce0c15c1` | `web` (installs Node 24.22.3 inside the Playwright image) |
| `actions/upload-artifact` | v7.0.2 | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` | `web` (uploads `web-visual-output` when the visual step fails; kept 3 days) |

- **`setup-node` and `upload-artifact` SHAs (UI-2b):** **VERIFIED** with `git ls-remote` by the Orchestrator on 2026-11-30 (lightweight tags `v7.1.0`, `v7.0.2`); both ran in CI run 46474905186 (PR 48).
- **Accepted risk:** pnpm comes from Corepack via `packageManager` in `web/package.json`, which pins the version but carries **no integrity hash**.
- gitleaks runs as a digest-pinned image (see Container images), not `gitleaks-action`: the action scanned only first-parent PR ranges and fetched an unchecked binary (C0-S6 review).
- **Accepted risk:** the OSV action's `action.yml` (pinned by SHA) runs `ghcr.io/google/osv-scanner-action:v2.7.1` by tag, not digest.
- OSV-Scanner covers `engine/uv.lock` and, from UI-2b, `web/pnpm-lock.yaml`; the platform is not scanned until Gradle gets a lockfile (follow-up).
- **Accepted risk:** OSV ignores **GHSA-g3hv-75wg-m249** (medium; `minimatch` 10.2.6 via `glob@13.0.7` via Storybook's docgen plugin `@joshwooding/vite-plugin-react-docgen-typescript` 0.7.0; dev-only, never shipped) until **2027-01-31**, via `scripts/osv-scanner.toml` passed with `--config=`. No fix: minimatch 11 makes glob 13 silently match nothing, there is no patched 10.x, Storybook 10.6.x requires the plugin at `^0.7.0`, and plugin 0.9.1 drops glob but is outside that range. Revisit when Storybook allows plugin `>=0.9` or on expiry. `ignoreUntil` is deprecated in osv-scanner v2.7.1 (new name `effectiveUntil`), and the ignore ends at the start of that date. PO accepted 2026-11-30 (PR 48).
- **Accepted risk:** OSV ignores **GHSA-qxr8-q827-836c** (medium; `glob` 13.0.7 `ignore` patterns lack the brace-expansion limit; same dev-only Storybook docgen path as above) until **2027-01-31**, via `scripts/osv-scanner.toml`. No fix in range: the fix is glob 14.0.6 and the plugin needs `^13`; we pass no `ignore` patterns from input. PO accepted 2026-12-01.
- **D12 exception (ADR-0005 rule 10):** `cross-spawn` **7.1.0** (published 2026-11-28) for **GHSA-ghv9-86vm-4v8m** (critical: command injection on Windows when spawning batch files; dev only, via `eslint`), PO approved 2026-12-01. Set by `overrides` + `minimumReleaseAgeExclude` in `web/pnpm-workspace.yaml`; remove both once 7.1.0 is 7 days old (2026-12-05). **Ended 2026-12-06:** exclude removed and override moved to 7.1.1 (next line).
- **Accepted risk:** OSV ignores **GHSA-c6wh-w8c3-cv3g** (medium; `glob` 13.0.7; same dev-only Storybook docgen path as GHSA-qxr8-q827-836c) until **2027-01-05**, via `scripts/osv-scanner.toml`. No fix in range: the fix is glob 14.0.6 and the plugin needs `^13`; we pass only our own fixed glob patterns. PO accepted 2026-12-06.
- **Accepted risk:** OSV ignores **GHSA-c859-jr93-m5j4** (medium; `minimatch` 10.2.6 `escape()` output can match more or less than the literal input; same dev-only Storybook docgen path as GHSA-g3hv-75wg-m249) until **2027-01-05**, via `scripts/osv-scanner.toml`. No fix in range: the fix is minimatch 11.0.8 and glob 13 breaks on minimatch 11; we never call `minimatch.escape()`. PO accepted 2026-12-06.
- **D12 exception (ADR-0005 rule 10):** `minimatch` **11.0.10** (published 2026-11-30) for **GHSA-3924-r96c-gp9w** (low; dev only, via `eslint` and `typescript-eslint`), PO approved 2026-12-06. Set by `overrides` (`minimatch@^11`) + `minimumReleaseAgeExclude` in `web/pnpm-workspace.yaml`; remove the exclude once 11.0.10 is 7 days old (2026-12-07). The same file moves the `cross-spawn` override to **7.1.1** (GHSA-w3gc-668g-rf8f, high; 8 days old, so no exception) and drops the expired 7.1.0 exclude; minimatch 10.2.6 stays for glob 13.

## Spring Boot 4 test APIs (for QA and devs)
Boot 4 split test support into per-technology modules with matching `-test` starters (e.g. `spring-boot-starter-webmvc` + `spring-boot-starter-webmvc-test`); several Boot 3 test imports no longer compile. Rows were checked against 4.0/4.1 docs; C0-S3 (Boot 4.2.0) confirmed `@ServiceConnection` and the `local.server.port` property.

**Recommended for new tests:** `@SpringBootTest(webEnvironment = RANDOM_PORT)` + `@AutoConfigureRestTestClient`, inject `RestTestClient`. **C0-S3 as written by QA** uses the JDK's `java.net.http.HttpClient` with the `local.server.port` property, which avoids the Boot test-client modules entirely; that is acceptable and stays as is.

| API | Boot 4 location | Module / starter | Status | Source |
|---|---|---|---|---|
| Per-technology test starters | `spring-boot-starter-<tech>-test`; `spring-boot-starter-test-classic` is a deprecated bridge, do not use | n/a | **VERIFIED** | https://spring.io/blog/2025/10/28/modularizing-spring-boot |
| `@SpringBootTest(webEnvironment = RANDOM_PORT)` | `org.springframework.boot.test.context.SpringBootTest`; RANDOM_PORT starts a real server, default does not | `spring-boot-test` | Behaviour **VERIFIED**; package **UNVERIFIED** (expected unchanged) | https://docs.spring.io/spring-boot/4.0/reference/testing/spring-boot-applications.html |
| `@AutoConfigureRestTestClient` | `org.springframework.boot.resttestclient.autoconfigure` | `spring-boot-resttestclient` | **VERIFIED** | https://docs.spring.io/spring-boot/api/java/org/springframework/boot/resttestclient/autoconfigure/AutoConfigureRestTestClient.html |
| `RestTestClient` | expected `org.springframework.test.web.servlet.client.RestTestClient` (Spring Framework 7) | `spring-test` | **UNVERIFIED** | https://docs.spring.io/spring-boot/4.1/reference/testing/test-utilities.html |
| `TestRestTemplate` | `org.springframework.boot.resttestclient.TestRestTemplate`; not auto-configured: add `@AutoConfigureTestRestTemplate` | `spring-boot-resttestclient` | Module **VERIFIED**; packages **UNVERIFIED** (OpenRewrite) | https://docs.spring.io/spring-boot/4.0/appendix/auto-configuration-classes/spring-boot-resttestclient.html |
| `local.server.port` property | `@Value("${local.server.port}")` (property name unchanged) | core | **VERIFIED** (QA's `HealthEndpointIT` green on Boot 4.2.0 in C0-S3) | C0-S3 tests branch |
| `@LocalServerPort` | reportedly `org.springframework.boot.web.server.test.LocalServerPort` | web-server test support | **UNVERIFIED** (Spring team slides only) | https://mhalbritter.github.io/slides/2025-12%20New%20features%20in%20Spring%20Boot%204.pdf |
| `@AutoConfigureMockMvc` | reportedly `org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc`; must be added explicitly with `@SpringBootTest` | `spring-boot-webmvc-test` | Module **VERIFIED**; annotation package **UNVERIFIED** (appendix lists the package's auto-configurations, the annotation path is from OpenRewrite) | https://docs.spring.io/spring-boot/4.0/appendix/test-auto-configuration/slices.html |
| `@ServiceConnection` | `org.springframework.boot.testcontainers.service.connection.ServiceConnection` (unchanged) | `spring-boot-testcontainers` | **VERIFIED** (docs + compiled and ran on 4.2.0 in C0-S3) | https://docs.spring.io/spring-boot/4.1/reference/testing/testcontainers.html |

If an import in a QA test is wrong for the resolved Boot version, the dev may change **only that import line**, keeping the simple name, and lists it as `old.FQN -> new.FQN` ([CLAUDE.md, Test ownership](../../CLAUDE.md#test-ownership)); this table is then amended.

## Consequences
- **Positive:** both planes start on current GA lines; Boot's BOM keeps Testcontainers, Flyway and JUnit consistent; the engine is fully pinned and reproducible.
- **Negative:** Boot 4.2.0 and Modulith 2.2.0 are three days old; early patch releases are likely (dark if CI green). Several Java lines stay UNVERIFIED until C0-S3 resolves them.
- **Risks:**
  - **jqwik on JUnit Platform 6:** compatibility unconfirmed. If the engine fails to load, the S3 dev stops and reports; options are a compatible jqwik release, or deferring Java property tests (Hypothesis covers C0's property criterion). Do not downgrade JUnit. **2026-11-25 (C2 D8):** C2 uses seeded JUnit generators instead.
  - **Flyway + JDK 25:** an issue reported a failure with Flyway 11.15 + Boot 4 + JDK 25 (https://github.com/flyway/flyway/issues/4165, resolution UNVERIFIED). C0-S3 test 3 covers it.
  - **httpx2** is a young renamed package; track its releases alongside Starlette's.

## Alternatives considered
| Option | Why not |
|---|---|
| Spring Boot 4.1.x + Modulith 2.1.x | Rejected by the PO (D2): starting a new project one line behind means an early lit upgrade for no benefit. |
| ruff 0.16.x | Superseded by D3; 0.17.6 is what the engine resolved and passes the gates. |
| Legacy `httpx` for the test client | Starlette 1.10 treats it as a deprecated fallback. |
| Pin every library explicitly, overriding Boot's BOM | More drift and conflict risk; only for documented exceptions. |

## Verification
- CI and local gates run on the pinned versions (`uv lock --check`, `uv run --locked`, Gradle build); OSV-Scanner (C0-S6) flags vulnerable versions in `engine/uv.lock`.
- C0-S3 hand-back lists resolved Java-plane versions; the Architect flips the UNVERIFIED rows.

## Revisit when
A component starts, Boot 4.3 or Modulith 2.3 is GA, or a pinned line gets a security advisory.
