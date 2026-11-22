---
name: Story
about: A small, plannable unit of work (about <= 400 changed lines, <= 10 agent steps)
title: "[CN-SM] Short title"
labels: ["type:story"]
---

<!-- Also add: component:Cn, lit or dark, agent:<role>. Set the milestone (Cn ...) and add to the "Tesseract delivery" project. -->

## Story
As **<role>**, I want **<capability>**, so that **<outcome>**.

## Acceptance criteria
<!-- Derived from the approved plan in docs/plans/. Never invented. Each one must be testable. -->
- [ ] ...
- [ ] ...

## Tests first
<!-- What QA writes at step 3, before any implementation. Each test must fail first for the right reason. -->
1. ...

## Out of scope
- ...

## Classification
- **Lit / dark:** <!-- lit (why) or dark -->
- **Agent:** <!-- architect | java-dev | python-dev | qa | platform | project-manager -->
- **Size estimate:** <!-- changed lines, agent steps -->

## Links
- Plan: `docs/plans/<plan>.md`
- ADRs: <!-- docs/adr/NNNN-... or none -->
- Contracts: <!-- contracts/ir/... , contracts/api/... or none -->
- Depends on: <!-- #N or none -->
