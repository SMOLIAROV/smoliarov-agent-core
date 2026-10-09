from datetime import timedelta
from typing import Optional

from pydantic import BaseModel, Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AuthSettings(BaseModel):
    TOKEN_SECRET: str = Field(..., min_length=32)
    TOKEN_TTL_DAYS: int = Field(default=1, gt=0)


class RedisSettings(BaseModel):
    HOST: str = Field(default="localhost")
    PORT: int = Field(default=6379)
    PASSWORD: Optional[str] = None

    @computed_field
    @property
    def url(self) -> str:
        if self.PASSWORD:
            return f"redis://:{self.PASSWORD}@{self.HOST}:{self.PORT}/0"
        return f"redis://{self.HOST}:{self.PORT}/0"



class DatabaseSettings(BaseModel):
    HOST: str = Field(default="localhost")
    PORT: int = Field(default=5432)
    USER: str = Field(default="postgres")
    PASSWORD: str = Field(...)
    NAME: str = Field(...)

    @computed_field
    @property
    def url(self) -> str:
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

    DEBUG: bool = False
    WIDGET_URL: Optional[str] = None
    CODE_TTL: timedelta = Field(default=timedelta(minutes=5), gt=timedelta(0))
    VERIFICATION_CODE_INTERVAL: timedelta = Field(
        default=timedelta(seconds=30), gt=timedelta(0)
    )

    DB: DatabaseSettings
    REDIS: RedisSettings
    AUTH: AuthSettings


settings = Settings()
