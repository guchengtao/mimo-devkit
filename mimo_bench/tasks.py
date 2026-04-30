"""
评测任务集 — 定义标准化的评测任务
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class TaskCategory(str, Enum):
    REASONING = "reasoning"
    CODING = "coding"
    MATH = "math"
    LANGUAGE = "language"
    KNOWLEDGE = "knowledge"


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


@dataclass
class Task:
    """单个评测任务"""

    task_id: str
    category: TaskCategory
    difficulty: Difficulty
    prompt: str
    expected_answer: str
    description: str = ""
    tags: list[str] = field(default_factory=list)

    def check_answer(self, response: str) -> bool:
        """检查回答是否正确（简单的关键词匹配）"""
        return self.expected_answer.lower().strip() in response.lower()


@dataclass
class BenchResult:
    """单次评测结果"""

    task: Task
    model: str
    response: str
    correct: bool
    latency_ms: float
    tokens_used: int = 0

    @property
    def response_length(self) -> int:
        return len(self.response)


@dataclass
class ModelSummary:
    """模型评测汇总"""

    model: str
    total_tasks: int = 0
    correct: int = 0
    total_latency_ms: float = 0.0
    total_tokens: int = 0
    results: list[BenchResult] = field(default_factory=list)

    @property
    def accuracy(self) -> float:
        if self.total_tasks == 0:
            return 0.0
        return self.correct / self.total_tasks * 100

    @property
    def avg_latency_ms(self) -> float:
        if self.total_tasks == 0:
            return 0.0
        return self.total_latency_ms / self.total_tasks

    @property
    def tokens_per_second(self) -> float:
        total_sec = self.total_latency_ms / 1000
        if total_sec <= 0:
            return 0.0
        return self.total_tokens / total_sec

    def to_dict(self) -> dict:
        return {
            "model": self.model,
            "total_tasks": self.total_tasks,
            "correct": self.correct,
            "accuracy": round(self.accuracy, 1),
            "avg_latency_ms": round(self.avg_latency_ms, 0),
            "total_tokens": self.total_tokens,
            "tokens_per_second": round(self.tokens_per_second, 1),
        }


# ========== 内置评测任务 ==========

REASONING_TASKS = [
    Task(
        task_id="reasoning_01",
        category=TaskCategory.REASONING,
        difficulty=Difficulty.EASY,
        prompt="一个房间里有3个开关，对应隔壁房间的3盏灯。你只能进入隔壁房间一次。如何确定每个开关对应哪盏灯？",
        expected_answer="先开第一个开关等几分钟，关掉，开第二个开关，去隔壁房间",
        description="经典逻辑推理题",
        tags=["逻辑", "经典"],
    ),
    Task(
        task_id="reasoning_02",
        category=TaskCategory.REASONING,
        difficulty=Difficulty.MEDIUM,
        prompt="农夫需要把狐狸、鸡和谷物运过河。船每次只能载农夫和一样东西。如果农夫不在场，狐狸会吃鸡，鸡会吃谷物。请给出最优解。",
        expected_answer="先把鸡运过河",
        description="经典过河问题",
        tags=["逻辑", "优化"],
    ),
    Task(
        task_id="reasoning_03",
        category=TaskCategory.REASONING,
        difficulty=Difficulty.HARD,
        prompt="有5个人分别叫A、B、C、D、E。已知：(1) A的年龄比B大；(2) C的年龄比D小；(3) B的年龄比D大；(4) E的年龄比A大但比C小。请按年龄从大到小排列。",
        expected_answer="E, A, B, D, C",
        description="逻辑排序推理",
        tags=["逻辑", "排序"],
    ),
    Task(
        task_id="reasoning_04",
        category=TaskCategory.REASONING,
        difficulty=Difficulty.MEDIUM,
        prompt="一个班级有40个学生。25人喜欢数学，20人喜欢语文，10人两个都喜欢。有多少人两个都不喜欢？",
        expected_answer="5",
        description="集合运算推理",
        tags=["数学", "集合"],
    ),
    Task(
        task_id="reasoning_05",
        category=TaskCategory.REASONING,
        difficulty=Difficulty.HARD,
        prompt="有三个盒子，一个装两个红球，一个装两个蓝球，一个装一红一蓝。标签全贴错了。你从标着'一红一蓝'的盒子里摸出一个球是红色的。这个盒子里另一个球是什么颜色？",
        expected_answer="红色",
        description="贝叶斯推理",
        tags=["概率", "推理"],
    ),
]

CODING_TASKS = [
    Task(
        task_id="coding_01",
        category=TaskCategory.CODING,
        difficulty=Difficulty.EASY,
        prompt="用 Python 写一个函数，判断一个字符串是否是回文字符串（忽略大小写和非字母数字字符）。",
        expected_answer="def is_palindrome",
        description="回文判断",
        tags=["字符串", "Python"],
    ),
    Task(
        task_id="coding_02",
        category=TaskCategory.CODING,
        difficulty=Difficulty.MEDIUM,
        prompt="用 Python 实现二叉树的层序遍历（BFS），返回每一层的节点值列表。",
        expected_answer="def level_order",
        description="二叉树层序遍历",
        tags=["树", "BFS", "Python"],
    ),
    Task(
        task_id="coding_03",
        category=TaskCategory.CODING,
        difficulty=Difficulty.HARD,
        prompt="用 Python 实现 LRU Cache，支持 get(key) 和 put(key, value) 操作，时间复杂度均为 O(1)。",
        expected_answer="class LRUCache",
        description="LRU 缓存实现",
        tags=["设计", "数据结构", "Python"],
    ),
    Task(
        task_id="coding_04",
        category=TaskCategory.CODING,
        difficulty=Difficulty.MEDIUM,
        prompt="用 Python 实现一个函数，找到数组中第K大的元素（要求时间复杂度优于 O(n log n)）。",
        expected_answer="def find_kth_largest",
        description="第K大元素",
        tags=["排序", "堆", "Python"],
    ),
    Task(
        task_id="coding_05",
        category=TaskCategory.CODING,
        difficulty=Difficulty.HARD,
        prompt="用 Python 实现正则表达式匹配，支持 '.' 和 '*'（'.' 匹配任意单个字符，'*' 匹配零个或多个前一个字符）。",
        expected_answer="def is_match",
        description="正则表达式匹配",
        tags=["动态规划", "字符串", "Python"],
    ),
]

MATH_TASKS = [
    Task(
        task_id="math_01",
        category=TaskCategory.MATH,
        difficulty=Difficulty.EASY,
        prompt="计算: 2^10 + 3^5 = ?",
        expected_answer="1267",
        description="基础幂运算",
        tags=["计算"],
    ),
    Task(
        task_id="math_02",
        category=TaskCategory.MATH,
        difficulty=Difficulty.MEDIUM,
        prompt="一个等差数列的首项为3，公差为5，求前20项的和。",
        expected_answer="1010",
        description="等差数列求和",
        tags=["数列"],
    ),
    Task(
        task_id="math_03",
        category=TaskCategory.MATH,
        difficulty=Difficulty.HARD,
        prompt="求不定积分 ∫(x²+1)/(x⁴+1)dx 的结果。",
        expected_answer="arctan",
        description="不定积分",
        tags=["微积分"],
    ),
]

# 注册所有任务
TASK_REGISTRY: dict[TaskCategory, list[Task]] = {
    TaskCategory.REASONING: REASONING_TASKS,
    TaskCategory.CODING: CODING_TASKS,
    TaskCategory.MATH: MATH_TASKS,
}


def get_tasks(
    categories: Optional[list[TaskCategory]] = None,
    difficulty: Optional[Difficulty] = None,
    limit: Optional[int] = None,
) -> list[Task]:
    """获取评测任务（支持筛选）"""
    tasks = []
    cats = categories or list(TASK_REGISTRY.keys())
    for cat in cats:
        tasks.extend(TASK_REGISTRY.get(cat, []))

    if difficulty:
        tasks = [t for t in tasks if t.difficulty == difficulty]

    if limit:
        tasks = tasks[:limit]

    return tasks
