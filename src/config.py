from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )
    app_version: str = "0.1.0"
    environment: Literal["development", "staging", "production"] = "development"
    service_name:str=Field(default="",validate_default=True)

    @field_validator("service_name")
    @classmethod
    def require_service_name(cls,value:str)->str:
        if not value.strip():
            raise ValueError("SERVICE_NAME is required")
        return value


def get_settings() -> Settings:
    return Settings()
