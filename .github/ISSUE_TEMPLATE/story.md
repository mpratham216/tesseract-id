---
name: Story
about: A small, plannable unit of work (about <= 400 changed lines, <= 10 agent steps)
title: "[CN-SM] Short title"
labels: ["type:story"]
---

<!-- Also add: component:Cn, lit or dark, agent:<role>, and model:opus if the dev must run on Opus (then PO review is mandatory). Set the milestone (Cn ...) and add to the "Tesseract delivery" project. -->

## Story
As **<role>**, I want **<capability>**, so that **<outcome>**.

## Acceptance criteria
<!-- Derived from the approved plan in docs/plans/. Never invented. Each one must be testable. -->
- [ ] ...
- [ ] ...

## Tests first
<!-- What QA writes at step 3 on branch cN-sM-<slug>-tests, before any implementation. Each test must fail first for the right reason. -->
1. ...

## Out of scope
- ...

## Classification
- **Lit / dark:** <!-- per the lit/dark map in CLAUDE.md -->
- **Agent:** <!-- orchestrator | architect | project-manager | java-dev | python-dev | qa | platform -->
- **Model override:** <!-- none, or model:opus (reason) -->
- **Size estimate:** <!-- changed lines, agent steps. If over the guide, say why (exception by design). -->

## Links
- Plan: `docs/plans/<plan>.md`
- ADRs: <!-- docs/adr/NNNN-... or none -->
- Contracts: <!-- contracts/ir/... , contracts/api/... or none -->
- Depends on: <!-- #N or none -->
