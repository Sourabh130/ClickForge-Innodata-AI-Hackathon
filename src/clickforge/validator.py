"""Four-Gate Validation Engine for ClickForge benchmark tasks.

Gates:
- Gate 1: Baseline Pass-to-Pass (regression tests pass on base commit)
- Gate 2: Nop Check (unpatched code fails feature tests -> reward == 0.0)
- Gate 3: Oracle Check (reference patch passes all feature + regression tests -> reward == 1.0)
- Gate 4: Mutation Check (deliberately broken code is killed by feature tests)
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from clickforge.config import DEFAULT_REPO_DIR, TaskDefinition


@dataclass
class GateResult:
    """Outcome of a single validation gate."""

    gate_name: str
    passed: bool
    reward: float
    expected_reward: float | None
    execution_time_sec: float
    output_details: dict[str, Any] = field(default_factory=dict)
    error_message: str | None = None


@dataclass
class TaskValidationReport:
    """Complete 4-gate verification report for a task."""

    task_id: str
    all_passed: bool
    gate_1_baseline: GateResult
    gate_2_nop: GateResult
    gate_3_oracle: GateResult
    gate_4_mutation: GateResult
    total_duration_sec: float
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "all_passed": self.all_passed,
            "total_duration_sec": round(self.total_duration_sec, 2),
            "gates": {
                "gate_1_baseline": {
                    "passed": self.gate_1_baseline.passed,
                    "reward": self.gate_1_baseline.reward,
                    "duration_sec": round(self.gate_1_baseline.execution_time_sec, 2),
                },
                "gate_2_nop": {
                    "passed": self.gate_2_nop.passed,
                    "reward": self.gate_2_nop.reward,
                    "expected_reward": self.gate_2_nop.expected_reward,
                    "duration_sec": round(self.gate_2_nop.execution_time_sec, 2),
                },
                "gate_3_oracle": {
                    "passed": self.gate_3_oracle.passed,
                    "reward": self.gate_3_oracle.reward,
                    "expected_reward": self.gate_3_oracle.expected_reward,
                    "duration_sec": round(self.gate_3_oracle.execution_time_sec, 2),
                },
                "gate_4_mutation": {
                    "passed": self.gate_4_mutation.passed,
                    "reward": self.gate_4_mutation.reward,
                    "duration_sec": round(self.gate_4_mutation.execution_time_sec, 2),
                },
            },
            "details": self.details,
        }


class WorktreeValidator:
    """Runs isolated 4-gate verification using Git worktrees."""

    def __init__(self, repo_dir: Path | None = None) -> None:
        self.repo_dir = Path(repo_dir) if repo_dir else DEFAULT_REPO_DIR

    def validate_task(self, task: TaskDefinition) -> TaskValidationReport:
        """Execute full 4-gate validation sequence for a task."""
        import time

        start_time = time.time()

        # Gate 1: Baseline pass-to-pass check
        g1_start = time.time()
        g1 = self._run_gate_1_baseline(task)
        g1.execution_time_sec = time.time() - g1_start

        # Gate 2: Nop check (unpatched repo should produce reward == 0.0)
        g2_start = time.time()
        g2 = self._run_gate_2_nop(task)
        g2.execution_time_sec = time.time() - g2_start

        # Gate 3: Oracle check (reference patch should produce reward == 1.0)
        g3_start = time.time()
        g3 = self._run_gate_3_oracle(task)
        g3.execution_time_sec = time.time() - g3_start

        # Gate 4: Mutation check (mutants must be killed, reward != 1.0)
        g4_start = time.time()
        g4 = self._run_gate_4_mutation(task)
        g4.execution_time_sec = time.time() - g4_start

        all_passed = g1.passed and g2.passed and g3.passed and g4.passed
        total_duration = time.time() - start_time

        return TaskValidationReport(
            task_id=task.task_id,
            all_passed=all_passed,
            gate_1_baseline=g1,
            gate_2_nop=g2,
            gate_3_oracle=g3,
            gate_4_mutation=g4,
            total_duration_sec=total_duration,
            details={
                "g1_baseline_passed": g1.passed,
                "g2_nop_reward": g2.reward,
                "g3_oracle_reward": g3.reward,
                "g4_mutation_killed": g4.passed,
            },
        )

    def _create_worktree(self) -> Path:
        """Create an isolated git worktree for a test run."""
        temp_dir = Path(tempfile.gettempdir()) / f"cf_wt_{uuid.uuid4().hex[:8]}"
        subprocess.run(
            ["git", "-C", str(self.repo_dir), "worktree", "add", "--detach", str(temp_dir), "HEAD"],
            capture_output=True,
            check=True,
            text=True,
        )
        return temp_dir

    def _cleanup_worktree(self, worktree_dir: Path) -> None:
        """Safely prune and remove a temporary git worktree."""
        try:
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(self.repo_dir),
                    "worktree",
                    "remove",
                    "--force",
                    str(worktree_dir),
                ],
                capture_output=True,
                text=True,
            )
        except Exception:
            pass
        if worktree_dir.exists():
            shutil.rmtree(worktree_dir, ignore_errors=True)

    def _execute_grading(
        self,
        worktree_dir: Path,
        task: TaskDefinition,
        patch_to_apply: str | None = None,
    ) -> tuple[float, dict[str, Any]]:
        """Run grading script in worktree environment and return (reward, details)."""
        # Apply patch if provided
        if patch_to_apply:
            patch_file = worktree_dir / "_run.patch"
            patch_file.write_text(patch_to_apply, encoding="utf-8", newline="\n")
            res = subprocess.run(
                ["git", "-C", str(worktree_dir), "apply", str(patch_file)],
                capture_output=True,
                text=True,
            )
            if res.returncode != 0:
                return 0.0, {"error": f"Failed to apply patch: {res.stderr}"}

        # Copy feature test into worktree/tests/
        feature_test_path = worktree_dir / "tests" / task.feature_test_filename
        feature_test_path.write_text(task.feature_test_code, encoding="utf-8", newline="\n")

        # Setup logs directory
        logs_dir = worktree_dir / "logs" / "verifier"
        logs_dir.mkdir(parents=True, exist_ok=True)

        tmp_dir = worktree_dir / ".tmp"
        tmp_dir.mkdir(parents=True, exist_ok=True)
        reg_xml = tmp_dir / "reg.xml"
        feat_xml = tmp_dir / "feat.xml"

        env = os.environ.copy()
        env["PYTHONPATH"] = str(worktree_dir / "src")

        # 1. Run regression tests
        reg_cmd = [sys.executable, "-m", "pytest", *task.pass_to_pass, f"--junitxml={reg_xml}"]
        subprocess.run(reg_cmd, cwd=str(worktree_dir), env=env, capture_output=True, text=True)

        # 2. Run feature tests
        feat_cmd = [sys.executable, "-m", "pytest", *task.fail_to_pass, f"--junitxml={feat_xml}"]
        subprocess.run(feat_cmd, cwd=str(worktree_dir), env=env, capture_output=True, text=True)

        # Parse XMLs directly
        import xml.etree.ElementTree as ET

        def parse_xml(p: Path) -> tuple[int, int, int]:
            if not p.exists():
                return 0, 0, 0
            try:
                tree = ET.parse(p)
                root = tree.getroot()
                cases = root.findall(".//testcase")
                total = len(cases)
                failed = len(
                    [
                        c
                        for c in cases
                        if c.find("failure") is not None or c.find("error") is not None
                    ]
                )
                return total, total - failed, failed
            except Exception:
                return 0, 0, 0

        reg_total, reg_passed, reg_failed = parse_xml(reg_xml)
        feat_total, feat_passed, feat_failed = parse_xml(feat_xml)

        if reg_failed > 0:
            reward = 0.0
            reason = f"Regression failure: {reg_failed}/{reg_total} tests failed."
        elif feat_total > 0 and feat_passed == feat_total:
            reward = 1.0
            reason = f"All feature tests passed: {feat_passed}/{feat_total}."
        elif feat_total > 0:
            reward = round(feat_passed / feat_total, 4)
            reason = f"Partial pass: {feat_passed}/{feat_total}."
        else:
            reward = 0.0
            reason = "No tests executed."

        details = {
            "reward": reward,
            "reason": reason,
            "regression": {"total": reg_total, "passed": reg_passed, "failed": reg_failed},
            "feature": {"total": feat_total, "passed": feat_passed, "failed": feat_failed},
        }

        # Write verifier files
        (logs_dir / "reward.txt").write_text(f"{reward:.4f}\n", encoding="utf-8")
        (logs_dir / "reward.json").write_text(json.dumps({"reward": reward}), encoding="utf-8")
        (logs_dir / "details.json").write_text(json.dumps(details, indent=2), encoding="utf-8")

        return reward, details

    def _run_gate_1_baseline(self, task: TaskDefinition) -> GateResult:
        """Gate 1: Ensure all pass_to_pass regression tests pass on clean repo."""
        wt = self._create_worktree()
        try:
            env = os.environ.copy()
            env["PYTHONPATH"] = str(wt / "src")
            tmp_xml = wt / ".tmp_reg.xml"
            cmd = [sys.executable, "-m", "pytest", *task.pass_to_pass, f"--junitxml={tmp_xml}"]
            res = subprocess.run(cmd, cwd=str(wt), env=env, capture_output=True, text=True)

            passed = res.returncode == 0
            return GateResult(
                gate_name="Gate 1: Baseline Pass-to-Pass",
                passed=passed,
                reward=1.0 if passed else 0.0,
                expected_reward=1.0,
                execution_time_sec=0.0,
                output_details={"returncode": res.returncode},
            )
        finally:
            self._cleanup_worktree(wt)

    def _run_gate_2_nop(self, task: TaskDefinition) -> GateResult:
        """Gate 2: Ensure unpatched repository produces reward == 0.0."""
        wt = self._create_worktree()
        try:
            reward, details = self._execute_grading(wt, task, patch_to_apply=None)
            passed = reward == 0.0
            return GateResult(
                gate_name="Gate 2: Nop Verifier (Fail-to-Pass)",
                passed=passed,
                reward=reward,
                expected_reward=0.0,
                execution_time_sec=0.0,
                output_details=details,
            )
        finally:
            self._cleanup_worktree(wt)

    def _run_gate_3_oracle(self, task: TaskDefinition) -> GateResult:
        """Gate 3: Ensure reference patch produces reward == 1.0."""
        wt = self._create_worktree()
        try:
            reward, details = self._execute_grading(wt, task, patch_to_apply=task.reference_patch)
            passed = reward == 1.0
            return GateResult(
                gate_name="Gate 3: Oracle Verifier (Pass-to-Pass)",
                passed=passed,
                reward=reward,
                expected_reward=1.0,
                execution_time_sec=0.0,
                output_details=details,
            )
        finally:
            self._cleanup_worktree(wt)

    def _run_gate_4_mutation(self, task: TaskDefinition) -> GateResult:
        """Gate 4: Ensure mutants are killed by tests (reward != 1.0)."""
        if not task.mutations:
            return GateResult(
                gate_name="Gate 4: Mutation Kill",
                passed=True,
                reward=0.0,
                expected_reward=0.0,
                execution_time_sec=0.0,
                output_details={"skipped": "No mutations defined"},
            )

        wt = self._create_worktree()
        try:
            mut = task.mutations[0]
            reward, details = self._execute_grading(wt, task, patch_to_apply=mut.patch_content)
            # A mutant is successfully killed if reward < 1.0!
            killed = reward < 1.0
            return GateResult(
                gate_name="Gate 4: Mutation Kill",
                passed=killed,
                reward=reward,
                expected_reward=0.0,
                execution_time_sec=0.0,
                output_details={
                    "mutation_id": mut.mutation_id,
                    "killed": killed,
                    "grading": details,
                },
            )
        finally:
            self._cleanup_worktree(wt)
