"""后台管理 — 守护告警管理（智能守护一期）"""

from datetime import datetime

from fastapi import APIRouter, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.api.deps import DbSession
from app.api.v1.app_utils import datetime_to_str, page_payload, paginate
from app.api.v1.guardian import RISK_LABEL, ALERT_STATUS_LABEL
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import GuardianAlert, SysUser

router = APIRouter(prefix="/admin/alerts", tags=["管理后台-守护告警"])


def _admin_alert_to_dict(alert: GuardianAlert, db) -> dict:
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


@router.get("", summary="告警列表")
def list_alerts(
    request: Request,
    db: DbSession,
    status: str | None = None,
    riskLevel: str | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(GuardianAlert).order_by(GuardianAlert.created_at.desc())
    if status and status != "all":
        stmt = stmt.where(GuardianAlert.status == status)
    if riskLevel and riskLevel != "all":
        stmt = stmt.where(GuardianAlert.risk_level == riskLevel)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            GuardianAlert.content_preview.like(like)
            | GuardianAlert.fraud_type.like(like)
        )
    rows, total = paginate(db, stmt, page, pageSize)
    stats = {
        "total": int(db.scalar(select(func.count(GuardianAlert.id))) or 0),
        "new": int(db.scalar(select(func.count(GuardianAlert.id)).where(GuardianAlert.status == "new")) or 0),
        "handled": int(db.scalar(select(func.count(GuardianAlert.id)).where(GuardianAlert.status == "handled")) or 0),
    }
    return success(
        page_payload([_admin_alert_to_dict(a, db) for a in rows], total, page, pageSize)
        | {"stats": stats},
        request_id=request.state.request_id,
    )


@router.get("/{alert_id}", summary="告警详情")
def get_alert(alert_id: int, request: Request, db: DbSession) -> dict:
    alert = db.scalar(
        select(GuardianAlert)
        .options(selectinload(GuardianAlert.record))
        .where(GuardianAlert.id == alert_id)
    )
    if alert is None:
        raise BusinessException("告警不存在", code=40450, status_code=404)
    data = _admin_alert_to_dict(alert, db)
    if alert.record is not None:
        data["record"] = {
            "id": str(alert.record.id),
            "type": alert.record.type,
            "content": alert.record.content or "",
            "mediaUrl": alert.record.media_url or "",
            "reason": alert.record.reason or "",
            "suggestion": alert.record.suggestion or "",
            "createdAt": datetime_to_str(alert.record.created_at),
        }
    else:
        data["record"] = None
    return success({"alert": data}, request_id=request.state.request_id)


@router.put("/{alert_id}/handle", summary="后台处理告警")
def handle_alert(alert_id: int, payload: dict, request: Request, db: DbSession) -> dict:
    action = payload.get("action")
    if action not in {"handled", "ignored"}:
        raise BusinessException("action 仅支持 handled/ignored", code=40051, status_code=400)
    alert = db.scalar(select(GuardianAlert).where(GuardianAlert.id == alert_id))
    if alert is None:
        raise BusinessException("告警不存在", code=40450, status_code=404)
    alert.status = action
    alert.handle_note = payload.get("note") or ""
    alert.handled_at = datetime.now()
    if alert.read_at is None:
        alert.read_at = datetime.now()
    db.commit()
    return success({"id": str(alert.id), "status": alert.status}, request_id=request.state.request_id)


@router.delete("/{alert_id}", summary="删除告警")
def delete_alert(alert_id: int, request: Request, db: DbSession) -> dict:
    alert = db.scalar(select(GuardianAlert).where(GuardianAlert.id == alert_id))
    if alert is None:
        raise BusinessException("告警不存在", code=40450, status_code=404)
    db.delete(alert)
    db.commit()
    return success({"deleted": True}, request_id=request.state.request_id)
