# -*- coding: utf-8 -*-
"""
本地模型网关（Local AI Gateway）
================================

将三个本地模型聚合为一个统一 HTTP 服务，供「反诈助手」后端 AI 检测模块
（backend/app/services/ai/provider.py）通过 HttpAIProvider / LocalAIProvider
真实推理调用，替代原来的 Noop 占位。

三个模型：
  1. 图片识别模型3.0   -> image 检测（AI 生成图检测，EfficientNet-B0 4-seed 集成）
  2. 反诈文本检测模型   -> text  检测（MacBERT 诈骗文本分类）
  3. 鉴别语音模型       -> audio 检测（AASIST AI 合成语音检测）
  4. 图片篡改检测模型T3 -> image_tamper 检测（TruFor 像素级篡改定位 + OCR 字段融合）

接口：
  POST /detect
  body: {
    "task_id": int, "record_id": int, "user_id": int,
    "input_type": "text" | "image" | "image_tamper" | "audio" | "video",
    "content": str,          # text: 原文；image/audio/video: base64(DataURI或裸) 或本地绝对路径
    "metadata": {...} | null,
    "model": {...} | null
  }
  resp: {
    "risk_level": "high"|"medium"|"low"|"none",
    "score": float(0-100),
    "category": str,
    "analysis": str,
    "suggestion": str,
    "raw": {...}
  }

启动：
  .venv\\Scripts\\python gateway.py --host 127.0.0.1 --port 8100
"""

import argparse
import base64
import binascii
import io
import os
import sys
from pathlib import Path

# 预先加载 torch：T3(tamper)/audio 均依赖 torch，若任一模型先导入 paddleocr 再加载 torch，
# 会触发 torch\lib\shm.dll WinError 127 的 DLL 冲突（paddle 污染进程 DLL 环境）。
import torch  # noqa: E402,F401

# ---- 默认模型根目录：优先取环境变量，缺省沿用本机路径 ----
IMG_MODEL_DIR = Path(os.environ.get("LOCAL_IMG_MODEL_DIR", r"C:\Users\fgl\Desktop\暑期teamwork\图片识别模型3.0"))
TEXT_MODEL_DIR = Path(os.environ.get("LOCAL_TEXT_MODEL_DIR", r"C:\Users\fgl\Desktop\暑期teamwork\反诈文本检测模型\反诈文本检测模型"))
AUDIO_MODEL_DIR = Path(os.environ.get("LOCAL_AUDIO_MODEL_DIR", r"C:\Users\fgl\Desktop\暑期teamwork\鉴别语音模型\voice_model_package"))
# 语音模型权重：对抗训练版（默认）或基线版
AUDIO_WEIGHT = os.environ.get("LOCAL_AUDIO_WEIGHT", "best_model_phone_robust_adv.pth")

# ---- 图片篡改检测（T3）：TruFor 像素级篡改定位 + OCR 字段融合，自包含目录见 C:\...\图片篡改检测模型T3 ----
TAMPER_MODEL_DIR = Path(os.environ.get("LOCAL_T3_TAMPER_MODEL_DIR", r"C:\Users\fgl\Desktop\暑期teamwork\图片篡改检测模型T3"))
# 环境变量覆盖 TruFor 权重路径（与 infer.py 约定一致）
TAMPER_MODEL_FILE = os.environ.get("LOCAL_T3_TAMPER_MODEL_FILE", "")
TAMPER_BACKBONE = os.environ.get("LOCAL_T3_TAMPER_BACKBONE", "")
TAMPER_NP_WEIGHTS = os.environ.get("LOCAL_T3_TAMPER_NP_WEIGHTS", "")

# ---- 视频深伪检测：T5（timm EfficientNet-B0，自包含目录见 C:\...\视频深伪检测模型T5）----
# 2026-09-18：原 MesoNet(Meso4_DF) 已按评测结论移除，视频链路改用 T5。
# 若需临时切回 MesoNet，设置 LOCAL_VIDEO_BACKEND=mesonet 并把 MESONET_DIR 指回备份目录即可。
VIDEO_BACKEND = os.environ.get("LOCAL_VIDEO_BACKEND", "t5").lower()
T5_MODEL_DIR = Path(os.environ.get("LOCAL_T5_MODEL_DIR", r"C:\Users\fgl\Desktop\暑期teamwork\视频深伪检测模型T5"))
# 向后兼容：保留旧变量名，供仍在用 MESONET_* 的环境变量/脚本读取
MESONET_DIR = Path(os.environ.get("MESONET_DIR", r"C:\Users\fgl\Desktop\暑期teamwork\MesoNet"))
MESONET_WEIGHT = os.environ.get("MESONET_WEIGHT", "weights/Meso4_DF.h5")
# 视频均匀抽帧样本数（T5 默认 8 帧，MesoNet 默认 20 帧）
T5_FRAME_SAMPLE = int(os.environ.get("LOCAL_T5_FRAME_SAMPLE", "8"))
MESONET_FRAME_SAMPLE = int(os.environ.get("MESONET_FRAME_SAMPLE", "20"))

PORT = int(os.environ.get("LOCAL_AI_GATEWAY_PORT", "8100"))


# ==================== 模型加载（懒加载，首次调用才载入） ====================

def _load_image_detector():
    """加载图片识别模型 detect()。"""
    sys.path.insert(0, str(IMG_MODEL_DIR))
    import importlib
    infer = importlib.import_module("infer")
    return infer.detect


def _load_text_detector():
    """加载反诈文本检测 Pipeline。"""
    sys.path.insert(0, str(TEXT_MODEL_DIR))
    from app.config import load_config
    from app.pipeline import Pipeline
    return Pipeline(load_config())


def _load_audio_detector():
    """加载语音深伪检测 AASIST。"""
    sys.path.insert(0, str(AUDIO_MODEL_DIR))
    import torch
    from model import AASIST
    weight_path = AUDIO_MODEL_DIR / AUDIO_WEIGHT
    if not weight_path.exists():
        raise FileNotFoundError(f"语音权重不存在: {weight_path}")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = AASIST().to(device)
    checkpoint = torch.load(str(weight_path), map_location=device, weights_only=False)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()
    return model, device


# 全局缓存：首次调用加载后不再卸载
_image_detect = None
_text_pipeline = None
_audio_model = None
_video_classifier = None
_tamper_detector = None


def _load_tamper_detector():
    """加载图片篡改检测 ImageTamperDetector（T3，TruFor+OCR 融合）。

    用独立模块名 infer_t3 加载，避免与图片识别模型3.0 的 infer 模块名冲突。
    """
    sys.path.insert(0, str(TAMPER_MODEL_DIR))
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "infer_t3", str(TAMPER_MODEL_DIR / "infer.py")
    )
    infer_t3 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(infer_t3)
    kwargs = {}
    if TAMPER_MODEL_FILE:
        kwargs["trufor_model_file"] = TAMPER_MODEL_FILE
    if TAMPER_BACKBONE:
        kwargs["backbone_path"] = TAMPER_BACKBONE
    if TAMPER_NP_WEIGHTS:
        kwargs["np_weights_path"] = TAMPER_NP_WEIGHTS
    return infer_t3.ImageTamperDetector(**kwargs)


def _get_tamper_detector():
    global _tamper_detector
    if _tamper_detector is None:
        _tamper_detector = _load_tamper_detector()
    return _tamper_detector


def _load_video_detector():
    """加载视频深伪检测后端（懒加载）。

    默认 T5（timm EfficientNet-B0，见 infer.py）；LOCAL_VIDEO_BACKEND=mesonet 时回退到 MesoNet。
    返回 dict: {"backend": "t5"|"mesonet", "impl": 模块或检测器实例}
    """
    if VIDEO_BACKEND == "mesonet":
        sys.path.insert(0, str(MESONET_DIR))
        import meso_video_detect as meso
        meso.MESONET_HOME = MESONET_DIR
        return {"backend": "mesonet", "impl": meso}

    sys.path.insert(0, str(T5_MODEL_DIR))
    import infer as t5_infer
    return {"backend": "t5", "impl": t5_infer.DeepFakeDetector()}


def _get_video_detector():
    global _video_classifier
    if _video_classifier is None:
        _video_classifier = _load_video_detector()
    return _video_classifier


def _get_image_detect():
    global _image_detect
    if _image_detect is None:
        _image_detect = _load_image_detector()
    return _image_detect


def _get_text_pipeline():
    global _text_pipeline
    if _text_pipeline is None:
        _text_pipeline = _load_text_detector()
    return _text_pipeline


def _get_audio_model():
    global _audio_model
    if _audio_model is None:
        _audio_model = _load_audio_detector()
    return _audio_model


# ==================== 输入解析 ====================

def resolve_binary_path(content: str, metadata: dict | None) -> str:
    """把 content（base64 DataURI / 裸 base64 / 本地绝对路径）解析为本地文件路径。"""
    if "base64," in content:
        raw = content.split("base64,", 1)[1]
    else:
        # 无法判定时先尝试按本地路径直接使用
        raw = content
        if len(raw) < 4096 and not raw.startswith("/") and not raw.startswith("\\"):
            p = Path(raw)
            if p.exists():
                return str(p)

    try:
        data = base64.b64decode(raw, validate=False)
    except (binascii.Error, ValueError) as exc:
        # 非 base64，按绝对路径尝试
        p = Path(content)
        if p.exists():
            return str(p)
        raise ValueError(f"content 既不是合法 base64 也不是存在的文件路径: {exc}")

    # 写入临时文件供模型读取
    suffix = ".png"
    if metadata:
        suffix = {
            "image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp",
            "image/bmp": ".bmp", "audio/wav": ".wav", "audio/mpeg": ".mp3",
            "audio/mp3": ".mp3", "audio/x-m4a": ".m4a", "audio/aac": ".aac",
            "video/mp4": ".mp4", "video/x-msvideo": ".avi", "video/quicktime": ".mov",
            "video/x-matroska": ".mkv",
        }.get(metadata.get("mime_type") or metadata.get("file_type") or "", suffix)
        if metadata.get("input_type") == "audio":
            suffix = ".wav" if suffix == ".png" else suffix
        if metadata.get("input_type") == "image":
            suffix = ".jpg" if suffix == ".png" else suffix
    tmp_dir = Path(os.environ.get("LOCAL_AI_GATEWAY_TMP", str(Path.home() / "local_ai_gateway_tmp")))
    tmp_dir.mkdir(parents=True, exist_ok=True)
    target = tmp_dir / f"sample{suffix}"
    target.write_bytes(data)
    return str(target)


# ==================== 三种类型推理 ====================

def detect_text(content: str) -> dict:
    pipeline = _get_text_pipeline()
    result = pipeline.run(content, explain=False, guard=False)  # 精简版，不用 Qwen3 解释/兜底
    # 映射文本模型输出 -> 网关统一字段
    risk_level = str(result.get("risk_level", "低")).strip()
    risk_map = {"安全": "none", "低": "low", "中": "medium", "高": "high"}
    level = risk_map.get(risk_level, "low")
    score = round(float(result.get("confidence", 0) or 0) * 100, 2)
    reasons = result.get("reasons") or []
    analysis = result.get("analysis") or "；".join(str(r) for r in reasons) or "文本检测完成"
    return {
        "risk_level": level,
        "score": min(max(score, 0), 100),
        "category": str(result.get("fraud_type") or "unclassified"),
        "analysis": analysis,
        "suggestion": str(result.get("suggestion") or ""),
        "raw": result,
    }


def detect_image(content: str, metadata: dict | None) -> dict:
    path = resolve_binary_path(content, metadata)
    detect = _get_image_detect()
    result = detect(path)  # {"is_fake": bool, "ai_rate": float}
    is_fake = bool(result["is_fake"])
    ai_rate = round(float(result["ai_rate"]), 4)
    return {
        "risk_level": "high" if is_fake else "none",
        "score": round(ai_rate * 100, 2),
        "category": "ai_generated_image" if is_fake else "natural_image",
        "analysis": f"图片AI生成检测完成：AI生成概率 {ai_rate:.2%}（阈值 50%），判定为{'AI生成' if is_fake else '自然/真实图片'}。",
        "suggestion": "疑似AI生成内容，请谨慎核验来源。" if is_fake else "未发现AI生成特征。",
        "raw": result,
    }


def detect_image_tamper(content: str, metadata: dict | None) -> dict:
    """图片篡改检测（T3，TruFor 像素级定位 + OCR 字段融合）。

    与 detect_image（T2 AI 生成图检测）互补：T2 判断整图是否 AI 生成，
    T3 定位图片内局部篡改/拼接区域。
    """
    path = resolve_binary_path(content, metadata)
    detector = _get_tamper_detector()
    try:
        result = detector.detect(path)
    except Exception as exc:
        import traceback as _tb
        try:
            with open(r"C:\Users\fgl\AppData\Roaming\Tencent\Marvis\User\oAN1i2TWdWlrEyj6XKy6BrOFqNwY\workspace\conv_3ea5a1ccabe24cf99da9c3b19fdfe0fc\temp\gateway_t3_diag.log", "w", encoding="utf-8") as _f:
                _f.write(_tb.format_exc())
                _f.write("\n--- sys.path ---\n")
                _f.write("\n".join(repr(p) for p in sys.path))
                _f.write("\n--- PATH ---\n")
                _f.write(os.environ.get("PATH", ""))
                _f.write("\n--- add_dll_directory ---\n")
                try:
                    _f.write("\n".join(repr(p) for p in os.environ.get("PATH", "").split(os.pathsep)))
                except Exception:
                    pass
        except Exception:
            pass
        return {
            "risk_level": "none",
            "score": 0,
            "category": "image_tamper_error",
            "analysis": f"图片篡改检测执行失败: {exc}",
            "suggestion": "请确认图片可读且格式受支持（png/jpg/webp/bmp）。",
            "raw": {"error": str(exc)},
        }
    # infer.py 已输出统一风险结构（risk_level/score/category/analysis/suggestion/raw）
    return {
        "risk_level": result.get("risk_level", "none"),
        "score": round(float(result.get("score") or 0), 2),
        "category": result.get("category", "image_tamper_unknown"),
        "analysis": result.get("analysis", "图片篡改检测完成。"),
        "suggestion": result.get("suggestion", ""),
        "raw": result.get("raw", result),
    }


def detect_audio(content: str, metadata: dict | None) -> dict:
    path = resolve_binary_path(content, metadata)
    import torch
    import numpy as np
    import librosa

    model, device = _get_audio_model()
    try:
        audio, _ = librosa.load(path, sr=16000, mono=True)
    except Exception as exc:
        return {
            "risk_level": "none",
            "score": 0,
            "category": "audio_parse_error",
            "analysis": f"音频解析失败: {exc}",
            "suggestion": "请上传有效音频文件（wav/mp3/m4a 等）。",
            "raw": {"error": str(exc)},
        }
    audio_len = 48000  # 3s @ 16k
    if len(audio) > audio_len:
        audio = audio[:audio_len]
    else:
        audio = np.pad(audio, (0, audio_len - len(audio)), "constant")
    x = torch.FloatTensor(audio).unsqueeze(0).to(device)
    with torch.no_grad():
        prob = torch.softmax(model(x), dim=1)[0][1].item()  # 合成概率
    is_fake = prob > 0.5
    return {
        "risk_level": "high" if is_fake and prob > 0.9 else ("medium" if is_fake else "none"),
        "score": round((prob if is_fake else 1 - prob) * 100, 2),
        "category": "ai_synthetic_voice" if is_fake else "real_human_voice",
        "analysis": f"语音AI合成检测完成：合成概率 {prob:.2%}，判定为{'AI合成语音' if is_fake else '真实人声'}。",
        "suggestion": "疑似AI合成语音，谨慎核实对方身份。" if is_fake else "未检测到AI合成特征。",
        "raw": {"is_fake": is_fake, "confidence": round(prob if is_fake else 1 - prob, 4)},
    }


def _video_ascii_copy(path: str) -> str:
    """OpenCV VideoCapture 对中文路径支持差，含非 ASCII 字符时先复制到临时目录再读。"""
    p = Path(path)
    if not any(ord(ch) > 127 for ch in str(p)):
        return str(p)
    import shutil
    tmp_dir = Path(os.environ.get("LOCAL_AI_GATEWAY_TMP", str(Path.home() / "local_ai_gateway_tmp")))
    tmp_dir.mkdir(parents=True, exist_ok=True)
    target = tmp_dir / f"video_{abs(hash(str(p))) & 0xFFFFFFFFFFFFFFF}{p.suffix.lower() or '.mp4'}"
    shutil.copy2(str(p), str(target))
    return str(target)


def _no_face_result(raw: dict) -> dict:
    return {
        "risk_level": "none",
        "score": 0,
        "category": "no_face_found",
        "analysis": f"从视频 {raw.get('total_frames', 0)} 帧中未检测到可用画面，无法判定。",
        "suggestion": "请上传有人脸的正面视频。",
        "raw": raw,
    }


def detect_video(content: str, metadata: dict | None) -> dict:
    """视频深伪检测：抽帧 → 人脸 → 模型 → 统一风险映射。

    后端由 LOCAL_VIDEO_BACKEND 决定：
      t5（默认） : T5 EfficientNet-B0，输出 fake_prob 直接就是伪造概率
      mesonet    : MesoNet Meso4，sigmoid≈1 表示真实，伪造概率 = 1 - 模型输出
    """
    path = _video_ascii_copy(resolve_binary_path(content, metadata))
    try:
        # 模型加载一并纳入保护：模型目录缺失时降级为错误响应，而不是整个接口 500
        backend = _get_video_detector()
        if backend["backend"] == "t5":
            result = backend["impl"].predict_video(path, num_frames=T5_FRAME_SAMPLE)
            frames_ok = int(result.get("frames") or 0)
            if frames_ok == 0:
                return _no_face_result(result)
            probs = [float(p) for p in result.get("per_frame", [])]
            fake_score = min(max(float(result.get("fake_prob") or 0.0), 0.0), 1.0)
            fake_ratio = round(sum(1 for p in probs if p >= 0.5) / frames_ok, 4)
            raw = {"backend": "t5", "frames": frames_ok,
                   "fake_prob": round(fake_score, 4), "per_frame": [round(p, 4) for p in probs]}
            model_name = "T5"
        else:
            meso = backend["impl"]
            classifier = meso.load_mesonet(MESONET_WEIGHT)
            result = meso.predict_media(classifier, path, sample_count=MESONET_FRAME_SAMPLE)
            frames_ok = int(result.get("frames_ok") or 0)
            if frames_ok == 0:
                return _no_face_result(result)
            realness = max(float(result.get("score") or 0.0), 0.0)
            fake_score = 1.0 - realness
            probs = [float(p) for p in result.get("probs", [])]
            fake_ratio = round(sum(1 for p in probs if p < 0.5) / frames_ok, 4)
            raw = dict(result, backend="mesonet")
            model_name = "MesoNet"
    except Exception as exc:
        return {
            "risk_level": "none",
            "score": 0,
            "category": "video_detect_error",
            "analysis": f"视频检测执行失败: {exc}",
            "suggestion": "请确认视频文件可读且格式受支持（mp4/avi/mov/mkv）。",
            "raw": {"error": str(exc)},
        }

    is_fake = fake_score > 0.5

    # 与 image/audio 返回结构对齐：risk_level/score/category/analysis/suggestion/raw
    return {
        "risk_level": "high" if is_fake and fake_ratio >= 0.5 else ("medium" if is_fake else "none"),
        "score": round(min(max(fake_score, 0.0), 1.0) * 100, 2),
        "category": "deepfake_video" if is_fake else "real_video_face",
        "analysis": (
            f"视频深伪检测完成（{model_name}）：{frames_ok} 帧参与判定，"
            f"伪造概率均值 {fake_score:.2%}，伪造帧占比 {fake_ratio:.0%}（阈值 50%），"
            f"判定为{'AI/深伪篡改视频' if is_fake else '真实视频'}。"
        ),
        "suggestion": "疑似通过 Deepfake/Face2Face 等手段篡改的视频，请核验来源与完整性。" if is_fake else "未检测到视频深伪特征。",
        "raw": raw,
    }


def dispatch(payload: dict) -> dict:
    input_type = str(payload.get("input_type") or "text").lower()
    content = str(payload.get("content") or "")
    metadata = payload.get("metadata") or {}
    if not content:
        return {
            "risk_level": "none", "score": 0, "category": "empty",
            "analysis": "content 为空", "suggestion": "", "raw": {},
        }
    if input_type == "image":
        return detect_image(content, metadata)
    if input_type == "image_tamper":
        return detect_image_tamper(content, metadata)
    if input_type == "audio":
        return detect_audio(content, metadata)
    if input_type == "video":
        return detect_video(content, metadata)
    return detect_text(content)


# ==================== FastAPI 服务 ====================

def create_app():
    from fastapi import FastAPI
    from pydantic import BaseModel, Field
    from typing import Any, Literal, Optional

    app = FastAPI(title="本地模型网关 (Local AI Gateway)")

    class DetectIn(BaseModel):
        task_id: Optional[int] = None
        record_id: Optional[int] = None
        user_id: Optional[int] = None
        input_type: Literal["text", "image", "image_tamper", "audio", "video"] = "text"
        content: str = Field(min_length=1)
        metadata: Optional[dict[str, Any]] = None
        model: Optional[dict[str, Any]] = None

    @app.get("/health")
    def health():
        return {
            "status": "ok",
            "img_model": str(IMG_MODEL_DIR),
            "img_tamper_model": str(TAMPER_MODEL_DIR),
            "text_model": str(TEXT_MODEL_DIR),
            "audio_model": str(AUDIO_MODEL_DIR),
            "video_model": (f"t5: {T5_MODEL_DIR}" if VIDEO_BACKEND == "t5"
                            else f"mesonet: {MESONET_DIR} / {MESONET_WEIGHT}"),
        }

    @app.post("/detect")
    async def detect(payload: DetectIn):
        result = dispatch(payload.model_dump())
        result["provider"] = "local-models-gateway"
        return result

    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="本地模型网关")
    parser.add_argument("--host", default=os.environ.get("LOCAL_AI_GATEWAY_HOST", "127.0.0.1"))
    parser.add_argument("--port", default=PORT, type=int)
    args = parser.parse_args()

    import uvicorn
    print(f"本地模型网关启动于 http://{args.host}:{args.port}")
    print(f"图片模型: {IMG_MODEL_DIR}")
    print(f"文本模型: {TEXT_MODEL_DIR}")
    print(f"语音模型: {AUDIO_MODEL_DIR} ({AUDIO_WEIGHT})")
    uvicorn.run(create_app(), host=args.host, port=args.port)


if __name__ == "__main__":
    main()
