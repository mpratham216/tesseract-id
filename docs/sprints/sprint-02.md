# Sprint 02: weekly demo report

*Week 29 Nov to 6 Dec 2026 · demo Saturday 6 Dec, 2:00 PM IST · written by the Project Manager (scheduled run, Claude Opus 5.5)*

**Headline:** 6 PRs merged into `main`. **C1 Identity IR is closed** (TES-53), the web console has its skeleton and its own CI job, and the M1 research (TES-70..72) is done. All work stopped on **2 Dec**: nothing was committed from 3 to 6 Dec. **9 open PRs, and all of them wait on the Product Owner.** Greptile is still out of credits, so every PR used the backup reviewer.

**Sources and limits of this report**
- Git history (all branches, last 7 days), GitHub PRs, PR comments and CI checks, Linear team TES (issues updated in the last 7 days).
- **The local stack was not run** in this scheduled session. "Can be shown" items point to CI runs.
- `docs/sprints/` is not on `main` yet: the sprint-01 report is still open as [PR #43](https://github.com/mpratham216/tesseract-id/pull/43). This file is numbered 02 after it.

## 1. Demo run-through (per agent)

### Architect (Opus)
- **UI-P1 frontend plan and ADR-0005** (TES-20): [PR #39](https://github.com/mpratham216/tesseract-id/pull/39), merged 30 Nov after the PO's read.
- **C1-S7 docs state D1** (TES-53): delivery-plan C1 row, ADR-0001 and Greptile rule 6 ([PR #51](https://github.com/mpratham216/tesseract-id/pull/51), merged 1 Dec).
- **UI-3a dependency rows**: ADR-0004 / ADR-0005 budget 16, Open Sans (`4ceec4d`, `aa22bd9`, `940ec90`), on [PR #52](https://github.com/mpratham216/tesseract-id/pull/52).
- **Vertical slices (AFK / HITL)**: CLAUDE.md and agent files, QA works TDD ([PR #53](https://github.com/mpratham216/tesseract-id/pull/53), open).
- **VS-A1 plan** (TES-65): plan, ADR-0010 platform-to-engine channel, engine and platform OpenAPI ([PR #55](https://github.com/mpratham216/tesseract-id/pull/55), open). PO answers applied in `1a9c40e` (thinner cut, 4 MiB cap, Hey API, vite proxy, no engine auth until C16).

### UI designer (Opus)
- **TES-19 console designs**: round 14b, round tower mark, quiet neutral palette with one warm accent (`e1c3bda`). PO picked option A, "Inside out" (`d34d8ac`). Branch `tes-19-console-designs` has no PR yet.

### QA (Sonnet)
- Failing tests first for **C1-S5** (`f7530e5`), **UI-2b** (`ca75b78`), **UI-3a** (`8d14745`).
- Linux visual baselines from the pinned image: UI-2b (`2fdbe6e`, CI run 46472531398) and UI-3a (`b350bcb`, CI run 46613847620).
- **C1-S7 CI proof:** a deliberately broken golden went red in CI ([PR #49](https://github.com/mpratham216/tesseract-id/pull/49), closed unmerged as planned).

### Java dev (Sonnet)
- **C1-S5** Java IR records for policy, auth, domain, device, sign-in, verdict (TES-51): [PR #47](https://github.com/mpratham216/tesseract-id/pull/47), merged 30 Nov.

### UI dev (Sonnet)
- **UI-2a console skeleton** (TES-23): [PR #24](https://github.com/mpratham216/tesseract-id/pull/24), merged 30 Nov. The HTML-sink lint rule now matches `srcdoc` in any case (`ad5435a`).
- **UI-3a tokens, Button, Badge, VerdictBadge, Panel** (TES-27): `76847a7` on [PR #52](https://github.com/mpratham216/tesseract-id/pull/52), open.

### Python dev (Sonnet)
- No commits this week.

### Platform (Sonnet)
- **UI-2b web CI job**, dependency budget and visual tests (TES-26): [PR #48](https://github.com/mpratham216/tesseract-id/pull/48), merged 30 Nov.
- **CI stack job**: runs the compose stack and the `tests/e2e` stack test ([PR #54](https://github.com/mpratham216/tesseract-id/pull/54), open; its `stack` check passes).

### Researcher (Sonnet, Wayfinder)
- **TES-70** Graph read surface for M1, **TES-71** CA evaluation semantics, **TES-72** sign-in log vs CA inputs. Done in Linear, but the three branches (`research/*`) have **no PR**, so the docs are not on `main`.

### Project Manager (Sonnet / this run Opus)
- Wayfinder M1 map **TES-68** with tickets TES-69..78, and VS-A1..A3 stories (TES-65..67) in C2 Wormhole core, all in Backlog.
- Sprint-01 report ([PR #43](https://github.com/mpratham216/tesseract-id/pull/43), still open).

### Orchestrator (Opus)
- Ran the backup `/code-review` on every PR (Greptile out of credits) and posted the findings; OSV chore [PR #50](https://github.com/mpratham216/tesseract-id/pull/50) (cross-spawn 7.1.0 as a D12 exception, glob accepted risk), merged 1 Dec.

### Code Reviewer (Opus) and Greptile
- See section 5.

**Can be shown:** `main` CI is green on the last 3 merges (PRs #51, #50, #48). The web job, visual baselines and the new stack job all run in CI.

## 2. Done this week (Definition of Done met, merged)
| Story | PR | Lit/Dark |
|---|---|---|
| TES-20 UI-P1 frontend plan, ADR-0005 | [#39](https://github.com/mpratham216/tesseract-id/pull/39) | Lit |
| TES-23 UI-2a console skeleton | [#24](https://github.com/mpratham216/tesseract-id/pull/24) | Lit |
| TES-51 C1-S5 Java IR records | [#47](https://github.com/mpratham216/tesseract-id/pull/47) | Dark |
| TES-26 UI-2b web CI job | [#48](https://github.com/mpratham216/tesseract-id/pull/48) | Lit |
| TES-53 C1-S7 CI proof, docs, close C1 | [#51](https://github.com/mpratham216/tesseract-id/pull/51) | Lit |
| chore: OSV cross-spawn / glob | [#50](https://github.com/mpratham216/tesseract-id/pull/50) | Lit (D12) |

Also Done in Linear without a merged PR: TES-70, TES-71, TES-72 (research).

## 3. Carried over and blocked
**Carried over (open, review done, waiting to merge):**
- TES-27 UI-3a: [PR #52](https://github.com/mpratham216/tesseract-id/pull/52) (In Progress in Linear).
- TES-65 VS-A1 plan: [PR #55](https://github.com/mpratham216/tesseract-id/pull/55).
- Vertical slices process change: [PR #53](https://github.com/mpratham216/tesseract-id/pull/53).
- CI stack job: [PR #54](https://github.com/mpratham216/tesseract-id/pull/54).
- From last week, untouched since 27-28 Nov: TES-61 C1-S4c plan [PR #38](https://github.com/mpratham216/tesseract-id/pull/38), TES-59 C2-S2d plan [PR #44](https://github.com/mpratham216/tesseract-id/pull/44), sprint-01 report [PR #43](https://github.com/mpratham216/tesseract-id/pull/43).

**Blocked:**
- PRs #52, #53, #55: **`osv-scan` is red.** Likely the new advisory GHSA-c859-jr93-m5j4 (dev-only Storybook path); the accept-risk commit `e9796aa` sits on PR #54. Cause **UNVERIFIED** (CI log not read). Merge #54 first, then re-run CI on the others.
- VS-A1 implementation waits on the plan (PR #55) merge.
- TES-69 (Entra dev tenant) needs the PO; the M1 decisions TES-73..77 need grilling with the PO.

## 4. Waiting on the Product Owner
1. **PR #55 VS-A1 plan + ADR-0010 + OpenAPI:** lit and same-model, PO read mandatory. Two UNVERIFIED items remain (Boot 4.2 test slice for test 9, draw.io update).
2. **PR #53 vertical slices:** changes `CLAUDE.md` and agent files, lit, same-model.
3. **PR #52 UI-3a:** lit (VerdictBadge renders a verdict, CI and dependency lines). code-reviewer APPROVE.
4. **PR #54 CI stack job:** lit (CI config) and carries a GHSA acceptance for 30 days.
5. **PR #38 (TES-61) and PR #44 (TES-59) plans:** waiting since 27-28 Nov.
6. **PR #43 sprint-01 report** and this report.
7. **TES-19 design pick** is recorded; decide if it gets a PR.
8. **Research docs TES-70..72:** decide whether to open PRs so they land on `main`.
9. **Wayfinder grilling** TES-73..78 and getting the Entra dev tenant (TES-69).

## 5. Quality
| PR | code-reviewer (Opus) | Greptile / backup | CI |
|---|---|---|---|
| #24 UI-2a | REQUEST_CHANGES twice, then APPROVE (f53d9ba) | Backup: 5 agreed findings fixed, round 2 no findings | green |
| #39 UI-P1 | APPROVE, human review required | Backup: 2 findings fixed | green |
| #47 C1-S5 | not seen in the thread (**UNVERIFIED**) | Backup medium: no findings | green |
| #48 UI-2b | not seen in the thread (**UNVERIFIED**) | Backup high: 4 nits, no blocker | green |
| #50 OSV chore | APPROVE | Backup high, PO read (same-model) | green |
| #51 C1-S7 | APPROVE on re-check | Backup high | green |
| #52 UI-3a | APPROVE (a339a64) | Backup high: 6 nits, no blocker | **osv-scan red** |
| #53 slices | findings 1-9 fixed; re-verdict **UNVERIFIED** | Backup medium: 5 findings fixed | **osv-scan red** |
| #54 stack job | not seen (**UNVERIFIED**) | Backup high: nits, no blocker | green (incl. `stack`) |
| #55 VS-A1 plan | 1 nit fixed; final verdict **UNVERIFIED** | Backup high: 6 findings fixed | **osv-scan red** |

- **Greptile:** no review this week (out of credits since 26 Nov). No confidence scores.
- `main` stayed green all week.

## 6. Risks
- **Stalled week:** no commits after 2 Dec, and 9 PRs queue on one person. The review queue is now the bottleneck.
- **Greptile still out of credits:** most reviewers are on Opus, so same-model PRs all need the PO read.
- **New dependency advisories** keep turning `osv-scan` red on open PRs (3 accepted risks in 7 days).
- **Research not on `main`:** TES-70..72 are Done in Linear but live only on branches.
- **Old plan PRs** (#38, #44) drift further from `main` each week.

## 7. Next week's goals (max 2 dev stories in flight)
1. **Clear the PO queue:** merge #54 first (fixes osv-scan), then #52, #53, #55, and decide #38, #44, #43.
2. **VS-A1 echo end to end** (TES-65): QA writes failing tests, then dev (one story in flight). Lit, PO read.
3. **UI-3b data components** (TES-28, start approved 25 Nov, dark) as the second dev story, once #52 merges.
4. **Wayfinder grilling** with the PO: TES-73 (Graph app identity), TES-76 (CA evaluator scope), TES-77 (accuracy X%), then TES-78 (cut M1 slices).
5. **Land the research docs** TES-70..72 on `main` via PRs.
6. **Start TES-69:** the PO gets an Entra dev tenant with CA and sign-in logs.

Lit gates for the PO next week: every PR above, the VS-A1 code (lit), and the M1 decisions.
