"""Loader and repository for the 6 pallets/click feature benchmark tasks.

Loads task definitions, metadata, instructions, verified reference patches,
comprehensive feature tests, SWE-bench node IDs, and mutation definitions.
"""

from __future__ import annotations

import json
from pathlib import Path

from clickforge.config import (
    BASE_COMMIT,
    DEFAULT_AUTHOR,
    LICENSE_NAME,
    REPO_NAME,
    REPO_URL,
    MutationDefinition,
    TaskDefinition,
    TaskMetadata,
)

TASK_SPECS_DIR = Path(__file__).resolve().parent / "task_specs"


def load_task_definition(task_dir: Path) -> TaskDefinition:
    """Load a TaskDefinition from a task_spec directory."""
    spec_path = task_dir / "spec.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))

    task_id = spec["task_id"]
    difficulty = spec["difficulty"]
    category = spec.get("category", "feature")
    subsystem = spec["subsystem"]
    tags = spec.get("tags", [])

    instruction = (task_dir / "instruction.md").read_text(encoding="utf-8")
    patch = (task_dir / "reference.patch").read_text(encoding="utf-8")
    test_filename = spec["feature_test_filename"]
    test_code = (task_dir / test_filename).read_text(encoding="utf-8")
    fail_to_pass = spec["fail_to_pass"]
    pass_to_pass = spec["pass_to_pass"]

    mutations: list[MutationDefinition] = []
    mut_dir = task_dir / "mutations"
    if mut_dir.exists():
        for mut_file in sorted(mut_dir.glob("*.patch")):
            mut_id = mut_file.stem
            mut_content = mut_file.read_text(encoding="utf-8")
            mutations.append(
                MutationDefinition(
                    mutation_id=mut_id,
                    description=f"Mutation {mut_id} verifying test failure detection",
                    patch_content=mut_content,
                    expected_outcome="fail_feature",
                )
            )

    metadata = TaskMetadata(
        base_commit=BASE_COMMIT,
        repo_url=REPO_URL,
        repo_name=REPO_NAME,
        license=LICENSE_NAME,
        author_name=DEFAULT_AUTHOR,
        difficulty=difficulty,
        category=category,
        subsystem=subsystem,
        tags=tags,
    )

    return TaskDefinition(
        task_id=task_id,
        metadata=metadata,
        instruction=instruction,
        reference_patch=patch,
        feature_test_filename=test_filename,
        feature_test_code=test_code,
        fail_to_pass=fail_to_pass,
        pass_to_pass=pass_to_pass,
        mutations=mutations,
    )


def get_all_tasks() -> list[TaskDefinition]:
    """Return all 6 verified feature tasks in sorted order."""
    task_order = [
        "click-option-mutually-exclusive",
        "click-duration-param-type",
        "click-group-command-aliases",
        "click-envvar-prefix-precedence",
        "click-option-groups-help",
        "click-group-lifecycle-hooks",
    ]
    tasks = []
    for tid in task_order:
        tdir = TASK_SPECS_DIR / tid
        if tdir.exists():
            tasks.append(load_task_definition(tdir))
    return tasks
