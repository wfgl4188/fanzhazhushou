from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.mysql import DECIMAL, ENUM, INTEGER, JSON, TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import UnsignedBigInt, created_at_column, pk_column, updated_at_column


class SysUser(Base):
    __tablename__ = "sys_users"
    __table_args__ = (
        Index("uk_openid", "openid", unique=True),
        Index("idx_phone", "phone"),
        Index("idx_role", "role"),
        Index("idx_risk_level", "risk_level"),
        Index("idx_status", "status"),
        Index("idx_deleted_at", "deleted_at"),
        {"comment": "小程序用户表"},
    )

    id: Mapped[int] = pk_column("用户ID")
    openid: Mapped[str | None] = mapped_column(String(64), nullable=True, comment="微信OpenID")
    unionid: Mapped[str | None] = mapped_column(String(64), nullable=True, comment="微信UnionID")
    nickname: Mapped[str] = mapped_column(String(64), nullable=False, server_default=text("''"), comment="昵称")
    avatar_url: Mapped[str | None] = mapped_column(String(512), nullable=True, comment="头像URL")
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="手机号")
    email: Mapped[str | None] = mapped_column(String(128), nullable=True, comment="邮箱")
    password_hash: Mapped[str | None] = mapped_column(String(256), nullable=True, comment="密码哈希(非微信登录)")
    role: Mapped[str] = mapped_column(
        ENUM("normal", "elder", "guardian"), nullable=False, server_default=text("'normal'"), comment="用户角色"
    )
    risk_level: Mapped[str] = mapped_column(
        ENUM("high", "medium", "low", "none"), nullable=False, server_default=text("'none'"), comment="综合风险等级"
    )
    total_detections: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="累计检测次数"
    )
    status: Mapped[str] = mapped_column(
        ENUM("active", "restricted"), nullable=False, server_default=text("'active'"), comment="账号状态"
    )
    last_active_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="最后活跃时间")
    registered_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"), comment="注册时间"
    )
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="软删除标记")
    extension: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment="扩展字段(订阅消息额度池 sub_msg_quota 等)"
    )

    profile: Mapped["SysUserProfile | None"] = relationship(
        "SysUserProfile", back_populates="user", cascade="all, delete-orphan", uselist=False
    )
    detections: Mapped[list["DetRecord"]] = relationship("DetRecord", back_populates="user")
    login_logs: Mapped[list["SysUserLoginLog"]] = relationship(
        "SysUserLoginLog",
        primaryjoin="SysUser.id == foreign(SysUserLoginLog.user_id)",
        back_populates="user",
    )
    security_scores: Mapped[list["SysUserSecurityScore"]] = relationship(
        "SysUserSecurityScore", back_populates="user", cascade="all, delete-orphan"
    )


class SysUserProfile(Base):
    __tablename__ = "sys_user_profiles"
    __table_args__ = (Index("uk_user_id", "user_id", unique=True), {"comment": "用户扩展信息表"})

    id: Mapped[int] = pk_column("ID")
    user_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_profile_user", ondelete="CASCADE"),
        nullable=False,
        comment="FK->sys_users.id",
    )
    real_name: Mapped[str | None] = mapped_column(String(32), nullable=True, comment="真实姓名")
    id_card: Mapped[str | None] = mapped_column(String(128), nullable=True, comment="身份证号(加密)")
    gender: Mapped[str] = mapped_column(
        ENUM("male", "female", "unknown"), nullable=False, server_default=text("'unknown'"), comment="性别"
    )
    birthday: Mapped[date | None] = mapped_column(Date, nullable=True, comment="生日")
    region: Mapped[str | None] = mapped_column(String(128), nullable=True, comment="所在地区")
    emergency_contact: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="紧急联系人电话")
    emergency_relation: Mapped[str | None] = mapped_column(String(32), nullable=True, comment="紧急联系人关系")
    guardian_perms: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment='家庭守护授权位，如 {"auto_analyze_chat": true, "auto_capture_sms": false}'
    )
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    user: Mapped[SysUser] = relationship("SysUser", back_populates="profile")


class SysUserLoginLog(Base):
    __tablename__ = "sys_user_login_logs"
    __table_args__ = (
        Index("idx_user_id", "user_id"),
        Index("idx_admin_user_id", "admin_user_id"),
        Index("idx_created_at", "created_at"),
        {"comment": "登录日志表"},
    )

    id: Mapped[int] = pk_column("ID")
    user_id: Mapped[int | None] = mapped_column(UnsignedBigInt, nullable=True, comment="FK->sys_users.id")
    admin_user_id: Mapped[int | None] = mapped_column(UnsignedBigInt, nullable=True, comment="FK->sys_admin_users.id")
    login_type: Mapped[str] = mapped_column(ENUM("wechat", "phone", "password"), nullable=False, comment="登录方式")
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True, comment="登录IP")
    device_info: Mapped[str | None] = mapped_column(String(512), nullable=True, comment="设备信息")
    user_agent: Mapped[str | None] = mapped_column(String(512), nullable=True, comment="UA")
    success: Mapped[int] = mapped_column(TINYINT(1), nullable=False, server_default=text("1"), comment="是否成功")
    fail_reason: Mapped[str | None] = mapped_column(String(128), nullable=True, comment="失败原因")
    created_at: Mapped[datetime] = created_at_column("登录时间")

    user: Mapped[SysUser | None] = relationship(
        "SysUser",
        primaryjoin="foreign(SysUserLoginLog.user_id) == SysUser.id",
        back_populates="login_logs",
    )
    admin_user: Mapped["SysAdminUser | None"] = relationship(
        "SysAdminUser",
        primaryjoin="foreign(SysUserLoginLog.admin_user_id) == SysAdminUser.id",
        back_populates="login_logs",
    )


class SysUserSecurityScore(Base):
    __tablename__ = "sys_user_security_scores"
    __table_args__ = (
        Index("idx_user_id", "user_id"),
        Index("idx_evaluated_at", "evaluated_at"),
        {"comment": "用户安全评分表"},
    )

    id: Mapped[int] = pk_column("ID")
    user_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_score_user", ondelete="CASCADE"),
        nullable=False,
        comment="FK->sys_users.id",
    )
    total_score: Mapped[float] = mapped_column(DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="综合安全分(0-100)")
    awareness_score: Mapped[float] = mapped_column(DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="防骗意识维度")
    behavior_score: Mapped[float] = mapped_column(DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="行为安全维度")
    device_score: Mapped[float] = mapped_column(DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="设备安全维度")
    social_score: Mapped[float] = mapped_column(DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="社交安全维度")
    evaluated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"), comment="评估时间"
    )
    created_at: Mapped[datetime] = created_at_column()

    user: Mapped[SysUser] = relationship("SysUser", back_populates="security_scores")
