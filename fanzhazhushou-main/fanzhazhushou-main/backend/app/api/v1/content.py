from fastapi import APIRouter, Query, Request
from sqlalchemy import or_, select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.api.v1.app_utils import article_to_dict, course_to_dict, page_payload, paginate
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import CmsContent, CmsCourse, LearnUserProgress

router = APIRouter(prefix="/content", tags=["小程序-内容"])


@router.get("/articles", summary="获取文章列表")
def articles(
    request: Request,
    db: DbSession,
    type: str | None = None,
    category: str | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = (
        select(CmsContent)
        .where(CmsContent.status == "published", CmsContent.deleted_at.is_(None))
        .order_by(CmsContent.published_at.desc(), CmsContent.id.desc())
    )
    if type and type != "all":
        stmt = stmt.where(CmsContent.type == type)
    if category and category != "all":
        stmt = stmt.where(CmsContent.category == category)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(or_(CmsContent.title.like(like), CmsContent.summary.like(like), CmsContent.content.like(like)))
    rows, total = paginate(db, stmt, page, pageSize)
    return success(page_payload([article_to_dict(item) for item in rows], total, page, pageSize), request_id=request.state.request_id)


@router.get("/articles/{article_id}", summary="获取文章详情")
def article_detail(request: Request, article_id: int, db: DbSession) -> dict:
    article = db.get(CmsContent, article_id)
    if article is None or article.deleted_at is not None or article.status != "published":
        raise BusinessException("文章不存在", code=40410, status_code=404)
    article.view_count = (article.view_count or 0) + 1
    db.commit()
    db.refresh(article)
    return success({"article": article_to_dict(article, include_body=True)}, request_id=request.state.request_id)


@router.get("/quizzes", summary="获取题库列表")
def quiz_courses(
    request: Request,
    db: DbSession,
    user: CurrentUser,
    difficulty: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = (
        select(CmsCourse)
        .options(selectinload(CmsCourse.quizzes))
        .where(CmsCourse.type == "quiz", CmsCourse.status == "published")
        .order_by(CmsCourse.published_at.desc(), CmsCourse.id.desc())
    )
    if difficulty and difficulty != "all":
        stmt = stmt.where(CmsCourse.difficulty == difficulty)
    rows, total = paginate(db, stmt, page, pageSize)
    progress_map = {
        item.course_id: item
        for item in db.scalars(select(LearnUserProgress).where(LearnUserProgress.user_id == user.id)).all()
    }
    return success(
        page_payload([course_to_dict(item, progress_map.get(item.id), include_children=True) for item in rows], total, page, pageSize),
        request_id=request.state.request_id,
    )
