"""Tests for ClickForge task loading and definitions."""

from clickforge.tasks import get_all_tasks


def test_get_all_tasks_count():
    tasks = get_all_tasks()
    assert len(tasks) == 6


def test_task_metadata_attributes():
    tasks = get_all_tasks()
    difficulties = {t.metadata.difficulty for t in tasks}
    assert "easy" in difficulties
    assert "medium" in difficulties
    assert "hard" in difficulties

    for t in tasks:
        assert len(t.metadata.base_commit) == 40
        assert t.metadata.repo_url == "https://github.com/pallets/click"
        assert t.metadata.license == "BSD-3-Clause"
        assert len(t.fail_to_pass) >= 5
        assert len(t.pass_to_pass) >= 4
        assert len(t.instruction) > 100
        assert len(t.reference_patch) > 50
        assert len(t.mutations) >= 1
