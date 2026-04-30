"""数据模型单元测试"""

import pytest
from mimo_sdk.models import (
    ChatMessage,
    Conversation,
    ModelConfig,
    Role,
    Usage,
)


class TestChatMessage:
    def test_create_user_message(self):
        msg = ChatMessage.user("你好")
        assert msg.role == Role.USER
        assert msg.content == "你好"
        assert msg.timestamp > 0

    def test_create_assistant_message(self):
        msg = ChatMessage.assistant("你好！有什么可以帮你的？")
        assert msg.role == Role.ASSISTANT

    def test_create_system_message(self):
        msg = ChatMessage.system("你是一个助手")
        assert msg.role == Role.SYSTEM

    def test_to_dict(self):
        msg = ChatMessage.user("测试")
        d = msg.to_dict()
        assert d == {"role": "user", "content": "测试"}


class TestModelConfig:
    def test_default_config(self):
        config = ModelConfig()
        assert config.model == "MiMo-V2.5"
        assert config.temperature == 0.7
        assert config.max_tokens == 4096
        assert config.stream is False

    def test_custom_config(self):
        config = ModelConfig(temperature=0.3, max_tokens=1024)
        d = config.to_dict()
        assert d["temperature"] == 0.3
        assert d["max_tokens"] == 1024

    def test_stop_words(self):
        config = ModelConfig(stop=["\n\n", "END"])
        d = config.to_dict()
        assert d["stop"] == ["\n\n", "END"]


class TestConversation:
    def test_empty_conversation(self):
        conv = Conversation()
        assert len(conv.messages) == 0

    def test_system_prompt(self):
        conv = Conversation(system_prompt="你是一个助手")
        assert len(conv.messages) == 1
        assert conv.messages[0].role == Role.SYSTEM

    def test_add_messages(self):
        conv = Conversation()
        conv.add_user_message("你好")
        conv.add_assistant_message("你好！")
        assert len(conv.messages) == 2

    def test_get_messages_format(self):
        conv = Conversation()
        conv.add_user_message("测试")
        msgs = conv.get_messages()
        assert isinstance(msgs, list)
        assert msgs[0]["role"] == "user"
        assert msgs[0]["content"] == "测试"

    def test_history_trimming(self):
        conv = Conversation(max_history=4)
        for i in range(10):
            conv.add_user_message(f"消息 {i}")
            conv.add_assistant_message(f"回复 {i}")
        # 应该只保留最近 4 条非系统消息
        non_system = [m for m in conv.messages if m.role != Role.SYSTEM]
        assert len(non_system) == 4

    def test_clear(self):
        conv = Conversation(system_prompt="系统提示")
        conv.add_user_message("测试")
        conv.clear()
        assert len(conv.messages) == 1
        assert conv.messages[0].role == Role.SYSTEM


class TestUsage:
    def test_usage(self):
        usage = Usage(prompt_tokens=100, completion_tokens=200, total_tokens=300)
        assert usage.total_tokens == 300
