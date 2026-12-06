# ADR-0011: Connector credential write path (console to Vault)

- **Status:** Proposed
- **Date:** 2026-12-06
- **Deciders:** Product Owner (approves), Architect (drafts)
- **Story / component:** [M1-S1] TES-83 · [M1-S1 plan](../plans/M1-S1-connect-pingone.md) · PO decisions TES-73 (2026-12-06)
- **Lit:** yes (security boundary; amends [ADR-0008](0008-credential-broker-and-egress.md))

## Context
ADR-0008 and the [C2 plan](../plans/C2-wormhole-core.md) let the platform only **read** Vault: "the broker never writes; an operator loads secrets with the Vault CLI". TES-73 (PO, 2026-12-06) changes that: the PO enters a PingOne worker app's client secret in a write-only field in the console; the browser sends it once to the platform; `credentials` writes it to Vault; entering it again replaces it; a region dropdown fixes the hosts; rotation is manual; the console shows only "secret set on <date>" and the last connection test. So the secret now **enters** the platform over HTTP, which ADR-0008 never covered. Facts on main today: `egress` exists (S2, S2b, S2c); `credentials`, `audit` and `wormhole` do not. The local Vault runs in dev mode (in memory, root token given to the platform).

## Decision
We will let exactly one module, `credentials`, receive a connector secret from the console, check it against the vendor once, and write it to Vault KV v2 through one new `egress` handle; nothing returns or prints it.

1. **One entry, inside `credentials`.** The only inbound path is `PUT /api/connections/pingone/{environmentId}` (contract: `connectPingOne`). Its controller is a class of `credentials`, so no other module ever holds the secret. It reads at most 4 KiB + 1 from the request `InputStream` (no `@RequestBody`, no message converter, so no framework code formats the body) and parses with the module's own strict `JsonMapper` from bytes (ADR-0008 rule 11). The secret goes straight into `Secret` (final class, `char[]`, redacted `toString`, package-private `reveal()`, not `Serializable`). Every failure maps to a fixed status with an empty body; no exception carries input text or a cause from Jackson.
2. **One write handle in `egress`.** `EgressClients.vaultWrite().post(path, token, json)` (amends ADR-0008 rule 2): POST only, to the configured Vault address plus `path` exactly (same checks as `vault()`), `Content-Type: application/json`, exactly one token68 `X-Vault-Token` (as `vault()`), body sent as `byte[]` only (a `Map` or `String` body could be printed by client debug logging). The response is echo-scanned for the Vault token (ADR-0008 rule 9) and then **dropped**: the `EgressResponse` carries the status only, so nothing Vault sends back can carry the secret anywhere. Only `credentials` may call it (ADR-0008 test table row "only credentials calls tokenEndpoint and vault" now includes `vaultWrite`).
3. **KV layout per tenant.** Mount `secret` (KV v2), key `tesseract/connections/<vendor>/<tenantId>`; for PingOne `tesseract/connections/pingone/<environmentId>`, the environment ID checked as a canonical UUID and lower-cased, so no input can traverse the path. One connection per PingOne environment; its id is (vendor, UUID). This **replaces** the C2 plan's `connections/<uuid>` line; C2-S4 adopts it.
   - **Data** (holds the secret): exactly `clientId`, `clientSecret`, `tokenUrl`, `apiOrigin`, `scope` (empty for PingOne: worker tokens carry no scopes). `tokenUrl` = `https://auth.pingone.<tld>/<environmentId>/as/token` and `apiOrigin` = `https://api.pingone.<tld>`, both from the region enum, never from input, a property or the database (C2 plan: where a secret may go has the secret's trust level).
   - **Metadata** (no secret): `max_versions: 1`; `custom_metadata` exactly `vendor`, `region`, `clientId`, `checkedAt`, `checkOutcome`. The console status reads only metadata (M1-S1b): `secretSetAt` is the current version's `created_time`; the data path is never read for status.
4. **Check before write.** `credentials` posts `grant_type=client_credentials`, `client_id`, `client_secret` to `tokenUrl` through `egress.tokenEndpoint` (client_secret_post), with the secret in hand, once, no retry. 2xx gives `TOKEN_ISSUED`; the body (a live access token) is dropped unparsed and never cached. Any other outcome returns 422 with the outcome enum and writes nothing. So the check needs no Vault read and no broker (C2-S4/S5).
5. **Write-only.** The secret is never returned (no response schema has it; contract), shown, logged (TRACE sweep test), put in an exception, a metric, an Actuator endpoint (only `health`, no details), the database, the engine, the browser's storage or a URL. A second PUT is the only way to change it; there is no read, export or "show" operation.
6. **Replacement.** Same PUT. Order: check, then metadata, then data. With `max_versions: 1`, writing the new version removes the old one for good. A failed check changes nothing. If the metadata write succeeds and the data write fails, the response is 503 and the old secret (if any) stays current; the status then shows the new check beside the old `secretSetAt`, which is honest about the secret. Last writer wins for concurrent PUTs on one environment (single local user; accepted).
7. **Vault token rights.**
   - **Now (dev mode):** the platform's token is the dev root token (compose `VAULT_TOKEN`), held only by `credentials` as a `Secret` in a constructor-bound properties class, not a record (a record's `toString` prints it).
   - **C2-S10 (scoped token):** the policy is exactly `secret/data/tesseract/connections/*`: `create`, `update`, `read` (the last for the S4 broker) and `secret/metadata/tesseract/connections/*`: `create`, `update`, `read`, `list`. No `delete`, `destroy`, `patch`, `sudo`, and no other path. S10's test 2 changes from "cannot write" to "cannot write outside these paths, cannot delete or destroy".
   - **C16:** AppRole or workload identity, Vault TLS; revisit separate writer and reader identities (alternative below).
   - Unchanged: the engine has no Vault address, token or network route.
8. **Amendments to ADR-0008** (its other rules stand): rule 2 gains `vaultWrite()`; module table, `egress` may hold the Vault write body for one exchange; `credentials` may receive the secret from its own controller and returns, besides `VendorAuthorizer` and reason enums, a non-secret connection view to that controller. `CLAUDE.md`'s security sentence becomes "as a request header, token-request body, Vault write body or Vault/token response". The C2 plan's "least privilege" and "rotation" lines point here.

## Consequences
- **Positive:** the PO connects a tenant without the Vault CLI; the secret has one entry, one store and no exit; a wrong secret is caught before it is stored; the check works before C2-S4/S5 exist; the status cannot claim a secret that a dev Vault restart wiped, because it is read from Vault itself (M1-S1b).
- **Negative / costs:** the platform's Vault token can now write; Vault also holds non-secret status (metadata); the console endpoint is unauthenticated until UI-7; a token is issued and thrown away on every connect (valid up to 60 minutes at PingOne); dev-mode Vault loses every secret on restart.
- **Follow-ups:** M1-S1-0 (`vaultWrite`), M1-S1a, M1-S1b; C2-S4 reads the layout of point 3; C2-S10 policy of point 7; C2-S3 audit for connect-time calls (plan Q2); certificate or `private_key_jwt` auth (C7 or later); disconnect (delete) is not designed.

## Alternatives considered
| Option | Why not (or why later) |
|---|---|
| Operator writes with the Vault CLI (C2 plan) | PO decision 3 (TES-73): the PO wants to use the console |
| Controller in a separate `connections` module | That module would hold the secret (ADR-0008: only `credentials`) |
| `@RequestBody` DTO with Spring's Jackson converter | Converter and resolver logging can print the body or a parser message holding it (UNVERIFIED on Boot 4.2; avoided rather than tested) |
| Status in a Postgres table owned by `credentials` | A second store that can disagree with Vault (dev Vault forgets everything on restart); C2 plan gives `credentials` no schema |
| Store first, test later through the broker | Needs C2-S4/S5; a wrong secret would sit in Vault |
| Separate writer and reader Vault tokens | Same JVM, same module: little gain now; revisit in C16 with per-identity auth |
| Keep KV history (default 10 versions) | "Replace" would leave old secrets readable by version |

## Verification
- Tests in the plan: tracer (exact Vault data and metadata, one version after replace), no-echo sweep at TRACE with encoded forms, Actuator exposure, `vaultWrite` returns status only, ArchUnit (`vaultWrite` callers, `credentials` dependencies `{egress}`), `Secret` printing.
- KV v2 metadata endpoint takes `max_versions` and `custom_metadata`; once a key exceeds `max_versions` the oldest version is removed permanently: **VERIFIED** for the current docs (search excerpt), https://developer.hashicorp.com/vault/api-docs/secret/kv/kv-v2. Custom metadata limits 64 pairs, key 128 bytes, value 512 bytes: **VERIFIED** (search excerpt), https://developer.hashicorp.com/vault/docs/internals/limits.
- KV v2 ACLs use `data/` and `metadata/` prefixes, with `create` and `update` for writes: **VERIFIED** (search excerpt), https://developer.hashicorp.com/vault/docs/concepts/policies and https://developer.hashicorp.com/vault/docs/secrets/kv/kv-v2/setup.
- PingOne hosts per region and the token URL `https://auth.pingone.<tld>/<envID>/as/token`: from TES-79 research (Ping's developer docs); PingOne worker apps default to `CLIENT_SECRET_BASIC`: **VERIFIED** (search excerpt), https://developer.pingidentity.com/pingone-api/platform/applications/application-management.html. So the worker app must be set to Client Secret Post (plan Q4).
- **UNVERIFIED** (tracer test 1 decides on the pinned `hashicorp/vault:1.20.4`): dev mode mounts KV v2 at `secret/`; metadata can be written before the first data version; a metadata POST replaces `custom_metadata` whole; old version is gone (not soft-deleted) after a write with `max_versions: 1`. Also **UNVERIFIED**: PingOne's status codes for a wrong secret or unknown environment (HITL step H1); what Spring and Tomcat log at TRACE for a raw `InputStream` read (test 6).

## Revisit when
Login lands (UI-7: who may connect), a second vendor or `private_key_jwt` arrives, Vault leaves dev mode (C2-S10, C16), or a customer needs secret history or a disconnect.
