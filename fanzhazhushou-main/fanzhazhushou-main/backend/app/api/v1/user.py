from fastapi import APIRouter, Query, Request
from sqlalchemy import func, select

from app.api.deps import CurrentUser, DbSession
from app.api.v1.app_utils import datetime_to_str, page_payload, paginate, user_to_dict
from app.core.responses import success
from app.models import AlertRecord, DetRecord, LearnUserProgress, SysUser, SysUserSecurityScore
from app.schemas.app import UserProfileUpdateIn, UserRoleUpdateIn
from app.services.quota import (
    DEFAULT_TEMPLATE,
    MAX_REPORT_COUNT,
    add_quota,
    normalize_templates,
    read_pool,
)

router = APIRouter(prefix="/user", tags=["小程序-用户"])

# 预警展示用枚举映射（口径见《真实业务接入计划.md》§9.7.5）
ALERT_RISK_LABEL = {"high": "高风险", "medium": "中风险", "low": "低风险", "none": "安全"}
ALERT_HANDLE_STATUS_LABEL = {"unread": "待处理", "read": "已读", "handled": "已处理"}
ALERT_SOURCE_LABEL = {"mp_weixin": "小程序", "android_app": "安卓App", "backend_job": "后台任务", "admin": "管理后台"}
ALERT_CHANNEL_LABEL = {"subscribe_msg": "订阅消息", "sms": "短信", "none": "无"}
ALERT_PUSH_STATUS_LABEL = {"pending": "待推送", "sent": "已发送", "failed": "发送失败", "skipped": "已跳过"}

# 前端 alert.vue 状态 Tab（pending/handled）→ alert_records.handle_status 枚举
ALERT_STATUS_GROUPS: dict[str, tuple[str, ...]] = {
    "pending": ("unread", "read"),
    "unread": ("unread",),
    "read": ("read",),
    "handled": ("handled",),
}
ALERT_RISK_LEVELS = ("high", "medium", "low", "none")
ALERT_PAGE_SIZE_MAX = 50


@router.get("/profile", summary="获取用户信息")
def profile(request: Request, db: DbSession, user: CurrentUser) -> dict:
    score = db.scalar(
        select(SysUserSecurityScore).where(SysUserSecurityScore.user_id == user.id).order_by(SysUserSecurityScore.evaluated_at.desc())
    )
    detection_count = db.scalar(select(func.count(DetRecord.id)).where(DetRecord.user_id == user.id)) or 0
    high_risk_count = db.scalar(
        select(func.count(DetRecord.id)).where(DetRecord.user_id == user.id, DetRecord.risk_level == "high")
    ) or 0
    learned_count = db.scalar(select(func.count(LearnUserProgress.id)).where(LearnUserProgress.user_id == user.id)) or 0

    scores = {
        "total": float(score.total_score) if score else 0,
        "awareness": float(score.awareness_score) if score else 0,
        "behavior": float(score.behavior_score) if score else 0,
        "device": float(score.device_score) if score else 0,
        "social": float(score.social_score) if score else 0,
    }
    stats = {"detectionCount": detection_count, "highRiskCount": high_risk_count, "learnedCount": learned_count}
    return success({"user": user_to_dict(user), "scores": scores, "stats": stats}, request_id=request.state.request_id)


@router.put("/profile", summary="更新用户资料")
def update_profile(payload: UserProfileUpdateIn, request: Request, db: DbSession, user: CurrentUser) -> dict:
    """小程序用户更新自己的昵称、邮箱、手机号、头像"""
    if payload.nickname is not None:
        user.nickname = payload.nickname
    if payload.email is not None:
        user.email = payload.email
    if payload.phone is not None:
        user.phone = payload.phone
    if payload.avatarUrl is not None:
        user.avatar_url = payload.avatarUrl
    db.commit()
    db.refresh(user)
    return success({"user": user_to_dict(user)}, request_id=request.state.request_id)


@router.put("/role", summary="切换用户角色")
def update_role(payload: UserRoleUpdateIn, request: Request, db: DbSession, user: CurrentUser) -> dict:
    """小程序用户切换角色：normal / elder / guardian"""
    user.role = payload.role
    db.commit()
    db.refresh(user)
    return success({"user": user_to_dict(user)}, request_id=request.state.request_id)


def _quota_payload(db, user_id: int) -> dict:
    """额度池对外结构：subscribeQuota（计划 §9.7.4）与 sub_msg_quota（api.js JSDoc §9.3）同源同值。"""
    pool = read_pool(db, user_id)
    pool.setdefault(DEFAULT_TEMPLATE, 0)
    return {"subscribeQuota": pool, "sub_msg_quota": pool}


def _alert_record_to_dict(record: AlertRecord, guardian_names: dict[int, str]) -> dict:
    risk_label = ALERT_RISK_LABEL.get(record.risk_level, record.risk_level)
    summary = record.content_summary or ""
    return {
        "id": str(record.id),
        "title": summary[:20] or f"{risk_label}预警",
        "type": "risk_alert",
        "riskLevel": record.risk_level,
        "riskLabel": risk_label,
        "contentPreview": summary,
        "summary": summary,
        "source": record.source,
        "sourceLabel": ALERT_SOURCE_LABEL.get(record.source, record.source),
        "channel": record.channel,
        "channelLabel": ALERT_CHANNEL_LABEL.get(record.channel, record.channel),
        "pushStatus": record.push_status,
        "pushStatusLabel": ALERT_PUSH_STATUS_LABEL.get(record.push_status, record.push_status),
        "handleStatus": record.handle_status,
        "status": record.handle_status,
        "statusLabel": ALERT_HANDLE_STATUS_LABEL.get(record.handle_status, record.handle_status),
        "detectRecordId": str(record.detect_record_id) if record.detect_record_id else None,
        "guardianId": str(record.guardian_id) if record.guardian_id else None,
        "guardianName": guardian_names.get(record.guardian_id, "") if record.guardian_id else "",
        "failReason": record.fail_reason or "",
        "createdAt": datetime_to_str(record.created_at),
        "pushedAt": datetime_to_str(record.pushed_at),
        "readAt": datetime_to_str(record.read_at),
    }


def _guardian_name_map(db, rows: list[AlertRecord]) -> dict[int, str]:
    ids = {row.guardian_id for row in rows if row.guardian_id}
    if not ids:
        return {}
    return {item.id: item.nickname for item in db.scalars(select(SysUser).where(SysUser.id.in_(ids)))}


@router.get("/subscribe-quota", summary="查询订阅消息额度池余量")
def get_subscribe_quota(request: Request, db: DbSession, user: CurrentUser) -> dict:
    """守护推送依赖的 subscribeMessage 额度池（落库 sys_users.extension.sub_msg_quota）。"""
    return success(_quota_payload(db, user.id), request_id=request.state.request_id)


@router.post("/subscribe-quota", summary="上报订阅消息授权额度（原子累加）")
async def report_subscribe_quota(request: Request, db: DbSession, user: CurrentUser) -> dict:
    """前端 requestSubscribeMessage 授权成功后上报，按授权成功的模板数累加额度。

    兼容 `["tmpl-a"]` / `{"templates": [...]}` / `{"tmplId": "accept"}` / `{"count": n}` 多种载荷；
    写入走单条 UPDATE JSON_MERGE_PATCH 原子累加（并发不超发）；无有效模板时按 0 处理，不改变额度。
    """
    try:
        body = await request.json()
    except Exception:
        body = None
    templates = normalize_templates(body)
    delta = min(len(templates), MAX_REPORT_COUNT)
    if delta > 0:
        add_quota(db, user.id, DEFAULT_TEMPLATE, delta)
    payload = _quota_payload(db, user.id)
    payload["added"] = delta
    return success(payload, request_id=request.state.request_id)


@router.get("/alerts", summary="我的预警列表（被守护人视角，数据源 alert_records）")
def my_alerts(
    request: Request,
    db: DbSession,
    user: CurrentUser,
    status: str | None = None,
    riskLevel: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=ALERT_PAGE_SIZE_MAX),
) -> dict:
    """被守护人本人的预警列表；非家人视角不读 guardian_alerts（两侧并存不混用）。

    status 支持前端 Tab 值 pending/handled，也兼容 alert_records 原生枚举 unread/read/handled。
    """
    stmt = select(AlertRecord).where(AlertRecord.user_id == user.id)
    group = ALERT_STATUS_GROUPS.get((status or "").strip().lower())
    if group:
        stmt = stmt.where(AlertRecord.handle_status.in_(group))
    if riskLevel and riskLevel in ALERT_RISK_LEVELS:
        stmt = stmt.where(AlertRecord.risk_level == riskLevel)
    stmt = stmt.order_by(AlertRecord.created_at.desc(), AlertRecord.id.desc())

    rows, total = paginate(db, stmt, page, pageSize)
    names = _guardian_name_map(db, rows)
    unread = db.scalar(
        select(func.count(AlertRecord.id)).where(
            AlertRecord.user_id == user.id, AlertRecord.handle_status == "unread"
        )
    ) or 0

    payload = page_payload([_alert_record_to_dict(row, names) for row in rows], total, page, pageSize)
    payload["unread"] = int(unread)
    return success(payload, request_id=request.state.request_id)
