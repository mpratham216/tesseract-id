# ADR-0003: Agent model versions and upgrade policy

- **Status:** Proposed (becomes Accepted when the Product Owner approves C0-S1)
- **Date:** 2026-11-22
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [C0-S1] https://github.com/mpratham216/tesseract-id/issues/1 · agent files in `.claude/agents/`
- **Lit:** yes (changes the behaviour of every loop)

## Context
Agents are defined in `.claude/agents/*.md` with a `model:` frontmatter field. The delivery plan assigns Opus to judgment roles (Architect, Code Reviewer, Python dev for vendor-semantics and solver stories) and Sonnet to Java dev, Python dev, QA, Platform and Project Manager. The Code Reviewer deliberately runs on a different model from the devs.

A silent model change mid-component would change agent behaviour while QA tests, plans and review rubrics stay the same, which makes regressions hard to attribute. We need reproducibility without freezing on old models forever.

## Facts checked
| Fact | Status | Source |
|---|---|---|
| Subagent `model:` accepts the aliases `sonnet`, `opus`, `haiku`, or `inherit` | **VERIFIED** | https://code.claude.com/docs/en/sub-agents |
| Aliases "point to the recommended version for your provider and update over time"; to pin, use a full model name or set `ANTHROPIC_DEFAULT_OPUS_MODEL` / `ANTHROPIC_DEFAULT_SONNET_MODEL` | **VERIFIED** (the page's own alias-to-version table is inconsistent between language versions, so it was not used) | https://code.claude.com/docs/en/model-config |
| Subagent `model:` frontmatter accepts a **full model ID** (e.g. `claude-opus-5-5`) | **UNVERIFIED**: sources conflict. A release note quoted for Claude Code v2.1.74 says frontmatter `model:` accepts the same values as `--model`, including full IDs; a docs issue says the subagent docs still list aliases only; a later bug report says a full ID in frontmatter was silently ignored and the agent ran on another model. | https://claudeissues.com/issue/33703-docs-subagent-docs-still-restrict-model-to-aliases-instead-of-full-model-ids · https://claudeissues.com/issue/91890-bug-subagent-frontmatter-model-claude-opus-4-8-silently-ignored-subagent-runs-on · https://github.com/anthropics/claude-code/issues/10993 |
| Claude Sonnet 5.5 exists, API ID `claude-sonnet-5-5`, released 2026-09-28 | **VERIFIED** | https://platform.claude.com/docs/en/models/sonnet-5-5/overview |
| Claude Opus 5.5 API ID `claude-opus-5-5` | **VERIFIED** (model ID reported by the running Architect session on 2026-11-22; no doc URL fetched) | n/a |
| `opus` and `sonnet` aliases currently resolve to Opus 5.5 and Sonnet 5.5 in this installation | **UNVERIFIED** (the docs table is stale; check `/model` in the installed Claude Code version) | https://code.claude.com/docs/en/model-config |

## Decision
1. **Agent files use aliases only:** `model: opus` or `model: sonnet` (as they do today). We do not put full model IDs in frontmatter, because support is unverified and a silently ignored value is worse than a known alias.
2. **Today's baseline (component C0):**

   | Alias | Model | API ID | Used by |
   |---|---|---|---|
   | `opus` | Claude Opus 5.5 | `claude-opus-5-5` | Architect, Code Reviewer, Python dev on vendor-semantics and solver stories |
   | `sonnet` | Claude Sonnet 5.5 | `claude-sonnet-5-5` | Java dev, Python dev (default), QA, Platform, Project Manager |

3. **Upgrade policy:**
   - Model upgrades are **deliberate**: they happen **only at the start of a component** (never mid-component, never mid-story).
   - Each upgrade is recorded in the log below: date, component, old -> new, reason, and the evidence (e.g. the previous component's QA suite re-run green with the new model on a sample story).
   - Changing which alias a role uses is also an ADR log entry.
   - The Code Reviewer must stay on a different model from the devs whose work it reviews.
4. **Making it enforceable (proposal for the Product Owner):** because aliases float, pin them in the project's Claude Code settings `env` with `ANTHROPIC_DEFAULT_OPUS_MODEL=claude-opus-5-5` and `ANTHROPIC_DEFAULT_SONNET_MODEL=claude-sonnet-5-5`. An upgrade is then a one-line, reviewable settings change made at a component start. The Architect does not edit configuration; the PO or Orchestrator applies this if approved.
5. **Evidence in hand-backs:** every agent hand-back states the model ID it ran on, so the log can be checked against reality.

## Consequences
- **Positive:** reproducible agent behaviour within a component; upgrades are attributable; the reviewer/dev model split is explicit.
- **Negative:** we may run a component on an older model for a few weeks; pinning via env vars is one more config item to maintain; if pinning is not adopted, aliases can still drift silently between sessions.
- **Follow-ups:** PO decision on pinning (item 4); add "model ID used" to agent hand-back sections in a later C0-S2 revision (Orchestrator owns `.claude/agents/`).

## Alternatives considered
| Option | Why not |
|---|---|
| Full model IDs in frontmatter | Support unverified; reports of silent fallback. Revisit once verified in the installed version. |
| `inherit` for all agents | Every agent would follow the Orchestrator's model; loses the deliberate Opus/Sonnet split and the reviewer-differs-from-dev rule. |
| Always float on latest aliases | Silent behaviour changes mid-component; regressions impossible to attribute. |

## Verification
- Spot check at each component start: run `/model` (or ask each agent to report its model ID) and compare with the table above.
- Reviewer checks that hand-backs report a model ID that matches this ADR.

## Upgrade log
| Date | Component | `opus` | `sonnet` | Reason / evidence |
|---|---|---|---|---|
| 2026-11-22 | C0 | Claude Opus 5.5 (`claude-opus-5-5`) | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Initial baseline |

## Revisit when
A new model family ships, Claude Code documents full-ID support in frontmatter unambiguously, or a component starts.
