# Identity IR contracts

JSON Schema 2020-12, source of truth for both planes. Authoritative rules: [C1 plan](../../docs/plans/C1-identity-ir.md) sections 4-7 and [ADR-0007](../../docs/adr/0007-identity-ir-model.md); this page summarises them. Every change here is **lit** (PO review).

## Layout
| Path | Content |
|---|---|
| `v0/common.json` | Ids, Timestamp, Provenance, Fidelity, Facts, Opaque, Coverage, SnapshotRef |
| `v0/directory.json` | User, Group, GroupMembership, RoleAssignment |
| `v0/policy.json` | CaPolicy (conditions, grant), NamedLocation |
| `v0/auth.json` | Method, AuthStrength, AuthMethodPolicy, UserAuthMethods |
| `v0/domain.json` | Domain (authentication, federation) |
| `v0/device.json` | Device |
| `v0/snapshot.json` | Root document `Snapshot` |
| `v0/signin.json` | Root document `SignInBatch` (sign-ins: `context` apart from `observed`) |
| `v0/verdict.json` | Root document `Verdict` (PASS / FAIL / RISK) |
| `v0/golden/` | Valid synthetic documents (no real data) |
| `v0/invalid/` + `index.json` | Negatives: root schema, stage (`parser`, `schema`, `contract`), reason |

## Rules
- **Ids:** `<vendor>/<tenant>/<type>/<vendorId>`, each segment percent-encoded (UTF-8, upper-case hex, only RFC 3986 unreserved characters left as is), from the vendor's immutable key, never a display name. Composite last segment: full ids, encoded once more, joined by a literal `:` (`GroupMembership` = `groupId:memberId`). Equality is exact; nothing is lower-cased.
- **References** are ids; one that resolves to nothing is an approximation (`danglingReference`), never an empty set.
- **Provenance** per entity: `connector`, `connectorVersion`, `operation` (path template, no query, no identifiers), `retrievedAt`, `rawHash` (`v1:` + 64 lower-case hex, C2's hash of the native object). No tokens, headers or URLs with parameters.
- **Exactness is claimed, never assumed.** `Fact<X>` is `exact` {`value`} or `approximated` {`reason`, `detailCode`} with no value. Every union has an `opaque` arm. No open enums. Entity `fidelity` is `exact` or `approximated` {`causes[≥1]`}. `reason` is closed; `detailCode` is a slug, never free text.
- **Coverage:** one item per entity type per tenant, `complete` or `incomplete` {`reason`}. Absence is a fact only under complete coverage; a missing item reads as incomplete. `memberKinds` limits `complete` to those kinds; absent means every vendor kind.
- **Canonical form:** UTF-8, no `null` (optional = omitted), integers only within ±2^53, timestamps `YYYY-MM-DDTHH:MM:SS.mmmZ`, no duplicate keys. Every array is a set: entities sorted by `id`, others by value (boolean < integer < string < array < object; strings by code point). Sortedness is checked by contract tests, not keywords.
- **`SnapshotRef.contentHash`** (`sha256:` + 64 lower-case hex) identifies one document, not a state.
- **Keywords:** only those of plan section 7. Patterns end in `$(?![\s\S])` (Python's `$` also matches before a trailing newline) and use `[0-9]`, not `\d`.

## Versioning
`irVersion` is `0.<minor>`. Before 1.0 **any** schema change bumps the minor (text-only `title`/`description` changes do not). A reader accepts exactly its own version. Stored documents are never rewritten. Each change: plan, PO review, golden update, a changelog line below.

## Changelog
| irVersion | Story | Change |
|---|---|---|
| 0.1 | C1-S2a (TES-41) | First schemas: common, directory (User, Group, GroupMembership, RoleAssignment), Snapshot. C1-S2b adds the remaining v0 entities, sign-in and verdict within 0.1 (unreleased until `c1-done`). |
| 0.1 | C1-S2b (TES-44) | policy, auth, domain, device, SignInBatch, Verdict; Snapshot gains seven entity arrays and coverage types; common gains `CountryCode`. Shapes: plan section 3, "C1-S2b shapes". |
