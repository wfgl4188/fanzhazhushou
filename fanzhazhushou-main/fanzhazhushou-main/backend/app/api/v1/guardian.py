"""小程序 — 家庭守护 API"""

import time
from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, BackgroundTasks, Query, Request
from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.api.v1.app_utils import datetime_to_str, detection_to_dict, page_payload, paginate
from app.api.v1.detection import _normalize_gateway_result
from app.core.config import get_settings
from app.core.exceptions import BusinessException
from app.core.responses import fail, success
from app.models import (
    AiCallLog,
    AiDetectionTask,
    AiModel,
    DetRecord,
    GuardianAlert,
    GuardianRelation,
    SysUser,
    SysUserProfile,
    SysUserSecurityScore,
)
from app.schemas.app import GuardianAnalyzeIn, GuardianAlertHandleIn, GuardianBindIn, GuardianPermsUpdateIn, GuardianRespondIn
from app.services.ai.base import AIProviderError
from app.services.ai.provider import get_ai_provider
from app.services.guardian.alarm import maybe_raise_alarm

router = APIRouter(prefix="/guardian", tags=["小程序-家庭守护"])

# 关系映射（后端英文 → 前端中文）
RELATION_LABEL = {"parent": "父母", "spouse": "配偶", "child": "子女", "other": "其他"}


def _ward_info(relation: GuardianRelation, db) -> dict:
    """构建被守护人信息（含安全分 + 最新风险摘要）"""
    ward = relation.ward
    # 安全分
    score_row = db.scalar(
        select(SysUserSecurityScore)
        .where(SysUserSecurityScore.user_id == ward.id)
        .order_by(SysUserSecurityScore.evaluated_at.desc())
    )
    total_score = int(float(score_row.total_score)) if score_row else 100

    # 最新检测记录
    latest_det = db.scalar(
        select(DetRecord).where(DetRecord.user_id == ward.id).order_by(DetRecord.created_at.desc())
    )
    if latest_det and latest_det.risk_level == "high":
        status_text = "存在高风险提醒"
        status_level = "warning"
    elif latest_det and latest_det.risk_level == "medium":
        status_text = "存在风险提醒"
        status_level = "warning"
    else:
        status_text = "当前安全"
        status_level = "safe"

    # 该被守护人的最近检测记录（用于 FamilySafetyRecords 组件）
    recent_dets = db.scalars(
        select(DetRecord).where(DetRecord.user_id == ward.id).order_by(DetRecord.created_at.desc()).limit(5)
    ).all()
    records = []
    for det in recent_dets:
        type_map = {"text": "文本分析", "image": "图片分析", "audio": "音频分析", "video": "视频分析"}
        risk_map = {"high": "高风险", "medium": "中风险", "low": "低风险", "none": "安全"}
        records.append({
            "time": datetime_to_str(det.created_at) or "",
            "type": type_map.get(det.type, det.type or "未知"),
            "risk": risk_map.get(det.risk_level, det.risk_level or "未知"),
            "advice": det.suggestion or "暂无建议",
        })

    return {
        "id": str(ward.id),
        "relationId": str(relation.id),
        "name": ward.nickname or f"用户{str(ward.id)[-4:]}",
        "avatar": (ward.nickname or "用")[0],
        "status": status_text,
        "statusLevel": status_level,
        "score": total_score,
        "relation": relation.relation or "",
        "relationLabel": RELATION_LABEL.get(relation.relation, relation.relation or ""),
        "bindStatus": relation.status,  # pending / active / rejected
        "records": records,
    }


@router.post("/bind", summary="发起守护绑定")
def bind_ward(payload: GuardianBindIn, request: Request, db: DbSession, user: CurrentUser) -> dict:
    """监护人向被守护人发起绑定请求，创建 pending 状态的关系"""
    # 不能绑定自己
    if int(payload.wardId) == user.id:
        return fail(400, "不能绑定自己", request_id=request.state.request_id)

    # 检查被守护人是否存在
    ward = db.scalar(select(SysUser).where(SysUser.id == int(payload.wardId)))
    if not ward:
        return fail(404, "用户不存在", request_id=request.state.request_id)

    # 检查是否已有关系（任意方向，任意状态）
    existing = db.scalar(
        select(GuardianRelation).where(
            or_(
                (GuardianRelation.guardian_id == user.id) & (GuardianRelation.ward_id == int(payload.wardId)),
                (GuardianRelation.guardian_id == int(payload.wardId)) & (GuardianRelation.ward_id == user.id),
            )
        )
    )
    if existing:
        status_text = {"pending": "待确认", "active": "已绑定", "rejected": "已拒绝"}.get(existing.status, existing.status)
        return fail(409, f"已存在绑定关系（{status_text}），请勿重复发起", request_id=request.state.request_id)

    relation = GuardianRelation(
        guardian_id=user.id,
        ward_id=int(payload.wardId),
        relation=payload.relation or "other",
        status="pending",
    )
    db.add(relation)
    db.commit()
    db.refresh(relation)

    return success({"relationId": str(relation.id), "status": "pending"}, request_id=request.state.request_id)


@router.get("/relations", summary="查询守护关系")
def relations(request: Request, db: DbSession, user: CurrentUser) -> dict:
    """查询当前用户的所有守护关系（我守护的人 + 守护我的人）"""
    # 我守护的人（我是 guardian）
    wards_rows = db.scalars(
        select(GuardianRelation)
        .where(GuardianRelation.guardian_id == user.id)
        .order_by(GuardianRelation.created_at.desc())
    ).all()

    # 守护我的人（我是 ward）
    guardians_rows = db.scalars(
        select(GuardianRelation)
        .where(GuardianRelation.ward_id == user.id)
        .order_by(GuardianRelation.created_at.desc())
    ).all()

    wards = [_ward_info(r, db) for r in wards_rows]
    guardians = []
    for r in guardians_rows:
        g = r.guardian
        guardians.append({
            "id": str(g.id),
            "relationId": str(r.id),
            "name": g.nickname or f"用户{str(g.id)[-4:]}",
            "avatar": (g.nickname or "用")[0],
            "phone": g.phone or "",
            "relation": r.relation or "",
            "relationLabel": RELATION_LABEL.get(r.relation, r.relation or ""),
            "bindStatus": r.status,
        })

    # 待处理的绑定请求（我是 ward，且状态 pending）
    pending_requests = [g for g in guardians if g["bindStatus"] == "pending"]

    return success({
        "wards": wards,
        "guardians": guardians,
        "pendingRequests": pending_requests,
        "wardCount": len([w for w in wards if w["bindStatus"] == "active"]),
        "guardianCount": len([g for g in guardians if g["bindStatus"] == "active"]),
    }, request_id=request.state.request_id)


@router.put("/relations/{relation_id}/respond", summary="响应绑定请求")
def respond_relation(relation_id: int, payload: GuardianRespondIn, request: Request, db: DbSession, user: CurrentUser) -> dict:
    """被守护人接受或拒绝绑定请求"""
    relation = db.scalar(
        select(GuardianRelation).where(
            GuardianRelation.id == relation_id,
            GuardianRelation.ward_id == user.id,
        )
    )
    if not relation:
        return fail(404, "绑定请求不存在", request_id=request.state.request_id)

    if relation.status != "pending":
        return fail(409, "该请求已处理，无需重复操作", request_id=request.state.request_id)

    if payload.action == "accept":
        relation.status = "active"
    else:
        relation.status = "rejected"

    db.commit()
    return success({"relationId": str(relation.id), "status": relation.status}, request_id=request.state.request_id)


@router.delete("/relations/{relation_id}", summary="解除守护关系")
def remove_relation(relation_id: int, request: Request, db: DbSession, user: CurrentUser) -> dict:
    """解除守护关系（监护人或被守护人均可操作）"""
    relation = db.scalar(
        select(GuardianRelation).where(
            GuardianRelation.id == relation_id,
            or_(
                GuardianRelation.guardian_id == user.id,
                GuardianRelation.ward_id == user.id,
            ),
        )
    )
    if not relation:
        return fail(404, "绑定关系不存在", request_id=request.state.request_id)

    db.delete(relation)
    db.commit()
    return success({"deleted": True}, request_id=request.state.request_id)


# ─────────────── 智能守护一期：告警闭环 ───────────────

RISK_LABEL = {"high": "高风险", "medium": "中风险", "low": "低风险", "none": "安全"}
ALERT_STATUS_LABEL = {"new": "待处理", "read": "已读", "handled": "已处理", "ignored": "已忽略"}


def _alert_to_dict(alert: GuardianAlert, db) -> dict:
    """告警对外结构（监护人视角）。"""
    ward = db.get(SysUser, alert.ward_id)
    guardian = db.get(SysUser, alert.guardian_id)
    return {
        "id": str(alert.id),
        "relationId": str(alert.relation_id) if alert.relation_id else None,
        "wardId": str(alert.ward_id),
        "guardianId": str(alert.guardian_id),
        "wardName": ward.nickname if ward else f"用户{str(alert.ward_id)[-4:]}",
        "guardianName": guardian.nickname if guardian else f"用户{str(alert.guardian_id)[-4:]}",
        "riskLevel": alert.risk_level,
        "riskLabel": RISK_LABEL.get(alert.risk_level, alert.risk_level),
        "riskScore": float(alert.risk_score or 0),
        "fraudType": alert.fraud_type or "",
        "contentPreview": alert.content_preview or "",
        "status": alert.status,
        "statusLabel": ALERT_STATUS_LABEL.get(alert.status, alert.status),
        "notifyChannel": alert.notify_channel,
        "notifiedAt": datetime_to_str(alert.notified_at),
        "readAt": datetime_to_str(alert.read_at),
        "handledAt": datetime_to_str(alert.handled_at),
        "handleNote": alert.handle_note or "",
        "createdAt": datetime_to_str(alert.created_at),
    }


@router.get("/alerts", summary="告警列表（监护人视角）")
def alerts(
    request: Request,
    db: DbSession,
    user: CurrentUser,
    status: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = (
        select(GuardianAlert)
        .where(GuardianAlert.guardian_id == user.id)
        .order_by(GuardianAlert.created_at.desc())
    )
    if status and status != "all":
        stmt = stmt.where(GuardianAlert.status == status)
    rows, total = paginate(db, stmt, page, pageSize)
    unread = db.scalar(
        select(func.count(GuardianAlert.id)).where(
            GuardianAlert.guardian_id == user.id,
            GuardianAlert.status == "new",
        )
    )
    return success(
        page_payload([_alert_to_dict(a, db) for a in rows], total, page, pageSize)
        | {"unread": int(unread or 0)},
        request_id=request.state.request_id,
    )


@router.get("/alerts/{alert_id}", summary="告警详情")
def alert_detail(alert_id: int, request: Request, db: DbSession, user: CurrentUser) -> dict:
    alert = db.scalar(
        select(GuardianAlert)
        .options(selectinload(GuardianAlert.record))
        .where(GuardianAlert.id == alert_id, GuardianAlert.guardian_id == user.id)
    )
    if alert is None:
        raise BusinessException("告警不存在", code=40450, status_code=404)
    data = _alert_to_dict(alert, db)
    record = alert.record
    data["record"] = None
    if record is not None:
        data["record"] = {
            "id": str(record.id),
            "type": record.type,
            "content": record.content or "",
            "mediaUrl": record.media_url or "",
            "riskLevel": record.risk_level,
            "riskScore": float(record.risk_score or 0),
            "fraudType": record.fraud_type or "",
            "reason": record.reason or "",
            "suggestion": record.suggestion or "",
            "createdAt": datetime_to_str(record.created_at),
        }
    return success({"alert": data}, request_id=request.state.request_id)


@router.post("/alerts/{alert_id}/read", summary="标记告警已读")
def alert_read(alert_id: int, request: Request, db: DbSession, user: CurrentUser) -> dict:
    alert = db.scalar(
        select(GuardianAlert).where(
            GuardianAlert.id == alert_id,
            GuardianAlert.guardian_id == user.id,
        )
    )
    if alert is None:
        raise BusinessException("告警不存在", code=40450, status_code=404)
    if alert.status == "new":
        alert.status = "read"
        alert.read_at = datetime.now()
        db.commit()
    return success({"id": str(alert.id), "status": alert.status}, request_id=request.state.request_id)


@router.put("/alerts/{alert_id}/handle", summary="处理告警（处理/忽略）")
def alert_handle(
    alert_id: int,
    payload: GuardianAlertHandleIn,
    request: Request,
    db: DbSession,
    user: CurrentUser,
) -> dict:
    alert = db.scalar(
        select(GuardianAlert).where(
            GuardianAlert.id == alert_id,
            GuardianAlert.guardian_id == user.id,
        )
    )
    if alert is None:
        raise BusinessException("告警不存在", code=40450, status_code=404)
    alert.status = payload.action
    alert.handle_note = payload.note
    alert.handled_at = datetime.now()
    if alert.read_at is None:
        alert.read_at = datetime.now()
    db.commit()
    return success({"id": str(alert.id), "status": alert.status}, request_id=request.state.request_id)


@router.post("/alerts/{alert_id}/reanalyze", summary="告警内容一键再检测")
async def alert_reanalyze(
    alert_id: int,
    request: Request,
    db: DbSession,
    user: CurrentUser,
    background_tasks: BackgroundTasks,
) -> dict:
    alert = db.scalar(
        select(GuardianAlert)
        .options(selectinload(GuardianAlert.record))
        .where(GuardianAlert.id == alert_id, GuardianAlert.guardian_id == user.id)
    )
    if alert is None:
        raise BusinessException("告警不存在", code=40450, status_code=404)
    if alert.record is None or not alert.record.content:
        raise BusinessException("该告警无可再分析的文本内容", code=40050, status_code=400)
    result = await _run_text_detection(
        db, user_id=alert.ward_id, content=alert.record.content,
        request_id=request.state.request_id, background=background_tasks,
        source="reanalyze",
    )
    return success({"detection": result}, request_id=request.state.request_id)


@router.post("/analyze", summary="转发/粘贴聊天片段快速分析（一期输入端）")
async def analyze(
    payload: GuardianAnalyzeIn,
    request: Request,
    db: DbSession,
    user: CurrentUser,
    background_tasks: BackgroundTasks,
) -> dict:
    result = await _run_text_detection(
        db, user_id=user.id, content=payload.content,
        request_id=request.state.request_id, background=background_tasks,
        source=payload.source or "manual",
    )
    return success({"detection": result}, request_id=request.state.request_id)


@router.get("/perms", summary="查询守护授权")
def get_perms(request: Request, db: DbSession, user: CurrentUser) -> dict:
    profile = db.scalar(select(SysUserProfile).where(SysUserProfile.user_id == user.id))
    return success({"guardianPerms": (profile.guardian_perms or {}) if profile else {}}, request_id=request.state.request_id)


@router.put("/perms", summary="更新守护授权")
def update_perms(payload: GuardianPermsUpdateIn, request: Request, db: DbSession, user: CurrentUser) -> dict:
    allowed_keys = {"auto_analyze_chat", "auto_capture_sms"}
    allowed = {k: bool(v) for k, v in payload.guardian_perms.items() if k in allowed_keys}
    profile = db.scalar(select(SysUserProfile).where(SysUserProfile.user_id == user.id))
    if profile is None:
        profile = SysUserProfile(user_id=user.id, guardian_perms={})
        db.add(profile)
    profile.guardian_perms = allowed
    db.commit()
    return success({"guardianPerms": allowed}, request_id=request.state.request_id)


async def _run_text_detection(
    db,
    user_id: int,
    content: str,
    request_id: str,
    background: BackgroundTasks,
    source: str | None = None,
) -> dict:
    """文本检测主链路：建 record+task → 同步调本地模型 → 落库 → 守护告警 hook。

    与 /detection/submit 的文本分支共用同一模型网关链路，确保告警判定统一。
    """
    model = db.scalar(
        select(AiModel)
        .where(AiModel.type == "text", AiModel.status.in_(["online", "degraded"]))
        .order_by(AiModel.status.asc(), AiModel.id.desc())
        .limit(1)
    )
    user = db.get(SysUser, user_id)
    record = DetRecord(
        user_id=user_id,
        type="text",
        content=content,
        risk_level="none",
        risk_score="0.00",
        status="pending",
        model_id=model.id if model else None,
        model_name=model.name if model else None,
        extension={"guardian": True, "source": source or "manual"},
    )
    db.add(record)
    db.flush()

    task = None
    if model is not None:
        task = AiDetectionTask(
            detection_id=record.id,
            model_id=model.id,
            type="text",
            input_preview=content[:1024],
            status="running",
            started_at=datetime.now(),
        )
        db.add(task)
    if user is not None:
        user.total_detections = (user.total_detections or 0) + 1
    db.flush()

    ai_request = {
        "task_id": task.id if task else None,
        "record_id": record.id,
        "user_id": user_id,
        "input_type": "text",
        "content": content,
        "metadata": {"source": source or "manual"},
        "model": {"id": model.id, "name": model.name, "version": model.version, "provider": model.provider}
        if model
        else None,
    }
    started = time.perf_counter()
    ai_result = None
    error_msg = None
    try:
        ai_result = await get_ai_provider().detect(ai_request)
    except AIProviderError as exc:
        error_msg = str(exc)
    except Exception as exc:
        error_msg = f"{type(exc).__name__}: {exc}"
    latency = int((time.perf_counter() - started) * 1000)

    model_name = model.name if model else "unknown"
    if ai_result is not None:
        normalized = _normalize_gateway_result(ai_result)
        record.risk_level = normalized["risk_level"]
        record.risk_score = Decimal(str(normalized["score"])).quantize(Decimal("0.01"))
        record.fraud_type = normalized["category"]
        record.reason = normalized["analysis"]
        record.suggestion = normalized["suggestion"]
        record.status = "completed"
        if task is not None:
            task.status = "completed"
            task.risk_level = record.risk_level
            task.risk_score = record.risk_score
            task.fraud_type = record.fraud_type
            task.result = normalized
            task.completed_at = datetime.now()
        db.add(
            AiCallLog(
                model_id=model.id if model else None,
                task_id=task.id if task else None,
                model_name=model_name,
                type="text",
                caller="api_guardian_analyze",
                latency=latency,
                success=1,
                request_data=ai_request,
                response_data=normalized,
            )
        )
    else:
        record.status = "failed"
        if task is not None:
            task.status = "failed"
            task.error_message = error_msg
            task.completed_at = datetime.now()
        db.add(
            AiCallLog(
                model_id=model.id if model else None,
                task_id=task.id if task else None,
                model_name=model_name,
                type="text",
                caller="api_guardian_analyze",
                latency=latency,
                success=0,
                error_message=error_msg,
                request_data=ai_request,
            )
        )

    db.commit()
    db.refresh(record)
    if record.status == "completed" and record.risk_level in {"high", "medium"}:
        try:
            maybe_raise_alarm(db, user_id, record, background=background)
        except Exception:
            pass
    return detection_to_dict(record)
