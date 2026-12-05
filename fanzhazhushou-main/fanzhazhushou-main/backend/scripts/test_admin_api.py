from pathlib import Path
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.main import app
from app.models import CmsContent, CmsCourse, DetAnalysisStep, DetRecord, SysAdminUser, SysUser, SysUserLoginLog


def assert_ok(response, expected_status: int = 200) -> dict:
    if response.status_code != expected_status:
        raise AssertionError(f"HTTP {response.status_code}: {response.text}")
    data = response.json()
    if data.get("code") != 0:
        raise AssertionError(f"API error: {data}")
    return data["data"]


def main() -> int:
    suffix = uuid4().hex[:12]
    username = f"api_test_{suffix}"
    password = "Admin@Test123"
    admin_id = None
    user_id = None
    course_id = None
    content_id = None
    detection_id = None

    with SessionLocal() as session:
        admin = SysAdminUser(
            username=username,
            nickname="API测试管理员",
            password_hash=hash_password(password),
            role="super_admin",
            status="active",
        )
        user = SysUser(openid=f"api_user_{suffix}", nickname="API测试用户", role="normal", risk_level="none", status="active")
        course = CmsCourse(title="API测试课程", type="quiz", difficulty="easy", status="published", created_by=None)
        session.add_all([admin, user, course])
        session.flush()
        admin_id = admin.id
        user_id = user.id
        course_id = course.id

        detection = DetRecord(
            user_id=user.id,
            type="text",
            content="API测试检测内容",
            risk_level="high",
            risk_score="88.50",
            fraud_type="测试诈骗",
            status="pending",
            reason="测试原因",
            suggestion="测试建议",
        )
        detection.analysis_steps.append(
            DetAnalysisStep(step_number=1, step_name="文本分析", status="success", confidence="90.00")
        )
        session.add(detection)
        session.commit()
        detection_id = detection.id

    client = TestClient(app)
    try:
        login_data = assert_ok(client.post("/api/v1/admin/auth/login", json={"username": username, "password": password}))
        token = login_data["token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("登录成功")

        assert_ok(client.get("/api/v1/admin/auth/me", headers=headers))
        assert_ok(client.get("/api/v1/admin/dashboard/stats", headers=headers))
        assert_ok(client.get("/api/v1/admin/dashboard/trends?range=7d", headers=headers))
        print("Dashboard接口通过")

        users = assert_ok(client.get("/api/v1/admin/users", headers=headers))
        if users["total"] < 1:
            raise AssertionError("用户列表未返回测试用户")
        assert_ok(client.get(f"/api/v1/admin/users/{user_id}", headers=headers))
        assert_ok(client.put(f"/api/v1/admin/users/{user_id}/status", headers=headers, json={"status": "restricted"}))
        print("用户管理接口通过")

        created_content = assert_ok(
            client.post(
                "/api/v1/admin/contents",
                headers=headers,
                json={"title": "API测试文章", "type": "news", "summary": "测试摘要", "content": "测试正文"},
            )
        )
        content_id = int(created_content["content"]["id"])
        assert_ok(client.put(f"/api/v1/admin/contents/{content_id}", headers=headers, json={"title": "API测试文章更新"}))
        assert_ok(client.post(f"/api/v1/admin/contents/{content_id}/publish", headers=headers))
        assert_ok(client.delete(f"/api/v1/admin/contents/{content_id}", headers=headers))
        assert_ok(
            client.post(
                "/api/v1/admin/quizzes",
                headers=headers,
                json={
                    "courseId": course_id,
                    "question": "以下哪项是诈骗风险？",
                    "options": ["索要验证码", "官方通知"],
                    "correctIndex": 0,
                    "explanation": "验证码不可泄露",
                },
            )
        )
        print("内容运营接口通过")

        assert_ok(client.get("/api/v1/admin/detections", headers=headers))
        assert_ok(client.get("/api/v1/admin/detections/stats", headers=headers))
        assert_ok(client.get(f"/api/v1/admin/detections/{detection_id}", headers=headers))
        assert_ok(client.get(f"/api/v1/admin/detections/history/search?userId={user_id}", headers=headers))
        print("风险中心接口通过")
    finally:
        with SessionLocal() as session:
            if content_id:
                session.execute(delete(CmsContent).where(CmsContent.id == content_id))
            if course_id:
                session.execute(delete(CmsCourse).where(CmsCourse.id == course_id))
            if user_id:
                session.execute(delete(SysUser).where(SysUser.id == user_id))
            if admin_id:
                session.execute(delete(SysUserLoginLog).where(SysUserLoginLog.admin_user_id == admin_id))
                session.execute(delete(SysAdminUser).where(SysAdminUser.id == admin_id))
            session.commit()

    print("管理后台API端到端测试通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
