"""
AI Code Review Agent — 核心审查逻辑

使用 MiMo V2.5 进行智能代码审查，支持：
- 单文件审查
- Git diff 审查
- 安全专项审查
- 批量审查
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Optional

from mimo_agent.prompts import (
    CODE_REVIEW_SYSTEM,
    DIFF_REVIEW_PROMPT,
    FILE_REVIEW_PROMPT,
    SECURITY_REVIEW_PROMPT,
    SUMMARY_PROMPT,
    detect_language,
)
from mimo_agent.reporter import ReviewReport, ReviewIssue, IssueSeverity
from mimo_sdk import MiMoClient


class CodeReviewer:
    """
    AI 代码审查 Agent

    基于 MiMo V2.5 的推理能力进行代码审查。

    使用示例:
        reviewer = CodeReviewer(api_key="your-key")
        report = reviewer.review_file("main.py")
        report.to_markdown("review.md")
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "MiMo-V2.5",
        base_url: Optional[str] = None,
    ):
        self.client = MiMoClient(
            api_key=api_key,
            base_url=base_url or "https://api.mimo.xiaomi.com/v1",
        )
        self.model = model

    def review_file(self, filepath: str, security_only: bool = False) -> ReviewReport:
        """
        审查单个文件

        Args:
            filepath: 文件路径
            security_only: 是否仅进行安全审查

        Returns:
            ReviewReport 审查报告
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {filepath}")

        code = path.read_text(encoding="utf-8")
        language = detect_language(filepath)

        if security_only:
            prompt = SECURITY_REVIEW_PROMPT.format(
                filename=path.name, language=language, code=code
            )
        else:
            prompt = FILE_REVIEW_PROMPT.format(
                filename=path.name, language=language, code=code
            )

        response = self.client.chat(
            prompt,
            model=self.model,
            system_prompt=CODE_REVIEW_SYSTEM,
        )

        return ReviewReport.from_ai_response(
            filename=str(path),
            response_text=response.content,
            model_used=response.model,
            latency_ms=response.latency_ms,
        )

    def review_diff(self, diff_range: str = "HEAD~1..HEAD") -> ReviewReport:
        """
        审查 Git diff

        Args:
            diff_range: Git diff 范围，如 "HEAD~1..HEAD" 或 "main..feature"

        Returns:
            ReviewReport 审查报告
        """
        diff = self._get_git_diff(diff_range)
        if not diff:
            return ReviewReport(
                filename=f"diff:{diff_range}",
                summary="没有检测到代码变更。",
            )

        prompt = DIFF_REVIEW_PROMPT.format(diff=diff)

        response = self.client.chat(
            prompt,
            model=self.model,
            system_prompt=CODE_REVIEW_SYSTEM,
        )

        return ReviewReport.from_ai_response(
            filename=f"diff:{diff_range}",
            response_text=response.content,
            model_used=response.model,
            latency_ms=response.latency_ms,
        )

    def review_directory(
        self,
        dirpath: str,
        extensions: Optional[list[str]] = None,
        exclude: Optional[list[str]] = None,
    ) -> list[ReviewReport]:
        """
        批量审查目录中的文件

        Args:
            dirpath: 目录路径
            extensions: 只审查指定扩展名的文件 (如 [".py", ".js"])
            exclude: 排除的目录或文件模式

        Returns:
            审查报告列表
        """
        path = Path(dirpath)
        if not path.is_dir():
            raise NotADirectoryError(f"目录不存在: {dirpath}")

        exclude = exclude or ["__pycache__", "node_modules", ".git", "venv", ".env"]
        extensions = extensions or [".py", ".js", ".ts", ".go", ".java", ".rs"]

        reports = []
        for file_path in sorted(path.rglob("*")):
            if file_path.is_file() and file_path.suffix in extensions:
                # 检查排除规则
                if any(ex in str(file_path) for ex in exclude):
                    continue
                try:
                    report = self.review_file(str(file_path))
                    reports.append(report)
                except Exception as e:
                    reports.append(
                        ReviewReport(
                            filename=str(file_path),
                            summary=f"审查失败: {e}",
                        )
                    )

        return reports

    def generate_summary(self, reports: list[ReviewReport]) -> str:
        """根据多个审查报告生成综合摘要"""
        all_results = []
        for r in reports:
            for issue in r.issues:
                all_results.append(
                    f"[{issue.severity.value}] {r.filename}: {issue.message}"
                )

        if not all_results:
            return "所有文件审查通过，未发现问题。"

        response = self.client.chat(
            SUMMARY_PROMPT.format(review_results="\n".join(all_results)),
            model=self.model,
        )
        return response.content

    @staticmethod
    def _get_git_diff(diff_range: str) -> str:
        """获取 Git diff 内容"""
        try:
            result = subprocess.run(
                ["git", "diff", diff_range],
                capture_output=True,
                text=True,
                timeout=30,
            )
            return result.stdout
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return ""
