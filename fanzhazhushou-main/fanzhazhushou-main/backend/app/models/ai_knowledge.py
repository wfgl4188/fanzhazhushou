"""AI 知识库 & Prompt 模板 ORM"""
from datetime import datetime

from sqlalchemy import ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.mysql import ENUM, JSON, LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import UnsignedBigInt, UnsignedInt, created_at_column, pk_column, updated_at_column


class AiKnowledgeBase(Base):
    __tablename__ = "ai_knowledge_bases"
    __table_args__ = {"comment": "AI知识库表"}

    id: Mapped[int] = pk_column("ID")
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="知识库名称")
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="描述")
    doc_count: Mapped[int] = mapped_column(UnsignedInt, nullable=False, server_default=text("0"), comment="文档数")
    status: Mapped[str] = mapped_column(
        ENUM("active", "building", "disabled"), nullable=False, server_default=text("'active'"), comment="状态"
    )
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    docs: Mapped[list["AiKnowledgeDoc"]] = relationship("AiKnowledgeDoc", back_populates="kb", cascade="all, delete-orphan")


class AiKnowledgeDoc(Base):
    __tablename__ = "ai_knowledge_docs"
    __table_args__ = (
        Index("idx_kb_id", "kb_id"),
        {"comment": "知识库文档表"},
    )

    id: Mapped[int] = pk_column("ID")
    kb_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("ai_knowledge_bases.id", name="fk_kd_kb", ondelete="CASCADE"),
        nullable=False,
        comment="FK->ai_knowledge_bases.id",
    )
    title: Mapped[str] = mapped_column(String(256), nullable=False, comment="标题")
    content: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True, comment="文档内容")
    source_url: Mapped[str | None] = mapped_column(String(512), nullable=True, comment="来源URL")
    status: Mapped[str] = mapped_column(
        ENUM("pending", "indexed", "failed"), nullable=False, server_default=text("'pending'"), comment="状态"
    )
    created_at: Mapped[datetime] = created_at_column()

    kb: Mapped[AiKnowledgeBase] = relationship("AiKnowledgeBase", back_populates="docs")


class AiPromptTemplate(Base):
    __tablename__ = "ai_prompt_templates"
    __table_args__ = {"comment": "AI Prompt模板表"}

    id: Mapped[int] = pk_column("ID")
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="模板名称")
    type: Mapped[str] = mapped_column(ENUM("text", "image", "audio", "video"), nullable=False, comment="适用类型")
    category: Mapped[str | None] = mapped_column(String(64), nullable=True, comment="分类(detect/chat/evaluate)")
    system_prompt: Mapped[str | None] = mapped_column(Text, nullable=True, comment="系统提示词")
    user_prompt_template: Mapped[str | None] = mapped_column(Text, nullable=True, comment="用户提示词模板")
    variables: Mapped[list | None] = mapped_column(JSON, nullable=True, comment="模板变量定义")
    status: Mapped[str] = mapped_column(
        ENUM("active", "draft", "archived"), nullable=False, server_default=text("'draft'"), comment="状态"
    )
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()
