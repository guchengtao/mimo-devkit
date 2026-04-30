"""
MiMo SDK - Xiaomi MiMo V2.5 API Python 客户端

提供简洁、类型安全的 API 调用接口，支持流式输出和多轮对话。
"""

from mimo_sdk.client import MiMoClient
from mimo_sdk.models import (
    ChatMessage,
    ChatResponse,
    Conversation,
    ModelConfig,
    StreamChunk,
)

__version__ = "0.1.0"
__all__ = [
    "MiMoClient",
    "ChatMessage",
    "ChatResponse",
    "Conversation",
    "ModelConfig",
    "StreamChunk",
]
