from datetime import datetime
from pathlib import Path
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from sqlalchemy import delete, select

from app.db.session import SessionLocal
from app.main import app
from app.models import (
    AiDetectionTask,
    AiModel,
    CmsContent,
    CmsCourse,
    DetRecord,
    CmsQuiz,
    LearnUserProgress,
    LearnUserQuizRecord,
    SysUserSecurityScore,
    SysUser,
    SysUserLoginLog,
)


def assert_ok(response, expected_status: int = 200) -> dict:
    if response.status_code != expected_status:
        raise AssertionError(f"HTTP {response.status_code}: {response.text}")
    data = response.json()
    if data.get("code") != 0:
        raise AssertionError(f"API error: {data}")
    return data["data"]


def main() -> int:
    suffix = uuid4().hex[:12]
    article_id = None
    course_id = None
    quiz_id = None
    model_id = None
    user_id = None
    detection_id = None

    with SessionLocal() as session:
        article = CmsContent(
            title=f"小程序测试文章{suffix}",
            type="news",
            category="测试",
            summary="测试摘要",
            content="测试正文",
            status="published",
            published_at=datetime.now(),
        )
        course = CmsCourse(
            title=f"小程序测试题库{suffix}",
            type="quiz",
            difficulty="easy",
            description="测试题库",
            status="published",
            published_at=datetime.now(),
        )
        model = AiModel(name=f"future-ai-{suffix}", type="text", version="v1", provider="test", status="online")
        session.add_all([article, course, model])
        session.flush()
        quiz = CmsQuiz(
            course_id=course.id,
            question="验证码可以告诉陌生人吗？",
            options=["可以", "不可以"],
            correct_index=1,
            explanation="验证码不可泄露",
        )
        course.quiz_count = 1
        session.add(quiz)
        session.commit()
        article_id = article.id
        course_id = course.id
        quiz_id = quiz.id
        model_id = model.id

    client = TestClient(app)
    try:
        login_data = assert_ok(
            client.post(
                "/api/v1/auth/wechat-login",
                json={"code": f"wx-code-{suffix}", "userInfo": {"nickname": "小程序测试用户"}},
            )
        )
        token = login_data["token"]
        user_id = int(login_data["user"]["id"])
        headers = {"Authorization": f"Bearer {token}"}
        print("微信登录通过")

        assert_ok(client.get("/api/v1/user/profile", headers=headers))
        assert_ok(client.get("/api/v1/content/articles"))
        assert_ok(client.get(f"/api/v1/content/articles/{article_id}"))
        assert_ok(client.get("/api/v1/content/quizzes", headers=headers))
        print("用户与内容接口通过")

        assert_ok(client.get("/api/v1/learn/courses?type=quiz", headers=headers))
        assert_ok(client.get(f"/api/v1/learn/courses/{course_id}/quizzes", headers=headers))
        assert_ok(
            client.post(
                "/api/v1/learn/submit-quiz",
                headers=headers,
                json={"courseId": course_id, "quizId": quiz_id, "selectedIndex": 1},
            )
        )
        assert_ok(
            client.post(
                f"/api/v1/learn/courses/{course_id}/progress",
                headers=headers,
                json={"progress": 100, "completedChapters": 1, "totalChapters": 1},
            )
        )
        assert_ok(client.get("/api/v1/learn/progress", headers=headers))
        print("学习接口通过")

        detection = assert_ok(
            client.post(
                "/api/v1/detection/submit",
                headers=headers,
                json={"type": "text", "content": "请转账并发送验证码", "extension": {"source": "test"}},
            )
        )
        detection_id = int(detection["record"]["id"])
        if detection["aiTask"] is None:
            raise AssertionError("未创建AI预留任务")
        assert_ok(client.get("/api/v1/detection/records", headers=headers))
        assert_ok(client.get(f"/api/v1/detection/records/{detection_id}", headers=headers))
        print("检测接口通过")
    finally:
        with SessionLocal() as session:
            if user_id:
                session.execute(delete(SysUserLoginLog).where(SysUserLoginLog.user_id == user_id))
                session.execute(delete(LearnUserQuizRecord).where(LearnUserQuizRecord.user_id == user_id))
                session.execute(delete(LearnUserProgress).where(LearnUserProgress.user_id == user_id))
                session.execute(delete(SysUserSecurityScore).where(SysUserSecurityScore.user_id == user_id))
                session.execute(delete(DetRecord).where(DetRecord.user_id == user_id))
                session.execute(delete(SysUser).where(SysUser.id == user_id))
            if model_id:
                session.execute(delete(AiDetectionTask).where(AiDetectionTask.model_id == model_id))
                session.execute(delete(AiModel).where(AiModel.id == model_id))
            if article_id:
                session.execute(delete(CmsContent).where(CmsContent.id == article_id))
            if course_id:
                session.execute(delete(CmsCourse).where(CmsCourse.id == course_id))
            session.commit()

    with SessionLocal() as session:
        if user_id and session.get(SysUser, user_id):
            raise AssertionError("测试用户未清理")
        if detection_id and session.get(AiDetectionTask, detection_id):
            pass
        if model_id and session.scalar(select(AiModel).where(AiModel.id == model_id)):
            raise AssertionError("测试模型未清理")

    print("小程序端API端到端测试通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
