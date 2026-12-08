# Plan: VS-A2 Verdict end to end (PASS/RISK with approximations flagged)

**Status:** Approved by the PO 2026-12-08 (factory step 2; answers in section 11b). **HITL**: the verdict rule, the contracts and the console code that renders a verdict are lit (CLAUDE.md lit/dark map; ADR-0005 rule 4).
**Story:** Linear TES-66 `[VS-A2] Verdict end to end` · branches `tes-66-vs-a2a-verdict`, then `tes-66-vs-a2b-approximations` (split, section 8) · slice A = A1 (TES-65, merged in PR 60), **A2** (this), A3 (TES-67: bad input and engine-down errors; uses the failure classes fixed in section 9).
**Decisions already taken (not reopened):** the A1 plan's Q1-Q5 and its "Answered" list; ADR-0007 rule 3 (`build_verdict` is the only verdict constructor; any approximation used gives RISK); ADR-0010 (bytes-only port, platform-to-engine channel outside `egress`, no auth until C16).
**ADRs:** none new. T0 added a follow-up line to ADR-0007 (uploads: the engine computes `contentHash` and the platform cross-checks it; C3 still decides it for connector snapshots; Q4) and changed ADR-0010 point 5 (reply cap 64 KiB -> 1 MiB, set in A2b; Q6). Contract drafts: section 13.

## 1. Goal
The same tracer path as A1 (console -> platform -> engine) now carries a **real verdict**: the engine reads the snapshot, collects the approximations it holds (`collect_approximations`), passes a candidate through `build_verdict`, and returns PASS or RISK with its `snapshotRef`. The platform checks the reply against hand-written Java records and passes the bytes through; the console shows the verdict with `VerdictBadge`, the reasons, and (A2b) the list of approximations, all verbatim. FAIL is not reachable in A2 (no invariant exists before C11).

## 2. Scope
**In:**
- Contract: one response document `verification.json` = `{irVersion, counts, verdict}` (counts kept from A1, verdict from `verdict.json`). `echo.json` and its goldens are deleted in the same commit.
- Engine: `verify` returns the verification; `contentHash` and `snapshotId` per Q3/Q4; candidate per Q1/Q2; `build_verdict(candidate, collect_approximations(snapshot))`.
- Platform: reads the engine reply with `IrJson` into new records `Verification` and `EntityCounts` (package `ir`, beside the existing `Verdict`), checks `verdict.snapshotRef.contentHash` against its own SHA-256 of the forwarded bytes, then returns the engine bytes unchanged. Any failure is the existing `EngineException` -> 502, empty body, no log.
- Console: the verify page shows `VerdictBadge` (exact strings only), the reasons, `snapshotRef` and the A1 counts; A2b adds the approximations table.

**Out (named so nobody adds them):** FAIL, invariants, evaluators, SMT (C5, C11); stored proofs or counterexamples and an evidence store (C12); plain-English explanations (C12); persistence of snapshots or verdicts (C3, UI-8a); error bodies, per-status console messages, engine-down/timeout mapping, engine body cap, Tomcat `max-swallow-size` (A3); authentication, CSRF, per-request heap limits (UI-7/A3, PR 60 deferral 4); a canonical-tree hash (ADR-0007 rule 6, C3); the console sorting, counting or summarising approximations.

## 3. Contracts (lit; Architect drafts them in T0 after the PO answers)
| File | Change |
|---|---|
| `contracts/ir/v0/verification.json` | **New**: `{counts: EntityCounts, irVersion, verdict: verdict.json}`, all required, `additionalProperties: false`. `EntityCounts` moves here from `echo.json` unchanged. Section 7 keywords only |
| `contracts/ir/v0/echo.json`, `golden/echo-*.json` | **Deleted** (replaced, not kept beside: one response shape) |
| `contracts/ir/v0/golden/verification-minimal.json`, `-full.json`, `-approximated.json` | **New** expected replies for `snapshot-minimal` (PASS), `snapshot-full` (PASS: one tenant, all 11 coverage items `complete`, nothing approximated) and `snapshot-approximated` (RISK, approximations listed in `_order`). `contentHash` = SHA-256 of the golden snapshot file's bytes (LF; `.gitattributes` forces `eol=lf`) |
| `contracts/ir/v0/verdict.json` | **Unchanged** (Q1 = A) |
| `contracts/api/engine.yaml` | `POST /verify` 200 -> `verification.json`; summary/description updated; 400 unchanged |
| `contracts/api/platform.yaml` | `POST /api/verifications` 200 -> `verification.json`; adds `502` (engine reply unusable; empty body; A3 defines bodies); summary updated |

Lock-step (ADR-0006 rule 7): `verification.json`, the goldens, the deletions, the Java records' `IrStructuralTest`/`IrRoundTripTest` rows and the engine `SCHEMAS`/`GOLDENS` lists land together in QA's red commit (A1 section 3 precedent).

## 4. Files and modules per layer
| Layer | Path | Change | Owner | Lit/dark |
|---|---|---|---|---|
| Contracts | section 3 files | in QA's red commit, from the Architect's T0 copy | QA | lit |
| Engine | `engine/src/tesseract_engine/verify.py` | returns the generated verification model; `hashlib.sha256(body)`; `snapshotId` per Q3; candidate per Q1/Q2; calls `collect_approximations` and `build_verdict` only (no other verdict construction: ADR-0007 rule 3) | Python dev | **lit** (verdict rule) |
| Engine | `engine/src/tesseract_engine/main.py` | `response_model` -> verification model; 400 path unchanged | Python dev | dark |
| Engine | `engine/src/tesseract_engine/ir/generated/verification.py` (new), `echo.py` (deleted) | `codegen` output, never hand-edited | Python dev | dark (generated) |
| Platform | `platform/.../ir/Verification.java`, `EntityCounts.java` | hand-written records + `Checks` (counts >= 0; `verdict` required); structural and round-trip tests cover them | Java dev | dark (ADR-0006) |
| Platform | `platform/.../verification/VerificationController.java` | after `engine.verify`: `IrJson.read(reply, Verification.class)`; SHA-256 of the request bytes must equal `verdict.snapshotRef.contentHash`; else `EngineException`; return the **engine bytes** unchanged | Java dev | **lit** |
| Platform | `platform/.../verification/HttpEngineClient.java` | response cap per Q6 (one constant) | Java dev | lit (ADR-0010) |
| Web | `web/src/api/generated/` | regenerated from `platform.yaml` | UI dev | dark (generated) |
| Web | `web/src/features/verify-echo/EchoPage.tsx` -> `web/src/features/verify/VerifyPage.tsx` (+ story, `App.tsx`) | rename; runtime shape check extended to the verdict; `VerdictBadge` with `verdict.result`; reasons and `snapshotRef` as text; A1 counts table kept; PASS note per Q1 | UI dev | **lit** (renders a verdict) |
| Web (A2b) | same page | approximations table (`kind`, entity or tenant, pointer or entity type, reason), rows in response order; no count computed | UI dev | **lit** |
| Diagram | `diagrams/` container diagram | label of the platform -> engine edge: "snapshot bytes -> verification (verdict)" | Architect | lit |

## 5. Seams (public; QA tests only through these; same as A1)
| # | Seam | Used by |
|---|---|---|
| S1 | Browser on `vite preview` -> real platform -> real engine (compose) | stack e2e (tracer) |
| S2 | Engine `POST /verify` via FastAPI `TestClient` | engine tests |
| S3 | Platform `POST /api/verifications` via MockMvc, stub `EngineClient` | platform tests |
| S4 | `HttpEngineClient` against `MockRestServiceServer` | adapter cap test |
| S5 | Browser on `vite preview` with `page.route('/api/verifications')` | console tests |
| S6 | Structural, round-trip, schema, freshness and module checks (existing harnesses) | contract tests |

## 6. QA test list, TDD order (red before green)
**A2a**
1. **Tracer (S1)** `web/tests/stack/verdict.spec.ts` (replaces `echo.spec.ts`): send `snapshot-approximated.json`; the page shows the RISK badge (`data-verdict="RISK"`), reason `approximationUsed` and the `contentHash` from `golden/verification-approximated.json`. A second case sends `snapshot-minimal.json` and sees PASS plus the Q1 note.
2. (S2) each of the three golden snapshots -> 200; `strict_loads(response)` equals `strict_loads(golden/verification-*.json)`.
3. (S2) `contentHash` = `sha256:` + hex of the exact request bytes: the same snapshot with one extra space between tokens gives a different hash and the same verdict otherwise.
4. (S2) property (Hypothesis, existing strategies): for any valid snapshot, the reply's `result` is RISK **iff** `collect_approximations` is non-empty; PASS never carries approximations; FAIL never appears.
5. (S2) A1's negatives still give 400 with the fixed body (unchanged test, kept green).
6. (S6) engine: `verification.json` and its goldens in `SCHEMAS`/`GOLDENS`; `echo.json` entries removed; generated `verification.py` fresh; `EntityCounts` names equal the `EntityType` enum (A1 test 5 moved).
7. (S6) platform: `verification.json, Verification` row in `IrStructuralTest`; `IrRoundTripTest` reads and rewrites each verification golden to an equal tree.
8. (S3) stub returns `verification-approximated` golden bytes -> 200, body **byte-equal** to the stub's bytes, `application/json`.
9. (S3) stub reply that is not a valid `Verification` (wrong `result`, a PASS carrying `approximations`, extra property, negative count) -> 502, empty body, no log line naming the class or text (EngineFailureTest pattern).
10. (S3) stub reply valid but `contentHash` differs from SHA-256 of the request bytes -> 502, empty body.
11. (S5) routed RISK reply: badge RISK, reasons and `snapshotRef` shown verbatim; routed PASS reply: badge PASS and the Q1 note.
12. (S5) routed reply with `result: "pass"`, `"FAILED"`, missing `verdict` or non-object `verdict` -> no PASS anywhere on the page (UNKNOWN badge or the failed state) (ADR-0005 rule 4).
13. (S6) client regeneration gives no diff (A1 test 15, unchanged).

**A2b**
14. (S5) routed RISK reply with entity and coverage approximations: one table row per item in response order, each cell verbatim; no total shown.
15. (S5) an approximation with an unknown `kind` or a non-string cell -> failed state, page does not blank.
16. (S4) engine reply of 1 MiB - 1 byte passes; 1 MiB + 1 byte -> `EngineException` (per Q6; replaces A1's 64 KiB case).
17. (S2) a valid snapshot with 2,000 approximated facts produces a reply under the Q6 cap (guards the cap choice).

## 7. Tasks
| # | Task | Agent | Lit/dark |
|---|---|---|---|
| T0 | After PO answers: `verification.json`, OpenAPI edits, ADR-0007 note / ADR-0010 point 5 if chosen, diagram label | Architect | lit |
| T1 | A2a red commit: tests 1-13 + section 3 lock-step files + goldens | QA | lit (contract, goldens) |
| T2 | Engine `verify`, endpoint, regenerated models | Python dev | lit (verdict rule) |
| T3 | `Verification`/`EntityCounts` records, controller check | Java dev | lit |
| T4 | Regenerated client, `VerifyPage` with badge, reasons, snapshotRef | UI dev | lit |
| T5 | A2a reviews, PO lit read, merge | Orchestrator, PO | HITL |
| T6 | A2b red commit: tests 14-17 | QA | dark |
| T7 | A2b: cap constant (platform), approximations table (web) | Java dev, UI dev | lit |
| T8 | A2b reviews, PO lit read, merge | Orchestrator, PO | HITL |

Order: T0 -> T1 -> T2, T3, T4 in parallel worktrees (one story) -> T5 -> T6 -> T7 -> T8.

## 8. Size estimate and split
Excluding generated code, lockfiles, T0 docs and contracts. A1 was planned at ~500 and landed at ~1,120 (760 test lines), so test lines are estimated higher here.
- **A2a:** goldens ~45 · engine ~25 + tests ~70 · platform ~50 + tests ~90 · web ~45 + tests ~75 -> **~400 (range 360-480)**.
- **A2b:** platform ~5 + tests ~25 · engine tests ~25 · web ~35 + tests ~60 -> **~150**.
- One story would be ~550 and over the limit, so it is split vertically: A2a carries the verdict through every layer; A2b widens it (approximations shown, cap sized for them). If A2a passes ~400, the dev stops and reports (no size exception is stated for A2a); fallback (PO decides): move test 12's extra cases to A2b, never a layer split.

## 9. Error shapes A2 fixes for A3
A2 fixes the **failure classes and statuses**; A3 fixes the **bodies** and the engine-down mapping.
| Case | Status (fixed by A2) | Body | Owner of the rest |
|---|---|---|---|
| Not a valid snapshot (platform `IrJson`) | 400 | empty | A3 body |
| Over 4 MiB / not `application/json` | 413 / 415 | empty | A3 body; Tomcat swallow size A3 |
| Engine 400 (should not happen: platform checked first) | 502 | empty | A3 |
| Engine reply: non-200, wrong type, over cap, not a valid `Verification`, hash mismatch | **502** (one `EngineException`, no log; PR 60 fix 1 kept) | empty | A3 body |
| Engine down, connect or read timeout | today 502 via `EngineException` | empty | **A3** may split to 503/504 |
| Engine `/verify` 400 body | `{"error":"rejected"}` (unchanged) | fixed | A3 may replace |
Rule for A3: whatever body it picks must hold no input text and no engine text, and the console must never show PASS for any non-200.

## 10. Risks
| Risk | Mitigation |
|---|---|
| A PASS with no invariants reads as "this change is safe" | Q1: the PO picks the rule; option A comes with a fixed note on the page; C11 replaces the candidate |
| `proofRefs` must be non-empty but no proof store exists (C12) | Q2 |
| Approximation list exceeds the reply cap on a real snapshot (each item repeats an `entityId` of up to 2 KiB, so a valid snapshot under 4 MiB can still produce a reply over 1 MiB) | Q6; test 17 covers typical id lengths. Over the cap fails closed: 502, never PASS |
| Hash covers bytes, so whitespace changes the hash | Intended (ADR-0007 rule 6: equal hash = same document); test 3 makes it explicit |
| Platform and engine disagree on hash input | Platform hashes the exact bytes it forwards (ADR-0010 point 4); test 10 |
| Golden hashes break if line endings change | `.gitattributes` `* text=auto eol=lf`; test 2 fails loudly if not |
| Generated Pydantic class name for `verification.json` | Tests use the HTTP seam. **UNVERIFIED** |
| Hey API types for a `oneOf` verdict with `const` discriminator | ui-dev checks the generated union first; runtime shape check covers it anyway. **UNVERIFIED** |

## 11. Questions for the PO (one at a time; recommendation first)
**Q1. Verdict rule in A2 (lit): what is the candidate before `build_verdict`, while no invariant exists?**
- **A (recommended):** candidate PASS; `build_verdict` turns it into RISK when any approximation is used. The page shows under a PASS the fixed note "No invariants checked yet: the snapshot was read exactly." Exercises both arms end to end; C11 replaces the candidate.
- B: always RISK in A2, using the existing reason `approximationUsed` only when approximations exist, else RISK with empty `approximations` and reason `unintendedLoss` (misuses that reason; not recommended).
- C: always RISK with a new reason `noInvariantsChecked` (schema change to `verdict.json`, Java `RISK` check and goldens; most honest, PASS stays unreachable until C11).

**Q2. (Only if Q1 = A) What goes in `proofRefs` (schema needs at least one; no proof store until C12)?**
- **A (recommended):** one fixed id naming the check that ran, `structural-check-v0` (strict parse, schema, approximation scan); documented as "not a stored artifact before C12".
- B: the snapshot's 64-hex digest (ties the proof to the document; still not a stored artifact).
- C: relax `minItems` to 0 (contradicts ADR-0007 and the `verdict-pass-no-proof` negative; not recommended).

**Q3. Who names the snapshot (`snapshotId`) when nothing is stored?**
- **A (recommended):** the engine: `snapshotId` = the 64-hex SHA-256 digest. Deterministic, so goldens are exact and the same file always gets the same id.
- B: the platform mints a random id per request and sends it to the engine (breaks the bytes-only port, ADR-0010 point 3; goldens need a matcher).
- C: a constant `upload` (no identity at all).

**Q4. Who computes `contentHash`, over which bytes?**
- **A (recommended):** the engine, SHA-256 of the exact request bytes; the platform recomputes it over the bytes it forwarded and returns 502 on mismatch. One line added to ADR-0007's follow-ups (uploads only; C3 decides for connector snapshots).
- B: the engine only; the platform trusts it (less code, no cross-check).
- C: a hash of the canonical JSON tree (ADR-0007 rule 6 defers this to C3; needs a canonicaliser on both planes).

**Q5. How much of the verdict does the console show in A2?**
- **A (recommended):** A2a badge + reasons + `snapshotRef` + counts; A2b adds the approximations table (the section 8 split).
- B: everything in one story (~550 lines, size exception like A1).
- C: badge + reasons only; approximations list waits for UI-8a.

**Q6. Engine reply cap (ADR-0010 point 5, now 64 KiB)?**
- **A (recommended):** 1 MiB constant, set in A2b with test 17; ADR-0010 point 5 updated.
- B: 4 MiB, same as the request cap.
- C: keep 64 KiB; a larger reply is a 502 until a later story.

## 11b. Answers
PO, 2026-12-08. Every answer is the recommended option:
- **Q1 = A:** the candidate is PASS; `build_verdict` turns it into RISK when an approximation is used. Under a PASS the page shows the fixed note "No invariants checked yet: the snapshot was read exactly." C11 replaces the candidate.
- **Q2 = A:** `proofRefs` = `["structural-check-v0"]`, documented as "not a stored artifact before C12".
- **Q3 = A:** the engine sets `snapshotId` to the 64-hex SHA-256 digest.
- **Q4 = A:** the engine hashes the exact request bytes with SHA-256. The platform recomputes the hash over the bytes it forwarded and returns 502 on a mismatch. ADR-0007 follow-ups get one line (uploads only; C3 decides for connector snapshots).
- **Q5 = A:** split A2a / A2b as in section 8.
- **Q6 = A:** the engine reply cap is 1 MiB, set in A2b; ADR-0010 point 5 is updated in T0.

## 12. Definition of Done (A2 specifics)
A2a: tests 1-13 green locally and in CI (including the `stack` job); gates green; PO lit read of the verdict rule, contracts and `VerifyPage`; diagram label updated. A2b: tests 14-17 green; gates green; PO lit read of the table and cap.

## 13. Contract drafts
The full T0 drafts (`verification.json`, the `engine.yaml` and `platform.yaml` path items) are in [VS-A2-contract-drafts.md](VS-A2-contract-drafts.md); QA copies them into the T1 red commit.
