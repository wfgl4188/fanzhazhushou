from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Index, text
from sqlalchemy.dialects.mysql import DECIMAL, INTEGER, TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import UnsignedBigInt, UnsignedTinyInt, created_at_column, pk_column, updated_at_column


class LearnUserProgress(Base):
    __tablename__ = "learn_user_progress"
    __table_args__ = (
        Index("uk_user_course", "user_id", "course_id", unique=True),
        Index("idx_completed_at", "completed_at"),
        Index("fk_progress_course", "course_id"),
        {"comment": "用户学习进度表"},
    )

    id: Mapped[int] = pk_column("ID")
    user_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_progress_user", ondelete="CASCADE"),
        nullable=False,
        comment="FK->sys_users.id",
    )
    course_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("cms_courses.id", name="fk_progress_course", ondelete="CASCADE"),
        nullable=False,
        comment="FK->cms_courses.id",
    )
    progress: Mapped[Decimal] = mapped_column(DECIMAL(5, 2), nullable=False, server_default=text("0.00"), comment="完成进度(0-100)")
    completed_chapters: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="已完成章节数"
    )
    total_chapters: Mapped[int] = mapped_column(INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="总章节数")
    last_study_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="最后学习时间")
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="完成时间")
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    user: Mapped["SysUser"] = relationship("SysUser")
    course: Mapped["CmsCourse"] = relationship("CmsCourse")


class LearnUserQuizRecord(Base):
    __tablename__ = "learn_user_quiz_records"
    __table_args__ = (
        Index("idx_user_id", "user_id"),
        Index("idx_course_id", "course_id"),
        Index("idx_quiz_id", "quiz_id"),
        Index("idx_user_course", "user_id", "course_id"),
        {"comment": "用户答题记录表"},
    )

    id: Mapped[int] = pk_column("ID")
    user_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("sys_users.id", name="fk_qr_user", ondelete="CASCADE"),
        nullable=False,
        comment="FK->sys_users.id",
    )
    course_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("cms_courses.id", name="fk_qr_course", ondelete="CASCADE"),
        nullable=False,
        comment="FK->cms_courses.id",
    )
    quiz_id: Mapped[int] = mapped_column(
        UnsignedBigInt,
        ForeignKey("cms_quizzes.id", name="fk_qr_quiz", ondelete="CASCADE"),
        nullable=False,
        comment="FK->cms_quizzes.id",
    )
    selected_index: Mapped[int] = mapped_column(UnsignedTinyInt, nullable=False, comment="用户选择的答案索引")
    is_correct: Mapped[int] = mapped_column(TINYINT(1), nullable=False, server_default=text("0"), comment="是否正确")
    answered_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"), comment="答题时间")
    created_at: Mapped[datetime] = created_at_column()

    user: Mapped["SysUser"] = relationship("SysUser")
    course: Mapped["CmsCourse"] = relationship("CmsCourse")
    quiz: Mapped["CmsQuiz"] = relationship("CmsQuiz")
