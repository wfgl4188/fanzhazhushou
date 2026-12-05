import os
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

from pydantic import Field, computed_field, field_validator
from pydantic import BaseModel, ConfigDict


class Settings(BaseModel):
    app_name: str = "AI反诈助手后端服务"
    app_env: str = "dev"
    app_debug: bool = True
    app_host: str = "0.0.0.0"
    app_port: int = 8001
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])

    mysql_host: str = "127.0.0.1"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str = ""
    mysql_database: str = "anti_fraud"
    mysql_charset: str = "utf8mb4"
    mysql_echo: bool = False
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_pool_recycle: int = 3600
    database_url: str | None = None

    redis_url: str = "redis://127.0.0.1:6379/0"
    redis_enabled: bool = False

    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60 * 24

    log_level: str = "INFO"
    log_dir: str = "logs"

    # 上传媒体文件存储目录（相对后端根目录，如 backend/media），通过 /media 静态前缀访问
    media_dir: str = "media"
    # 上传大小限制（字节）：image / audio / video
    media_max_size: dict[str, int] = Field(
        default_factory=lambda: {"image": 10 * 1024 * 1024, "audio": 20 * 1024 * 1024, "video": 100 * 1024 * 1024}
    )

    ai_service_base_url: str | None = None
    ai_service_token: str | None = None
    ai_service_timeout_seconds: int = 30
    # 本地模型网关（推荐）：接入 backend/local_ai_gateway/gateway.py
    ai_local_gateway_url: str | None = None
    ai_local_gateway_timeout_seconds: int = 300
    # provider 选择：auto(缺省，有网关用网关，有远程用远程，否则 Noop) / http / local / noop
    ai_provider: str = "auto"
    ai_default_model_name: str = "external-ai-detector"
    ai_default_model_version: str = "v1"
    ai_default_provider: str = "external"

    model_config = ConfigDict(extra="ignore")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Any) -> list[str]:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @property
    def media_root(self) -> Path:
        """媒体存储根目录（绝对路径）。"""
        return Path(__file__).resolve().parents[2] / self.media_dir

    @computed_field
    @property
    def sqlalchemy_database_uri(self) -> str:
        if self.database_url:
            return self.database_url

        user = quote_plus(self.mysql_user)
        password = quote_plus(self.mysql_password)
        auth = f"{user}:{password}" if password else user
        return (
            f"mysql+pymysql://{auth}@{self.mysql_host}:{self.mysql_port}/"
            f"{self.mysql_database}?charset={self.mysql_charset}"
        )

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() in {"prod", "production"}


@lru_cache
def get_settings() -> Settings:
    return Settings(**load_env_settings())


def load_env_settings() -> dict[str, str]:
    values: dict[str, str] = {}
    env_file = find_env_file()
    if env_file is not None:
        values.update(parse_env_file(env_file))

    for field_name in Settings.model_fields:
        env_name = field_name.upper()
        if env_name in os.environ:
            values[field_name] = os.environ[env_name]
        elif env_name in values:
            values[field_name] = values.pop(env_name)
    return values


def find_env_file() -> Path | None:
    candidates = [Path.cwd() / ".env", Path(__file__).resolve().parents[2] / ".env"]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip().lstrip("\ufeff")] = value.strip().strip('"').strip("'")
    return values

