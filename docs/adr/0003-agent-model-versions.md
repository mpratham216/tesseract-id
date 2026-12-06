# ADR-0003: Agent model versions, pinning and reviewer independence

- **Status:** Decisions D1 (reviewer independence) and D4 (alias pinning) taken by the Product Owner on 2026-11-22; the ADR as a whole becomes Accepted when the PO approves C0-S1. Facts marked UNVERIFIED below remain open.
- **Date:** 2026-11-22
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [C0-S1] https://github.com/mpratham216/tesseract-id/issues/1 · agent files in `.claude/agents/` · pins in `.claude/settings.json`
- **Lit:** yes (changes the behaviour of every loop)

## Context
Agents are defined in `.claude/agents/*.md` with a `model:` frontmatter field. The delivery plan assigns Opus to judgment roles (Architect, Code Reviewer, Python dev on vendor-semantics and solver stories) and Sonnet to Java dev, Python dev, QA, Platform and Project Manager. An independent reviewer is part of what lets implementation loops run dark.

A silent model change mid-component would change agent behaviour while QA tests, plans and rubrics stay the same, which makes regressions hard to attribute. We need reproducibility without freezing on old models forever.

## Facts checked
| Fact | Status | Source |
|---|---|---|
| Subagent `model:` accepts the aliases `sonnet`, `opus`, `haiku`, or `inherit` | **VERIFIED** | https://code.claude.com/docs/en/sub-agents |
| Aliases "point to the recommended version for your provider and update over time"; to pin, use a full model name or set `ANTHROPIC_DEFAULT_OPUS_MODEL` / `ANTHROPIC_DEFAULT_SONNET_MODEL` | **VERIFIED** (the page's alias-to-version table is inconsistent across language versions and was not used) | https://code.claude.com/docs/en/model-config |
| Subagent `model:` frontmatter accepts a **full model ID** | **UNVERIFIED**: sources conflict (a release note quoted for v2.1.74 says yes; a docs issue says docs list aliases only; a bug report says a full ID was silently ignored) | https://claudeissues.com/issue/33703-docs-subagent-docs-still-restrict-model-to-aliases-instead-of-full-model-ids · https://claudeissues.com/issue/91890-bug-subagent-frontmatter-model-claude-opus-4-8-silently-ignored-subagent-runs-on · https://github.com/anthropics/claude-code/issues/10993 |
| Claude Sonnet 5.5, API ID `claude-sonnet-5-5`, released 2026-09-28 | **VERIFIED** | https://platform.claude.com/docs/en/models/sonnet-5-5/overview |
| Claude Opus 5.5, API ID `claude-opus-5-5` | **UNVERIFIED** (no official doc page fetched; the ID is what the running Architect session reports about itself) | n/a |
| With the env pins in place, `opus` and `sonnet` resolve to `claude-opus-5-5` and `claude-sonnet-5-5` in this installation | **UNVERIFIED** until spot-checked (see Verification) | https://code.claude.com/docs/en/model-config |

## Decision
1. **Agent files use aliases only** (`model: opus` / `model: sonnet`). No full IDs in frontmatter while that support is unverified; a silently ignored value is worse than a known alias.
2. **Aliases are pinned (D4).** The Orchestrator maintains project `.claude/settings.json` with:
   - `env.ANTHROPIC_DEFAULT_OPUS_MODEL = claude-opus-5-5`
   - `env.ANTHROPIC_DEFAULT_SONNET_MODEL = claude-sonnet-5-5`

   Changing either value is an **amendment to this ADR**, is **lit**, and happens **only at the start of a component** (never mid-component or mid-story). Each change gets an upgrade-log row with the evidence (e.g. a sample story re-run green on the new model).
3. **Baseline for C0:**

   | Alias | Pinned model | Used by |
   |---|---|---|
   | `opus` | Claude Opus 5.5 (`claude-opus-5-5`) | Architect, Code Reviewer, Python dev on stories labelled `model:opus` |
   | `sonnet` | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Java dev, Python dev (default), QA, Platform, Project Manager |

4. **Reviewer independence (D1).** The Code Reviewer stays on `opus`. The rule is: the reviewer runs on a **different model from the dev where possible**. When dev and reviewer share a model (e.g. the Python dev on Opus for vendor-semantics or solver stories), **Product Owner human review is mandatory** for that story, even if it is otherwise dark.
   **Greptile** (PO decision, 2026-11-22) reviews every PR as a second, external AI reviewer on a different vendor's models. It adds a view the Opus reviewer may miss, but it does **not** lift the same-model rule above: Greptile is advisory, and the Code Reviewer decides on each Greptile finding ([docs/process/factory.md](../process/factory.md) step 6). When Greptile cannot review, Claude Code's `/code-review` is the backup (PO, 2026-11-26); it runs on Claude, so it must run on a model different from the author where possible, and where not, PO review is mandatory for that PR.
5. **Per-story model override (D1).** A story that needs Opus for implementation gets the issue label `model:opus`; the Orchestrator spawns the dev with model `opus`. No other override mechanism is used.
6. **Attribution.** The commit trailer names the model the agent actually ran on: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` for Opus agents, `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` for Sonnet agents. Hand-backs and PRs state the model ID used.

## Consequences
- **Positive:** reproducible agent behaviour within a component; upgrades are attributable and reviewable as a settings diff; reviewer independence is explicit, with a human backstop when it cannot hold.
- **Negative:** a component may run on an older model for weeks; `.claude/settings.json` is one more lit file; `model:opus` stories always cost PO review time.
- **Follow-ups:** Orchestrator adds `.claude/settings.json` and the `model:opus` label; agent hand-back sections report the model ID (C0-S2 revision, Orchestrator-owned).

## Alternatives considered
| Option | Why not |
|---|---|
| Full model IDs in frontmatter | Support unverified; reports of silent fallback. Revisit once verified in the installed version. |
| Floating aliases (no pin) | Silent behaviour changes mid-component; regressions impossible to attribute. |
| `inherit` for all agents | Every agent follows the Orchestrator's model; loses the Opus/Sonnet split and reviewer independence. |
| Move the reviewer to Sonnet when the dev is on Opus | Weaker judgment exactly on the hardest stories; PO chose Opus reviewer + mandatory human review instead. |

## Verification
- At each component start (and after any settings change): every agent reports its model ID; compare with the baseline table. This flips the two UNVERIFIED rows above.
- Code Reviewer checks that the commit trailer and hand-back model match the agent's alias and this ADR, and flags same-model stories as `HUMAN REVIEW REQUIRED: yes`.

## Upgrade log
| Date | Component | `opus` | `sonnet` | Reason / evidence |
|---|---|---|---|---|
| 2026-11-22 | C0 | `claude-opus-5-5` | `claude-sonnet-5-5` | Initial baseline; pinned via `.claude/settings.json` env (PO decision D4). Reviewer-independence rule D1 adopted. |

Note: QA commits `3c337fc`, `f69e135` and `d9e300c` ran on `sonnet` but carry an Opus trailer (the per-model trailer rule came later). History is not rewritten; this note is the record.

## Revisit when
A component starts, a new model family ships, or Claude Code documents full-ID support in frontmatter unambiguously.
