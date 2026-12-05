from fastapi import APIRouter, Request

from app.core.config import get_settings
from app.core.responses import success
from app.db.redis import get_redis_client
from app.db.session import ping_database

router = APIRouter(prefix="/health", tags=["基础设施"])


@router.get("", summary="服务健康检查")
def health_check(request: Request) -> dict:
    settings = get_settings()
    return success(
        {
            "status": "ok",
            "service": settings.app_name,
            "env": settings.app_env,
        },
        request_id=request.state.request_id,
    )


@router.get("/db", summary="MySQL 连接检查")
def database_health_check(request: Request) -> dict:
    return success(ping_database(), request_id=request.state.request_id)


@router.get("/redis", summary="Redis 配置检查")
def redis_health_check(request: Request) -> dict:
    settings = get_settings()
    client = get_redis_client()
    if client is None:
        data = {"enabled": False, "ok": None, "message": "Redis 未启用，仅保留配置"}
    else:
        data = {"enabled": True, "ok": bool(client.ping())}
    data["url"] = settings.redis_url
    return success(data, request_id=request.state.request_id)
