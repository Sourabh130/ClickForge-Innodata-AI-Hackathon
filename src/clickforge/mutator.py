"""Mutation Testing Engine for ClickForge.

Executes mutation analysis to prove benchmark verifiers detect faulty solutions,
partial implementations, and regression test breaks.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from clickforge.config import DEFAULT_REPO_DIR, TaskDefinition
from clickforge.tasks import get_all_tasks


@dataclass
class MutationResult:
    """Outcome of testing a single mutation."""

    task_id: str
    mutation_id: str
    description: str
    killed: bool
    reward: float
    expected_outcome: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class MutationSuiteReport:
    """Comprehensive report of mutation testing across all tasks."""

    total_mutations: int
    mutations_killed: int
    kill_rate_pct: float
    fractional_score_proven: bool
    fractional_reward_sample: float
    regression_break_proven: bool
    results: list[MutationResult] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_mutations": self.total_mutations,
            "mutations_killed": self.mutations_killed,
            "kill_rate_pct": round(self.kill_rate_pct, 2),
            "fractional_score_proven": self.fractional_score_proven,
            "fractional_reward_sample": self.fractional_reward_sample,
            "regression_break_proven": self.regression_break_proven,
            "results": [
                {
                    "task_id": r.task_id,
                    "mutation_id": r.mutation_id,
                    "description": r.description,
                    "killed": r.killed,
                    "reward": r.reward,
                    "expected_outcome": r.expected_outcome,
                }
                for r in self.results
            ],
        }


class MutationRunner:
    """Executes mutation suite across benchmark tasks."""

    def __init__(self, repo_dir: Path | None = None) -> None:
        self.repo_dir = Path(repo_dir) if repo_dir else DEFAULT_REPO_DIR

    def run_all(self, tasks: list[TaskDefinition] | None = None) -> MutationSuiteReport:
        """Run all task mutations and special validation cases."""
        if tasks is None:
            tasks = get_all_tasks()

        results: list[MutationResult] = []
        fractional_proven = False
        fractional_val = 0.0
        regression_proven = False

        from clickforge.validator import WorktreeValidator

        validator = WorktreeValidator(self.repo_dir)

        # 1. Test each task's defined mutant
        for task in tasks:
            if not task.mutations:
                continue
            for mut in task.mutations:
                wt = validator._create_worktree()
                try:
                    reward, details = validator._execute_grading(
                        wt, task, patch_to_apply=mut.patch_content
                    )
                    killed = reward < 1.0
                    results.append(
                        MutationResult(
                            task_id=task.task_id,
                            mutation_id=mut.mutation_id,
                            description=mut.description,
                            killed=killed,
                            reward=reward,
                            expected_outcome=mut.expected_outcome,
                            details=details,
                        )
                    )
                finally:
                    validator._cleanup_worktree(wt)

        # 2. Test a partial-pass mutant to prove fractional scoring (0 < reward < 1)
        # Using task 2 (click-duration-param-type) which achieves 5/6 = 0.8333
        partial_task = next(t for t in tasks if t.task_id == "click-duration-param-type")
        wt_partial = validator._create_worktree()
        try:
            reward, details = validator._execute_grading(
                wt_partial, partial_task, patch_to_apply=partial_task.mutations[0].patch_content
            )
            if 0.0 < reward < 1.0:
                fractional_proven = True
                fractional_val = reward
                results.append(
                    MutationResult(
                        task_id=partial_task.task_id,
                        mutation_id="mutant_fractional_partial_pass",
                        description="Proves fractional reward formula when 5/6 feature tests pass",
                        killed=True,
                        reward=reward,
                        expected_outcome="partial_feature",
                        details=details,
                    )
                )
        finally:
            validator._cleanup_worktree(wt_partial)

        # 3. Test a regression-breaking mutant to prove reward == 0.0 enforcement
        task_reg = tasks[0]
        wt_reg = validator._create_worktree()
        try:
            # First apply the valid reference patch so feature tests pass
            patch_file = wt_reg / "_ref.patch"
            patch_file.write_text(task_reg.reference_patch, encoding="utf-8", newline="\n")
            res = subprocess.run(
                ["git", "-C", str(wt_reg), "apply", str(patch_file)],
                capture_output=True,
                text=True,
            )
            if res.returncode == 0:
                # Intentionally break click/core.py (Argument.make_metavar) to cause regression failures
                core_file = wt_reg / "src" / "click" / "core.py"
                content = core_file.read_text(encoding="utf-8")
                broken = content.replace(
                    "    def make_metavar(self, ctx: Context) -> str:\n",
                    "    def make_metavar(self, ctx: Context) -> str:\n        raise RuntimeError('Intentional regression failure')\n",
                )
                core_file.write_text(broken, encoding="utf-8", newline="\n")

                reward, details = validator._execute_grading(wt_reg, task_reg, patch_to_apply=None)
                if reward == 0.0 and details.get("regression", {}).get("failed", 0) > 0:
                    regression_proven = True
                    results.append(
                        MutationResult(
                            task_id=task_reg.task_id,
                            mutation_id="mutant_regression_breaker",
                            description="Proves strict reward == 0.0 enforcement when regression tests fail",
                            killed=True,
                            reward=reward,
                            expected_outcome="fail_regression",
                            details=details,
                        )
                    )
        finally:
            validator._cleanup_worktree(wt_reg)

        total = len(results)
        killed = len([r for r in results if r.killed])
        rate = (killed / total * 100.0) if total > 0 else 0.0

        return MutationSuiteReport(
            total_mutations=total,
            mutations_killed=killed,
            kill_rate_pct=rate,
            fractional_score_proven=fractional_proven,
            fractional_reward_sample=fractional_val,
            regression_break_proven=regression_proven,
            results=results,
        )
