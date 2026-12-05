from datetime import datetime

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import or_, select

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin, require_roles
from app.api.v1.admin.utils import content_to_dict, normalize_filter, page_payload, paginate, quiz_to_dict
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import CmsContent, CmsCourse, CmsQuiz, SysAdminUser
from app.schemas.admin import ContentCreateIn, ContentUpdateIn, QuizCreateIn

router = APIRouter(prefix="/admin", tags=["管理后台-内容运营"])


@router.get("/contents", summary="内容列表")
def list_contents(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    type: str | None = None,
    category: str | None = None,
    status: str | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(CmsContent).where(CmsContent.deleted_at.is_(None)).order_by(CmsContent.id.desc())
    if type := normalize_filter(type):
        stmt = stmt.where(CmsContent.type == type)
    if category := normalize_filter(category):
        stmt = stmt.where(CmsContent.category == category)
    if status := normalize_filter(status):
        stmt = stmt.where(CmsContent.status == status)
    if keyword := normalize_filter(keyword):
        like = f"%{keyword}%"
        stmt = stmt.where(or_(CmsContent.title.like(like), CmsContent.summary.like(like), CmsContent.content.like(like)))
    rows, total = paginate(db, stmt, page, pageSize)
    return success(page_payload([content_to_dict(row) for row in rows], total, page, pageSize), request_id=request.state.request_id)


@router.get("/contents/{content_id}", summary="内容详情")
def get_content(request: Request, content_id: int, db: DbSession, admin: CurrentAdmin) -> dict:
    content = db.get(CmsContent, content_id)
    if content is None or content.deleted_at is not None:
        raise BusinessException("内容不存在", code=40402, status_code=404)
    return success({"content": content_to_dict(content, include_body=True)}, request_id=request.state.request_id)


@router.post("/contents", summary="发布文章/创建内容")
def create_content(
    request: Request,
    payload: ContentCreateIn,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin", "operator")),
) -> dict:
    now = datetime.now()
    content = CmsContent(
        title=payload.title,
        type=payload.type,
        category=payload.category,
        summary=payload.summary,
        content=payload.content,
        cover_url=payload.coverUrl,
        status=payload.status,
        published_at=now if payload.status == "published" else None,
        created_by=admin.id,
    )
    db.add(content)
    db.commit()
    db.refresh(content)
    return success({"content": content_to_dict(content, include_body=True)}, request_id=request.state.request_id)


@router.put("/contents/{content_id}", summary="修改文章/内容")
def update_content(
    request: Request,
    content_id: int,
    payload: ContentUpdateIn,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin", "operator")),
) -> dict:
    content = db.get(CmsContent, content_id)
    if content is None or content.deleted_at is not None:
        raise BusinessException("内容不存在", code=40402, status_code=404)

    update_data = payload.model_dump(exclude_unset=True)
    if "coverUrl" in update_data:
        content.cover_url = update_data.pop("coverUrl")
    for key, value in update_data.items():
        setattr(content, key, value)
    if payload.status == "published" and content.published_at is None:
        content.published_at = datetime.now()

    db.commit()
    db.refresh(content)
    return success({"content": content_to_dict(content, include_body=True)}, request_id=request.state.request_id)


@router.delete("/contents/{content_id}", summary="删除文章/内容")
def delete_content(
    request: Request,
    content_id: int,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin", "operator")),
) -> dict:
    content = db.get(CmsContent, content_id)
    if content is None or content.deleted_at is not None:
        raise BusinessException("内容不存在", code=40402, status_code=404)
    content.deleted_at = datetime.now()
    db.commit()
    return success({"success": True}, request_id=request.state.request_id)


@router.post("/contents/{content_id}/publish", summary="发布内容")
def publish_content(
    request: Request,
    content_id: int,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin", "operator")),
) -> dict:
    content = db.get(CmsContent, content_id)
    if content is None or content.deleted_at is not None:
        raise BusinessException("内容不存在", code=40402, status_code=404)
    content.status = "published"
    content.published_at = content.published_at or datetime.now()
    db.commit()
    db.refresh(content)
    return success({"content": content_to_dict(content, include_body=True)}, request_id=request.state.request_id)


@router.post("/contents/{content_id}/archive", summary="下架内容")
def archive_content(
    request: Request,
    content_id: int,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin", "operator")),
) -> dict:
    content = db.get(CmsContent, content_id)
    if content is None or content.deleted_at is not None:
        raise BusinessException("内容不存在", code=40402, status_code=404)
    content.status = "archived"
    db.commit()
    db.refresh(content)
    return success({"content": content_to_dict(content, include_body=True)}, request_id=request.state.request_id)


@router.post("/quizzes", summary="发布题库题目")
def create_quiz(
    request: Request,
    payload: QuizCreateIn,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin", "operator")),
) -> dict:
    if payload.correctIndex >= len(payload.options):
        raise BusinessException("correctIndex 超出 options 范围", code=40002, status_code=400)
    course = db.get(CmsCourse, payload.courseId)
    if course is None:
        raise BusinessException("课程不存在，无法发布题目", code=40403, status_code=404)

    quiz = CmsQuiz(
        course_id=payload.courseId,
        question=payload.question,
        options=payload.options,
        correct_index=payload.correctIndex,
        explanation=payload.explanation,
        sort_order=payload.sortOrder,
    )
    course.quiz_count = (course.quiz_count or 0) + 1
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return success({"quiz": quiz_to_dict(quiz)}, request_id=request.state.request_id)


@router.post("/courses/{course_id}/quizzes", summary="按课程发布题库题目")
def create_course_quiz(
    request: Request,
    course_id: int,
    payload: QuizCreateIn,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin", "operator")),
) -> dict:
    payload.courseId = course_id
    return create_quiz(request, payload, db, admin)


# ── 题库管理 (管理员) ──

@router.get("/quizzes", summary="题库列表")
def list_quizzes(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
    courseId: str | None = Query(default=None),
    keyword: str | None = Query(default=None),
) -> dict:
    stmt = select(CmsQuiz)
    if courseId:
        stmt = stmt.where(CmsQuiz.course_id == int(courseId))
    if keyword:
        stmt = stmt.where(CmsQuiz.question.contains(keyword))
    stmt = stmt.order_by(CmsQuiz.created_at.desc())
    rows, total = paginate(db, stmt, page, pageSize)
    return success(page_payload([quiz_to_dict(q) for q in rows], total, page, pageSize), request_id=request.state.request_id)


@router.get("/quizzes/{quiz_id}", summary="题目详情")
def get_quiz(request: Request, quiz_id: int, db: DbSession, admin: CurrentAdmin) -> dict:
    quiz = db.get(CmsQuiz, quiz_id)
    if quiz is None:
        raise BusinessException("题目不存在", code=40403, status_code=404)
    return success({"quiz": quiz_to_dict(quiz)}, request_id=request.state.request_id)


@router.put("/quizzes/{quiz_id}", summary="更新题目")
def update_quiz(
    request: Request,
    quiz_id: int,
    payload: QuizCreateIn,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin", "operator")),
) -> dict:
    quiz = db.get(CmsQuiz, quiz_id)
    if quiz is None:
        raise BusinessException("题目不存在", code=40403, status_code=404)
    if payload.correctIndex >= len(payload.options):
        raise BusinessException("correctIndex 超出 options 范围", code=40002, status_code=400)

    quiz.question = payload.question
    quiz.options = payload.options
    quiz.correct_index = payload.correctIndex
    quiz.explanation = payload.explanation
    if payload.sortOrder is not None:
        quiz.sort_order = payload.sortOrder
    db.commit()
    db.refresh(quiz)
    return success({"quiz": quiz_to_dict(quiz)}, request_id=request.state.request_id)


@router.delete("/quizzes/{quiz_id}", summary="删除题目")
def delete_quiz(
    request: Request,
    quiz_id: int,
    db: DbSession,
    admin: SysAdminUser = Depends(require_roles("super_admin", "admin")),
) -> dict:
    quiz = db.get(CmsQuiz, quiz_id)
    if quiz is None:
        raise BusinessException("题目不存在", code=40403, status_code=404)
    # 更新关联课程 quiz_count
    course = db.get(CmsCourse, quiz.course_id) if quiz.course_id else None
    if course and (course.quiz_count or 0) > 0:
        course.quiz_count = (course.quiz_count or 1) - 1
    db.delete(quiz)
    db.commit()
    return success(None, "已删除", request_id=request.state.request_id)
