## Story
Closes #<!-- issue number -->
**Story id:** [CN-SM] · **Plan:** `docs/plans/<plan>.md` · **ADRs:** <!-- links or "none" -->
**Branch:** `cN-sM-<slug>` -> `cN-<component>` <!-- or component -> main -->

## What changed
<!-- 2-5 bullets. Anything outside the plan's scope is a defect, not a bonus. -->
-

## Classification
- [ ] **Lit**: touches contracts, vendor semantics, solver/invariants/verdicts, credentials, sandbox, CI config, architecture or ADRs. Product Owner review required (step 7).
- [ ] **Dark**: machine-verified only (generated code, formatting, scaffolding, covered refactors, green dependency bumps).

## Test evidence
<!-- Exact commands and the output tail. Evidence, not claims. -->
```
platform: .\gradlew.bat spotlessCheck build
engine:   uv run ruff format --check . ; uv run ruff check . ; uv run pyright ; uv run pytest
```
- [ ] QA's tests were red before implementation and are green now.
- [ ] CI is green: <!-- run link -->

## Test ownership
- [ ] **QA assertions unchanged.** No QA test was weakened, skipped or deleted.
- [ ] Import/package-only edits to QA tests (framework API moved), if any, are listed here and confirmed by the reviewer:
  <!-- file:line, old import -> new import, reason -->

## Security checklist
- [ ] No secrets, tokens, keys or real customer data in code, config, logs, exceptions, fixtures or this PR.
- [ ] Vendor credentials are only in `platform`, and only the `credentials` module touches the secret store.
- [ ] Engine and code-mode scripts reach vendors only through bindings; sandbox has no network and no secrets.
- [ ] Vendor calls are read-only (or the approved change is linked).
- [ ] Vendor input is treated as untrusted; no tokens or PII are logged.
- [ ] No new dependency without an ADR (or ADR-0004 amendment).

## Hygiene
- [ ] Diff is about <= 400 changed lines (excluding generated code and lockfiles).
- [ ] Conventional Commits with the story scope; commits carry the attribution trailer.
- [ ] Changed diagrams regenerated in draw.io via `diagrams/_src/`.
- [ ] `ApplicationModules.verify()` and ArchUnit rules still pass (platform changes).

## Review
- Code Reviewer verdict: <!-- APPROVE / REQUEST_CHANGES, link to review -->
- Human review required: <!-- yes/no and why -->
- Model ID(s) used by the authoring agent(s): <!-- see ADR-0003 -->
