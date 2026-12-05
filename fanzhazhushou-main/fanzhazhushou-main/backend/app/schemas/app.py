from typing import Any, Literal

from pydantic import BaseModel, Field


class WechatUserInfo(BaseModel):
    nickname: str | None = None
    avatarUrl: str | None = None
    phone: str | None = None
    email: str | None = None


class WechatLoginIn(BaseModel):
    code: str = Field(min_length=1, max_length=256)
    userInfo: WechatUserInfo | None = None


class QuizSubmitIn(BaseModel):
    courseId: int = Field(gt=0)
    quizId: int = Field(gt=0)
    selectedIndex: int = Field(ge=0)


class LearnProgressIn(BaseModel):
    chapterId: int | None = Field(default=None, gt=0)
    completed: bool = True
    progress: float | None = Field(default=None, ge=0, le=100)
    completedChapters: int | None = Field(default=None, ge=0)
    totalChapters: int | None = Field(default=None, ge=0)


class DetectionSubmitIn(BaseModel):
    type: Literal["text", "image", "audio", "video"]
    content: str | None = None
    mediaUrl: str | None = Field(default=None, max_length=1024)
    mediaThumb: str | None = Field(default=None, max_length=1024)
    extension: dict[str, Any] | None = None


class ChatReadyAIRequest(BaseModel):
    provider: str | None = None
    context: dict[str, Any] | None = None


class UserProfileUpdateIn(BaseModel):
    """小程序用户更新个人资料"""
    nickname: str | None = Field(default=None, min_length=1, max_length=64)
    email: str | None = Field(default=None, min_length=1, max_length=128)
    phone: str | None = Field(default=None, min_length=1, max_length=20)
    avatarUrl: str | None = Field(default=None, min_length=1, max_length=512)


class UserRoleUpdateIn(BaseModel):
    """小程序用户切换角色"""
    role: Literal["normal", "elder", "guardian"]


class GuardianBindIn(BaseModel):
    """发起家庭守护绑定"""
    wardId: int = Field(gt=0)
    relation: str | None = Field(default=None, max_length=32)


class GuardianRespondIn(BaseModel):
    """响应绑定请求"""
    action: Literal["accept", "reject"]


class GuardianAlertHandleIn(BaseModel):
    """处理守护告警"""
    action: Literal["handled", "ignored"]
    note: str | None = Field(default=None, max_length=512)


class GuardianAnalyzeIn(BaseModel):
    """转发/粘贴聊天片段快速分析（一期输入端）"""
    content: str = Field(min_length=1, max_length=10000)
    source: str | None = Field(default=None, max_length=32)  # paste / forward / manual
    context: dict[str, Any] | None = None


class GuardianPermsUpdateIn(BaseModel):
    """更新被守护人守护授权位"""
    guardian_perms: dict[str, Any]


# ── Chat ────────────────────────────────────────────

class ChatMessageItem(BaseModel):
    """单条聊天消息"""
    role: Literal["user", "ai"]
    content: str = Field(min_length=1)


class ChatSendIn(BaseModel):
    """发送聊天消息 — context 为扩展口，可注入用户画像/近期风险等"""
    messages: list[ChatMessageItem] = Field(min_length=1, max_length=50)
    context: dict[str, Any] | None = None
