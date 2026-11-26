# ADR-0007: Identity IR model

- **Status:** Proposed
- **Date:** 2026-11-25
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [C1-S1] TES-37 · [C1 plan](../plans/C1-identity-ir.md) · [vendor evidence](../research/c1-vendor-evidence.md)
- **Lit:** yes (data model; every later component reads it)

## Context
Connectors (Java) write identity state; evaluators and the solver (Python) decide verdicts from it. If a construct we do not understand can be mistaken for a fact, a PASS can be wrong. Vendor enums grow (Graph documents `unknownFutureValue` and preview results), properties are omitted when not selected or not permitted, and a default can depend on a second property we do not read (evidence, sections 2 to 4). The PO decided D2 to D6; amendments after code review await re-approval.

## Decision
We will describe identity state in one closed, versioned IR in which **exactness is claimed explicitly and everything else is approximated**. Field lists and detailed rules are in plan sections 3 to 6; this ADR fixes what is hard to reverse.

1. **Entities.** State entities, each with `id`, `provenance`, `fidelity`, in one `Snapshot`; sign-ins separately in `SignInBatch`, where `context` (evaluator input) and `observed` (vendor's answer) are separate objects. No names, UPNs or email addresses (D4).
2. **Facts.** `Fact<X>` is `exact` {`value`} or `approximated` {`reason`, `detailCode`}; the approximated arm has no value. Every union has an `opaque` arm. No open enums; null, absent or unknown vendor values never become a default. Entity `fidelity` is approximated if the payload has any property neither mapped nor allow-listed. A collection's absence is a fact only when its `coverage` is complete.
3. **Verdict.** PASS and FAIL have no place for approximations. `build_verdict(candidate, used)` is the only constructor and returns RISK whenever `used` is non-empty. "Used" means consulted (D5).
4. **Ids.** `<vendor>/<tenant>/<type>/<vendorId>`, percent-encoded per segment, from the vendor's key, never a display name. Only `Domain`'s key is documented as immutable; the others are stable by assumption, pending PO decision F11 of the evidence. Where there is none, the key references as full ids, encoded once more and joined by `:` (`GroupMembership`, `UserAuthMethods`). Equality is exact. Nothing is lower-cased, because no vendor id is proven case-insensitive. A `Domain` id is the domain name: the vendor documents it as a key that cannot change. Dangling references are approximations.
5. **Canonical form.** No null, no floats, integers within ±2^53, fixed-width UTC timestamps, no duplicate keys. **Every array is a set**: arrays of entities sort by `id`; all others by value, innermost first: boolean < integer < string < array < object; strings by Unicode code point; objects as their sorted [name, value] pairs. `methodsUsed` is a set: no source gives its order a meaning.
6. **`contentHash`** (`sha256:` + 64 hex) identifies **one document, not a state**. Read times are inside the document, so two reads of an unchanged tenant hash differently: equal hashes prove the same document, different hashes prove nothing about state. Canonical form fixes the JSON tree, not bytes. The C3 plan names the producer, the hashed bytes and the storage. It is not C2's `v1:` hash of native objects, which `provenance.rawHash` may carry (ADR-0009, proposed in TES-36).
7. **Versions.** `irVersion` `0.<minor>`; any meaning-bearing schema change bumps the minor; readers accept exactly their own version. Stored documents are never rewritten.

## Consequences
- **Positive:** an unknown vendor value can cost a PASS, never produce a wrong one; both planes compare documents as trees.
- **Negative:** more RISK, especially early: UNVERIFIED mappings stay approximated. Sorting discards order and repeats. Truncating finer vendor timestamps would lose precision (vendor precision UNVERIFIED; C3 must decide before mapping). Strict versions mean re-normalising or recollecting after each change.
- **Limits:** the schema cannot know what a computation read; C5 must report `used` truthfully and is tested for it.
- **Follow-ups:** findings F1 to F11 of the evidence change field shapes and need a plan amendment before C1-S2a/S2b.

## Alternatives considered
| Option | Why not |
|---|---|
| Vendor-shaped JSON passed through | Every evaluator would re-decide what unknown values mean; not vendor-neutral |
| Open enums (spike recommendation) | An unknown value passes as an ordinary string |
| Approximated arm carrying a best-guess value | Typed code could read it as a fact |
| Byte-canonical JSON (e.g. RFC 8785) and a state hash | Nothing in C1 hashes; no need until C3 shows one |
| Lists that keep order | No v0 field has proven meaningful order; two spellings of one state would differ |

## Verification
- Goldens, negatives (`parser`, `schema`, `contract`) and mutations on both planes; canonical-order test (C1-S2 to S5).
- C1-S6: Hypothesis property that non-empty `used` always gives RISK; AST test for the single constructor.
- Vendor facts: each row is marked in the [evidence table](../research/c1-vendor-evidence.md), from search summaries of official pages and, for 13 Graph v1.0 pages, full reads (2026-11-26). Every entity id is stated on an official page; only `Domain`'s is stated to be immutable. Id immutability otherwise, id case and timestamp precision are **UNVERIFIED**.

## Revisit when
C5 shows that strict "used" makes most verdicts RISK; a field with meaningful order appears; C3 needs a state hash; or a second vendor (C7) does not fit the id form.
