from __future__ import annotations

from pathlib import Path

from pydantic import Field, AliasChoices, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mongodb_url: str = Field(
        default="mongodb://localhost:27017",
        validation_alias=AliasChoices("MONGODB_URL", "mongodb_url"),
    )
    database_name: str = Field(
        default="gym_management",
        validation_alias=AliasChoices("DATABASE_NAME", "database_name"),
    )

    jwt_secret_key: str = Field(
        default="your-secret-key-here",
        validation_alias=AliasChoices("JWT_SECRET_KEY", "SECRET_KEY", "jwt_secret_key"),
    )
    jwt_algorithm: str = Field(
        default="HS256",
        validation_alias=AliasChoices("JWT_ALGORITHM", "ALGORITHM", "jwt_algorithm"),
    )

    cors_origins: str = Field(
        default="*",
        validation_alias=AliasChoices("CORS_ORIGINS", "cors_origins"),
    )

    return_dev_tokens: bool = Field(
        default=False,
        validation_alias=AliasChoices("RETURN_DEV_TOKENS", "return_dev_tokens"),
    )
    # Token expires after 365 days (525600 minutes) - effectively persistent login
    # Users stay logged in unless they explicitly logout
    jwt_access_token_expire_minutes: int = Field(
        default=525600,
        validation_alias=AliasChoices(
            "JWT_ACCESS_TOKEN_EXPIRE_MINUTES",
            "ACCESS_TOKEN_EXPIRE_MINUTES",
            "jwt_access_token_expire_minutes",
        ),
    )  # 365 days
    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""

    def cors_origins_list(self) -> list[str]:
        value = self.cors_origins
        if value is None:
            return ["*"]

        stripped = str(value).strip()
        if stripped == "":
            return ["*"]

        # Allow either JSON-like lists or comma-separated strings.
        if stripped.startswith("[") and stripped.endswith("]"):
            stripped = stripped[1:-1]

        origins = [v.strip().strip("\"'") for v in stripped.split(",") if v.strip()]
        return origins or ["*"]

    model_config = SettingsConfigDict(env_file=str(Path(__file__).resolve().parents[2] / ".env"))


settings = Settings()

