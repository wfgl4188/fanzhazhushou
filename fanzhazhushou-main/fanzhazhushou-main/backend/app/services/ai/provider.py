import asyncio
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.core.config import Settings, get_settings
from app.services.ai.base import AIProvider, AIProviderError


class HttpAIProvider(AIProvider):
    def __init__(self, settings: Settings, base_url: str | None = None,
                 token: str | None = None, timeout: int | None = None,
                 detect_path: str = "/detect"):
        base_url = base_url or settings.ai_service_base_url
        if not base_url:
            raise ValueError("AI service base URL is required")
        self.base_url = base_url.rstrip("/")
        self.token = token if token is not None else settings.ai_service_token
        self.timeout = timeout or settings.ai_service_timeout_seconds
        self.detect_path = detect_path

    async def detect(self, payload: dict[str, Any]) -> dict[str, Any]:
        return await asyncio.to_thread(self._post_json, self.detect_path, payload)

    async def chat(self, messages: list[dict[str, Any]], context: dict[str, Any] | None = None) -> dict[str, Any]:
        return await asyncio.to_thread(self._post_json, "/chat", {"messages": messages, "context": context or {}})

    def _post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        request = Request(f"{self.base_url}{path}", data=body, headers=headers, method="POST")
        try:
            with urlopen(request, timeout=self.timeout) as response:
                response_body = response.read().decode("utf-8")
        except HTTPError as exc:
            raise AIProviderError(f"AI service HTTP {exc.code}: {exc.reason}") from exc
        except URLError as exc:
            raise AIProviderError(f"AI service unavailable: {exc.reason}") from exc
        except TimeoutError as exc:
            raise AIProviderError("AI service request timeout") from exc

        try:
            data = json.loads(response_body)
        except json.JSONDecodeError as exc:
            raise AIProviderError("AI service returned invalid JSON") from exc
        return normalize_ai_response(data)


class LocalAIProvider(HttpAIProvider):
    """本地模型网关 Provider。

    将「反诈助手」AI 检测链路指向本机聚合网关（backend/local_ai_gateway/gateway.py），
    由网关把 image / text / audio 分别路由到图片识别模型3.0、反诈文本检测模型、鉴别语音模型，
    实现真实推理替代 Noop 占位。三个模型的加载在网关独立进程内懒加载。
    """

    def __init__(self, settings: Settings):
        if not settings.ai_local_gateway_url:
            raise ValueError("AI_LOCAL_GATEWAY_URL is required for local provider")
        super().__init__(
            settings,
            base_url=settings.ai_local_gateway_url,
            timeout=settings.ai_local_gateway_timeout_seconds,
            detect_path="/detect",
        )


class NoopAIProvider(AIProvider):
    async def detect(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {
            "risk_level": "none",
            "score": 0,
            "category": "unclassified",
            "analysis": "AI service is not configured. This is a neutral placeholder response from backend gateway.",
            "suggestion": "Configure AI_SERVICE_BASE_URL to enable real model inference.",
            "provider_status": "not_configured",
        }

    async def chat(self, messages: list[dict[str, Any]], context: dict[str, Any] | None = None) -> dict[str, Any]:
        raise AIProviderError("AI chat service is not configured")


def normalize_ai_response(data: dict[str, Any]) -> dict[str, Any]:
    payload = data.get("data") if isinstance(data.get("data"), dict) else data
    return {
        "risk_level": payload.get("risk_level") or payload.get("riskLevel") or "none",
        "score": payload.get("score") if payload.get("score") is not None else payload.get("risk_score", 0),
        "category": payload.get("category") or payload.get("fraud_type") or payload.get("fraudType") or "unclassified",
        "analysis": payload.get("analysis") or payload.get("reason") or "",
        "suggestion": payload.get("suggestion") or "",
        "raw": data,
    }


def get_ai_provider() -> AIProvider:
    settings = get_settings()
    mode = (settings.ai_provider or "auto").strip().lower()
    if settings.ai_local_gateway_url and mode in {"auto", "local"}:
        return LocalAIProvider(settings)
    if settings.ai_service_base_url and mode in {"auto", "http"}:
        return HttpAIProvider(settings)
    return NoopAIProvider()
