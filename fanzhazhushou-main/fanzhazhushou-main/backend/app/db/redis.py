from functools import lru_cache
from typing import Any

from app.core.config import get_settings


@lru_cache
def get_redis_client() -> Any | None:
    settings = get_settings()
    if not settings.redis_enabled:
        return None

    try:
        from redis import Redis
    except ImportError as exc:
        raise RuntimeError("Redis client dependency is not installed. Run `pip install -r requirements.txt`.") from exc

    return Redis.from_url(settings.redis_url, decode_responses=True)
