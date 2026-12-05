from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.api.deps import DbSession
from app.core.exceptions import BusinessException
from app.core.security import get_current_token_payload
from app.models import SysAdminUser

AdminPayload = Annotated[dict, Depends(get_current_token_payload)]


def get_current_admin(db: DbSession, payload: AdminPayload) -> SysAdminUser:
    admin_id = payload.get("sub")
    token_type = payload.get("type")
    if token_type != "admin" or not admin_id:
        raise BusinessException("无效的管理员登录凭证", code=40100, status_code=401)

    admin = db.get(SysAdminUser, int(admin_id))
    if admin is None:
        raise BusinessException("管理员不存在", code=40100, status_code=401)
    if admin.status != "active":
        raise BusinessException("管理员账号已禁用", code=40300, status_code=403)
    return admin


CurrentAdmin = Annotated[SysAdminUser, Depends(get_current_admin)]


def require_roles(*roles: str) -> Callable[[Session, dict], SysAdminUser]:
    def dependency(db: DbSession, payload: AdminPayload) -> SysAdminUser:
        admin = get_current_admin(db, payload)
        if roles and admin.role not in roles:
            raise BusinessException("当前账号无权限执行该操作", code=40300, status_code=403)
        return admin

    return dependency
