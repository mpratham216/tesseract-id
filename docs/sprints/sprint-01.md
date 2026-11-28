# Sprint 01: weekly demo report

*Week 21 Nov to 28 Nov 2026 · demo Saturday 28 Nov, 2:00 PM IST · written by the Project Manager (scheduled run, Claude Opus 5.5)*

**Headline:** 28 PRs merged into `main` this week. C0 Foundations landed. C2 egress is done through S2c. C1 Identity IR is done through S4b. 4 PRs are open, and all 4 wait on the Product Owner. Greptile has had no review credits since 26 Nov, so every PR after that used the backup reviewer.

**Sources and limits of this report**
- Git history (223 commits on all branches), GitHub PRs, PR comments and CI checks.
- **Linear was not reachable.** The Linear connector needs sign-in (run `/mcp`). Story statuses, labels and assignees below are **inferred from PRs and branches** and are **UNVERIFIED** against Linear.
- **The local stack was not run** in this scheduled session. "Can be shown" items point to CI runs, not to a live demo.
- For PRs #10 to #20 (C0, 22 to 23 Nov) I did not re-read the review threads. Their review details are **UNVERIFIED** here.

## 1. Demo run-through (per agent)

### Architect (Opus)
- **C1 plan** (TES-21): [PR #25](https://github.com/mpratham216/tesseract-id/pull/25). PO approved it on 25 Nov and re-approved it on 26 Nov.
- **C2 plan** (TES-22): [PR #26](https://github.com/mpratham216/tesseract-id/pull/26). PO approved it on 25 Nov.
- **C2-S1:** ADR-0008 (credential broker and egress) and ADR-0009 (data ownership). [PR #27](https://github.com/mpratham216/tesseract-id/pull/27): 9 review rounds before APPROVE.
- **C1-S1:** vendor evidence, ADR-0006 (codegen) and ADR-0007 (IR model). [PR #28](https://github.com/mpratham216/tesseract-id/pull/28).
- **C1-S2a and S2b IR schemas** (written with QA): [PR #31](https://github.com/mpratham216/tesseract-id/pull/31) and [PR #33](https://github.com/mpratham216/tesseract-id/pull/33).
- **ADR-0008 cost fix** (TES-60): [PR #37](https://github.com/mpratham216/tesseract-id/pull/37).
- **Open:** frontend plan and ADR-0005 (TES-20), [PR #39](https://github.com/mpratham216/tesseract-id/pull/39). C1-S4c plan for shared IR reader limits (TES-61), [PR #38](https://github.com/mpratham216/tesseract-id/pull/38).
- **UI stack research** (TES-17): [PR #21](https://github.com/mpratham216/tesseract-id/pull/21).

### QA (Sonnet)
- Wrote the failing-tests-first commit for every story: C0-S7, UI-2a, C2-S2/S2b/S2c, C1-S2a/S2b/S3/S4a/S4b, TES-62 and TES-63. Examples: `2fb969d` (C2-S2), `7ecee29` (C1-S3), `f18a0de` (TES-63), `74b98e5` (TES-62).
- Added shared negative goldens: leading UTF-8 BOM (`e08ca00`), and no input values in IR error text (`9e198ee`).
- **Can be shown:** this week's 5 CI failures were all on story branches before merge. 3 were tests-first or hook-story runs, 1 was the throwaway "CI must go red" check, and 2 were C1 codegen runs. `main` stayed green.

### Java dev (Sonnet)
- **C2-S2** egress guarded clients: [PR #30](https://github.com/mpratham216/tesseract-id/pull/30).
- **C2-S2b** echo guard, JSON escapes, strict UTF-8: [PR #32](https://github.com/mpratham216/tesseract-id/pull/32).
- **C2-S2c** encoded echo guard (base64, hex, percent): [PR #34](https://github.com/mpratham216/tesseract-id/pull/34).
- **C1-S4a** Java IR records for common types and snapshot: [PR #36](https://github.com/mpratham216/tesseract-id/pull/36).
- **C1-S4b** directory records: [PR #40](https://github.com/mpratham216/tesseract-id/pull/40).
- **C2-F2 / TES-63** allowlist host match ignores case: [PR #41](https://github.com/mpratham216/tesseract-id/pull/41).

### Python dev (Sonnet)
- **C1-S3** Pydantic IR models, null-rejecting base and codegen: [PR #35](https://github.com/mpratham216/tesseract-id/pull/35). After review it also refuses a leading BOM and hides input values in errors.

### Platform (Sonnet)
- **C0-S7** local git hooks (TES-11): [PR #22](https://github.com/mpratham216/tesseract-id/pull/22).
- **C0-S5** local stack: [PR #16](https://github.com/mpratham216/tesseract-id/pull/16). **C0-S6** CI gates: [PR #17](https://github.com/mpratham216/tesseract-id/pull/17).
- **Open:** TES-62, so that a commit touching only `contracts/` runs both gates: [PR #42](https://github.com/mpratham216/tesseract-id/pull/42).

### UI dev (Sonnet) and UI designer (Opus)
- **UI-2a** console skeleton (TES-23): React 19, Vite 8, TypeScript, Storybook, CSP and offline checks. [PR #24](https://github.com/mpratham216/tesseract-id/pull/24) is **open**. 78 e2e tests passed at `b3bf88d`.
- **Console designs** (TES-19): 9 design rounds on branch `tes-19-console-designs`. They cover the logo, the v3 shell, the verdict screens, Connections and Wormhole, sign-in and the signed-out page. No PR yet.

### Orchestrator (main session, Opus)
- **C0:** conventions, skeletons and the trunk-based model. PRs [#10](https://github.com/mpratham216/tesseract-id/pull/10), [#11](https://github.com/mpratham216/tesseract-id/pull/11), [#12](https://github.com/mpratham216/tesseract-id/pull/12), [#13](https://github.com/mpratham216/tesseract-id/pull/13), [#14](https://github.com/mpratham216/tesseract-id/pull/14), [#15](https://github.com/mpratham216/tesseract-id/pull/15), [#19](https://github.com/mpratham216/tesseract-id/pull/19) and [#20](https://github.com/mpratham216/tesseract-id/pull/20) (TES-16).
- **Agent skills** (TES-24): [PR #23](https://github.com/mpratham216/tesseract-id/pull/23).
- **Backup reviewer process:** [PR #29](https://github.com/mpratham216/tesseract-id/pull/29).
- Ran the backup `/code-review` on PRs #28 to #42 and posted each code-reviewer verdict.

### Code Reviewer (Opus)
- Gave APPROVE or REQUEST_CHANGES on PRs #21 to #39 and answered each backup finding (AGREE or DISMISS). See section 5.

### Greptile (external)
- Confidence score **5/5 on PRs #21 to #28**.
- **Out of review credits from 26 Nov.** It said so on PR #28. No Greptile review on PRs #29 to #42.

### Project Manager (Sonnet; this run on Opus)
- Wrote this first sprint report. Linear grooming was **not** verified this run (connector not signed in).

## 2. Done this week (merged into `main`, CI green)
| Story | PR |
|---|---|
| C0-S1 conventions, ADRs 0001-0004 | #10 |
| C0-S4 engine skeleton | #11 |
| C0-T1 tooling (TES-15) | #12 |
| C0-S3 platform skeleton | #13 |
| C0 Saturday demo schedule | #14 |
| C0-S8 engine settings validation | #15 |
| C0-S5 local stack | #16 |
| C0-S6 CI gates | #17 |
| C0 into `main` | #19 |
| TES-16 trunk-based branching | #20 |
| TES-17 UI stack research | #21 |
| TES-11 C0-S7 git hooks | #22 |
| TES-24 agent skills | #23 |
| TES-21 C1 plan | #25 |
| TES-22 C2 plan | #26 |
| C2-S1 ADR-0008 and ADR-0009 | #27 |
| C1-S1 evidence, ADR-0006 and ADR-0007 | #28 |
| Backup reviewer chore | #29 |
| C2-S2 egress clients | #30 |
| C1-S2a schemas | #31 |
| C2-S2b echo guard | #32 |
| C1-S2b schemas | #33 |
| C2-S2c encoded echo | #34 |
| C1-S3 Pydantic codegen | #35 |
| C1-S4a Java records | #36 |
| TES-60 ADR-0008 cost | #37 |
| C1-S4b directory records | #40 |
| TES-63 host case | #41 |

Linear Done status is **UNVERIFIED**. "Deployed to the local stack" (Definition of Done) is **UNVERIFIED** for this week's stories.

## 3. Carried over and blocked
**Carried over**
- **UI-2a (TES-23), PR #24:** open since 25 Nov. It waits on PR #39 merging first, and on PO review.
- **TES-20, PR #39:** open, waiting on PO review.
- **C1-S4c plan (TES-61), PR #38:** open, waiting on PO approval.
- **TES-62, PR #42:** open, waiting on PO review.
- **TES-19 console designs:** still on a branch, no PR.

**Blocked**
- C1-S4c implementation is blocked until its plan (PR #38) is approved.
- C2-S3 and the later C2 stories are not blocked by any dependency. They queue behind C1 Java work, because the project has one Java dev.

## 4. Waiting on the Product Owner
1. **PR #39** (TES-20): frontend plan, ADR-0005, `CLAUDE.md` and agent changes. Lit. Code-reviewer APPROVE; backup findings 1 and 2 addressed in `a79b444`.
2. **PR #24** (TES-23): UI-2a skeleton. Lit. Merge PR #39 first. Two moderate dev-only advisories (`glob`, `minimatch`, under Storybook) are left for TES-26.
3. **PR #38** (TES-61): C1-S4c plan. Lit. **Open decision:** should the IR reader also cap document size, or leave that to C3 as the plan proposes?
4. **PR #42** (TES-62): git hook change. Lit. Backup nit: the engine CI job has a 15-minute timeout and already takes about 9 minutes. Raising it is a lit `ci.yml` change.
5. **Greptile credits:** top up, or keep using the backup reviewer. See Risks.
6. **Tag `c0-done`:** no git tag exists yet, and CLAUDE.md says a component gets a tag when it completes. Should C0 be tagged now?
7. **Stale branches:** clean up or keep? `wip/tes-19-designer`, `wip/tes-20-architect`, `wip/tes-23-qa`, `chore/spike-c1-codegen`, `chore/spike-c2-vault`, `chore/ui-dev-agent`, `tes-18-backlog`.
8. Linear issues In Review and assigned to the PO: **UNVERIFIED** (Linear not reachable). The list above comes from GitHub.

## 5. Quality
- **CI:** 98 runs since 21 Nov: 77 success, 16 cancelled (superseded pushes), 5 failures. All 5 failures were on story branches or the throwaway check. The last 5 `main` runs were green or cancelled. The latest is [run 46059923197](https://github.com/mpratham216/tesseract-id/actions/runs/46059923197) (merge of PR #41).
- **Greptile:** 5/5 on #21 to #28. No Greptile reviews after that (out of credits).
- **Code-reviewer verdicts seen on the PR threads:**
  - APPROVE: #21, #22, #24 (with merge conditions), #25, #26, #27 (final), #28 (final), #31, #32, #33 (final), #34 (on condition the follow-ups are filed), #38, #39.
  - REQUEST_CHANGES first, fixed, then APPROVE: #25, #27, #28, #30, #33.
- **Backup `/code-review`** (Greptile substitute): ran on #28 to #42. On #40, #41 and #42 it found no blocking findings.
- **Gaps in the review trail** (Definition of Done asks for a code-reviewer APPROVE on the latest commit):
  - **#23:** merged after REQUEST_CHANGES on `d7e2da5`. No re-review of the fix `6cb7e0a` is visible on the PR.
  - **#35, #36, #40, #41:** no code-reviewer verdict is posted on the PR thread. Only backup reviews are visible.
  - **#37:** merged while the code-reviewer's re-check of `11ef352` was stated as pending.
  - **#30:** the thread shows REQUEST_CHANGES on the first pass and a backup review of `ba5c1b6`. No final APPROVE text was found.
  - These verdicts may have been given in-session and not posted. They are **UNVERIFIED** until the Orchestrator confirms.
- **PO review:** PO decisions are recorded in the plans and on PRs (for example #21, #31, and D7/D8 in the C1 plan). Explicit PO read-and-approve comments for the other lit and same-model PRs are not visible on GitHub (**UNVERIFIED**; they may be in Linear).

## 6. Risks
| Risk | Effect | Suggested action |
|---|---|---|
| Greptile out of credits since 26 Nov | The second reviewer is now Claude, the same family as the code-reviewer, so reviews are less independent and more same-model PO reviews are needed | PO: top up credits, or accept the backup for a set time |
| Review trail gaps (#23, #30, #35, #36, #37, #40, #41) | Definition of Done is not provable from GitHub alone | Orchestrator: post the missing verdicts, or re-run `code-reviewer` on those merge commits |
| PO is the bottleneck | 4 PRs and several decisions wait on one person; PR #24 has been open 3 days | Batch the PO reviews in one session on Monday |
| Engine CI job near its 15-minute timeout | PR #42 adds a Gradle build inside the engine job | Watch PR #42's run. If it is over 12 minutes, raise the timeout (lit) |
| Dev machine low memory | The full git-hook test run was killed twice locally (PR #42) | CI is the full check for now. Note it in `docs/dev-setup-windows.md` |
| Large story | C1-S2b was about 2,200 lines under the D7 exception | Keep the "about 400 lines" rule for C1-S5 and later stories |
| Linear unreachable from scheduled runs | Weekly status cannot be checked against the tracker | PO: sign in to the Linear connector (`/mcp`) so the demo can read it |
| No component tags yet | `c0-done` is missing, so "component complete" has no git marker | Tag C0 once the PO confirms |

## 7. Next week's goals (29 Nov to 5 Dec)
At most 2 dev stories in flight. One Java dev, so C1 Java work goes before C2 Java work.

1. **PO gates first (Monday):** merge PR #39, then PR #24 (UI-2a). Approve PR #38 and decide the document-size cap. Review PR #42. *Lit: all four.*
2. **Dev slot 1, Java dev: C1-S5.** Records for policy, auth, domain, device, sign-in and verdict (~420 lines). Dark once the S4a structural test is merged. Reviewed by code-reviewer and the backup.
3. **Dev slot 2, Python dev (`model:opus`): C1-S6 `build_verdict`** and approximation collection (~150 lines). *Lit (verdict rule). PO review is mandatory, because the dev and the reviewer are both on Opus.*
4. **Next in the Java queue, after C1-S5:** C1-S4c reader limits (needs PR #38 approved). Then C2-S3, the append-only audit log.
5. **Stretch, Platform and Architect: C1-S7.** CI proof that a broken golden fails both jobs, the `CLAUDE.md` and delivery-plan text changes, and the `c1-done` tag. It needs S5 and S6 merged. *Lit.*
6. **Process:** decide on Greptile credits, fill in the missing code-reviewer verdicts, and tag `c0-done`.

**Lit gates that will need the PO next week:** PRs #39, #24, #38 and #42; C1-S6; C1-S4c; C1-S7; any `ci.yml` timeout change.
