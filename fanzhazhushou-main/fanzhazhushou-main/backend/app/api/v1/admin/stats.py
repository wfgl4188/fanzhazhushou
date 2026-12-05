"""管理后台 — 数据分析：用户 / 风险 / AI / 学习 统计聚合"""
from datetime import date, datetime, time, timedelta

from fastapi import APIRouter, Query, Request
from sqlalchemy import case, func, select, text

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin
from app.core.responses import success
from app.models import (
    AiCallLog,
    AiModel,
    CmsContent,
    CmsCourse,
    CmsQuiz,
    DetRecord,
    LearnUserProgress,
    LearnUserQuizRecord,
    SysUser,
    SysUserLoginLog,
    SysUserProfile,
    SysUserSecurityScore,
)

router = APIRouter(prefix="/admin/stats", tags=["管理后台-数据分析"])


def _parse_range(range_str: str) -> int:
    return int(range_str.removesuffix("d"))


# ============================================================
# 用户分析
# ============================================================

@router.get("/users/overview", summary="用户分析概览")
def user_overview(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    total = db.scalar(select(func.count(SysUser.id)).where(SysUser.deleted_at.is_(None))) or 0
    today_start = datetime.combine(date.today(), time.min)
    new_today = db.scalar(
        select(func.count(SysUser.id)).where(SysUser.registered_at >= today_start, SysUser.deleted_at.is_(None))
    ) or 0

    role_rows = db.execute(
        select(SysUser.role, func.count(SysUser.id))
        .where(SysUser.deleted_at.is_(None))
        .group_by(SysUser.role)
    ).all()

    risk_rows = db.execute(
        select(SysUser.risk_level, func.count(SysUser.id))
        .where(SysUser.deleted_at.is_(None))
        .group_by(SysUser.risk_level)
    ).all()

    region_rows = db.execute(
        select(SysUserProfile.region, func.count(SysUserProfile.id))
        .where(SysUserProfile.region.isnot(None))
        .group_by(SysUserProfile.region)
        .order_by(func.count(SysUserProfile.id).desc())
        .limit(10)
    ).all()

    return success(
        {
            "totalUsers": int(total),
            "newUsersToday": int(new_today),
            "roleDistribution": {row[0]: int(row[1]) for row in role_rows},
            "riskLevelDistribution": {row[0]: int(row[1]) for row in risk_rows},
            "regionTop10": [{"region": row[0], "count": int(row[1])} for row in region_rows],
        },
        request_id=request.state.request_id,
    )


@router.get("/users/trends", summary="用户增长趋势")
def user_trends(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    days_range: str = Query(default="30d", alias="range", pattern="^(7d|30d|90d)$"),
) -> dict:
    days = _parse_range(days_range)
    today = date.today()
    start = today - timedelta(days=days - 1)
    rows = dict(
        db.execute(
            select(func.date(SysUser.registered_at), func.count(SysUser.id))
            .where(SysUser.registered_at >= start, SysUser.deleted_at.is_(None))
            .group_by(func.date(SysUser.registered_at))
        ).all()
    )
    items = [
        {"date": (start + timedelta(days=i)).isoformat(), "count": int(rows.get(start + timedelta(days=i), 0))}
        for i in range(days)
    ]
    return success({"list": items}, request_id=request.state.request_id)


@router.get("/users/age-groups", summary="用户年龄分布")
def user_age_groups(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    today = date.today()
    rows = db.execute(
        select(
            case(
                (SysUserProfile.birthday.is_(None), "unknown"),
                (
                    func.timestampdiff(text("YEAR"), SysUserProfile.birthday, today) < 18,
                    "under_18",
                ),
                (
                    func.timestampdiff(text("YEAR"), SysUserProfile.birthday, today).between(18, 25),
                    "18_25",
                ),
                (
                    func.timestampdiff(text("YEAR"), SysUserProfile.birthday, today).between(26, 35),
                    "26_35",
                ),
                (
                    func.timestampdiff(text("YEAR"), SysUserProfile.birthday, today).between(36, 45),
                    "36_45",
                ),
                (
                    func.timestampdiff(text("YEAR"), SysUserProfile.birthday, today).between(46, 55),
                    "46_55",
                ),
                (
                    func.timestampdiff(text("YEAR"), SysUserProfile.birthday, today).between(56, 65),
                    "56_65",
                ),
                else_="over_65",
            ).label("age_group"),
            func.count(SysUserProfile.id),
        ).group_by(text("age_group"))
    ).all()

    label_map = {
        "unknown": "未知",
        "under_18": "18岁以下",
        "18_25": "18-25岁",
        "26_35": "26-35岁",
        "36_45": "36-45岁",
        "46_55": "46-55岁",
        "56_65": "56-65岁",
        "over_65": "65岁以上",
    }
    order = ["under_18", "18_25", "26_35", "36_45", "46_55", "56_65", "over_65", "unknown"]

    order_index = {key: index for index, key in enumerate(order)}
    items = [
        {"group": label_map.get(row[0], row[0]), "count": int(row[1]), "sort": order_index.get(row[0], 99)}
        for row in rows
    ]
    items.sort(key=lambda x: x["sort"])

    total = sum(i["count"] for i in items) or 1
    for i in items:
        i["percentage"] = round(i["count"] * 100 / total, 1)
        i.pop("sort", None)

    return success({"list": items}, request_id=request.state.request_id)


@router.get("/users/hourly", summary="用户活跃时段分布")
def user_hourly(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    rows = {
        int(row[0]): int(row[1])
        for row in db.execute(
            select(func.hour(SysUserLoginLog.created_at), func.count(SysUserLoginLog.id))
            .where(SysUserLoginLog.created_at >= func.date_sub(func.current_date(), text("INTERVAL 90 DAY")))
            .group_by(func.hour(SysUserLoginLog.created_at))
        ).all()
    }
    items = [
        {"hour": f"{h:02d}:00", "count": rows.get(h, 0)}
        for h in range(24)
    ]
    return success({"list": items}, request_id=request.state.request_id)


# ── 用户画像补充 ──

@router.get("/users/security-scores", summary="用户安全评分分布")
def user_security_scores(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    rows = db.execute(
        select(
            case(
                (SysUserSecurityScore.total_score.between(0, 20), "0-20"),
                (SysUserSecurityScore.total_score.between(20, 40), "21-40"),
                (SysUserSecurityScore.total_score.between(40, 60), "41-60"),
                (SysUserSecurityScore.total_score.between(60, 80), "61-80"),
                else_="81-100",
            ).label("bucket"),
            func.count(SysUserSecurityScore.id),
        ).group_by(text("bucket"))
    ).all()

    order = ["0-20", "21-40", "41-60", "61-80", "81-100"]
    bucket_map = {row[0]: int(row[1]) for row in rows}
    items = [{"range": b, "count": bucket_map.get(b, 0)} for b in order]
    return success({"list": items}, request_id=request.state.request_id)


@router.get("/users/monthly-active", summary="月度活跃与检测用户")
def user_monthly_active(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    today = date.today()
    start = today.replace(day=1)
    for _ in range(5):
        start = (start - timedelta(days=1)).replace(day=1)

    items = []
    cursor = start
    for _ in range(6):
        nxt = (cursor.replace(day=28) + timedelta(days=5)).replace(day=1)

        new_users = db.scalar(
            select(func.count(SysUser.id)).where(
                SysUser.registered_at >= cursor,
                SysUser.registered_at < nxt,
                SysUser.deleted_at.is_(None),
            )
        ) or 0

        active_users = db.scalar(
            select(func.count(func.distinct(SysUserLoginLog.user_id))).where(
                SysUserLoginLog.created_at >= cursor,
                SysUserLoginLog.created_at < nxt,
            )
        ) or 0

        detection_users = db.scalar(
            select(func.count(func.distinct(DetRecord.user_id))).where(
                DetRecord.created_at >= cursor,
                DetRecord.created_at < nxt,
            )
        ) or 0

        items.append({
            "month": f"{cursor.year}-{cursor.month:02d}",
            "newUsers": int(new_users),
            "activeUsers": int(active_users),
            "detectionUsers": int(detection_users),
        })
        cursor = nxt

    return success({"list": items}, request_id=request.state.request_id)


# ============================================================
# 风险分析
# ============================================================

@router.get("/risks/overview", summary="风险分析概览")
def risk_overview(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    total = db.scalar(select(func.count(DetRecord.id))) or 0
    high_count = db.scalar(select(func.count(DetRecord.id)).where(DetRecord.risk_level == "high")) or 0
    pending_count = db.scalar(select(func.count(DetRecord.id)).where(DetRecord.status == "pending")) or 0

    level_rows = db.execute(
        select(DetRecord.risk_level, func.count(DetRecord.id)).group_by(DetRecord.risk_level)
    ).all()

    fraud_rows = db.execute(
        select(DetRecord.fraud_type, func.count(DetRecord.id))
        .where(DetRecord.fraud_type.isnot(None))
        .group_by(DetRecord.fraud_type)
        .order_by(func.count(DetRecord.id).desc())
        .limit(10)
    ).all()

    type_rows = db.execute(
        select(DetRecord.type, func.count(DetRecord.id)).group_by(DetRecord.type)
    ).all()

    return success(
        {
            "total": int(total),
            "highRisk": int(high_count),
            "pending": int(pending_count),
            "levelDistribution": {row[0]: int(row[1]) for row in level_rows},
            "fraudTypeTop10": [{"name": row[0], "count": int(row[1])} for row in fraud_rows],
            "typeDistribution": {row[0]: int(row[1]) for row in type_rows},
        },
        request_id=request.state.request_id,
    )


@router.get("/risks/trends", summary="风险趋势")
def risk_trends(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    days_range: str = Query(default="30d", alias="range", pattern="^(7d|30d|90d)$"),
) -> dict:
    days = _parse_range(days_range)
    today = date.today()
    start = today - timedelta(days=days - 1)
    rows = {
        row[0]: {"total": int(row[1]), "highRisk": int(row[2])}
        for row in db.execute(
            select(
                func.date(DetRecord.created_at),
                func.count(DetRecord.id),
                func.coalesce(func.sum(case((DetRecord.risk_level == "high", 1), else_=0)), 0),
            )
            .where(DetRecord.created_at >= start)
            .group_by(func.date(DetRecord.created_at))
        ).all()
    }
    items = []
    for i in range(days):
        d = start + timedelta(days=i)
        item = rows.get(d, {"total": 0, "highRisk": 0})
        items.append({"date": d.isoformat(), "total": item["total"], "highRisk": item["highRisk"]})
    return success({"list": items}, request_id=request.state.request_id)


@router.get("/risks/hourly", summary="风险时段分布")
def risk_hourly(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    rows = {}
    for row in db.execute(
        select(
            func.hour(DetRecord.created_at),
            func.count(DetRecord.id),
            func.coalesce(func.sum(case((DetRecord.risk_level == "high", 1), else_=0)), 0),
        )
        .where(DetRecord.created_at >= func.date_sub(func.current_date(), text("INTERVAL 90 DAY")))
        .group_by(func.hour(DetRecord.created_at))
    ).all():
        rows[int(row[0])] = {"count": int(row[1]), "highCount": int(row[2])}

    items = [
        {"hour": f"{h:02d}:00", "count": rows.get(h, {}).get("count", 0), "highCount": rows.get(h, {}).get("highCount", 0)}
        for h in range(24)
    ]
    return success({"list": items}, request_id=request.state.request_id)


@router.get("/risks/score-buckets", summary="风险评分分布")
def risk_score_buckets(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    rows = db.execute(
        select(
            case(
                (DetRecord.risk_score.between(0, 10), "0-10"),
                (DetRecord.risk_score.between(10, 20), "10-20"),
                (DetRecord.risk_score.between(20, 30), "20-30"),
                (DetRecord.risk_score.between(30, 40), "30-40"),
                (DetRecord.risk_score.between(40, 50), "40-50"),
                (DetRecord.risk_score.between(50, 60), "50-60"),
                (DetRecord.risk_score.between(60, 70), "60-70"),
                (DetRecord.risk_score.between(70, 80), "70-80"),
                (DetRecord.risk_score.between(80, 90), "80-90"),
                else_="90-100",
            ).label("bucket"),
            func.count(DetRecord.id),
        )
        .where(DetRecord.risk_score.isnot(None))
        .group_by(text("bucket"))
    ).all()

    order = ["0-10", "10-20", "20-30", "30-40", "40-50", "50-60", "60-70", "70-80", "80-90", "90-100"]
    bucket_map = {row[0]: int(row[1]) for row in rows}
    items = [{"range": b, "count": bucket_map.get(b, 0)} for b in order]
    return success({"list": items}, request_id=request.state.request_id)


# ============================================================
# AI 分析
# ============================================================

@router.get("/ai/overview", summary="AI分析概览")
def ai_overview(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    total_calls = db.scalar(select(func.count(AiCallLog.id))) or 0
    success_count = db.scalar(select(func.count(AiCallLog.id)).where(AiCallLog.success == 1)) or 0
    avg_lat = db.scalar(select(func.avg(AiCallLog.latency))) or 0

    daily = [
        {"date": str(row[0]), "count": int(row[1])}
        for row in db.execute(
            select(func.date(AiCallLog.created_at), func.count(AiCallLog.id))
            .where(AiCallLog.created_at >= func.date_sub(func.current_date(), text("INTERVAL 30 DAY")))
            .group_by(func.date(AiCallLog.created_at))
            .order_by(func.date(AiCallLog.created_at))
        ).all()
    ]

    model_acc = [
        {"modelName": row[0], "calls": int(row[1]), "avgLatency": round(float(row[2]), 2) if row[2] else 0}
        for row in db.execute(
            select(AiCallLog.model_name, func.count(AiCallLog.id), func.avg(AiCallLog.latency))
            .group_by(AiCallLog.model_name)
            .order_by(func.count(AiCallLog.id).desc())
        ).all()
    ]

    return success(
        {
            "totalCalls": int(total_calls),
            "successRate": round(success_count * 100 / total_calls, 2) if total_calls else 0,
            "avgLatency": round(float(avg_lat), 2),
            "dailyTrend": daily,
            "modelComparison": model_acc,
        },
        request_id=request.state.request_id,
    )


@router.get("/ai/trends", summary="AI调用趋势(按模型类型日聚合)")
def ai_trends(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    days_range: str = Query(default="30d", alias="range", pattern="^(7d|30d|90d)$"),
) -> dict:
    days = _parse_range(days_range)
    today = date.today()
    start = today - timedelta(days=days - 1)

    rows = db.execute(
        select(
            func.date(AiCallLog.created_at),
            AiCallLog.type,
            func.count(AiCallLog.id),
        )
        .where(AiCallLog.created_at >= start)
        .group_by(func.date(AiCallLog.created_at), AiCallLog.type)
    ).all()

    type_map: dict = {}
    for d, mt, cnt in rows:
        ds = d.isoformat() if isinstance(d, date) else str(d)
        type_map.setdefault(ds, {})[mt or "text"] = int(cnt)

    items = []
    for i in range(days):
        ds = (start + timedelta(days=i)).isoformat()
        entry = type_map.get(ds, {})
        items.append({
            "date": ds,
            "textModel": entry.get("text", 0),
            "imageModel": entry.get("image", 0),
            "audioModel": entry.get("audio", 0),
            "videoModel": entry.get("video", 0),
        })
    return success({"list": items}, request_id=request.state.request_id)


@router.get("/ai/latency", summary="AI模型延迟统计")
def ai_latency(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    rows = db.execute(
        select(
            AiCallLog.model_name,
            func.count(AiCallLog.id),
            func.avg(AiCallLog.latency),
            func.min(AiCallLog.latency),
            func.max(AiCallLog.latency),
        )
        .where(AiCallLog.latency.isnot(None))
        .group_by(AiCallLog.model_name)
        .order_by(func.count(AiCallLog.id).desc())
    ).all()

    items = [
        {
            "model": row[0] or "unknown",
            "calls": int(row[1]),
            "avgLatency": round(float(row[2]), 2) if row[2] else 0,
            "minLatency": round(float(row[3]), 2) if row[3] else 0,
            "maxLatency": round(float(row[4]), 2) if row[4] else 0,
        }
        for row in rows
    ]
    return success({"list": items}, request_id=request.state.request_id)


@router.get("/ai/evaluation", summary="AI效果评估聚合")
def ai_evaluation(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    # 按 model_type 聚合模型准确率
    model_acc = {}
    for row in db.execute(
        select(AiModel.type, func.avg(AiModel.accuracy), func.count(AiModel.id))
        .where(AiModel.status == "online")
        .group_by(AiModel.type)
    ).all():
        model_acc[row[0]] = {
            "accuracy": round(float(row[1]), 2) if row[1] else 0,
            "modelCount": int(row[2]),
        }

    total_calls = db.scalar(select(func.count(AiCallLog.id))) or 0
    success_calls = db.scalar(select(func.count(AiCallLog.id)).where(AiCallLog.success == 1)) or 0
    avg_lat = db.scalar(select(func.avg(AiCallLog.latency))) or 0

    # 月度趋势 (近6月)
    today = date.today()
    start = today.replace(day=1)
    for _ in range(5):
        start = (start - timedelta(days=1)).replace(day=1)

    monthly = []
    cursor = start
    for _ in range(6):
        nxt = (cursor.replace(day=28) + timedelta(days=5)).replace(day=1)
        cnt = db.scalar(
            select(func.count(AiCallLog.id)).where(
                AiCallLog.created_at >= cursor, AiCallLog.created_at < nxt,
            )
        ) or 0
        ok = db.scalar(
            select(func.count(AiCallLog.id)).where(
                AiCallLog.created_at >= cursor, AiCallLog.created_at < nxt, AiCallLog.success == 1,
            )
        ) or 0
        monthly.append({
            "month": f"{cursor.year}-{cursor.month:02d}",
            "totalCalls": int(cnt),
            "successRate": round(ok * 100 / cnt, 2) if cnt else 0,
        })
        cursor = nxt

    return success(
        {
            "totalCalls": int(total_calls),
            "successRate": round(success_calls * 100 / total_calls, 2) if total_calls else 0,
            "avgLatency": round(float(avg_lat), 2),
            "modelAccuracy": model_acc,
            "monthlyTrend": monthly,
        },
        request_id=request.state.request_id,
    )


# ============================================================
# 学习分析
# ============================================================

@router.get("/learning/overview", summary="学习分析概览")
def learning_overview(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    total_courses = db.scalar(select(func.count(CmsCourse.id)).where(CmsCourse.status == "published")) or 0
    total_quizzes = db.scalar(select(func.count(CmsQuiz.id))) or 0
    total_students = db.scalar(select(func.count(func.distinct(LearnUserProgress.user_id)))) or 0

    quiz_answered = db.scalar(select(func.count(LearnUserQuizRecord.id))) or 0
    quiz_correct = db.scalar(select(func.count(LearnUserQuizRecord.id)).where(LearnUserQuizRecord.is_correct == 1)) or 0

    course_top = [
        {"title": row[0], "studentCount": int(row[1])}
        for row in db.execute(
            select(CmsCourse.title, CmsCourse.student_count)
            .where(CmsCourse.status == "published")
            .order_by(CmsCourse.student_count.desc())
            .limit(8)
        ).all()
    ]

    progress_rows = db.execute(
        select(
            case(
                (LearnUserProgress.progress >= 100, "completed"),
                (LearnUserProgress.progress >= 50, "in_progress"),
                else_="started",
            ),
            func.count(LearnUserProgress.id),
        ).group_by(text("1"))
    ).all()

    return success(
        {
            "totalStudents": int(total_students),
            "totalCourses": int(total_courses),
            "totalQuizzes": int(total_quizzes),
            "totalCoursesCompleted": db.scalar(select(func.count(LearnUserProgress.id)).where(LearnUserProgress.progress >= 100)) or 0,
            "totalQuizAttempts": int(quiz_answered),
            "quizAccuracy": round(quiz_correct * 100 / quiz_answered, 2) if quiz_answered else 0,
            "topCourses": course_top,
            "progressDistribution": {row[0]: int(row[1]) for row in progress_rows},
        },
        request_id=request.state.request_id,
    )


@router.get("/learning/trends", summary="学习进度趋势(月度)")
def learning_trends(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    months_range: str = Query(default="12m", alias="range", pattern="^(6m|12m)$"),
) -> dict:
    months = 12 if months_range == "12m" else 6
    today = date.today()
    start = today.replace(day=1)
    for _ in range(months - 1):
        start = (start - timedelta(days=1)).replace(day=1)

    progress_rows = {
        f"{int(row[0])}-{int(row[1]):02d}": int(row[2])
        for row in db.execute(
            select(
                func.extract("year", LearnUserProgress.completed_at).label("yr"),
                func.extract("month", LearnUserProgress.completed_at).label("mo"),
                func.count(LearnUserProgress.id),
            )
            .where(LearnUserProgress.completed_at >= start, LearnUserProgress.progress >= 100)
            .group_by(text("yr, mo"))
        ).all()
    }

    quiz_rows = {
        f"{int(row[0])}-{int(row[1]):02d}": {"attempts": int(row[2]), "avgScore": round(float(row[3]), 1) if row[3] else 0}
        for row in db.execute(
            select(
                func.extract("year", LearnUserQuizRecord.created_at).label("yr"),
                func.extract("month", LearnUserQuizRecord.created_at).label("mo"),
                func.count(LearnUserQuizRecord.id),
                # 表无 score 列，用「正确率(%)」表示平均得分
                func.avg(LearnUserQuizRecord.is_correct) * 100,
            )
            .where(LearnUserQuizRecord.created_at >= start)
            .group_by(text("yr, mo"))
        ).all()
    }

    items = []
    cursor = start
    for _ in range(months):
        key = f"{cursor.year}-{cursor.month:02d}"
        q = quiz_rows.get(key, {"attempts": 0, "avgScore": 0})
        items.append({
            "date": key,
            "courseCompletions": progress_rows.get(key, 0),
            "quizAttempts": q["attempts"],
            "avgScore": q["avgScore"],
        })
        cursor = (cursor.replace(day=28) + timedelta(days=5)).replace(day=1)

    return success({"list": items}, request_id=request.state.request_id)


@router.get("/learning/quiz-scores", summary="答题分数分布")
def learning_quiz_scores(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    # learn_user_quiz_records 实际字段为 is_correct（无 score 列），
    # 故按「用户答题正确率」聚合到 0-100 的十个分数区间。
    rows = db.execute(
        select(
            LearnUserQuizRecord.user_id,
            func.count(LearnUserQuizRecord.id),
            func.sum(LearnUserQuizRecord.is_correct),
        ).group_by(LearnUserQuizRecord.user_id)
    ).all()

    order = ["0-10", "10-20", "20-30", "30-40", "40-50", "50-60", "60-70", "70-80", "80-90", "90-100"]
    buckets = {key: 0 for key in order}
    for _uid, total_q, correct_q in rows:
        total_q = int(total_q or 0)
        if total_q <= 0:
            continue
        accuracy = int(correct_q or 0) * 100 / total_q
        index = min(int(accuracy // 10), 9)
        buckets[order[index]] += 1

    items = [{"range": key, "count": buckets[key]} for key in order]
    return success({"list": items}, request_id=request.state.request_id)


@router.get("/learning/daily", summary="每日学习活跃统计")
def learning_daily(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    days_range: str = Query(default="30d", alias="range", pattern="^(7d|30d|90d)$"),
) -> dict:
    days = _parse_range(days_range)
    today = date.today()
    start = today - timedelta(days=days - 1)

    progress_rows = {
        str(row[0]): int(row[1])
        for row in db.execute(
            select(func.date(LearnUserProgress.completed_at), func.count(LearnUserProgress.id))
            .where(LearnUserProgress.completed_at >= start, LearnUserProgress.progress >= 100)
            .group_by(func.date(LearnUserProgress.completed_at))
        ).all()
    }

    quiz_rows = {
        str(row[0]): int(row[1])
        for row in db.execute(
            select(func.date(LearnUserQuizRecord.created_at), func.count(LearnUserQuizRecord.id))
            .where(LearnUserQuizRecord.created_at >= start)
            .group_by(func.date(LearnUserQuizRecord.created_at))
        ).all()
    }

    items = []
    for i in range(days):
        ds = (start + timedelta(days=i)).isoformat()
        items.append({
            "date": ds,
            "activeLearners": 0,
            "completedCourses": progress_rows.get(ds, 0),
            "quizTaken": quiz_rows.get(ds, 0),
            "totalMinutes": 0,
        })
    return success({"list": items}, request_id=request.state.request_id)
