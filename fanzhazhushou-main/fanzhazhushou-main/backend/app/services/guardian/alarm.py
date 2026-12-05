"""检测完成 → 守护告警 hook（核心）

统一入口 maybe_raise_alarm：一期（小程序转发/粘贴 /detection/submit、/ai/detect）
与二期（intake 自动采集）都复用此逻辑，达到『告警判定与被守护人主动/自动上传无关』。
"""
from datetime import datetime

from fastapi import BackgroundTasks
from sqlalchemy import select

from app.models import GuardianAlert, GuardianRelation, SysUser, SysUserProfile
from app.services.notify.service import NotificationService

_PREVIEW_LIMIT = 400


def _build_preview(content: str | None) -> str | None:
    """涉事内容脱敏摘要：原文存 det_records.content，告警仅存截断摘要。"""
    if not content:
        return None
    text = str(content)
    # media base64 data uri 或超长文本一律截断
    if len(text) <= _PREVIEW_LIMIT:
        return text
    return text[:_PREVIEW_LIMIT] + "…"


def maybe_raise_alarm(db, user_id: int, det_record, background: BackgroundTasks | None = None) -> bool:
    """检测记录落库后调用。

    满足以下三个条件才会生成告警：
      1. risk_level ∈ {high, medium}
      2. 被守护人已开启 auto_analyze_chat 授权
      3. 存在 active 且监护人非本人的守护关系
    生成告警后同步通知（无外部通道凭据时降级为站内），不阻塞也不抛错。
    """
    if det_record.risk_level not in {"high", "medium"}:
        return False

    profile = db.scalar(select(SysUserProfile).where(SysUserProfile.user_id == user_id))
    perms = (profile.guardian_perms or {}) if profile else {}
    if not perms.get("auto_analyze_chat"):
        return False

    relations = db.scalars(
        select(GuardianRelation).where(
            GuardianRelation.ward_id == user_id,
            GuardianRelation.status == "active",
            GuardianRelation.guardian_id != user_id,
        )
    ).all()
    if not relations:
        return False

    alert_ids: list[int] = []
    for rel in relations:
        alert = GuardianAlert(
            relation_id=rel.id,
            ward_id=user_id,
            guardian_id=rel.guardian_id,
            det_record_id=det_record.id,
            risk_level=det_record.risk_level,
            risk_score=float(det_record.risk_score or 0),
            fraud_type=det_record.fraud_type,
            content_preview=_build_preview(det_record.content),
            status="new",
        )
        db.add(alert)
        db.flush()
        db.refresh(alert)
        alert_ids.append(int(alert.id))

    db.commit()

    notifier = NotificationService()
    for alert_id in alert_ids:
        if background is not None:
            background.add_task(notifier.notify_guardian, alert_id)
        else:
            try:
                notifier.notify_guardian(alert_id)
            except Exception:
                pass
    return True
