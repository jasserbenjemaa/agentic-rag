import pytest
from pydantic import ValidationError

from src.config import Settings


def test_app_version_can_be_overriden_by_enviroment(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "test-version")
    settings = Settings()
    assert settings.app_version == "test-version"


def test_invalid_environment_is_reported(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "invalid")
    with pytest.raises(ValidationError):
        Settings()


def test_missing_service_name_is_reported(monkeypatch):
    monkeypatch.delenv("SERVICE_NAME", raising=False)

    with pytest.raises(ValidationError, match="service_name"):
        Settings(_env_file=None)
