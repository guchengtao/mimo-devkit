#!/usr/bin/env python3
"""
MiMo DevKit 快速开始示例

运行方式:
    export MIMO_API_KEY="your-api-key"
    python examples/quick_start.py
"""

import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mimo_sdk import MiMoClient
from mimo_sdk.models import ModelConfig


def main():
    # 1. 初始化客户端
    client = MiMoClient()  # 自动读取 MIMO_API_KEY 环境变量

    print("=" * 50)
    print("  🚀 MiMo DevKit 快速开始")
    print("=" * 50)

    # 2. 简单对话
    print("\n📝 示例 1: 简单对话")
    response = client.chat("用一句话解释什么是大语言模型")
    print(f"   回复: {response.content}")
    print(f"   延迟: {response.latency_ms:.0f}ms | Token: {response.usage.total_tokens}")

    # 3. 流式输出
    print("\n📝 示例 2: 流式输出")
    print("   回复: ", end="", flush=True)
    for chunk in client.chat_stream("用三句话介绍Python语言的特点"):
        print(chunk.content, end="", flush=True)
    print()

    # 4. 自定义配置
    print("\n📝 示例 3: 自定义配置")
    config = ModelConfig(
        temperature=0.3,
        max_tokens=2048,
    )
    response = client.chat(
        "快速排序的时间复杂度是多少？为什么？",
        config=config,
    )
    print(f"   回复: {response.content[:200]}...")
    print(f"   Token/s: {response.tokens_per_second:.1f}")

    # 5. 多轮对话
    print("\n📝 示例 4: 多轮对话")
    conv = client.create_conversation(
        system_prompt="你是一位Python编程导师，回答简洁明了"
    )
    r1 = conv.send("什么是装饰器？")
    print(f"   Q: 什么是装饰器？")
    print(f"   A: {r1.content[:150]}...")

    r2 = conv.send("能给个实际例子吗？")
    print(f"\n   Q: 能给个实际例子吗？")
    print(f"   A: {r2.content[:150]}...")

    print("\n✅ 所有示例运行完成！")


if __name__ == "__main__":
    main()
