"""C0-S6 acceptance tests: .github/workflows/ci.yml (text/regex checks; stdlib only)."""

import json
import re
import subprocess
import sys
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


# --- UI-2b (TES-26): web job, OSV lockfile, visual image, production dependency budget ---

WEB_GATES = [  # plan UI-frontend section 5
    "pnpm install --frozen-lockfile",
    "pnpm format:check",
    "pnpm lint",
    "pnpm typecheck",
    "pnpm build",
    "pnpm test:stories",
    "pnpm test:e2e",
]
LOCKFILE = ROOT / "web" / "pnpm-lock.yaml"
BUDGET = ROOT / "scripts" / "web_dep_budget.py"
BUDGET_RUN = "python3 scripts/web_dep_budget.py web/pnpm-lock.yaml"  # from the repo root
# ADR-0005 rule 9: UI-2a's 3, grown in UI-3a to 16 (includes type-only @types/react and csstype)
BASELINE = 16
PINNED_IMAGE = r"mcr\.microsoft\.com/playwright:v1\.65\.1(?:-[a-z0-9]+)?@sha256:[0-9a-f]{64}"


def _code(text: str) -> str:
    return re.sub(r"(^|\s)#.*", "", text)


@pytest.fixture(scope="module")
def web(text) -> str:
    """The `web` job's block, comments removed."""
    jobs = re.split(r"^  (?=[\w-]+:\s*$)", _code(text).split("\njobs:", 1)[1], flags=re.M)
    found = [j for j in jobs if re.match(r"web:\s*$", j, re.M)]
    assert len(found) == 1, "no `web` job"
    return found[0]


def _steps(job: str) -> list[str]:
    return re.split(r"^      - ", job, flags=re.M)[1:]


def _step_running(job: str, cmd: str) -> str:
    found = [s for s in _steps(job) if _runs(s) == [cmd]]
    assert len(found) == 1, f"`{cmd}` must be the whole command of exactly one step, found {len(found)}"
    return found[0]


def _step_dir(job: str, step: str) -> str:
    """The step's working-directory, else the job's `defaults.run` one, else the repo root."""
    default = re.search(r"^    defaults:\s*\n\s+run:\s*\n\s+working-directory:\s*(\S+)", job, re.M)
    own = re.search(r"^\s*working-directory:\s*(\S+)", step, re.M)
    found = own or default
    return (found.group(1) if found else ".").strip("'\"").removeprefix("./").rstrip("/") or "."


@pytest.mark.parametrize("cmd", WEB_GATES)
def test_web_gate_is_own_step_in_web_dir(web, cmd):
    assert _step_dir(web, _step_running(web, cmd)) == "web"


def test_web_job_timeout_is_15_minutes(web):
    assert re.search(r"^    timeout-minutes:\s*15\s*$", web, re.M)


def test_web_job_holds_no_secret(text, web):
    for banned in (r"\bsecrets\s*[.\[:]", r"toJSON\(\s*secrets", r"github\.token", r"^\s*environment:"):
        assert not re.search(banned, web, re.I | re.M), f"web job: {banned}"
    # no workflow-level env can hand the job a secret either
    assert not re.search(r"\bsecrets\s*[.\[]", _code(text).split("\njobs:", 1)[0])


def test_web_job_permissions_are_read_only(web):
    # top level is `contents: read` (tested above); the job may not widen it
    assert not re.search(r":\s*(write|write-all)\b", web)


def test_web_job_actions_pinned_to_full_sha(web):
    uses = _uses(web)
    assert uses, "web job uses no action (not even checkout)"
    for u in uses:
        assert re.fullmatch(r"[\w.-]+/[\w.-]+(?:/[\w./-]+)?@[0-9a-f]{40}", u), f"not SHA-pinned: {u}"


def test_web_gates_cannot_be_skipped_or_ignored(text, web):
    assert "continue-on-error" not in web
    assert not re.search(r"^    if:", web, re.M), "the web job must not be conditional"
    for step in _steps(web):
        if any(r.startswith("pnpm ") or "test:visual" in r or "web_dep_budget" in r for r in _runs(step)):
            assert not re.search(r"^\s*if:", step, re.M), f"conditional gate step: {step}"
    assert not re.search(r"\|\|\s*(true|:)", web)
    assert not re.search(r"^\s+paths(-ignore)?:", _code(text), re.M), "no path filter (plan UI-2b)"


def test_visual_tests_run_in_digest_pinned_playwright_image(web):
    refs = re.findall(r"mcr\.microsoft\.com/playwright[^\s'\"]*", web)
    assert refs, "no Playwright image in the web job"
    for ref in refs:
        assert re.fullmatch(PINNED_IMAGE, ref), f"image not pinned as v1.65.1 tag + @sha256 digest: {ref}"
    steps = [s for s in _steps(web) if "test:visual" in s]
    assert len(steps) == 1, "`pnpm test:visual` needs exactly one step of its own"
    assert not any(g in steps[0] for g in WEB_GATES), "visual step must not also run another gate"
    assert "update-snapshots" not in web and not re.search(r"test:visual.*\s-u\b", web), "CI must not rewrite baselines"
    job_container = re.search(rf"^    container:\s*(?:\n\s+image:\s*)?['\"]?{PINNED_IMAGE}", web, re.M)
    in_docker_run = re.search(rf"docker run[\s\S]*{PINNED_IMAGE}[\s\S]*test:visual", steps[0])
    assert job_container or in_docker_run, "test:visual does not run inside the pinned image"


def test_visual_script_uses_the_qa_visual_config():
    scripts = json.loads((ROOT / "web" / "package.json").read_text(encoding="utf-8"))["scripts"]
    assert scripts.get("test:visual") == "playwright test -c tests/playwright.visual.config.ts"


def test_adr_0004_lists_web_job_actions_and_image(web):
    adr = (ROOT / "docs" / "adr" / "0004-baseline-versions.md").read_text(encoding="utf-8")
    digests = re.findall(r"playwright[^\s'\"]*@(sha256:[0-9a-f]{64})", web)
    assert digests, "no image digest in the web job"
    pins = digests + [u.split("@")[1] for u in _uses(web)]
    assert not [p for p in pins if p not in adr], "ADR-0004 does not list every web job action SHA and image digest"


def test_osv_scans_web_lockfile_and_still_engine(text):
    steps = [s for s in _steps(_code(text)) if "google/osv-scanner-action/" in s]
    assert len(steps) == 1
    args = re.findall(r"^\s*(--lockfile=\S+)\s*$", steps[0], re.M)
    assert {"--lockfile=engine/uv.lock", "--lockfile=web/pnpm-lock.yaml"} <= set(args), args


def test_budget_check_is_own_step_in_web_job(web):
    assert _step_dir(web, _step_running(web, BUDGET_RUN)) == "."


def _budget(lockfile: Path) -> subprocess.CompletedProcess[str]:
    assert BUDGET.is_file(), f"missing {BUDGET}"
    return subprocess.run(
        [sys.executable, str(BUDGET), str(lockfile)], capture_output=True, text=True, timeout=60, check=False
    )


def _sub_once(s: str, old: str, new: str) -> str:
    assert s.count(old) == 1, f"fixture anchor not unique in web/pnpm-lock.yaml: {old!r}"
    return s.replace(old, new)


def _importer_dep(s: str, section: str, name: str, version: str) -> str:
    entry = f"      {name}:\n        specifier: {version}\n        version: {version}\n"
    # "    dependencies:" repeats under snapshots, so anchor it on the "." importer
    anchor = "  .:\n    dependencies:\n" if section == "dependencies" else f"    {section}:\n"
    return _sub_once(s, anchor, anchor + entry)


def _new_snapshot(s: str, key: str) -> str:
    s = _sub_once(s, "\npackages:\n\n", f"\npackages:\n\n  {key}:\n    resolution: {{integrity: sha512-synthetic}}\n\n")
    return _sub_once(s, "\nsnapshots:\n\n", f"\nsnapshots:\n\n  {key}: {{}}\n\n")


def _transitive(s: str, section: str, name: str) -> str:
    """Give the leaf production package `scheduler` one child, version 1.0.0."""
    new = f"  scheduler@0.28.0:\n    {section}:\n      {name}: 1.0.0\n"
    return _sub_once(s, "  scheduler@0.28.0: {}\n", new)


EXTRA_PRODUCTION_PACKAGE = {
    "new direct dependency": lambda s: _new_snapshot(
        _importer_dep(s, "dependencies", "synthetic-extra", "1.0.0"), "synthetic-extra@1.0.0"
    ),
    "new transitive dependency": lambda s: _new_snapshot(
        _transitive(s, "dependencies", "synthetic-extra"), "synthetic-extra@1.0.0"
    ),
    "new transitive optional dependency": lambda s: _new_snapshot(
        _transitive(s, "optionalDependencies", "synthetic-extra"), "synthetic-extra@1.0.0"
    ),
    "new scoped transitive dependency": lambda s: _new_snapshot(
        _transitive(s, "dependencies", "'@synthetic/extra'"), "'@synthetic/extra@1.0.0'"
    ),
    # already in the lockfile for development: moving it to production must count
    "dev package becomes production": lambda s: _importer_dep(s, "dependencies", "prettier", "3.10.1"),
    "second version of a production package": lambda s: _new_snapshot(
        _importer_dep(s, "dependencies", "scheduler-old", "scheduler@0.27.0"), "scheduler@0.27.0"
    ),
}


def test_budget_passes_on_the_baseline_lockfile():
    r = _budget(LOCKFILE)
    assert r.returncode == 0, r.stdout + r.stderr
    assert re.search(rf"\b{BASELINE}\b", r.stdout), f"must print the count ({BASELINE}): {r.stdout!r}"


@pytest.mark.parametrize("case", EXTRA_PRODUCTION_PACKAGE)
def test_budget_control_one_extra_production_package_fails(tmp_path, case):
    lock = tmp_path / "pnpm-lock.yaml"
    lock.write_text(EXTRA_PRODUCTION_PACKAGE[case](LOCKFILE.read_text(encoding="utf-8")), encoding="utf-8")
    r = _budget(lock)
    out = r.stdout + r.stderr
    # exit 1 + both numbers: a crash or a parse error must not count as the control failing
    assert r.returncode == 1 and "Traceback" not in out, out
    assert re.search(rf"\b{BASELINE + 1}\b", out) and re.search(rf"\b{BASELINE}\b", out), out


def test_budget_ignores_a_new_dev_dependency(tmp_path):
    s = LOCKFILE.read_text(encoding="utf-8")
    s = _new_snapshot(_importer_dep(s, "devDependencies", "synthetic-extra", "1.0.0"), "synthetic-extra@1.0.0")
    lock = tmp_path / "pnpm-lock.yaml"
    lock.write_text(s, encoding="utf-8")
    r = _budget(lock)
    assert r.returncode == 0, r.stdout + r.stderr


@pytest.mark.parametrize("content", [None, "", "not a lockfile\n", "lockfileVersion: '9.0'\n"])
def test_budget_fails_closed_on_unreadable_lockfile(tmp_path, content):
    lock = tmp_path / "pnpm-lock.yaml"
    if content is not None:
        lock.write_text(content, encoding="utf-8")
    assert _budget(lock).returncode != 0, "a lockfile it cannot read must not pass the budget"


@pytest.mark.parametrize("case", EXTRA_PRODUCTION_PACKAGE)
def test_budget_fixtures_apply_to_the_real_lockfile(case):
    """Guards the controls above: each mutation must still find its anchor."""
    s = LOCKFILE.read_text(encoding="utf-8")
    assert EXTRA_PRODUCTION_PACKAGE[case](s) != s
