from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.api.v1.app_utils import course_to_dict, page_payload, paginate, quiz_to_dict
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import CmsCourse, CmsQuiz, LearnUserProgress, LearnUserQuizRecord
from app.schemas.app import LearnProgressIn, QuizSubmitIn

router = APIRouter(prefix="/learn", tags=["小程序-学习"])


@router.get("/courses", summary="课程/题库列表")
def courses(
    request: Request,
    db: DbSession,
    user: CurrentUser,
    type: str | None = None,
    difficulty: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = (
        select(CmsCourse)
        .options(selectinload(CmsCourse.chapters), selectinload(CmsCourse.quizzes))
        .where(CmsCourse.status == "published")
        .order_by(CmsCourse.published_at.desc(), CmsCourse.id.desc())
    )
    if type and type != "all":
        stmt = stmt.where(CmsCourse.type == type)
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


@router.get("/courses/{course_id}/quizzes", summary="获取课程题目")
def course_quizzes(request: Request, course_id: int, db: DbSession, user: CurrentUser) -> dict:
    course = db.scalar(
        select(CmsCourse).options(selectinload(CmsCourse.quizzes)).where(CmsCourse.id == course_id, CmsCourse.status == "published")
    )
    if course is None:
        raise BusinessException("课程不存在", code=40420, status_code=404)
    records = db.scalars(
        select(LearnUserQuizRecord).where(LearnUserQuizRecord.user_id == user.id, LearnUserQuizRecord.course_id == course_id)
    ).all()
    user_records = [
        {
            "id": str(item.id),
            "quizId": str(item.quiz_id),
            "selectedIndex": item.selected_index,
            "isCorrect": bool(item.is_correct),
            "answeredAt": item.answered_at.isoformat() if item.answered_at else None,
        }
        for item in records
    ]
    return success(
        {"quizzes": [quiz_to_dict(item) for item in sorted(course.quizzes, key=lambda item: item.sort_order)], "userRecords": user_records},
        request_id=request.state.request_id,
    )


@router.post("/submit-quiz", summary="提交答题")
def submit_quiz(payload: QuizSubmitIn, request: Request, db: DbSession, user: CurrentUser) -> dict:
    quiz = db.get(CmsQuiz, payload.quizId)
    if quiz is None or quiz.course_id != payload.courseId:
        raise BusinessException("题目不存在", code=40421, status_code=404)
    if payload.selectedIndex >= len(quiz.options):
        raise BusinessException("selectedIndex 超出 options 范围", code=40020, status_code=400)

    is_correct = payload.selectedIndex == quiz.correct_index
    record = LearnUserQuizRecord(
        user_id=user.id,
        course_id=payload.courseId,
        quiz_id=payload.quizId,
        selected_index=payload.selectedIndex,
        is_correct=1 if is_correct else 0,
    )
    db.add(record)
    sync_quiz_progress(db, user.id, payload.courseId)
    db.commit()
    return success(
        {"isCorrect": is_correct, "explanation": quiz.explanation, "recordId": str(record.id)},
        request_id=request.state.request_id,
    )


@router.post("/courses/{course_id}/progress", summary="保存学习记录")
def save_progress(course_id: int, payload: LearnProgressIn, request: Request, db: DbSession, user: CurrentUser) -> dict:
    course = db.get(CmsCourse, course_id)
    if course is None:
        raise BusinessException("课程不存在", code=40420, status_code=404)
    progress = get_or_create_progress(db, user.id, course_id)
    total_chapters = payload.totalChapters if payload.totalChapters is not None else course.chapter_count
    completed_chapters = payload.completedChapters
    if completed_chapters is None:
        completed_chapters = progress.completed_chapters + 1 if payload.completed else progress.completed_chapters

    progress.total_chapters = total_chapters or progress.total_chapters or 0
    progress.completed_chapters = min(completed_chapters, progress.total_chapters) if progress.total_chapters else completed_chapters
    if payload.progress is not None:
        progress.progress = Decimal(str(payload.progress))
    elif progress.total_chapters:
        progress.progress = Decimal(str(round(progress.completed_chapters * 100 / progress.total_chapters, 2)))
    progress.last_study_at = datetime.now()
    if progress.progress >= 100:
        progress.completed_at = progress.completed_at or datetime.now()
    db.commit()
    db.refresh(progress)
    return success({"progress": progress_to_dict(progress)}, request_id=request.state.request_id)


@router.get("/progress", summary="查询学习进度")
def get_progress(request: Request, db: DbSession, user: CurrentUser) -> dict:
    progress_rows = db.scalars(select(LearnUserProgress).where(LearnUserProgress.user_id == user.id)).all()
    total_courses = db.scalar(select(func.count(CmsCourse.id)).where(CmsCourse.status == "published")) or 0
    completed_courses = sum(1 for item in progress_rows if item.completed_at is not None or item.progress >= 100)
    answered = db.scalar(select(func.count(LearnUserQuizRecord.id)).where(LearnUserQuizRecord.user_id == user.id)) or 0
    correct = db.scalar(
        select(func.count(LearnUserQuizRecord.id)).where(LearnUserQuizRecord.user_id == user.id, LearnUserQuizRecord.is_correct == 1)
    ) or 0
    quiz_accuracy = round(correct * 100 / answered, 2) if answered else 0
    return success(
        {
            "totalCourses": total_courses,
            "completedCourses": completed_courses,
            "quizAccuracy": quiz_accuracy,
            "answeredCount": answered,
            "list": [progress_to_dict(item) for item in progress_rows],
        },
        request_id=request.state.request_id,
    )


def get_or_create_progress(db: DbSession, user_id: int, course_id: int) -> LearnUserProgress:
    progress = db.scalar(select(LearnUserProgress).where(LearnUserProgress.user_id == user_id, LearnUserProgress.course_id == course_id))
    if progress is None:
        progress = LearnUserProgress(user_id=user_id, course_id=course_id)
        db.add(progress)
        db.flush()
    return progress


def sync_quiz_progress(db: DbSession, user_id: int, course_id: int) -> None:
    total = db.scalar(select(func.count(CmsQuiz.id)).where(CmsQuiz.course_id == course_id)) or 0
    answered = db.scalar(
        select(func.count(func.distinct(LearnUserQuizRecord.quiz_id))).where(
            LearnUserQuizRecord.user_id == user_id,
            LearnUserQuizRecord.course_id == course_id,
        )
    ) or 0
    progress = get_or_create_progress(db, user_id, course_id)
    progress.total_chapters = total
    progress.completed_chapters = answered
    progress.progress = Decimal(str(round(answered * 100 / total, 2))) if total else Decimal("0.00")
    progress.last_study_at = datetime.now()
    if total and answered >= total:
        progress.completed_at = progress.completed_at or datetime.now()


def progress_to_dict(progress: LearnUserProgress) -> dict:
    return {
        "id": str(progress.id),
        "courseId": str(progress.course_id),
        "progress": float(progress.progress),
        "completedChapters": progress.completed_chapters,
        "totalChapters": progress.total_chapters,
        "lastStudyAt": progress.last_study_at.isoformat() if progress.last_study_at else None,
        "completedAt": progress.completed_at.isoformat() if progress.completed_at else None,
    }
