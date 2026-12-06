"""Identity IR: models generated from `contracts/ir/` (never edit `generated/` by hand)."""

from pydantic import BaseModel

from .generated import common, echo, signin, snapshot, verdict

# Root document, as named in `contracts/ir/v0/invalid/index.json`.
ROOTS: dict[str, type[BaseModel]] = {
    "snapshot.json": snapshot.IdentityIrV0Snapshot,
    "signin.json": signin.IdentityIrV0Signinbatch,
    "verdict.json": verdict.IdentityIrV0Verdict,
    "echo.json": echo.IdentityIrV0SnapshotEcho,
    "common.json#/$defs/SnapshotRef": common.SnapshotRef,
}

# Errors must not echo input (possible PII). The generator drops both --base-class and this key
# on a RootModel (the Verdict root), so it is set here; the outermost model's config governs.
for _root in ROOTS.values():
    _root.model_config["hide_input_in_errors"] = True
    _root.model_rebuild(force=True)
