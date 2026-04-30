"""
审查报告生成器 — 将审查结果格式化输出
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class IssueSeverity(str, Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"
    SUGGESTION = "suggestion"

    @property
    def emoji(self) -> str:
        return {
            IssueSeverity.CRITICAL: "🔴",
            IssueSeverity.WARNING: "🟡",
            IssueSeverity.INFO: "🔵",
            IssueSeverity.SUGGESTION: "💡",
        }[self]

    @property
    def rank(self) -> int:
        return {IssueSeverity.CRITICAL: 0, IssueSeverity.WARNING: 1, IssueSeverity.INFO: 2, IssueSeverity.SUGGESTION: 3}[
            self
        ]


@dataclass
class ReviewIssue:
    """单个审查问题"""

    severity: IssueSeverity
    message: str
    category: str = "general"
    line: Optional[int] = None
    suggestion: Optional[str] = None

    def to_dict(self) -> dict:
        d = {
            "severity": self.severity.value,
            "category": self.category,
            "message": self.message,
        }
        if self.line is not None:
            d["line"] = self.line
        if self.suggestion:
            d["suggestion"] = self.suggestion
        return d


@dataclass
class ReviewReport:
    """代码审查报告"""

    filename: str
    issues: list[ReviewIssue] = field(default_factory=list)
    score: Optional[float] = None
    summary: str = ""
    model_used: str = ""
    latency_ms: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    @property
    def critical_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.CRITICAL)

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.WARNING)

    @property
    def info_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.INFO)

    @property
    def suggestion_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.SUGGESTION)

    def to_markdown(self, output_path: Optional[str] = None) -> str:
        """生成 Markdown 格式的审查报告"""
        lines = [
            f"# 🔍 代码审查报告",
            f"",
            f"**文件**: `{self.filename}`",
            f"**模型**: {self.model_used}",
            f"**时间**: {self.timestamp}",
            f"**延迟**: {self.latency_ms:.0f}ms",
            "",
        ]

        if self.score is not None:
            score_emoji = "🟢" if self.score >= 8 else "🟡" if self.score >= 6 else "🔴"
            lines.append(f"## 评分: {score_emoji} {self.score}/10")
            lines.append("")

        # 统计
        lines.append("## 问题统计")
        lines.append(f"| 级别 | 数量 |")
        lines.append(f"|------|------|")
        lines.append(f"| 🔴 严重 | {self.critical_count} |")
        lines.append(f"| 🟡 警告 | {self.warning_count} |")
        lines.append(f"| 🔵 信息 | {self.info_count} |")
        lines.append(f"| 💡 建议 | {self.suggestion_count} |")
        lines.append(f"| **总计** | **{len(self.issues)}** |")
        lines.append("")

        # 问题列表
        if self.issues:
            lines.append("## 问题详情")
            lines.append("")
            sorted_issues = sorted(self.issues, key=lambda i: i.severity.rank)
            for i, issue in enumerate(sorted_issues, 1):
                line_info = f" (L{issue.line})" if issue.line else ""
                lines.append(f"### {issue.emoji} [{issue.severity.value.upper()}] {issue.category}{line_info}")
                lines.append(f"{issue.message}")
                if issue.suggestion:
                    lines.append(f"\n> 💡 **建议**: {issue.suggestion}")
                lines.append("")

        # 总结
        if self.summary:
            lines.append("## 总结")
            lines.append(self.summary)
            lines.append("")

        md_content = "\n".join(lines)

        if output_path:
            from pathlib import Path

            Path(output_path).write_text(md_content, encoding="utf-8")

        return md_content

    def to_json(self) -> str:
        """生成 JSON 格式结果"""
        return json.dumps(
            {
                "filename": self.filename,
                "score": self.score,
                "issue_count": len(self.issues),
                "issues": [i.to_dict() for i in self.issues],
                "summary": self.summary,
                "model": self.model_used,
                "latency_ms": self.latency_ms,
                "timestamp": self.timestamp,
            },
            indent=2,
            ensure_ascii=False,
        )

    @classmethod
    def from_ai_response(cls, filename: str, response_text: str, **kwargs) -> ReviewReport:
        """从 AI 响应文本解析审查报告"""
        issues = []
        score = None
        summary = ""

        try:
            # 尝试提取 JSON
            json_match = response_text
            if "```json" in response_text:
                start = response_text.index("```json") + 7
                end = response_text.index("```", start)
                json_match = response_text[start:end].strip()

            data = json.loads(json_match)
            if isinstance(data, list):
                for item in data:
                    issues.append(
                        ReviewIssue(
                            severity=IssueSeverity(item.get("severity", "info")),
                            category=item.get("category", "general"),
                            message=item.get("message", ""),
                            line=item.get("line"),
                            suggestion=item.get("suggestion"),
                        )
                    )
        except (json.JSONDecodeError, ValueError):
            # JSON 解析失败，作为纯文本摘要
            summary = response_text

        # 尝试提取评分
        import re

        score_match = re.search(r"(?:评分|score)[:：]?\s*(\d+(?:\.\d+)?)\s*/\s*10", response_text, re.IGNORECASE)
        if score_match:
            score = float(score_match.group(1))

        if not summary:
            # 提取最后一段作为总结
            paragraphs = response_text.strip().split("\n\n")
            summary = paragraphs[-1] if paragraphs else ""

        return cls(
            filename=filename,
            issues=issues,
            score=score,
            summary=summary,
            **kwargs,
        )
