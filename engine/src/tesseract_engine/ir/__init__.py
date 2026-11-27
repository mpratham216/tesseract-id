"""Identity IR: models generated from `contracts/ir/` (never edit `generated/` by hand)."""

from pydantic import BaseModel

from .generated import common, signin, snapshot, verdict

# Root document, as named in `contracts/ir/v0/invalid/index.json`.
ROOTS: dict[str, type[BaseModel]] = {
    "snapshot.json": snapshot.IdentityIrV0Snapshot,
    "signin.json": signin.IdentityIrV0Signinbatch,
    "verdict.json": verdict.IdentityIrV0Verdict,
    "common.json#/$defs/SnapshotRef": common.SnapshotRef,
}
