"""Contract tests for the Identity IR schemas (C1 plan sections 3-9; ADR-0007).

To cover more schemas, extend SCHEMAS and GOLDENS and add negatives to invalid/index.json.
"""

import functools
import json
import re
from collections.abc import Iterator
from itertools import pairwise
from pathlib import Path
from typing import Any, cast
from urllib.parse import quote, urljoin

import pytest
from hypothesis import assume, given, settings
from hypothesis import strategies as st
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).parents[2] / "contracts" / "ir" / "v0"
BASE = "file:///ir/v0/"
DIALECT = "https://json-schema.org/draft/2020-12/schema"

SCHEMAS = [
    "common.json",
    "directory.json",
    "policy.json",
    "auth.json",
    "domain.json",
    "device.json",
    "snapshot.json",
    "signin.json",
    "verdict.json",
    "echo.json",
]
SNAPSHOTS = [
    "snapshot-minimal.json",
    "snapshot-directory.json",
    "snapshot-full.json",
    "snapshot-approximated.json",
]
GOLDENS = {
    **{name: "snapshot.json" for name in SNAPSHOTS},
    "snapshot-ref.json": "common.json#/$defs/SnapshotRef",
    "signin-batch.json": "signin.json",
    "signin-batch-incomplete.json": "signin.json",
    "verdict-pass.json": "verdict.json",
    "verdict-fail.json": "verdict.json",
    "verdict-risk.json": "verdict.json",
    "echo-minimal.json": "echo.json",
    "echo-full.json": "echo.json",
}
OPTIONAL = {"memberKinds", "federation"}  # the only optional properties these goldens use
STATE_ARRAYS = {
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
    """The `parser` stage: no BOM, duplicate keys, floats, non-finite, huge ints, trailing text."""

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

    if text.startswith("\ufeff"):
        raise ParseRejection("byteOrderMark")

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


def rule_violations(document: Any) -> list[tuple[str, str]]:
    """The `contract` stage rules beyond order (section 9)."""
    found: list[tuple[str, str]] = []
    for i, policy in enumerate(document.get("caPolicies", [])):
        kinds = [c["kind"] for c in policy["conditions"]]
        if len(set(kinds)) != len(kinds):
            found.append(("duplicateConditionKind", f"/caPolicies/{i}/conditions"))
    if "signIns" in document:  # timestamps compare as strings (section 4)
        start, end = document["from"], document["to"]
        if not start < end:
            found.append(("windowNotIncreasing", "/to"))
        for i, sign_in in enumerate(document["signIns"]):
            if not start <= sign_in["occurredAt"] < end:
                found.append(("occurredAtOutsideWindow", f"/signIns/{i}/occurredAt"))
    return found


def contract_violations(document: Any) -> list[tuple[str, str]]:
    return order_violations(document) + rule_violations(document)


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
    assert contract_violations(document) == []
    assert all(v is not None for _, v in walk(document))


@pytest.mark.parametrize("name", SNAPSHOTS)
def test_snapshot_golden_has_one_coverage_item_per_type_and_tenant(name: str) -> None:
    document = golden(name)
    covered = sorted((c["tenant"], c["entityType"]) for c in document["coverage"])
    assert covered == sorted((t, e) for t in document["tenants"] for e in STATE_ARRAYS)


@pytest.mark.parametrize("name", SNAPSHOTS)
def test_snapshot_golden_exact_domain_id_names_a_domain_in_the_snapshot(name: str) -> None:
    """F7 (ADR-0007 rule 8)."""
    document = golden(name)
    domains = {d["id"] for d in document["domains"]}
    exact = {u["domainId"]["value"] for u in document["users"] if u["domainId"]["kind"] == "exact"}
    assert exact <= domains


def test_minimal_golden_is_empty_and_complete() -> None:
    document = golden("snapshot-minimal.json")
    assert all(document[array] == [] for array in STATE_ARRAYS.values())
    assert {c["kind"] for c in document["coverage"]} == {"complete"}


def reached(files: list[str]) -> set[tuple[str, str]]:
    """Every (schema, pointer) that validating these goldens passes through."""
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

    for file in files:
        ref = GOLDENS[file]
        visit(*resolve(ref, ref), golden(file))
    return seen


def declared() -> Iterator[tuple[str, str, dict[str, Any]]]:
    """Every $def and union arm."""
    for name in SCHEMAS:
        for pointer, node in subschemas(schema(name)):
            if pointer.split("/")[-2:-1] in (["$defs"], ["oneOf"]):
                yield name, pointer, node


def test_every_def_and_union_arm_appears_in_a_golden() -> None:
    expected = {(name, pointer) for name, pointer, _ in declared()}
    assert expected - reached(list(GOLDENS)) == set()


def tag(name: str, node: dict[str, Any]) -> Any:
    while "$ref" in node:
        name, _, node = resolve(node["$ref"], name)
    properties: dict[str, dict[str, Any]] = node.get("properties", {})
    return properties.get("kind", dict[str, Any]()).get("const")


def test_every_opaque_and_approximated_arm_is_in_an_approximated_golden() -> None:
    """Section 9: each Fact approximated and opaque in each union."""
    expected = {
        (name, pointer)
        for name, pointer, node in declared()
        if "/oneOf/" in pointer and tag(name, node) in ("opaque", "approximated")
    }
    assert expected - reached(["snapshot-approximated.json", "signin-batch.json"]) == set()


def nodes_of_kind(document: Any, kind: str) -> list[dict[str, Any]]:
    objects = [cast(dict[str, Any], n) for _, n in walk(document) if isinstance(n, dict)]
    return [n for n in objects if n.get("kind") == kind]


def test_full_golden_has_every_entity_and_nothing_inexact() -> None:
    document = golden("snapshot-full.json")
    assert [a for a in STATE_ARRAYS.values() if not document[a]] == []
    assert nodes_of_kind(document, "approximated") == []
    assert nodes_of_kind(document, "opaque") == []
    # F7 is not vacuous: exact domainIds exist (the F7 test above checks that they resolve)
    assert [u for u in document["users"] if u["domainId"]["kind"] == "exact"]


def test_approximated_golden_has_every_approximation_layer() -> None:
    """Section 5: field, opaque construct, entity, collection; plus a dangling reference."""
    document = golden("snapshot-approximated.json")
    assert [a for a in STATE_ARRAYS.values() if not document[a]] == []
    inexact = nodes_of_kind(document, "approximated")
    assert inexact and not any("value" in node for node in inexact)
    assert nodes_of_kind(document, "opaque")
    assert "incomplete" in {c["kind"] for c in document["coverage"]}
    entities = [e for a in STATE_ARRAYS.values() for e in document[a]]
    assert "approximated" in {e["fidelity"]["kind"] for e in entities}
    ids = {e["id"] for e in entities}
    assert any(node["ref"] not in ids for node in nodes_of_kind(document, "id"))


@pytest.mark.parametrize("name", GOLDENS)
def test_golden_holds_no_upn_or_email(name: str) -> None:
    """D4."""
    email = re.compile(r"[^/\s@]+@[^/\s@]+\.[A-Za-z]+")
    strings = [v for _, v in walk(golden(name)) if isinstance(v, str)]
    assert [s for s in strings if email.search(s)] == []


# Closed vocabularies, from plan section 3 and the evidence file.
METHODS: set[str] = {
    "password",
    "voice",
    "hardwareOath",
    "softwareOath",
    "sms",
    "fido2",
    "windowsHelloForBusiness",
    "microsoftAuthenticatorPush",
    "deviceBasedPush",
    "temporaryAccessPassOneTime",
    "temporaryAccessPassMultiUse",
    "email",
    "x509CertificateSingleFactor",
    "x509CertificateMultiFactor",
    "federatedSingleFactor",
    "federatedMultiFactor",
}
RISK_LEVELS: set[str] = {"low", "medium", "high", "none"}  # F8: hidden is never a level
POLICY_RESULTS: set[str] = {
    "success",
    "failure",
    "notApplied",
    "notEnabled",
    "unknown",
    "reportOnlySuccess",
    "reportOnlyFailure",
    "reportOnlyNotApplied",
    "reportOnlyInterrupted",
}
CLIENT_APPS: set[str] = {
    "browser",
    "mobileAppsAndDesktopClients",
    "exchangeActiveSync",
    "easSupported",
    "other",
}
PLATFORMS: set[str] = {"android", "iOS", "windows", "windowsPhone", "macOS", "linux"}
MFA: set[str] = {
    "acceptIfMfaDoneByFederatedIdp",
    "enforceMfaByFederatedIdp",
    "rejectMfaByFederatedIdp",
}


def named_in(kind: str) -> str:
    """Pointer to a `named` member's value in a snapshot-full condition of this kind."""
    pattern = r"/caPolicies/\d+/conditions/\d+/(include|exclude)/\d+"
    document = golden("snapshot-full.json")
    for pointer, node in walk(document):
        if re.fullmatch(pattern, pointer) and node["kind"] == "named":
            policy, condition = (int(pointer.split("/")[i]) for i in (2, 4))
            if document["caPolicies"][policy]["conditions"][condition]["kind"] == kind:
                return f"{pointer}/value"
    raise LookupError(kind)


# field -> (golden, pointer or condition kind, allowed values)
VOCABULARIES: dict[str, tuple[str, str, set[str]]] = {
    "userType": ("snapshot-full.json", "/users/0/userType/value", {"member", "guest"}),
    "policyState": (
        "snapshot-full.json",
        "/caPolicies/0/state/value",
        {"on", "off", "reportOnly"},
    ),
    "userNamed": ("snapshot-full.json", "users", {"guestsOrExternalUsers"}),
    "applicationNamed": (
        "snapshot-full.json",
        "applications",
        {"office365", "microsoftAdminPortals"},
    ),
    "locationNamed": ("snapshot-full.json", "locations", {"allTrusted"}),
    "platform": ("snapshot-full.json", "platforms", PLATFORMS),
    "clientApp": ("snapshot-full.json", "clientApps", CLIENT_APPS),
    "signInRiskLevel": ("snapshot-full.json", "signInRiskLevels", RISK_LEVELS),
    "userRiskLevel": ("snapshot-full.json", "userRiskLevels", RISK_LEVELS),
    "policyMethod": ("snapshot-full.json", "/authMethodPolicies/0/method/value", METHODS),
    "mfaBehavior": (
        "snapshot-full.json",
        "/domains/1/authentication/federation/mfaBehavior/value",
        MFA,
    ),
    "trustType": (
        "snapshot-full.json",
        "/devices/0/trustType/value",
        {"workplace", "azureAd", "serverAd"},
    ),
    "contextSignInRisk": (
        "signin-batch.json",
        "/signIns/0/context/signInRisk/value",
        RISK_LEVELS,
    ),
    "signInResult": (
        "signin-batch.json",
        "/signIns/0/observed/result/value",
        {"success", "failure", "notApplied"},
    ),
    "policyResult": (
        "signin-batch.json",
        "/signIns/0/observed/policyResults/value/0/result/value",
        POLICY_RESULTS,
    ),
}


def vocabulary_case(field: str) -> tuple[Any, str, str, set[str]]:
    name, where, allowed = VOCABULARIES[field]
    pointer = where if where.startswith("/") else named_in(where)
    return golden(name), GOLDENS[name], pointer, allowed


@pytest.mark.parametrize("field", VOCABULARIES)
def test_closed_vocabulary_accepts_every_spec_value(field: str) -> None:
    document, root, pointer, allowed = vocabulary_case(field)
    for value in sorted(allowed):
        repair(document, {"pointer": pointer, "value": value})
        assert is_valid(document, root), value


@settings(max_examples=60, deadline=None)
@given(
    field=st.sampled_from(sorted(VOCABULARIES)),
    value=st.one_of(
        st.sampled_from(["unknownFutureValue", "hidden", "qrCodePin", "enabled", "All", ""]),
        st.text(max_size=20),
    ),
)
def test_closed_vocabulary_rejects_anything_else(field: str, value: str) -> None:
    """No open enums (section 5, layer 2)."""
    document, root, pointer, allowed = vocabulary_case(field)
    assume(value not in allowed)
    assert is_valid(document, root)
    repair(document, {"pointer": pointer, "value": value})
    assert not is_valid(document, root)


@pytest.mark.parametrize("name", ["verdict-pass.json", "verdict-fail.json"])
@pytest.mark.parametrize("count", [0, 1, 2])
def test_pass_and_fail_can_never_carry_approximations(name: str, count: int) -> None:
    """Section 5, layer 5: not even an empty list."""
    document = golden(name)
    assert is_valid(document, "verdict.json")
    document["approximations"] = golden("verdict-risk.json")["approximations"][:count]
    assert not is_valid(document, "verdict.json")


def test_risk_may_have_no_approximations() -> None:
    """An unintended replay loss is also RISK."""
    document = golden("verdict-risk.json")
    document["approximations"] = []
    assert is_valid(document, "verdict.json")


@pytest.mark.parametrize("case", cases("parser"))
def test_parser_negative(case: dict[str, Any]) -> None:
    text = (ROOT / "invalid" / case["file"]).read_text("utf-8")
    with pytest.raises(ParseRejection, match=case["reason"]):
        strict_loads(text)
    if case["reason"] != "floatToken":  # a lenient reader must find nothing else wrong
        document = json.JSONDecoder().raw_decode(text.removeprefix("\ufeff"))[0]
        if "fix" in case:
            repair(document, case["fix"])
        assert is_valid(document, case["root"])


def repair(document: Any, fix: dict[str, Any]) -> None:
    """Set the value at the fix pointer, or delete it when the fix has no value."""
    *parents, last = fix["pointer"].split("/")[1:]
    target: Any = document
    for part in parents:
        target = target[int(part) if isinstance(target, list) else part]
    key: Any = int(last) if isinstance(target, list) else last
    if "value" in fix:
        target[key] = fix["value"]
    else:
        del target[key]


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
    assert contract_violations(document) == [(case["reason"], case["pointer"])]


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


def test_echo_counts_has_exactly_one_property_per_entity_type() -> None:
    """VS-A1 test 5: EntityCounts and the EntityType enum cannot drift apart."""
    counts = schema("echo.json")["$defs"]["EntityCounts"]
    entity_types = schema("common.json")["$defs"]["EntityType"]["enum"]
    assert sorted(counts["properties"]) == sorted(entity_types)
    assert sorted(counts["required"]) == sorted(entity_types)
