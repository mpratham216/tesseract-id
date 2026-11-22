# ADR-0004: Baseline versions for C0 and Spring Boot 4 test APIs

- **Status:** Proposed (becomes Accepted when the Product Owner approves C0-S1; amended by C0-S3/S4 with resolved versions)
- **Date:** 2026-11-22
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [C0-S1] https://github.com/mpratham216/tesseract-id/issues/1 · [C0 plan](../plans/C0-foundations.md)
- **Lit:** yes (library choices are hard to reverse)

## Context
C0 sets up both planes on new major lines (Java 25, Spring Boot 4, Spring Framework 7, JUnit 6, Testcontainers 2). Several libraries moved packages or artifacts in these majors, and agents' training data mostly predates them. Guessed versions or imports would make QA's tests-first step fail for the wrong reason. The C0 plan says: if something lags, we pin in an ADR rather than downgrade silently.

Method: web search on 2026-11-22. **VERIFIED** = confirmed on an official project page (URL given). **UNVERIFIED** = only secondary sources, conflicting sources, or not found. Search snippets can be stale, so the S3/S4 devs must confirm by resolving dependencies.

## Decision
1. We choose **release lines**, not exact patches, in this ADR. Exact versions live in the build files and lockfiles (`platform/` Gradle build, `engine/uv.lock`).
2. **Spring Boot 4.1.x** (latest 4.1 patch at C0-S3). Not 4.0.x (older line), not 4.2 (not GA on 2026-11-22). Where Boot manages a dependency's version (Testcontainers, Flyway, JUnit, AssertJ), **use the Boot-managed version** and do not override it without an ADR amendment.
3. Python libraries use compatible-release floors in `pyproject.toml`; `uv.lock` pins exact versions.
4. **Upgrades:** patch bumps with green CI are dark. Minor or major line changes (e.g. Boot 4.1 -> 4.2, ruff 0.16 -> 0.17) are lit and happen at the start of a component, recorded here.
5. **C0-S3 and C0-S4 hand-backs must list the resolved versions** (`.\gradlew.bat dependencies --configuration testRuntimeClasspath` tail; `uv tree` or `uv.lock` excerpt). The Architect then flips UNVERIFIED lines to VERIFIED.

## Java plane
| Item | Line to use | Status | Source |
|---|---|---|---|
| JDK | Temurin 25 (25.0.5 installed), Gradle toolchain 25 | **VERIFIED** (installed per C0 plan) | [C0 plan](../plans/C0-foundations.md) |
| Spring Boot | 4.1.x; 4.1.0 GA 2026-06-10 | **VERIFIED** | https://spring.io/blog/2026/06/10/spring-boot-4/ |
| Spring Boot latest 4.1 patch | 4.1.2 (seen in docs banner) | **UNVERIFIED** | docs.spring.io version banner seen in search results (page not pinned down) |
| Spring Boot 4.2 | Not GA: M1 2026-08-20, M2 2026-09-25, RC1 reported Oct 2026 | **VERIFIED** (milestones) / GA status **UNVERIFIED** | https://spring.io/blog/2026/09/25/spring-boot-4-2-0-M2-available-now/ |
| Boot 4.1 supports Java 25 (Java 17 minimum) | yes | **VERIFIED** (page seen was a 4.1 milestone build) | https://docs.spring.io/spring-boot/4.1/system-requirements.html |
| Boot 4.x supports Gradle 8.14+ and 9.x | yes | **VERIFIED** (4.1 snapshot docs) | https://docs.spring.io/spring-boot/4.1-SNAPSHOT/installing.html |
| Spring Modulith | 2.1.x (2.1 GA 2026-06-11; 2.1.1 on 2026-08-26). 2.x is the Boot 4 line | **VERIFIED** | https://spring.io/blog/2026/06/11/spring-modulith-2-1-ga-2-0-7-and-1-4-12-released/ · https://spring.io/blog/2026/08/26/spring-modulith-2-2-m1-2-1-1-2-0-8-and-1-4-13-released/ |
| Modulith 2.1 pairs with Boot 4.1 | expected (2.1 RC built on Boot 4.1 M4) | **UNVERIFIED** for GA | https://spring.io/blog/2026/04/24/spring-modulith-2-1-rc1-2-0-6-and-1-4-11-released/ |
| Gradle | 9.9.x wrapper (9.9.1 released 2026-11-10); Java 25 supported since 9.1.0 | **VERIFIED** | https://docs.gradle.org/9.9.1/release-notes.html · https://docs.gradle.org/9.1.0/release-notes.html |
| JUnit | JUnit 6 (Jupiter/Platform share one version; 6.1.x stable). Use Boot-managed | **VERIFIED** (JUnit 6 exists) / Boot 4 uses JUnit 6 **UNVERIFIED** | https://docs.junit.org/6.1.0/release-notes/ |
| Testcontainers | 2.0.x, Boot-managed. Artifacts renamed with `testcontainers-` prefix (`org.testcontainers:testcontainers-postgresql`); container classes moved (`org.testcontainers.postgresql.PostgreSQLContainer`); no JUnit 4 support | **UNVERIFIED** (OpenRewrite recipe + release notes mirrors, not the official changelog) | https://docs.openrewrite.org/recipes/java/testing/testcontainers/testcontainers2migration |
| ArchUnit | 1.4.1+ supports Java 25; 1.5.0 adds `archunit-junit6` and Java 27. Prefer 1.5.x with `archunit-junit6` if on Maven Central, else 1.4.2 + `archunit-junit5` | Java 25 support **VERIFIED**; 1.5.0 availability **UNVERIFIED** | https://newreleases.io/project/github/TNG/ArchUnit/release/v1.4.1 · https://newreleases.io/project/github/TNG/ArchUnit/release/v1.5.0 |
| jqwik | 1.10.x (user guide "current" is 1.10.1) | **VERIFIED** version / **JUnit Platform 6 compatibility UNVERIFIED** (risk, see below) | https://jqwik.net/docs/current/user-guide |
| Spotless Gradle plugin | plugin id `com.diffplug.spotless`, 8.x (requires Gradle 7.3+, Java 17+); latest 8.10.x reported | 8.x **VERIFIED**; exact latest **UNVERIFIED** | https://plugins.gradle.org/plugin/com.diffplug.spotless |
| Flyway | Boot-managed (reported: Flyway 12.x under Boot 4.1). Needs Boot's `spring-boot-flyway` module (or its starter) **and** `org.flywaydb:flyway-database-postgresql` | Module requirement **VERIFIED**; Flyway major under 4.1 **UNVERIFIED** | https://docs.spring.io/spring-boot/4.1/how-to/data-initialization.html · https://docs.spring.io/spring-boot/4.0/appendix/auto-configuration-classes/spring-boot-flyway.html |
| PostgreSQL | 17 (17.11 released 2026-08-13; 17.12 exists). Image `postgres:17`, pinned by digest in compose (C0-S5) | Server version **VERIFIED**; Docker tag contents **UNVERIFIED** | https://www.postgresql.org/docs/release/17.11 |

## Python plane
| Item | Line to use | Status | Source |
|---|---|---|---|
| Python | 3.13 via uv (uv 0.13.9 installed) | **VERIFIED** (installed per C0 plan) | [C0 plan](../plans/C0-foundations.md) |
| FastAPI | 0.16x (0.163.0, 2026-11-14); supports Python 3.13 | **VERIFIED** | https://fastapi.tiangolo.com/release-notes/ |
| Pydantic | v2, 2.14.x (2.14 announced 2026-10-08; 2.14.2/2.14.3 carry security fixes, so floor at the latest 2.14 patch) | 2.14 **VERIFIED**; latest patch **UNVERIFIED** | https://pydantic.dev/articles/pydantic-v2-14-release.md |
| pydantic-settings | 2.x (2.15.0 reported newest) | **UNVERIFIED** (distro packages only) | https://pypi.python.org/pypi/pydantic-settings |
| pytest | 9.x (9.1.1, 2026-06-19; 9.2.0 reported 2026-10-27) | 9.1.1 **VERIFIED**; 9.2.0 **UNVERIFIED** | https://docs.pytest.org/en/stable/announce/release-9.1.1.html |
| Hypothesis | 6.x (6.161.x on PyPI) | **VERIFIED** line; latest patch **UNVERIFIED** | https://pypi.org/project/hypothesis/6.161.8/ |
| ruff | 0.16.x (0.16.4, 2026-08-20); 0.x minors may change rules, so pin `~=0.16` | **VERIFIED** (newer may exist) | https://github.com/astral-sh/ruff/releases |
| pyright | 1.1.4xx (1.1.411 reported); strict mode | **UNVERIFIED** | https://github.com/microsoft/pyright/releases |
| httpx | 0.28.x (0.28.1). 1.0 only as dev pre-release. **Do not** add `httpx2`, a different, renamed package | **UNVERIFIED** (mirrors only) | https://simple-repository.app.cern.ch/project/httpx |

## Spring Boot 4 test APIs (for QA and devs)
Boot 4 split auto-configuration and test support into per-technology modules with matching `-test` starters (e.g. `spring-boot-starter-webmvc` + `spring-boot-starter-webmvc-test`). Boot 3 imports for several test annotations no longer compile. **Recommended pattern for C0-S3 test 1:** `@SpringBootTest(webEnvironment = RANDOM_PORT)` + `@AutoConfigureRestTestClient`, inject `RestTestClient`. No port injection needed.

| API | Boot 4 location | Module / starter | Status | Source |
|---|---|---|---|---|
| Per-technology test starters | `spring-boot-starter-<tech>-test`; `spring-boot-starter-test-classic` is a deprecated bridge, do not use | n/a | **VERIFIED** | https://spring.io/blog/2025/10/28/modularizing-spring-boot |
| `@SpringBootTest(webEnvironment = RANDOM_PORT)` | `org.springframework.boot.test.context.SpringBootTest` (unchanged from Boot 3); RANDOM_PORT starts a real server; default does not | `spring-boot-test` | Behaviour **VERIFIED**; package **UNVERIFIED** (expected unchanged) | https://docs.spring.io/spring-boot/4.0/reference/testing/spring-boot-applications.html |
| `@AutoConfigureRestTestClient` | `org.springframework.boot.resttestclient.autoconfigure` | `spring-boot-resttestclient` | **VERIFIED** | https://docs.spring.io/spring-boot/api/java/org/springframework/boot/resttestclient/autoconfigure/AutoConfigureRestTestClient.html |
| `RestTestClient` (the client itself) | Spring Framework 7, expected `org.springframework.test.web.servlet.client.RestTestClient` | `spring-test` | **UNVERIFIED** | https://docs.spring.io/spring-boot/4.1/reference/testing/test-utilities.html |
| `TestRestTemplate` | `org.springframework.boot.resttestclient.TestRestTemplate`; **no longer auto-configured**: add `@AutoConfigureTestRestTemplate` (`org.springframework.boot.resttestclient.autoconfigure`). Being superseded by `RestTestClient` | `spring-boot-resttestclient` | Module **VERIFIED**; packages **UNVERIFIED** (OpenRewrite recipe) | https://docs.spring.io/spring-boot/4.0/appendix/auto-configuration-classes/spring-boot-resttestclient.html · https://docs.openrewrite.org/recipes/java/spring/boot4/addautoconfiguretestresttemplate |
| `@LocalServerPort` | `org.springframework.boot.web.server.test.LocalServerPort` (was `org.springframework.boot.test.web.server`) | expected in the web-server test support | **UNVERIFIED** (Spring team slides only; API-doc search returned the Boot 3 path) | https://mhalbritter.github.io/slides/2025-12%20New%20features%20in%20Spring%20Boot%204.pdf |
| `@AutoConfigureMockMvc` | `org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc`; must be added explicitly with `@SpringBootTest` | `spring-boot-webmvc-test` / `spring-boot-starter-webmvc-test` | **VERIFIED** (module and package family in Boot 4.0 slice appendix) | https://docs.spring.io/spring-boot/4.0/appendix/test-auto-configuration/slices.html · https://docs.openrewrite.org/recipes/java/spring/boot4/addautoconfiguremockmvc-community-edition |
| `@ServiceConnection` | `org.springframework.boot.testcontainers.service.connection.ServiceConnection` (unchanged) | `spring-boot-testcontainers` | **VERIFIED** (Boot 4.1 docs) | https://docs.spring.io/spring-boot/4.1/reference/testing/testcontainers.html |

If an import in a QA test turns out wrong for the resolved Boot version, the dev may fix **only that import** and must flag it (CLAUDE.md, "Test ownership"); then this table is amended.

## Consequences
- **Positive:** QA and devs start from known-good coordinates; Boot's BOM keeps Testcontainers, Flyway and JUnit consistent.
- **Negative:** several lines are still UNVERIFIED and will be confirmed only when S3/S4 resolve dependencies; Boot 4.2 will likely go GA soon after C0, creating an early upgrade decision.
- **Risks:**
  - **jqwik on JUnit Platform 6:** no source confirms compatibility. If the jqwik engine fails to load, the S3 dev stops and reports; options are a jqwik release that supports Platform 6, or deferring Java property tests (Hypothesis covers C0's property-test criterion). Do not downgrade JUnit.
  - **Flyway + JDK 25:** a Flyway issue reported a problem with Flyway 11.15 + Boot 4 + JDK 25 (https://github.com/flyway/flyway/issues/4165, resolution UNVERIFIED). Boot 4.1's managed Flyway should be checked by C0-S3 test 3.
  - **Spring Boot 4.0 OSS support** reportedly ends 2026-12-31 (UNVERIFIED, third-party source); another reason to start on 4.1.

## Alternatives considered
| Option | Why not |
|---|---|
| Spring Boot 4.2 RC | Not GA; RCs are not a foundation. Revisit at the start of C1 or C2 if 4.2 is GA. |
| Spring Boot 4.0.x | Older line with a shorter remaining support window; no benefit. |
| Pin every library explicitly, overriding Boot's BOM | More version drift and conflict risk; only for documented exceptions. |

## Verification
- C0-S3/S4 hand-backs include resolved dependency versions; the Architect amends this ADR.
- CI runs on the pinned versions; dependency review (C0-S6) flags new vulnerable versions.

## Revisit when
Spring Boot 4.2 is GA, a component starts, or a pinned line gets a security advisory.
