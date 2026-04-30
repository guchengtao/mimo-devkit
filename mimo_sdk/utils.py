"""
工具函数
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any


def load_api_key(env_var: str = "MIMO_API_KEY") -> str:
    """从环境变量加载 API Key"""
    key = os.environ.get(env_var, "")
    if not key:
        raise ValueError(f"环境变量 {env_var} 未设置")
    return key


def save_config(config: dict[str, Any], path: str = "~/.mimo/config.json") -> None:
    """保存配置到文件"""
    config_path = Path(path).expanduser()
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")


def load_config(path: str = "~/.mimo/config.json") -> dict[str, Any]:
    """加载配置文件"""
    config_path = Path(path).expanduser()
    if not config_path.exists():
        return {}
    return json.loads(config_path.read_text(encoding="utf-8"))


def estimate_tokens(text: str) -> int:
    """粗略估算 token 数量（中文约 1.5 字/token，英文约 4 字符/token）"""
    chinese_chars = sum(1 for c in text if "\u4e00" <= c <= "\u9fff")
    other_chars = len(text) - chinese_chars
    return int(chinese_chars * 1.5 + other_chars / 4)


def format_latency(ms: float) -> str:
    """格式化延迟显示"""
    if ms < 1000:
        return f"{ms:.0f}ms"
    return f"{ms / 1000:.2f}s"


def content_hash(text: str) -> str:
    """计算内容哈希（用于缓存键）"""
    return hashlib.md5(text.encode()).hexdigest()[:12]


def truncate(text: str, max_len: int = 200, suffix: str = "...") -> str:
    """截断文本"""
    if len(text) <= max_len:
        return text
    return text[: max_len - len(suffix)] + suffix
