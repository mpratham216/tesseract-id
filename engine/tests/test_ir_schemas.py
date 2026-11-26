"""Contract tests for the Identity IR schemas (C1 plan sections 3-9; ADR-0007).

To cover more schemas (C1-S2b), extend SCHEMAS and GOLDENS and add negatives to invalid/index.json.
"""

import functools
import json
from collections.abc import Iterator
from itertools import pairwise
from pathlib import Path
from typing import Any, cast
from urllib.parse import quote, urljoin

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).parents[2] / "contracts" / "ir" / "v0"
BASE = "file:///ir/v0/"
DIALECT = "https://json-schema.org/draft/2020-12/schema"

SCHEMAS = ["common.json", "directory.json", "snapshot.json"]
GOLDENS = {
    "snapshot-minimal.json": "snapshot.json",
    "snapshot-directory.json": "snapshot.json",
    "snapshot-ref.json": "common.json#/$defs/SnapshotRef",
    # No snapshot may hold this arm until C1-S2b adds Domain (F7).
    "fact-entity-id.json": "common.json#/$defs/FactEntityId",
}
OPTIONAL = {"memberKinds"}  # the only optional property these goldens use
STATE_ARRAYS = {
    "user": "users",
    "group": "groups",
    "groupMembership": "groupMemberships",
    "roleAssignment": "roleAssignments",
}
# Section 7 list, plus the structural and annotation keywords any closed object schema needs.
# fmt: off
KEYWORDS = {
    "$schema", "$id", "$defs", "$ref", "const", "oneOf", "additionalProperties", "pattern",
    "minLength", "maxLength", "enum", "items", "minItems", "minimum", "maximum",
    "type", "properties", "required", "title", "description",
}
# fmt: on
INDEX: list[dict[str, Any]] = json.loads((ROOT / "invalid" / "index.json").read_text("utf-8"))


def cases(stage: str) -> list[Any]:
    return [pytest.param(e, id=e["file"]) for e in INDEX if e["stage"] == stage]


MAX_INT = 2**53  # section 4 canonical form


class ParseRejection(ValueError):
    pass


def strict_loads(text: str) -> Any:
    """The `parser` stage: no duplicate keys, floats, NaN, Infinity, huge ints or trailing text."""

    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        if len(dict(items)) != len(items):
            raise ParseRejection("duplicateKey")
        return dict(items)

    def no_float(_: str) -> Any:
        raise ParseRejection("floatToken")

    def no_constant(_: str) -> Any:
        raise ParseRejection("nonFiniteToken")

    def bounded_int(token: str) -> int:
        if abs(int(token)) > MAX_INT:
            raise ParseRejection("integerRange")
        return int(token)

    try:
        return json.loads(
            text,
            object_pairs_hook=pairs,
            parse_float=no_float,
            parse_constant=no_constant,
            parse_int=bounded_int,
        )
    except json.JSONDecodeError as error:
        if error.msg == "Extra data":
            raise ParseRejection("trailingText") from error
        raise


def sort_key(value: Any) -> tuple[Any, ...]:
    """Section 4 value order: boolean < integer < string < array < object."""
    if isinstance(value, bool):
        return (0, value)
    if isinstance(value, int):
        return (1, value)
    if isinstance(value, str):
        return (2, value)  # Python compares by code point
    if isinstance(value, list):
        return (3, tuple(sort_key(v) for v in cast(list[Any], value)))
    obj = cast(dict[str, Any], value)
    return (4, tuple(sort_key([k, obj[k]]) for k in sorted(obj)))


def walk(value: Any, pointer: str = "") -> Iterator[tuple[str, Any]]:
    yield pointer, value
    if isinstance(value, dict):
        for k, v in cast(dict[str, Any], value).items():
            yield from walk(v, f"{pointer}/{k.replace('~', '~0').replace('/', '~1')}")
    elif isinstance(value, list):
        for i, v in enumerate(cast(list[Any], value)):
            yield from walk(v, f"{pointer}/{i}")


def order_violations(document: Any) -> list[tuple[str, str]]:
    """The `contract` stage: every array is a set; entity arrays sort by id."""
    found: list[tuple[str, str]] = []
    for pointer, node in walk(document):
        if isinstance(node, list):
            items = cast(list[Any], node)
            entities = all(isinstance(v, dict) and "provenance" in v for v in items)
            keys = [sort_key(v["id"] if entities else v) for v in items]
            ordered = sorted(keys)
            if any(a == b for a, b in pairwise(ordered)):
                found.append(("duplicateMember", pointer))
            elif keys != ordered:
                found.append(("unsorted", pointer))
    return found


@functools.cache
def schema(name: str) -> dict[str, Any]:
    path = ROOT / name
    assert path.is_file(), f"schema not written yet: contracts/ir/v0/{name}"
    return strict_loads(path.read_text("utf-8"))


@functools.cache
def registry() -> Any:
    resources = [(BASE + n, Resource[Any].from_contents(schema(n))) for n in SCHEMAS]
    return Registry[Any]().with_resources(resources).crawl()


def is_valid(document: Any, ref: str) -> bool:
    validator = Draft202012Validator({"$ref": urljoin(BASE, ref)}, registry=registry())
    return validator.is_valid(document)  # pyright: ignore[reportUnknownMemberType]


def golden(name: str) -> Any:
    return strict_loads((ROOT / "golden" / name).read_text("utf-8"))


def subschemas(node: dict[str, Any], pointer: str = "") -> Iterator[tuple[str, dict[str, Any]]]:
    yield pointer, node
    for key in ("$defs", "properties"):
        for name, child in node.get(key, {}).items():
            yield from subschemas(child, f"{pointer}/{key}/{name}")
    for i, child in enumerate(node.get("oneOf", [])):
        yield from subschemas(child, f"{pointer}/oneOf/{i}")
    if isinstance(node.get("items"), dict):
        yield from subschemas(node["items"], f"{pointer}/items")


def resolve(ref: str, current: str) -> tuple[str, str, dict[str, Any]]:
    name, _, pointer = ref.partition("#")
    name = name.rsplit("/", 1)[-1] or current
    node: Any = schema(name)
    for part in pointer.split("/")[1:]:
        node = node[part]
    return name, pointer, node


@pytest.mark.parametrize("name", SCHEMAS)
def test_schema_compiles_under_2020_12(name: str) -> None:
    assert schema(name)["$schema"] == DIALECT
    Draft202012Validator.check_schema(schema(name))


@pytest.mark.parametrize("name", SCHEMAS)
def test_schema_uses_only_section_7_keywords(name: str) -> None:
    for pointer, node in subschemas(schema(name)):
        where = f"{name}#{pointer}"
        assert set(node) <= KEYWORDS, f"{where}: {set(node) - KEYWORDS}"
        if "type" in node:  # a list would be a nullable type array
            assert node["type"] in ("object", "array", "string", "integer", "boolean"), where
        if node.get("type") == "object" or "properties" in node:
            assert node.get("additionalProperties") is False, f"{where} is open"
        if "$ref" in node:
            resolve(node["$ref"], name)


@pytest.mark.parametrize("name", SCHEMAS)
def test_every_union_has_a_distinct_const_discriminator(name: str) -> None:
    for pointer, node in subschemas(schema(name)):
        if "oneOf" not in node:
            continue
        tags: list[dict[str, Any]] = []
        for branch in node["oneOf"]:
            current = name
            while "$ref" in branch:
                current, _, branch = resolve(branch["$ref"], current)
            tags.append(
                {
                    key: prop["const"]
                    for key, prop in branch.get("properties", {}).items()
                    if "const" in prop and key in branch.get("required", [])
                }
            )
        assert any(
            all(key in t for t in tags) and len({t[key] for t in tags}) == len(tags)
            for key in tags[0]
        ), f"{name}#{pointer}: {tags}"


def test_no_unlisted_schema_file() -> None:
    assert {p.name for p in ROOT.glob("*.json")} <= set(SCHEMAS)


def test_every_fixture_is_listed() -> None:
    assert {p.name for p in (ROOT / "golden").glob("*.json")} == set(GOLDENS)
    negatives = {p.name for p in (ROOT / "invalid").glob("*.json")} - {"index.json"}
    assert sorted(negatives) == sorted(e["file"] for e in INDEX)
    assert {e["stage"] for e in INDEX} == {"parser", "schema", "contract"}


@pytest.mark.parametrize("name", GOLDENS)
def test_golden_is_valid_and_canonical(name: str) -> None:
    document = golden(name)
    assert is_valid(document, GOLDENS[name])
    assert order_violations(document) == []
    assert all(v is not None for _, v in walk(document))


@pytest.mark.parametrize("name", ["snapshot-minimal.json", "snapshot-directory.json"])
def test_snapshot_golden_has_one_coverage_item_per_type_and_tenant(name: str) -> None:
    document = golden(name)
    covered = sorted((c["tenant"], c["entityType"]) for c in document["coverage"])
    assert covered == sorted((t, e) for t in document["tenants"] for e in STATE_ARRAYS)


@pytest.mark.parametrize("name", ["snapshot-minimal.json", "snapshot-directory.json"])
def test_snapshot_golden_exact_domain_id_names_a_domain_in_the_snapshot(name: str) -> None:
    """F7 (ADR-0007 rule 8)."""
    document = golden(name)
    domains = {d["id"] for d in document.get("domains", [])}
    exact = {u["domainId"]["value"] for u in document["users"] if u["domainId"]["kind"] == "exact"}
    assert exact <= domains


def test_minimal_golden_is_empty_and_complete() -> None:
    document = golden("snapshot-minimal.json")
    assert all(document[array] == [] for array in STATE_ARRAYS.values())
    assert {c["kind"] for c in document["coverage"]} == {"complete"}


def test_every_def_and_union_arm_appears_in_a_golden() -> None:
    expected = {
        (name, pointer)
        for name in SCHEMAS
        for pointer, _ in subschemas(schema(name))
        if pointer.split("/")[-2:-1] in (["$defs"], ["oneOf"])
    }
    seen: set[tuple[str, str]] = set()

    def visit(name: str, pointer: str, node: dict[str, Any], value: Any) -> None:
        seen.add((name, pointer))
        if "$ref" in node:
            visit(*resolve(node["$ref"], name), value)
        for i, branch in enumerate(node.get("oneOf", [])):
            arm = f"{pointer}/oneOf/{i}"
            if is_valid(value, f"{name}#{arm}"):
                visit(name, arm, branch, value)
        if isinstance(value, dict):
            for key, child in node.get("properties", {}).items():
                if key in value:
                    visit(name, f"{pointer}/properties/{key}", child, value[key])
        if isinstance(value, list) and "items" in node:
            for item in cast(list[Any], value):
                visit(name, f"{pointer}/items", node["items"], item)

    for file, ref in GOLDENS.items():
        visit(*resolve(ref, ref), golden(file))
    assert expected - seen == set()


@pytest.mark.parametrize("case", cases("parser"))
def test_parser_negative(case: dict[str, Any]) -> None:
    text = (ROOT / "invalid" / case["file"]).read_text("utf-8")
    with pytest.raises(ParseRejection, match=case["reason"]):
        strict_loads(text)
    if case["reason"] != "floatToken":  # a lenient reader must find nothing else wrong
        document = json.JSONDecoder().raw_decode(text)[0]
        if "fix" in case:
            repair(document, case["fix"])
        assert is_valid(document, case["root"])


def repair(document: Any, fix: dict[str, Any]) -> None:
    """Set the value at the fix pointer, or delete it when the fix has no value."""
    *parents, last = fix["pointer"].split("/")[1:]
    target: Any = document
    for part in parents:
        target = target[int(part) if isinstance(target, list) else part]
    if "value" in fix:
        target[last] = fix["value"]
    else:
        del target[last]


@given(st.integers(min_value=-MAX_INT, max_value=MAX_INT))
def test_strict_loads_keeps_integers_in_range(number: int) -> None:
    assert strict_loads(str(number)) == number


@given(st.integers(min_value=MAX_INT + 1), st.sampled_from([1, -1]))
def test_strict_loads_rejects_integers_out_of_range(magnitude: int, sign: int) -> None:
    with pytest.raises(ParseRejection, match="integerRange"):
        strict_loads(str(sign * magnitude))


@pytest.mark.parametrize("case", cases("schema"))
def test_schema_negative(case: dict[str, Any]) -> None:
    document = strict_loads((ROOT / "invalid" / case["file"]).read_text("utf-8"))
    assert not is_valid(document, case["root"])
    # Repairing the one named defect makes it valid, so it was rejected for that reason.
    repair(document, case["fix"])
    assert is_valid(document, case["root"])


@pytest.mark.parametrize("case", cases("contract"))
def test_contract_negative(case: dict[str, Any]) -> None:
    document = strict_loads((ROOT / "invalid" / case["file"]).read_text("utf-8"))
    assert is_valid(document, case["root"])
    assert order_violations(document) == [(case["reason"], case["pointer"])]


@pytest.mark.parametrize("name", GOLDENS)
def test_golden_mutants_are_rejected(name: str) -> None:
    """Section 9 item 3: remove a required property, add an unknown one, set one to null."""
    document = golden(name)
    assert is_valid(document, GOLDENS[name])
    survivors: list[str] = []

    def check(label: str) -> None:
        if is_valid(document, GOLDENS[name]):
            survivors.append(label)

    for pointer, node in list(walk(document)):
        if not isinstance(node, dict):
            continue
        obj = cast(dict[str, Any], node)
        for key, original in list(obj.items()):
            obj[key] = None
            check(f"null {pointer}/{key}")
            del obj[key]
            if key not in OPTIONAL:
                check(f"remove {pointer}/{key}")
            obj[key] = original
        obj["unexpected"] = True
        check(f"extra {pointer}")
        del obj["unexpected"]
    assert survivors == []


def enc(text: str) -> str:
    return quote(text, safe="")  # upper-case hex; only RFC 3986 unreserved left as is


def with_id(array: str, entity_id: str) -> bool:
    document = golden("snapshot-directory.json")
    document[array][0]["id"] = entity_id
    return is_valid(document, "snapshot.json")


segments = st.text(st.characters(exclude_categories=["Cs"]), min_size=1, max_size=20)


@settings(max_examples=100, deadline=None)
@given(tenant=segments, vendor_id=segments)
def test_id_pattern_accepts_any_percent_encoded_segments(tenant: str, vendor_id: str) -> None:
    assert with_id("users", f"entra/{enc(tenant)}/user/{enc(vendor_id)}")


@settings(max_examples=50, deadline=None)
@given(first=segments, second=segments)
def test_id_pattern_accepts_composite_keys(first: str, second: str) -> None:
    key = ":".join(enc(f"entra/t/user/{enc(part)}") for part in (first, second))
    assert with_id("groupMemberships", f"entra/t/groupMembership/{key}")


@pytest.mark.parametrize(
    "bad",
    [
        "",
        "u-1",
        "entra/t/user",
        "entra/t/user/",
        "entra//user/u",
        "entra/t/user/a/b",
        "entra/t/user/a b",
        "entra/t/user/zoë",
        "entra/t/user/a%2fb",
        "entra/t/user/100%",
        "entra/t/user/%G1",
        "entra/t:x/user/u",
        "entra/t/user/u\n",
    ],
)
def test_id_pattern_rejects(bad: str) -> None:
    assert with_id("users", "entra/t/user/u")
    assert not with_id("users", bad)


@pytest.mark.parametrize(
    "bad",
    [
        "2026-01-15T10:00:00Z",
        "2026-01-15T10:00:00.000000Z",
        "2026-01-15T10:00:00.000+00:00",
        "2026-01-15 10:00:00.000Z",
        "2026-01-15t10:00:00.000z",
        "2026-01-15T10:00:00.000Z\n",
    ],
)
def test_timestamp_pattern_rejects(bad: str) -> None:
    document = golden("snapshot-minimal.json")
    assert is_valid(document, "snapshot.json")
    document["startedAt"] = bad
    assert not is_valid(document, "snapshot.json")
