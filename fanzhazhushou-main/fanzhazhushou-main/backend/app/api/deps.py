from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.core.security import get_current_token_payload
from app.db.session import get_db
from app.models import SysUser

DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(db: DbSession, payload: Annotated[dict, Depends(get_current_token_payload)]) -> SysUser:
    user_id = payload.get("sub")
    token_type = payload.get("type")
    if token_type != "user" or not user_id:
        raise BusinessException("无效的小程序登录凭证", code=40100, status_code=401)

    user = db.get(SysUser, int(user_id))
    if user is None or user.deleted_at is not None:
        raise BusinessException("用户不存在", code=40100, status_code=401)
    if user.status == "restricted":
        raise BusinessException("用户账号已受限", code=40300, status_code=403)
    return user


CurrentUser = Annotated[SysUser, Depends(get_current_user)]
