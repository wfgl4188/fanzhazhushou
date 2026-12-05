# -*- coding: utf-8 -*-
"""反诈助手主动监控演示环境 · 后端服务

直接加载「反诈文本检测模型」中的 TextDetector（规则层 + MacBERT 分类 + 风险融合），
并在其上叠加 context_engine.ContextEngine：同一对话框的历史消息会被纳入复判，
防止骗子把套路拆到多轮里（单句都安全、连起来才是诈骗）绕过单句检测。

用法：
    python server.py            # 默认 0.0.0.0:8002
    python server.py --port 8002
"""
import argparse
import importlib.util
import json
import os
import sys
import threading
import time
import urllib.request

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
sys.path.insert(0, BASE_DIR)

# ---- 会话上下文引擎：把同一对话框的历史消息纳入研判，防「分散信息」绕过单句检测 ----
from context_engine import DISCLAIMER, ContextEngine  # noqa: E402

# ---- 反诈文本检测模型路径（相对于本文件定位，移动整个 teamwork 目录也能工作）----
MODEL_PKG_DIR = os.path.normpath(os.path.join(
    BASE_DIR, "..", "反诈文本检测模型", "反诈文本检测模型"))
DETECTOR_PY = os.path.join(MODEL_PKG_DIR, "app", "detector.py")
CLASSIFIER_DIR = os.path.join(MODEL_PKG_DIR, "models", "text_fraud_classifier")


def _load_detector_module():
    """按文件路径直接加载 detector.py，避免依赖包内相对导入。"""
    spec = importlib.util.spec_from_file_location("fraud_detector", DETECTOR_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


app = FastAPI(title="反诈助手主动监控演示环境", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_state = {
    "ready": False,
    "error": "",
    "detector": None,
    "context": None,      # ContextEngine 实例
    "load_seconds": 0.0,
}
_infer_lock = threading.Lock()

# ---- 主后端预警推送（反诈助手后端 8001，可用环境变量覆盖；置空则关闭推送）----
BACKEND_ALERT_URL = os.environ.get(
    "FRAUD_BACKEND_ALERT_URL", "http://127.0.0.1:8001/api/fraud/alert/report"
)
# 演示端风险等级 → 主后端风险等级
_RISK_MAP = {"高": "high", "中": "medium", "低": "low"}
# 达到该等级才推送（低及以上全部推送，安全不推送）
_PUSH_LEVELS = {"高", "中", "低"}


def _push_alert(result: dict, sender: str | None, source: str) -> None:
    """把检测结果推送到主后端，供小程序轮询预警。失败静默，不影响演示。

    hit_rules 里会带上 `上下文·xxx` 标签，让小程序端弹窗也能看到
    「跨句套路判定 / 风险升级」这一层依据。
    """
    if not BACKEND_ALERT_URL:
        return
    risk = _RISK_MAP.get(result.get("risk_level", ""))
    if risk is None:
        return
    hit_rules = list(result.get("rule_hits") or [])
    for tag in result.get("context_tags") or []:
        if tag not in hit_rules:
            hit_rules.append(tag)
    payload = {
        "content": result.get("text", ""),
        "source": source if source in {"sms", "wechat", "qq"} else "wechat",
        "sender": sender or "主动监控演示",
        "risk_level": risk,
        "risk_score": round(float(result.get("confidence", 0)) * 100, 1),
        "fraud_type": result.get("fraud_type"),
        "suggestion": result.get("suggestion"),
        "hit_rules": hit_rules,
        "timestamp": int(time.time() * 1000),
    }

    def _send() -> None:
        try:
            req = urllib.request.Request(
                BACKEND_ALERT_URL,
                data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                print(f"[PUSH] 预警已推送主后端: id={json.loads(resp.read())['data']['id']} ({risk})")
        except Exception as e:  # noqa: BLE001
            print(f"[PUSH] 主后端不可达，预警未推送（不影响演示）: {e}")

    threading.Thread(target=_send, daemon=True).start()


def _warmup():
    t0 = time.time()
    try:
        if not os.path.isfile(DETECTOR_PY):
            raise FileNotFoundError(f"未找到检测模块: {DETECTOR_PY}")
        if not os.path.isdir(CLASSIFIER_DIR):
            raise FileNotFoundError(f"未找到分类模型: {CLASSIFIER_DIR}")
        mod = _load_detector_module()
        detector = mod.TextDetector(CLASSIFIER_DIR)
        # 预热一次推理，避免首条消息卡顿
        detector.detect("你好，周末一起吃饭")
        _state["detector"] = detector
        _state["context"] = ContextEngine(detector)
        _state["ready"] = True
        _state["load_seconds"] = round(time.time() - t0, 1)
        print(f"[OK] 反诈检测模型加载完成（{_state['load_seconds']}s），上下文关联监控已就绪")
    except Exception as e:  # noqa: BLE001
        _state["error"] = str(e)
        print(f"[ERROR] 模型加载失败: {e}")


class DetectRequest(BaseModel):
    text: str
    sender: str | None = None    # 场景联系人/来电号码，用于预警展示
    source: str = "wechat"       # wechat=聊天场景 sms=来电场景
    session_id: str | None = None  # 同一对话框的唯一标识；不传则按 sender 兜底，上下文不生效于跨联系人
    role: str = "other"          # other=对方发来的消息 / self=被守护人自己的发言
    with_context: bool = True    # 关闭则退化为纯单句检测（用于对比演示）


@app.get("/api/health")
def health():
    return {
        "ready": _state["ready"],
        "error": _state["error"],
        "load_seconds": _state["load_seconds"],
        "classifier_dir": CLASSIFIER_DIR,
        "backend_alert_url": BACKEND_ALERT_URL,
        "sessions": _state["context"].session_count() if _state["context"] else 0,
        "disclaimer": DISCLAIMER,
    }


class SessionResetRequest(BaseModel):
    session_id: str | None = None   # 不传则清空所有会话


@app.post("/api/session/reset")
def session_reset(req: SessionResetRequest):
    """重置会话上下文：切换联系人/重播剧本时调用，避免上一轮对话串味。"""
    engine = _state["context"]
    if engine is None:
        return {"ok": False, "error": "model loading"}
    if req.session_id:
        return {"ok": True, "reset": engine.reset_session(req.session_id)}
    return {"ok": True, "cleared": engine.clear_sessions()}


@app.get("/api/session/{session_id}")
def session_detail(session_id: str):
    """查看某会话已累积的上下文（演示端「上下文监控」面板用）。"""
    engine = _state["context"]
    if engine is None:
        return {"ok": False, "error": "model loading"}
    session = engine.get_session(session_id)
    return {
        "ok": True,
        "session_id": session_id,
        "turns": [
            {"seq": t.seq, "role": t.role, "text": t.text, "risk": t.risk,
             "stages": [h["stage"] for h in t.stages]}
            for t in session.turns
        ],
    }


@app.post("/api/detect")
def detect(req: DetectRequest):
    text = (req.text or "").strip()
    if not text:
        return {"ok": False, "error": "empty text"}
    if not _state["ready"]:
        return {"ok": False, "error": _state["error"] or "model loading"}
    t0 = time.time()
    with _infer_lock:
        result = _state["context"].analyze(
            text,
            session_id=req.session_id,
            role=req.role if req.role in {"other", "self"} else "other",
            sender=req.sender,
            with_context=req.with_context,
        )
    result["ok"] = True
    result["elapsed_ms"] = round((time.time() - t0) * 1000)
    result["disclaimer"] = DISCLAIMER
    if result["risk_level"] in _PUSH_LEVELS:
        _push_alert(result, req.sender, req.source)
    return result


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def main():
    if sys.stdout.encoding and "utf" not in sys.stdout.encoding.lower():
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="反诈助手主动监控演示环境")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8002)
    args = parser.parse_args()

    print("正在加载反诈文本检测模型（MacBERT），请稍候...")
    threading.Thread(target=_warmup, daemon=True).start()

    import uvicorn
    print(f"演示环境地址: http://127.0.0.1:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
