"""
评测运行器 — 管理多模型评测的执行和结果收集
"""

from __future__ import annotations

import csv
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from mimo_bench.tasks import (
    BenchResult,
    ModelSummary,
    Task,
    TaskCategory,
    get_tasks,
)
from mimo_sdk import MiMoClient


@dataclass
class ModelConfig:
    """评测模型配置"""

    name: str
    provider: str  # "mimo", "openai", "anthropic"
    api_key: str
    base_url: Optional[str] = None
    model_id: Optional[str] = None  # 实际 API 使用的模型 ID

    @property
    def effective_model_id(self) -> str:
        return self.model_id or self.name


@dataclass
class BenchRunResult:
    """完整评测运行结果"""

    summaries: list[ModelSummary] = field(default_factory=list)
    total_time_ms: float = 0.0
    categories_tested: list[str] = field(default_factory=list)

    def to_csv(self, filepath: str) -> None:
        """导出 CSV 结果"""
        path = Path(filepath)
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                ["Model", "Total", "Correct", "Accuracy%", "Avg Latency (ms)", "Tokens/s"]
            )
            for s in self.summaries:
                writer.writerow(
                    [
                        s.model,
                        s.total_tasks,
                        s.correct,
                        round(s.accuracy, 1),
                        round(s.avg_latency_ms, 0),
                        round(s.tokens_per_second, 1),
                    ]
                )

    def to_json(self) -> str:
        return json.dumps(
            {
                "summaries": [s.to_dict() for s in self.summaries],
                "total_time_ms": self.total_time_ms,
                "categories": self.categories_tested,
            },
            indent=2,
            ensure_ascii=False,
        )

    def plot(self, filepath: str) -> None:
        """生成可视化图表"""
        try:
            import matplotlib.pyplot as plt
            import matplotlib

            matplotlib.rcParams["font.sans-serif"] = ["SimHei", "Arial Unicode MS", "DejaVu Sans"]
            matplotlib.rcParams["axes.unicode_minus"] = False
        except ImportError:
            print("⚠️  需要安装 matplotlib: pip install matplotlib")
            return

        models = [s.model for s in self.summaries]
        accuracies = [s.accuracy for s in self.summaries]
        latencies = [s.avg_latency_ms for s in self.summaries]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

        # 准确率对比
        colors = ["#FF6B35" if "mimo" in m.lower() else "#4A90D9" for m in models]
        bars = ax1.bar(models, accuracies, color=colors, edgecolor="white", linewidth=1.5)
        ax1.set_title("Accuracy Comparison (%)", fontsize=14, fontweight="bold")
        ax1.set_ylabel("Accuracy (%)")
        ax1.set_ylim(0, 105)
        for bar, acc in zip(bars, accuracies):
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 1,
                f"{acc:.1f}%",
                ha="center",
                fontweight="bold",
            )

        # 延迟对比
        bars2 = ax2.bar(models, latencies, color=colors, edgecolor="white", linewidth=1.5)
        ax2.set_title("Average Latency (ms)", fontsize=14, fontweight="bold")
        ax2.set_ylabel("Latency (ms)")
        for bar, lat in zip(bars2, latencies):
            ax2.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 5,
                f"{lat:.0f}ms",
                ha="center",
                fontweight="bold",
            )

        plt.tight_layout()
        plt.savefig(filepath, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"📊 图表已保存: {filepath}")

    def print_table(self) -> None:
        """打印对比表格"""
        print("\n" + "=" * 70)
        print("  📊 MiMo Bench 评测结果")
        print("=" * 70)
        header = f"{'Model':<20} {'Total':>6} {'Correct':>8} {'Accuracy':>10} {'Latency':>10} {'Tokens/s':>10}"
        print(header)
        print("-" * 70)
        for s in self.summaries:
            print(
                f"{s.model:<20} {s.total_tasks:>6} {s.correct:>8} "
                f"{s.accuracy:>9.1f}% {s.avg_latency_ms:>8.0f}ms {s.tokens_per_second:>9.1f}"
            )
        print("=" * 70 + "\n")


class BenchRunner:
    """
    评测运行器

    使用示例:
        runner = BenchRunner()
        runner.add_model("mimo-v2.5", provider="mimo", api_key="key1")
        runner.add_model("gpt-4o", provider="openai", api_key="key2")
        results = runner.run(categories=[TaskCategory.REASONING, TaskCategory.CODING])
        results.print_table()
        results.to_csv("results.csv")
    """

    def __init__(self):
        self.models: list[ModelConfig] = []

    def add_model(
        self,
        name: str,
        provider: str,
        api_key: str,
        base_url: Optional[str] = None,
        model_id: Optional[str] = None,
    ) -> None:
        """添加评测模型"""
        self.models.append(
            ModelConfig(
                name=name,
                provider=provider,
                api_key=api_key,
                base_url=base_url,
                model_id=model_id,
            )
        )

    def run(
        self,
        categories: Optional[list[TaskCategory]] = None,
        difficulty: Optional[str] = None,
        tasks_per_category: Optional[int] = None,
    ) -> BenchRunResult:
        """
        运行评测

        Args:
            categories: 评测类别列表
            difficulty: 难度筛选
            tasks_per_category: 每个类别的任务数限制

        Returns:
            BenchRunResult 评测结果
        """
        tasks = get_tasks(categories=categories, limit=tasks_per_category)
        cat_names = [c.value for c in (categories or list(TaskCategory))]

        print(f"🚀 开始评测 — {len(self.models)} 个模型, {len(tasks)} 个任务")
        print(f"   评测类别: {', '.join(cat_names)}")
        print()

        result = BenchRunResult(categories_tested=cat_names)
        start_time = time.time()

        for model_cfg in self.models:
            print(f"⏳ 评测模型: {model_cfg.name} ...")
            summary = self._run_model(model_cfg, tasks)
            result.summaries.append(summary)
            print(
                f"   ✅ {model_cfg.name}: {summary.accuracy:.1f}% 准确率, "
                f"{summary.avg_latency_ms:.0f}ms 平均延迟"
            )

        result.total_time_ms = (time.time() - start_time) * 1000
        print(f"\n⏱️  总耗时: {result.total_time_ms / 1000:.1f}s")

        return result

    def _run_model(self, config: ModelConfig, tasks: list[Task]) -> ModelSummary:
        """运行单个模型的评测"""
        summary = ModelSummary(model=config.name)

        for task in tasks:
            try:
                result = self._run_single(config, task)
                summary.results.append(result)
                summary.total_tasks += 1
                if result.correct:
                    summary.correct += 1
                summary.total_latency_ms += result.latency_ms
                summary.total_tokens += result.tokens_used
            except Exception as e:
                print(f"   ⚠️  任务 {task.task_id} 失败: {e}")
                summary.total_tasks += 1  # 记为错误

        return summary

    def _run_single(self, config: ModelConfig, task: Task) -> BenchResult:
        """运行单个任务"""
        client = MiMoClient(
            api_key=config.api_key,
            base_url=config.base_url or "https://api.mimo.xiaomi.com/v1",
        )

        response = client.chat(
            task.prompt,
            model=config.effective_model_id,
        )

        correct = task.check_answer(response.content)

        return BenchResult(
            task=task,
            model=config.name,
            response=response.content,
            correct=correct,
            latency_ms=response.latency_ms,
            tokens_used=response.usage.total_tokens,
        )
