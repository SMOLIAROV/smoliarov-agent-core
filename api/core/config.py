from datetime import timedelta
from typing import Optional

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AuthSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="AUTH__",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    TOKEN_SECRET: Optional[str] = None
    TOKEN_TTL_DAYS: int = 1


class RedisSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="REDIS__",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    HOST: str = "localhost"
    PORT: int = 6379
    PASSWORD: Optional[str] = None

    @computed_field
    @property
    def URL(self) -> str:
        return (
            f"redis://:{self.PASSWORD}"
            f"@{self.HOST}:{self.PORT}/0"
        )


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="DB__",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    HOST: str = "localhost"
    PORT: int = 5432
    USER: str = "postgres"
    PASSWORD: Optional[str] = None
    NAME: Optional[str] = None

    @computed_field
    @property
    def URL(self) -> str:
        return (
            f"postgresql://{self.USER}:{self.PASSWORD}"
            f"@{self.HOST}:{self.PORT}/{self.NAME}"
        )


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    WIDGET_URL: Optional[str] = None
    AUTH_TOKEN_SECRET: Optional[str] = None
    CODE_TTL: timedelta = timedelta(minutes=5)
    VERIFICATION_CODE_INTERVAL: timedelta = timedelta(seconds=30)

    DB: DatabaseSettings = DatabaseSettings()
    REDIS: RedisSettings = RedisSettings()
    AUTH: AuthSettings = AuthSettings()

settings = Settings()