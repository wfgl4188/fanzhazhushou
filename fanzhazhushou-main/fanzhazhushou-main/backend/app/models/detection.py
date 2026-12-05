from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.mysql import DECIMAL, ENUM, INTEGER, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import UnsignedBigInt, UnsignedTinyInt, created_at_column, pk_column, updated_at_column


class DetRecord(Base):
    __tablename__ = "det_records"
    __table_args__ = (
        Index("idx_user_id", "user_id"),
        Index("idx_type", "type"),
        Index("idx_risk_level", "risk_level"),
        Index("idx_fraud_type", "fraud_type"),
        Index("idx_status", "status"),
        Index("idx_created_at", "created_at"),
        Index("idx_user_type_status", "user_id", "type", "status"),
        Index("fk_det_reviewer", "reviewer_admin_id"),
        Index("fk_det_model", "model_id"),
        {"comment": "检测记录表"},
    )

    id: Mapped[int] = pk_column("记录ID")
    user_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_det_user", ondelete="CASCADE"),
        nullable=False,
        comment="FK->sys_users.id",
    )
    type: Mapped[str] = mapped_column(ENUM("text", "image", "audio", "video", "image_tamper"), nullable=False, comment="检测类型")
    content: Mapped[str | None] = mapped_column(Text, nullable=True, comment="文本内容或媒体描述")
    media_url: Mapped[str | None] = mapped_column(String(1024), nullable=True, comment="媒体文件URL")
    thumbnail_url: Mapped[str | None] = mapped_column(String(1024), nullable=True, comment="缩略图URL")
    risk_level: Mapped[str] = mapped_column(
        ENUM("high", "medium", "low", "none"), nullable=False, server_default=text("'none'"), comment="风险等级"
    )
    risk_score: Mapped[Decimal] = mapped_column(
        DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="AI风险评分(0-100)"
    )
    fraud_type: Mapped[str | None] = mapped_column(String(64), nullable=True, comment="诈骗类型")
    fraud_type_confidence: Mapped[Decimal | None] = mapped_column(DECIMAL(5, 2), nullable=True, comment="诈骗类型置信度")
    reason: Mapped[str | None] = mapped_column(Text, nullable=True, comment="分析原因")
    suggestion: Mapped[str | None] = mapped_column(Text, nullable=True, comment="防范建议")
    status: Mapped[str] = mapped_column(
        ENUM("pending", "running", "completed", "failed", "reviewed", "dismissed"), nullable=False, server_default=text("'pending'"), comment="处理/审核状态"
    )
    model_id: Mapped[int | None] = mapped_column(
        UnsignedBigInt,
        ForeignKey("ai_models.id", name="fk_det_model", ondelete="SET NULL"),
        nullable=True,
        comment="FK->ai_models.id",
    )
    model_name: Mapped[str | None] = mapped_column(String(128), nullable=True, comment="模型名称(冗余)")
    reviewer_admin_id: Mapped[int | None] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_admin_users.id", name="fk_det_reviewer", ondelete="SET NULL"),
        nullable=True,
        comment="FK->sys_admin_users.id",
    )
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True, comment="审核备注")
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="审核时间")
    extension: Mapped[dict | None] = mapped_column(JSON, nullable=True, comment="扩展字段")
    created_at: Mapped[datetime] = created_at_column("检测时间")
    updated_at: Mapped[datetime] = updated_at_column()

    user: Mapped["SysUser"] = relationship("SysUser", back_populates="detections")
    model: Mapped["AiModel | None"] = relationship("AiModel", back_populates="detections")
    reviewer: Mapped["SysAdminUser | None"] = relationship("SysAdminUser", back_populates="reviewed_detections")
    analysis_steps: Mapped[list["DetAnalysisStep"]] = relationship(
        "DetAnalysisStep", back_populates="detection", cascade="all, delete-orphan"
    )
    media_files: Mapped[list["DetMedia"]] = relationship("DetMedia", back_populates="detection", cascade="all, delete-orphan")
    ai_tasks: Mapped[list["AiDetectionTask"]] = relationship("AiDetectionTask", back_populates="detection")


class DetAnalysisStep(Base):
    __tablename__ = "det_analysis_steps"
    __table_args__ = (
        Index("idx_detection_id", "detection_id"),
        Index("idx_detection_step", "detection_id", "step_number"),
        {"comment": "AI分析步骤表"},
    )

    id: Mapped[int] = pk_column("ID")
    detection_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("det_records.id", name="fk_step_detection", ondelete="CASCADE"),
        nullable=False,
        comment="FK->det_records.id",
    )
    step_number: Mapped[int] = mapped_column(UnsignedTinyInt, nullable=False, comment="步骤序号")
    step_name: Mapped[str] = mapped_column(String(128), nullable=False, comment="步骤名称")
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="步骤描述")
    result: Mapped[str | None] = mapped_column(Text, nullable=True, comment="步骤结果")
    confidence: Mapped[Decimal] = mapped_column(
        DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="置信度"
    )
    status: Mapped[str] = mapped_column(
        ENUM("success", "warning", "processing"),
        nullable=False,
        server_default=text("'processing'"),
        comment="步骤状态",
    )
    created_at: Mapped[datetime] = created_at_column()

    detection: Mapped[DetRecord] = relationship("DetRecord", back_populates="analysis_steps")


class DetMedia(Base):
    __tablename__ = "det_media"
    __table_args__ = (Index("idx_detection_id", "detection_id"), {"comment": "检测媒体文件表"})

    id: Mapped[int] = pk_column("ID")
    detection_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("det_records.id", name="fk_media_detection", ondelete="CASCADE"),
        nullable=False,
        comment="FK->det_records.id",
    )
    media_type: Mapped[str] = mapped_column(ENUM("image", "audio", "video"), nullable=False, comment="媒体类型")
    file_url: Mapped[str] = mapped_column(String(1024), nullable=False, comment="文件URL")
    file_size: Mapped[int | None] = mapped_column(UnsignedBigInt, nullable=True, comment="文件大小(bytes)")
    duration: Mapped[int | None] = mapped_column(INTEGER(unsigned=True), nullable=True, comment="时长(秒)")
    format: Mapped[str | None] = mapped_column(String(16), nullable=True, comment="文件格式")
    media_metadata: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True, comment="元数据")
    created_at: Mapped[datetime] = created_at_column()

    detection: Mapped[DetRecord] = relationship("DetRecord", back_populates="media_files")
