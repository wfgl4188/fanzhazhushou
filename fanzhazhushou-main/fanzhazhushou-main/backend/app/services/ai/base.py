from abc import ABC, abstractmethod
from typing import Any


class AIProvider(ABC):
    """Base interface reserved for future AI detection/chat providers."""

    @abstractmethod
    async def detect(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def chat(self, messages: list[dict[str, Any]], context: dict[str, Any] | None = None) -> dict[str, Any]:
        raise NotImplementedError


class AIProviderError(Exception):
    pass
