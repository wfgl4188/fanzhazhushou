"""通知服务抽象（一期：站内降级实现）

策略：
- 订阅消息 / 短信均依赖正式商户资质与模板，一期本地无凭据；
- 无凭据时优雅降级为「站内告警」：notify_channel 记录为 app，notified_at 落当前时间，
  保证告警在小程序与管理后台始终完整可见，不抛异常。
- 未来接入通道时，只需按 sms/subscribe 分支接入 provider 实现，不改动调用方。
"""
from datetime import datetime

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import GuardianAlert, SysConfig, SysUser, DetRecord


class NotificationService:
    """守护告警通知服务，独立会话运行，可安全放入 BackgroundTasks。"""

    def handle_alert(self, alert: GuardianAlert) -> None:
        """立即同步发送/降级处理。alert 必须处于活动事务中。"""
        self._resolve_channel(alert)

    def notify_guardian(self, alert_id: int) -> dict:
        """后台任务入口：新开会话加载告警并落通道结果，避免使用已关闭的请求会话。"""
        with SessionLocal() as db:
            alert = db.get(GuardianAlert, alert_id)
            if alert is None:
                return {"ok": False, "reason": "alert_not_found"}
            try:
                channel = self._resolve_channel(db, alert)
                alert.notify_channel = channel
                alert.notified_at = datetime.now()
                db.commit()
                return {"ok": True, "channel": channel}
            except Exception:
                db.rollback()
                with SessionLocal() as db2:
                    a2 = db2.get(GuardianAlert, alert_id)
                    if a2 is not None:
                        a2.notify_channel = None
                        db2.commit()
                return {"ok": False, "channel": None}

    def _resolve_channel(self, db, alert: GuardianAlert) -> str:
        """根据系统配置决定推送通道；无凭据一律降级为站内 app。"""
        cfg = self._load_channel_config(db)
        if cfg.get("sms") and cfg["sms"].get("sign") and cfg["sms"].get("template"):
            return "sms"
        if cfg.get("subscribe") and cfg["subscribe"].get("template_id"):
            return "subscribe"
        return "app"

    @staticmethod
    def _load_channel_config(db) -> dict:
        """读取 sys_configs 中的推送通道关键配置。"""
        keys = [
            "sms.enabled", "sms.sign", "sms.template",
            "wx.subscribe.enabled", "wx.subscribe.template_id",
        ]
        rows = db.scalars(select(SysConfig).where(SysConfig.config_key.in_(keys))).all()
        cfg: dict = {}
        for row in rows:
            section, name = row.config_key.split(".", 1)
            cfg.setdefault(section, {})[name] = row.config_value
        return cfg
