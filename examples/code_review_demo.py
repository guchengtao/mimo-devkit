#!/usr/bin/env python3
"""
AI Code Review Agent 演示

运行方式:
    export MIMO_API_KEY="your-api-key"
    python examples/code_review_demo.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mimo_agent import CodeReviewer


# 示例代码（故意包含一些问题）
SAMPLE_CODE = '''
import json
import os

def load_user_data(user_id):
    """加载用户数据"""
    # 问题1: SQL 注入风险（模拟）
    query = f"SELECT * FROM users WHERE id = '{user_id}'"

    # 问题2: 硬编码路径
    filepath = "/data/users/" + user_id + ".json"

    # 问题3: 没有异常处理
    with open(filepath, "r") as f:
        data = json.load(f)

    # 问题4: eval 安全隐患
    if "config" in data:
        data["parsed_config"] = eval(data["config"])

    return data


def calculate_discount(price, user_type):
    """计算折扣"""
    # 问题5: 硬编码魔法数字
    if user_type == "vip":
        return price * 0.8
    elif user_type == "svip":
        return price * 0.6
    else:
        return price


class DatabaseManager:
    # 问题6: 单例模式实现不安全（非线程安全）
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self.connection = None

    def connect(self):
        # 问题7: 硬编码数据库密码
        self.connection = {
            "host": "localhost",
            "port": 3306,
            "user": "root",
            "password": "admin123"
        }
'''


def main():
    print("=" * 60)
    print("  🤖 AI Code Review Agent 演示")
    print("=" * 60)

    reviewer = CodeReviewer()

    # 写入临时文件
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(SAMPLE_CODE)
        temp_path = f.name

    try:
        # 1. 标准代码审查
        print("\n📋 标准代码审查:")
        print("-" * 40)
        report = reviewer.review_file(temp_path)
        md = report.to_markdown()
        print(md)

        # 2. 安全专项审查
        print("\n🔒 安全专项审查:")
        print("-" * 40)
        security_report = reviewer.review_file(temp_path, security_only=True)
        print(security_report.to_markdown())

        # 保存报告
        report.to_markdown("examples/review_report.md")
        security_report.to_markdown("examples/security_report.md")
        print("📝 报告已保存到 examples/ 目录")

    finally:
        os.unlink(temp_path)

    print("\n✅ 演示完成！")


if __name__ == "__main__":
    main()
