"""管理后台 — AI 能力中心：模型 / 任务 / 调用日志 / 知识库 / Prompt"""
from datetime import datetime

from fastapi import APIRouter, Query, Request
from sqlalchemy import case, func, select, text

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin
from app.api.v1.admin.utils import normalize_filter, page_payload, paginate
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import (
    AiCallLog,
    AiDetectionTask,
    AiKnowledgeBase,
    AiKnowledgeDoc,
    AiModel,
    AiPromptTemplate,
)

router = APIRouter(prefix="/admin/ai", tags=["管理后台-AI能力中心"])

# ============================================================
# AI 模型管理
# ============================================================

@router.get("/models", summary="AI模型列表")
def list_models(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    type: str | None = None,
    status: str | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(AiModel).order_by(AiModel.id.desc())
    if t := normalize_filter(type):
        stmt = stmt.where(AiModel.type == t)
    if s := normalize_filter(status):
        stmt = stmt.where(AiModel.status == s)
    if kw := normalize_filter(keyword):
        stmt = stmt.where(AiModel.name.contains(kw) | AiModel.provider.contains(kw))
    rows, total = paginate(db, stmt, page, pageSize)
    return success(
        page_payload(
            [
                {
                    "id": str(m.id),
                    "name": m.name,
                    "type": m.type,
                    "version": m.version,
                    "provider": m.provider,
                    "description": m.description,
                    "accuracy": float(m.accuracy),
                    "avgLatency": m.avg_latency,
                    "qps": m.qps,
                    "status": m.status,
                    "config": m.config,
                    "lastTrainedAt": m.last_trained_at.isoformat() if m.last_trained_at else None,
                    "createdAt": m.created_at.isoformat() if m.created_at else None,
                }
                for m in rows
            ],
            total,
            page,
            pageSize,
        ),
        request_id=request.state.request_id,
    )


@router.get("/models/status", summary="AI模型状态汇总")
def model_status(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    rows = db.execute(
        select(AiModel.type, AiModel.status, func.count(AiModel.id))
        .group_by(AiModel.type, AiModel.status)
    ).all()
    result: dict = {}
    for model_type, status, count in rows:
        result.setdefault(model_type, {"total": 0, "online": 0, "degraded": 0, "offline": 0})
        result[model_type][status] = int(count)
        result[model_type]["total"] += int(count)
    return success(result, request_id=request.state.request_id)


@router.get("/models/{model_id}", summary="AI模型详情")
def get_model(request: Request, model_id: int, db: DbSession, admin: CurrentAdmin) -> dict:
    model = db.get(AiModel, model_id)
    if model is None:
        raise BusinessException("模型不存在", code=40405, status_code=404)
    return success(
        {
            "id": str(model.id),
            "name": model.name,
            "type": model.type,
            "version": model.version,
            "provider": model.provider,
            "description": model.description,
            "accuracy": float(model.accuracy),
            "avgLatency": model.avg_latency,
            "qps": model.qps,
            "status": model.status,
            "config": model.config,
            "lastTrainedAt": model.last_trained_at.isoformat() if model.last_trained_at else None,
            "createdAt": model.created_at.isoformat() if model.created_at else None,
        },
        request_id=request.state.request_id,
    )


# ============================================================
# AI 检测任务
# ============================================================

@router.get("/tasks", summary="AI检测任务列表")
def list_tasks(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    type: str | None = None,
    status: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(AiDetectionTask).order_by(AiDetectionTask.id.desc())
    if t := normalize_filter(type):
        stmt = stmt.where(AiDetectionTask.type == t)
    if s := normalize_filter(status):
        stmt = stmt.where(AiDetectionTask.status == s)
    rows, total = paginate(db, stmt, page, pageSize)
    return success(
        page_payload(
            [
                {
                    "id": str(t.id),
                    "detectionId": str(t.detection_id) if t.detection_id else None,
                    "modelId": str(t.model_id),
                    "type": t.type,
                    "inputPreview": t.input_preview,
                    "status": t.status,
                    "riskLevel": t.risk_level,
                    "riskScore": float(t.risk_score) if t.risk_score else None,
                    "fraudType": t.fraud_type,
                    "result": t.result,
                    "errorMessage": t.error_message,
                    "startedAt": t.started_at.isoformat() if t.started_at else None,
                    "completedAt": t.completed_at.isoformat() if t.completed_at else None,
                    "createdAt": t.created_at.isoformat() if t.created_at else None,
                }
                for t in rows
            ],
            total,
            page,
            pageSize,
        ),
        request_id=request.state.request_id,
    )


# ============================================================
# AI 调用日志
# ============================================================

@router.get("/call-logs", summary="AI调用日志列表")
def list_call_logs(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    type: str | None = None,
    caller: str | None = None,
    success_filter: int | None = Query(default=None, alias="success"),
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(AiCallLog).order_by(AiCallLog.id.desc())
    if t := normalize_filter(type):
        stmt = stmt.where(AiCallLog.type == t)
    if c := normalize_filter(caller):
        stmt = stmt.where(AiCallLog.caller == c)
    if success_filter is not None:
        stmt = stmt.where(AiCallLog.success == success_filter)
    rows, total = paginate(db, stmt, page, pageSize)
    return success(
        page_payload(
            [
                {
                    "id": str(log.id),
                    "modelId": str(log.model_id) if log.model_id else None,
                    "taskId": str(log.task_id) if log.task_id else None,
                    "modelName": log.model_name,
                    "type": log.type,
                    "caller": log.caller,
                    "inputTokens": log.input_tokens,
                    "outputTokens": log.output_tokens,
                    "latency": log.latency,
                    "success": bool(log.success),
                    "errorMessage": log.error_message,
                    "createdAt": log.created_at.isoformat() if log.created_at else None,
                }
                for log in rows
            ],
            total,
            page,
            pageSize,
        ),
        request_id=request.state.request_id,
    )


# ============================================================
# AI 效果评估
# ============================================================

@router.get("/evaluation", summary="AI效果评估概览")
def evaluation(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    total = db.scalar(select(func.count(AiCallLog.id))) or 0
    success_count = db.scalar(select(func.count(AiCallLog.id)).where(AiCallLog.success == 1)) or 0
    avg_latency = db.scalar(select(func.avg(AiCallLog.latency))) or 0

    daily_rows = db.execute(
        select(func.date(AiCallLog.created_at), func.count(AiCallLog.id), func.avg(AiCallLog.latency))
        .where(AiCallLog.created_at >= func.date_sub(func.current_date(), text("INTERVAL 30 DAY")))
        .group_by(func.date(AiCallLog.created_at))
        .order_by(func.date(AiCallLog.created_at))
    ).all()

    model_rows = db.execute(
        select(AiCallLog.model_name, func.count(AiCallLog.id), func.avg(AiCallLog.latency),
               func.sum(case((AiCallLog.success == 1, 1), else_=0)))
        .group_by(AiCallLog.model_name)
        .order_by(func.count(AiCallLog.id).desc())
    ).all()

    return success(
        {
            "totalCalls": int(total),
            "successRate": round(success_count * 100 / total, 2) if total else 0,
            "avgLatency": round(float(avg_latency), 2),
            "dailyTrend": [
                {"date": str(row[0]), "count": int(row[1]), "avgLatency": round(float(row[2]), 2)}
                for row in daily_rows
            ],
            "modelComparison": [
                {"modelName": row[0], "count": int(row[1]), "avgLatency": round(float(row[2]), 2), "successRate": round(int(row[3]) * 100 / int(row[1]), 2) if row[1] else 0}
                for row in model_rows
            ],
        },
        request_id=request.state.request_id,
    )


# ============================================================
# 知识库管理
# ============================================================

@router.get("/knowledge-bases", summary="知识库列表")
def list_knowledge_bases(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    rows = db.scalars(select(AiKnowledgeBase).order_by(AiKnowledgeBase.id.desc())).all()
    return success(
        [
            {
                "id": str(kb.id),
                "name": kb.name,
                "description": kb.description,
                "docCount": kb.doc_count,
                "status": kb.status,
                "createdAt": kb.created_at.isoformat() if kb.created_at else None,
            }
            for kb in rows
        ],
        request_id=request.state.request_id,
    )


@router.get("/knowledge-bases/{kb_id}/docs", summary="知识库文档列表")
def list_knowledge_docs(request: Request, kb_id: int, db: DbSession, admin: CurrentAdmin) -> dict:
    rows = db.scalars(select(AiKnowledgeDoc).where(AiKnowledgeDoc.kb_id == kb_id).order_by(AiKnowledgeDoc.id.desc())).all()
    return success(
        [
            {
                "id": str(doc.id),
                "kbId": str(doc.kb_id),
                "title": doc.title,
                "content": doc.content,
                "sourceUrl": doc.source_url,
                "status": doc.status,
                "createdAt": doc.created_at.isoformat() if doc.created_at else None,
            }
            for doc in rows
        ],
        request_id=request.state.request_id,
    )


# ============================================================
# Prompt 模板管理
# ============================================================

@router.get("/prompts", summary="Prompt模板列表")
def list_prompts(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    type: str | None = None,
    status: str | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(AiPromptTemplate).order_by(AiPromptTemplate.id.desc())
    if t := normalize_filter(type):
        stmt = stmt.where(AiPromptTemplate.type == t)
    if s := normalize_filter(status):
        stmt = stmt.where(AiPromptTemplate.status == s)
    if kw := normalize_filter(keyword):
        stmt = stmt.where(AiPromptTemplate.name.contains(kw))
    rows, total = paginate(db, stmt, page, pageSize)
    return success(
        page_payload(
            [
                {
                    "id": str(p.id),
                    "name": p.name,
                    "type": p.type,
                    "category": p.category,
                    "systemPrompt": p.system_prompt,
                    "userPromptTemplate": p.user_prompt_template,
                    "variables": p.variables,
                    "status": p.status,
                    "createdAt": p.created_at.isoformat() if p.created_at else None,
                }
                for p in rows
            ],
            total,
            page,
            pageSize,
        ),
        request_id=request.state.request_id,
    )


@router.post("/prompts", summary="创建Prompt模板")
def create_prompt(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    name: str = Query(),
    type: str = Query(default="text"),
    category: str = Query(default="detect"),
    systemPrompt: str = Query(default=""),
    userPromptTemplate: str = Query(default=""),
    status: str = Query(default="draft"),
    variables: str | None = Query(default=None, description="JSON字符串,存储fraudType/version等扩展字段"),
) -> dict:
    import json as _json
    vars_dict = _json.loads(variables) if variables else None
    p = AiPromptTemplate(
        name=name,
        type=type,
        category=category,
        system_prompt=systemPrompt or None,
        user_prompt_template=userPromptTemplate or None,
        variables=vars_dict,
        status=status,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return success(
        {
            "id": str(p.id), "name": p.name, "type": p.type, "category": p.category,
            "systemPrompt": p.system_prompt, "userPromptTemplate": p.user_prompt_template,
            "variables": p.variables, "status": p.status,
            "createdAt": p.created_at.isoformat() if p.created_at else None,
        },
        request_id=request.state.request_id,
    )


@router.put("/prompts/{prompt_id}", summary="更新Prompt模板")
def update_prompt(
    request: Request,
    prompt_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    name: str | None = None,
    type: str | None = None,
    category: str | None = None,
    systemPrompt: str | None = None,
    userPromptTemplate: str | None = None,
    status: str | None = None,
    variables: str | None = Query(default=None),
) -> dict:
    import json as _json
    p = db.get(AiPromptTemplate, prompt_id)
    if p is None:
        raise BusinessException("Prompt模板不存在", code=40410, status_code=404)
    if name is not None:
        p.name = name
    if type is not None:
        p.type = type
    if category is not None:
        p.category = category
    if systemPrompt is not None:
        p.system_prompt = systemPrompt
    if userPromptTemplate is not None:
        p.user_prompt_template = userPromptTemplate
    if status is not None:
        p.status = status
    if variables is not None:
        p.variables = _json.loads(variables)
    db.commit()
    db.refresh(p)
    return success(
        {
            "id": str(p.id), "name": p.name, "type": p.type, "category": p.category,
            "systemPrompt": p.system_prompt, "userPromptTemplate": p.user_prompt_template,
            "variables": p.variables, "status": p.status,
            "updatedAt": p.updated_at.isoformat() if p.updated_at else None,
        },
        request_id=request.state.request_id,
    )


@router.delete("/prompts/{prompt_id}", summary="删除Prompt模板")
def delete_prompt(request: Request, prompt_id: int, db: DbSession, admin: CurrentAdmin) -> dict:
    p = db.get(AiPromptTemplate, prompt_id)
    if p is None:
        raise BusinessException("Prompt模板不存在", code=40410, status_code=404)
    db.delete(p)
    db.commit()
    return success(None, "已删除", request_id=request.state.request_id)
