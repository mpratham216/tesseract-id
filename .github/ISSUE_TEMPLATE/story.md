---
name: Story
about: A small, plannable unit of work (about <= 400 changed lines, <= 10 agent steps)
title: "[CN-SM] Short title"
---

<!-- Story format for Linear (team TES); GitHub Issues are not used. In Linear: put the story in the component's project (e.g. "C0 Foundations"), add one Lights label (Lit / Dark), one Slice label (AFK / HITL), one Agent label (<role>), and model:opus if the dev must run on Opus (then PO review is mandatory). -->

## Story
As **<role>**, I want **<capability>**, so that **<outcome>**.

## Acceptance criteria
<!-- Derived from the approved plan in docs/plans/. Never invented. Each one must be testable. -->
- [ ] ...
- [ ] ...

## Tests first
<!-- What QA writes at step 3 as the first commit on the story branch tes-<N>-<slug>, before any implementation. Each test must fail first for the right reason. -->
1. ...

## Out of scope
- ...

## Classification
- **Lit / dark:** <!-- per the lit/dark map in CLAUDE.md -->
- **Slice:** <!-- AFK, or HITL + the human step (decision, design review, PO read). Vertical, end to end; see "Slicing" in docs/process/factory.md -->
- **Layers crossed:** <!-- e.g. contract -> platform -> engine -> web -->
- **Agent:** <!-- orchestrator | architect | project-manager | java-dev | python-dev | ui-dev | ui-designer | qa | platform -->
- **Model override:** <!-- none, or model:opus (reason) -->
- **Size estimate:** <!-- changed lines, agent steps. If over the guide, say why (exception by design). -->

## Links
- Plan: `docs/plans/<plan>.md`
- ADRs: <!-- docs/adr/NNNN-... or none -->
- Contracts: <!-- contracts/ir/... , contracts/api/... or none -->
- Depends on: <!-- TES-N or none -->
