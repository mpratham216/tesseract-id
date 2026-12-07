"""Read one IR v0 snapshot and echo what was read (VS-A1). Pure: no I/O."""

from pydantic import ValidationError

from tesseract_engine.ir.base import ParseRejection, strict_loads
from tesseract_engine.ir.generated.echo import IdentityIrV0SnapshotEcho
from tesseract_engine.ir.generated.snapshot import IdentityIrV0Snapshot
from tesseract_engine.ir.verdict import ARRAYS


def verify(body: bytes) -> IdentityIrV0SnapshotEcho:
    """Raise ParseRejection if `body` is not a valid snapshot; anything else is an engine bug."""
    try:
        text = body.decode("utf-8")  # not utf-8-sig: strict_loads must see a BOM
    except UnicodeDecodeError:
        # `from None`: the decode error carries the whole document.
        raise ParseRejection("invalidUtf8") from None
    try:
        snapshot = IdentityIrV0Snapshot.model_validate(strict_loads(text))
    except ValidationError:
        raise ParseRejection("invalidSnapshot") from None
    counts = {kind: len(getattr(snapshot, array)) for kind, array in ARRAYS.items()}
    return IdentityIrV0SnapshotEcho.model_validate(
        {"irVersion": snapshot.irVersion, "counts": counts}
    )
