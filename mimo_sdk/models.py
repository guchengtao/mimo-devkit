"""
数据模型定义 — 使用 Pydantic 进行类型校验
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class Role(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class ModelConfig:
    """模型配置"""

    model: str = "MiMo-V2.5"
    temperature: float = 0.7
    max_tokens: int = 4096
    top_p: float = 0.9
    stream: bool = False
    stop: Optional[list[str]] = None

    def to_dict(self) -> dict[str, Any]:
        d = {
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "top_p": self.top_p,
            "stream": self.stream,
        }
        if self.stop:
            d["stop"] = self.stop
        return d


@dataclass
class ChatMessage:
    """对话消息"""

    role: Role
    content: str
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, str]:
        return {"role": self.role.value, "content": self.content}

    @classmethod
    def user(cls, content: str) -> ChatMessage:
        return cls(role=Role.USER, content=content)

    @classmethod
    def assistant(cls, content: str) -> ChatMessage:
        return cls(role=Role.ASSISTANT, content=content)

    @classmethod
    def system(cls, content: str) -> ChatMessage:
        return cls(role=Role.SYSTEM, content=content)


@dataclass
class Usage:
    """Token 使用统计"""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass
class ChatResponse:
    """API 响应"""

    content: str
    model: str
    usage: Usage
    finish_reason: str = "stop"
    latency_ms: float = 0.0

    @property
    def tokens_per_second(self) -> float:
        """计算生成速度 (tokens/s)"""
        if self.latency_ms <= 0:
            return 0.0
        return self.usage.completion_tokens / (self.latency_ms / 1000)


@dataclass
class StreamChunk:
    """流式输出的单个 chunk"""

    content: str
    finish_reason: Optional[str] = None
    chunk_index: int = 0


@dataclass
class Conversation:
    """多轮对话管理器"""

    messages: list[ChatMessage] = field(default_factory=list)
    system_prompt: Optional[str] = None
    max_history: int = 20

    def __post_init__(self):
        if self.system_prompt:
            self.messages.insert(0, ChatMessage.system(self.system_prompt))

    def add_user_message(self, content: str) -> None:
        self.messages.append(ChatMessage.user(content))
        self._trim_history()

    def add_assistant_message(self, content: str) -> None:
        self.messages.append(ChatMessage.assistant(content))
        self._trim_history()

    def get_messages(self) -> list[dict[str, str]]:
        return [m.to_dict() for m in self.messages]

    def get_history(self) -> list[dict[str, Any]]:
        return [
            {"role": m.role.value, "content": m.content, "timestamp": m.timestamp}
            for m in self.messages
        ]

    def clear(self) -> None:
        self.messages.clear()
        if self.system_prompt:
            self.messages.append(ChatMessage.system(self.system_prompt))

    def _trim_history(self) -> None:
        """保留最近 N 轮对话，避免超出上下文窗口"""
        system_msgs = [m for m in self.messages if m.role == Role.SYSTEM]
        other_msgs = [m for m in self.messages if m.role != Role.SYSTEM]
        if len(other_msgs) > self.max_history:
            other_msgs = other_msgs[-self.max_history :]
        self.messages = system_msgs + other_msgs
