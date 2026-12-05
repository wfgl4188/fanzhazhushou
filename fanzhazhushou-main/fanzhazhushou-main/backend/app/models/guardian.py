"""家庭守护 & 风险规则 & 举报管理 ORM"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.mysql import DECIMAL, ENUM, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import UnsignedBigInt, UnsignedInt, created_at_column, pk_column, updated_at_column


class GuardianRelation(Base):
    __tablename__ = "guardian_relations"
    __table_args__ = (
        Index("idx_guardian", "guardian_id"),
        Index("idx_ward", "ward_id"),
        Index("uk_pair", "guardian_id", "ward_id", unique=True),
        {"comment": "家庭守护关系表"},
    )

    id: Mapped[int] = pk_column("ID")
    guardian_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_gr_guardian", ondelete="CASCADE"),
        nullable=False,
        comment="监护人用户ID",
    )
    ward_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_gr_ward", ondelete="CASCADE"),
        nullable=False,
        comment="被守护人用户ID",
    )
    relation: Mapped[str | None] = mapped_column(String(32), nullable=True, comment="关系(父母/配偶/子女/其他)")
    status: Mapped[str] = mapped_column(
        ENUM("pending", "active", "rejected"), nullable=False, server_default=text("'pending'"), comment="绑定状态"
    )
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    guardian: Mapped["SysUser"] = relationship("SysUser", foreign_keys=[guardian_id])
    ward: Mapped["SysUser"] = relationship("SysUser", foreign_keys=[ward_id])


class RiskRule(Base):
    __tablename__ = "risk_rules"
    __table_args__ = {"comment": "风险检测规则表"}

    id: Mapped[int] = pk_column("ID")
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="规则名称")
    type: Mapped[str] = mapped_column(
        ENUM("text", "image", "audio", "video"), nullable=False, server_default=text("'text'"), comment="检测类型"
    )
    fraud_type: Mapped[str] = mapped_column(String(64), nullable=False, comment="诈骗类型")
    risk_level: Mapped[str] = mapped_column(ENUM("high", "medium", "low"), nullable=False, comment="默认风险等级")
    keywords: Mapped[list | None] = mapped_column(JSON, nullable=True, comment="关键词列表")
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="规则描述")
    status: Mapped[str] = mapped_column(
        ENUM("active", "disabled"), nullable=False, server_default=text("'active'"), comment="状态"
    )
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()


class ReportRecord(Base):
    __tablename__ = "report_records"
    __table_args__ = (
        Index("idx_status", "status"),
        Index("idx_reporter", "reporter_id"),
        {"comment": "举报记录表"},
    )

    id: Mapped[int] = pk_column("ID")
    reporter_id: Mapped[int | None] = mapped_column(UnsignedBigInt, nullable=True, comment="举报人")
    target_type: Mapped[str | None] = mapped_column(String(32), nullable=True, comment="举报对象类型")
    target_id: Mapped[str | None] = mapped_column(String(64), nullable=True, comment="举报对象ID")
    reason: Mapped[str | None] = mapped_column(String(256), nullable=True, comment="举报原因")
    detail: Mapped[str | None] = mapped_column(Text, nullable=True, comment="举报详情")
    status: Mapped[str] = mapped_column(
        ENUM("pending", "reviewed", "dismissed"), nullable=False, server_default=text("'pending'"), comment="处理状态"
    )
    handler_id: Mapped[int | None] = mapped_column(UnsignedBigInt, nullable=True, comment="处理人")
    handle_note: Mapped[str | None] = mapped_column(Text, nullable=True, comment="处理备注")
    created_at: Mapped[datetime] = created_at_column()
    handled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="处理时间")


class GuardianAlert(Base):
    __tablename__ = "guardian_alerts"
    __table_args__ = (
        Index("idx_guardian_status", "guardian_id", "status"),
        Index("idx_ward", "ward_id"),
        Index("idx_relation", "relation_id"),
        {"comment": "家庭守护告警表"},
    )

    id: Mapped[int] = pk_column("ID")
    relation_id: Mapped[int | None] = mapped_column(
        UnsignedBigInt,
        ForeignKey("guardian_relations.id", name="fk_ga_relation", ondelete="SET NULL"),
        nullable=True,
        comment="触发告警的守护关系",
    )
    ward_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_ga_ward", ondelete="CASCADE"),
        nullable=False,
        comment="被守护人用户ID",
    )
    guardian_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_ga_guardian", ondelete="CASCADE"),
        nullable=False,
        comment="管理员(监护人)用户ID",
    )
    det_record_id: Mapped[int | None] = mapped_column(
        UnsignedBigInt,
        ForeignKey("det_records.id", name="fk_ga_record", ondelete="SET NULL"),
        nullable=True,
        comment="关联检测记录ID",
    )
    risk_level: Mapped[str] = mapped_column(
        ENUM("high", "medium"), nullable=False, comment="触发等级"
    )
    risk_score: Mapped[float] = mapped_column(
        DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="风险评分快照"
    )
    fraud_type: Mapped[str | None] = mapped_column(String(64), nullable=True, comment="诈骗类型快照")
    content_preview: Mapped[str | None] = mapped_column(String(512), nullable=True, comment="涉事内容脱敏摘要")
    status: Mapped[str] = mapped_column(
        ENUM("new", "read", "handled", "ignored"), nullable=False, server_default=text("'new'"), comment="告警状态"
    )
    notify_channel: Mapped[str | None] = mapped_column(String(32), nullable=True, comment="实际推送通道 subscribe/sms/app")
    notified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="推送时间")
    read_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="已读时间")
    handled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="处理时间")
    handle_note: Mapped[str | None] = mapped_column(Text, nullable=True, comment="处理备注")
    created_at: Mapped[datetime] = created_at_column()

    relation: Mapped["GuardianRelation | None"] = relationship("GuardianRelation", foreign_keys=[relation_id])
    ward: Mapped["SysUser"] = relationship("SysUser", foreign_keys=[ward_id])
    guardian: Mapped["SysUser"] = relationship("SysUser", foreign_keys=[guardian_id])
    record: Mapped["DetRecord | None"] = relationship("DetRecord", foreign_keys=[det_record_id])
