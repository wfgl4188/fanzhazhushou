from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.mysql import ENUM, INTEGER, JSON, LONGTEXT, TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import UnsignedBigInt, created_at_column, pk_column, updated_at_column


class CmsContent(Base):
    __tablename__ = "cms_contents"
    __table_args__ = (
        Index("idx_type", "type"),
        Index("idx_category", "category"),
        Index("idx_status", "status"),
        Index("idx_published_at", "published_at"),
        Index("idx_deleted_at", "deleted_at"),
        Index("fk_content_creator", "created_by"),
        {"comment": "内容资讯表"},
    )

    id: Mapped[int] = pk_column("内容ID")
    title: Mapped[str] = mapped_column(String(256), nullable=False, comment="标题")
    type: Mapped[str] = mapped_column(ENUM("news", "case"), nullable=False, server_default=text("'news'"), comment="内容类型")
    category: Mapped[str | None] = mapped_column(String(64), nullable=True, comment="所属分类")
    summary: Mapped[str | None] = mapped_column(String(1024), nullable=True, comment="摘要")
    content: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True, comment="正文(富文本HTML)")
    cover_url: Mapped[str | None] = mapped_column(String(512), nullable=True, comment="封面图URL")
    status: Mapped[str] = mapped_column(
        ENUM("draft", "published", "archived"), nullable=False, server_default=text("'draft'"), comment="发布状态"
    )
    view_count: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="浏览次数"
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="发布时间")
    created_by: Mapped[int | None] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_admin_users.id", name="fk_content_creator", ondelete="SET NULL"),
        nullable=True,
        comment="FK->sys_admin_users.id",
    )
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="软删除")

    creator: Mapped["SysAdminUser | None"] = relationship("SysAdminUser", back_populates="contents")


class CmsCategory(Base):
    __tablename__ = "cms_categories"
    __table_args__ = (
        Index("uk_slug", "slug", unique=True),
        Index("idx_type", "type"),
        Index("idx_parent_id", "parent_id"),
        {"comment": "内容分类表"},
    )

    id: Mapped[int] = pk_column("分类ID")
    name: Mapped[str] = mapped_column(String(64), nullable=False, comment="分类名称")
    slug: Mapped[str] = mapped_column(String(64), nullable=False, comment="标识符")
    type: Mapped[str] = mapped_column(ENUM("news", "case", "course"), nullable=False, comment="对应的内容类型")
    parent_id: Mapped[int | None] = mapped_column(
        UnsignedBigInt,
        ForeignKey("cms_categories.id", name="fk_category_parent", ondelete="SET NULL"),
        nullable=True,
        comment="父分类ID",
    )
    sort_order: Mapped[int] = mapped_column(INTEGER, nullable=False, server_default=text("0"), comment="排序")
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    parent: Mapped["CmsCategory | None"] = relationship("CmsCategory", remote_side=[id], back_populates="children")
    children: Mapped[list["CmsCategory"]] = relationship("CmsCategory", back_populates="parent")


class CmsCourse(Base):
    __tablename__ = "cms_courses"
    __table_args__ = (
        Index("idx_type", "type"),
        Index("idx_difficulty", "difficulty"),
        Index("idx_status", "status"),
        Index("idx_student_count", "student_count"),
        Index("fk_course_creator", "created_by"),
        {"comment": "课程表"},
    )

    id: Mapped[int] = pk_column("课程ID")
    title: Mapped[str] = mapped_column(String(256), nullable=False, comment="课程标题")
    type: Mapped[str] = mapped_column(ENUM("course", "quiz"), nullable=False, server_default=text("'course'"), comment="类型")
    difficulty: Mapped[str] = mapped_column(
        ENUM("easy", "medium", "hard"), nullable=False, server_default=text("'easy'"), comment="难度"
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="课程介绍")
    cover_url: Mapped[str | None] = mapped_column(String(512), nullable=True, comment="封面图")
    tags: Mapped[dict | list | None] = mapped_column(JSON, nullable=True, comment="标签")
    status: Mapped[str] = mapped_column(
        ENUM("draft", "published", "archived"), nullable=False, server_default=text("'draft'"), comment="发布状态"
    )
    student_count: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="学习人数"
    )
    chapter_count: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="章节数"
    )
    quiz_count: Mapped[int] = mapped_column(INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="题目数")
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="发布时间")
    created_by: Mapped[int | None] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_admin_users.id", name="fk_course_creator", ondelete="SET NULL"),
        nullable=True,
        comment="FK->sys_admin_users.id",
    )
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    chapters: Mapped[list["CmsCourseChapter"]] = relationship(
        "CmsCourseChapter", back_populates="course", cascade="all, delete-orphan"
    )
    quizzes: Mapped[list["CmsQuiz"]] = relationship("CmsQuiz", back_populates="course", cascade="all, delete-orphan")


class CmsCourseChapter(Base):
    __tablename__ = "cms_course_chapters"
    __table_args__ = (
        Index("idx_course_id", "course_id"),
        Index("idx_course_order", "course_id", "sort_order"),
        {"comment": "课程章节表"},
    )

    id: Mapped[int] = pk_column("章节ID")
    course_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("cms_courses.id", name="fk_chapter_course", ondelete="CASCADE"),
        nullable=False,
        comment="FK->cms_courses.id",
    )
    title: Mapped[str] = mapped_column(String(256), nullable=False, comment="章节标题")
    content: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True, comment="章节内容(富文本)")
    sort_order: Mapped[int] = mapped_column(INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="排序")
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    course: Mapped[CmsCourse] = relationship("CmsCourse", back_populates="chapters")


class CmsQuiz(Base):
    __tablename__ = "cms_quizzes"
    __table_args__ = (
        Index("idx_course_id", "course_id"),
        Index("idx_course_order", "course_id", "sort_order"),
        {"comment": "题目表"},
    )

    id: Mapped[int] = pk_column("题目ID")
    course_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("cms_courses.id", name="fk_quiz_course", ondelete="CASCADE"),
        nullable=False,
        comment="FK->cms_courses.id",
    )
    question: Mapped[str] = mapped_column(Text, nullable=False, comment="题目内容")
    options: Mapped[list] = mapped_column(JSON, nullable=False, comment="选项数组(4个)")
    correct_index: Mapped[int] = mapped_column(TINYINT(unsigned=True), nullable=False, comment="正确答案索引(0-3)")
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True, comment="答案解析")
    sort_order: Mapped[int] = mapped_column(INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="排序")
    created_at: Mapped[datetime] = created_at_column()

    course: Mapped[CmsCourse] = relationship("CmsCourse", back_populates="quizzes")
