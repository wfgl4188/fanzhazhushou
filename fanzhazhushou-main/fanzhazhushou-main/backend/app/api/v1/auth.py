from datetime import datetime
from hashlib import sha256

from fastapi import APIRouter, Request

from app.api.deps import CurrentUser, DbSession
from app.api.v1.app_utils import user_to_dict
from app.core.responses import success
from app.core.security import create_access_token
from app.models import SysUser, SysUserLoginLog, SysUserSecurityScore
from app.schemas.app import WechatLoginIn

router = APIRouter(prefix="/auth", tags=["小程序-用户认证"])


@router.post("/wechat-login", summary="微信登录")
def wechat_login(payload: WechatLoginIn, request: Request, db: DbSession) -> dict:
    openid = build_development_openid(payload.code)
    user = db.query(SysUser).filter(SysUser.openid == openid).first()
    now = datetime.now()

    if user is None:
        user = SysUser(
            openid=openid,
            nickname=payload.userInfo.nickname if payload.userInfo and payload.userInfo.nickname else "微信用户",
            avatar_url=payload.userInfo.avatarUrl if payload.userInfo else None,
            phone=payload.userInfo.phone if payload.userInfo else None,
            email=payload.userInfo.email if payload.userInfo else None,
            last_active_at=now,
        )
        db.add(user)
        db.flush()
        db.add(SysUserSecurityScore(user_id=user.id))
    else:
        if payload.userInfo:
            if payload.userInfo.nickname:
                user.nickname = payload.userInfo.nickname
            if payload.userInfo.avatarUrl:
                user.avatar_url = payload.userInfo.avatarUrl
            if payload.userInfo.phone:
                user.phone = payload.userInfo.phone
            if payload.userInfo.email:
                user.email = payload.userInfo.email
        user.last_active_at = now

    login_log = SysUserLoginLog(
        user_id=user.id,
        login_type="wechat",
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        success=1,
    )
    db.add(login_log)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id), {"type": "user", "role": user.role})
    return success({"token": token, "user": user_to_dict(user)}, request_id=request.state.request_id)


@router.post("/login", summary="小程序开发环境账号登录")
def password_login(payload: WechatLoginIn, request: Request, db: DbSession) -> dict:
    return wechat_login(payload, request, db)


def build_development_openid(code: str) -> str:
    return "wx_" + sha256(code.encode("utf-8")).hexdigest()[:32]


@router.get("/me", summary="获取当前小程序用户")
def me(request: Request, user: CurrentUser) -> dict:
    return success({"user": user_to_dict(user)}, request_id=request.state.request_id)
