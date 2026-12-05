"""预警记录表 ORM（智能守护二期：推送链路留痕 + 站内消息中心）

DDL 口径见《真实业务接入计划.md》§9.5（2）预警记录表 `alert_records`。
与 `guardian_alerts` 一期并存不合并：
- `guardian_alerts` 面向监护人视角的家人风险告警；
- `alert_records` 承载推送留痕与「被守护人本人」的站内消息中心（本表）。
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, text
from sqlalchemy.dialects.mysql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import UnsignedBigInt, created_at_column, pk_column, updated_at_column


class AlertRecord(Base):
    __tablename__ = "alert_records"
    __table_args__ = (
        Index("idx_user_created", "user_id", "created_at"),
        Index("idx_guardian", "guardian_id"),
        Index("idx_risk_level", "risk_level"),
        Index("idx_push_status", "push_status"),
        Index("idx_handle_status", "handle_status"),
        {"comment": "预警记录表"},
    )

    id: Mapped[int] = pk_column("预警ID")
    detect_record_id: Mapped[int | None] = mapped_column(
        UnsignedBigInt, nullable=True, comment="FK->det_records.id 触发本次预警的检测记录"
    )
    user_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_ar_user", ondelete="CASCADE"),
        nullable=False,
        comment="接收预警的用户ID",
    )
    guardian_id: Mapped[int | None] = mapped_column(
        UnsignedBigInt, nullable=True, comment="监护人ID(推送对象为监护人时填写) FK->sys_users.id"
    )
    risk_level: Mapped[str] = mapped_column(
        ENUM("high", "medium", "low", "none"),
        nullable=False,
        server_default=text("'none'"),
        comment="风险等级(取自AI网关返回)",
    )
    source: Mapped[str] = mapped_column(
        ENUM("mp_weixin", "android_app", "backend_job", "admin"),
        nullable=False,
        server_default=text("'mp_weixin'"),
        comment="来源端",
    )
    content_summary: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="触发内容摘要")
    channel: Mapped[str] = mapped_column(
        ENUM("subscribe_msg", "sms", "none"),
        nullable=False,
        server_default=text("'none'"),
        comment="实际使用通道",
    )
    push_status: Mapped[str] = mapped_column(
        ENUM("pending", "sent", "failed", "skipped"),
        nullable=False,
        server_default=text("'pending'"),
        comment="推送状态",
    )
    handle_status: Mapped[str] = mapped_column(
        ENUM("unread", "read", "handled"),
        nullable=False,
        server_default=text("'unread'"),
        comment="处理状态",
    )
    pushed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="推送完成时间")
    read_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="用户查看时间")
    fail_reason: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="失败原因")
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    # 只读关联：不落 FK 约束（DDL 与 §9.5 保持一致），仅便于按需联表取详情
    record: Mapped["DetRecord | None"] = relationship(  # noqa: F821
        "DetRecord",
        primaryjoin="foreign(AlertRecord.detect_record_id) == DetRecord.id",
        viewonly=True,
    )
