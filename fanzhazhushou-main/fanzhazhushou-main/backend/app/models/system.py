from datetime import datetime

from sqlalchemy import DateTime, Index, String, text
from sqlalchemy.dialects.mysql import ENUM, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import UnsignedBigInt, created_at_column, pk_column, updated_at_column


class SysAdminUser(Base):
    __tablename__ = "sys_admin_users"
    __table_args__ = (
        Index("uk_username", "username", unique=True),
        Index("idx_role", "role"),
        Index("idx_status", "status"),
        {"comment": "管理员表"},
    )

    id: Mapped[int] = pk_column("管理员ID")
    username: Mapped[str] = mapped_column(String(64), nullable=False, comment="登录用户名")
    nickname: Mapped[str] = mapped_column(String(64), nullable=False, server_default=text("''"), comment="显示昵称")
    avatar_url: Mapped[str | None] = mapped_column(String(512), nullable=True, comment="头像")
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False, comment="密码哈希")
    role: Mapped[str] = mapped_column(
        ENUM("super_admin", "admin", "operator", "viewer"),
        nullable=False,
        server_default=text("'viewer'"),
        comment="管理员角色",
    )
    status: Mapped[str] = mapped_column(
        ENUM("active", "disabled"), nullable=False, server_default=text("'active'"), comment="账号状态"
    )
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="最后登录时间")
    last_login_ip: Mapped[str | None] = mapped_column(String(45), nullable=True, comment="最后登录IP")
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    reviewed_detections: Mapped[list["DetRecord"]] = relationship("DetRecord", back_populates="reviewer")
    contents: Mapped[list["CmsContent"]] = relationship("CmsContent", back_populates="creator")
    login_logs: Mapped[list["SysUserLoginLog"]] = relationship(
        "SysUserLoginLog",
        primaryjoin="SysAdminUser.id == foreign(SysUserLoginLog.admin_user_id)",
        back_populates="admin_user",
    )
    operation_logs: Mapped[list["SysOperationLog"]] = relationship(
        "SysOperationLog",
        primaryjoin="SysAdminUser.id == foreign(SysOperationLog.admin_user_id)",
        back_populates="admin_user",
    )


class SysRolePermission(Base):
    __tablename__ = "sys_role_permissions"
    __table_args__ = (
        Index("idx_role", "role"),
        {"comment": "角色权限关联表"},
    )

    id: Mapped[int] = pk_column("关联ID")
    role: Mapped[str] = mapped_column(
        String(32), nullable=False, comment="角色标识(super_admin/admin/operator/viewer)"
    )
    perm_key: Mapped[str] = mapped_column(String(64), nullable=False, comment="权限标识")
    created_at: Mapped[datetime] = created_at_column()


class SysOperationLog(Base):
    __tablename__ = "sys_operation_logs"
    __table_args__ = (
        Index("idx_admin_user_id", "admin_user_id"),
        Index("idx_module", "module"),
        Index("idx_target", "target_type", "target_id"),
        Index("idx_created_at", "created_at"),
        {"comment": "操作日志表"},
    )

    id: Mapped[int] = pk_column("日志ID")
    admin_user_id: Mapped[int | None] = mapped_column(UnsignedBigInt, nullable=True, comment="FK->sys_admin_users.id")
    user_id: Mapped[int | None] = mapped_column(UnsignedBigInt, nullable=True, comment="FK->sys_users.id")
    action: Mapped[str] = mapped_column(String(64), nullable=False, comment="操作动作")
    module: Mapped[str] = mapped_column(String(64), nullable=False, comment="操作模块")
    target_type: Mapped[str | None] = mapped_column(String(32), nullable=True, comment="操作对象类型")
    target_id: Mapped[str | None] = mapped_column(String(64), nullable=True, comment="操作对象ID")
    detail: Mapped[dict | None] = mapped_column(JSON, nullable=True, comment="操作详情")
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True, comment="操作IP")
    user_agent: Mapped[str | None] = mapped_column(String(512), nullable=True, comment="UA")
    created_at: Mapped[datetime] = created_at_column("操作时间")

    admin_user: Mapped[SysAdminUser | None] = relationship(
        "SysAdminUser",
        primaryjoin="foreign(SysOperationLog.admin_user_id) == SysAdminUser.id",
        back_populates="operation_logs",
    )
    user: Mapped["SysUser | None"] = relationship(
        "SysUser",
        primaryjoin="foreign(SysOperationLog.user_id) == SysUser.id",
    )
