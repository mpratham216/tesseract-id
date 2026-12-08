# VS-A2 contract drafts (T0, for QA's T1 red commit)

Part of the [VS-A2 plan](VS-A2-verdict-end-to-end.md) (section 13). Lit: the PO reads these with the plan.
QA copies these verbatim into the red commit with the goldens and the `echo.json` deletions (ADR-0006 rule 7). Keywords: only those of C1 plan section 7 and the existing schemas. `EntityCounts` is `echo.json`'s, unchanged.

**`contracts/ir/v0/verification.json` (new)**
```json
{
 "$schema": "https://json-schema.org/draft/2020-12/schema",
 "title": "Identity IR v0: Verification",
 "description": "VS-A2: what the engine read from one snapshot and its verdict. The engine computes every count and builds the verdict only through build_verdict (ADR-0007 rule 3); the platform checks it with hand-written records and passes the bytes through; the console shows them unchanged. Shared by contracts/api/engine.yaml and contracts/api/platform.yaml. Replaces echo.json.",
 "type": "object",
 "properties": {
  "counts": {"$ref": "#/$defs/EntityCounts"},
  "irVersion": {"$ref": "common.json#/$defs/IrVersion"},
  "verdict": {"$ref": "verdict.json"}
 },
 "required": ["counts", "irVersion", "verdict"],
 "additionalProperties": false,
 "$defs": {
  "EntityCounts": {
   "description": "Number of items in each snapshot entity array, one property per EntityType value (common.json), all required.",
   "type": "object",
   "properties": {
    "authMethodPolicy": {"type": "integer", "minimum": 0},
    "authStrength": {"type": "integer", "minimum": 0},
    "caPolicy": {"type": "integer", "minimum": 0},
    "device": {"type": "integer", "minimum": 0},
    "domain": {"type": "integer", "minimum": 0},
    "group": {"type": "integer", "minimum": 0},
    "groupMembership": {"type": "integer", "minimum": 0},
    "namedLocation": {"type": "integer", "minimum": 0},
    "roleAssignment": {"type": "integer", "minimum": 0},
    "user": {"type": "integer", "minimum": 0},
    "userAuthMethods": {"type": "integer", "minimum": 0}
   },
   "required": [
    "authMethodPolicy", "authStrength", "caPolicy", "device", "domain", "group",
    "groupMembership", "namedLocation", "roleAssignment", "user", "userAuthMethods"
   ],
   "additionalProperties": false
  }
 }
}
```

**`contracts/api/engine.yaml`: set `info.version` 0.2.0, then replace the whole `/verify` path item with**
```yaml
  /verify:
    post:
      operationId: verify
      summary: Read one IR v0 snapshot and return its verification (counts and verdict, VS-A2)
      description: >-
        The body is read as raw bytes, parsed with the strict reader (ADR-0006 rule 3) and
        validated against the generated snapshot model. Counts are the lengths of the snapshot
        entity arrays. The verdict is built only by build_verdict (ADR-0007 rule 3): the
        candidate is PASS with proofRefs ["structural-check-v0"] (a fixed id, not a stored
        artifact before C12) and becomes RISK when any approximation is used; FAIL is not
        produced before C11. snapshotRef.contentHash is "sha256:" + the SHA-256 of the exact
        request bytes, and snapshotRef.snapshotId is the same 64-hex digest (VS-A2 Q3, Q4;
        ADR-0007 follow-ups). Content-Type is not enforced (only the platform calls this; it
        always sends application/json).
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: "../ir/v0/snapshot.json"
      responses:
        "200":
          description: The verification.
          content:
            application/json:
              schema:
                $ref: "../ir/v0/verification.json"
        "400":
          description: >-
            Not a valid IR v0 snapshot (strict parse or model validation failed). The body never
            contains input text; its shape is defined by VS-A3.
```

**`contracts/api/platform.yaml`: in `info.description` replace "the echo body is the same schema the engine returns" with "the verification body is the same schema the engine returns", set `info.version` to the next minor after the version on main when the red commit is made (0.4.0 if S1a has merged, else 0.3.0, and S1a then takes the next), then replace the whole `/api/verifications` path item with** (it keeps S1-h's `421`, which must stay on `verifySnapshot`)
```yaml
  /api/verifications:
    post:
      operationId: verifySnapshot
      summary: Send one IR v0 snapshot through the engine and return its verification (VS-A2)
      description: >-
        The platform reads at most 4 MiB (4194304 bytes, a constant) of the body; it does not
        trust Content-Length alone. It checks the bytes strictly with `IrJson` as a `Snapshot`,
        then forwards the same bytes, unchanged, to the engine's `POST /verify` (ADR-0010). It
        reads the engine's reply (within the reply cap of ADR-0010 point 5, `Content-Type: application/json`) with `IrJson`
        into hand-written `Verification` records, checks that `verdict.snapshotRef.contentHash`
        equals "sha256:" + the SHA-256 of the bytes it forwarded, and returns the engine's bytes
        unchanged. The console shows the verdict and never computes one. Nothing is stored.
        No authentication yet (local stack on 127.0.0.1 only; login is UI-7). Error bodies and
        engine-down mapping are VS-A3.
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: "../ir/v0/snapshot.json"
      responses:
        "200":
          description: The engine's verification, checked and passed through unchanged.
          content:
            application/json:
              schema:
                $ref: "../ir/v0/verification.json"
        "400":
          description: >-
            Not a valid IR v0 snapshot. The engine was not called. The body never contains input
            text; its shape is defined by VS-A3.
        "413":
          description: Body larger than 4 MiB. The engine was not called.
        "415":
          description: Content-Type is not application/json. The engine was not called.
        "421":
          $ref: "#/components/responses/HostNotAllowed"
        "502":
          description: >-
            The engine's reply was unusable: not 200, not application/json, over the reply cap (ADR-0010 point 5), not a
            valid verification, or its contentHash does not match the forwarded bytes. Also
            engine down or timed out until VS-A3 maps those. Empty body; nothing is logged.
```
**UNVERIFIED:** that `codegen` resolves a whole-file `$ref` (`"verdict.json"`, no fragment) inside an IR schema; the existing IR schemas only use `common.json#/$defs/...`. If it does not, QA reports; fallback is a `$defs` entry in `verdict.json` that the root refers to, which is a contract change for the PO.
