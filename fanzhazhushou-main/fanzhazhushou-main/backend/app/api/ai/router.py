from datetime import datetime
from decimal import Decimal
import time
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Request
from sqlalchemy import select

from app.api.deps import DbSession
from app.core.config import get_settings
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import AiCallLog, AiDetectionTask, AiModel, DetRecord, SysUser
from app.schemas.ai import AIDetectIn, AIDetectOut
from app.services.ai.base import AIProviderError
from app.services.ai.provider import get_ai_provider
from app.services.guardian.alarm import maybe_raise_alarm

router = APIRouter(prefix="/ai", tags=["AI能力网关"])


@router.post("/detect", summary="AI检测能力接入", response_model=dict)
async def detect(payload: AIDetectIn, request: Request, db: DbSession, background_tasks: BackgroundTasks) -> dict:
    user = db.get(SysUser, payload.user_id)
    if user is None or user.deleted_at is not None:
        raise BusinessException("用户不存在", code=40440, status_code=404)

    model = get_or_create_model(db, payload.input_type)
    record = DetRecord(
        user_id=user.id,
        type=payload.input_type,
        content=payload.content,
        risk_level="none",
        risk_score=Decimal("0.00"),
        status="pending",
        model_id=model.id,
        model_name=model.name,
        extension={"ai_gateway": True, "metadata": payload.metadata or {}},
    )
    db.add(record)
    db.flush()

    task = AiDetectionTask(
        detection_id=record.id,
        model_id=model.id,
        type=payload.input_type,
        input_preview=payload.content[:1024],
        status="running",
        started_at=datetime.now(),
    )
    db.add(task)
    db.flush()

    ai_request = {
        "task_id": task.id,
        "record_id": record.id,
        "user_id": user.id,
        "input_type": payload.input_type,
        "content": payload.content,
        "metadata": payload.metadata or {},
        "model": {"id": model.id, "name": model.name, "version": model.version, "provider": model.provider},
    }
    started = time.perf_counter()
    try:
        ai_result = await get_ai_provider().detect(ai_request)
    except AIProviderError as exc:
        latency = int((time.perf_counter() - started) * 1000)
        task.status = "failed"
        task.error_message = str(exc)
        task.completed_at = datetime.now()
        db.add(
            AiCallLog(
                model_id=model.id,
                task_id=task.id,
                model_name=model.name,
                type=payload.input_type,
                caller="api_ai_detect",
                latency=latency,
                success=0,
                error_message=str(exc),
                request_data=ai_request,
            )
        )
        db.commit()
        raise BusinessException("AI服务调用失败", code=50240, status_code=502) from exc

    latency = int((time.perf_counter() - started) * 1000)
    normalized = normalize_result(ai_result)

    record.risk_level = normalized["risk_level"]
    record.risk_score = Decimal(str(normalized["score"])).quantize(Decimal("0.01"))
    record.fraud_type = normalized["category"]
    record.reason = normalized["analysis"]
    record.suggestion = normalized["suggestion"]
    task.status = "completed"
    task.risk_level = record.risk_level
    task.risk_score = record.risk_score
    task.fraud_type = record.fraud_type
    task.result = normalized
    task.completed_at = datetime.now()
    user.total_detections = (user.total_detections or 0) + 1

    db.add(
        AiCallLog(
            model_id=model.id,
            task_id=task.id,
            model_name=model.name,
            type=payload.input_type,
            caller="api_ai_detect",
            latency=latency,
            success=1,
            request_data=ai_request,
            response_data=normalized,
        )
    )
    db.commit()
    db.refresh(task)
    db.refresh(record)

    # 守护告警 hook：命中 high/medium 且授权开启时自动产生告警并通知监护人
    if record.risk_level in {"high", "medium"}:
        try:
            maybe_raise_alarm(db, user.id, record, background=background_tasks)
        except Exception:
            pass

    data = AIDetectOut(
        risk_level=record.risk_level,
        score=float(record.risk_score),
        category=record.fraud_type or "unclassified",
        analysis=record.reason or "",
        suggestion=record.suggestion or "",
        task_id=str(task.id),
        record_id=str(record.id),
        model_id=str(model.id),
    ).model_dump()
    return success(data, request_id=request.state.request_id)


def get_or_create_model(db: DbSession, input_type: str) -> AiModel:
    settings = get_settings()
    model = db.scalar(
        select(AiModel)
        .where(AiModel.type == input_type, AiModel.status.in_(["online", "degraded"]))
        .order_by(AiModel.status.asc(), AiModel.id.desc())
        .limit(1)
    )
    if model is not None:
        return model

    model = db.scalar(
        select(AiModel).where(
            AiModel.name == settings.ai_default_model_name,
            AiModel.version == settings.ai_default_model_version,
            AiModel.type == input_type,
        )
    )
    if model is None:
        model = AiModel(
            name=settings.ai_default_model_name,
            type=input_type,
            version=settings.ai_default_model_version,
            provider=settings.ai_default_provider,
            status="online",
            description="Default external AI model gateway placeholder. Replace by configuring ai_models and AI_SERVICE_BASE_URL.",
        )
        db.add(model)
        db.flush()
    return model


def normalize_result(result: dict[str, Any]) -> dict[str, Any]:
    risk_level = str(result.get("risk_level") or "none")
    if risk_level not in {"high", "medium", "low", "none"}:
        risk_level = "none"
    score = float(result.get("score") or 0)
    score = min(max(score, 0), 100)
    return {
        "risk_level": risk_level,
        "score": score,
        "category": str(result.get("category") or "unclassified")[:64],
        "analysis": str(result.get("analysis") or ""),
        "suggestion": str(result.get("suggestion") or ""),
        "raw": result.get("raw", result),
    }
