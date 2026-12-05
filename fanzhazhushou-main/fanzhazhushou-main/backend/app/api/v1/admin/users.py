from datetime import date, datetime, time, timedelta

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import case, extract, func, or_, select, text
from sqlalchemy.orm import selectinload

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin, require_roles
from app.api.v1.admin.utils import detection_to_dict, normalize_filter, page_payload, paginate, user_to_dict
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import DetRecord, GuardianRelation, SysAdminUser, SysUser, SysUserLoginLog, SysUserSecurityScore
from app.schemas.admin import UserStatusUpdateIn, datetime_to_str

router = APIRouter(prefix="/admin/users", tags=["管理后台-用户管理"])


@router.get("", summary="用户列表")
def list_users(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    role: str | None = None,
    riskLevel: str | None = None,
    status: str | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(SysUser).where(SysUser.deleted_at.is_(None)).order_by(SysUser.id.desc())
    if role := normalize_filter(role):
        stmt = stmt.where(SysUser.role == role)
    if risk_level := normalize_filter(riskLevel):
        stmt = stmt.where(SysUser.risk_level == risk_level)
    if status := normalize_filter(status):
        stmt = stmt.where(SysUser.status == status)
    if keyword := normalize_filter(keyword):
        like = f"%{keyword}%"
        stmt = stmt.where(or_(SysUser.nickname.like(like), SysUser.phone.like(like), SysUser.email.like(like)))

    rows, total = paginate(db, stmt, page, pageSize)
    return success(page_payload([user_to_dict(row) for row in rows], total, page, pageSize), request_id=request.state.request_id)


# ── 家庭守护管理 ──

@router.get("/guardians", summary="守护关系列表")
def list_guardians(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    status: str | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = (
        select(GuardianRelation)
        .options(selectinload(GuardianRelation.guardian), selectinload(GuardianRelation.ward))
        .order_by(GuardianRelation.created_at.desc())
    )
    _status = normalize_filter(status)
    if _status:
        stmt = stmt.where(GuardianRelation.status == _status)
    if keyword:
        from sqlalchemy.orm import aliased

        GuardianUser = aliased(SysUser)
        WardUser = aliased(SysUser)
        stmt = (
            stmt.join(GuardianUser, GuardianRelation.guardian_id == GuardianUser.id)
            .join(WardUser, GuardianRelation.ward_id == WardUser.id)
            .where(
                or_(
                    GuardianUser.nickname.contains(keyword),
                    WardUser.nickname.contains(keyword),
                )
            )
        )
    rows, total = paginate(db, stmt, page, pageSize)

    def guardian_to_dict(gr: GuardianRelation) -> dict:
        return {
            "id": str(gr.id),
            "guardianId": str(gr.guardian_id),
            "guardianName": gr.guardian.nickname if gr.guardian else "",
            "wardId": str(gr.ward_id),
            "wardName": gr.ward.nickname if gr.ward else "",
            "relation": gr.relation,
            "status": gr.status,
            "createdAt": datetime_to_str(gr.created_at),
            "updatedAt": datetime_to_str(gr.updated_at),
        }

    return success(
        page_payload([guardian_to_dict(r) for r in rows], total, page, pageSize),
        request_id=request.state.request_id,
    )


@router.get("/{user_id}", summary="用户详情")
def get_user(request: Request, user_id: int, db: DbSession, admin: CurrentAdmin) -> dict:
    user = db.scalar(select(SysUser).options(selectinload(SysUser.profile)).where(SysUser.id == user_id, SysUser.deleted_at.is_(None)))
    if user is None:
        raise BusinessException("用户不存在", code=40401, status_code=404)

    # ── 近期检测记录 ──
    recent = db.scalars(
        select(DetRecord)
        .where(DetRecord.user_id == user.id)
        .order_by(DetRecord.created_at.desc())
        .limit(10)
    ).all()

    # ── 用户档案 ──
    profile = None
    if user.profile:
        profile = {
            "id": str(user.profile.id),
            "realName": user.profile.real_name,
            "gender": user.profile.gender,
            "birthday": user.profile.birthday.isoformat() if user.profile.birthday else None,
            "region": user.profile.region,
            "emergencyContact": user.profile.emergency_contact,
            "emergencyRelation": user.profile.emergency_relation,
            "createdAt": datetime_to_str(user.profile.created_at),
        }

    # ── 安全评分（最新一条） ──
    latest_score = db.scalar(
        select(SysUserSecurityScore)
        .where(SysUserSecurityScore.user_id == user.id)
        .order_by(SysUserSecurityScore.evaluated_at.desc())
        .limit(1)
    )
    security_score = None
    if latest_score:
        security_score = {
            "total": int(latest_score.total_score),
            "awareness": int(latest_score.awareness_score),
            "behavior": int(latest_score.behavior_score),
            "device": int(latest_score.device_score),
            "social": int(latest_score.social_score),
            "evaluatedAt": datetime_to_str(latest_score.evaluated_at),
        }

    # ── 风险时间线：近 12 个月按月聚合检测次数与最高风险等级 ──
    today = date.today()
    months_ago = today.replace(day=1)
    for _ in range(11):
        months_ago = months_ago.replace(day=1) - timedelta(days=1)
        months_ago = months_ago.replace(day=1)
    start_date = datetime.combine(months_ago, time.min)

    timeline_rows = db.execute(
        select(
            extract("year", DetRecord.created_at).label("yr"),
            extract("month", DetRecord.created_at).label("mo"),
            func.count(DetRecord.id).label("cnt"),
            func.max(case(
                (DetRecord.risk_level == "high", 3),
                (DetRecord.risk_level == "medium", 2),
                (DetRecord.risk_level == "low", 1),
                else_=0,
            )).label("max_risk"),
        )
        .where(DetRecord.user_id == user.id, DetRecord.created_at >= start_date)
        .group_by(text("yr, mo"))
        .order_by(text("yr DESC, mo DESC"))
    ).all()

    risk_level_map = {3: "high", 2: "medium", 1: "low", 0: "none"}
    risk_timeline = [
        {
            "month": f"{int(row.yr)}-{int(row.mo):02d}",
            "level": risk_level_map.get(int(row.max_risk or 0), "none"),
            "count": int(row.cnt),
        }
        for row in timeline_rows
    ]

    # ── 家庭守护（监护人关系） ──
    guardians: list[dict] = []
    # 从档案的紧急联系人构造
    if user.profile and user.profile.emergency_contact:
        guardians.append({
            "id": f"ec-{user.profile.id}",
            "guardianName": user.profile.real_name or user.nickname,
            "phone": user.profile.emergency_contact,
            "relation": user.profile.emergency_relation or "紧急联系人",
            "status": "bound",
            "boundAt": datetime_to_str(user.profile.created_at),
        })

    # ── 近期登录记录 ──
    login_logs = db.scalars(
        select(SysUserLoginLog)
        .where(SysUserLoginLog.user_id == user.id)
        .order_by(SysUserLoginLog.created_at.desc())
        .limit(20)
    ).all()

    return success(
        {
            "user": user_to_dict(user),
            "profile": profile,
            "recentDetections": [detection_to_dict(item) for item in recent],
            "securityScore": security_score,
            "riskTimeline": risk_timeline,
            "guardians": guardians,
            "loginLogs": [
                {
                    "id": str(log.id),
                    "loginType": log.login_type,
                    "ipAddress": log.ip_address,
                    "deviceInfo": log.device_info,
                    "success": bool(log.success),
                    "failReason": log.fail_reason,
                    "createdAt": datetime_to_str(log.created_at),
                }
                for log in login_logs
            ],
        },
        request_id=request.state.request_id,
    )


@router.put("/{user_id}", summary="修改用户状态或角色")
def update_user(
    request: Request,
    user_id: int,
    payload: UserStatusUpdateIn,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin")),
) -> dict:
    user = db.get(SysUser, user_id)
    if user is None or user.deleted_at is not None:
        raise BusinessException("用户不存在", code=40401, status_code=404)
    if payload.status is None and payload.role is None:
        raise BusinessException("请至少提交 status 或 role", code=40001, status_code=400)

    if payload.status is not None:
        user.status = payload.status
    if payload.role is not None:
        user.role = payload.role
    db.commit()
    db.refresh(user)
    return success({"user": user_to_dict(user)}, request_id=request.state.request_id)


@router.put("/{user_id}/status", summary="修改用户状态")
def update_user_status(
    request: Request,
    user_id: int,
    payload: UserStatusUpdateIn,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin")),
) -> dict:
    if payload.status is None:
        raise BusinessException("缺少 status", code=40001, status_code=400)
    return update_user(request, user_id, UserStatusUpdateIn(status=payload.status), db, admin)


@router.get("/{user_id}/detections", summary="用户历史检测记录")
def user_detections(
    request: Request,
    user_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    if db.get(SysUser, user_id) is None:
        raise BusinessException("用户不存在", code=40401, status_code=404)
    stmt = select(DetRecord).where(DetRecord.user_id == user_id).order_by(DetRecord.created_at.desc())
    rows, total = paginate(db, stmt, page, pageSize)
    return success(page_payload([detection_to_dict(row) for row in rows], total, page, pageSize), request_id=request.state.request_id)

