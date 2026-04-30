"""
MiMo API 客户端 — 核心交互层

支持 MiMo V2.5 系列模型的 API 调用，兼容 OpenAI 格式。
"""

from __future__ import annotations

import json
import os
import time
from typing import Any, Generator, Optional, Union

from mimo_sdk.models import (
    ChatMessage,
    ChatResponse,
    Conversation,
    ModelConfig,
    Role,
    StreamChunk,
    Usage,
)

try:
    import httpx
except ImportError:
    httpx = None

try:
    import requests
except ImportError:
    requests = None


# MiMo API 默认配置
DEFAULT_BASE_URL = "https://api.mimo.xiaomi.com/v1"
DEFAULT_MODEL = "MiMo-V2.5"


class MiMoError(Exception):
    """MiMo API 错误"""

    def __init__(self, message: str, status_code: int = 0, error_type: str = "unknown"):
        super().__init__(message)
        self.status_code = status_code
        self.error_type = error_type


class MiMoClient:
    """
    MiMo API 客户端

    支持三种调用方式：
    1. 简单对话: client.chat("你好")
    2. 流式输出: client.chat_stream("你好")
    3. 多轮对话: client.create_conversation()

    使用示例:
        client = MiMoClient(api_key="your-key")
        response = client.chat("解释量子计算")
        print(response.content)
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        default_model: str = DEFAULT_MODEL,
        timeout: float = 60.0,
    ):
        self.api_key = api_key or os.environ.get("MIMO_API_KEY", "")
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model
        self.timeout = timeout

        if not self.api_key:
            raise MiMoError(
                "API key 未设置。请通过参数传入或设置 MIMO_API_KEY 环境变量。",
                error_type="auth_error",
            )

    @property
    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _prepare_messages(
        self,
        message: Union[str, list[dict[str, str]]],
        system_prompt: Optional[str] = None,
    ) -> list[dict[str, str]]:
        """统一消息格式"""
        if isinstance(message, str):
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": message})
            return messages
        return message

    def _parse_usage(self, data: dict[str, Any]) -> Usage:
        """解析 token 使用量"""
        usage_data = data.get("usage", {})
        return Usage(
            prompt_tokens=usage_data.get("prompt_tokens", 0),
            completion_tokens=usage_data.get("completion_tokens", 0),
            total_tokens=usage_data.get("total_tokens", 0),
        )

    def chat(
        self,
        message: Union[str, list[dict[str, str]]],
        *,
        model: Optional[str] = None,
        config: Optional[ModelConfig] = None,
        system_prompt: Optional[str] = None,
    ) -> ChatResponse:
        """
        发送对话请求（非流式）

        Args:
            message: 用户消息（字符串或消息列表）
            model: 模型名称，默认使用 client.default_model
            config: 模型配置（temperature、max_tokens 等）
            system_prompt: 系统提示词

        Returns:
            ChatResponse 包含响应内容、token 用量、延迟等信息
        """
        messages = self._prepare_messages(message, system_prompt)
        cfg = config or ModelConfig(model=model or self.default_model)
        payload = cfg.to_dict()
        payload["messages"] = messages
        payload["stream"] = False

        start_time = time.time()
        data = self._request(payload)
        latency = (time.time() - start_time) * 1000  # ms

        choice = data["choices"][0]
        return ChatResponse(
            content=choice["message"]["content"],
            model=data.get("model", cfg.model),
            usage=self._parse_usage(data),
            finish_reason=choice.get("finish_reason", "stop"),
            latency_ms=latency,
        )

    def chat_stream(
        self,
        message: Union[str, list[dict[str, str]]],
        *,
        model: Optional[str] = None,
        config: Optional[ModelConfig] = None,
        system_prompt: Optional[str] = None,
    ) -> Generator[StreamChunk, None, None]:
        """
        流式对话输出

        Yields:
            StreamChunk 每个 chunk 包含增量文本
        """
        messages = self._prepare_messages(message, system_prompt)
        cfg = config or ModelConfig(model=model or self.default_model)
        payload = cfg.to_dict()
        payload["messages"] = messages
        payload["stream"] = True

        for i, chunk_data in enumerate(self._request_stream(payload)):
            delta = chunk_data.get("choices", [{}])[0].get("delta", {})
            content = delta.get("content", "")
            finish_reason = chunk_data.get("choices", [{}])[0].get("finish_reason")
            yield StreamChunk(
                content=content,
                finish_reason=finish_reason,
                chunk_index=i,
            )

    def create_conversation(
        self,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        config: Optional[ModelConfig] = None,
    ) -> MiMoConversation:
        """创建多轮对话会话"""
        return MiMoConversation(
            client=self,
            system_prompt=system_prompt,
            model=model or self.default_model,
            config=config,
        )

    def _request(self, payload: dict[str, Any]) -> dict[str, Any]:
        """发送同步请求"""
        url = f"{self.base_url}/chat/completions"

        if httpx:
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(url, headers=self._headers, json=payload)
                if resp.status_code != 200:
                    raise MiMoError(
                        f"API 请求失败: {resp.text}",
                        status_code=resp.status_code,
                    )
                return resp.json()
        elif requests:
            resp = requests.post(
                url, headers=self._headers, json=payload, timeout=self.timeout
            )
            if resp.status_code != 200:
                raise MiMoError(
                    f"API 请求失败: {resp.text}",
                    status_code=resp.status_code,
                )
            return resp.json()
        else:
            raise MiMoError("请安装 httpx 或 requests: pip install httpx")

    def _request_stream(
        self, payload: dict[str, Any]
    ) -> Generator[dict[str, Any], None, None]:
        """发送流式请求"""
        url = f"{self.base_url}/chat/completions"

        if httpx:
            with httpx.Client(timeout=self.timeout) as client:
                with client.stream(
                    "POST", url, headers=self._headers, json=payload
                ) as resp:
                    for line in resp.iter_lines():
                        line = line.strip()
                        if not line or not line.startswith("data: "):
                            continue
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            break
                        yield json.loads(data_str)
        elif requests:
            resp = requests.post(
                url, headers=self._headers, json=payload, stream=True, timeout=self.timeout
            )
            for line in resp.iter_lines():
                line = line.decode("utf-8").strip()
                if not line or not line.startswith("data: "):
                    continue
                data_str = line[6:]
                if data_str == "[DONE]":
                    break
                yield json.loads(data_str)
        else:
            raise MiMoError("请安装 httpx 或 requests: pip install httpx")


class MiMoConversation:
    """多轮对话封装，自动管理消息历史"""

    def __init__(
        self,
        client: MiMoClient,
        system_prompt: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        config: Optional[ModelConfig] = None,
    ):
        self.client = client
        self.model = model
        self.config = config
        self.conversation = Conversation(system_prompt=system_prompt)

    def send(self, message: str) -> ChatResponse:
        """发送消息并获取回复"""
        self.conversation.add_user_message(message)
        response = self.client.chat(
            self.conversation.get_messages(),
            model=self.model,
            config=self.config,
        )
        self.conversation.add_assistant_message(response.content)
        return response

    def send_stream(self, message: str) -> Generator[StreamChunk, None, None]:
        """流式发送消息"""
        self.conversation.add_user_message(message)
        full_content = ""
        for chunk in self.client.chat_stream(
            self.conversation.get_messages(),
            model=self.model,
            config=self.config,
        ):
            full_content += chunk.content
            yield chunk
        self.conversation.add_assistant_message(full_content)

    def get_history(self) -> list[dict[str, Any]]:
        return self.conversation.get_history()

    def clear(self) -> None:
        self.conversation.clear()
