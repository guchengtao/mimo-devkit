#!/usr/bin/env python3
"""
MiMo CLI — 命令行工具

快速调用 MiMo API，进行代码审查和模型评测。
"""

import argparse
import sys
from pathlib import Path

from mimo_sdk import MiMoClient
from mimo_sdk.utils import load_config, save_config


def cmd_config(args):
    """配置管理"""
    if args.config_action == "set-key":
        if not args.key:
            print("❌ 请提供 API Key: mimo config set-key YOUR_KEY")
            return
        config = load_config()
        config["api_key"] = args.key
        save_config(config)
        print("✅ API Key 已保存")
    elif args.config_action == "show":
        config = load_config()
        if "api_key" in config:
            masked = config["api_key"][:8] + "..." + config["api_key"][-4:]
            print(f"API Key: {masked}")
        else:
            print("未配置 API Key")


def cmd_ask(args):
    """快速提问"""
    config = load_config()
    client = MiMoClient(api_key=config.get("api_key", ""))

    question = " ".join(args.question)
    if not question:
        print("❌ 请输入问题: mimo ask '你的问题'")
        return

    if args.stream:
        print("🤖 ", end="", flush=True)
        for chunk in client.chat_stream(question):
            print(chunk.content, end="", flush=True)
        print()
    else:
        response = client.chat(question)
        print(f"\n🤖 {response.content}")
        print(f"\n⏱️  {response.latency_ms:.0f}ms | 📊 {response.usage.total_tokens} tokens")


def cmd_review(args):
    """代码审查"""
    from mimo_agent import CodeReviewer

    config = load_config()
    reviewer = CodeReviewer(api_key=config.get("api_key", ""))

    filepath = args.file
    if not Path(filepath).exists():
        print(f"❌ 文件不存在: {filepath}")
        return

    print(f"🔍 审查文件: {filepath} ...")
    report = reviewer.review_file(filepath, security_only=args.security)

    md = report.to_markdown()
    print(md)

    if args.output:
        report.to_markdown(args.output)
        print(f"\n📝 报告已保存: {args.output}")


def cmd_bench(args):
    """模型评测"""
    from mimo_bench import BenchRunner
    from mimo_bench.tasks import TaskCategory

    config = load_config()
    runner = BenchRunner()

    runner.add_model(
        name="mimo-v2.5",
        provider="mimo",
        api_key=config.get("api_key", ""),
    )

    categories = None
    if args.categories:
        categories = [TaskCategory(c) for c in args.categories.split(",")]

    results = runner.run(categories=categories)
    results.print_table()

    if args.output:
        results.to_csv(args.output)
        print(f"📊 结果已保存: {args.output}")


def main():
    parser = argparse.ArgumentParser(
        prog="mimo",
        description="🚀 MiMo DevKit CLI — Xiaomi MiMo V2.5 开发者命令行工具",
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # config
    p_config = subparsers.add_parser("config", help="配置管理")
    p_config.add_argument("config_action", choices=["set-key", "show"])
    p_config.add_argument("key", nargs="?")
    p_config.set_defaults(func=cmd_config)

    # ask
    p_ask = subparsers.add_parser("ask", help="快速提问")
    p_ask.add_argument("question", nargs="+")
    p_ask.add_argument("--stream", "-s", action="store_true", help="流式输出")
    p_ask.set_defaults(func=cmd_ask)

    # review
    p_review = subparsers.add_parser("review", help="代码审查")
    p_review.add_argument("file", help="要审查的文件路径")
    p_review.add_argument("--security", action="store_true", help="仅安全审查")
    p_review.add_argument("--output", "-o", help="报告输出路径")
    p_review.set_defaults(func=cmd_review)

    # bench
    p_bench = subparsers.add_parser("bench", help="模型评测")
    p_bench.add_argument("--categories", "-c", help="评测类别 (reasoning,coding,math)")
    p_bench.add_argument("--output", "-o", help="结果输出路径 (CSV)")
    p_bench.set_defaults(func=cmd_bench)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    args.func(args)


if __name__ == "__main__":
    main()
