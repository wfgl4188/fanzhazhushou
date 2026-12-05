from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, Field


class CamelModel(BaseModel):
    model_config = {"populate_by_name": True}


class PageData(CamelModel):
    list: list[Any]
    total: int
    page: int
    pageSize: int


class AdminLoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class AdminRegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_]+$")
    nickname: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=6, max_length=128)


class AdminForgotPasswordIn(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    nickname: str = Field(min_length=1, max_length=64)
    newPassword: str = Field(min_length=6, max_length=128)


class AdminUserOut(CamelModel):
    id: str
    username: str
    nickname: str
    avatar: str
    role: str
    status: str
    lastLoginAt: str | None
    createdAt: str | None


class AdminLoginOut(CamelModel):
    token: str
    user: AdminUserOut


class DashboardStatsOut(CamelModel):
    totalUsers: int
    activeUsers: int
    restrictedUsers: int
    totalDetections: int
    highRiskDetections: int
    pendingDetections: int
    totalContents: int
    publishedContents: int
    totalQuizzes: int


class DashboardTrendItem(CamelModel):
    date: str
    newUsers: int
    detections: int
    highRisk: int
    contents: int


class AppUserOut(CamelModel):
    id: str
    nickName: str
    avatarUrl: str
    role: str
    phone: str | None
    riskLevel: str
    totalDetections: int
    status: str
    lastActiveAt: str | None
    registeredAt: str | None


class UserStatusUpdateIn(BaseModel):
    status: Literal["active", "restricted"] | None = None
    role: Literal["normal", "elder", "guardian"] | None = None


class UserDetailOut(CamelModel):
    user: AppUserOut
    profile: dict[str, Any] | None
    recentDetections: list[dict[str, Any]]


class ContentCreateIn(BaseModel):
    title: str = Field(min_length=1, max_length=256)
    type: Literal["news", "case"] = "news"
    category: str | None = Field(default=None, max_length=64)
    summary: str | None = Field(default=None, max_length=1024)
    content: str | None = None
    coverUrl: str | None = Field(default=None, max_length=512)
    status: Literal["draft", "published", "archived"] = "draft"


class ContentUpdateIn(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=256)
    type: Literal["news", "case"] | None = None
    category: str | None = Field(default=None, max_length=64)
    summary: str | None = Field(default=None, max_length=1024)
    content: str | None = None
    coverUrl: str | None = Field(default=None, max_length=512)
    status: Literal["draft", "published", "archived"] | None = None


class ContentOut(CamelModel):
    id: str
    title: str
    type: str
    category: str | None
    summary: str | None
    content: str | None = None
    cover: str | None
    status: str
    viewCount: int
    publishedAt: str | None
    createdAt: str | None


class QuizCreateIn(BaseModel):
    courseId: int = Field(gt=0)
    question: str = Field(min_length=1)
    options: list[str] = Field(min_length=2)
    correctIndex: int = Field(ge=0)
    explanation: str | None = None
    sortOrder: int = Field(default=0, ge=0)


class QuizOut(CamelModel):
    id: str
    courseId: str
    question: str
    options: list[Any]
    correctIndex: int
    explanation: str | None
    sortOrder: int
    createdAt: str | None


class DetectionOut(CamelModel):
    id: str
    userId: str
    userName: str
    type: str
    content: str | None
    thumbnail: str | None
    riskLevel: str
    riskScore: Decimal
    fraudType: str | None
    fraudTypeConfidence: Decimal | None
    reason: str | None
    suggestion: str | None
    status: str
    modelName: str | None
    reviewer: str | None
    reviewNote: str | None
    createdAt: str | None
    reviewedAt: str | None


def datetime_to_str(value: datetime | None) -> str | None:
    return value.isoformat() if value else None
