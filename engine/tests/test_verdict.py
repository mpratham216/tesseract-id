"""Acceptance tests for `build_verdict` and approximation collection (C1-S6; plan section 5).

`tesseract_engine.ir.verdict` (plan section 7) must provide:

- `build_verdict(candidate, used: frozenset[ApproximationRef])`: candidate and result are the
  generated `IdentityIrV0Verdict`.
- `collect_approximations(snapshot) -> frozenset[ApproximationRef]`: everything inexact in a
  parsed `IdentityIrV0Snapshot` (the plan names no function; QA chose this name).
- `ApproximationRef`: hashable, equal by value; `model_validate` and `model_dump(mode="json")`
  use the `ApproximationRef` shape of `verdict.json`.
"""

import ast
import copy
import functools
import json
from pathlib import Path
from typing import Any, cast

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from test_ir_models import dump, model_for, module, typed
from test_ir_schemas import (
    STATE_ARRAYS,
    contract_violations,
    golden,
    is_valid,
    repair,
    walk,
)

SRC = Path(__file__).parents[1] / "src" / "tesseract_engine"
VERDICT_PY = SRC / "ir" / "verdict.py"
TENANT = "entra/contoso-fictional"
PREFIX = f"{TENANT}/"
REASONS = [
    "danglingReference",
    "notCollected",
    "predicted",
    "stale",
    "unmodelled",
    "unrecognisedValue",
]


def verdicts() -> Any:
    return module("tesseract_engine.ir.verdict")


def verdict(document: dict[str, Any]) -> Any:
    return model_for("verdict.json").model_validate(copy.deepcopy(document))


def to_used(refs: list[dict[str, Any]]) -> frozenset[Any]:
    ref_type = verdicts().ApproximationRef
    return frozenset(ref_type.model_validate(copy.deepcopy(r)) for r in refs)


def build(candidate: dict[str, Any], used: frozenset[Any]) -> Any:
    return dump(verdicts().build_verdict(verdict(candidate), used))


def collect(document: Any) -> frozenset[Any]:
    assert is_valid(document, "snapshot.json")
    snapshot = model_for("snapshot.json").model_validate(copy.deepcopy(document))
    return verdicts().collect_approximations(snapshot)


def wire(refs: frozenset[Any]) -> list[dict[str, Any]]:
    return [ref.model_dump(mode="json") for ref in refs]


def keys(items: list[Any]) -> set[str]:
    return {typed(item) for item in items}


def entity_ref(entity_id: str, pointer: str, reason: str) -> dict[str, Any]:
    return {"kind": "entity", "entityId": entity_id, "pointer": pointer, "reason": reason}


# --- Strategies ----------------------------------------------------------------------------

artifact_ids = st.from_regex(r"[A-Za-z0-9._~-]{1,40}", fullmatch=True)
reasons = st.sampled_from(REASONS)
entity_types = st.sampled_from(sorted(STATE_ARRAYS))


def _entity_ref(kind: str, number: int, field: str, reason: str) -> dict[str, Any]:
    return entity_ref(f"{PREFIX}{kind}/x-{number}", f"/{field}", reason)


def coverage_ref(entity_type: str, reason: str) -> dict[str, Any]:
    return {"kind": "coverage", "tenant": TENANT, "entityType": entity_type, "reason": reason}


entity_refs = st.builds(
    _entity_ref,
    entity_types,
    st.integers(0, 50),
    st.sampled_from(["fidelity", "state", "grant", "scope", "accountEnabled"]),
    reasons,
)
coverage_refs = st.builds(coverage_ref, entity_types, reasons)
ref_documents = st.one_of(entity_refs, coverage_refs)


def sorted_refs(refs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    # Object value order of plan section 4: sorted [name, value] pairs.
    return sorted(refs, key=lambda r: sorted(r.items()))


@st.composite
def candidates(draw: st.DrawFn) -> dict[str, Any]:
    result = draw(st.sampled_from(["PASS", "FAIL", "RISK"]))
    document: dict[str, Any] = {
        "irVersion": "0.1",
        "result": result,
        "snapshotRef": {
            "snapshotId": draw(artifact_ids),
            "irVersion": "0.1",
            "contentHash": "sha256:" + draw(st.from_regex(r"[0-9a-f]{64}", fullmatch=True)),
        },
    }
    if result == "PASS":
        proofs = draw(st.lists(artifact_ids, min_size=1, max_size=3, unique=True))
        document["proofRefs"] = sorted(proofs)
    elif result == "FAIL":
        document["counterexampleRef"] = draw(artifact_ids)
    else:
        why = st.sampled_from(["approximationUsed", "unintendedLoss"])
        document["reasons"] = sorted(draw(st.lists(why, min_size=1, max_size=2, unique=True)))
        document["approximations"] = sorted_refs(
            draw(st.lists(ref_documents, max_size=3, unique_by=typed))
        )
    return document


# --- build_verdict -------------------------------------------------------------------------


@settings(max_examples=200, deadline=None)
@given(
    candidate=candidates(),
    refs=st.lists(ref_documents, min_size=1, max_size=6, unique_by=typed),
)
def test_any_non_empty_used_gives_risk(
    candidate: dict[str, Any], refs: list[dict[str, Any]]
) -> None:
    result = build(candidate, to_used(refs))
    assert result["result"] == "RISK"
    assert is_valid(result, "verdict.json")
    assert contract_violations(result) == []  # canonical: sorted sets
    assert result["irVersion"] == candidate["irVersion"]
    assert result["snapshotRef"] == candidate["snapshotRef"]
    # D5 cannot under-report: a RISK candidate keeps what it already said, nothing is invented.
    assert set(result["reasons"]) == {"approximationUsed", *candidate.get("reasons", [])}
    assert keys(result["approximations"]) == keys(refs + candidate.get("approximations", []))


@settings(max_examples=100, deadline=None)
@given(candidate=candidates())
def test_empty_used_leaves_the_candidate_unchanged(candidate: dict[str, Any]) -> None:
    given_model = verdict(candidate)
    result = verdicts().build_verdict(given_model, frozenset())
    assert typed(dump(result)) == typed(candidate)
    assert typed(dump(given_model)) == typed(candidate)


@settings(max_examples=50, deadline=None)
@given(
    candidate=candidates(),
    refs=st.lists(ref_documents, min_size=1, max_size=5, unique_by=typed),
)
def test_build_verdict_does_not_mutate_the_candidate_and_ignores_order(
    candidate: dict[str, Any], refs: list[dict[str, Any]]
) -> None:
    given_model = verdict(candidate)
    first = verdicts().build_verdict(given_model, to_used(refs))
    assert typed(dump(given_model)) == typed(candidate)
    assert typed(dump(first)) == typed(build(candidate, to_used(refs[::-1])))


def test_approximation_refs_are_values() -> None:
    document = golden("verdict-risk.json")["approximations"]
    assert to_used(document + document) == to_used(document)
    assert keys(wire(to_used(document))) == keys(document)


# --- Collection: one test per approximation layer ------------------------------------------


def approximated_golden() -> Any:
    return golden("snapshot-approximated.json")


def entities(document: Any) -> list[dict[str, Any]]:
    return [e for array in STATE_ARRAYS.values() for e in document[array]]


def arms(document: Any, kind: str) -> list[dict[str, Any]]:
    """Expected refs for every object of this kind in an entity, fidelity excluded."""
    return [
        entity_ref(entity["id"], pointer, cast(str, node["reason"]))
        for entity in entities(document)
        for pointer, node in walk(entity)
        if isinstance(node, dict)
        and pointer != "/fidelity"
        and cast(dict[str, Any], node).get("kind") == kind
    ]


def assert_collected(expected: list[dict[str, Any]], collected: frozenset[Any]) -> None:
    assert expected, "vacuous: the golden has nothing for this layer"
    assert keys(expected) - keys(wire(collected)) == set()


def test_layer_collection_every_incomplete_coverage_item_is_collected() -> None:
    document = approximated_golden()
    expected = [
        {
            "kind": "coverage",
            "tenant": item["tenant"],
            "entityType": item["entityType"],
            "reason": item["reason"],
        }
        for item in document["coverage"]
        if item["kind"] == "incomplete"
    ]
    collected = collect(document)
    assert_collected(expected, collected)
    assert keys([r for r in wire(collected) if r["kind"] == "coverage"]) == keys(expected)


@pytest.mark.parametrize("entity_type", sorted(STATE_ARRAYS))
def test_layer_collection_a_missing_coverage_item_reads_as_incomplete(entity_type: str) -> None:
    """Plan section 4. The reason of an absent item is not specified."""
    document = golden("snapshot-full.json")
    document["coverage"] = [c for c in document["coverage"] if c["entityType"] != entity_type]
    found = {(r["tenant"], r["entityType"]) for r in wire(collect(document)) if "tenant" in r}
    assert found == {(TENANT, entity_type)}


def test_layer_field_every_approximated_fact_is_collected() -> None:
    document = approximated_golden()
    assert_collected(arms(document, "approximated"), collect(document))


def test_layer_construct_every_opaque_arm_is_collected() -> None:
    document = approximated_golden()
    assert_collected(arms(document, "opaque"), collect(document))


def test_layer_entity_every_approximated_fidelity_cause_is_collected() -> None:
    document = approximated_golden()
    expected = [
        entity_ref(entity["id"], "/fidelity", cause["reason"])
        for entity in entities(document)
        for cause in entity["fidelity"].get("causes", [])
    ]
    assert_collected(expected, collect(document))


def assert_dangling(collected: list[dict[str, Any]], entity_id: str, pointers: set[str]) -> None:
    found = [
        r
        for r in collected
        if r.get("entityId") == entity_id
        and r["pointer"] in pointers
        and r["reason"] == "danglingReference"
    ]
    assert found, f"no danglingReference for {entity_id} at {sorted(pointers)}: {collected}"


def test_layer_reference_the_dangling_reference_in_the_golden_is_collected() -> None:
    document = approximated_golden()
    sites = [
        (entity["id"], pointer)
        for entity in entities(document)
        for pointer, node in walk(entity)
        if isinstance(node, dict)
        and cast(dict[str, Any], node).get("ref") == f"{PREFIX}group/g-missing"
    ]
    assert len(sites) == 1
    entity_id, pointer = sites[0]
    assert_dangling(wire(collect(document)), entity_id, {pointer, f"{pointer}/ref"})


MEMBERSHIP = (
    f"{PREFIX}groupMembership/entra%2Fcontoso-fictional%2Fgroup%2Fg-1"
    ":entra%2Fcontoso-fictional%2Fuser%2Fu-1"
)
USER_METHODS = f"{PREFIX}userAuthMethods/entra%2Fcontoso-fictional%2Fuser%2Fu-1"


def member(pointer: str) -> set[str]:
    return {pointer, f"{pointer}/ref"}


# removed target -> every (referrer, acceptable pointers) in snapshot-full
REFERRERS: dict[str, list[tuple[str, set[str]]]] = {
    "group/g-1": [
        (f"{PREFIX}caPolicy/p-1", member("/conditions/3/exclude/0")),
        (f"{PREFIX}authMethodPolicy/fido2", member("/targets/exclude/0")),
        (MEMBERSHIP, {"/groupId"}),
    ],
    "user/u-1": [
        (MEMBERSHIP, member("/memberId")),
        (f"{PREFIX}roleAssignment/ra-1", {"/principalId"}),
        (USER_METHODS, {"/userId"}),
        (f"{PREFIX}device/d-1", {"/userIds", "/userIds/value", "/userIds/value/0"}),
    ],
    "user/u-2": [(f"{PREFIX}caPolicy/p-2", member("/conditions/0/include/0"))],
    "namedLocation/nl-1": [(f"{PREFIX}caPolicy/p-1", member("/conditions/4/include/1"))],
    "authStrength/as-1": [(f"{PREFIX}caPolicy/p-1", member("/grant/items/0"))],
    "domain/contoso.example": [(f"{PREFIX}user/u-1", {"/domainId", "/domainId/value"})],
}


@pytest.mark.parametrize("target", REFERRERS)
def test_layer_reference_removing_a_target_makes_every_reference_to_it_dangle(
    target: str,
) -> None:
    document = golden("snapshot-full.json")
    array = STATE_ARRAYS[target.split("/")[0]]
    kept = [e for e in document[array] if e["id"] != PREFIX + target]
    assert len(kept) == len(document[array]) - 1
    document[array] = kept
    collected = wire(collect(document))
    for entity_id, pointers in REFERRERS[target]:
        assert_dangling(collected, entity_id, pointers)


def test_layer_reference_a_missing_target_in_an_unlisted_tenant_dangles() -> None:
    """Plan C1-S6 (3): a v0 type segment and no entity with that id; the tenant does not matter."""
    document = golden("snapshot-full.json")
    target = "entra/t2/group/g-9"
    assert "entra/t2" not in document["tenants"]
    policy = next(p for p in document["caPolicies"] if p["id"] == f"{PREFIX}caPolicy/p-1")
    repair(policy, {"pointer": "/conditions/3/exclude/0/ref", "value": target})
    collected = collect(document)
    assert_dangling(wire(collected), policy["id"], member("/conditions/3/exclude/0"))
    assert build(golden("verdict-pass.json"), collected)["result"] == "RISK"


@pytest.mark.parametrize(
    "incomplete_first", [True, False], ids=["incomplete-first", "complete-first"]
)
def test_layer_collection_a_complete_duplicate_does_not_hide_an_incomplete_item(
    incomplete_first: bool,
) -> None:
    document = golden("snapshot-full.json")
    complete = next(c for c in document["coverage"] if c["entityType"] == "user")
    assert complete["kind"] == "complete"
    incomplete = {
        "tenant": complete["tenant"],
        "entityType": "user",
        "kind": "incomplete",
        "reason": "predicted",
    }
    others = [c for c in document["coverage"] if c is not complete]
    pair = [incomplete, complete] if incomplete_first else [complete, incomplete]
    document["coverage"] = others + pair
    collected = collect(document)
    assert keys(wire(collected)) == keys([coverage_ref("user", "predicted")])
    assert build(golden("verdict-pass.json"), collected)["result"] == "RISK"


def test_layer_collection_an_unlisted_tenant_with_an_entity_has_no_coverage() -> None:
    """Plan section 4: one coverage item per entity type per tenant, and a missing one reads as
    incomplete. So all v0 types of the tenant apply, not only the entity's: its absent
    memberships, policies and so on are not facts either."""
    document = golden("snapshot-full.json")
    other = "entra/t9"
    assert document["tenants"] == [TENANT]
    user = copy.deepcopy(next(u for u in document["users"] if u["id"] == f"{PREFIX}user/u-1"))
    user["id"] = f"{other}/user/u-1"
    document["users"] = sorted([*document["users"], user], key=lambda u: u["id"])
    assert contract_violations(document) == []
    collected = collect(document)
    expected = [
        {"kind": "coverage", "tenant": other, "entityType": t, "reason": "notCollected"}
        for t in STATE_ARRAYS
    ]
    assert keys(wire(collected)) == keys(expected)
    result = build(golden("verdict-pass.json"), collected)
    assert result["result"] == "RISK"
    assert keys(result["approximations"]) == keys(expected)


def test_an_exact_snapshot_collects_nothing() -> None:
    """Without this, a collector that always reports something would pass every layer test."""
    assert collect(golden("snapshot-full.json")) == frozenset()


def test_the_empty_snapshot_collects_nothing() -> None:
    assert collect(golden("snapshot-minimal.json")) == frozenset()


def test_collected_refs_are_valid_and_point_into_the_snapshot() -> None:
    document = approximated_golden()
    by_id = {e["id"]: {pointer for pointer, _ in walk(e)} for e in entities(document)}
    collected = wire(collect(document))
    risk = golden("verdict-risk.json")
    risk["approximations"] = collected
    assert is_valid(risk, "verdict.json")
    for ref in collected:
        if ref["kind"] == "entity":
            assert ref["pointer"] in by_id[ref["entityId"]], ref


def test_collected_set_turns_a_pass_into_risk_that_lists_it() -> None:
    collected = collect(approximated_golden())
    result = build(golden("verdict-pass.json"), collected)
    assert result["result"] == "RISK"
    assert keys(result["approximations"]) == keys(wire(collected))


# --- Exact -> approximated can change a verdict only to RISK -------------------------------

Site = tuple[str, str]  # (pointer in the snapshot, replacement as JSON)

OPAQUE = {"kind": "opaque", "reason": "predicted", "sourcePointer": "/planted"}
FIELD = {"kind": "approximated", "reason": "predicted", "detailCode": "planted"}
FIDELITY = {"kind": "approximated", "causes": [{"reason": "predicted", "detailCode": "planted"}]}


def exact_sites(document: Any) -> list[Site]:
    """Every place where the schema lets an exact item become inexact."""
    found: list[Site] = []
    for pointer, node in list(walk(document)):
        if not isinstance(node, dict) or "kind" not in node:
            continue
        obj = cast(dict[str, Any], node)
        if obj["kind"] in ("opaque", "approximated", "incomplete"):
            continue
        if pointer.startswith("/coverage/"):
            incomplete = {
                "tenant": obj["tenant"],
                "entityType": obj["entityType"],
                "kind": "incomplete",
                "reason": "predicted",
            }
            found.append((pointer, json.dumps(incomplete)))
            continue
        replacement = FIDELITY if pointer.endswith("/fidelity") else None
        for option in [replacement] if replacement else [FIELD, OPAQUE]:
            changed = copy.deepcopy(document)
            repair(changed, {"pointer": pointer, "value": option})
            if is_valid(changed, "snapshot.json"):
                found.append((pointer, json.dumps(option)))
                break
    return found


@functools.cache
def full_sites() -> tuple[Site, ...]:
    return tuple(exact_sites(golden("snapshot-full.json")))


def remaining_sites(changed: list[str]) -> list[Site]:
    """`exact_sites` after changes at these pointers, without revalidating every site (slow):
    a change removes only the sites at or below it."""
    return [
        site
        for site in full_sites()
        if not any(site[0] == p or site[0].startswith(f"{p}/") for p in changed)
    ]


def apply(document: Any, site: Site) -> dict[str, Any]:
    """Apply the change and return the ref it must add to the collected set."""
    pointer, replacement = site
    value: dict[str, Any] = json.loads(replacement)
    repair(document, {"pointer": pointer, "value": value})
    _, array, index, *rest = pointer.split("/")
    if array == "coverage":
        return {
            "kind": "coverage",
            "tenant": value["tenant"],
            "entityType": value["entityType"],
            "reason": "predicted",
        }
    return entity_ref(document[array][int(index)]["id"], "/" + "/".join(rest), "predicted")


def test_the_exact_sites_cover_every_layer() -> None:
    """Guards the property below against being vacuous (passes without the implementation)."""
    options = [(p, json.loads(r)) for p, r in full_sites()]
    assert any(p.startswith("/coverage/") for p, _ in options)
    assert any(p.endswith("/fidelity") for p, _ in options)
    assert any(v == FIELD for _, v in options)
    assert any(v == OPAQUE for _, v in options)


@pytest.mark.parametrize("index", range(4), ids=["coverage", "fidelity", "field", "opaque"])
def test_each_layer_alone_turns_a_pass_into_risk(index: int) -> None:
    def matches(site: Site) -> bool:
        pointer, value = site[0], json.loads(site[1])
        return [
            pointer.startswith("/coverage/"),
            pointer.endswith("/fidelity"),
            value == FIELD,
            value == OPAQUE,
        ][index]

    for site in filter(matches, full_sites()):
        document = golden("snapshot-full.json")
        added = apply(document, site)
        collected = collect(document)
        assert typed(added) in keys(wire(collected)), site
        assert build(golden("verdict-pass.json"), collected)["result"] == "RISK"


@settings(max_examples=60, deadline=None)
@given(data=st.data(), candidate=candidates())
def test_turning_an_exact_item_approximated_changes_a_verdict_only_to_risk(
    data: st.DataObject, candidate: dict[str, Any]
) -> None:
    document = golden("snapshot-full.json")
    # Start anywhere from exact to partly approximated.
    changed: list[str] = []
    for _ in range(data.draw(st.integers(0, 2), label="already approximated")):
        site = data.draw(st.sampled_from(remaining_sites(changed)), label="before")
        apply(document, site)
        changed.append(site[0])
    before = build(candidate, collect(document))
    site = data.draw(st.sampled_from(remaining_sites(changed)), label="change")
    added = apply(document, site)
    collected = collect(document)
    after = build(candidate, collected)
    assert typed(added) in keys(wire(collected))
    assert after["result"] == "RISK", (before, after)


# --- One constructor (AST) -----------------------------------------------------------------

PASS_FAIL = {"IdentityIrV0Verdict1", "IdentityIrV0Verdict2"}  # generated PASS and FAIL arms
VERDICT_ROOT = "IdentityIrV0Verdict"  # its validators build PASS and FAIL too


def constructions(source: str) -> list[int]:
    """Lines that could construct PASS or FAIL. Static only: dynamic lookups are not seen."""
    found: set[int] = set()
    tree = ast.parse(source)
    for node in ast.walk(tree):
        match node:
            # Any mention of a PASS or FAIL model: call, alias, subclass or import.
            case ast.Name(id=name) | ast.Attribute(attr=name) if name in PASS_FAIL:
                found.add(node.lineno)
            case ast.alias(name=name) if name in PASS_FAIL:
                found.add(node.lineno)
            # Renaming the root would hide the calls checked below.
            case ast.alias(name=name, asname=str()) if name == VERDICT_ROOT:
                found.add(node.lineno)
            case ast.Call(func=func):
                chain = {n.id for n in ast.walk(func) if isinstance(n, ast.Name)}
                chain |= {n.attr for n in ast.walk(func) if isinstance(n, ast.Attribute)}
                if VERDICT_ROOT in chain:
                    found.add(node.lineno)
            case ast.keyword(arg="result", value=ast.Constant(value="PASS" | "FAIL")):
                found.add(node.value.lineno)
            case ast.Dict(keys=dict_keys, values=values):
                for key, value in zip(dict_keys, values, strict=True):
                    match key, value:
                        case ast.Constant(value="result"), ast.Constant(value="PASS" | "FAIL"):
                            found.add(value.lineno)
                        case _:
                            pass
            case _:
                pass
    return sorted(found)


@pytest.mark.parametrize(
    "source",
    [
        "verdict.IdentityIrV0Verdict1(irVersion=v)",
        "from x.verdict import IdentityIrV0Verdict2 as Fail",
        "Pass = verdict.IdentityIrV0Verdict1",
        "IdentityIrV0Verdict.model_validate(data)",
        "verdict.IdentityIrV0Verdict(root=x)",
        "from x.verdict import IdentityIrV0Verdict as V",
        "Anything(result='PASS')",
        "ROOTS['verdict.json'].model_validate({'result': 'FAIL'})",
    ],
)
def test_the_ast_check_catches_a_planted_construction(source: str) -> None:
    """Checks the oracle itself (passes without the implementation)."""
    assert constructions(source) == [1]


def test_the_ast_check_allows_naming_the_root_type() -> None:
    source = "ROOTS = {'verdict.json': verdict.IdentityIrV0Verdict}\nx: IdentityIrV0Verdict\n"
    assert constructions(source) == []


def test_pass_and_fail_are_constructed_only_in_verdict_py() -> None:
    assert VERDICT_PY.is_file(), "C1-S6 not implemented: tesseract_engine/ir/verdict.py"
    offenders = [
        f"{path.relative_to(SRC).as_posix()}:{line}"
        for path in sorted(SRC.rglob("*.py"))
        # generated/ only defines the models
        if path != VERDICT_PY and path.parent != SRC / "ir" / "generated"
        for line in constructions(path.read_text("utf-8"))
    ]
    assert offenders == []
