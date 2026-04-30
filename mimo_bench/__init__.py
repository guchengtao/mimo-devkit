"""
MiMo Bench — 多模型评测框架

对比 MiMo V2.5 与主流模型在推理、代码生成等任务上的表现。
"""

from mimo_bench.runner import BenchRunner
from mimo_bench.tasks import Task, TaskCategory, TASK_REGISTRY

__all__ = [
    "BenchRunner",
    "Task",
    "TaskCategory",
    "TASK_REGISTRY",
]
