"""小程序 — AI 聊天 API

扩展口设计：
  - provider：通过 get_ai_provider() 切换 AI 后端，无需改此文件
  - context：ChatSendIn.context 可注入用户画像、近期风险记录等
  - suggestions：GET /chat/suggestions 后续可按用户画像个性化推荐
  - streaming：预留 streaming 字段，后续接入 SSE 时启用
"""

import re
from typing import Any

from fastapi import APIRouter, Request
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.api.v1.app_utils import detection_to_dict
from app.core.responses import success
from app.models import DetRecord
from app.schemas.app import ChatSendIn
from app.services.ai.base import AIProviderError
from app.services.ai.provider import get_ai_provider
from sqlalchemy import func

router = APIRouter(prefix="/chat", tags=["小程序-AI聊天"])

# ── 内置关键词 → 风险提示（AI 未配置时的本地降级） ──

HIGH_RISK_KEYWORDS = ["转账", "验证码", "冻结", "安全账户", "保证金", "屏幕共享", "下载会议"]
MEDIUM_RISK_KEYWORDS = ["客服", "退款", "链接", "二维码", "扫码", "兼职", "刷单", "投资"]


def _local_chat_reply(user_message: str, recent_risks: list[dict] | None = None) -> dict[str, Any]:
    """本地关键词匹配 — AI 服务不可用时的降级方案（拓展口：替换为真实 AI）"""
    content = user_message or ""
    is_high = any(kw in content for kw in HIGH_RISK_KEYWORDS)
    is_medium = any(kw in content for kw in MEDIUM_RISK_KEYWORDS)

    if is_high:
        reply = "⚠️ 我检测到高风险关键词（转账/验证码/安全账户等）。这类话术是诈骗的典型特征，建议你立即暂停操作，不要透露任何个人信息。"
        risk = {
            "level": "高风险",
            "theme": "danger",
            "reasons": [
                "对话中出现转账或验证码相关要求",
                "可能冒充官方客服或机构人员",
                "通过紧迫措辞催促立即处理",
            ],
            "advices": ["不要继续操作，暂停所有转账行为", "通过官方 App 或 96110 电话核实", "保存聊天和通话证据，提醒家人"],
        }
    elif is_medium:
        reply = "🔍 我注意到一些需要留意的关键词（客服/退款/链接等）。虽然不一定是诈骗，但建议你通过官方渠道核实后再操作。"
        risk = {
            "level": "中风险",
            "theme": "warning",
            "reasons": ["信息来源仍需进一步确认", "存在诱导点击或继续沟通的可能", "缺少官方渠道佐证"],
            "advices": ["先不要点击陌生链接或扫码", "通过官方 App 核实对方身份", "必要时拨打 96110 咨询"],
        }
    else:
        reply = "感谢你的描述。我暂时没有发现明显的高危信号，但还是建议你保持警惕：不轻信、不转账、不透露验证码。如有更多细节，可以继续告诉我。"
        risk = None

    # 生成追问建议
    suggestions = _generate_suggestions(content, is_high or is_medium)

    return {"reply": reply, "risk": risk, "suggestions": suggestions}


def _generate_suggestions(user_message: str, has_risk: bool) -> list[str]:
    """根据用户消息和风险状态生成追问建议（拓展口：后续接入 AI 动态生成）"""
    common = ["如何核实对方身份？", "遇到诈骗应该怎么办？"]
    if has_risk:
        specific = ["这是假客服吗？"]
        if "转账" in user_message or "验证码" in user_message:
            specific = ["要不要转账？"] + specific
        if "链接" in user_message or "二维码" in user_message:
            specific = ["这个链接安全吗？"] + specific
        return (specific + common)[:4]
    return common[:3]


def _build_user_context(db, user_id: int) -> dict[str, Any]:
    """构建用户上下文（拓展口：注入用户画像、近期风险等）"""
    recent = db.scalars(
        select(DetRecord)
        .where(DetRecord.user_id == user_id)
        .order_by(DetRecord.created_at.desc())
        .limit(5)
    ).all()
    return {
        "recentDetections": [detection_to_dict(d) for d in recent],
        "highRiskCount": sum(1 for d in recent if d.risk_level == "high"),
        "totalDetections": len(recent),
    }


# ── 端点 ──────────────────────────────────────────


@router.post("/send", summary="发送聊天消息")
async def send_message(payload: ChatSendIn, request: Request, db: DbSession, user: CurrentUser) -> dict:
    """发送消息给 AI 反诈助手，返回 AI 回复 + 风险分析 + 追问建议

    拓展口：
      - payload.context 可注入前端附加信息（如当前页面、选中内容等）
      - 后端自动注入用户近期检测记录作为上下文
    """
    # 提取最后一条用户消息
    user_message = ""
    for m in reversed(payload.messages):
        if m.role == "user":
            user_message = m.content
            break

    # 构建上下文（拓展口）
    context = payload.context or {}
    try:
        user_ctx = _build_user_context(db, user.id)
        context = {**user_ctx, **context}
    except Exception:
        pass  # 上下文注入失败不影响主流程

    # 尝试调用 AI 提供商（拓展口：切换 get_ai_provider() 实现即可）
    try:
        provider = get_ai_provider()
        raw_messages = [{"role": m.role, "content": m.content} for m in payload.messages]
        result = await provider.chat(raw_messages, context)

        # 从 AI 返回中提取结构化字段
        reply = result.get("reply") or result.get("content") or result.get("analysis") or ""
        risk = None
        if result.get("risk_level") or result.get("riskLevel"):
            risk_map = {"high": "高风险", "medium": "中风险", "low": "低风险", "none": "安全"}
            theme_map = {"high": "danger", "medium": "warning", "low": "safe", "none": "safe"}
            level = result.get("risk_level") or result.get("riskLevel") or "none"
            risk = {
                "level": risk_map.get(level, level),
                "theme": theme_map.get(level, "safe"),
                "reasons": result.get("reasons") or ([] if not result.get("analysis") else [result["analysis"]]),
                "advices": result.get("advices") or result.get("suggestions") or ([] if not result.get("suggestion") else [result["suggestion"]]),
            }

        suggestions = result.get("follow_ups") or result.get("suggestions") or _generate_suggestions(user_message, risk is not None)
        if isinstance(suggestions, str):
            suggestions = [s.strip() for s in suggestions.split("\n") if s.strip()]
        suggestions = suggestions[:4]

        return success(
            {"reply": reply, "risk": risk, "suggestions": suggestions, "provider": "remote"},
            request_id=request.state.request_id,
        )
    except AIProviderError:
        # AI 不可用 → 降级到本地关键词匹配
        result = _local_chat_reply(user_message)
        return success(
            {**result, "provider": "local"},
            request_id=request.state.request_id,
        )


@router.get("/suggestions", summary="获取快捷提问建议")
def get_suggestions(request: Request, db: DbSession, user: CurrentUser) -> dict:
    """返回推荐快捷提问列表（拓展口：后续按用户画像/近期风险个性化）

    保留此独立端点便于：
      - 无对话上下文时独立获取建议
      - 后续按用户角色/风险等级做差异化推荐
    """
    # 检查用户近期风险等级
    high_count = db.scalar(
        select(func.count(DetRecord.id)).where(DetRecord.user_id == user.id, DetRecord.risk_level == "high")
    ) or 0
    # 基础建议
    base = ["这是假客服吗？", "要不要转账？", "这个链接安全吗？", "如何核实身份？"]
    # 扩展口：有高危记录时追加针对性建议
    if high_count:
        base = ["遇到诈骗怎么处理？"] + base
    return success({"suggestions": base[:5]}, request_id=request.state.request_id)
