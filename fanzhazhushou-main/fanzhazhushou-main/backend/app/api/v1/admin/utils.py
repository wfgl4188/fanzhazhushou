from decimal import Decimal
from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models import CmsContent, CmsQuiz, DetRecord, SysAdminUser, SysUser
from app.schemas.admin import datetime_to_str


def normalize_filter(value: str | None) -> str | None:
    if value in {None, "", "all"}:
        return None
    return value


def page_payload(items: list[Any], total: int, page: int, page_size: int) -> dict[str, Any]:
    return {"list": items, "total": total, "page": page, "pageSize": page_size}


def paginate(db: Session, stmt: Select, page: int, page_size: int) -> tuple[list[Any], int]:
    total_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
    total = db.scalar(total_stmt) or 0
    rows = db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all()
    return list(rows), int(total)


def admin_to_dict(admin: SysAdminUser) -> dict[str, Any]:
    return {
        "id": str(admin.id),
        "username": admin.username,
        "nickname": admin.nickname,
        "avatar": admin.avatar_url or "",
        "role": admin.role,
        "status": admin.status,
        "lastLoginAt": datetime_to_str(admin.last_login_at),
        "createdAt": datetime_to_str(admin.created_at),
    }


def user_to_dict(user: SysUser) -> dict[str, Any]:
    return {
        "id": str(user.id),
        "nickName": user.nickname,
        "avatarUrl": user.avatar_url or "",
        "role": user.role,
        "phone": user.phone,
        "riskLevel": user.risk_level,
        "totalDetections": user.total_detections,
        "status": user.status,
        "lastActiveAt": datetime_to_str(user.last_active_at),
        "registeredAt": datetime_to_str(user.registered_at),
    }


def content_to_dict(content: CmsContent, include_body: bool = False) -> dict[str, Any]:
    data = {
        "id": str(content.id),
        "title": content.title,
        "type": content.type,
        "category": content.category,
        "summary": content.summary,
        "cover": content.cover_url,
        "status": content.status,
        "viewCount": content.view_count,
        "publishedAt": datetime_to_str(content.published_at),
        "createdAt": datetime_to_str(content.created_at),
    }
    if include_body:
        data["content"] = content.content
    return data


def quiz_to_dict(quiz: CmsQuiz) -> dict[str, Any]:
    return {
        "id": str(quiz.id),
        "courseId": str(quiz.course_id),
        "question": quiz.question,
        "options": quiz.options,
        "correctIndex": quiz.correct_index,
        "explanation": quiz.explanation,
        "sortOrder": quiz.sort_order,
        "createdAt": datetime_to_str(quiz.created_at),
    }


def detection_to_dict(record: DetRecord) -> dict[str, Any]:
    reviewer = record.reviewer.nickname if record.reviewer else None
    return {
        "id": str(record.id),
        "userId": str(record.user_id),
        "userName": record.user.nickname if record.user else "",
        "type": record.type,
        "content": record.content,
        "thumbnail": record.thumbnail_url,
        "riskLevel": record.risk_level,
        "riskScore": record.risk_score or Decimal("0.00"),
        "fraudType": record.fraud_type,
        "fraudTypeConfidence": record.fraud_type_confidence,
        "reason": record.reason,
        "suggestion": record.suggestion,
        "status": record.status,
        "modelName": record.model_name,
        "reviewer": reviewer,
        "reviewNote": record.review_note,
        "createdAt": datetime_to_str(record.created_at),
        "reviewedAt": datetime_to_str(record.reviewed_at),
    }
