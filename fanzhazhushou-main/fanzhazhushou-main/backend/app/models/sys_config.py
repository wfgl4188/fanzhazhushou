"""系统配置 & 通知模板 ORM"""
from datetime import datetime

from sqlalchemy import String, Text, text
from sqlalchemy.dialects.mysql import ENUM, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import UnsignedBigInt, created_at_column, pk_column, updated_at_column


class SysConfig(Base):
    __tablename__ = "sys_configs"
    __table_args__ = {"comment": "系统配置表"}

    id: Mapped[int] = pk_column("ID")
    config_key: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, comment="配置键")
    config_value: Mapped[str | None] = mapped_column(Text, nullable=True, comment="配置值")
    config_type: Mapped[str] = mapped_column(
        ENUM("string", "number", "boolean", "json"), nullable=False, server_default=text("'string'"), comment="配置值类型"
    )
    description: Mapped[str | None] = mapped_column(String(256), nullable=True, comment="说明")
    updated_at: Mapped[datetime] = updated_at_column()
    updated_by: Mapped[int | None] = mapped_column(UnsignedBigInt, nullable=True, comment="修改人")


class SysNotificationTemplate(Base):
    __tablename__ = "sys_notification_templates"
    __table_args__ = {"comment": "通知模板表"}

    id: Mapped[int] = pk_column("ID")
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="模板名称")
    type: Mapped[str] = mapped_column(
        ENUM("sms", "wechat", "app_push", "email"), nullable=False, comment="通知类型"
    )
    title_template: Mapped[str | None] = mapped_column(String(256), nullable=True, comment="标题模板")
    body_template: Mapped[str | None] = mapped_column(Text, nullable=True, comment="内容模板")
    variables: Mapped[list | None] = mapped_column(JSON, nullable=True, comment="可用变量列表")
    status: Mapped[str] = mapped_column(
        ENUM("active", "disabled"), nullable=False, server_default=text("'active'"), comment="状态"
    )
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()
