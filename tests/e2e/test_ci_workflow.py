"""C0-S6 acceptance tests: .github/workflows/ci.yml (text/regex checks; stdlib only)."""

import re
from pathlib import Path

import pytest

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "ci.yml"


@pytest.fixture(scope="module")
def text() -> str:
    assert WORKFLOW.is_file(), f"missing {WORKFLOW}"
    return WORKFLOW.read_text(encoding="utf-8")


def _uses(text: str) -> list[str]:
    return re.findall(r"^\s*(?:-\s*)?uses:\s*(\S+)", text, re.M)


def _runs(text: str) -> list[str]:
    return [m.strip().strip("'\"") for m in re.findall(r"^\s*(?:-\s*)?run:\s*(.+)$", text, re.M)]


def test_workflow_file_exists():
    assert WORKFLOW.is_file()


def test_triggers_pull_request_any_base_and_push_main(text):
    on = re.search(r"^on:\s*\n((?:[ \t]+.*\n|\s*\n)+)", text, re.M)
    assert on, "no top-level `on:` block"
    block = on.group(1)
    assert re.search(r"^\s+pull_request:", block, re.M)
    assert not re.search(r"pull_request:\s*\n\s+branches:", block), "pull_request must not restrict base branches"
    push = re.search(r"^\s+push:\s*\n\s+branches:\s*(.+)", block, re.M)
    assert push and "main" in push.group(1) or re.search(r"push:[\s\S]*branches:\s*\n\s*-\s*main", block)


def test_every_action_pinned_to_full_sha(text):
    uses = _uses(text)
    assert uses, "no actions used"
    for u in uses:
        assert re.fullmatch(r"[\w.-]+/[\w.-]+(?:/[\w./-]+)?@[0-9a-f]{40}", u), f"not SHA-pinned: {u}"


def test_top_level_least_privilege_permissions(text):
    m = re.search(r"^permissions:\s*(.*)\n((?:[ \t]+.*\n)*)", text, re.M)
    assert m, "no top-level permissions block"
    body = m.group(1) + m.group(2)
    assert "write-all" not in body
    assert re.search(r"contents:\s*read", body)


def test_setup_java_temurin_25_no_foojay(text):
    assert "actions/setup-java@" in text
    assert re.search(r"distribution:\s*['\"]?temurin", text)
    assert re.search(r"java-version:\s*['\"]?25\b", text)
    assert "foojay" not in text.lower()


def test_platform_gradle_command(text):
    assert any(r == "./gradlew spotlessCheck build" for r in _runs(text))
    assert re.search(r"working-directory:\s*platform\b", text)


@pytest.mark.parametrize(
    "cmd",
    [
        "uv lock --check",
        "uv run --locked ruff format --check .",
        "uv run --locked ruff check .",
        "uv run --locked pyright",
        "uv run --locked pytest",
    ],
)
def test_engine_gate_is_own_step(text, cmd):
    assert cmd in _runs(text), f"`{cmd}` must be its own run step"
    assert re.search(r"working-directory:\s*engine\b", text)


def test_uv_installed(text):
    assert any(u.startswith("astral-sh/setup-uv@") for u in _uses(text))


def test_gitleaks_present(text):
    assert re.search(r"gitleaks", text, re.I)


def test_osv_scanner_scans_uv_lock_without_sarif_upload(text):
    assert any(u.startswith("google/osv-scanner-action/") for u in _uses(text)), "OSV-Scanner action/workflow missing"
    assert "engine/uv.lock" in text
    assert "upload-sarif" not in text, "SARIF upload needs paid Code Security on private repos"
    assert not re.search(r"security-events:\s*write", text)
    assert "dependency-review-action" not in text


def test_cache_for_gradle_and_uv(text):
    assert re.search(r"gradle", text, re.I) and re.search(
        r"(gradle-build-action|setup-gradle|cache:\s*['\"]?gradle|actions/cache@)", text
    )
    assert re.search(r"(enable-cache:\s*true|actions/cache@[\s\S]*uv)", text)


def test_no_secret_echo(text):
    for r in _runs(text):
        assert not re.search(r"echo\s+.*\$\{\{\s*secrets\.", r)
