"""工具函数测试"""

import pytest
from mimo_sdk.utils import (
    content_hash,
    estimate_tokens,
    format_latency,
    truncate,
)


class TestEstimateTokens:
    def test_english(self):
        tokens = estimate_tokens("Hello World")
        assert tokens > 0

    def test_chinese(self):
        tokens = estimate_tokens("你好世界")
        assert tokens > 0

    def test_mixed(self):
        tokens = estimate_tokens("Hello 你好 World 世界")
        assert tokens > 0


class TestFormatLatency:
    def test_milliseconds(self):
        assert format_latency(500) == "500ms"

    def test_seconds(self):
        assert format_latency(1500) == "1.50s"

    def test_zero(self):
        assert format_latency(0) == "0ms"


class TestTruncate:
    def test_short_text(self):
        assert truncate("hello", max_len=10) == "hello"

    def test_long_text(self):
        result = truncate("a" * 100, max_len=20)
        assert len(result) == 20
        assert result.endswith("...")

    def test_custom_suffix(self):
        result = truncate("a" * 100, max_len=20, suffix="…")
        assert result.endswith("…")


class TestContentHash:
    def test_deterministic(self):
        h1 = content_hash("test content")
        h2 = content_hash("test content")
        assert h1 == h2

    def test_different_inputs(self):
        h1 = content_hash("content A")
        h2 = content_hash("content B")
        assert h1 != h2

    def test_length(self):
        h = content_hash("anything")
        assert len(h) == 12
