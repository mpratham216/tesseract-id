# Sprint 04: weekly demo report

**Week:** Sun 20 Dec to Sun 27 Dec 2026 · **Demo:** due Sat 26 Dec, 2:00 PM IST (ran late, Sun 27 Dec, 7:16 PM) · **Written by:** Project Manager (automated run, Opus 5.6)

Sources: `git log --all`, GitHub PRs, comments and CI logs, and Linear team TES. Anything I could not check is marked **UNVERIFIED**.

**Headline: no work was done this week.** No commits, no merges, no CI runs and no Linear updates in the last 7 days. The last commit on any branch was on **Sat 12 Dec**, and the last merge into `main` was on **Tue 8 Dec**. Seven PRs are open. Five are green and can go to the Product Owner now. Two are red and need agent work.

**Missing week:** there is no report for the Sat 19 Dec demo, because that run did not happen. Nothing was committed that week either. Sprint 03 is still an open PR ([#69](https://github.com/mpratham216/tesseract-id/pull/69)), so this report takes number 04.

---

## 1. Demo run-through (per agent)

| Agent | This week |
|---|---|
| Architect | No activity |
| QA | No activity |
| Java dev, Python dev, UI dev | No activity |
| Platform | No activity |
| Code Reviewer (Opus) | No reviews |
| Greptile (external) | No reviews. Its check shows "skipping" on six of the seven open PRs and is absent on #68. |
| Orchestrator | No activity |
| Project Manager | This report |

### Late on 12 Dec, after the Sprint 03 report was written
These three PRs were opened that evening, so no earlier report lists them:
- **[#70](https://github.com/mpratham216/tesseract-id/pull/70), single-session lane:** one agent may write the tests and the code for a small, dark, AFK slice (about 200 lines or less). Tests are still committed first.
- **[#71](https://github.com/mpratham216/tesseract-id/pull/71), prompt audit facts:** removes out-of-date notes from `CLAUDE.md` and the agent files.
- **[#72](https://github.com/mpratham216/tesseract-id/pull/72), CI and hook fixes:** runs the command-guard test in CI, closes a gap in the push guard, prints logs when the `stack` job fails, and removes the minimatch exception.

### What can be shown working
- **On `main`:** the VS-A1 echo, from console to platform to engine and back. The CI `stack` job tests it on the full Compose stack. It last passed on 12 Dec, on #72.
- **Local stack and health endpoints:** not running. Docker is off on this machine, and ports 8080 and 8000 gave no answer. This run did not start them, so local health is **UNVERIFIED**.

## 2. Done this week
None.

## 3. Carried over and blocked

**Carried over**
- **TES-83 [M1-S1a] Connect PingOne** ([#68](https://github.com/mpratham216/tesseract-id/pull/68), draft). The Java part and the Compose host list are done. The web part is not. CI `web` has 12 failing tests: 11 in `connect.spec.ts`, and 1 because the generated client is out of date. No commits since 9 Dec.
- **TES-32 [UI-3f] Brand in the console** ([#63](https://github.com/mpratham216/tesseract-id/pull/63)). The code is done. CI `web` has 10 failing visual tests: 8 brand baselines do not exist yet, and 2 shell baselines (light and dark) no longer match. The new header probably caused those 2, but QA must confirm it.
- **TES-66 [VS-A2] Verdict end to end** ([#67](https://github.com/mpratham216/tesseract-id/pull/67)). The plan is green and the review findings are fixed. It waits for the PO.
- **TES-59 [C2-S2d] Echo scan deadline.** Shown as In Progress in Linear, but not updated since 28 Nov.

Sprint 03 gave lower failure counts for #68 and #63. The counts above come from the CI logs.

**Blocked**
- **The live PingOne step of S1a** needs the PingOne dev tenant and worker app (TES-69, PO). Linear shows no change since 6 Dec.
- **TES-78, cut the M1 route into slices,** needs the decisions in TES-74, TES-76, TES-77 and TES-82. All four are still in Backlog.

## 4. Waiting on the Product Owner

**Ready now (CI green)**
1. **[#67](https://github.com/mpratham216/tesseract-id/pull/67) VS-A2 plan:** lit. Merging it lets QA start.
2. **[#72](https://github.com/mpratham216/tesseract-id/pull/72) CI and hook fixes:** lit. No code-reviewer verdict on the PR yet.
3. **[#71](https://github.com/mpratham216/tesseract-id/pull/71) prompt audit facts:** lit, 11 changed lines. No code-reviewer verdict on the PR yet.
4. **[#70](https://github.com/mpratham216/tesseract-id/pull/70) single-session lane:** lit, 9 changed lines. The PR says the PO agreed in principle on 12 Dec. No code-reviewer verdict on the PR yet.
5. **[#69](https://github.com/mpratham216/tesseract-id/pull/69) Sprint 03 report.**

**Needs the PO's own action or decision**
1. **TES-69:** get the PingOne dev tenant.
2. **M1 decisions:** TES-76 (evaluator scope), TES-77 (accuracy target), TES-74 (sign-in data and PII), TES-82 (IR additions for PingOne).
3. **Greptile:** buy credits, or keep the Opus backup review.
4. **TES-87, flaky `LimitsTest`:** lit, needs triage.

**Later, once green:** the lit reads of #63 and #68.

Linear has no issues in **In Review**. In Progress and assigned to the PO: TES-83, TES-66, TES-69, TES-59.

## 5. Quality

No CI runs and no reviews this week. This is the last known state of the open PRs:

| PR | Code reviewer (Opus) | Greptile | CI |
|---|---|---|---|
| #63 UI-3f | none found | skipped | **red:** `web`, 10 visual tests |
| #67 VS-A2 plan | REQUEST_CHANGES, then fixed. No later APPROVE found. | skipped | green |
| #68 S1a (draft) | none found | no check | **red:** `web`, 12 tests |
| #69 Sprint 03 | none found | skipped | green |
| #70 single-session lane | none found | skipped | green |
| #71 prompt audit | none found | skipped | green |
| #72 CI and hooks | none found | skipped | green |

- There are no Greptile scores, because Greptile reviewed nothing.
- All seven PRs merge cleanly into `main` today.

## 6. Risks
- **Work has stopped.** There has been no commit for 15 days. The two unfinished stories get harder to pick up as time passes.
- **The M1 path depends on PO steps.** Without the tenant and the four decisions, there is no M1 work to slice after S1.
- **Dependency checks are 15 days old.** `osv-scan` last ran on 12 Dec, so newer advisories would not have been seen.
- **No second outside reviewer.** Without Greptile, more PRs need a PO read.
- **Linear is wrong for TES-32.** It says Done, but #63 is not merged. I did not change it, because this run may not edit Linear.

## 7. Next week's goals (at most 2 dev stories in flight)
1. **Clear the green PRs:** the code reviewer checks #70, #71 and #72, then the PO reads and merges them with #67 and #69.
2. **Land UI-3f (TES-32), dev story 1:** QA makes the 8 brand baselines and checks the 2 shell ones, using the pinned Linux image. Then reviews, the PO's lit read, and merge. Correct the Linear status.
3. **Finish S1a (TES-83), dev story 2:** the UI dev regenerates the client and builds the Connect page until QA's tests pass. Then reviews, the PO's lit read, and merge.
4. **Get the PingOne dev tenant (TES-69, PO),** then connect it live from the console.
5. **Make the M1 decisions with the PO,** one question at a time: TES-76, TES-77, TES-74, TES-82. Then cut the slices (TES-78).
6. **Start VS-A2a (TES-66) with QA's failing tests,** after #67 merges. Development starts only when story 1 or 2 is finished.

**Lit gates for the PO:** #67, #70, #71 and #72 now; #63 and #68 when green; the verdict rule in VS-A2; the M1 decisions; TES-87.
