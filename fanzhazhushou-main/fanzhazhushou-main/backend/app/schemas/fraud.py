from datetime import datetime

from pydantic import BaseModel, Field

from typing import Literal


class CheckMessageIn(BaseModel):
    """APK 采集端消息检测请求（对应 fanzha-app ApiModels.kt CheckRequest）。

    Retrofit 字段：content / source / sender / timestamp(Long)。
    """

    content: str = Field(min_length=1, max_length=5000, description="短信/微信文本")
    source: Literal["sms", "wechat", "qq"] = Field(default="sms", description="采集来源")
    sender: str | None = Field(default=None, max_length=128, description="发送方")
    timestamp: int | None = Field(default=None, description="客户端时间戳(毫秒)，对应 Kotlin Long")


class CheckMessageOut(BaseModel):
    """APK 采集端消息检测响应（对应 ApiModels.kt CheckResponse）。

    注意：APK 端 Gson 直接解析整个 HTTP 响应体为 CheckResponse（无统一解包），
    因此该接口返回扁平字段，严禁套 success() 包装。
    """

    risk_level: str = Field(description="风险等级 high/medium/low")
    risk_score: float = Field(description="AI 风险评分 0-100")
    reason: str = Field(description="分析原因")
    hit_rules: list[str] = Field(default_factory=list, description="命中规则列表")


class AlertReportIn(BaseModel):
    """主动监控预警上报（演示端/测试端 → 后端）。

    与 message/check 的区别：检测已在上报方完成，这里只负责落库 + 供小程序轮询。
    """

    content: str = Field(min_length=1, max_length=5000, description="触发预警的原文")
    source: Literal["sms", "wechat", "qq"] = Field(default="wechat", description="场景来源(聊天=wechat 来电/短信=sms)")
    sender: str | None = Field(default=None, max_length=128, description="发送方/场景名")
    risk_level: Literal["high", "medium", "low"] = Field(description="风险等级")
    risk_score: float = Field(default=0, ge=0, le=100, description="风险评分/置信度(0-100)")
    fraud_type: str | None = Field(default=None, max_length=64, description="诈骗类型")
    suggestion: str | None = Field(default=None, max_length=500, description="处置建议")
    hit_rules: list[str] = Field(default_factory=list, description="命中规则列表")
    timestamp: int | None = Field(default=None, description="上报方时间戳(毫秒)")


class AlertItemOut(BaseModel):
    """主动预警条目（小程序轮询返回元素）。"""

    id: int
    source: str
    sender: str | None = None
    content: str | None = None
    risk_level: str
    risk_score: float
    fraud_type: str | None = None
    suggestion: str | None = None
    hit_rules: list[str] = Field(default_factory=list)
    created_at: datetime | None = None


class DeviceBindIn(BaseModel):
    """采集端设备绑定请求。"""

    device_id: str = Field(min_length=1, max_length=128, description="采集端设备标识")
    name: str | None = Field(default=None, max_length=128, description="设备名称")


class DeviceBindOut(BaseModel):
    device_id: str
    name: str | None = None
    bound: bool = True


class MessageRecordOut(BaseModel):
    """采集端检测记录（records 列表元素）。"""

    id: int
    device_id: str | None = None
    source: str
    sender: str | None = None
    content: str | None = None
    timestamp: int | None = None
    risk_level: str
    risk_score: float
    reason: str | None = None
    hit_rules: list[str] = Field(default_factory=list)
    created_at: datetime | None = None
