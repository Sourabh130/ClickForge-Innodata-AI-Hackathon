"""Harbor v0.25.x Task Packager for pallets/click feature tasks.

Generates the exact 5 components per task:
1. task.toml (Harbor v0.25.x schema)
2. instruction.md (SWE specification without leaking solutions or tests)
3. environment/Dockerfile (python:3.11-slim, git, base_commit, offline verification)
4. solution/solve.sh + reference.patch (Unix LF, executable, git apply)
5. tests/ (grade.py, test.sh, test_feature_<id>.py, fail_to_pass.json, pass_to_pass.json, mutations)
"""

from __future__ import annotations

import json
import stat
from pathlib import Path

from clickforge.config import TASKS_DIR, TaskDefinition

GRADE_PY_TEMPLATE = '''"""Automated grading script for Harbor v0.25.x and Innodata evaluation."""

import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_junit_xml(xml_path: str | Path) -> tuple[int, int, int]:
    """Parse JUnit XML returning (total, passed, failed_or_error)."""
    p = Path(xml_path)
    if not p.exists():
        return 0, 0, 0
    try:
        tree = ET.parse(p)
        root = tree.getroot()
        suite = root if root.tag == "testsuite" else root.find("testsuite")
        if suite is None:
            # Maybe testcase children directly under testsuites
            cases = root.findall(".//testcase")
            total = len(cases)
            failed = len([c for c in cases if c.find("failure") is not None or c.find("error") is not None])
            passed = total - failed
            return total, passed, failed

        total = int(suite.attrib.get("tests", 0))
        failures = int(suite.attrib.get("failures", 0))
        errors = int(suite.attrib.get("errors", 0))
        failed = failures + errors
        passed = max(0, total - failed)
        return total, passed, failed
    except Exception as e:
        print(f"Error parsing {xml_path}: {e}", file=sys.stderr)
        return 0, 0, 0


def main() -> int:
    # Harbor mounts /tests and /workspace (or runs from repo root)
    script_dir = Path(__file__).resolve().parent
    workspace = Path(os.environ.get("WORKSPACE_DIR", "/workspace"))
    if not workspace.exists():
        workspace = Path.cwd()

    # Determine logs directory
    default_logs = Path("/logs/verifier")
    logs_dir = Path(os.environ.get("VERIFIER_LOGS_DIR", str(default_logs)))
    try:
        logs_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        logs_dir = workspace / "logs" / "verifier"
        logs_dir.mkdir(parents=True, exist_ok=True)

    # 1. Copy feature test file into workspace/tests/
    feature_test_file = None
    for f in script_dir.glob("test_feature_*.py"):
        feature_test_file = f
        break

    if feature_test_file and feature_test_file.exists():
        dest_tests = workspace / "tests"
        dest_tests.mkdir(parents=True, exist_ok=True)
        shutil.copy2(feature_test_file, dest_tests / feature_test_file.name)

    # Load node ID lists
    fail_to_pass_file = script_dir / "fail_to_pass.json"
    pass_to_pass_file = script_dir / "pass_to_pass.json"

    fail_to_pass = []
    if fail_to_pass_file.exists():
        fail_to_pass = json.loads(fail_to_pass_file.read_text(encoding="utf-8"))

    pass_to_pass = []
    if pass_to_pass_file.exists():
        pass_to_pass = json.loads(pass_to_pass_file.read_text(encoding="utf-8"))

    tmp_dir = Path("/tmp") if Path("/tmp").exists() else workspace / ".tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    reg_xml = tmp_dir / "regression.xml"
    feat_xml = tmp_dir / "feature.xml"

    # Run pass_to_pass regression tests
    reg_cmd = [sys.executable, "-m", "pytest", *pass_to_pass, f"--junitxml={reg_xml}"]
    subprocess.run(reg_cmd, cwd=str(workspace), capture_output=True, text=True)

    # Run fail_to_pass feature tests
    feat_cmd = [sys.executable, "-m", "pytest", *fail_to_pass, f"--junitxml={feat_xml}"]
    subprocess.run(feat_cmd, cwd=str(workspace), capture_output=True, text=True)

    # Parse outcomes
    reg_total, reg_passed, reg_failed = parse_junit_xml(reg_xml)
    feat_total, feat_passed, feat_failed = parse_junit_xml(feat_xml)

    # Official Innodata Reward Formula:
    # If ANY regression test fails or errors -> reward = 0.0
    # Else if ALL feature tests pass -> reward = 1.0
    # Else -> reward = round(passed_feature_tests / total_feature_tests, 4)
    if reg_failed > 0:
        reward = 0.0
        reason = f"Regression failure: {reg_failed}/{reg_total} regression tests failed."
    elif feat_total > 0 and feat_passed == feat_total:
        reward = 1.0
        reason = f"All feature tests passed: {feat_passed}/{feat_total}."
    elif feat_total > 0:
        reward = round(feat_passed / feat_total, 4)
        reason = f"Partial feature pass: {feat_passed}/{feat_total}."
    else:
        reward = 0.0
        reason = "No feature tests were executed."

    # Write reward outputs
    reward_text_file = logs_dir / "reward.txt"
    reward_json_file = logs_dir / "reward.json"
    details_json_file = logs_dir / "details.json"

    reward_text_file.write_text(f"{reward:.4f}\\n", encoding="utf-8")
    reward_json_file.write_text(json.dumps({"reward": reward}), encoding="utf-8")

    details = {
        "reward": reward,
        "reason": reason,
        "regression": {
            "total": reg_total,
            "passed": reg_passed,
            "failed": reg_failed,
        },
        "feature": {
            "total": feat_total,
            "passed": feat_passed,
            "failed": feat_failed,
        },
    }
    details_json_file.write_text(json.dumps(details, indent=2), encoding="utf-8")

    print(f"Grading finished. Reward: {reward:.4f} ({reason})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

SOLVE_SH_TEMPLATE = """#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PATCH_FILE="${SCRIPT_DIR}/reference.patch"

if [ ! -f "${PATCH_FILE}" ]; then
    PATCH_FILE="/solution/reference.patch"
fi

if [ -d "/workspace" ]; then
    cd /workspace
fi

git apply "${PATCH_FILE}"
"""

TEST_SH_TEMPLATE = """#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "${SCRIPT_DIR}/grade.py"
"""

DOCKERFILE_TEMPLATE = """FROM python:3.11-slim@sha256:8798bf1a196eecba5595914619d8544c21e7845f14e3ca893b8004f29631cb7f

RUN apt-get update && apt-get install -y --no-install-recommends \\
    git \\
    && rm -rf /var/lib/apt/lists/*

RUN git clone https://github.com/pallets/click.git /workspace \\
    && cd /workspace \\
    && git checkout {base_commit} \\
    && git remote remove origin \\
    && git tag -d $(git tag -l) \\
    && pip install --no-cache-dir -e . pytest==9.2.0

WORKDIR /workspace
"""


class TaskPackager:
    """Packages TaskDefinitions into production-grade Harbor v0.25.x directories."""

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = Path(output_root) if output_root else TASKS_DIR

    def package_task(self, task: TaskDefinition) -> Path:
        """Create standard Harbor v0.25.x task folder with exact 5 components."""
        task_dir = self.output_root / task.task_id
        task_dir.mkdir(parents=True, exist_ok=True)

        # 1. task.toml
        task_toml_content = self.generate_task_toml(task)
        self._write_file(task_dir / "task.toml", task_toml_content)

        # 2. instruction.md
        self._write_file(task_dir / "instruction.md", task.instruction)

        # 3. environment/Dockerfile
        env_dir = task_dir / "environment"
        env_dir.mkdir(exist_ok=True)
        dockerfile_content = DOCKERFILE_TEMPLATE.format(base_commit=task.metadata.base_commit)
        self._write_file(env_dir / "Dockerfile", dockerfile_content)

        # 4. solution/solve.sh + reference.patch
        sol_dir = task_dir / "solution"
        sol_dir.mkdir(exist_ok=True)
        solve_sh = sol_dir / "solve.sh"
        self._write_file(solve_sh, SOLVE_SH_TEMPLATE)
        self._make_executable(solve_sh)
        self._write_file(sol_dir / "reference.patch", task.reference_patch)

        # 5. tests/
        tests_dir = task_dir / "tests"
        tests_dir.mkdir(exist_ok=True)
        test_sh = tests_dir / "test.sh"
        self._write_file(test_sh, TEST_SH_TEMPLATE)
        self._make_executable(test_sh)
        self._write_file(tests_dir / "grade.py", GRADE_PY_TEMPLATE)
        self._write_file(tests_dir / task.feature_test_filename, task.feature_test_code)
        self._write_file(tests_dir / "fail_to_pass.json", json.dumps(task.fail_to_pass, indent=2))
        self._write_file(tests_dir / "pass_to_pass.json", json.dumps(task.pass_to_pass, indent=2))

        # Store mutation patches in tests/mutations/
        mutations_dir = tests_dir / "mutations"
        mutations_dir.mkdir(exist_ok=True)
        for mut in task.mutations:
            self._write_file(mutations_dir / f"{mut.mutation_id}.patch", mut.patch_content)

        return task_dir

    def generate_task_toml(self, task: TaskDefinition) -> str:
        """Render Harbor v0.25.x TOML specification."""
        meta = task.metadata
        tags_formatted = json.dumps(meta.tags)
        return f"""version = "1.0"

[metadata]
base_commit = "{meta.base_commit}"
repo_url = "{meta.repo_url}"
repo_name = "{meta.repo_name}"
license = "{meta.license}"
author_name = "{meta.author_name}"
difficulty = "{meta.difficulty}"
category = "{meta.category}"
subsystem = "{meta.subsystem}"
tags = {tags_formatted}

[verifier]
timeout_sec = 300.0
environment_mode = "separate"

[agent]
timeout_sec = 600.0

[environment]
build_timeout_sec = 600.0
cpus = 2
memory_mb = 2048
storage_mb = 4096
"""

    def package_all(self, tasks: list[TaskDefinition]) -> list[Path]:
        """Package all provided tasks."""
        packaged_dirs = []
        for task in tasks:
            task_path = self.package_task(task)
            packaged_dirs.append(task_path)
        return packaged_dirs

    def _write_file(self, path: Path, content: str) -> None:
        """Write content with strict Unix LF line endings."""
        # Convert any CRLF or CR to LF
        normalized = content.replace("\r\n", "\n").replace("\r", "\n")
        path.write_text(normalized, encoding="utf-8", newline="\n")

    def _make_executable(self, path: Path) -> None:
        """Set executable bit on file."""
        current_stat = path.stat().st_mode
        path.chmod(current_stat | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
