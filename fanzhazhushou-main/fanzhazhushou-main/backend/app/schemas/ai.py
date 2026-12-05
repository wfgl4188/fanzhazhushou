from typing import Any, Literal

from pydantic import BaseModel, Field


class AIDetectIn(BaseModel):
    user_id: int = Field(gt=0)
    input_type: Literal["text", "image", "audio", "video", "image_tamper"]
    content: str = Field(min_length=1)
    metadata: dict[str, Any] | None = None


class AIDetectOut(BaseModel):
    model_config = {"protected_namespaces": ()}

    risk_level: Literal["high", "medium", "low", "none"]
    score: float = Field(ge=0, le=100)
    category: str
    analysis: str
    suggestion: str
    task_id: str
    record_id: str
    model_id: str
