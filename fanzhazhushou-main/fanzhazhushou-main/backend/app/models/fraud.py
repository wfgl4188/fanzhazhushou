from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Index, String, Text, text
from sqlalchemy.dialects.mysql import BIGINT, DECIMAL, ENUM, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import UnsignedBigInt, created_at_column, pk_column, updated_at_column


class FraudDevice(Base):
    """APK 采集端设备绑定表。"""

    __tablename__ = "fraud_devices"
    __table_args__ = (
        Index("uk_device_id", "device_id", unique=True),
        {"comment": "反诈采集端设备表"},
    )

    id: Mapped[int] = pk_column("设备ID")
    device_id: Mapped[str] = mapped_column(String(128), nullable=False, comment="采集端设备标识(APK 生成)")
    name: Mapped[str | None] = mapped_column(String(128), nullable=True, comment="设备名称")
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()


class FraudMessage(Base):
    """APK 采集端上报的检测记录。message/check 落库为一条记录。"""

    __tablename__ = "fraud_messages"
    __table_args__ = (
        Index("idx_device_id", "device_id"),
        Index("idx_source", "source"),
        Index("idx_risk_level", "risk_level"),
        Index("idx_created_at", "created_at"),
        {"comment": "反诈采集端消息检测记录表"},
    )

    id: Mapped[int] = pk_column("记录ID")
    device_id: Mapped[str | None] = mapped_column(String(128), nullable=True, comment="采集端设备标识")
    source: Mapped[str] = mapped_column(
        ENUM("sms", "wechat", "qq"), nullable=False, server_default=text("'sms'"), comment="采集来源"
    )
    sender: Mapped[str | None] = mapped_column(String(128), nullable=True, comment="发送方")
    content: Mapped[str | None] = mapped_column(Text, nullable=True, comment="短信/微信文本")
    # 客户端事件时间戳(毫秒)，与 CheckRequest.timestamp 对齐
    client_ts: Mapped[int | None] = mapped_column(BIGINT(unsigned=False), nullable=True, comment="客户端时间戳(ms)")
    risk_level: Mapped[str] = mapped_column(
        ENUM("high", "medium", "low", "none"), nullable=False, server_default=text("'none'"), comment="风险等级"
    )
    risk_score: Mapped[Decimal] = mapped_column(
        DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="AI风险评分(0-100)"
    )
    reason: Mapped[str | None] = mapped_column(Text, nullable=True, comment="分析原因")
    hit_rules: Mapped[dict | None] = mapped_column(JSON, nullable=True, comment="命中规则列表")
    created_at: Mapped[datetime] = created_at_column("采集时间")
    updated_at: Mapped[datetime] = updated_at_column()
