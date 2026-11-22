# ADR-NNNN: <short decision title>

- **Status:** Proposed | Accepted | Superseded by ADR-XXXX | Deprecated
- **Date:** YYYY-MM-DD
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [CN-SM] link to issue · link to plan in `docs/plans/`
- **Lit:** yes (every ADR is read by the Product Owner)

## Context
What forces are at play: the problem, constraints (security boundary, delivery plan, team size), and what happens if we do nothing. Facts only; cite sources.

## Decision
One or two sentences in the active voice: "We will ...". Then the specifics a developer needs (module names, versions, interfaces, rules).

## Consequences
- **Positive:** what gets easier or safer.
- **Negative / costs:** what gets harder; be honest.
- **Follow-ups:** stories, tests or ADRs this decision creates.

## Alternatives considered
| Option | Why not (or why later) |
|---|---|
| ... | ... |

## Verification
How we will know the decision holds, preferably by machine:
- tests or rules that enforce it (e.g. ArchUnit, `ApplicationModules.verify()`, contract tests, CI job);
- facts checked while writing this ADR, each marked **VERIFIED** (with source URL) or **UNVERIFIED**.

## Revisit when
The concrete trigger that would make us reopen this decision.
