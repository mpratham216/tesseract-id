"""Contract tests for the generated Pydantic models (C1-S3; plan sections 8-9; ADR-0006).

The names the engine must provide:

- `tesseract_engine.ir.ROOTS`: {root ref as in `invalid/index.json`: generated model class}.
- `tesseract_engine.ir.base`: `IrModel` (null-rejecting base of every generated model),
  `strict_loads(text: str)` and `ParseRejection(ValueError)`, whose message holds the reason.
- `tesseract_engine.ir.codegen`: `OUTPUT_DIR: Path` (the committed package) and
  `COMMAND: tuple[str, ...]`, the one documented regenerate command. It runs from `engine/`;
  the literal argument `{out}` stands for the output directory; a first argument `python`
  means this interpreter.

Canonical dump: `model_dump(mode="json", by_alias=True, exclude_unset=True)`.
The modules are loaded by name, so each test fails (not collection) while they are missing.
"""

import copy
import importlib
import json
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any, cast

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from pydantic import BaseModel, RootModel, ValidationError

from test_ir_schemas import (
    GOLDENS,
    OPTIONAL,
    ROOT,
    SCHEMAS,
    SNAPSHOTS,
    STATE_ARRAYS,
    cases,
    enc,
    golden,
    is_valid,
    repair,
    schema,
    segments,
    subschemas,
    walk,
)

ENGINE = Path(__file__).parents[1]
GENERATED = ENGINE / "src" / "tesseract_engine" / "ir" / "generated"  # plan section 7


def module(name: str) -> Any:
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as error:
        pytest.fail(f"C1-S6 not implemented: cannot import {name} ({error})")


def base() -> Any:
    return module("tesseract_engine.ir.base")


def model_for(root: str) -> type[BaseModel]:
    return module("tesseract_engine.ir").ROOTS[root]


def dump(model: BaseModel) -> Any:
    return model.model_dump(mode="json", by_alias=True, exclude_unset=True)


def accepts(root: str, document: Any) -> bool:
    model = model_for(root)
    try:
        model.model_validate(document)
    except ValidationError:
        return False
    return True


def typed(value: Any) -> str:
    """Type-strict tree equality (section 9: 1, 1.0 and true differ); key order is free."""
    return json.dumps(value, sort_keys=True)


def assert_round_trips(root: str, document: Any) -> None:
    model = model_for(root)
    parsed = model.model_validate(copy.deepcopy(document))
    assert typed(dump(parsed)) == typed(document)
    text = parsed.model_dump_json(by_alias=True, exclude_unset=True)
    assert typed(base().strict_loads(text)) == typed(document)


# --- Codegen: one command, committed output, byte-identical --------------------------------


def files(directory: Path) -> dict[str, bytes]:
    return {
        path.relative_to(directory).as_posix(): path.read_bytes()
        for path in directory.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }


def regenerate(out: Path) -> dict[str, bytes]:
    command: tuple[str, ...] = module("tesseract_engine.ir.codegen").COMMAND
    assert "{out}" in command, "COMMAND needs a literal '{out}' argument"
    argv = [str(out) if a == "{out}" else a for a in command]
    if argv[0] == "python":
        argv[0] = sys.executable
    done = subprocess.run(argv, cwd=ENGINE, capture_output=True, text=True, timeout=300)  # noqa: S603
    assert done.returncode == 0, f"codegen failed: {done.stdout}\n{done.stderr}"
    return files(out)


def test_output_dir_is_the_planned_package() -> None:
    assert Path(module("tesseract_engine.ir.codegen").OUTPUT_DIR).resolve() == GENERATED.resolve()


def test_committed_models_are_fresh_and_regeneration_is_deterministic(tmp_path: Path) -> None:
    first = regenerate(tmp_path / "one" / "generated")
    second = regenerate(tmp_path / "two" / "generated")
    committed = files(GENERATED)
    assert "__init__.py" in committed, "no committed generated package"
    assert sorted(first) == sorted(committed)
    assert [name for name in first if first[name] != committed[name]] == [], "stale models"
    assert first == second
    # .gitattributes checks out LF everywhere, so CRLF output would differ across systems.
    assert [name for name, data in first.items() if b"\r" in data] == []


def test_generator_is_an_exactly_pinned_dev_dependency() -> None:
    """ADR-0006 rule 2."""
    project = tomllib.loads((ENGINE / "pyproject.toml").read_text("utf-8"))
    dev: list[str] = project["dependency-groups"]["dev"]
    pins = [d.replace(" ", "") for d in dev if d.startswith("datamodel-code-generator")]
    assert len(pins) == 1 and pins[0].endswith("==0.101.0"), pins
    runtime: list[str] = project["project"]["dependencies"]
    assert not [d for d in runtime if d.startswith(("datamodel-code-generator", "jsonschema"))]


def test_importing_the_models_needs_no_dev_dependency() -> None:
    """ADR-0006 rule 8: images carry only the committed code."""
    module("tesseract_engine.ir")
    code = (
        "import sys, tesseract_engine.ir; "
        "print(sorted({'datamodel_code_generator', 'jsonschema'} & set(sys.modules)))"
    )
    done = subprocess.run(  # noqa: S603
        [sys.executable, "-c", code], cwd=ENGINE, capture_output=True, text=True, timeout=60
    )
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "[]"


def test_generated_package_is_pyright_strict_clean() -> None:
    sources = sorted(GENERATED.rglob("*.py"))
    assert sources, "no committed generated package"
    config = tomllib.loads((ENGINE / "pyproject.toml").read_text("utf-8"))["tool"]["pyright"]
    assert config["typeCheckingMode"] == "strict"
    assert not {"exclude", "ignore"} & set(config), "pyright must not skip any path"
    suppressed = [
        path.name
        for path in sources
        for marker in ("pyright:", "type: ignore")
        if marker in path.read_text("utf-8")
    ]
    assert suppressed == []
    done = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "pyright", "--outputjson", str(GENERATED)],
        cwd=ENGINE,
        capture_output=True,
        text=True,
        timeout=300,
    )
    report = json.loads(done.stdout)
    assert done.returncode == 0, report["generalDiagnostics"]
    assert report["summary"]["filesAnalyzed"] >= len(sources)


def test_roots_are_generated_models_for_every_root_document() -> None:
    roots: dict[str, type[BaseModel]] = module("tesseract_engine.ir").ROOTS
    assert set(roots) == set(GOLDENS.values())
    for model in roots.values():
        assert model.__module__.startswith("tesseract_engine.ir.generated")


def test_every_generated_object_model_uses_the_null_rejecting_base() -> None:
    ir_model = base().IrModel
    found = 0
    for path in sorted(GENERATED.rglob("*.py")):
        parts = path.relative_to(ENGINE / "src").with_suffix("").parts
        loaded = module(".".join(p for p in parts if p != "__init__"))
        for value in cast(dict[str, Any], vars(loaded)).values():
            if (
                isinstance(value, type)
                and issubclass(value, BaseModel)
                and value.__module__ == loaded.__name__
                and not issubclass(value, RootModel)
            ):
                assert issubclass(value, ir_model), value
                found += 1
    assert found > 0


# --- Round trip ----------------------------------------------------------------------------


@pytest.mark.parametrize("name", GOLDENS)
def test_golden_round_trips_through_the_models(name: str) -> None:
    text = (ROOT / "golden" / name).read_text("utf-8")
    assert_round_trips(GOLDENS[name], base().strict_loads(text))


@settings(max_examples=60, deadline=None)
@given(data=st.data(), tenant=segments, vendor_id=segments)
def test_any_selection_of_golden_entities_round_trips(
    data: st.DataObject, tenant: str, vendor_id: str
) -> None:
    sources = [golden(name) for name in SNAPSHOTS]
    document = golden("snapshot-minimal.json")
    for array in STATE_ARRAYS.values():
        pool = [entity for source in sources for entity in source[array]]
        picked = data.draw(
            st.lists(st.sampled_from(pool), max_size=3, unique_by=lambda e: e["id"]), label=array
        )
        document[array] = copy.deepcopy(sorted(picked, key=lambda e: e["id"]))
    if document["users"]:
        document["users"][0]["id"] = f"entra/{enc(tenant)}/user/{enc(vendor_id)}"
    # Drop optional properties at random: an omitted one must stay omitted.
    for _, node in list(walk(document)):
        if isinstance(node, dict):
            obj = cast(dict[str, Any], node)
            for key in sorted(OPTIONAL & set(obj)):
                if data.draw(st.booleans(), label=f"drop {key}"):
                    del obj[key]
    assert is_valid(document, "snapshot.json")
    assert_round_trips("snapshot.json", document)


# --- Negatives and mutations ---------------------------------------------------------------


@pytest.mark.parametrize("case", cases("parser"))
def test_strict_loader_rejects_parser_negative_before_pydantic(case: dict[str, Any]) -> None:
    text = (ROOT / "invalid" / case["file"]).read_text("utf-8")
    rejection: type[Exception] = base().ParseRejection
    assert issubclass(rejection, ValueError) and not issubclass(rejection, ValidationError)
    with pytest.raises(rejection, match=case["reason"]):
        base().strict_loads(text)


@pytest.mark.parametrize(
    "text", ["", "{", '{"a":1,}', "{'a':1}", "﻿{}", '{"a":{"b":1,"b":1}}', "[1.5]", "[-0.0]"]
)
def test_strict_loader_rejects_other_bad_text(text: str) -> None:
    loads = base().strict_loads
    with pytest.raises(ValueError):
        loads(text)


json_values = st.recursive(
    st.booleans() | st.integers(min_value=-(2**53), max_value=2**53) | st.text(max_size=10),
    lambda inner: (
        st.lists(inner, max_size=4) | st.dictionaries(st.text(max_size=6), inner, max_size=4)
    ),
    max_leaves=12,
)


@settings(max_examples=100, deadline=None)
@given(value=json_values)
def test_strict_loader_keeps_every_canonical_value(value: Any) -> None:
    assert typed(base().strict_loads(json.dumps(value))) == typed(value)


@settings(max_examples=50, deadline=None)
@given(magnitude=st.integers(min_value=2**53 + 1), sign=st.sampled_from([1, -1]))
def test_strict_loader_rejects_integers_out_of_range(magnitude: int, sign: int) -> None:
    loads, rejection = base().strict_loads, base().ParseRejection
    with pytest.raises(rejection, match="integerRange"):
        loads(f'{{"a":[{sign * magnitude}]}}')


@pytest.mark.parametrize("case", cases("schema"))
def test_models_reject_schema_negative(case: dict[str, Any]) -> None:
    text = (ROOT / "invalid" / case["file"]).read_text("utf-8")
    document = base().strict_loads(text)
    assert not accepts(case["root"], document)
    # With the one named defect repaired the model accepts it: rejected for that reason.
    repair(document, case["fix"])
    assert accepts(case["root"], document)


@pytest.mark.parametrize("name", GOLDENS)
def test_models_reject_every_golden_mutant(name: str) -> None:
    """Section 9 item 3: remove a required property, add an unknown one, set one to null."""
    root = GOLDENS[name]
    document = golden(name)
    assert accepts(root, document)
    survivors: list[str] = []

    def check(label: str) -> None:
        if accepts(root, document):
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


def confusions(value: Any) -> list[Any]:
    """Values of a wrong JSON type that a lax validator would coerce."""
    if isinstance(value, bool):
        return ["true", "false", "yes", int(value)]
    if isinstance(value, str):
        return [1, True, [value]]
    if isinstance(value, list):
        return [{}, "x"]
    return [[], "x"]


@pytest.mark.parametrize("name", GOLDENS)
def test_models_never_coerce_a_wrong_json_type(name: str) -> None:
    """Both planes reject exactly the same input (ADR-0006): the schema rejects all of these."""
    root = GOLDENS[name]
    document = golden(name)
    assert accepts(root, document)
    survivors: list[str] = []
    for pointer, original in list(walk(document))[1:]:
        for wrong in confusions(original):
            repair(document, {"pointer": pointer, "value": wrong})
            if accepts(root, document):
                survivors.append(f"{pointer} = {wrong!r}")
        repair(document, {"pointer": pointer, "value": original})
    assert survivors == []


hostile = st.one_of(
    st.none(),
    st.booleans(),
    st.integers(min_value=-2, max_value=2),
    st.sampled_from(
        ["", "x", "0.1", "0.2", "exact", "opaque", "hidden", "PASS", "true", "A" * 4096]
    ),
    st.text(st.characters(exclude_categories=["Cs"]), max_size=70),
    st.just(cast(Any, [])),
    st.just(cast(Any, {})),
)


@settings(max_examples=400, deadline=None)
@given(data=st.data(), name=st.sampled_from(sorted(GOLDENS)))
def test_models_and_schema_agree_on_any_mutation(data: st.DataObject, name: str) -> None:
    """The schema is the oracle: replace, delete, suffix or transplant any one value."""
    root = GOLDENS[name]
    document = golden(name)
    nodes = list(walk(document))[1:]
    pointer, original = data.draw(st.sampled_from(nodes), label="target")
    how = data.draw(st.sampled_from(["replace", "delete", "suffix", "transplant"]), label="how")
    fix: dict[str, Any] = {"pointer": pointer}
    if how == "replace":
        fix["value"] = data.draw(hostile, label="value")
    elif how == "suffix" and isinstance(original, str):
        fix["value"] = original + data.draw(
            st.sampled_from(["\n", " ", "x", "0", "é", chr(0x660), "/", "%2f", "a" * 3000]),
            label="suffix",
        )
    elif how == "transplant":
        fix["value"] = copy.deepcopy(data.draw(st.sampled_from(nodes), label="from")[1])
    repair(document, fix)
    valid = is_valid(document, root)
    assert accepts(root, document) == valid
    if valid:
        assert_round_trips(root, document)


# --- No input values in error text ---------------------------------------------------------


def test_no_root_error_text_holds_an_input_value() -> None:
    """Validation errors reach logs; a rejected document may hold PII."""
    planted = "planted-pii@example.test"  # short, so Pydantic would not truncate it
    roots: dict[str, type[BaseModel]] = module("tesseract_engine.ir").ROOTS
    leaks: list[str] = []
    for root, model in roots.items():
        document = golden(next(name for name, ref in GOLDENS.items() if ref == root))
        extra = {**document, "unexpected": planted}
        for label, bad in (("unknown property", extra), ("not an object", planted)):
            calls: list[tuple[str, Any]] = [
                ("model_validate", bad),
                ("model_validate_json", json.dumps(bad)),
            ]
            for method, argument in calls:
                with pytest.raises(ValidationError) as raised:
                    getattr(model, method)(argument)
                if planted in str(raised.value):
                    leaks.append(f"{root}: {label} ({method})")
    assert leaks == []


# --- Null on optional fields ---------------------------------------------------------------


def test_the_schemas_have_exactly_these_optional_properties() -> None:
    """Guards the two tests below: a new optional property needs a null case."""
    optional = {
        key
        for name in SCHEMAS
        for _, node in subschemas(schema(name))
        for key in node.get("properties", {})
        if key not in node.get("required", [])
    }
    assert optional == OPTIONAL


@pytest.mark.parametrize(
    ("array", "pointer", "container"),
    [
        (
            "coverage",
            "/coverage/0/memberKinds",
            {"tenant": "entra/t", "entityType": "groupMembership", "kind": "complete"},
        ),
        ("domains", "/domains/0/authentication/federation", {"kind": "federated"}),
    ],
    ids=["memberKinds", "federation"],
)
def test_optional_property_may_be_omitted_but_never_null(
    array: str, pointer: str, container: dict[str, Any]
) -> None:
    document = golden("snapshot-full.json")
    if array == "coverage":
        document["coverage"] = [dict(container)]
    else:
        document["domains"] = document["domains"][:1]
        document["domains"][0]["authentication"] = dict(container)
    assert is_valid(document, "snapshot.json")
    assert accepts("snapshot.json", document)
    assert_round_trips("snapshot.json", document)
    repair(document, {"pointer": pointer, "value": None})
    assert not accepts("snapshot.json", document)
    model = model_for("snapshot.json")
    text = json.dumps(document)
    with pytest.raises(ValidationError):
        model.model_validate_json(text)


def test_base_model_rejects_explicit_null_but_allows_omission() -> None:
    """The base itself, independent of what the generator emits."""
    ir_model: type[BaseModel] = base().IrModel

    class Probe(ir_model):
        maybe: str | None = None

    assert dump(Probe.model_validate({})) == {}
    assert dump(Probe.model_validate({"maybe": "x"})) == {"maybe": "x"}
    bad: list[Any] = [
        lambda: Probe.model_validate({"maybe": None}),
        lambda: Probe.model_validate_json('{"maybe": null}'),
        lambda: Probe(maybe=None),
    ]
    for call in bad:
        with pytest.raises(ValidationError):
            call()
