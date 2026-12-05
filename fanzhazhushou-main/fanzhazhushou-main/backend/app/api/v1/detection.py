import base64
import re
import time
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, File, Form, Query, Request, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.api.v1.app_utils import detection_to_dict, page_payload, paginate
from app.core.config import get_settings
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import AiCallLog, AiDetectionTask, AiModel, DetMedia, DetRecord
from app.schemas.admin import datetime_to_str
from app.schemas.app import DetectionSubmitIn
from app.services.ai.base import AIProviderError
from app.services.ai.provider import get_ai_provider
from app.services.guardian.alarm import maybe_raise_alarm

router = APIRouter(prefix="/detection", tags=["小程序-检测"])

# 媒体类型 -> 允许的扩展名白名单
MEDIA_ALLOWED_EXTENSIONS: dict[str, set[str]] = {
    "image": {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"},
    "audio": {".mp3", ".m4a", ".wav", ".aac", ".ogg", ".flac", ".amr"},
    "video": {".mp4", ".mov", ".avi", ".mkv", ".webm"},
}
# 扩展名 -> 媒体类型（用于未显式指定 type 时反推）
EXTENSION_TO_TYPE: dict[str, str] = {
    ext: media_type for media_type, exts in MEDIA_ALLOWED_EXTENSIONS.items() for ext in exts
}

_SAFE_FILENAME_RE = re.compile(r"[^a-zA-Z0-9._-]+")

# 显式 type 但文件名无扩展名 / 扩展名不被支持时，按类型合成的安全默认扩展名
_DEFAULT_EXT_BY_TYPE: dict[str, str] = {
    "image": ".jpg",
    "audio": ".mp3",
    "video": ".mp4",
}


@router.post("/upload", summary="上传媒体文件（图片/音频/视频）")
async def upload_media(
    request: Request,
    user: CurrentUser,
    file: UploadFile = File(...),
    type: str | None = Form(default=None),
) -> dict:
    """以 multipart 接收图片/音频/视频文件，保存到本地 media 目录并返回可访问 URL。

    - type 可选（image/audio/video），不传时按文件扩展名自动推断
    - 扩展名必须命中白名单，且默认不得超过 backend/media
    - URL 形如 http://host/media/<type>/<uuid>.<ext>，由 main.py 静态挂载
    """
    settings = get_settings()
    settings.media_root.mkdir(parents=True, exist_ok=True)

    original_name = file.filename or "upload"
    ext = Path(original_name).suffix.lower()

    # 媒体类型归一化：
    #  - 显式传 type 时：文件名无扩展名或扩展名不被支持（小程序临时路径如 wxfile://tmp_xxx
    #    常见，uni.uploadFile 携带原名也可能无扩展名）时，按显式 type 合成安全默认扩展名
    #    （image->.jpg / audio->.mp3 / video->.mp4）保存，避免上传被误判失败；
    #    扩展名明确且与 type 冲突时仍保留强校验（40034）。
    #  - 未传 type 时：必须能按扩展名推断出类型，否则报错（40032）。
    if type is not None:
        type = type.strip().lower()
        if type not in MEDIA_ALLOWED_EXTENSIONS:
            raise BusinessException("type 仅支持 image / audio / video", code=40033, status_code=400)
        if ext not in MEDIA_ALLOWED_EXTENSIONS[type]:
            if not ext or ext not in EXTENSION_TO_TYPE:
                ext = _DEFAULT_EXT_BY_TYPE[type]
            else:
                raise BusinessException(
                    f"文件扩展名 .{ext.lstrip('.')} 与所选类型 {type} 不匹配", code=40034, status_code=400
                )
    else:
        if ext not in EXTENSION_TO_TYPE:
            raise BusinessException(
                f"不支持的文件类型：{ext or '未知'}（允许：jpg/png/webp/gif/bmp、mp3/m4a/wav/m4a、mp4/mov/avi/mkv）",
                code=40032,
                status_code=400,
            )
        type = EXTENSION_TO_TYPE[ext]

    max_size = settings.media_max_size.get(type, 10 * 1024 * 1024)
    content = await file.read()
    file_size = len(content)
    if file_size == 0:
        raise BusinessException("上传文件为空", code=40035, status_code=400)
    if file_size > max_size:
        raise BusinessException(
            f"文件大小超出限制（{type} 最大 {max_size // (1024 * 1024)}MB）", code=40036, status_code=400
        )

    sub_dir = settings.media_root / type
    sub_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid4().hex}{ext}"
    dest = sub_dir / stored_name
    dest.write_bytes(content)

    relative_path = f"/media/{type}/{stored_name}"
    base_url = str(request.base_url).rstrip("/")
    return success(
        {
            "url": f"{base_url}{relative_path}",
            "path": relative_path,
            "type": type,
            "fileName": _SAFE_FILENAME_RE.sub("_", original_name),
            "size": file_size,
            "extension": ext.lstrip("."),
        },
        request_id=request.state.request_id,
    )


@router.post("/submit", summary="提交检测内容")
async def submit_detection(
    payload: DetectionSubmitIn,
    request: Request,
    db: DbSession,
    user: CurrentUser,
    background_tasks: BackgroundTasks,
) -> dict:
    if payload.type == "text" and not payload.content:
        raise BusinessException("文本检测需提交 content", code=40030, status_code=400)
    if payload.type in {"image", "audio", "video"} and not payload.mediaUrl:
        raise BusinessException("媒体检测需提交 mediaUrl", code=40031, status_code=400)

    model = db.scalar(
        select(AiModel)
        .where(AiModel.type == payload.type, AiModel.status.in_(["online", "degraded"]))
        .order_by(AiModel.status.asc(), AiModel.id.desc())
        .limit(1)
    )
    record = DetRecord(
        user_id=user.id,
        type=payload.type,
        content=payload.content,
        media_url=payload.mediaUrl,
        thumbnail_url=payload.mediaThumb,
        risk_level="none",
        risk_score="0.00",
        status="pending",
        model_id=model.id if model else None,
        model_name=model.name if model else None,
        extension=payload.extension,
    )
    db.add(record)
    db.flush()

    if payload.mediaUrl and payload.type in {"image", "audio", "video"}:
        db.add(DetMedia(detection_id=record.id, media_type=payload.type, file_url=payload.mediaUrl))

    task = None
    if model:
        task = AiDetectionTask(
            detection_id=record.id,
            model_id=model.id,
            type=payload.type,
            input_preview=(payload.content or payload.mediaUrl or "")[:1024],
            status="running",
            started_at=datetime.now(),
        )
        db.add(task)

    user.total_detections = (user.total_detections or 0) + 1
    db.flush()

    # ---- 同步调用本地模型网关，回填真实检测结果（复用 /api/ai/detect 同一链路）----
    model_name = model.name if model else "unknown"
    ai_request = {
        "task_id": task.id if task else None,
        "record_id": record.id,
        "user_id": user.id,
        "input_type": record.type,
        "content": "",
        "metadata": {
            **(payload.extension or {}),
            "input_type": record.type,
        },
        "model": {"id": model.id, "name": model.name, "version": model.version, "provider": model.provider} if model else None,
    }
    raw_content = payload.content or ""
    if record.type in {"image", "audio", "video"} and payload.mediaUrl:
        data_uri, mime_type = _media_url_to_data_uri(payload.mediaUrl, get_settings().media_root)
        raw_content = data_uri
        if mime_type:
            ai_request["metadata"]["mime_type"] = mime_type
    ai_request["content"] = raw_content

    started = time.perf_counter()
    ai_result = None
    error_msg = None
    try:
        ai_result = await get_ai_provider().detect(ai_request)
    except AIProviderError as exc:
        error_msg = str(exc)
    except Exception as exc:  # 网关异常兜底，避免提交被 500 阻塞
        error_msg = f"{type(exc).__name__}: {exc}"
    latency = int((time.perf_counter() - started) * 1000)

    if ai_result is not None:
        normalized = _normalize_gateway_result(ai_result)
        record.risk_level = normalized["risk_level"]
        record.risk_score = Decimal(str(normalized["score"])).quantize(Decimal("0.01"))
        record.fraud_type = normalized["category"]
        record.reason = normalized["analysis"]
        record.suggestion = normalized["suggestion"]
        record.status = "completed"
        if task is not None:
            task.status = "completed"
            task.risk_level = record.risk_level
            task.risk_score = record.risk_score
            task.fraud_type = record.fraud_type
            task.result = normalized
            task.completed_at = datetime.now()
        db.add(
            AiCallLog(
                model_id=model.id if model else None,
                task_id=task.id if task else None,
                model_name=model_name,
                type=record.type,
                caller="api_detection_submit",
                latency=latency,
                success=1,
                request_data=ai_request,
                response_data=normalized,
            )
        )
    else:
        record.status = "failed"
        if task is not None:
            task.status = "failed"
            task.error_message = error_msg
            task.completed_at = datetime.now()
        db.add(
            AiCallLog(
                model_id=model.id if model else None,
                task_id=task.id if task else None,
                model_name=model_name,
                type=record.type,
                caller="api_detection_submit",
                latency=latency,
                success=0,
                error_message=error_msg,
                request_data=ai_request,
            )
        )

    db.commit()
    db.refresh(record)

    # 守护告警 hook：命中 high/medium 且授权开启时自动产生告警并通知监护人
    if record.status == "completed" and record.risk_level in {"high", "medium"}:
        try:
            maybe_raise_alarm(db, user.id, record, background=background_tasks)
        except Exception:
            pass

    return success(
        {
            "record": detection_to_dict(record),
            "aiTask": {"id": str(task.id), "status": task.status} if task else None,
            "aiPending": ai_result is not None,
        },
        request_id=request.state.request_id,
    )


_MIME_BY_SUFFIX: dict[str, str] = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".gif": "image/gif", ".bmp": "image/bmp",
    ".mp3": "audio/mpeg", ".m4a": "audio/x-m4a", ".wav": "audio/wav",
    ".aac": "audio/aac", ".ogg": "audio/ogg", ".flac": "audio/flac",
    ".amr": "audio/amr", ".mp4": "video/mp4", ".mov": "video/quicktime",
    ".avi": "video/x-msvideo", ".mkv": "video/x-matroska", ".webm": "video/webm",
}


def _media_url_to_data_uri(media_url: str, media_root: Path) -> tuple[str, str | None]:
    """把 mediaUrl（/media/... 或 http://host/media/...）映射为本地文件并转 base64 DataURI，
    供本地网关 resolve_binary_path 识别。返回 (data_uri, mime_type)。"""
    path = urlsplit(media_url).path
    rel = path[len("/media/"):] if path.startswith("/media/") else path.lstrip("/")
    local = (media_root / rel).resolve()
    if not local.exists():
        raise FileNotFoundError(f"媒体文件不存在: {local}")
    mime_type = _MIME_BY_SUFFIX.get(local.suffix.lower())
    encoded = base64.b64encode(local.read_bytes()).decode("ascii")
    return f"data:{mime_type or 'application/octet-stream'};base64,{encoded}", mime_type


def _normalize_gateway_result(result: dict) -> dict:
    """与 /api/ai/detect 路由 normalize_result 保持一致的结构化规整。"""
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


@router.get("/records", summary="查询检测历史")
def records(
    request: Request,
    db: DbSession,
    user: CurrentUser,
    type: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(DetRecord).where(DetRecord.user_id == user.id).order_by(DetRecord.created_at.desc())
    if type and type != "all":
        stmt = stmt.where(DetRecord.type == type)
    rows, total = paginate(db, stmt, page, pageSize)
    return success(page_payload([detection_to_dict(item) for item in rows], total, page, pageSize), request_id=request.state.request_id)


@router.get("/records/{record_id}", summary="获取检测结果")
def record_detail(request: Request, record_id: int, db: DbSession, user: CurrentUser) -> dict:
    record = db.scalar(
        select(DetRecord)
        .options(selectinload(DetRecord.analysis_steps), selectinload(DetRecord.media_files), selectinload(DetRecord.ai_tasks))
        .where(DetRecord.id == record_id, DetRecord.user_id == user.id)
    )
    if record is None:
        raise BusinessException("检测记录不存在", code=40430, status_code=404)
    data = detection_to_dict(record)
    data["analysisSteps"] = [
        {
            "step": item.step_number,
            "name": item.step_name,
            "description": item.description,
            "result": item.result,
            "confidence": item.confidence,
            "status": item.status,
            "createdAt": datetime_to_str(item.created_at),
        }
        for item in sorted(record.analysis_steps, key=lambda item: item.step_number)
    ]
    data["mediaFiles"] = [
        {
            "id": str(item.id),
            "mediaType": item.media_type,
            "fileUrl": item.file_url,
            "fileSize": item.file_size,
            "duration": item.duration,
            "format": item.format,
            "metadata": item.media_metadata,
            "createdAt": datetime_to_str(item.created_at),
        }
        for item in record.media_files
    ]
    data["aiTasks"] = [
        {"id": str(item.id), "status": item.status, "modelId": str(item.model_id), "createdAt": datetime_to_str(item.created_at)}
        for item in record.ai_tasks
    ]
    return success({"record": data}, request_id=request.state.request_id)
