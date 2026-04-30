"""审查报告生成器测试"""

import pytest
from mimo_agent.reporter import (
    IssueSeverity,
    ReviewIssue,
    ReviewReport,
)


class TestIssueSeverity:
    def test_emoji(self):
        assert IssueSeverity.CRITICAL.emoji == "🔴"
        assert IssueSeverity.WARNING.emoji == "🟡"
        assert IssueSeverity.INFO.emoji == "🔵"
        assert IssueSeverity.SUGGESTION.emoji == "💡"

    def test_rank_ordering(self):
        assert IssueSeverity.CRITICAL.rank < IssueSeverity.WARNING.rank
        assert IssueSeverity.WARNING.rank < IssueSeverity.INFO.rank


class TestReviewReport:
    def test_empty_report(self):
        report = ReviewReport(filename="test.py")
        assert report.critical_count == 0
        assert len(report.issues) == 0

    def test_issue_counts(self):
        report = ReviewReport(
            filename="test.py",
            issues=[
                ReviewIssue(IssueSeverity.CRITICAL, "严重问题"),
                ReviewIssue(IssueSeverity.CRITICAL, "另一个严重问题"),
                ReviewIssue(IssueSeverity.WARNING, "警告"),
                ReviewIssue(IssueSeverity.INFO, "信息"),
            ],
        )
        assert report.critical_count == 2
        assert report.warning_count == 1
        assert report.info_count == 1

    def test_to_markdown(self):
        report = ReviewReport(
            filename="test.py",
            score=8.5,
            issues=[ReviewIssue(IssueSeverity.WARNING, "测试警告")],
            summary="测试总结",
        )
        md = report.to_markdown()
        assert "test.py" in md
        assert "8.5" in md
        assert "测试警告" in md

    def test_to_json(self):
        report = ReviewReport(
            filename="test.py",
            issues=[ReviewIssue(IssueSeverity.INFO, "测试信息", line=42)],
        )
        json_str = report.to_json()
        assert '"filename": "test.py"' in json_str
        assert "42" in json_str

    def test_from_ai_response_json(self):
        response = '''[
            {"severity": "warning", "message": "缺少类型注解", "category": "readability", "line": 5},
            {"severity": "info", "message": "建议使用 f-string", "category": "best_practice"}
        ]'''
        report = ReviewReport.from_ai_response("test.py", response)
        assert len(report.issues) == 2
        assert report.issues[0].severity == IssueSeverity.WARNING

    def test_from_ai_response_with_score(self):
        response = '''
        [{"severity": "info", "message": "代码质量不错"}]
        \n评分: 8.5/10
        '''
        report = ReviewReport.from_ai_response("test.py", response)
        assert report.score == 8.5
