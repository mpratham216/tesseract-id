"""The one verdict constructor and approximation collection (C1 plan section 5, C1-S6 settled).

Rule (D5): any non-empty `used` gives RISK. No other engine code may construct PASS or FAIL.
"""

from collections.abc import Iterator
from typing import Any, Literal, cast

from pydantic import BaseModel, ConfigDict, RootModel

from .generated.common import EntityType, Reason
from .generated.snapshot import IdentityIrV0Snapshot
from .generated.verdict import IdentityIrV0Verdict, IdentityIrV0Verdict3

# v0 entity type -> its snapshot array (plan section 3).
ARRAYS: dict[str, str] = {
    "user": "users",
    "group": "groups",
    "groupMembership": "groupMemberships",
    "roleAssignment": "roleAssignments",
    "caPolicy": "caPolicies",
    "namedLocation": "namedLocations",
    "authStrength": "authStrengths",
    "authMethodPolicy": "authMethodPolicies",
    "userAuthMethods": "userAuthMethods",
    "domain": "domains",
    "device": "devices",
}


class _Ref(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)


class EntityRef(_Ref):
    kind: Literal["entity"]
    entityId: str
    pointer: str
    reason: Reason


class CoverageRef(_Ref):
    kind: Literal["coverage"]
    tenant: str
    entityType: EntityType
    reason: Reason


class ApproximationRef(RootModel[EntityRef | CoverageRef]):
    """Hashable by value, unlike the generated RootModel; same wire shape (verdict.json)."""

    model_config = ConfigDict(frozen=True)
    root: EntityRef | CoverageRef

    def __hash__(self) -> int:  # explicit: pyright does not see pydantic's frozen hash
        return hash(self.root)


def _entity(entity_id: str, pointer: str, reason: str) -> ApproximationRef:
    return ApproximationRef.model_validate(
        {"kind": "entity", "entityId": entity_id, "pointer": pointer, "reason": reason}
    )


def _walk(value: Any, pointer: str = "") -> Iterator[tuple[str, Any]]:
    yield pointer, value
    if isinstance(value, dict):
        for key, item in cast(dict[str, Any], value).items():
            yield from _walk(item, f"{pointer}/{key.replace('~', '~0').replace('/', '~1')}")
    elif isinstance(value, list):
        for index, item in enumerate(cast(list[Any], value)):
            yield from _walk(item, f"{pointer}/{index}")


def collect_approximations(snapshot: IdentityIrV0Snapshot) -> frozenset[ApproximationRef]:
    """Everything inexact: coverage, fidelity, approximated Facts, opaque arms, dangling refs."""
    document: dict[str, Any] = snapshot.model_dump(mode="json", exclude_none=True)
    entities: list[dict[str, Any]] = [e for array in ARRAYS.values() for e in document[array]]
    # An entity's own tenant (`<vendor>/<tenant>` of its id) needs coverage even if unlisted.
    tenants = set(document["tenants"]) | {"/".join(e["id"].split("/")[:2]) for e in entities}
    found: set[ApproximationRef] = set()

    items: dict[tuple[str, str], dict[str, Any]] = {}
    for c in document["coverage"]:
        # Any incomplete item for a pair wins; a complete duplicate must not hide it.
        key = (c["tenant"], c["entityType"])
        if key not in items or items[key]["kind"] == "complete":
            items[key] = c
    for tenant in tenants:
        for entity_type in ARRAYS:
            # A missing item reads as incomplete; memberKinds narrowing is the evaluator's (S6 (4)).
            item = items.get(
                (tenant, entity_type), {"kind": "incomplete", "reason": "notCollected"}
            )
            if item["kind"] != "complete":
                found.add(
                    ApproximationRef.model_validate(
                        {
                            "kind": "coverage",
                            "tenant": tenant,
                            "entityType": entity_type,
                            "reason": item["reason"],
                        }
                    )
                )

    ids = {e["id"] for e in entities}
    for entity in entities:
        for cause in entity["fidelity"].get("causes", []):
            found.add(_entity(entity["id"], "/fidelity", cause["reason"]))
        for pointer, node in _walk(entity):
            if pointer in ("", "/id", "/fidelity") or pointer.startswith("/provenance"):
                continue
            if isinstance(node, dict):
                obj = cast(dict[str, Any], node)
                if obj.get("kind") in ("approximated", "opaque"):
                    found.add(_entity(entity["id"], pointer, obj["reason"]))
            elif isinstance(node, str) and node not in ids and _is_v0_entity_id(node):
                found.add(_entity(entity["id"], pointer, "danglingReference"))
    return frozenset(found)


def _is_v0_entity_id(value: str) -> bool:
    """`<vendor>/<tenant>/<type>/<vendorId>`, v0 type only, any tenant (S6 (3)):
    other types are unmodelled, not missing."""
    parts = value.split("/")
    return len(parts) == 4 and all(parts) and parts[2] in ARRAYS


def _order(ref: dict[str, Any]) -> list[tuple[str, Any]]:
    return sorted(ref.items())  # object value order of plan section 4 (all values are strings)


def build_verdict(
    candidate: IdentityIrV0Verdict, used: frozenset[ApproximationRef]
) -> IdentityIrV0Verdict:
    """RISK whenever `used` is non-empty; otherwise the candidate. Never mutates the candidate."""
    if not used:
        return candidate
    root = candidate.root
    reasons = {"approximationUsed"}
    refs = set(used)
    if isinstance(root, IdentityIrV0Verdict3):
        reasons |= {r.value for r in root.reasons}
        refs |= {
            ApproximationRef.model_validate(a.model_dump(mode="json")) for a in root.approximations
        }
    return IdentityIrV0Verdict.model_validate(
        {
            "irVersion": root.irVersion.model_dump(mode="json"),
            "result": "RISK",
            "snapshotRef": root.snapshotRef.model_dump(mode="json", exclude_none=True),
            "reasons": sorted(reasons),
            "approximations": sorted((r.model_dump(mode="json") for r in refs), key=_order),
        }
    )
