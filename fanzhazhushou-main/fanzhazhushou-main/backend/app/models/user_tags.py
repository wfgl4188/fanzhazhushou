"""用户标签 ORM"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, text
from sqlalchemy.dialects.mysql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import UnsignedBigInt, created_at_column, pk_column, updated_at_column


class UserTag(Base):
    __tablename__ = "user_tags"
    __table_args__ = (
        Index("uk_tag_name", "name", unique=True),
        Index("idx_tag_status", "status"),
        Index("idx_tag_category", "category"),
        {"comment": "用户标签表"},
    )

    id: Mapped[int] = pk_column("标签ID")
    name: Mapped[str] = mapped_column(String(64), nullable=False, comment="标签名称")
    color: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'#2868d8'"), comment="标签颜色")
    category: Mapped[str] = mapped_column(
        ENUM("system", "manual", "auto"), nullable=False, server_default=text("'manual'"), comment="标签分类"
    )
    status: Mapped[str] = mapped_column(
        ENUM("active", "disabled"), nullable=False, server_default=text("'active'"), comment="状态"
    )
    description: Mapped[str | None] = mapped_column(String(256), nullable=True, comment="标签说明")
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    relations: Mapped[list["UserTagRelation"]] = relationship(
        "UserTagRelation", back_populates="tag", cascade="all, delete-orphan"
    )


class UserTagRelation(Base):
    __tablename__ = "user_tag_relations"
    __table_args__ = (
        Index("idx_utr_user", "user_id"),
        Index("idx_utr_tag", "tag_id"),
        Index("uk_utr_pair", "user_id", "tag_id", unique=True),
        {"comment": "用户标签关联表"},
    )

    id: Mapped[int] = pk_column("关联ID")
    user_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_utr_user", ondelete="CASCADE"),
        nullable=False,
        comment="FK->sys_users.id",
    )
    tag_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("user_tags.id", name="fk_utr_tag", ondelete="CASCADE"),
        nullable=False,
        comment="FK->user_tags.id",
    )
    created_by: Mapped[int | None] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_admin_users.id", name="fk_utr_admin", ondelete="SET NULL"),
        nullable=True,
        comment="FK->sys_admin_users.id",
    )
    created_at: Mapped[datetime] = created_at_column()

    tag: Mapped["UserTag"] = relationship("UserTag", back_populates="relations")
    user: Mapped["SysUser"] = relationship("SysUser")
    admin: Mapped["SysAdminUser | None"] = relationship("SysAdminUser")
