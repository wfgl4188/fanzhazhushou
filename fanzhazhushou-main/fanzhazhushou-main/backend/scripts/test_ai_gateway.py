from pathlib import Path
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.db.session import SessionLocal
from app.main import app
from app.models import AiCallLog, AiDetectionTask, AiModel, DetRecord, SysUser


def assert_ok(response) -> dict:
    if response.status_code != 200:
        raise AssertionError(f"HTTP {response.status_code}: {response.text}")
    body = response.json()
    if body.get("code") != 0:
        raise AssertionError(f"API error: {body}")
    return body["data"]


def main() -> int:
    suffix = uuid4().hex[:12]
    user_id = None
    model_id = None
    task_id = None
    record_id = None

    with SessionLocal() as session:
        user = SysUser(openid=f"ai_gateway_user_{suffix}", nickname="AI网关测试用户")
        session.add(user)
        session.commit()
        user_id = user.id

    client = TestClient(app)
    try:
        data = assert_ok(
            client.post(
                "/api/ai/detect",
                json={"user_id": user_id, "input_type": "text", "content": "请帮我识别这段内容是否诈骗"},
            )
        )
        for key in ["risk_level", "score", "category", "analysis", "suggestion", "task_id", "record_id", "model_id"]:
            if key not in data:
                raise AssertionError(f"missing response key: {key}")
        task_id = int(data["task_id"])
        record_id = int(data["record_id"])
        model_id = int(data["model_id"])

        with SessionLocal() as session:
            task = session.get(AiDetectionTask, task_id)
            record = session.get(DetRecord, record_id)
            log = session.query(AiCallLog).filter(AiCallLog.task_id == task_id).first()
            if task is None or record is None or log is None:
                raise AssertionError("AI gateway did not persist task, record and call log")
            print(f"保存成功: task_id={task.id}, record_id={record.id}, call_log_id={log.id}")
    finally:
        with SessionLocal() as session:
            if task_id:
                session.execute(delete(AiCallLog).where(AiCallLog.task_id == task_id))
                session.execute(delete(AiDetectionTask).where(AiDetectionTask.id == task_id))
            if record_id:
                session.execute(delete(DetRecord).where(DetRecord.id == record_id))
            if user_id:
                session.execute(delete(SysUser).where(SysUser.id == user_id))
            if model_id:
                session.execute(delete(AiModel).where(AiModel.id == model_id, AiModel.name == "external-ai-detector"))
            session.commit()

    print("AI能力网关接口测试通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
