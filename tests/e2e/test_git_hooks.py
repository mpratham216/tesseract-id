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

import re
import secrets
import shutil
import string
import subprocess
import sys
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
