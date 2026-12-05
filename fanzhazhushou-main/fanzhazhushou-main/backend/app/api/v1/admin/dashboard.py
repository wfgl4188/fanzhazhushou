from datetime import date, timedelta

from fastapi import APIRouter, Query, Request
from sqlalchemy import case, func, select

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin
from app.core.responses import success
from app.models import AiModel, CmsContent, CmsQuiz, DetRecord, SysUser

router = APIRouter(prefix="/admin/dashboard", tags=["管理后台-Dashboard"])


@router.get("/stats", summary="Dashboard 核心指标")
def stats(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    user_row = db.execute(
        select(
            func.count(SysUser.id),
            func.coalesce(func.sum(case((SysUser.status == "active", 1), else_=0)), 0),
            func.coalesce(func.sum(case((SysUser.status == "restricted", 1), else_=0)), 0),
        ).where(SysUser.deleted_at.is_(None))
    ).one()

    detection_row = db.execute(
        select(
            func.count(DetRecord.id),
            func.coalesce(func.sum(case((DetRecord.risk_level == "high", 1), else_=0)), 0),
            func.coalesce(func.sum(case((DetRecord.status == "pending", 1), else_=0)), 0),
        )
    ).one()

    content_row = db.execute(
        select(
            func.count(CmsContent.id),
            func.coalesce(func.sum(case((CmsContent.status == "published", 1), else_=0)), 0),
        ).where(CmsContent.deleted_at.is_(None))
    ).one()

    total_quizzes = db.scalar(select(func.count(CmsQuiz.id))) or 0

    return success(
        {
            "totalUsers": int(user_row[0]),
            "activeUsers": int(user_row[1]),
            "restrictedUsers": int(user_row[2]),
            "totalDetections": int(detection_row[0]),
            "highRiskDetections": int(detection_row[1]),
            "pendingDetections": int(detection_row[2]),
            "totalContents": int(content_row[0]),
            "publishedContents": int(content_row[1]),
            "totalQuizzes": int(total_quizzes),
        },
        request_id=request.state.request_id,
    )


@router.get("/trends", summary="Dashboard 趋势统计")
def trends(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    range: str = Query(default="30d", pattern="^(7d|30d|90d)$"),
) -> dict:
    days = int(range.removesuffix("d"))
    today = date.today()
    start_date = today - timedelta(days=days - 1)

    users = dict(
        db.execute(
            select(func.date(SysUser.registered_at), func.count(SysUser.id))
            .where(SysUser.registered_at >= start_date)
            .group_by(func.date(SysUser.registered_at))
        ).all()
    )
    detections = {
        row[0]: {"detections": int(row[1]), "highRisk": int(row[2])}
        for row in db.execute(
            select(
                func.date(DetRecord.created_at),
                func.count(DetRecord.id),
                func.coalesce(func.sum(case((DetRecord.risk_level == "high", 1), else_=0)), 0),
            )
            .where(DetRecord.created_at >= start_date)
            .group_by(func.date(DetRecord.created_at))
        ).all()
    }
    contents = dict(
        db.execute(
            select(func.date(CmsContent.created_at), func.count(CmsContent.id))
            .where(CmsContent.created_at >= start_date, CmsContent.deleted_at.is_(None))
            .group_by(func.date(CmsContent.created_at))
        ).all()
    )

    items = []
    for offset in range_days(days):
        current = start_date + timedelta(days=offset)
        detection_item = detections.get(current, {"detections": 0, "highRisk": 0})
        items.append(
            {
                "date": current.isoformat(),
                "newUsers": int(users.get(current, 0)),
                "detections": detection_item["detections"],
                "highRisk": detection_item["highRisk"],
                "contents": int(contents.get(current, 0)),
            }
        )

    return success({"list": items}, request_id=request.state.request_id)


@router.get("/fraud-ranking", summary="诈骗类型排行")
def fraud_ranking(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    limit: int = Query(default=10, ge=1, le=50),
) -> dict:
    rows = db.execute(
        select(DetRecord.fraud_type, func.count(DetRecord.id))
        .where(DetRecord.fraud_type.isnot(None))
        .group_by(DetRecord.fraud_type)
        .order_by(func.count(DetRecord.id).desc())
        .limit(limit)
    ).all()
    return success(
        {"list": [{"name": row[0], "count": int(row[1])} for row in rows]},
        request_id=request.state.request_id,
    )


def range_days(days: int) -> range:
    return range(days)
