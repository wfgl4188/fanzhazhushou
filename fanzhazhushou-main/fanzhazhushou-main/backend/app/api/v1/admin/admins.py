"""管理后台 — 管理员 CRUD & 操作日志"""
from datetime import datetime

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import or_, select

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin, require_roles
from app.api.v1.admin.utils import normalize_filter, page_payload, paginate
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.core.security import hash_password
from app.models import SysAdminUser, SysOperationLog

router = APIRouter(prefix="/admin", tags=["管理后台-管理员管理"])


def admin_to_dict(a: SysAdminUser) -> dict:
    return {
        "id": str(a.id),
        "username": a.username,
        "nickname": a.nickname,
        "avatar": a.avatar_url or "",
        "role": a.role,
        "status": a.status,
        "lastLoginAt": a.last_login_at.isoformat() if a.last_login_at else None,
        "createdAt": a.created_at.isoformat() if a.created_at else None,
    }


@router.get("/admins", summary="管理员列表")
def list_admins(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    role: str | None = None,
    status: str | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(SysAdminUser).order_by(SysAdminUser.id.desc())
    if r := normalize_filter(role):
        stmt = stmt.where(SysAdminUser.role == r)
    if s := normalize_filter(status):
        stmt = stmt.where(SysAdminUser.status == s)
    if kw := normalize_filter(keyword):
        like = f"%{kw}%"
        stmt = stmt.where(or_(SysAdminUser.username.like(like), SysAdminUser.nickname.like(like)))
    rows, total = paginate(db, stmt, page, pageSize)
    return success(page_payload([admin_to_dict(a) for a in rows], total, page, pageSize), request_id=request.state.request_id)


@router.post("/admins", summary="创建管理员")
def create_admin(
    request: Request,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin")),
    username: str = Query(min_length=1, max_length=64),
    password: str = Query(min_length=6, max_length=128),
    nickname: str = Query(default="", max_length=64),
    role: str = Query(default="viewer", pattern="^(super_admin|admin|operator|viewer)$"),
) -> dict:
    existing = db.scalar(select(SysAdminUser).where(SysAdminUser.username == username))
    if existing:
        raise BusinessException("用户名已存在", code=40901, status_code=409)
    new_admin = SysAdminUser(
        username=username,
        nickname=nickname or username,
        password_hash=hash_password(password),
        role=role,
        status="active",
    )
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return success({"admin": admin_to_dict(new_admin)}, request_id=request.state.request_id)


@router.put("/admins/{admin_id}", summary="修改管理员")
def update_admin(
    request: Request,
    admin_id: int,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin")),
    nickname: str | None = Query(default=None, max_length=64),
    role: str | None = Query(default=None, pattern="^(super_admin|admin|operator|viewer)$"),
    status: str | None = Query(default=None, pattern="^(active|disabled)$"),
    password: str | None = Query(default=None, min_length=6, max_length=128),
) -> dict:
    target = db.get(SysAdminUser, admin_id)
    if target is None:
        raise BusinessException("管理员不存在", code=40406, status_code=404)
    if nickname is not None:
        target.nickname = nickname
    if role is not None:
        target.role = role
    if status is not None:
        target.status = status
    if password is not None:
        target.password_hash = hash_password(password)
    db.commit()
    db.refresh(target)
    return success({"admin": admin_to_dict(target)}, request_id=request.state.request_id)


# ============================================================
# 操作日志
# ============================================================

@router.get("/operation-logs", summary="操作日志列表")
def list_operation_logs(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    module: str | None = None,
    action: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=20, ge=1, le=100),
) -> dict:
    stmt = select(SysOperationLog).order_by(SysOperationLog.id.desc())
    if m := normalize_filter(module):
        stmt = stmt.where(SysOperationLog.module == m)
    if a := normalize_filter(action):
        stmt = stmt.where(SysOperationLog.action == a)
    rows, total = paginate(db, stmt, page, pageSize)
    return success(
        page_payload(
            [
                {
                    "id": str(log.id),
                    "adminUserId": str(log.admin_user_id) if log.admin_user_id else None,
                    "action": log.action,
                    "module": log.module,
                    "targetType": log.target_type,
                    "targetId": log.target_id,
                    "detail": log.detail,
                    "ipAddress": log.ip_address,
                    "createdAt": log.created_at.isoformat() if log.created_at else None,
                }
                for log in rows
            ],
            total,
            page,
            pageSize,
        ),
        request_id=request.state.request_id,
    )
