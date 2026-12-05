from decimal import Decimal
from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models import CmsContent, CmsCourse, CmsCourseChapter, CmsQuiz, DetRecord, LearnUserProgress, SysUser
from app.schemas.admin import datetime_to_str


def page_payload(items: list[Any], total: int, page: int, page_size: int) -> dict[str, Any]:
    return {"list": items, "total": total, "page": page, "pageSize": page_size}


def paginate(db: Session, stmt: Select, page: int, page_size: int) -> tuple[list[Any], int]:
    total_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
    total = db.scalar(total_stmt) or 0
    rows = db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all()
    return list(rows), int(total)


def user_to_dict(user: SysUser) -> dict[str, Any]:
    return {
        "id": str(user.id),
        "nickname": user.nickname,
        "nickName": user.nickname,
        "avatarUrl": user.avatar_url or "",
        "phone": user.phone,
        "email": user.email,
        "role": user.role,
        "riskLevel": user.risk_level,
        "totalDetections": user.total_detections,
        "status": user.status,
        "lastActiveAt": datetime_to_str(user.last_active_at),
        "registeredAt": datetime_to_str(user.registered_at),
    }


def article_to_dict(article: CmsContent, include_body: bool = False) -> dict[str, Any]:
    data = {
        "id": str(article.id),
        "title": article.title,
        "type": article.type,
        "category": article.category,
        "summary": article.summary,
        "coverUrl": article.cover_url,
        "thumb": article.cover_url,
        "viewCount": article.view_count,
        "publishedAt": datetime_to_str(article.published_at),
        "createdAt": datetime_to_str(article.created_at),
        "time": datetime_to_str(article.published_at or article.created_at),
        "source": "AI反诈助手",
    }
    if include_body:
        data["content"] = article.content
    return data


def quiz_to_dict(quiz: CmsQuiz, expose_answer: bool = False) -> dict[str, Any]:
    data = {
        "id": str(quiz.id),
        "courseId": str(quiz.course_id),
        "question": quiz.question,
        "options": quiz.options,
        "sortOrder": quiz.sort_order,
        "createdAt": datetime_to_str(quiz.created_at),
    }
    if expose_answer:
        data["correctIndex"] = quiz.correct_index
        data["explanation"] = quiz.explanation
    return data


def chapter_to_dict(chapter: CmsCourseChapter) -> dict[str, Any]:
    return {
        "id": str(chapter.id),
        "title": chapter.title,
        "content": chapter.content,
        "order": chapter.sort_order,
        "createdAt": datetime_to_str(chapter.created_at),
    }


def course_to_dict(course: CmsCourse, progress: LearnUserProgress | None = None, include_children: bool = False) -> dict[str, Any]:
    data = {
        "id": str(course.id),
        "title": course.title,
        "type": course.type,
        "difficulty": course.difficulty,
        "description": course.description,
        "cover": course.cover_url,
        "coverUrl": course.cover_url,
        "tags": course.tags or [],
        "status": course.status,
        "studentCount": course.student_count,
        "chapterCount": course.chapter_count,
        "quizCount": course.quiz_count,
        "publishedAt": datetime_to_str(course.published_at),
        "createdAt": datetime_to_str(course.created_at),
        "progress": float(progress.progress) if progress else 0,
    }
    if include_children:
        data["chapters"] = [chapter_to_dict(item) for item in sorted(course.chapters, key=lambda item: item.sort_order)]
        data["quizzes"] = [quiz_to_dict(item) for item in sorted(course.quizzes, key=lambda item: item.sort_order)]
    return data


def detection_to_dict(record: DetRecord) -> dict[str, Any]:
    return {
        "id": str(record.id),
        "type": record.type,
        "content": record.content,
        "mediaUrl": record.media_url,
        "thumbnailUrl": record.thumbnail_url,
        "riskLevel": record.risk_level,
        "riskScore": record.risk_score or Decimal("0.00"),
        "fraudType": record.fraud_type,
        "fraudTypeConfidence": record.fraud_type_confidence,
        "reason": record.reason,
        "suggestion": record.suggestion,
        "status": record.status,
        "modelName": record.model_name,
        "createdAt": datetime_to_str(record.created_at),
        "updatedAt": datetime_to_str(record.updated_at),
    }
