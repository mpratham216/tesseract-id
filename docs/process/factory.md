# Factory process

How every story moves from issue to `main`. [CLAUDE.md](../../CLAUDE.md) keeps the rules every session needs (security boundary, lit/dark map, test ownership, gates, Definition of Ready/Done) and links here.

## Slicing: vertical tracer bullets (PO, 2026-12-01)
- Break every PRD, component or plan into **tracer-bullet stories**. Each story is a thin **vertical slice** that cuts end to end through every layer the feature reaches (contract, platform, engine, web) and leaves something that runs and can be tested. Never slice horizontally: no "all schemas" story, then "all endpoints", then "all screens".
- The first slice is the thinnest path that works end to end; later slices widen it. A slice over the [size limits](../../CLAUDE.md#size-limits) is split into thinner vertical slices, never into layers.
- Every slice is **AFK** or **HITL**:
  - **AFK:** implemented, reviewed and merged with no human input beyond the gates and the two reviewers.
  - **HITL:** needs a human during the work, such as an architectural decision, a design review or a PO read. Anything lit, any `model:opus` or same-model story (factory step 6), and any PR the code-reviewer marks HUMAN REVIEW REQUIRED is HITL, whatever its label. PO approval of the plan (factory step 2) alone does not make a slice HITL.
  - **Prefer AFK.** Settle decisions once in the approved plan so the slices after it can run AFK.
- Stories planned before this rule keep their slicing; new plans and the Orchestrator's `/triage` and `/wayfinder` (user-level Pocock skills) follow it.

## Factory workflow (every story)
1. **Story:** Linear issue (team TES) with acceptance criteria (Project Manager).
2. **Plan:** `docs/plans/<id>.md` + ADRs + contracts (Architect). **Every plan needs Product Owner approval** before step 3.
3. **Tests first:** QA writes failing tests from the plan as the **first commit** on the story branch `tes-<N>-<slug>` (cut from `main`) and pushes it.
4. **Implement:** dev works in its **own worktree** on the same story branch, adding commits after QA's, until QA's tests pass.
   - **Single-session lane (PO, 2026-12-12).** Steps 3 and 4 may run in **one** agent session instead of a QA agent and a dev agent, when the approved plan says `Lane: single`. The Architect proposes it, and the PO approves it with the plan, only for a slice that is AFK, dark and estimated at about 200 changed lines or less. Why: each extra agent starts cold (about 80k tokens) and re-reads the same plan and code, and on small slices a mandatory hand-off between specialists costs more than it catches. The lane agent runs on `sonnet`, so the Opus code-reviewer stays a different model, in its own worktree:
     1. It writes the failing tests from the plan's test list as the **first commit** (`test(<id>): ...`), shows they fail for the right reason, and pushes. From then on the QA rules hold unchanged: that commit is never rewritten, and its assertions are never changed, skipped or weakened.
     2. It implements in commits after that one until those tests and the gates pass.
   - In this lane the code-reviewer also checks, against the plan, that the first commit covers every test in the plan's test list and asserts behaviour, not implementation. A slice that turns out lit or `model:opus`, or grows past about 200 lines, goes back to separate QA and dev agents. Split work across agents only when the parts need different context (for example two planes in parallel), not to mirror roles.
5. **Automated gates:** see [CLAUDE.md, Gates](../../CLAUDE.md#gates-run-each-command-separately-any-failure-fails-the-gate), plus gitleaks and CI green.
6. **Code review, two reviewers.** Nothing reaches `main` (no merge, no direct push) until both have reviewed the PR's latest commit; branches are pushed for CI and review.
   - **Greptile** (AI review GitHub App, external) comments on every PR on open and push, using `.greptile/config.json` and `.greptile/rules.md`. `@greptileai` in a PR comment re-runs it.
   - **Backup only when Greptile cannot review** (out of credits, or an outage it reports; PO, 2026-11-26). If Greptile has just not finished the latest commit, wait or re-run it with `@greptileai`; do not substitute. The Orchestrator runs Claude Code's built-in **`/code-review`** skill on the PR (`/code-review high <PR#>` for lit or security changes, `medium` otherwise), passing `.greptile/rules.md` as rules to check, and puts its findings on the PR. They are handled exactly like Greptile's. The backup runs on Claude, so it runs on a model different from the author where possible; where not, PO review (step 7) is mandatory for that PR. When Greptile can review again, it is the second reviewer again.
   - **`code-reviewer`** (Opus, read-only) returns APPROVE / REQUEST_CHANGES and answers every Greptile (or backup) finding: agree (fix required) or dismiss with a reason. The dev replies on the PR thread for each finding it fixes.
   - The reviewer runs on a different model from the dev where possible; **when dev and code-reviewer share a model, PO review (step 7) is mandatory**, even for dark stories. Neither Greptile nor the backup replaces that rule.
7. **Human review:** Product Owner reads the diff if the story is lit (or per step 6).
8. **Merge:** story PR into `main` with a merge commit (never squash, so QA's commit stays visible); the branch is deleted automatically. **AFK slice:** the Orchestrator merges without asking the PO once CI is green on the latest commit, code-reviewer returns APPROVE with HUMAN REVIEW REQUIRED: no, and Greptile (or the backup) has reviewed the latest commit with no open finding (PO, 2026-12-02). **HITL slice:** merge only after its named human step (and step 7 when it applies).
9. **Regression:** QA runs the full suite and the local stack; exploratory testing.
10. **Sprint review:** weekly demo every **Saturday 2:00 PM IST**, run by the Project Manager (scheduled task `weekly-sprint-demo`): a run-through of every agent's work that week, the report `docs/sprints/sprint-NN.md` (PR into `main`), and next week's goals.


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


## Agent roster
| Role | Model alias | Can edit |
|---|---|---|
| Orchestrator (main session) | PO's session model | Coordinates; commits for agents without a shell (Architect); `.claude/agents/`, `.claude/settings.json`, `.claude/hooks/` |
| Project Manager | `sonnet` | Linear issues, projects, labels (Linear MCP); `docs/sprints/` |
| Architect | `opus` | `docs/`, `contracts/`, `CLAUDE.md`, `diagrams/`, `.github/pull_request_template.md`, `.github/ISSUE_TEMPLATE/` |
| Java dev | `sonnet` | `platform/` (non-test) in its own worktree |
| Python dev | `sonnet`; `opus` when the issue has label `model:opus` | `engine/` (non-test) in its own worktree |
| UI dev (`ui-dev`) | `sonnet` | `web/` except `web/tests/`, in its own worktree |
| UI designer (`ui-designer`) | `opus` | `design/` (static mock-ups, synthetic data) |
| QA | `sonnet` | `platform/src/test/`, `engine/tests/`, `tests/e2e/`, `web/tests/` |
| Lane agent (step 4, single-session lane) | `sonnet` | The slice's test and non-test paths, in its own worktree; a plain session briefed with the plan and this file |
| Code Reviewer | `opus` | Nothing (read-only; may run tests and linters) |
| Greptile (GitHub App, not an agent) | Greptile's own | Nothing (PR comments only) |
| Platform | `sonnet` | `.github/workflows/`, `deploy/`, `scripts/`, git hooks, CI tooling |

Per-story model override: label `model:opus` on the Linear issue; the Orchestrator spawns the dev with model `opus`, and step 6's same-model rule applies. Aliases are pinned in `.claude/settings.json` ([ADR-0003](../adr/0003-agent-model-versions.md)). Library versions: [ADR-0004](../adr/0004-baseline-versions.md).

## Tracker
- **Linear** is the only tracker: workspace `tesseract-id`, team **TES**, one Linear project per component (`C0 Foundations`, ...). GitHub Issues are not used (#1-#9 are historical and point to Linear).
- Story title `[CN-SM] Short title`; body per `.github/ISSUE_TEMPLATE/story.md` (kept as the story format).
- Labels: group **Lights** (`Lit` / `Dark`), group **Slice** (`AFK` / `HITL`), group **Agent** (`<role>`), and `model:opus` (override).
- Statuses: Backlog -> Todo (= Ready: plan approved) -> In Progress -> In Review -> Done (DoD met). PO reviews are Linear issues assigned to the PO.
