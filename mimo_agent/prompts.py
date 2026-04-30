"""
Prompt 模板 — 代码审查的提示词设计

精心设计的 Prompt 是 AI Agent 的核心。以下模板针对不同审查场景优化。
"""

CODE_REVIEW_SYSTEM = """你是一位资深软件工程师，擅长代码审查。
你的审查风格：直接、具体、建设性。
你关注的维度：
1. 🐛 Bug 和逻辑错误
2. 🔒 安全漏洞
3. ⚡ 性能问题
4. 📖 代码可读性
5. 🏗️ 架构和设计模式
6. ✅ 最佳实践

输出格式要求（JSON 数组）：
```json
[
  {
    "severity": "critical|warning|info|suggestion",
    "line": 行号（如适用），
    "category": "bug|security|performance|readability|architecture|best_practice",
    "message": "问题描述",
    "suggestion": "修复建议"
  }
]
```

如果代码质量良好，也请说明亮点。最后给出整体评分（1-10）和总结。"""

FILE_REVIEW_PROMPT = """请审查以下代码文件：

**文件**: `{filename}`
**语言**: {language}

```{language}
{code}
```

请按照系统提示中的 JSON 格式输出审查结果。"""

DIFF_REVIEW_PROMPT = """请审查以下 Git diff 变更：

```diff
{diff}
```

请重点关注：
1. 新增代码的正确性
2. 变更是否引入回归风险
3. 删除的代码是否安全
4. 变更的完整性

请按照系统提示中的 JSON 格式输出审查结果。"""

SECURITY_REVIEW_PROMPT = """请对以下代码进行**安全专项审查**：

**文件**: `{filename}`

```{language}
{code}
```

请特别关注：
- SQL 注入
- XSS 漏洞
- 硬编码密钥/密码
- 不安全的反序列化
- 路径遍历
- 权限绕过
- 不安全的随机数生成
- 敏感信息泄露

请按照系统提示中的 JSON 格式输出审查结果，仅报告安全相关问题。"""

SUMMARY_PROMPT = """请根据以下代码审查结果，生成一份简洁的审查报告摘要：

审查结果：
{review_results}

请用中文输出，格式如下：
## 审查报告摘要
- **总问题数**: X
- **严重问题**: X
- **警告**: X
- **建议**: X
- **整体评分**: X/10

### 关键发现
（列出最重要的 3 个问题）

### 总体评价
（2-3 句话总结代码质量）"""

# 语言映射
LANGUAGE_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".jsx": "jsx",
    ".tsx": "tsx",
    ".java": "java",
    ".cpp": "cpp",
    ".c": "c",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
    ".cs": "csharp",
    ".sh": "bash",
    ".sql": "sql",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
    ".md": "markdown",
}


def detect_language(filename: str) -> str:
    """根据文件扩展名检测编程语言"""
    from pathlib import Path

    ext = Path(filename).suffix.lower()
    return LANGUAGE_MAP.get(ext, "text")
