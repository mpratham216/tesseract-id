"""Acceptance tests: Settings validation (C0-S8)."""

import importlib
import os
import sys
from unittest import mock

import pytest
from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from tesseract_engine.config import Settings

LOG_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
ENVS = ["local", "ci", "dev", "prod"]


def _load(**env: str) -> Settings:
    with mock.patch.dict(os.environ, {f"TESSERACT_{k.upper()}": v for k, v in env.items()}):
        return Settings()


def test_defaults_unchanged() -> None:
    with mock.patch.dict(os.environ, clear=True):
        s = Settings()
    assert (s.env, s.log_level) == ("local", "INFO")


@pytest.mark.parametrize("level", LOG_LEVELS)
def test_valid_log_level_loads(level: str) -> None:
    assert _load(log_level=level).log_level == level


@pytest.mark.parametrize("env", ENVS)
def test_valid_env_loads(env: str) -> None:
    assert _load(env=env).env == env


@pytest.mark.parametrize("bad", ["info", "TRACE", "", "WARN", "INFO "])
def test_invalid_log_level_raises(bad: str) -> None:
    with pytest.raises(ValidationError):
        _load(log_level=bad)


@pytest.mark.parametrize("bad", ["LOCAL", "staging", "", "production", "prod "])
def test_invalid_env_raises(bad: str) -> None:
    with pytest.raises(ValidationError):
        _load(env=bad)


@given(s=st.text().filter(lambda s: s not in LOG_LEVELS and "\x00" not in s))
def test_property_rejects_any_other_log_level(s: str) -> None:
    with pytest.raises(ValidationError):
        _load(log_level=s)


@given(s=st.text().filter(lambda s: s not in ENVS and "\x00" not in s))
def test_property_rejects_any_other_env(s: str) -> None:
    with pytest.raises(ValidationError):
        _load(env=s)


def test_importing_main_with_invalid_log_level_fails_fast(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TESSERACT_LOG_LEVEL", "LOUD")
    monkeypatch.delitem(sys.modules, "tesseract_engine.main", raising=False)
    with pytest.raises(ValidationError):
        importlib.import_module("tesseract_engine.main")


def test_no_env_file_configured() -> None:
    assert Settings.model_config.get("env_file") is None
