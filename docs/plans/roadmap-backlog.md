# Tesseract roadmap backlog (TES-18)
*Draft for Product Owner approval, 24 Nov 2026. Data: [roadmap-backlog.json](roadmap-backlog.json); presentation: [roadmap-backlog.html](roadmap-backlog.html) (open it in a browser).*

Nothing here is in Linear yet. After the PO approves, the Orchestrator creates the issues from the JSON. Every story starts in **Backlog**; it moves to **Todo** only after its plan is approved. Acceptance criteria are taken from the delivery plan "Done when" column and the C0 plan; where the sources say nothing the story has no criteria and a question instead. `size_lines` are my estimates, not from any plan.

## Milestones
| Milestone | Target | Components | Stories |
|---|---|---|---|
| M1 Proof | 2027-01-15 | C0, C1, C2, C3, C4, C5, C6 | 41 |
| Pilot | 2027-04-15 | UI, C7, C10, C12, C13 | 19 |
| v1.0 | 2027-08-15 | C8, C9, C11, C14, C15, C16 | 23 |

M1 Proof = C1 to C6 plus the open C0 items. Pilot = C7, C10, C12, C13 and the basic console (`UI`). v1.0 = C8, C9, C11, C14, C15, C16.

## Sizing check
- 83 stories in total. M1 has 41 stories, 32 of them dev stories, for about 7 weeks and two dev lanes (max 2 dev stories in flight): over 2 per lane per week. **M1 will slip unless scope or the cap changes (Q9).**
- C1 to C6 have been split to about 400 changed lines or less per story; C7 to C16 are story-level and will be re-split when planned.

## Per-agent plan
Every story goes: PM story, Architect plan (PO approves), QA failing tests first, dev implements, gates, Greptile + code-reviewer, PO review if lit, merge. So the Architect, QA and code-reviewer appear in every milestone; the table lists what is *distinctive*.

| Agent | M1 Proof | Pilot | v1.0 |
|---|---|---|---|
| **Project Manager** | Create issues from this JSON after approval; keep Backlog to Todo in step with plan approval; weekly sprint report | Same; re-split C7 to C13 stories before planning | Same; re-split C8, C9, C11, C14 to C16 |
| **Architect** | IR schema (C1-S1, S2), sandbox ADR (C4-S1), plans for all M1 stories | IR extension for Ping (C7-S3), ChangeSet contract (C10-S1), plans | Plans for C8 to C16, design-system direction |
| **QA** | Golden files (C1-S3), mock vendor (C2-S6), CA golden scenarios (C5-S5), pen tests (C4-S6), e2e (C3-S7, C4-S7); tests first on every story | Tests first; reproducibility tests (C12-S4) | What-If cross-check (C11-S5), e2e verdict review (C15-S3) |
| **Java dev** | Gradle lockfile (C0-S9), Java codegen (C1-S4), broker and host (C2), Entra connector (C3), binding endpoint (C4-S2) | PingOne/PingFed connectors, evidence store (C12-S3), intake (C13) | Intune (C8-S1), Saviynt (C9-S1) connectors |
| **Python dev** | Pydantic codegen (C1-S5), SDK and sandbox (C4), CA evaluator (C5, Opus), accuracy harness (C6) | PingOne evaluator, federation seam (Opus), diff/replay (C10), verdict rules (C12) | Device and Saviynt models (Opus), Z3 and invariants (C11, Opus), AI edges (C14) |
| **Platform** | Git hooks (C0-S7), OSV on Gradle (C0-S10), e2e port clash, uv pin, IR contract tests in CI (C1-S6), accuracy in CI (C6-S5) | Little: CI wiring only | Non-prod, prod, observability, hardening (C16) |
| **UI dev** (not active today, Q2) | none | Basic console (UI-S1 to S3) | Design system and full console (C15) |
| **Code reviewer / Greptile** | Every story; Opus devs on C5 and C6-S1, S3 mean PO review is mandatory | Same | Same |

### Who waits on whom
- QA waits for the approved plan (no tests without it); the dev waits for QA's pushed commit.
- Platform (C1-S6) waits for both codegen stories; Python dev (C5) waits for Pydantic models; C6 waits for the Entra sign-in reader (C3-S5) and the evaluator.
- The PO is the shared bottleneck: every plan and every lit story waits on PO review. Almost all of these stories are lit.
- All Python and Java stories are blocked on the IR (C1-S1, C1-S2), so Architect work on the IR is first.

### Parallel lanes in M1
- Lane A (Java): C2 broker, host, mock vendor, snapshots, then C3 Entra.
- Lane B (Python): after C1-S5, C5 evaluator, then C6.
- C4 can start with its ADR spike at once and needs Java C2 for the binding endpoint.

## Critical path
M1: `C1-S1 -> C1-S2 -> C1-S3 -> C1-S5 -> C5-S1 -> C5-S2 -> C5-S4 -> C6-S2 -> C6-S3 -> C6-S5` (reading left to right). 10 sequential stories before M1; C3-S5 (sign-in logs) must also be done by C6-S1.
Full backlog longest chain is 16 stories long and runs through C10 to C12 to C13 to C16, so Pilot depends on the C5 evaluator and ChangeSet diff.

## Dependency check
Validated by script: unique story ids, no dangling references, no cycles (see the hand-back for output).

## Questions for the Product Owner
Q1. CyberArk is in the product scope but has no component row in the delivery plan. Which component and milestone should cover it, or is it out of scope for v1.0? No stories were invented for it.
Q2. UI vs C15: the delivery plan keeps UI/UX agents inactive until C15 (v1.0), but the Pilot milestone needs a basic console. Activate the UI agent at Pilot, and is C15 built on the basic console or a rewrite? Who owns design?
Q3. M1 headline says 'matches Entra on X% of real sign-ins'. What is X, and may CI run on real sign-ins or only on a synthetic corpus (fixtures are synthetic, no PII)?
Q4. Dev environments: is the Entra dev tenant created (PO task, delivery plan section 4)? PingOne trial, an Intune-licensed tenant and Saviynt access are needed by C7, C8 and C9 and are not mentioned anywhere.
Q5. Is PingFederate in scope, or PingOne only (the client runs PingOne)?
Q6. IR v0 lists Entra objects only. Ping, Intune, Saviynt and ChangeSet need IR extensions (planned as C7-S3 and C10-S1). Confirm these are lit contract changes.
Q7. C13 is assigned wholly to Pilot, but the plan sequences CI gate, then proxy, then change feed. Is Pilot the CI gate only? Which IaC (Terraform only)?
Q8. C5 'every condition and grant type we support': which are supported, and is an unsupported one an error or RISK? Are session controls in scope?
Q9. Capacity: M1 has 32 dev stories (41 in total) to finish between 2026-11-24 and 2027-01-15 (about 7 weeks) with at most 2 dev stories in flight, i.e. 16 per lane, over 2 per lane per week. Confirm the date, descope M1, or lift the cap?
Q10. Sign-in logs are PII: what window, retention and storage rules apply to C3-S5, C6 and the evidence store?
Q11. C0 open items: e2e port clash (which ports?) and hash-pin uv (CI, Docker or both; by what digest) are not described in the sources, so their acceptance criteria are empty.
Q12. C12 explanations: deterministic templates in C12 with AI wording only in C14?
Q13. Delta sync (C2-S5), observability scope (C16-S3) and pentest ownership (C16-S4) have no defined behaviour in the sources; they stay at title level until planned.

### Per-story questions
- `C0-S9`: Dependency locking for all configurations, or runtime classpath only? (Architect to settle in the plan)
- `C0-S11`: Which ports clash, with what (host service or two stacks), and where is it reproduced? The sources give no detail, so no acceptance criteria are written.
- `C0-S12`: Pin what exactly: the uv version/installer in CI workflows, in Dockerfiles, or both? Pin by hash of the release artifact or image digest? No acceptance criteria written until answered.
- `C1-S1`: Which JSON Schema dialect and what IR versioning rule? (Architect decides in the plan/ADR; PO approves)
- `C1-S4`: Which codegen tool? (Architect picks in the plan, ADR if it changes a baseline)
- `C2-S5`: Delta semantics are not defined in the sources: per-vendor change tokens (Graph delta) or hash diff of full reads? No criteria written until the plan decides.
- `C3-S1`: PO prerequisite: is the Entra dev tenant (M365 Developer Program) created? Delivery plan section 4 says the PO creates it.
- `C3-S5`: Sign-in logs are PII. What time window, retention and storage rules apply, and are real sign-ins allowed outside the tenant owner's environment?
- `C4-S1`: Spike budget and exit criteria are not stated. What evidence does the PO need to approve the choice?
- `C4-S4`: Who builds the runner container image and its compose wiring: python-dev or the platform agent?
- `C5-S1`: Which sign-in context fields are in scope for S0? (Architect to list in the plan)
- `C5-S2`: Which assignment kinds are supported (guests, directory roles, agents/workload identities)?
- `C5-S3`: The supported condition list is not defined in the sources. The plan must list it; how should an unsupported condition be reported (error, RISK)?
- `C5-S4`: Are session controls in scope for S0?
- `C6-S3`: The M1 headline says 'X%'. What is the target accuracy for M1?
- `C6-S5`: CI cannot hold real sign-ins (fixtures are synthetic, no PII). Does CI run on a synthetic corpus and the real-tenant run stay local? Also check the 2,000 free Actions minutes budget.
- `UI-S1`: No UI agent is active before C15 (delivery plan). Activate the UI/UX developer for the basic console, and who owns the designer role?
- `UI-S1`: What exactly is the 'basic console' (read-only verdict viewer only)? The sources do not define it.
- `UI-S2`: How do users sign in to the console (platform auth model is not yet planned)?
- `C7-S1`: PO prerequisite: PingOne trial environment created?
- `C7-S2`: Is PingFederate in scope or PingOne only? The client runs PingOne; the delivery plan says 'PingOne / PingFederate'.
- `C7-S3`: IR v0 lists no Ping objects. Confirm this is an IR v1 contract change reviewed by the PO.
- `C8-S1`: PO prerequisite: Intune-licensed dev tenant available?
- `C9-S1`: PO prerequisite: Saviynt dev/trial access? Not mentioned in section 4 of the delivery plan.
- `C10-S1`: Which change sources must a ChangeSet represent at Pilot (Terraform plan only)?
- `C12-S2`: Are C12 explanations deterministic templates, with AI wording only added in C14?
- `C13-S2`: Which Terraform providers and IaC tools must be supported at Pilot?
- `C13-S3`: Is the proxy in the Pilot milestone or later? Delivery plan lists C13 as CI gate, then proxy, then change feed, but the milestone gives C13 as a whole to Pilot.
- `C13-S4`: Which change-feed sources (Entra audit log, Ping, Saviynt)?
- `C15-S1`: Is the design system built on top of the basic console (UI) or does it replace it? Who owns design (no designer agent exists)?
- `C16-S1`: Confirm Azure for non-prod (delivery plan section 4 asks the PO to confirm).
- `C16-S3`: What observability scope (logs, metrics, traces, alerts)? Not defined in the sources.
- `C16-S4`: Internal or external pentest, and who commissions it?
