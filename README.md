# 🚀 MiMo DevKit

> **Xiaomi MiMo V2.5 开发者工具包** — 集成 SDK、AI Agent 与模型评测的一站式开发体验

[English](#english) | [中文](#中文)

---

## 中文

### 📖 项目简介

MiMo DevKit 是一个面向 [Xiaomi MiMo V2.5](https://mimo.xiaomi.com/) 开源模型的开发者工具包，旨在降低接入 MiMo API 的门槛，帮助开发者快速构建 AI 驱动的应用。

本项目完全基于 AI 辅助开发（Claude Code + Cursor），展示了如何高效利用 Agent 工作流完成从设计到落地的全流程。

### ✨ 核心功能

| 模块 | 说明 | 状态 |
|------|------|------|
| 📦 **mimo_sdk** | MiMo API Python SDK，支持流式输出、多轮对话、结构化输出 | ✅ 可用 |
| 🤖 **mimo_agent** | AI Code Review Agent，基于 MiMo V2.5 推理能力 | ✅ 可用 |
| 📊 **mimo_bench** | 多模型评测框架，对比 MiMo / GPT-4o / Claude 等 | ✅ 可用 |
| 🛠️ **CLI** | 命令行工具，快速调用 MiMo API | ✅ 可用 |

### 🏗️ 项目架构

```
mimo-devkit/
├── mimo_sdk/          # MiMo API Python SDK
│   ├── __init__.py
│   ├── client.py      # 核心客户端（支持流式/非流式）
│   ├── models.py      # 数据模型定义
│   └── utils.py       # 工具函数
├── mimo_agent/        # AI Code Review Agent
│   ├── __init__.py
│   ├── reviewer.py    # 代码审查核心逻辑
│   ├── prompts.py     # Prompt 模板
│   └── reporter.py    # 审查报告生成
├── mimo_bench/        # 模型评测框架
│   ├── __init__.py
│   ├── runner.py      # 评测运行器
│   ├── tasks.py       # 评测任务集
│   └── reporter.py    # 评测结果可视化
├── examples/          # 使用示例
├── tests/             # 单元测试
└── docs/              # 文档
```

### 🚀 快速开始

#### 安装

```bash
git clone https://github.com/YOUR_USERNAME/mimo-devkit.git
cd mimo-devkit
pip install -e .
```

#### 1. 使用 SDK 调用 MiMo API

```python
from mimo_sdk import MiMoClient

client = MiMoClient(api_key="your-api-key")

# 简单对话
response = client.chat("解释一下量子计算的基本原理")
print(response.content)

# 流式输出
for chunk in client.chat_stream("写一首关于AI的诗"):
    print(chunk, end="", flush=True)

# 多轮对话
conversation = client.create_conversation()
conversation.send("什么是机器学习？")
conversation.send("能给个具体的例子吗？")
print(conversation.get_history())
```

#### 2. 运行 AI Code Review Agent

```python
from mimo_agent import CodeReviewer

reviewer = CodeReviewer(api_key="your-api-key")

# 审查单个文件
report = reviewer.review_file("src/main.py")
print(report.summary)
for issue in report.issues:
    print(f"  [{issue.severity}] {issue.message}")

# 审查 Git diff
report = reviewer.review_diff("HEAD~1..HEAD")
report.to_markdown("review-report.md")
```

#### 3. 运行模型评测

```python
from mimo_bench import BenchRunner

runner = BenchRunner()

# 添加模型
runner.add_model("mimo-v2.5", provider="mimo", api_key="your-key")
runner.add_model("gpt-4o", provider="openai", api_key="your-key")
runner.add_model("claude-sonnet-4-20250514", provider="anthropic", api_key="your-key")

# 运行推理能力评测
results = runner.run(reasoning_tasks=50, coding_tasks=30)
results.to_csv("benchmark_results.csv")
results.plot("benchmark_chart.png")
```

#### 4. CLI 命令行

```bash
# 设置 API Key
mimo config set-key YOUR_API_KEY

# 快速提问
mimo ask "用Python实现快速排序"

# 代码审查
mimo review ./src/main.py

# 运行评测
mimo bench --models mimo-v2.5,gpt-4o --tasks reasoning,coding
```

### 📊 Benchmark 示例结果

> 以下为示例数据，展示评测框架的输出格式

| 模型 | 推理准确率 | 代码生成通过率 | 平均响应时间 | 综合评分 |
|------|-----------|---------------|-------------|---------|
| MiMo-V2.5 | 92.3% | 89.7% | 1.2s | ⭐ 91.0 |
| GPT-4o | 93.1% | 91.2% | 2.1s | 92.1 |
| Claude Sonnet | 91.8% | 90.5% | 1.8s | 91.1 |

> MiMo V2.5 在推理和代码生成任务上表现出色，且响应速度有明显优势。

### 🤖 开发工具链

本项目使用以下 AI 工具开发：

| 工具 | 用途 |
|------|------|
| **Claude Code** | 代码生成、重构、测试编写 |
| **Cursor** | IDE 集成开发、代码补全 |
| **MiMo V2.5** | 核心推理模型、Agent 底座 |
| **Claude Sonnet** | 代码审查逻辑设计 |

### 📄 License

MIT License - 自由使用，欢迎贡献！

---

## English

### Overview

MiMo DevKit is a developer toolkit for [Xiaomi MiMo V2.5](https://mimo.xiaomi.com/) open-source models, providing a Python SDK, an AI Code Review Agent, and a multi-model benchmarking framework. Built entirely with AI-assisted development (Claude Code + Cursor).

### Features

- **📦 Python SDK** — Clean, typed API client for MiMo with streaming, multi-turn conversations, and structured output
- **🤖 Code Review Agent** — Automated code review powered by MiMo V2.5's reasoning capabilities
- **📊 Benchmark Framework** — Compare MiMo against GPT-4o, Claude, and other models on reasoning and coding tasks
- **🛠️ CLI Tool** — Quick command-line access to MiMo API

### Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/mimo-devkit.git
cd mimo-devkit
pip install -e .

# Configure
mimo config set-key YOUR_API_KEY

# Ask a question
mimo ask "Explain quicksort in Python"

# Code review
mimo review ./src/main.py
```

### Tech Stack

- **AI Tools**: Claude Code, Cursor
- **Models**: MiMo V2.5, Claude Sonnet, GPT-4o
- **Language**: Python 3.10+
- **License**: MIT

---

> 🎯 **Why MiMo?** MiMo V2.5 推理能力强、响应快、MIT 协议开源，适合作为 AI Agent 和开发工具的底层模型。MiMo DevKit 旨在降低开发者接入门槛，推动 MiMo 生态发展。
