# C1 · Identity IR v0: Plan
*Status: **Approved (PO, 2026-11-25)**; the PR 25 amendments (sections 4, 6.4, 7, 9, 10, 11) and the C1-S1 findings (D8) **re-approved (PO, 2026-11-26)** · Linear: TES-21 · Owner: Architect · 24 Nov 2026* · **Approval does not cover:** the backlog (TES-18), reading a real tenant, or login. Each needs its own PO approval.

**Evidence rule.** Every vendor field name, enum value and behaviour in this plan is **UNVERIFIED** unless the [evidence file](../research/c1-vendor-evidence.md) marks it otherwise: C1-S1 read the public vendor docs and records each status there. Tool claims cite the TES-21 spike (`spike/REPORT.md` in the throwaway `spike-py` worktree), read in full.

## 1. Goal
> As the two planes, we need one strict, versioned description of identity state that both read and write identically, and in which anything we cannot model exactly is impossible to mistake for fact.

Done when both sides round-trip the golden files and contract tests run in CI (delivery plan, C1).

## 2. Scope
**In:** JSON Schemas for identities, groups, CA policies, named locations, authentication strengths and methods, domain federation and devices; the sign-in record (D2); the verdict envelope (section 5); Pydantic codegen; Java records; golden and negative fixtures; contract tests.

**Out:** connectors, snapshot store and delta sync (C2, C3); CA evaluation (C5); scoring (C6); Ping, Intune-policy and Saviynt entities (C7-C9); ChangeSet (C10); invariants and full verdict rules (C11, C12); OpenAPI (no endpoint exists yet); any database table. C1 is read-only by nature: no vendor calls, no writes.

## 3. v0 entities
Every entity also has `id`, `provenance` and `fidelity` (sections 4-6). `Fact<X>` is the exact-or-approximated union of section 5. Names are ours; the vendor mapping is settled in C1-S1.

| Entity | Fields | C3 (Entra read) | C5 (CA evaluator) | C6 (accuracy) |
|---|---|---|---|---|
| `User` | `accountEnabled: Fact<bool>`, `userType: Fact<member\|guest>`, `domainId: Fact<ref>` (F7) | Normalises users | User include/exclude; guest targeting; domain selects the federation trust | Subject of each replayed sign-in |
| `Group` | `membershipKind: assigned\|dynamic` | Normalises groups | Group targets; a dynamic group is a list of members, its rule is not evaluated in v0 | Same |
| `GroupMembership` | `groupId`, `memberId` (user, group, device or `opaque`, F5), `direct: bool` | Normalises membership; separate from `Group` so large groups page | Include/exclude by group, nested closure | Same |
| `RoleAssignment` (D3) | `roleId`, `principalId`, `active: Fact<bool>`, `scope: tenant\|opaque` (F1) | **Not in the C3 list today** | Role-targeted policies | Same |
| `CaPolicy` | `state: Fact<on\|off\|reportOnly>`, `conditions[]`, `grant`, `sessionControls[]` | Normalises CA policies | The evaluator's program | Joined by id to the logged policy result |
| `NamedLocation` | `definition`: `ipRanges` {`cidrs[]`, `trusted`} \| `countries` {`codes[]`, `includeUnknown`} \| `opaque` | Normalises named locations | Location conditions | Match the logged IP or country |
| `AuthStrength` | `allowedCombinations[]`: each a list of method names, or `opaque` | Normalises auth strengths | Strength grant control | Compare with logged outcome |
| `AuthMethodPolicy` | `method`, `enabled: Fact<bool>`, `targets` {`include[]`, `exclude[]`} (F3) | Normalises auth-methods policy | Which methods a user may use | Explains method mismatches |
| `UserAuthMethods` | `userId`, `methods: Fact<method[]>` | Per-user registration; **not in the C3 list** (D3) | Whether a strength is satisfiable | Not needed to replay logged methods |
| `Domain` | `name`, `authentication: managed\|federated {federation?: {issuer, mfaBehavior: Fact<MfaBehavior>}}\|opaque` | Normalises domain federation | MFA-claim input (the trust seam itself is C7) | Separates federated sign-ins |
| `Device` | `userIds[]` (= `registeredUsers`, F5), `trustType`, `compliant`, `managed`, `os`, `osVersion`, all `Fact` | Normalises devices | Device and platform conditions | Current device state only; a past sign-in uses its own logged context |
| `SignIn` (D2) | `occurredAt`, `userId`, `context` {`appId`, `clientApp`, `ip`, `country`, `device`, `signInRisk`, `userRisk` (F2), `methodsUsed[]`, all `Fact`}, `observed` {`result`, `policyResults: Fact<[]>` (F4)} | Reads sign-in logs | Reads `context` **only** | Compares C5's answer with `observed` |

**Policy conditions are a closed union, not open bags:** `users`, `applications`, `locations`, `platforms`, `clientApps`, `devices`, `signInRiskLevels`, `userRiskLevels` (F2), `opaque`. Conditions are `include`/`exclude` sets whose members are a discriminated union: `all`, `none`, `id` {`ref`}, `named` {`value`}, `opaque`. `grant` is `none`, `block`, `controls` {`operator`, `items[]`} or `opaque`; each item is `mfa`, `compliantDevice`, `hybridJoinedDevice`, `authStrength` {`ref`} or `opaque`. Operator and item meaning are C5's, never the schema's.

**`observed` and `context` are separate objects** so C5 cannot see the answer it is graded on. Application and service-principal entities are not in v0: policies refer to apps by id only.

**C1-S2b shapes** (proposed by QA, checked by the Architect against ADR-0007 and the evidence, 2026-11-27; **PO approves here**). Union tag `kind` (verdict: `result`); every named value is a closed enum from the evidence. A `CaPolicy` holds **at most one condition per `kind`** (contract check; the general value order of section 4 still sorts them, no separate sort by `kind`). If one vendor policy has several `opaque` conditions, C3 merges them into one `opaque` condition and the policy's fidelity is then approximated (only one `sourcePointer` survives).
- **Snapshot:** arrays `caPolicies`, `namedLocations`, `authStrengths`, `authMethodPolicies`, `userAuthMethods`, `domains`, `devices`; coverage `entityType` = their singulars (`userAuthMethods` unchanged). **Members** per condition: `users`, `applications` `all|none|id|named|opaque`; `locations` without `none`; `platforms`, `clientApps` `all|named|opaque`; both risk conditions `named|opaque`; `devices` and `sessionControls[]` `opaque` only. `named` values: `guestsOrExternalUsers`; `office365`, `microsoftAdminPortals`; `allTrusted`; the six platforms; five client apps; risk `low|medium|high|none`.
- **Auth:** combination `methods{methods[≥1]}|opaque` over the 16-method enum; `AuthMethodPolicy.method: Fact<method>` (unmapped configuration ids fail closed); targets members `all|id|opaque`. **Domain:** `name`; `authentication` `managed|federated{federation?}|opaque`; `federation{issuer, mfaBehavior: Fact}` exists only in the `federated` arm (a managed or opaque domain cannot carry one) and is optional there: a federated domain whose federation was not read (or has several) omits it and gets approximated `fidelity`, never "no trust" (C3 rule). Optional, not required, so C3 never has to invent a trust or drop a known `federated` to `opaque`. **Device:** every field a `Fact`, `userIds` included. **Locations:** an absent `isTrusted`/`includeUnknown...` makes the definition `opaque`, never the default false.
- **SignIn:** batch coverage `complete|incomplete{reason}`; `context.appId: Fact<ref>`; `context.device: Fact<{deviceId, trustType, compliant, managed, os}>`, each a `Fact`; `observed.result: Fact<success|failure|notApplied>`; `policyResults: Fact<[{policyId, result: known{value}|opaque}]>`. **Verdict:** `proofRefs[≥1]`, `counterexampleRef` (artifact ids); `reasons[≥1]` `approximationUsed|unintendedLoss`; `approximations[]` `entity{entityId, pointer, reason}|coverage{tenant, entityType, reason}`.

**C1-S1 findings applied (D8; F-numbers of the [evidence](../research/c1-vendor-evidence.md); rules in ADR-0007 rule 8).** F1: `scope` is `tenant` only when `directoryScopeId` is exactly `/` and `appScopeId` is null; any other value, or either property absent, is `opaque`; `active: false` rows come only from `unifiedRoleEligibilitySchedule` (C3 names both resources). F2/F8: risk `hidden` is an `opaque` condition member and an approximated context value; the sign-in log source of `userRisk` is **UNVERIFIED** (approximated until verified). F4: C3 always sends `Prefer: include-unknown-enum-members`. F7: `domainId` is exact only when the `userPrincipalName` suffix equals a `Domain.name` in the same snapshot (exact string match), else approximated (`danglingReference`); that the suffix selects the federation trust is **UNVERIFIED** and the C5 plan verifies it before a verdict relies on it. F9: a grant read without the `authenticationStrength` relationship is `opaque`. F6: no Graph beta reads; `methodsUsed` stays `notCollected`.

**Data minimisation (D4):** no display names, UPNs or email addresses in the IR. `domainId` covers what evaluation needs. `ip` is needed for locations and is PII: never logged. C3 rule: code that returns or logs Pydantic `ValidationError.errors()` must first remove each item's `input` value (`hide_input_in_errors` hides it only in the error text). Fixtures use documentation IP ranges and invented ids.

## 4. Identifiers, provenance, snapshots
- **Entity id:** string `<vendor>/<tenant>/<type>/<vendorId>`, each segment percent-encoded (UTF-8, upper-case hex, only RFC 3986 unreserved characters left as is), e.g. `entra/<tenant-uuid>/user/<object-id>`. Built from the vendor's immutable id, never from a display name. Equality is exact; lower-case the segments only where C1-S1 proves the vendor id case-insensitive.
- **Composite id:** where the vendor gives no id, the last segment is the key references, each a full entity id percent-encoded once more, joined by a literal `:` and not encoded again: `GroupMembership` = `groupId:memberId`, `UserAuthMethods` = `userId`. Vendor and tenant are those of the first reference. One `GroupMembership` per pair; `direct` is true if any direct membership exists. Only `Domain`'s vendor id is documented as immutable; the PO accepted the keys of evidence section 5 as stable for v0 (F11): a changed id dangles and fails closed.
- **References** are ids. A reference that resolves to nothing in the snapshot is an approximation, never "empty set" and never an error that drops the policy.
- **`provenance`** (required, per entity): `connector`, `connectorVersion`, `operation` (path template, no query string, no identifiers), `retrievedAt`, `rawHash` (hash of the native object; can be C2's `v1:` content hash, ADR-0009 rule 7). No tokens, headers or URLs with parameters.
- **`Snapshot`:** `irVersion`, `tenants[]`, `startedAt`, `finishedAt`, `coverage[]`, and one sorted array per state entity type. A read is not atomic, hence the start/finish pair; C3 marks coverage incomplete if it detects a change in between.
- **`coverage[]`** holds exactly one item per entity type per tenant: `complete`, or `incomplete` {`reason`}. **Absence counts as a fact only when coverage is complete**: "user is not in group G" needs complete `GroupMembership`. A missing coverage item reads as incomplete. An item may carry `memberKinds[]` (`user`, `group`, `device`): `complete` then covers only those kinds. Absent means every vendor kind, including kinds mapped to `opaque` (service principals, organisational contacts). The v1.0 `GroupMembership` read omits service principals, so it must set `memberKinds` to `user`, `group`, `device`; a C3 test checks it (F10).
- **`SnapshotRef`:** `snapshotId`, `irVersion`, `contentHash` (`sha256:` + 64 hex). The hash is not part of the hashed document. It identifies **one document, not a state**: `startedAt` and `retrievedAt` are inside the document, so two reads of an unchanged tenant hash differently. **Owner:** whatever produces the IR document, which the C3 plan names together with the exact hashed bytes and where it is stored. It is not a C2 hash: C2 hashes native objects (`v1:`, ADR-0009 rule 7). C1 fixes only the string form and no C1 story computes it.
- **Sign-ins** are log data, not state: a `SignInBatch` {`irVersion`, `tenant`, `from`, `to`, `coverage`, `signIns[]`, `stateRef: SnapshotRef`}. Today's snapshot may differ from policy at `occurredAt`; C6 must exclude or report those, not count them as matches.

**Canonical form** (makes round trips comparable as JSON trees; it does **not** fix bytes, so key order, escaping and whitespace are free and no hash stability is claimed): UTF-8; no `null` anywhere; optional means omitted; integers only (no float tokens, so `1.0` and `1e2` are rejected), within ±2^53; timestamps are strings `YYYY-MM-DDTHH:MM:SS.mmmZ`, enforced by `pattern`; arrays sorted as below; duplicate JSON keys rejected. The string timestamp is deliberate: the spike left offsets and fractional seconds untested, and fixed width sorts chronologically. Whether vendors send finer precision is UNVERIFIED (C1-S1).

**Sort keys.** Every array in v0 is a set: sorted, no duplicates. Arrays of entities sort by `id`, which is unique in the array. All others (`named`, `opaque`, `all`, `none`, `cidrs`, `codes`, `conditions`, `coverage`, ...) sort by value, innermost arrays first; equal values are duplicates. Value order: boolean < integer < string < array < object; `false` < `true`; integers by value; strings by Unicode code point (not UTF-16 units, no normalisation); arrays element by element, a prefix first; objects as the array of their [name, value] pairs sorted by name.

## 5. Approximation: only RISK is reachable
Principle: **exactness is claimed explicitly, everything else is approximated.** Five layers, each fail-closed:

| # | Layer | Representation |
|---|---|---|
| 1 | Field | `Fact<X>` = `{kind: "exact", value}` or `{kind: "approximated", reason, detailCode}`. The approximated arm has **no `value`**, so typed code cannot read one without narrowing. (The spike's sample marker carried a value; not copied.) |
| 2 | Unknown construct | `opaque` arm in every union, with `reason` and `sourcePointer`. **No open enums:** an unrecognised vendor value becomes `opaque` or `approximated`, never a passed-through string. This replaces spike recommendation 4. |
| 3 | Entity | `fidelity`: `{kind: "exact"}` or `{kind: "approximated", causes[≥1]}`. The connector must set approximated when the payload has any property it neither mapped nor allow-listed as irrelevant. The allow-list is lit (C3). |
| 4 | Collection | `coverage` (section 4). |
| 5 | Verdict | `verdict.json`, below. |

`reason` is closed: `unmodelled`, `predicted`, `stale`, `notCollected`, `danglingReference`, `unrecognisedValue`. `detailCode` is a short slug, not free text, so it cannot carry vendor content or PII. JSON Schema has no generics, so each `Fact<X>` is a named `$def` (`FactBoolean`, `FactUserType`, ...).

**Verdict envelope** (the structural end of the chain), a union on `result`:
- `PASS` {`snapshotRef`, `proofRefs[≥1]`} and `FAIL` {`snapshotRef`, `counterexampleRef`}: with `additionalProperties: false` and **no `approximations` property**.
- `RISK` {`snapshotRef`, `reasons[≥1]`, `approximations[]`}. `approximations` may be empty because an unintended replay loss is also RISK.

The schema alone cannot know what a computation read, so **C1-S6 adds the one constructor** for verdicts in the engine: `build_verdict(candidate, used: frozenset[ApproximationRef])` returns RISK whenever `used` is non-empty, whatever the candidate. C5 outcomes carry `used`; C11/C12 pass it through.

**What "used" means (D5):** in v0, every approximation in any policy, entity, reference or coverage item that the evaluation *consulted*, including operands that logic would have short-circuited. It is order-independent and cannot under-report; its cost is more RISK. A three-valued refinement (an approximated operand that provably cannot change the result is not "used") may come at C5 with its own proof and PO approval.

## 6. Versioning and compatibility
1. `irVersion` is `0.<minor>`, required on `Snapshot`, `SignInBatch` and `Verdict`. The directory is `contracts/ir/v0/`.
2. Before 1.0, **any** schema change bumps the minor, including additive ones: schemas are closed, so an old reader rejects a new field, and a new field may carry meaning that must not be ignored. A narrower text change (`title`, `description`) does not. Exception (PO, 2026-11-26): `0.1` stays unreleased until the `c1-done` tag, so C1-S2b extends `0.1` without a bump; after `c1-done` every schema change bumps the minor.
3. A reader accepts exactly its own `irVersion` and rejects others with a typed error. No silent upgrade. Both planes ship from one commit, so lock-step costs nothing.
4. Stored snapshots of older versions are evidence: never rewritten. To compare, re-normalise from the native objects C2 keeps (parsed `jsonb`, not raw bytes; ADR-0009). Where they are gone (retention is undecided), recollect.
5. Adding a vendor (C7-C9) adds entity types and bumps the minor. An unmodelled entity type must never be inferred as "does not exist".
6. 1.0 and its compatibility promise are a later ADR. Each change: plan, PO review (contracts are always lit), golden update, changelog line in `contracts/ir/README.md`.

## 7. Layout and schema style
Dialect: JSON Schema 2020-12, restricted to what the spike exercised: `$defs`, cross-file `$ref`, `const`, `oneOf` on a `const` discriminator, `additionalProperties: false`, string `pattern`/lengths, plus `enum`, `items`, `minItems` and integer bounds (these four were **not** individually reported by the spike; C1-S3 confirms). Not used: nullable type arrays, open enums, `uniqueItems`, `if/then`, `allOf`, `format`, `default`, `number`. Sortedness and uniqueness are checked by contract tests, not keywords.

| Path | Content |
|---|---|
| `contracts/ir/README.md` | Rules of sections 4-6, changelog |
| `contracts/ir/v0/common.json` | Ids, Timestamp, Provenance, Fidelity, Facts, Opaque, Coverage, SnapshotRef |
| `contracts/ir/v0/{directory,policy,device,domain,auth}.json` | Entities of section 3, by area |
| `contracts/ir/v0/{snapshot,signin,verdict}.json` | Root documents |
| `contracts/ir/v0/golden/*.json` | Valid documents |
| `contracts/ir/v0/invalid/*.json` + `invalid/index.json` | Hand-written negatives; index gives root schema, stage (`parser`, `schema` or `contract`, section 9) and expected reason |
| `engine/src/tesseract_engine/ir/generated/` | Committed Pydantic output; never edited; excluded from ruff |
| `engine/src/tesseract_engine/ir/{base,verdict}.py` | Null-rejecting base model and strict JSON loader; `build_verdict` |
| `platform/src/main/java/com/tesseractid/platform/ir/` | Java records (new Modulith module, no dependencies on others) |

## 8. Codegen
D1 is accepted and recorded in [ADR-0006](../adr/0006-contract-codegen.md), which governs where this table differs; the table keeps the spike evidence.

| Plane | Proposal | Evidence | Gap to close |
|---|---|---|---|
| Python | `datamodel-code-generator` 0.101.0, dev dependency, flags `--use-annotated --disable-timestamp --output-model-type pydantic_v2.BaseModel`, pinned formatters | Deterministic; pyright strict 0 errors; golden round trip passed; discriminators and `extra='forbid'` right | Accepts explicit null for optional fields: fix by a base class rejecting nulls (base-class flag on 0.101.0 UNVERIFIED). Refs to constrained strings become `RootModel`. Licence MIT (ADR-0006) |
| Java | **Hand-written sealed records + Jackson**, guarded by a structural contract test | No tried tool emits records; jsonschema2pojo lost a required null and turned unions into `Object`; hand-written records round-tripped one golden | Spike used Jackson **2.19.2**; Boot 4 uses Jackson 3 (VERIFIED in ADR-0006). The `service` arm was not exercised. C1-S4 must prove it on the real classpath |

**This deviates from the delivery plan and `CLAUDE.md`** ("Java records are generated"). D1 is accepted, so both texts change in C1-S7 (lit), and Java IR code becomes **lit until the structural test is merged**, dark afterwards. Banning null removes the spike's optional-vs-nullable failure case, but not records or unions, so it does not rescue the Java generators.

**Structural test (Java):** for every object `$def`, reflect the record and compare component names, required set, enum constants, union arms, each component's type and each collection's element type with the schema; fail on any missing, extra or differing one (ADR-0006 rule 5). A hand-written record therefore cannot drift silently. Boundary values that records do not enforce (patterns, lengths) live in compact constructors and are covered by the negatives.

**Freshness test (Python):** pytest regenerates into a temp dir and compares bytes with the committed files. It runs inside the existing `pytest` step, so **no workflow change** is expected. `jsonschema` becomes an engine dev dependency (test-only; version set in ADR-0004 at C1-S3).

**Build wiring:** tests read `../contracts` from the repo root. Gradle must declare it as a test input, or a cached `test` task will skip contract changes. Docker builds do not copy `contracts/`; both images rely on committed code, so nothing at runtime may read the schemas.

## 9. Golden files and round-trip tests
Goldens (synthetic, hand-written from the plan, not captured):

| File | Covers |
|---|---|
| `snapshot-minimal.json` | Empty collections, complete coverage |
| `snapshot-full.json` | Every entity, every union arm except approximated ones |
| `snapshot-approximated.json` | Each Fact approximated, `opaque` in each union, incomplete coverage, dangling reference |
| `signin-batch.json` | Managed, federated, report-only result, opaque policy result |
| `verdict-{pass,fail,risk}.json` | One per arm |

Tests on **both** planes, same fixtures:
1. **Round trip:** parse to types, serialise, compare as a JSON tree with the golden. Equality is type-strict (`1` ≠ `1.0` ≠ `true`).
2. **Hand-written negatives**, each with the first stage that rejects it. Both planes reject the first two stages on reading:
   - `parser` (strict JSON reading): duplicate key, trailing text after the document, float tokens (`1.0`, which JSON Schema accepts as an integer, and the exponent form `1e0`).
   - `schema`: extra property, bad id, unknown discriminator, null optional, offset timestamp, wrong `irVersion`, PASS carrying `approximations`, approximated Fact carrying `value`.
   - `contract` (Python contract tests only; valid against the schema): unsorted set, duplicate set member, two conditions of one `kind` in a `CaPolicy`, a `SignInBatch` with `from` not before `to` or an `occurredAt` outside the half-open window [`from`, `to`) (timestamps compare as strings, section 4).
3. **Mutations derived from goldens:** remove each required property, add an unknown one to each object, set each property to null; every mutant is rejected.

Python only: goldens validate against the schemas; each mutant and each `schema` negative fails the schema; each `parser` negative fails a strict parse; each `contract` negative passes the schema and fails the contract check; every `$def` and union arm appears in some golden (so coverage cannot rot); schemas use only section 7 keywords; canonical-order check. Hypothesis: generated models survive a round trip.

## 10. Stories
Flow per story: QA commits failing tests first, then the dev. Guide: ≤ 400 changed lines excluding generated code; **goldens count**, so fixtures are split across S2a/S2b.

| Id | Story | Agent | Lit/dark | Size | Depends on |
|---|---|---|---|---|---|
| C1-S1 | Vendor-evidence table, ADR-0006 (codegen) and ADR-0007 (IR model) | Architect | **Lit** | ~300 | PO approval |
| C1-S2a | Schemas: common, directory, snapshot; minimal golden | Architect (schema), QA (goldens, tests) | **Lit** | ~430 (F1, F5, F7, F10) | S1 |
| C1-S2b | Schemas: policy, auth, domain, device, sign-in, verdict; remaining goldens and negatives | Architect, QA | **Lit** | ~1,400 tests + fixtures plus ~830 schema lines (F2-F4, F8, F9), **exception** (D7, accepted 2026-11-27) | S2a |
| C1-S3 | Pydantic codegen, null-rejecting base, freshness and schema-validation tests | Python dev | Generated dark; base and dependencies **lit** | ~200 | S2b |
| C1-S4a | Java records, common types + snapshot; structural and round-trip harness | Java dev | **Lit** | ~250 | S2b |
| C1-S4b | Java records, directory (incl. `RoleAssignment.scope`, `memberId` union) | Java dev | Dark once S4a's test is merged | ~200 | S4a |
| C1-S5 | Java records, policy + auth + domain + device + sign-in + verdict | Java dev | Dark once S4a's test is merged | ~420 | S4b |
| C1-S4c | Shared reader limits (TES-61): nesting depth and string length, the same in `IrJson` and `strict_loads` | QA (goldens, tests first), Java dev, Python dev | **Lit** | ~150 | S3, S4a |
| C1-S6 | `build_verdict` and approximation collection | Python dev (`model:opus`) | **Lit** (verdict rule) | ~150 | S3 |
| C1-S7 | CI proof, `CLAUDE.md`/delivery-plan text, tag `c1-done` | Platform, Architect | **Lit** | ~80 | S3-S6 |

**Sizes after D8** (estimates; PO, 2026-11-26): S4 is split into S4a and S4b; S2a (~430) and S5 (~420) are accepted as "about 400"; D7 is re-confirmed for S2b at ~750. Java order: S4a, S4b, S5.

S3 and S4a can run in parallel (the cap of two dev stories). S6 runs `opus`, the same model as the reviewer, so PO review is mandatory; it is lit anyway.

**C1-S1**: AC: every vendor name/value in section 3 has an official URL and is VERIFIED, or is removed or mapped to `opaque`; unresolved items listed; tool licences checked. Tests: none (document review).

**C1-S2a/b**: AC: each schema compiles under the 2020-12 meta-schema; keywords limited to section 7; goldens valid; negatives rejected at the stage and for the reason in `index.json`; no real data. Tests first: meta-schema check, keyword allow-list, golden validity, negative rejection, arm coverage, canonical order, id pattern. These need `jsonschema`, so the dependency lands here in QA's test group if S3 has not merged; the Orchestrator picks one place.

**C1-S3**: AC: one documented command regenerates; second run is byte-identical on Windows and Linux; pyright strict clean; goldens round-trip; all mutants rejected; the strict loader rejects `parser` negatives before Pydantic sees them. Tests first: freshness, round trip, negatives, mutations, Hypothesis round trip, null on every optional field.

**C1-S4a/S4b/S5**: AC: the same goldens round-trip on the Boot-managed Jackson; all mutants rejected; structural test fails when a component is renamed, added or removed, or its type or element type changes (shown with deliberately wrong test records, including `Boolean` -> `Object` and `List<String>` -> `List<Object>`); Modulith `verify()` green; editing a golden re-runs Gradle `test`. Tests first: round trip, negatives, mutations, structural comparison. C1-S4a also decides whether both readers refuse lone-surrogate escapes such as `"\ud800"` (Python's `strict_loads` accepts them today) and adds a shared negative golden for the decision.

**C1-S4c** (ADR-0006 rule 3: a document near a limit must not pass one reader and fail the other). Both readers set these limits explicitly and never rely on library defaults:
- **Nesting depth 32.** Every object or array adds one level; the root container is level 1. The deepest golden is `signin-batch.json` at 8 (`/signIns/*/observed/policyResults/value/*/result`). The schemas are not recursive, so no valid document goes deeper; 32 is 4× that. Java sets `StreamReadConstraints.maxNestingDepth(32)`. Python counts depth in one walk of the parsed result (`json.loads` has no hook for arrays or strings) and keeps mapping `RecursionError` to `tooDeep` for hostile depth. Reason: `tooDeep`. Every golden has one defect, so the walk's order cannot change a result.
- **String values: 4,096 UTF-16 code units.** Jackson counts value `char`s (`TextBuffer`), which are UTF-16 code units. Python counts `len(s)` plus 1 for each code point above U+FFFF. The longest schema string is `EntityId` (`maxLength` 2,048), and every schema pattern is ASCII, so the two counts agree for any valid document. 4,096 is 2× that. Java sets `maxStringLength(4096)`. Reason: `stringTooLong`.
- **Property names: 4,096 UTF-8 bytes.** `IrJson` reads bytes, and Jackson's byte parser counts name length in UTF-8 bytes (`_decodeUTF8Name`). Java sets `maxNameLength(4096)`; Python counts `len(k.encode("utf-8", "surrogatepass"))`. Schema property names are short ASCII, so no valid document comes near it. Reason: `stringTooLong`. If a golden shows Jackson is not exact at the boundary (for strings or names), the dev stops and reports; no second length check in `IrJson`.
- **No shared number-length cap.** The 2^53 rule already settles it: Python rejects any integer token longer than 17 characters before calling `int()` (`integerRange`). Java sets `maxNumberLength(1000)` explicitly: tokens up to 1,000 digits fail the 2^53 range check, longer ones fail with a `StreamConstraintsException`, caught as a generic `JacksonException` (`IrException`). Both reject; one golden pins it.
- **No document-length cap in the reader.** Valid snapshots have no size bound (see the risk "Large snapshots"), and a size limit belongs at the transport boundary (C3 plan). Java sets `maxDocumentLength(-1)` explicitly, so a changed default cannot split the two readers.
- **Jackson 3.1.8 defaults (left unused):** VERIFIED from the jar (`javap`): depth 500, string 100,000,000, name 50,000, number 1000, document -1, token count -1. The class also has a global `overrideDefaultStreamReadConstraints`, one more reason to set every limit on the mapper.

AC: both readers give the same outcome (accept or reject, at the same stage) for every file below; the `index.json` reason is checked in Python only, since the Java reader has no reason codes. Each limit is set in one place: the mapper builder for Java, `strict_loads` for Python. Java proves the parser stage directly: `IrJson` gets a package-private tree read on the same configured mapper, and a QA test calls it on every limit file (at-limit files parse, past-limit files throw), since the round-trip test's generic `IrException` cannot tell a parser limit from the extra property. Tests first (QA): new entries in `invalid/` and `index.json`, read by both round-trip suites and by the test oracle `strict_loads` in `engine/tests/test_ir_schemas.py` (QA extends it with the same limits). Files at the limit hold their payload under `/outOfForm`, so they pass the parser and fail at stage `schema` with `extraProperty` and fix pointer `/outOfForm`. Files past the limit fail at stage `parser` and also carry fix pointer `/outOfForm` (the parser-negative test applies the fix and asserts the result is valid, as for `nan-token`).
- `nesting-at-limit.json` (32) / `nesting-too-deep.json` (33, `tooDeep`)
- `string-at-limit.json` (4,096 ASCII) / `string-too-long.json` (4,097, `stringTooLong`)
- `astral-string-at-limit.json` (2,048 × U+1F600 = 4,096 units) / `astral-string-too-long.json` (2,049, `stringTooLong`)
- `key-too-long.json` (a 4,097-byte ASCII property name, `stringTooLong`)
- `astral-key-at-limit.json` (a name of 1,024 × U+1F600 = 4,096 bytes) / `astral-key-too-long.json` (1,025, `stringTooLong`)
- `latin-key-too-long.json` (2,049 × U+00E9 (precomposed `é`) = 4,098 bytes but 2,049 units: proves names count bytes, `stringTooLong`)
- `integer-many-digits.json` (1,001 digits, `integerRange`, fix `/outOfForm`)

**C1-S6**: AC: for every candidate and any non-empty `used`, the result is RISK; with empty `used`, the candidate is unchanged; incomplete coverage, dangling references, `opaque` arms and approximated Facts and entities each appear in the collected set; no other engine code constructs PASS or FAIL. Tests first: Hypothesis over candidates and `used`; one test per approximation layer using `snapshot-approximated.json`; property: turning any exact item approximated can change a verdict only to RISK; AST test that PASS/FAIL models are constructed only in `verdict.py`.

**C1-S7**: AC: a CI run where a deliberately broken golden turns **both** jobs red (link in the PR); docs match the accepted D1; no draw.io diagram changes unless S1 finds one stale.

## 11. Risks
| Risk | Mitigation |
|---|---|
| Vendor shapes wrong (all UNVERIFIED) | C1-S1 blocks every schema story; `opaque` absorbs surprises |
| Everything becomes RISK under D5 strictness | Report the approximated share from C5 on; refine only with proof |
| A connector claims `exact` wrongly | Layer 3 rule tested in C3 with unknown-property payloads; C6 measures the rest |
| Evaluator ignores `used` | Single constructor + AST test here; C5's plan must repeat the property test. **C1 cannot enforce what C5 reports** |
| Hand-written Java drifts | Structural test and mutations; both run in CI |
| Jackson 3 null/absent or duplicate-key behaviour differs from the spike | Proved in S4a before S4b and S5 start; stop and report if it fails |
| Large snapshots (membership) as one JSON document | Not measured. C2 stores native objects, not IR; the C3 plan revisits the document boundary |
| UPN suffix does not select the federation trust (F7, UNVERIFIED) | `domainId` fails closed on mismatch; the C5 plan verifies it before a verdict relies on it |
| Null-rejecting base class not pluggable in the generator | S3 stops and reports; fallback is validating input with `jsonschema` at the boundary |

## 12. Product Owner decisions
| # | Decision | Answer (PO, 2026-11-25) |
|---|---|---|
| D1 | Codegen: Pydantic generated, Java records hand-written and guarded (changes a rule in `CLAUDE.md`) | **Decided:** accepted. The alternative (our own small generator for the section 7 subset) is not taken; more code to own |
| D2 | Add `SignIn` and `Verdict` to C1 (the C1 row does not list them) | **Decided:** add both. C6 needs the first; approximation needs the second |
| D3 | Add role assignments and per-user auth methods to C3's reads (extra read permissions, scopes UNVERIFIED) | **Decided:** add both to C3's planned reads. This does not approve reading a real tenant |
| D4 | No names or UPNs in the IR | **Decided:** none; names for reports are resolved in the platform |
| D5 | "Used" = consulted (strict), refined later only with proof | **Decided:** strict; refine only with proof and PO approval |
| D6 | No null, no floats, closed enums, lock-step `0.x` versions | **Decided:** accepted, all four |
| D7 | Size exception for C1-S2b | **Decided:** exception granted; no split. Re-confirmed at ~750 (PO, 2026-11-26). **Accepted larger (PO, 2026-11-27):** QA's tests + fixtures ~1,400 lines plus the schemas, on condition the Architect checks QA's shapes first (done: section 3, "C1-S2b shapes") |
| D8 | C1-S1 findings F1 to F11 ([evidence](../research/c1-vendor-evidence.md) section 6) | **Decided (PO, 2026-11-26):** F1-F5, F8, F9 yes; F7 option (a); F10 option (a); F11 keys stable for v0; F6 no beta reads. Applied in sections 3, 4 and ADR-0007 rule 8 |
