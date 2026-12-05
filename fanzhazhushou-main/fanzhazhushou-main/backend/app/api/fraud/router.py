from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Query, Request
from sqlalchemy import select

from app.api.deps import DbSession
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import AlertRecord, FraudDevice, FraudMessage, GuardianAlert, GuardianRelation, SysUser
from app.schemas.fraud import (
    AlertItemOut,
    AlertReportIn,
    CheckMessageIn,
    CheckMessageOut,
    DeviceBindIn,
    DeviceBindOut,
    MessageRecordOut,
)
from app.services.ai.base import AIProviderError
from app.services.ai.provider import get_ai_provider

# 采集端 API：挂载在 /api/fraud 前缀下（不含 /api/v1），供 Android APK（com.fanzha.app）直连。
# APK baseUrl = http://<host>:8001，无登录态，禁止复用依赖 CurrentUser 的 /api/v1 链路。
router = APIRouter(prefix="/fraud", tags=["采集端API"])


def _normalize_gateway_result(result: dict) -> dict:
    """与 /api/ai/detect、/api/v1/detection 同一规范化结构。"""
    risk_level = str(result.get("risk_level") or "none")
    if risk_level not in {"high", "medium", "low", "none"}:
        risk_level = "none"
    score = float(result.get("score") or 0)
    score = min(max(score, 0), 100)
    return {
        "risk_level": risk_level,
        "score": score,
        "category": str(result.get("category") or "unclassified")[:64],
        "analysis": str(result.get("analysis") or ""),
        "suggestion": str(result.get("suggestion") or ""),
        "raw": result.get("raw", result),
    }


def _extract_hit_rules(normalized: dict) -> list[str]:
    """从网关文本检测结果中提取命中的规则列表（文本模型 pipeline.raw.rule_hits）。"""
    raw = normalized.get("raw") or {}
    if isinstance(raw, dict):
        if raw.get("rule_hits"):
            return [str(x) for x in raw["rule_hits"]]
        inner = raw.get("raw")
        if isinstance(inner, dict) and inner.get("rule_hits"):
            return [str(x) for x in inner["rule_hits"]]
    return []


@router.post("/message/check", summary="APK 采集端消息检测")
async def message_check(payload: CheckMessageIn, db: DbSession) -> dict:
    """提交短信/微信文本 → 本地文本检测模型链路 → 落库 → 扁平返回 CheckResponse。"""
    ai_request = {
        "record_id": None,
        "user_id": None,
        "input_type": "text",
        "content": payload.content,
        "metadata": {"input_type": "text", "source": payload.source},
        "model": None,
    }
    try:
        ai_result = await get_ai_provider().detect(ai_request)
    except AIProviderError as exc:
        raise BusinessException("AI服务调用失败", code=50240, status_code=502) from exc

    normalized = _normalize_gateway_result(ai_result)
    hit_rules = _extract_hit_rules(normalized)

    try:
        rec = FraudMessage(
            device_id=None,  # CheckRequest 契约不含 device_id，采集记录暂以空关联
            source=payload.source,
            sender=payload.sender,
            content=payload.content,
            client_ts=payload.timestamp,
            risk_level=normalized["risk_level"],
            risk_score=Decimal(str(normalized["score"])).quantize(Decimal("0.01")),
            reason=normalized["analysis"],
            hit_rules=hit_rules,
        )
        db.add(rec)
        db.commit()
    except Exception as exc:  # 落库失败不阻断检测结果返回，但记录错误
        db.rollback()
        raise BusinessException(f"采集记录落库失败: {exc}", code=50030, status_code=500) from exc

    # 扁平返回，严格匹配 APK CheckResponse（APK Gson 直接解析整个响应体，无统一解包）
    return CheckMessageOut(
        risk_level=normalized["risk_level"],
        risk_score=normalized["score"],
        reason=normalized["analysis"] or "",
        hit_rules=hit_rules,
    ).model_dump()


@router.get("/records", summary="查询采集端检测记录")
def records(
    request: Request,
    db: DbSession,
    device_id: str | None = Query(default=None, description="按采集设备筛选"),
    limit: int = Query(default=50, ge=1, le=200),
) -> dict:
    stmt = select(FraudMessage).order_by(FraudMessage.created_at.desc(), FraudMessage.id.desc())
    if device_id:
        stmt = stmt.where(FraudMessage.device_id == device_id)
    rows = db.scalars(stmt.limit(limit)).all()

    def _out(row: FraudMessage) -> MessageRecordOut:
        hit_rules = row.hit_rules or []
        return MessageRecordOut(
            id=row.id,
            device_id=row.device_id,
            source=row.source,
            sender=row.sender,
            content=row.content,
            timestamp=row.client_ts,
            risk_level=row.risk_level,
            risk_score=float(row.risk_score or 0),
            reason=row.reason,
            hit_rules=[str(x) for x in hit_rules],
            created_at=row.created_at,
        )

    items = [o.model_dump() for o in (_out(r) for r in rows)]
    return success({"items": items, "total": len(items)}, request_id=request.state.request_id)


# 风险等级过滤映射：min_risk → 允许的等级集合
_RISK_FILTER = {
    "high": ("high",),
    "medium": ("high", "medium"),
    "low": ("high", "medium", "low"),
}


def _split_reason(reason: str | None) -> tuple[str | None, str | None]:
    """fraud_messages.reason 以「诈骗类型｜处置建议」格式存储（避免改动既有表结构）。"""
    if not reason:
        return None, None
    if "｜" in reason:
        fraud_type, suggestion = reason.split("｜", 1)
        return fraud_type or None, suggestion or None
    return None, reason


@router.post("/alert/report", summary="主动监控预警上报（演示/测试端）")
def alert_report(payload: AlertReportIn, request: Request, db: DbSession) -> dict:
    """接收演示端/测试端已完成检测的预警事件，落库 fraud_messages 供小程序轮询。

    中/高风险预警额外分发到站内预警链路：
    - guardian_alerts：监护人的「风险提醒 / 家人预警」列表；
    - alert_records：被守护人本人的「我的预警」站内消息中心。
    """
    reason = "｜".join(part for part in [payload.fraud_type, payload.suggestion] if part)
    rec = FraudMessage(
        device_id=None,
        source=payload.source,
        sender=payload.sender or "主动监控",
        content=payload.content,
        client_ts=payload.timestamp,
        risk_level=payload.risk_level,
        risk_score=Decimal(str(payload.risk_score)).quantize(Decimal("0.01")),
        reason=reason or None,
        hit_rules=[str(x) for x in payload.hit_rules],
    )
    db.add(rec)

    # 中/高风险 → 分发到站内预警链路（演示口径：覆盖所有可能登录的账号）
    if payload.risk_level in ("high", "medium"):
        relations = db.scalars(
            select(GuardianRelation).where(GuardianRelation.status == "active")
        ).all()
        # 演示环境被守护人代表：优先取 active 关系中的 ward，兜底任取一普通用户
        demo_ward_ids = list({rel.ward_id for rel in relations})

        # 1) guardian_alerts：所有 role=guardian 用户（含未绑定关系的，如演示切换账号）
        guardians = db.scalars(select(SysUser).where(SysUser.role == "guardian")).all()
        for g in guardians:
            ward_id = next((rel.ward_id for rel in relations if rel.guardian_id == g.id), None)
            if ward_id is None:
                ward_id = demo_ward_ids[0] if demo_ward_ids else g.id
            db.add(
                GuardianAlert(
                    relation_id=next((rel.id for rel in relations if rel.guardian_id == g.id), None),
                    guardian_id=g.id,
                    ward_id=ward_id,
                    risk_level=payload.risk_level,
                    risk_score=Decimal(str(payload.risk_score)).quantize(Decimal("0.01")),
                    fraud_type=payload.fraud_type,
                    content_preview=(payload.content or "")[:512] or None,
                    status="new",
                    notified_at=datetime.now(),
                )
            )
        # 1b) active 守护关系中非 guardian 角色的监护人（关系存在但角色未标 guardian）也补一份
        for rel in relations:
            if not any(g.id == rel.guardian_id for g in guardians):
                db.add(
                    GuardianAlert(
                        relation_id=rel.id,
                        guardian_id=rel.guardian_id,
                        ward_id=rel.ward_id,
                        risk_level=payload.risk_level,
                        risk_score=Decimal(str(payload.risk_score)).quantize(Decimal("0.01")),
                        fraud_type=payload.fraud_type,
                        content_preview=(payload.content or "")[:512] or None,
                        status="new",
                        notified_at=datetime.now(),
                    )
                )

        # 2) alert_records：所有用户（演示口径，任何账号登录「我的预警」都可见）
        all_users = db.scalars(select(SysUser.id)).all()
        for uid in all_users:
            db.add(
                AlertRecord(
                    user_id=uid,
                    guardian_id=None,
                    risk_level=payload.risk_level,
                    source="backend_job",
                    content_summary=(payload.content or "")[:255] or None,
                    channel="none",
                    push_status="sent",
                    handle_status="unread",
                    pushed_at=datetime.now(),
                )
            )

    db.commit()
    db.refresh(rec)
    return success({"id": rec.id, "created_at": rec.created_at}, request_id=request.state.request_id)


@router.get("/alert/latest", summary="拉取最新主动预警（小程序轮询）")
def alert_latest(
    request: Request,
    db: DbSession,
    after_id: int = Query(default=0, ge=0, description="游标：只返回 id 大于该值的预警；传 0 表示仅初始化游标"),
    min_risk: str = Query(default="medium", description="最低风险等级 high/medium/low"),
    limit: int = Query(default=10, ge=1, le=50),
) -> dict:
    levels = _RISK_FILTER.get(min_risk, _RISK_FILTER["medium"])

    # after_id=0：首次调用仅返回当前最大 id 作为游标，避免把历史预警全部弹给小程序
    if after_id == 0:
        stmt = (
            select(FraudMessage.id)
            .where(FraudMessage.risk_level.in_(levels))
            .order_by(FraudMessage.id.desc())
            .limit(1)
        )
        current_max = db.scalar(stmt) or 0
        return success({"items": [], "max_id": current_max}, request_id=request.state.request_id)

    stmt = (
        select(FraudMessage)
        .where(FraudMessage.id > after_id, FraudMessage.risk_level.in_(levels))
        .order_by(FraudMessage.id.asc())
        .limit(limit)
    )
    rows = db.scalars(stmt).all()

    items = []
    for row in rows:
        fraud_type, suggestion = _split_reason(row.reason)
        items.append(
            AlertItemOut(
                id=row.id,
                source=row.source,
                sender=row.sender,
                content=row.content,
                risk_level=row.risk_level,
                risk_score=float(row.risk_score or 0),
                fraud_type=fraud_type,
                suggestion=suggestion,
                hit_rules=[str(x) for x in (row.hit_rules or [])],
                created_at=row.created_at,
            ).model_dump()
        )
    max_id = items[-1]["id"] if items else after_id
    return success({"items": items, "max_id": max_id}, request_id=request.state.request_id)


@router.post("/device/bind", summary="绑定采集端设备")
async def device_bind(payload: DeviceBindIn, request: Request, db: DbSession) -> dict:
    device = db.scalar(select(FraudDevice).where(FraudDevice.device_id == payload.device_id))
    if device is None:
        device = FraudDevice(device_id=payload.device_id, name=payload.name)
        db.add(device)
    elif payload.name and device.name != payload.name:
        device.name = payload.name
    db.commit()
    db.refresh(device)
    return success(
        DeviceBindOut(device_id=device.device_id, name=device.name).model_dump(),
        request_id=request.state.request_id,
    )
