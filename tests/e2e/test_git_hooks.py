"""C0-S7 acceptance tests: local git pre-commit hook (format, lint, unit tests, gitleaks).

Interface the Platform engineer must meet (chosen by QA, from the C0-S7 plan row):
  * `scripts/install-hooks.ps1` (Windows PowerShell) and `scripts/install-hooks.sh`
    (Linux/macOS/WSL), run with the repo root as cwd, no arguments, idempotent, exit 0.
  * After install, `git rev-parse --git-path hooks/pre-commit` (honours core.hooksPath)
    names an existing file: the pre-commit hook. A non-zero exit blocks the commit.
  * The hook checks only what is staged: ruff format --check, ruff check, the engine's fast
    pytest run, and gitleaks (the digest-pinned image from ci.yml, ADR-0004).
  * The hook must never print a detected secret (gitleaks `--redact`).

Everything runs in a throw-away clone; this repo's hooks and git config are never touched.
Standard library + pytest only. Needs Docker (gitleaks image) and uv (engine checks).
"""

import os
import re
import secrets
import shutil
import string
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
WINDOWS = sys.platform == "win32"


def _docker_ok() -> bool:
    if shutil.which("docker") is None:
        return False
    return subprocess.run(["docker", "info"], capture_output=True, check=False).returncode == 0


# Skipped (never silently): the hook runs gitleaks through Docker on every commit.
pytestmark = pytest.mark.skipif(
    not _docker_ok(), reason="Docker is absent or its daemon is not running: gitleaks image needed"
)


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=False, timeout=900
    )


@pytest.fixture(scope="module")
def clone(tmp_path_factory: pytest.TempPathFactory) -> Path:
    dest = tmp_path_factory.mktemp("hooks") / "repo"
    done = subprocess.run(
        ["git", "clone", "--quiet", "--no-hardlinks", str(REPO), str(dest)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    # Local config of the throw-away clone only.
    for key, val in (
        ("user.name", "QA"),
        ("user.email", "qa@example.invalid"),
        ("commit.gpgsign", "false"),
    ):
        assert _git(dest, "config", key, val).returncode == 0
    return dest


def _install(clone: Path) -> subprocess.CompletedProcess[str]:
    if WINDOWS:
        cmd = [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            "scripts/install-hooks.ps1",
        ]
    else:
        cmd = ["sh", "scripts/install-hooks.sh"]
    return subprocess.run(cmd, cwd=clone, capture_output=True, text=True, check=False, timeout=300)


@pytest.fixture(scope="module")
def installed(clone: Path) -> Path:
    done = _install(clone)
    assert done.returncode == 0, f"installer failed:\n{done.stdout}\n{done.stderr}"
    return clone


def _try_commit(repo: Path, rel: str, content: str) -> subprocess.CompletedProcess[str]:
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    assert _git(repo, "add", rel).returncode == 0
    done = _git(repo, "commit", "-m", "test: hook probe")
    if done.returncode != 0:  # leave the clone clean for the next test
        _git(repo, "reset", "--hard", "--quiet", "HEAD")
        _git(repo, "clean", "-fdq")
    return done


CLEAN_PY = '"""Probe module."""\n\nANSWER = 42\n'


def test_install_sets_up_pre_commit_hook(clone: Path) -> None:
    """Criterion: one-command install sets the hook up (idempotent)."""
    assert _install(clone).returncode == 0
    assert _install(clone).returncode == 0, "installer must be idempotent"
    hook = _git(clone, "rev-parse", "--path-format=absolute", "--git-path", "hooks/pre-commit")
    assert hook.returncode == 0, hook.stderr
    assert Path(hook.stdout.strip()).is_file(), "no pre-commit hook after install"


def test_clean_commit_passes(installed: Path) -> None:
    """Criterion: a clean commit is allowed."""
    done = _try_commit(installed, "engine/src/tesseract_engine/probe_ok.py", CLEAN_PY)
    assert done.returncode == 0, f"{done.stdout}\n{done.stderr}"


def test_badly_formatted_python_is_blocked(installed: Path) -> None:
    """Criterion: format check blocks a badly formatted Python file."""
    bad = '"""Probe module."""\n\nANSWER=42;OTHER  =  1\n'
    done = _try_commit(installed, "engine/src/tesseract_engine/probe_fmt.py", bad)
    assert done.returncode != 0, "badly formatted file was committed"


def test_lint_error_is_blocked(installed: Path) -> None:
    """Criterion: lint blocks a well-formatted file with a lint error (unused import, F401)."""
    bad = '"""Probe module."""\n\nimport os\n\nANSWER = 42\n'
    done = _try_commit(installed, "engine/src/tesseract_engine/probe_lint.py", bad)
    assert done.returncode != 0, "file with a lint error was committed"


def _fake_secret() -> str:
    alphabet = string.ascii_letters + string.digits
    # Built at runtime from parts so this repo stays gitleaks-clean. GitHub PAT shape.
    return "gh" + "p_" + "".join(secrets.choice(alphabet) for _ in range(36))


def test_fake_secret_is_blocked_and_not_printed(installed: Path) -> None:
    """Criterion: gitleaks blocks a fake secret and never echoes it."""
    secret = _fake_secret()
    done = _try_commit(installed, "notes/probe.txt", f"token = {secret}\n")
    assert done.returncode != 0, "commit containing a secret was allowed"
    assert secret not in done.stdout + done.stderr, "hook printed the secret"


FAILING_TEST = (
    '"""Probe test."""\n\n\ndef test_always_fails() -> None:\n    """Fails on purpose."""\n'
    "    assert 1 == 2\n"
)


def test_failing_unit_test_blocks_commit(installed: Path) -> None:
    """Criterion: a failing fast unit test blocks the commit (formatted, lint-clean file)."""
    done = _try_commit(installed, "engine/tests/test_probe_failing.py", FAILING_TEST)
    assert done.returncode != 0, "commit with a failing unit test was allowed"


def test_ci_pinned_gitleaks_image_catches_the_fake_secret(tmp_path: Path) -> None:
    """The fake-secret shape is detected by the exact digest-pinned image used in ci.yml."""
    ci = (REPO / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    found = re.search(r"ghcr\.io/gitleaks/gitleaks:\S+@sha256:[0-9a-f]{64}", ci)
    assert found, "ci.yml has no digest-pinned gitleaks image"
    secret = _fake_secret()
    (tmp_path / "probe.txt").write_text(f"token = {secret}\n", encoding="utf-8")
    done = subprocess.run(
        ["docker", "run", "--rm", "-v", f"{tmp_path}:/repo", found.group(0),
         "dir", "/repo", "--redact", "-v"],
        capture_output=True, text=True, check=False, timeout=600,
    )  # fmt: skip
    assert done.returncode == 1, f"gitleaks exit {done.returncode}:\n{done.stderr}"
    assert secret not in done.stdout + done.stderr, "gitleaks printed the secret"


# ---- TES-11 review round 1: bypass cases (PO decision 2026-11-24: Java IS checked) ----------


def _java_ok() -> bool:
    home = os.environ.get("JAVA_HOME")
    java = str(Path(home) / "bin" / "java") if home else shutil.which("java")
    if not java:
        return False
    try:
        done = subprocess.run([java, "-version"], capture_output=True, text=True, check=False)
    except OSError:  # JAVA_HOME points to a removed JDK
        return False
    return 'version "25' in done.stderr + done.stdout


needs_java = pytest.mark.skipif(
    not _java_ok(), reason="JDK 25 absent (set JAVA_HOME, docs/dev-setup-windows.md)"
)


def _attempt(
    repo: Path, stage: Callable[[Path], None], keep: Path | None = None
) -> tuple[subprocess.CompletedProcess[str], str]:
    """Prepare the index with stage(repo), commit, return (result, text of `keep` on disk).

    The clone is restored afterwards so cases stay independent.
    """
    head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    try:
        stage(repo)
        done = _git(repo, "commit", "-m", "test: hook probe")
        disk = (repo / keep).read_text(encoding="utf-8") if keep else ""
        return done, disk
    finally:
        _git(repo, "config", "--unset", "diff.external")
        _git(repo, "reset", "--hard", "--quiet", head)
        _git(repo, "clean", "-fdq")


def _put(repo: Path, rel: str, content: str, add: bool = True) -> None:
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    if add:
        assert _git(repo, "add", "--", rel).returncode == 0


def _blocked(done: subprocess.CompletedProcess[str], why: str) -> None:
    assert done.returncode != 0, f"commit was allowed: {why}"


def test_secret_blocked_when_diff_external_prints_nothing(installed: Path) -> None:
    secret = _fake_secret()

    def stage(r: Path) -> None:
        assert _git(r, "config", "diff.external", "true").returncode == 0
        _put(r, "notes/ext.txt", f"token = {secret}\n")

    done, _ = _attempt(installed, stage)
    _blocked(done, "diff.external hid the secret from gitleaks")
    assert secret not in done.stdout + done.stderr


def test_secret_blocked_when_gitattributes_marks_file_minus_diff(installed: Path) -> None:
    secret = _fake_secret()

    def stage(r: Path) -> None:
        _put(r, ".gitattributes", "*.txt -diff\n")
        _put(r, "notes/attr.txt", f"token = {secret}\n")

    done, _ = _attempt(installed, stage)
    _blocked(done, "-diff attribute hid the secret from gitleaks")
    assert secret not in done.stdout + done.stderr


def test_unreadable_staged_diff_fails_closed(installed: Path) -> None:
    """Clean content, but the staged blob is unreadable: the hook itself must fail, not pass."""
    repo = installed
    head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    try:
        # Unique content so the blob is a new loose object, not already packed.
        _put(repo, "notes/clean.txt", f"nothing secret here {secrets.token_hex(8)}\n")
        # Control: the same staged content passes the hook while it is readable.
        control = _git(repo, "hook", "run", "pre-commit")
        assert control.returncode == 0, f"control failed:\n{control.stdout}\n{control.stderr}"

        sha = _git(repo, "rev-parse", ":notes/clean.txt").stdout.strip()
        objects = Path(
            _git(
                repo, "rev-parse", "--path-format=absolute", "--git-path", "objects"
            ).stdout.strip()
        )
        loose = objects / sha[:2] / sha[2:]
        assert loose.is_file(), "staged blob is not a loose object"
        loose.chmod(0o600)  # git writes objects read-only; Windows refuses to delete them
        loose.unlink()

        done = _git(repo, "hook", "run", "pre-commit")
        assert done.returncode != 0, "hook passed although the staged diff could not be read"
    finally:
        _git(repo, "reset", "--hard", "--quiet", head)
        _git(repo, "clean", "-fdq")


def test_bad_python_staged_good_copy_on_disk_is_blocked(installed: Path) -> None:
    rel = "engine/src/tesseract_engine/probe_stale.py"

    def stage(r: Path) -> None:
        _put(r, rel, '"""Probe."""\n\nANSWER=42;OTHER  =  1\n')
        _put(r, rel, CLEAN_PY, add=False)  # disk is good, index is bad

    done, _ = _attempt(installed, stage)
    _blocked(done, "hook checked the disk copy, not the staged one")


def test_rename_that_gains_lint_error_is_blocked(installed: Path) -> None:
    old = "engine/src/tesseract_engine/config.py"
    new = "engine/src/tesseract_engine/config_renamed.py"

    def stage(r: Path) -> None:
        assert _git(r, "mv", old, new).returncode == 0
        _put(r, new, (r / new).read_text(encoding="utf-8") + "\nimport os\n")

    done, _ = _attempt(installed, stage)
    _blocked(done, "renamed file with a lint error skipped the checks")


def test_deleting_imported_engine_module_is_blocked(installed: Path) -> None:
    def stage(r: Path) -> None:
        assert _git(r, "rm", "--quiet", "engine/src/tesseract_engine/main.py").returncode == 0

    done, _ = _attempt(installed, stage)
    _blocked(done, "tests import tesseract_engine.main, which was deleted")


def test_pyproject_out_of_sync_with_lock_is_blocked(installed: Path) -> None:
    def stage(r: Path) -> None:
        text = (r / "engine/pyproject.toml").read_text(encoding="utf-8")
        new = text.replace('"uvicorn~=0.54.0",', '"uvicorn~=0.54.0",\n    "six~=1.17",')
        assert new != text
        _put(r, "engine/pyproject.toml", new)

    done, _ = _attempt(installed, stage)
    _blocked(done, "pyproject.toml no longer matches uv.lock")


JAVA_MAIN = "platform/src/main/java/com/tesseractid/platform/"
JAVA_TEST = "platform/src/test/java/com/tesseractid/platform/"


@needs_java
def test_badly_formatted_java_is_blocked(installed: Path) -> None:
    bad = "package com.tesseractid.platform;\n\nclass ProbeFmt {   int x=1 ;   }\n"
    done, _ = _attempt(installed, lambda r: _put(r, JAVA_MAIN + "ProbeFmt.java", bad))
    _blocked(done, "badly formatted Java was committed")


@needs_java
def test_java_that_does_not_compile_is_blocked(installed: Path) -> None:
    bad = 'package com.tesseractid.platform;\n\nclass ProbeBroken {\n  int x = "text";\n}\n'
    done, _ = _attempt(installed, lambda r: _put(r, JAVA_MAIN + "ProbeBroken.java", bad))
    _blocked(done, "Java that does not compile was committed")


@needs_java
def test_failing_java_unit_test_is_blocked(installed: Path) -> None:
    bad = (
        "package com.tesseractid.platform;\n\n"
        "import static org.junit.jupiter.api.Assertions.assertEquals;\n\n"
        "import org.junit.jupiter.api.Test;\n\n"
        "class ProbeFailingTest {\n"
        "  @Test\n  void alwaysFails() {\n    assertEquals(1, 2);\n  }\n}\n"
    )
    done, _ = _attempt(installed, lambda r: _put(r, JAVA_TEST + "ProbeFailingTest.java", bad))
    _blocked(done, "failing Java unit test was committed")


# ---- Must PASS -------------------------------------------------------------------------------


def test_good_staged_bad_unstaged_commits_and_keeps_unstaged_edit(installed: Path) -> None:
    rel = "engine/src/tesseract_engine/probe_partial.py"
    bad = '"""Probe."""\n\nANSWER=42;OTHER  =  1\n'

    def stage(r: Path) -> None:
        _put(r, rel, CLEAN_PY)
        _put(r, rel, bad, add=False)

    done, disk = _attempt(installed, stage, keep=Path(rel))
    assert done.returncode == 0, f"{done.stdout}\n{done.stderr}"
    assert disk == bad, "hook destroyed the unstaged edit"


def test_commit_that_only_removes_a_secret_line_passes(installed: Path) -> None:
    secret = _fake_secret()
    rel = "notes/old.txt"

    def stage(r: Path) -> None:
        _put(r, rel, f"keep\ntoken = {secret}\n")
        seeded = _git(r, "commit", "--no-verify", "-m", "seed")  # clone only
        assert seeded.returncode == 0, seeded.stderr
        _put(r, rel, "keep\n")

    done, _ = _attempt(installed, stage)
    assert done.returncode == 0, f"{done.stdout}\n{done.stderr}"


def test_clean_python_file_with_space_in_name_passes(installed: Path) -> None:
    done, _ = _attempt(
        installed, lambda r: _put(r, "engine/src/tesseract_engine/probe space.py", CLEAN_PY)
    )
    assert done.returncode == 0, f"{done.stdout}\n{done.stderr}"


def test_reinstall_does_not_stage_users_hook_edit(installed: Path) -> None:
    staged: list[str] = []

    def stage(r: Path) -> None:
        hook = r / "scripts/hooks/pre-commit"
        hook.write_text(hook.read_text(encoding="utf-8") + "# user edit\n", encoding="utf-8")
        assert _install(r).returncode == 0
        staged.append(_git(r, "diff", "--cached", "--name-only").stdout.strip())
        _git(r, "reset", "--quiet")  # nothing to commit; _attempt's commit fails harmlessly

    _attempt(installed, stage)
    assert staged == [""], f"installer staged: {staged}"


def test_secret_after_mz_signature_line_is_blocked(installed: Path) -> None:
    secret = _fake_secret()
    done = _try_commit(installed, "notes/mz.txt", f"MZ_header\ntoken = {secret}\n")
    _blocked(done, "gitleaks skipped the stream because the text starts with MZ")
    assert secret not in done.stdout + done.stderr


def test_secret_in_file_starting_with_pdf_signature_is_blocked(installed: Path) -> None:
    secret = _fake_secret()
    done = _try_commit(installed, "notes/doc.txt", f"%PDF-1.7\ntoken = {secret}\n")
    _blocked(done, "gitleaks skipped the stream because the text starts with %PDF-")
    assert secret not in done.stdout + done.stderr


def test_lint_error_in_pyi_stub_is_blocked(installed: Path) -> None:
    bad = "import os\n\nANSWER: int\n"
    done = _try_commit(installed, "engine/src/tesseract_engine/probe_stub.pyi", bad)
    _blocked(done, ".pyi file with a lint error skipped the checks")


def test_intent_to_add_file_does_not_break_the_hook(installed: Path) -> None:
    def stage(r: Path) -> None:
        # Own name and content: must differ from anything an earlier test committed.
        _put(r, "engine/src/tesseract_engine/probe_intent.py", '"""Intent probe."""\n\nINTENT = 7\n')
        _put(r, "notes/later.txt", "placeholder\n", add=False)
        assert _git(r, "add", "-N", "--", "notes/later.txt").returncode == 0

    done, _ = _attempt(installed, stage)
    assert done.returncode == 0, f"{done.stdout}\n{done.stderr}"


# ---- TES-62: contracts/ is the source of truth for both services ------------------------------

BAD_ENGINE = (
    "engine/src/tesseract_engine/probe_gate.py",
    '"""Probe."""\n\nANSWER=42;OTHER  =  1\n',
)
BAD_PLATFORM = (
    JAVA_MAIN + "ProbeGate.java",
    "package com.tesseractid.platform;\n\nclass ProbeGate {   int x=1 ;   }\n",
)


def _commit_over_broken_tree(
    repo: Path, broken: list[tuple[str, str]], rel: str
) -> subprocess.CompletedProcess[str]:
    """Seed `broken` files unchecked, then commit only `rel`: a gate that runs sees them."""

    def stage(r: Path) -> None:
        for path, content in broken:
            _put(r, path, content)
        seeded = _git(r, "commit", "--no-verify", "-m", "seed")  # clone only
        assert seeded.returncode == 0, seeded.stderr
        _put(r, rel, "probe\n")

    done, _ = _attempt(repo, stage)
    return done


@pytest.mark.parametrize(
    ("broken", "probe"),
    [
        pytest.param(BAD_ENGINE, "probe_gate.py", id="engine"),
        pytest.param(BAD_PLATFORM, "ProbeGate.java", id="platform", marks=needs_java),
    ],
)
def test_contracts_only_commit_runs_gate(
    installed: Path, broken: tuple[str, str], probe: str
) -> None:
    """TES-62: a commit touching only contracts/ runs both the engine and the platform gate."""
    done = _commit_over_broken_tree(installed, [broken], "contracts/probe.md")
    _blocked(done, f"contracts-only commit skipped the gate that would reject {probe}")
    assert probe in done.stdout + done.stderr, f"blocked for another reason:\n{done.stderr}"


def test_docs_only_commit_runs_neither_gate(installed: Path) -> None:
    """TES-62: a docs-only commit runs neither gate, so both broken trees go unnoticed."""
    done = _commit_over_broken_tree(installed, [BAD_ENGINE, BAD_PLATFORM], "docs/probe.md")
    assert done.returncode == 0, f"{done.stdout}\n{done.stderr}"
