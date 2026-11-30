"""C0-S6 acceptance tests: .github/workflows/ci.yml (text/regex checks; stdlib only)."""

import re
from itertools import pairwise
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
# (Dockerfile, context), repo-root relative, as in deploy/local/docker-compose.yml
# shortcut: hard-coded, not read from compose; update with any compose build change (plan first)
IMAGES = {(f"deploy/local/{n}.Dockerfile", n) for n in ("engine", "platform")}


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


def _built(job: str) -> set[tuple[str, str]]:
    """(Dockerfile, context) of each single-line `docker build ... -f <file> ... <context>` run step.

    shortcut: the context must be the last word; multi-line `run: |` steps and build actions are not seen.
    """
    found = set()
    for r in _runs(job):
        words = r.split()
        if words[:2] != ["docker", "build"] and words[:3] != ["docker", "buildx", "build"]:
            continue
        for flag, value in pairwise(words):
            if flag in ("-f", "--file"):
                found.add((value.removeprefix("./"), words[-1].removeprefix("./").rstrip("/")))
    return found


def test_one_job_builds_both_images_without_push_or_login(text):
    """TES-64. The commands run from the repo root (no working-directory)."""
    jobs = re.split(r"^  (?=[\w-]+:\s*$)", text.split("\njobs:", 1)[1], flags=re.M)
    building = [j for j in jobs if _built(j) >= IMAGES]
    assert building, f"no single job runs `docker build` for all of {sorted(IMAGES)}"
    for job in building:
        assert "working-directory" not in job
        assert "continue-on-error" not in job, "a broken image must fail CI"
    # whole workflow: nothing may publish an image or authenticate to a registry
    code = re.sub(r"(^|\s)#.*", "", text)
    for banned in (r"--push\b", r"\bpush:\s*true", r"type=registry", r"push=true", r"packages:\s*write",
                   r"\b(docker|podman|buildx|compose)\b.*\s(push|login)\b", r"login-action", r"-login@"):
        assert not re.search(banned, code, re.I), f"image push / registry login: {banned}"


def _excluded(path: str, ignore: str) -> bool:
    """.dockerignore semantics: root-anchored globs, `**` any depth, a directory covers its files, last match wins."""
    result = False
    for line in ignore.splitlines():
        pattern = line.strip()
        if not pattern or pattern.startswith("#"):
            continue
        negated = pattern.startswith("!")
        glob = re.escape(pattern.lstrip("!").strip("/"))
        glob = glob.replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*").replace(r"\*", "[^/]*").replace(r"\?", "[^/]")
        if re.fullmatch(glob + "(?:/.*)?", path):
            result = not negated
    return result


@pytest.mark.parametrize(
    ("image", "outputs"),
    [
        (
            "engine",
            [".venv/pyvenv.cfg", "src/tesseract_engine/__pycache__/main.pyc", ".pytest_cache/x", ".ruff_cache/x"],
        ),
        ("platform", ["build/libs/app-SNAPSHOT.jar", ".gradle/x"]),
    ],
)
def test_build_context_excludes_secrets_vcs_agent_files_and_outputs(image, outputs):
    # Docker uses <Dockerfile>.dockerignore if present, else <context>/.dockerignore
    own = ROOT / "deploy" / "local" / f"{image}.Dockerfile.dockerignore"
    ignore_file = own if own.is_file() else ROOT / image / ".dockerignore"
    assert ignore_file.is_file(), f"no ignore file for the {image} image"
    ignore = ignore_file.read_text(encoding="utf-8")
    required = [".env", ".git/config", ".claude/settings.json", *outputs]
    leaked = [p for p in required if not _excluded(p, ignore)]
    assert not leaked, f"{ignore_file.name} lets into the {image} build context: {leaked}"
