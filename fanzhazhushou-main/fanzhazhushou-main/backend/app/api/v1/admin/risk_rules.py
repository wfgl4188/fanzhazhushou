"""管理后台 — 风险规则 & 举报管理"""
from datetime import datetime

from fastapi import APIRouter, Query, Request
from sqlalchemy import select

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin
from app.api.v1.admin.utils import normalize_filter, page_payload, paginate
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import ReportRecord, RiskRule

router = APIRouter(prefix="/admin", tags=["管理后台-风险规则与举报"])


# ============================================================
# 风险规则
# ============================================================

@router.get("/risk-rules", summary="风险规则列表")
def list_risk_rules(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    fraudType: str | None = None,
    status: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(RiskRule).order_by(RiskRule.id.desc())
    if ft := normalize_filter(fraudType):
        stmt = stmt.where(RiskRule.fraud_type == ft)
    if s := normalize_filter(status):
        stmt = stmt.where(RiskRule.status == s)
    rows, total = paginate(db, stmt, page, pageSize)
    return success(
        page_payload(
            [
                {
                    "id": str(r.id),
                    "name": r.name,
                    "type": r.type,
                    "fraudType": r.fraud_type,
                    "riskLevel": r.risk_level,
                    "keywords": r.keywords,
                    "description": r.description,
                    "status": r.status,
                    "createdAt": r.created_at.isoformat() if r.created_at else None,
                    "updatedAt": r.updated_at.isoformat() if r.updated_at else None,
                }
                for r in rows
            ],
            total,
            page,
            pageSize,
        ),
        request_id=request.state.request_id,
    )


@router.post("/risk-rules", summary="创建风险规则")
def create_risk_rule(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    name: str = Query(),
    type: str = Query(default="text"),
    fraudType: str = Query(),
    riskLevel: str = Query(default="medium"),
    keywords: str | None = Query(default=None, description="JSON数组字符串"),
    description: str | None = Query(default=None),
    status: str = Query(default="active"),
) -> dict:
    import json as _json
    kw_list = _json.loads(keywords) if keywords else []
    rule = RiskRule(
        name=name,
        type=type,
        fraud_type=fraudType,
        risk_level=riskLevel,
        keywords=kw_list,
        description=description or None,
        status=status,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return success(
        {
            "id": str(rule.id), "name": rule.name, "type": rule.type,
            "fraudType": rule.fraud_type, "riskLevel": rule.risk_level,
            "keywords": rule.keywords, "description": rule.description,
            "status": rule.status,
            "createdAt": rule.created_at.isoformat() if rule.created_at else None,
        },
        request_id=request.state.request_id,
    )


@router.put("/risk-rules/{rule_id}", summary="更新风险规则状态")
def update_risk_rule(
    request: Request,
    rule_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    status: str = Query(pattern="^(active|disabled)$"),
) -> dict:
    rule = db.get(RiskRule, rule_id)
    if rule is None:
        raise BusinessException("风险规则不存在", code=40409, status_code=404)
    rule.status = status
    db.commit()
    return success({"id": str(rule.id), "status": rule.status}, request_id=request.state.request_id)


@router.put("/risk-rules/{rule_id}/full", summary="完整更新风险规则")
def update_risk_rule_full(
    request: Request,
    rule_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    name: str | None = None,
    type: str | None = None,
    fraudType: str | None = None,
    riskLevel: str | None = None,
    keywords: str | None = Query(default=None, description="JSON数组字符串"),
    description: str | None = None,
    status: str | None = None,
) -> dict:
    import json as _json
    rule = db.get(RiskRule, rule_id)
    if rule is None:
        raise BusinessException("风险规则不存在", code=40409, status_code=404)
    if name is not None:
        rule.name = name
    if type is not None:
        rule.type = type
    if fraudType is not None:
        rule.fraud_type = fraudType
    if riskLevel is not None:
        rule.risk_level = riskLevel
    if keywords is not None:
        rule.keywords = _json.loads(keywords)
    if description is not None:
        rule.description = description
    if status is not None:
        rule.status = status
    db.commit()
    db.refresh(rule)
    return success(
        {
            "id": str(rule.id), "name": rule.name, "type": rule.type,
            "fraudType": rule.fraud_type, "riskLevel": rule.risk_level,
            "keywords": rule.keywords, "description": rule.description,
            "status": rule.status,
            "updatedAt": rule.updated_at.isoformat() if rule.updated_at else None,
        },
        request_id=request.state.request_id,
    )


@router.delete("/risk-rules/{rule_id}", summary="删除风险规则")
def delete_risk_rule(request: Request, rule_id: int, db: DbSession, admin: CurrentAdmin) -> dict:
    rule = db.get(RiskRule, rule_id)
    if rule is None:
        raise BusinessException("风险规则不存在", code=40409, status_code=404)
    db.delete(rule)
    db.commit()
    return success(None, "已删除", request_id=request.state.request_id)


# ============================================================
# 举报管理
# ============================================================

@router.get("/reports", summary="举报列表")
def list_reports(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    status: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(ReportRecord).order_by(ReportRecord.id.desc())
    if s := normalize_filter(status):
        stmt = stmt.where(ReportRecord.status == s)
    rows, total = paginate(db, stmt, page, pageSize)
    return success(
        page_payload(
            [
                {
                    "id": str(r.id),
                    "reporterId": str(r.reporter_id) if r.reporter_id else None,
                    "targetType": r.target_type,
                    "targetId": r.target_id,
                    "reason": r.reason,
                    "detail": r.detail,
                    "status": r.status,
                    "handlerId": str(r.handler_id) if r.handler_id else None,
                    "handleNote": r.handle_note,
                    "createdAt": r.created_at.isoformat() if r.created_at else None,
                    "handledAt": r.handled_at.isoformat() if r.handled_at else None,
                }
                for r in rows
            ],
            total,
            page,
            pageSize,
        ),
        request_id=request.state.request_id,
    )


@router.put("/reports/{report_id}", summary="处理举报")
def handle_report(
    request: Request,
    report_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    status: str = Query(pattern="^(reviewed|dismissed)$"),
    handleNote: str | None = Query(default=None),
) -> dict:
    report = db.get(ReportRecord, report_id)
    if report is None:
        raise BusinessException("举报记录不存在", code=40410, status_code=404)
    report.status = status
    report.handler_id = admin.id
    report.handle_note = handleNote
    report.handled_at = datetime.now()
    db.commit()
    return success({"id": str(report.id), "status": report.status, "handledAt": report.handled_at.isoformat()}, request_id=request.state.request_id)
