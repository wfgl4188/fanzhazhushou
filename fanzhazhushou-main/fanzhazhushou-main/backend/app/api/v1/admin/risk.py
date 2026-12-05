from datetime import date, datetime, time

from fastapi import APIRouter, Query, Request
from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import selectinload

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin
from app.api.v1.admin.utils import detection_to_dict, normalize_filter, page_payload, paginate
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import DetRecord
from app.schemas.admin import datetime_to_str

router = APIRouter(prefix="/admin/detections", tags=["管理后台-风险中心"])


@router.get("", summary="检测记录列表")
def list_detections(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    type: str | None = None,
    fraudType: str | None = None,
    riskLevel: str | None = None,
    status: str | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(DetRecord).options(selectinload(DetRecord.user), selectinload(DetRecord.reviewer)).order_by(DetRecord.id.desc())
    if type := normalize_filter(type):
        stmt = stmt.where(DetRecord.type == type)
    if fraud_type := normalize_filter(fraudType):
        stmt = stmt.where(DetRecord.fraud_type == fraud_type)
    if risk_level := normalize_filter(riskLevel):
        stmt = stmt.where(DetRecord.risk_level == risk_level)
    if status := normalize_filter(status):
        stmt = stmt.where(DetRecord.status == status)
    if keyword := normalize_filter(keyword):
        like = f"%{keyword}%"
        stmt = stmt.where(or_(DetRecord.content.like(like), DetRecord.reason.like(like), DetRecord.suggestion.like(like)))

    rows, total = paginate(db, stmt, page, pageSize)
    return success(page_payload([detection_to_dict(row) for row in rows], total, page, pageSize), request_id=request.state.request_id)


@router.get("/stats", summary="检测统计")
def detection_stats(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    today_start = datetime.combine(date.today(), time.min)
    row = db.execute(
        select(
            func.coalesce(func.sum(case((DetRecord.created_at >= today_start, 1), else_=0)), 0),
            func.coalesce(func.sum(case((DetRecord.risk_level == "high", 1), else_=0)), 0),
            func.coalesce(func.sum(case((DetRecord.status == "pending", 1), else_=0)), 0),
            func.coalesce(func.sum(case((DetRecord.status == "reviewed", 1), else_=0)), 0),
        )
    ).one()
    return success(
        {"today": int(row[0]), "highRisk": int(row[1]), "pending": int(row[2]), "reviewed": int(row[3])},
        request_id=request.state.request_id,
    )


@router.get("/{detection_id}", summary="风险详情")
def get_detection(request: Request, detection_id: int, db: DbSession, admin: CurrentAdmin) -> dict:
    record = db.scalar(
        select(DetRecord)
        .options(
            selectinload(DetRecord.user),
            selectinload(DetRecord.reviewer),
            selectinload(DetRecord.analysis_steps),
            selectinload(DetRecord.media_files),
        )
        .where(DetRecord.id == detection_id)
    )
    if record is None:
        raise BusinessException("检测记录不存在", code=40404, status_code=404)

    data = detection_to_dict(record)
    data["aiAnalysisSteps"] = [
        {
            "step": item.step_number,
            "name": item.step_name,
            "description": item.description,
            "result": item.result,
            "confidence": item.confidence,
            "status": item.status,
        }
        for item in sorted(record.analysis_steps, key=lambda item: item.step_number)
    ]
    data["mediaFiles"] = [
        {
            "id": str(item.id),
            "mediaType": item.media_type,
            "fileUrl": item.file_url,
            "fileSize": item.file_size,
            "duration": item.duration,
            "format": item.format,
            "metadata": item.media_metadata,
            "createdAt": datetime_to_str(item.created_at),
        }
        for item in record.media_files
    ]
    return success({"record": data}, request_id=request.state.request_id)


@router.get("/history/search", summary="查询历史检测记录")
def search_history(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    userId: int | None = None,
    keyword: str | None = None,
    riskLevel: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(DetRecord).options(selectinload(DetRecord.user), selectinload(DetRecord.reviewer)).order_by(DetRecord.created_at.desc())
    if userId is not None:
        stmt = stmt.where(DetRecord.user_id == userId)
    if risk_level := normalize_filter(riskLevel):
        stmt = stmt.where(DetRecord.risk_level == risk_level)
    if keyword := normalize_filter(keyword):
        like = f"%{keyword}%"
        stmt = stmt.where(or_(DetRecord.content.like(like), DetRecord.fraud_type.like(like), DetRecord.reason.like(like)))
    rows, total = paginate(db, stmt, page, pageSize)
    return success(page_payload([detection_to_dict(row) for row in rows], total, page, pageSize), request_id=request.state.request_id)


@router.put("/{detection_id}/review", summary="审核检测记录")
def review_detection(
    request: Request,
    detection_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    status: str = Query(pattern="^(reviewed|dismissed)$"),
    reviewNote: str | None = Query(default=None),
) -> dict:
    record = db.get(DetRecord, detection_id)
    if record is None:
        raise BusinessException("检测记录不存在", code=40404, status_code=404)
    record.status = status
    record.reviewer_admin_id = admin.id
    record.review_note = reviewNote
    record.reviewed_at = datetime.now()
    db.commit()
    return success(
        {"id": str(record.id), "status": record.status, "reviewedAt": record.reviewed_at.isoformat()},
        request_id=request.state.request_id,
    )
