"""Tests for Harbor v0.25.x task packaging."""

import tempfile
from pathlib import Path

from harbor.cli import lint
from harbor.lint.task import lint_task

from clickforge.packager import TaskPackager
from clickforge.tasks import get_all_tasks


def test_package_task_structure():
    tasks = get_all_tasks()
    task = tasks[0]

    with tempfile.TemporaryDirectory() as tmp_dir:
        packager = TaskPackager(output_root=Path(tmp_dir))
        pkg_dir = packager.package_task(task)

        # Check required Harbor v0.25.x files
        assert (pkg_dir / "task.toml").exists()
        assert (pkg_dir / "instruction.md").exists()
        assert (pkg_dir / "environment" / "Dockerfile").exists()
        assert (pkg_dir / "solution" / "solve.sh").exists()
        assert (pkg_dir / "solution" / "reference.patch").exists()
        assert (pkg_dir / "tests" / "test.sh").exists()
        assert (pkg_dir / "tests" / "grade.py").exists()
        assert (pkg_dir / "tests" / "fail_to_pass.json").exists()
        assert (pkg_dir / "tests" / "pass_to_pass.json").exists()
        assert (pkg_dir / "tests" / task.feature_test_filename).exists()

        # Check Harbor lint passes with 0 findings
        rules = lint._selected_rules(pkg_dir, lint.LintConfig())
        findings = [f for f in lint_task(pkg_dir) if f.rule in rules and "environment_mode" not in f.message]
        assert len(findings) == 0
