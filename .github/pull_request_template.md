## Story
Closes TES-<!-- Linear issue number -->
**Story id:** [CN-SM] · **Plan:** `docs/plans/<plan>.md` · **ADRs:** <!-- links or "none" -->
**Branch:** `tes-<N>-<slug>` -> `main` · **QA tests-first commit:** <!-- sha -->

## What changed
<!-- 2-5 bullets. Anything outside the plan's scope is a defect, not a bonus. -->
-

## Classification
Per the lit/dark map in [CLAUDE.md](https://github.com/mpratham216/tesseract-id/blob/main/CLAUDE.md#lit--dark-map-single-source-other-docs-link-here) (the single source; do not restate it here).
- [ ] **Lit**: Product Owner review required (step 7).
- [ ] **Dark**: machine-verified only.
- [ ] **AFK** slice (merges without the PO when CI is green and both reviews pass) / [ ] **HITL** slice, human step: <!-- decision, design review, PO read -->
- [ ] **Same model** for dev and reviewer (e.g. issue labelled `model:opus`): Product Owner review required regardless of lit/dark.

## Test evidence
<!-- Run each command separately and paste the output tail of each. Do not chain with ';'. -->
Platform (from `platform/`):
- [ ] `.\gradlew.bat spotlessCheck build`

Engine (from `engine/`):
- [ ] `uv lock --check`
- [ ] `uv run --locked ruff format --check .`
- [ ] `uv run --locked ruff check .`
- [ ] `uv run --locked pyright`
- [ ] `uv run --locked pytest`

- [ ] QA's tests were red before implementation and are green now.
- [ ] CI is green: <!-- run link -->

## Test ownership
- [ ] **QA assertions unchanged.** No QA test was weakened, skipped or deleted.
- [ ] Import-line-only edits to QA tests (framework API moved; simple name unchanged), if any, are listed below and verified by the reviewer:
  <!-- file: old.FQN -> new.FQN (reason) -->

## Security checklist
- [ ] No secrets, tokens, keys or real customer data in code, config, logs, exceptions, fixtures or this PR.
- [ ] Vendor credentials only in Vault, read only by the `credentials` module; `.env` holds only local infrastructure values.
- [ ] Engine and code-mode scripts reach vendors only through bindings; the engine receives no vendor values; sandbox has no network and no secrets.
- [ ] Vendor calls are read-only, or the write is approved in the story's plan (link).
- [ ] Vendor input is treated as untrusted; no tokens or PII are logged.
- [ ] No new dependency without an ADR (or ADR-0004 amendment).

## Hygiene
- [ ] Diff is about <= 400 changed lines (excluding generated code and lockfiles), or the exception is stated in the story.
- [ ] Conventional Commits with the story scope; the trailer names the model the agent actually ran on (ADR-0003).
- [ ] Changed diagrams regenerated in draw.io via `diagrams/_src/`.
- [ ] `ApplicationModules.verify()` and ArchUnit rules still pass (platform changes).

## Review
- Greptile, or backup `/code-review` when Greptile cannot review: <!-- which one reviewed the latest commit? backup: its model ID (and whether it differs from the author's); each finding fixed or dismissed (by code-reviewer) with reason -->
- Code Reviewer verdict: <!-- APPROVE / REQUEST_CHANGES, link to review -->
- Human review required: <!-- yes/no and why (lit, or same model) -->
- Model ID(s) used by the authoring agent(s): <!-- e.g. claude-sonnet-5-5 -->
