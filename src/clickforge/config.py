"""ClickForge configuration, constants, and data models."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

# Base paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"
TASKS_DIR = PROJECT_ROOT / "generated_tasks"
REPORTS_DIR = PROJECT_ROOT / "reports"
DOCS_DIR = PROJECT_ROOT / "docs"
DEFAULT_REPO_DIR = PROJECT_ROOT / "repo" / "click"

# Repository & commit constants
REPO_URL = "https://github.com/pallets/click"
REPO_NAME = "pallets/click"
BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
RELEASE_TAG = "8.5.1"
LICENSE_NAME = "BSD-3-Clause"
DEFAULT_AUTHOR = "ClickForge Automated Benchmark Factory"


class TaskMetadata(BaseModel):
    """Metadata section in task.toml adhering to Harbor v0.25.x."""

    base_commit: str = Field(default=BASE_COMMIT, min_length=40, max_length=40)
    repo_url: str = Field(default=REPO_URL)
    repo_name: str = Field(default=REPO_NAME)
    license: str = Field(default=LICENSE_NAME)
    author_name: str = Field(default=DEFAULT_AUTHOR)
    difficulty: Literal["easy", "medium", "hard"]
    category: str = Field(default="feature")
    subsystem: str
    tags: list[str] = Field(default_factory=list)


class VerifierConfig(BaseModel):
    """Verifier configuration in task.toml."""

    timeout_sec: float = 300.0
    environment_mode: str = "separate"


class AgentConfig(BaseModel):
    """Agent configuration in task.toml."""

    timeout_sec: float = 600.0


class EnvironmentConfig(BaseModel):
    """Environment compute and build configuration in task.toml."""

    build_timeout_sec: float = 600.0
    cpus: int = 2
    memory_mb: int = 2048
    storage_mb: int = 4096


class TaskTOMLConfig(BaseModel):
    """Complete Harbor v0.25.x task.toml schema."""

    version: str = "1.0"
    metadata: TaskMetadata
    verifier: VerifierConfig = Field(default_factory=VerifierConfig)
    agent: AgentConfig = Field(default_factory=AgentConfig)
    environment: EnvironmentConfig = Field(default_factory=EnvironmentConfig)


@dataclass
class MutationDefinition:
    """A mutation test case proving test sensitivity."""

    mutation_id: str
    description: str
    patch_content: str
    expected_outcome: Literal["fail_feature", "partial_feature", "fail_regression"]
    expected_reward_min: float = 0.0
    expected_reward_max: float = 0.0


@dataclass
class TaskDefinition:
    """Specification and artifact bundle for a single benchmark task."""

    task_id: str
    metadata: TaskMetadata
    instruction: str
    reference_patch: str
    feature_test_filename: str
    feature_test_code: str
    fail_to_pass: list[str]
    pass_to_pass: list[str]
    mutations: list[MutationDefinition] = field(default_factory=list)


def load_baseline_config() -> dict[str, Any]:
    """Load baseline repository metadata from config/baseline.json."""
    baseline_file = CONFIG_DIR / "baseline.json"
    if baseline_file.exists():
        with open(baseline_file, encoding="utf-8") as f:
            return json.load(f)
    return {
        "repo_url": REPO_URL,
        "repo_name": REPO_NAME,
        "base_commit": BASE_COMMIT,
        "release_tag": RELEASE_TAG,
        "license": LICENSE_NAME,
    }
