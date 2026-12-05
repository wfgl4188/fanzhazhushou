from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.mysql import DECIMAL, ENUM, INTEGER, JSON, TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import UnsignedBigInt, created_at_column, pk_column, updated_at_column


class AiModel(Base):
    __tablename__ = "ai_models"
    __table_args__ = (
        Index("uk_name_version", "name", "version", unique=True),
        Index("idx_type", "type"),
        Index("idx_status", "status"),
        Index("idx_provider", "provider"),
        {"comment": "AI模型表"},
    )

    id: Mapped[int] = pk_column("模型ID")
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="模型名称")
    type: Mapped[str] = mapped_column(ENUM("text", "image", "audio", "video", "image_tamper"), nullable=False, comment="检测类型")
    version: Mapped[str] = mapped_column(String(32), nullable=False, comment="版本号")
    provider: Mapped[str] = mapped_column(String(64), nullable=False, comment="模型提供方")
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="描述")
    accuracy: Mapped[Decimal] = mapped_column(
        DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="准确率(0-100)"
    )
    avg_latency: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="平均延迟(ms)"
    )
    qps: Mapped[int] = mapped_column(INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="每秒查询数")
    status: Mapped[str] = mapped_column(
        ENUM("online", "degraded", "offline"), nullable=False, server_default=text("'offline'"), comment="运行状态"
    )
    config: Mapped[dict | None] = mapped_column(JSON, nullable=True, comment="扩展配置(端点/参数/密钥引用)")
    last_trained_at: Mapped[date | None] = mapped_column(Date, nullable=True, comment="最后训练日期")
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    detections: Mapped[list["DetRecord"]] = relationship("DetRecord", back_populates="model")
    tasks: Mapped[list["AiDetectionTask"]] = relationship("AiDetectionTask", back_populates="model")
    call_logs: Mapped[list["AiCallLog"]] = relationship(
        "AiCallLog",
        primaryjoin="AiModel.id == foreign(AiCallLog.model_id)",
        back_populates="model",
    )


class AiDetectionTask(Base):
    __tablename__ = "ai_detection_tasks"
    __table_args__ = (
        Index("idx_detection_id", "detection_id"),
        Index("idx_model_id", "model_id"),
        Index("idx_status", "status"),
        Index("idx_created_at", "created_at"),
        {"comment": "AI检测任务表"},
    )

    id: Mapped[int] = pk_column("任务ID")
    detection_id: Mapped[int | None] = mapped_column(
        UnsignedBigInt,
        ForeignKey("det_records.id", name="fk_task_detection", ondelete="SET NULL"),
        nullable=True,
        comment="FK->det_records.id",
    )
    model_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("ai_models.id", name="fk_task_model", ondelete="CASCADE"),
        nullable=False,
        comment="FK->ai_models.id",
    )
    type: Mapped[str] = mapped_column(ENUM("text", "image", "audio", "video", "image_tamper"), nullable=False, comment="检测类型")
    input_preview: Mapped[str | None] = mapped_column(String(1024), nullable=True, comment="输入内容摘要")
    status: Mapped[str] = mapped_column(
        ENUM("pending", "running", "completed", "failed"), nullable=False, server_default=text("'pending'"), comment="任务状态"
    )
    risk_level: Mapped[str | None] = mapped_column(ENUM("high", "medium", "low", "none"), nullable=True, comment="检测结果-风险等级")
    risk_score: Mapped[Decimal | None] = mapped_column(DECIMAL(5, 2), nullable=True, comment="检测结果-风险评分")
    fraud_type: Mapped[str | None] = mapped_column(String(64), nullable=True, comment="检测结果-诈骗类型")
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True, comment="完整检测结果JSON")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True, comment="错误信息")
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="开始时间")
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="完成时间")
    created_at: Mapped[datetime] = created_at_column()

    detection: Mapped["DetRecord | None"] = relationship("DetRecord", back_populates="ai_tasks")
    model: Mapped[AiModel] = relationship("AiModel", back_populates="tasks")
    call_logs: Mapped[list["AiCallLog"]] = relationship(
        "AiCallLog",
        primaryjoin="AiDetectionTask.id == foreign(AiCallLog.task_id)",
        back_populates="task",
    )


class AiCallLog(Base):
    __tablename__ = "ai_call_logs"
    __table_args__ = (
        Index("idx_model_id", "model_id"),
        Index("idx_task_id", "task_id"),
        Index("idx_type", "type"),
        Index("idx_success", "success"),
        Index("idx_created_at", "created_at"),
        {"comment": "模型调用日志表"},
    )

    id: Mapped[int] = pk_column("日志ID")
    model_id: Mapped[int | None] = mapped_column(UnsignedBigInt, nullable=True, comment="FK->ai_models.id")
    task_id: Mapped[int | None] = mapped_column(UnsignedBigInt, nullable=True, comment="FK->ai_detection_tasks.id")
    model_name: Mapped[str] = mapped_column(String(128), nullable=False, comment="模型名称(冗余)")
    type: Mapped[str] = mapped_column(ENUM("text", "image", "audio", "video", "image_tamper"), nullable=False, comment="调用类型")
    caller: Mapped[str] = mapped_column(String(64), nullable=False, comment="调用来源(detection/chat/admin)")
    input_tokens: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="输入Token数"
    )
    output_tokens: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="输出Token数"
    )
    latency: Mapped[int] = mapped_column(INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="响应延迟(ms)")
    success: Mapped[int] = mapped_column(TINYINT(1), nullable=False, server_default=text("1"), comment="是否成功")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True, comment="错误信息")
    request_data: Mapped[dict | None] = mapped_column(JSON, nullable=True, comment="请求数据摘要")
    response_data: Mapped[dict | None] = mapped_column(JSON, nullable=True, comment="响应数据摘要")
    created_at: Mapped[datetime] = created_at_column("调用时间")

    model: Mapped[AiModel | None] = relationship(
        "AiModel",
        primaryjoin="foreign(AiCallLog.model_id) == AiModel.id",
        back_populates="call_logs",
    )
    task: Mapped[AiDetectionTask | None] = relationship(
        "AiDetectionTask",
        primaryjoin="foreign(AiCallLog.task_id) == AiDetectionTask.id",
        back_populates="call_logs",
    )
