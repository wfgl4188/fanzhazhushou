# -*- coding: utf-8 -*-
"""服务配置：从 config.json 读取，支持环境变量覆盖。"""
import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = os.environ.get("APP_CONFIG", str(BASE_DIR / "config.json"))


class Config:
    def __init__(self, raw: dict):
        server = raw.get("server", {})
        models = raw.get("models", {})
        detect = raw.get("detect", {})
        explain = raw.get("explain", {})
        guard = raw.get("guard", {})

        self.host = server.get("host", "0.0.0.0")
        self.port = int(server.get("port", 8000))
        self.api_key = server.get("api_key", "")
        self.cors = bool(server.get("cors", True))

        self.classifier_path = self._resolve(models.get("classifier", "models/text_fraud_classifier"))
        self.explainer_path = self._resolve(os.environ.get("LLM_LOCAL_MODEL", models.get("explainer", r"D:\文本类模型\Qwen3-0.6B")))
        self.guard_path = self._resolve(models.get("guard", r"D:\文本类模型\Qwen3Guard-Gen-0.6B"))

        self.max_len = int(detect.get("max_len", 128))
        self.conf_normal = float(detect.get("conf_normal", 0.5))
        self.conf_high_risk = float(detect.get("conf_high_risk", 0.9))

        self.explain_local = bool(explain.get("local", True))
        self.explain_max_tokens = int(explain.get("max_new_tokens", 300))
        self.explain_temperature = float(explain.get("temperature", 0.5))
        self.api_key = os.environ.get("LLM_API_KEY", explain.get("api_key", ""))
        self.api_base = os.environ.get("LLM_BASE_URL", explain.get("api_base", "https://dashscope.aliyuncs.com/compatible-mode/v1"))
        self.api_model = os.environ.get("LLM_MODEL", explain.get("api_model", "qwen-plus"))

        self.guard_enabled = bool(guard.get("enabled", False))
        self.guard_max_tokens = int(guard.get("max_new_tokens", 128))

    @staticmethod
    def _resolve(path: str) -> str:
        """相对路径基于服务包根目录解析。"""
        p = Path(path)
        if p.is_absolute() or (BASE_DIR / p).exists():
            return str(p if p.is_absolute() else BASE_DIR / p)
        return str(p)


def load_config() -> Config:
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, encoding="utf-8") as f:
            raw = json.load(f)
    else:
        raw = {}
    return Config(raw)