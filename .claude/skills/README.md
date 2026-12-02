# Agent skills (TES-24)

Third-party guidance, copied in at fixed commits. Agents **read these files by path** when their role file says so; this story grants no agent the Skill tool. `disable-model-invocation: true` keeps the text out of every session's skill list. **`CLAUDE.md`, the approved plan and Product Owner decisions win over any skill.** Adding or updating a skill is lit.

| Skill | Upstream commit | Licence | Used by | When |
|---|---|---|---|---|
| `security-audit` | `cloudflare/security-audit-skill@c1c8a8c1471069fb0e188eeaff69b8e8db6564a8` | MIT | code-reviewer, Orchestrator | see below |
| `diagnosing-bugs` | `mattpocock/skills@d65391149dbb5fe76478e76fa8d5122b2aa5a70e` | MIT | java-dev, python-dev, platform | a failure whose cause is not obvious |
| `codebase-design` | same commit as above | MIT | architect | designing a module interface |
| `tdd` | `mattpocock/skills@fe3b143d813e0d9f0b22531e4e4c5f239745d643` | MIT | qa | writing a slice's failing tests (step 3) |
| `impeccable` | `pbakaus/impeccable@b49177d32788f2dc585c42831d845dacf1ebed2c` | Apache-2.0 | ui-designer, ui-dev (once those agents are on `main`) | console screens |

## Changes from upstream
- One line added to each upstream `SKILL.md`: `disable-model-invocation: true`. All other copied files are byte-identical, except `impeccable/SKILL.md`, which is ours.
- **Left out on purpose:** Impeccable's launcher (downloads and runs a binary), hooks, browser scripts and other references; the audit's native-code and desktop/mobile guides and its validators' own tests; Pocock's human-in-the-loop script, `DESIGN-IT-TWICE.md` (starts 3+ agents) and `agents/` files. Links to these do not resolve; skip them.
- **Not adopted:** Pocock `domain-modeling` (its own ADR format); Superpowers debugging (same job as `diagnosing-bugs`) and verification (repeats our gates). Taste is a trial, outside the repo.

## Limits
- `diagnosing-bugs`: local stack and synthetic data only: no vendor credentials in env vars, no captured tenant traffic or logs (even redacted), no live tenant. Tests belong to QA: a dev reports a missing regression test to QA and never edits QA's.
- `tdd`: QA only. Its "horizontal slicing" warning is met by thin vertical slices; QA still commits all of a slice's failing tests first and never writes implementation. Its "confirm seams with the user" means the seams in the PO-approved plan. Its Skill-tool references (`codebase-design`, `code-review`) do not apply to QA; seam-shape questions go to the Architect.
- `codebase-design`: `DEEPENING.md` says to delete old tests; here nobody but QA deletes or changes a test.
- `security-audit`: the two `.cjs` checkers refuse to run on Windows (no no-follow file open); running them on Linux is UNVERIFIED, so a full audit needs Node in WSL first. Source review only. Its rules allow running target code only in an OS sandbox with no network; we have not built one, so unproven items stay `needs_validation`. Reports go outside the repo. Never against a live tenant.

## When the security audit runs
1. **Guidance mode** (no files, no extra agents): code-reviewer, on any story touching credentials, the broker, the sandbox, connectors or authentication.
2. **Full audit**, `quick` profile, with an agent budget the Product Owner approves first: after C2, at each milestone (M1, Pilot, v1.0), and before every production tag. It starts many agents, so it runs in its own usage window.
