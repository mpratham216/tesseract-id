# ADR-0009: Data ownership per module and the snapshot store

- **Status:** Proposed (becomes Accepted when the Product Owner approves C2-S1)
- **Date:** 2026-11-25
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [C2-S1] TES-36 · [C2 plan](../plans/C2-wormhole-core.md) (approved 2026-11-25; decisions D2, D3, D6, D7, D8)
- **Lit:** yes (data model)

## Context
ADR-0002 left open whether a module owns a Postgres schema or a table prefix. C2 adds the first two owners: `audit` and `snapshots`. Verdicts will rest on snapshots, so a past snapshot must be readable unchanged, hashable, and never silently incomplete. Vendor bodies hold PII.

## Decision
We will give each module that stores data one Postgres schema, and store snapshots as versioned, hashed, vendor-native JSON.

1. **Ownership:** schema name = module name. No cross-schema foreign keys, joins or SQL. One Flyway history in `platform`, numbers pre-assigned (V2 `audit`, V3 `snapshots`, V4 cursors). One DB role for now; a role per module is C12/C16. `JdbcClient`, no Spring Data JDBC (D2).
2. **Versions:** an object row is valid from one snapshot sequence to another. Bodies and hashes are immutable; only `valid_to_seq` is set, once. Every key starts with the connection id.
3. **Content hash:** SHA-256 over our canonical JSON (the plan's rules), prefixed `v1:`; changing the rules means `v2:`, and old rows keep theirs. Parsing rejects duplicate keys, `\u0000`, lone surrogates and numbers with more than 1,000 digits or an exponent beyond ±1,000 (PO, 2026-11-25; both as written, checked before conversion, so a tiny payload cannot expand into a huge one). "As written" means the vendor's bytes: `stage` takes each object's original byte range, never a parsed tree or a re-serialised copy, and parses it itself (ADR-0008 rule 11; recommended, PO approval pending). The content hash is computed there, from those bytes. The stored `jsonb` body equals them as a JSON value, not as text (Postgres may reorder keys, drop whitespace and expand `1e400`); re-hashing it gives the same hash because canonical numbers compare by value, and the caps apply to the vendor's bytes only, not to `jsonb` output. **Our own check enforces the caps,** on the number token's text before conversion: at most 1,000 counted digits, i.e. every digit before the exponent except the single `0` in front of the point of a `0.xxx` number, and an exponent value within ±1,000. Jackson's `StreamReadConstraints` `maxNumberLength` only bounds the work before our check: it counts every digit, the leading `0` and the exponent's digits included, but not sign, `.` or `e` (code-reviewer, Jackson 3.1.8, run; not re-run here). The largest allowed number, `0.` plus 1,000 digits and `e-1000`, counts 1 + 1,000 + 4 = 1,005, so the `stage` reader sets `maxNumberLength` to exactly 1,005; Jackson's default 1,000 would refuse allowed numbers. An exponent written with extra leading zeros (`e01000`) can pass our cap and still exceed 1,005: it is refused, which fails closed. The re-hash reader sets 2,100: written out in full by `jsonb`, the worst case is about 2,000 digits. That `jsonb` writes such numbers out in full is **UNVERIFIED** (S7b test 3 decides). A rejection fails the sync; `-0` equals `0`. The **manifest hash** is SHA-256 over the length-prefixed, sorted (type, id, hash) list, also `v1:`.
4. **Publish** is one transaction over staged pages: entries, snapshot row, cursors. A failed or partial sync publishes nothing; only fully paged types may mark objects deleted. A lease allows one sync per connection; the run id is a fencing token.
5. **Delta:** one cursor per (connection, type), moved only by publish; an expired cursor means a full sync of that type. Each cursor stores the `apiOrigin` it came from. If any cursor of the connection has another origin than the run's, no cursor is used and the run is a full sync of **all** types.
6. **Audit** is append-only (trigger on UPDATE, DELETE, TRUNCATE), two rows per attempt, each in its own transaction; the call is not made if the first cannot be written. `VAULT_READ` and `TOKEN` rows have no sync run id, `READ` rows must have one (check constraint; PO, 2026-11-25). The same constraint fixes the other columns by purpose: `vendor`, object count and vendor request id are `READ` only (`vendor` required there); `host` is empty for `VAULT_READ` and required otherwise.
   - **Results:** on ATTEMPT, duration, status, bytes, object count, vendor request id and category are empty. On OUTCOME, status, bytes, object count and vendor request id are allowed only with a scanned response (ADR-0008 rule 9; for `TOKEN`, which the guard skips, a complete one). Each category means either "response" or "no response", never both; the check constraint lists the "response" ones, and every other category (echo, encoding, cap, deadline, I/O, refused binding, any new one) must leave the four empty. An empty category means success.
   - **Identity:** a check constraint cannot compare rows, so the API copies: `outcome` takes no identity, only the call id, and is one `INSERT ... SELECT` from the ATTEMPT row. No ATTEMPT, or a second OUTCOME (unique call id + phase), throws. The database does not stop hand-written SQL that mismatches; only `audit` has SQL on this table.
7. **Native JSON, not IR (D6):** where normalisation lives is the C3 plan's decision. These hashes cover native objects. They are **not** C1's `SnapshotRef.contentHash`, which covers an IR document and must be computed by whatever produces that document; C1's `provenance.rawHash` can be the content hash here.
8. **Retention (D7):** keep everything, on synthetic data only. **Open condition:** the PO sets retention before C3 reads a real tenant. Rules 2 and 6 make deletion impossible today by design, so retention and any erasure duty need a lit, reviewed purge path.
9. **Property tests (D8):** seeded generators in JUnit that print the seed on failure. No jqwik until JUnit 6 support is verified.

## Consequences
- **Positive:** a module can be split out with its schema; any past snapshot is reproducible; unchanged syncs cost no object rows.
- **Negative / costs:** interval logic is ours to prove; reads across modules need an API call; one DB role means the schema boundary is checked by tests, not by Postgres.
- **Follow-ups:** S3, S7, S8, S9; retention before C3; role per module and tamper evidence C12/C16; correct the `SnapshotRef` sentence in C1 plan section 4 ("C2 computes and stores it") in C1-S1.

## Alternatives considered
| Option | Why not (or why later) |
|---|---|
| Table prefix per module | Ownership only by naming; no path to per-module grants |
| Database per module | Operations cost with no measured need (ADR-0002) |
| Full JSON copy per snapshot | Simple, but every sync rewrites every object |
| RFC 8785 canonical JSON | Our form keeps decimals exactly; RFC 8785's number handling was not checked (UNVERIFIED) |
| Store IR instead of native | IR versions change; native can be re-normalised |
| Git or object store | Second store, no transaction with cursors |

## Verification
- S3: rollback survival, trigger, exact column list, columns by purpose, phase and category, copied identity. S7: hash property tests, number caps, re-hash from stored `jsonb`, crash before publish. S8: random deltas equal a fresh full; fencing; changed origin. All stories: schema scan (plan boundary rule 5) with a bad fixture.
- TRUNCATE triggers exist at statement level only: **VERIFIED** for the current docs (19), https://www.postgresql.org/docs/current/sql-createtrigger.html; on 17 proven by S3 test 2.
- `jsonb` rejects `\u0000` and keeps only the last duplicate key, so duplicates must be rejected before storage: **VERIFIED** for the current docs (19), https://www.postgresql.org/docs/current/datatype-json.html; on 17 proven by S7 test 2.
- **UNVERIFIED:** how `jsonb` round-trips extreme numbers (S7b test 3); publish time at 100k objects (measured in S9).

## Revisit when
S9 measures publish as too slow, retention is decided, C3 settles normalisation, or a second data owner needs a real DB-level boundary.
