# Sprint 03: weekly demo report

**Week:** Sat 5 Dec to Sat 12 Dec 2026 · **Demo:** Sat 12 Dec, 2:00 PM IST (ran late, at 7:05 PM) · **Written by:** Project Manager (automated run, Opus 5.5)

Sources: `git log --all` for the last 7 days, GitHub PRs, comments and checks, and Linear team TES. The Linear MCP server was down, so I read Linear through the Linear connector instead. Anything I could not check is marked **UNVERIFIED**.

**Headline:** 4 stories met the Definition of Done: VS-A1 echo end to end (TES-65), UI-3a (TES-27), M1-S1-0 vaultWrite (TES-84) and M1-S1-h Host allow-list (TES-85). 10 chore and plan PRs also merged. Nothing has been committed since **Wed 9 Dec**. Three PRs are open and waiting: [#68](https://github.com/mpratham216/tesseract-id/pull/68) S1a (draft, web is red), [#63](https://github.com/mpratham216/tesseract-id/pull/63) UI-3f (5 visual baselines are red) and [#67](https://github.com/mpratham216/tesseract-id/pull/67) VS-A2 plan (green).

---

## 1. Demo run-through (per agent)

### Architect (Opus 5.5)
- **VS-A1:** ADR-0004 Hey API line and the platform-to-engine diagram ([597d73a](https://github.com/mpratham216/tesseract-id/commit/597d73a)). ADR-0010 accepted, plan approved by the PO ([PR #55](https://github.com/mpratham216/tesseract-id/pull/55)).
- **M1-S1, connect a PingOne tenant (TES-83):** plan, ADR-0011 and staging contract ([PR #58](https://github.com/mpratham216/tesseract-id/pull/58)). Folded the PO's decisions, split the Host allow-list into its own story S1-h (421 kept), and recorded the PO's acceptance of ADR-0011. Plan task T1 and the Vault write path, with ADR-0008 amended by ADR-0011 ([PR #65](https://github.com/mpratham216/tesseract-id/pull/65)).
- **UI-3f (TES-32):** rescoped to the round-16 brand and added UI-3g, the smooth sign-in intro ([PR #61](https://github.com/mpratham216/tesseract-id/pull/61)).
- **VS-A2, verdict end to end (TES-66):** plan, PO answers Q1-Q6 (plan approved 8 Dec), T0 contract drafts, and fixes after review ([PR #67](https://github.com/mpratham216/tesseract-id/pull/67), open).
- **Process:** moved the vertical slicing rule from `CLAUDE.md` to `docs/process/factory.md` ([PR #62](https://github.com/mpratham216/tesseract-id/pull/62)).
- **Design (TES-19):** console design rounds 15 and 16: first real screen, theme switch icons, and the round 14b look everywhere. These are on branch `tes-19-console-designs` and not on `main`.

### QA (Sonnet 5.5): tests first, every time
- VS-A1 failing tests ([83ddbf2](https://github.com/mpratham216/tesseract-id/commit/83ddbf2)), shell visual baselines from the pinned image ([e8b37aa](https://github.com/mpratham216/tesseract-id/commit/e8b37aa)), client generator run without a shell ([0ccfc53](https://github.com/mpratham216/tesseract-id/commit/0ccfc53)).
- Red commits before any dev work: S1-0 ([13d2e8c](https://github.com/mpratham216/tesseract-id/commit/13d2e8c)), S1-h ([3f16b82](https://github.com/mpratham216/tesseract-id/commit/3f16b82)), UI-3f ([2a521de](https://github.com/mpratham216/tesseract-id/commit/2a521de)) and S1a, about 950 test lines ([294f3ad](https://github.com/mpratham216/tesseract-id/commit/294f3ad)).

### Java dev (Sonnet 5.5)
- VS-A1 platform `verification` module and engine adapter ([644d7b0](https://github.com/mpratham216/tesseract-id/commit/644d7b0)). Review fix: 502 on engine failure, no proxy for the engine client ([ed75082](https://github.com/mpratham216/tesseract-id/commit/ed75082)).
- `egress.vaultWrite()` for the Vault KV write, about 26 production lines ([PR #64](https://github.com/mpratham216/tesseract-id/pull/64), TES-84).
- Inbound Host allow-list: 421 for unknown hosts, plus a regenerated web client ([PR #66](https://github.com/mpratham216/tesseract-id/pull/66), TES-85).
- S1a: connect PingOne and store the checked secret in Vault ([e3dd707](https://github.com/mpratham216/tesseract-id/commit/e3dd707), on [PR #68](https://github.com/mpratham216/tesseract-id/pull/68)).

### Python dev (Sonnet 5.5)
- VS-A1 engine `POST /verify` echo endpoint ([d834b72](https://github.com/mpratham216/tesseract-id/commit/d834b72)). Review fix: an echo-model failure is a 500, not a rejected snapshot ([e50b3e7](https://github.com/mpratham216/tesseract-id/commit/e50b3e7)).

### UI dev (Sonnet 5.5)
- VS-A1 console echo page with the generated platform client ([cbadb72](https://github.com/mpratham216/tesseract-id/commit/cbadb72)). Fix: show the error state for a malformed echo reply ([ba52092](https://github.com/mpratham216/tesseract-id/commit/ba52092)).
- UI-3f: round-16 brand in the console header ([f129455](https://github.com/mpratham216/tesseract-id/commit/f129455), [PR #63](https://github.com/mpratham216/tesseract-id/pull/63)).

### Platform (Sonnet 5.5 / Opus 5.5)
- CI `stack` job runs the Compose stack e2e test ([PR #54](https://github.com/mpratham216/tesseract-id/pull/54)). Compose engine URL, and the stack job now runs the console e2e ([b284292](https://github.com/mpratham216/tesseract-id/commit/b284292)).
- CI runs the command guard's test on every PR. Shell redirects now count as token boundaries in the guard. CI prints Compose and preview logs when the stack job fails. The minimatch exception and override are removed.
- OSV fixes: cross-spawn, minimatch and a glob ignore ([PR #57](https://github.com/mpratham216/tesseract-id/pull/57)).
- Compose egress allows the PingOne NA hosts for S1a ([1745ff8](https://github.com/mpratham216/tesseract-id/commit/1745ff8)).

### Code Reviewer (Opus 5.5)
- VS-A1: reviewed on 0e1a828. Finding 2 led to the PO's size decision. A backup `/code-review` on 466a39a found items that the PO triaged and that were fixed.
- PR #55: REQUEST_CHANGES, then fixed. PR #57: APPROVE (same model as the author, so the PO also read it). PR #67: REQUEST_CHANGES (1 medium, 4 low, 2 info), all fixed in 78106cd.

### Greptile (external)
- **No Greptile reviews this week.** It has been out of credits since early December. Backup `/code-review` runs on Opus took its place (#53, #57, #60, #66).

### Orchestrator (Opus 5.5)
- Command-guard hook and a slimmer `CLAUDE.md` ([PR #59](https://github.com/mpratham216/tesseract-id/pull/59), 5 review rounds). Ran the TES-65 fix branches in parallel and merged them back. Posted the PO decisions on the PRs.

### Project Manager (Opus 5.5)
- Sprint-02 report ([PR #56](https://github.com/mpratham216/tesseract-id/pull/56)) and this report.

### What can be shown working
- **VS-A1 echo, end to end:** console → platform `/api/verifications` → engine `POST /verify` → echo shown in the console. The CI `stack` job brings up the Compose stack and runs the console e2e. It is green on #60 (it flaked once and passed on re-run).
- **CI on `main`'s last merges (#64, #66):** 7 checks pass, 1 skipped.
- **Health endpoints and the local stack on this machine:** UNVERIFIED. This automated run did not start Docker.

## 2. Done this week (met the Definition of Done)
| Story | PR | Notes |
|---|---|---|
| TES-65 [VS-A1] Echo end to end | [#60](https://github.com/mpratham216/tesseract-id/pull/60) | PO lit read APPROVED 7 Dec. Size exception about 1,120 lines (about 760 of them tests). |
| TES-27 [UI-3a] Tokens and status components | [#52](https://github.com/mpratham216/tesseract-id/pull/52) | code-reviewer APPROVE. Merged 6 Dec. |
| TES-84 [M1-S1-0] egress vaultWrite | [#64](https://github.com/mpratham216/tesseract-id/pull/64) | Lit. Merged 8 Dec. |
| TES-85 [M1-S1-h] Host allow-list (421) | [#66](https://github.com/mpratham216/tesseract-id/pull/66) | Lit. Backup review left one nit (the pattern accepts `a..b`). Merged 8 Dec. |

Plan, chore and docs PRs merged: #53 slicing rule, #54 CI stack job, #55 VS-A1 plan, #56 sprint-02, #57 OSV, #58 M1-S1 plan, #59 guard hook, #61 UI-3f rescope, #62 slicing to factory, #65 M1-S1 T1 docs.

"Deployed to the local stack" for TES-84 and TES-85 is **UNVERIFIED**. CI is green, but I found no stack run note.

## 3. Carried over and blocked
**Carried over**
- **TES-83 [M1-S1a] Connect PingOne** ([#68](https://github.com/mpratham216/tesseract-id/pull/68), draft): the Java part and the Compose egress are done. The web part is not. CI `web` is red: 10 `connect.spec.ts` e2e tests fail, and the committed `web/src/api/generated` no longer matches the regenerated client (`echo-tooling.spec.ts`). This is expected for unfinished work. No commits since 9 Dec.
- **TES-32 [UI-3f] Brand** ([#63](https://github.com/mpratham216/tesseract-id/pull/63)): CI `web` is red on 5 `visual/brand.spec.ts` baselines (header 1440/390 px in light and dark, favicon 16 px). Only QA may make them, from the pinned Linux image. **Linear shows TES-32 as Done, but the PR is not merged.** It probably closed when plan PR #61 merged. The status needs fixing (I did not change it, per my run rules).
- **TES-66 [VS-A2] Verdict plan** ([#67](https://github.com/mpratham216/tesseract-id/pull/67)): green, review findings fixed. It waits on the PO to merge it.
- **Research docs** TES-70..72 and TES-79..81 are Done in Linear but are still only on `research/*` branches, not on `main` (this was a sprint-02 goal).

**Blocked**
- **S1a's human step** needs the PingOne dev tenant and worker app (TES-69, PO, In Progress).
- **TES-78, cut the M1 route into slices,** needs the grilling decisions TES-74, TES-76, TES-77 and TES-82. None of these moved this week.

## 4. Waiting on the Product Owner
1. **PR #67, VS-A2 plan:** read and merge it (lit: verdict rule and contract drafts).
2. **PR #63, UI-3f:** lit read once QA's baselines are green (it renders brand chrome, and it touches the console).
3. **PR #68, S1a:** lit read when it is green. The PO also enters the secret in the console (HITL).
4. **TES-69:** PingOne dev tenant with sign-on policies and sign-in activity.
5. **Wayfinder grilling:** TES-76 (evaluator scope), TES-77 (accuracy X%), TES-74 (sign-in data and PII), TES-82 (IR additions for PingOne).
6. **Greptile:** buy credits again or keep the Opus backup review as the second reviewer (needs a decision).
7. **TES-87 flaky LimitsTest (lit):** triage it.
8. Earlier items still open: the 10 retro fixes and 8 architecture proposals from 1 Dec.

Linear has no issues in **In Review**. In Progress and assigned to the PO: TES-83, TES-66, TES-69.

## 5. Quality
| PR | Code reviewer (Opus) | Greptile | CI |
|---|---|---|---|
| #60 VS-A1 | reviewed; backup review triaged and fixed; PO APPROVED | none (no credits) | green (stack flaked once) |
| #64 S1-0 | UNVERIFIED (no verdict found in the comments) | none | green |
| #66 S1-h | backup `/code-review` medium: 1 nit | none | green |
| #57 OSV | APPROVE | none | green |
| #55 VS-A1 plan | REQUEST_CHANGES → APPROVE | none | green |
| #67 VS-A2 plan | REQUEST_CHANGES → fixed | none | green |
| #63 UI-3f (open) | none yet | none | **red**: 5 visual baselines |
| #68 S1a (open) | none yet | none | **red**: web e2e and generated client |

- TDD held: every dev story this week has a QA red commit before the dev commits.
- Two size exceptions were granted: VS-A1 (about 1,120 lines) and S1a (about 1,200 lines). Both are mostly tests, but both are well over the 400-line limit.

## 6. Risks
- **Work stopped after 9 Dec.** Two stories are open and red, with no commits for 3 days.
- **No Greptile:** for weeks the second reviewer has been the same model family as the dev reviewer. This means more PO reads.
- **Stories keep growing:** two size exceptions in one week. QA test volume pushes slices past 1,000 lines.
- **Linear and GitHub disagree:** TES-32 shows Done while #63 is open, and the research docs are "Done" but not on `main`.
- **Flaky tests:** LimitsTest (TES-87) and one stack job flake on #60.
- **M1 decisions are not made** (TES-74/76/77/82). Until they are, there are no M1 slices after S1.

## 7. Next week's goals (at most 2 dev stories in flight)
1. **Finish S1a (TES-83), dev story 1:** ui-dev makes QA's `connect.spec.ts` pass and regenerates the client. Then CI goes green, both reviews run, the PO does the lit read and connects the PingOne tenant live. Lit gate: the PO reads the code and the secret handling.
2. **Land UI-3f (TES-32), dev story 2:** QA regenerates the 5 brand baselines from the pinned Linux image, then reviews, then the PO's lit read, then merge. Fix TES-32's Linear status.
3. **VS-A2 (TES-66):** the PO merges plan #67, then QA writes the failing tests. Dev starts only when S1a or UI-3f frees a slot. Lit: the verdict rule.
4. **Wayfinder grilling** with the PO, one question at a time: TES-76, TES-77, TES-74, TES-82, then TES-78 (cut the M1 slices).
5. **PingOne dev tenant (TES-69, PO):** this unblocks the S1a live step and the M1 accuracy work.
6. **Housekeeping:** land the research docs on `main` with a PR, triage TES-87, and make the Greptile decision.

**Lit gates for the PO next week:** #67 VS-A2 plan, the #63 UI-3f read, the #68 S1a read and live connect, the M1 decisions (TES-74/76/77/82), TES-87, and this report.
