from datetime import datetime

from fastapi import APIRouter, Request

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin
from app.api.v1.admin.utils import admin_to_dict
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.core.security import create_access_token, hash_password, verify_password
from app.models import SysAdminUser, SysUserLoginLog
from app.schemas.admin import AdminForgotPasswordIn, AdminLoginIn, AdminLoginOut, AdminRegisterIn, AdminUserOut

router = APIRouter(prefix="/admin/auth", tags=["管理后台-认证"])


@router.post("/login", summary="管理员登录", response_model=dict)
def login(payload: AdminLoginIn, request: Request, db: DbSession) -> dict:
    admin = db.query(SysAdminUser).filter(SysAdminUser.username == payload.username).first()
    login_log = SysUserLoginLog(
        admin_user_id=admin.id if admin else None,
        login_type="password",
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        success=0,
    )

    if admin is None or not verify_password(payload.password, admin.password_hash):
        login_log.fail_reason = "用户名或密码错误"
        db.add(login_log)
        db.commit()
        raise BusinessException("用户名或密码错误", code=40101, status_code=401)

    if admin.status != "active":
        login_log.fail_reason = "管理员账号已禁用"
        db.add(login_log)
        db.commit()
        raise BusinessException("管理员账号已禁用", code=40301, status_code=403)

    admin.last_login_at = datetime.now()
    admin.last_login_ip = request.client.host if request.client else None
    login_log.success = 1
    db.add(login_log)
    db.commit()
    db.refresh(admin)

    token = create_access_token(str(admin.id), {"type": "admin", "role": admin.role})
    data = AdminLoginOut(token=token, user=AdminUserOut(**admin_to_dict(admin))).model_dump()
    return success(data, request_id=request.state.request_id)


@router.post("/register", summary="管理员注册", response_model=dict)
def register(payload: AdminRegisterIn, request: Request, db: DbSession) -> dict:
    username = payload.username.strip()
    nickname = payload.nickname.strip()
    if db.query(SysAdminUser).filter(SysAdminUser.username == username).first() is not None:
        raise BusinessException("管理员账号已存在", code=40901, status_code=409)

    admin = SysAdminUser(
        username=username,
        nickname=nickname,
        password_hash=hash_password(payload.password),
        role="viewer",
        status="active",
        last_login_at=datetime.now(),
        last_login_ip=request.client.host if request.client else None,
    )
    db.add(admin)
    db.flush()

    login_log = SysUserLoginLog(
        admin_user_id=admin.id,
        login_type="password",
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        success=1,
    )
    db.add(login_log)
    db.commit()
    db.refresh(admin)

    token = create_access_token(str(admin.id), {"type": "admin", "role": admin.role})
    data = AdminLoginOut(token=token, user=AdminUserOut(**admin_to_dict(admin))).model_dump()
    return success(data, "注册成功", request_id=request.state.request_id)


@router.post("/forgot-password", summary="管理员忘记密码重置", response_model=dict)
def forgot_password(payload: AdminForgotPasswordIn, request: Request, db: DbSession) -> dict:
    admin = db.query(SysAdminUser).filter(SysAdminUser.username == payload.username.strip()).first()
    if admin is None or admin.nickname != payload.nickname.strip():
        raise BusinessException("账号信息不匹配", code=40411, status_code=404)
    if admin.status != "active":
        raise BusinessException("管理员账号已禁用", code=40301, status_code=403)

    admin.password_hash = hash_password(payload.newPassword)
    db.commit()
    return success({"success": True}, "密码已重置", request_id=request.state.request_id)


@router.post("/logout", summary="管理员退出登录")
def logout(request: Request, admin: CurrentAdmin) -> dict:
    return success({"success": True}, request_id=request.state.request_id)


@router.get("/me", summary="获取当前管理员信息")
def me(request: Request, admin: CurrentAdmin) -> dict:
    return success(admin_to_dict(admin), request_id=request.state.request_id)
