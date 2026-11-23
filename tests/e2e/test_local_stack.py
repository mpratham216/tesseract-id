"""C0-S5 acceptance tests: local Docker Compose stack (stdlib + pytest only)."""

import json
import os
import re
import subprocess
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COMPOSE = ROOT / "deploy" / "local" / "docker-compose.yml"
ENV_EXAMPLE = ROOT / ".env.example"
ENV = {
    **os.environ,
    "TESSERACT_DB_PASSWORD": "dummy-test-password",
    "VAULT_DEV_ROOT_TOKEN_ID": "dummy-test-token",
}
PROJECT = "tesseract-e2e"  # own project: teardown never touches a developer's stack


def compose(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["docker", "compose", "-p", PROJECT, "-f", str(COMPOSE), *args],
        env=ENV, capture_output=True, text=True, encoding="utf-8", check=check, timeout=600,
    )


@pytest.fixture(scope="module")
def cfg() -> dict:
    assert COMPOSE.is_file(), f"{COMPOSE} does not exist"
    return json.loads(compose("config", "--format", "json").stdout)


def svc(cfg: dict, name: str) -> dict:
    assert name in cfg["services"], f"service {name!r} missing"
    return cfg["services"][name]


def nets(s: dict) -> set[str]:
    return set(s.get("networks") or {"default"})


def test_services_present(cfg):
    for name in ("postgres", "vault", "platform", "engine"):
        svc(cfg, name)


def test_postgres_17_pinned_by_digest(cfg):
    image = svc(cfg, "postgres")["image"]
    assert re.search(r"postgres:17[^@]*@sha256:[0-9a-f]{64}$", image), image


def test_vault_dev_mode(cfg):
    s = svc(cfg, "vault")
    text = json.dumps([s.get("command"), s.get("environment")]).lower()
    assert "dev" in text, "vault must run in dev mode"


@pytest.mark.parametrize("name", ["postgres", "vault", "platform", "engine"])
def test_healthcheck_defined(cfg, name):
    hc = svc(cfg, name).get("healthcheck")
    assert hc and hc.get("test") and hc["test"] != ["NONE"], f"{name} has no healthcheck"


def test_engine_has_no_vault_env(cfg):
    env = svc(cfg, "engine").get("environment") or {}
    assert not [k for k in env if k.upper().startswith("VAULT")], env
    assert "vault" not in json.dumps(env).lower()


def test_engine_has_no_env_file_or_shared_anchor(cfg):
    assert "env_file" not in svc(cfg, "engine")
    raw = COMPOSE.read_text(encoding="utf-8")
    assert "<<:" not in raw, "YAML merge keys share environment between services"
    assert not re.search(r"^x-", raw, re.M), "top-level extension anchors are forbidden"


def test_engine_shares_no_network_with_vault(cfg):
    engine, vault = svc(cfg, "engine"), svc(cfg, "vault")
    for s in (engine, vault):
        assert s.get("network_mode") in (None, "bridge"), s.get("network_mode")
    assert not (nets(engine) & nets(vault)), "engine and vault share a network"


def test_env_example_placeholders_only():
    assert ENV_EXAMPLE.is_file(), ".env.example missing"
    pairs = dict(
        line.split("=", 1)
        for line in ENV_EXAMPLE.read_text(encoding="utf-8").splitlines()
        if "=" in line and not line.lstrip().startswith("#")
    )
    assert "TESSERACT_DB_PASSWORD" in pairs
    for k, v in pairs.items():
        assert re.search(r"change|placeholder|example|replace", v, re.I), f"{k} is not a placeholder"


def test_dotenv_is_git_ignored():
    r = subprocess.run(["git", "check-ignore", "-q", ".env"], cwd=ROOT)
    assert r.returncode == 0


def _wait(url: str, ok, deadline: float) -> bool:
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=3) as r:
                if r.status == 200 and ok(json.load(r)):
                    return True
        except Exception:
            pass
        time.sleep(2)
    return False


def test_stack_smoke_healthy_within_90s():
    assert COMPOSE.is_file(), f"{COMPOSE} does not exist"
    try:
        compose("build")  # image build time is outside the 90 s budget
        deadline = time.monotonic() + 90
        compose("up", "-d", "--wait", "--wait-timeout", "90")  # every healthcheck must pass
        assert _wait("http://localhost:8080/actuator/health", lambda j: j.get("status") == "UP", deadline)
        assert _wait("http://localhost:8000/health", lambda j: j == {"status": "ok"}, deadline)
    finally:
        compose("down", "-v", "--remove-orphans", check=False)
