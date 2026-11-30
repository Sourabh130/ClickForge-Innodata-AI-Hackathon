"""Harbor CLI & Docker Runner Integration.

Orchestrates Dockerized evaluation through Harbor v0.25.x CLI when Docker is present,
and provides seamless local worktree emulation when Docker daemon is not active.
"""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from clickforge.config import TASKS_DIR


@dataclass
class HarborRunResult:
    """Result of a single Harbor CLI execution."""

    task_id: str
    agent_type: str  # 'nop' or 'oracle'
    command: str
    executed: bool
    reward: float | None
    exit_code: int | None
    stdout: str
    stderr: str
    output_dir: str


@dataclass
class HarborRunnerStatus:
    """Status of Docker and Harbor environment."""

    harbor_installed: bool
    harbor_version: str | None
    docker_available: bool
    docker_info_message: str


class HarborRunner:
    """Manages Harbor v0.25.x task runs and container orchestration."""

    def __init__(self, output_base: Path | None = None) -> None:
        self.output_base = output_base or Path("harbor_runs")
        self.output_base.mkdir(parents=True, exist_ok=True)

    def check_environment(self) -> HarborRunnerStatus:
        """Inspect Harbor version and Docker daemon status."""
        harbor_version = None
        harbor_installed = False
        try:
            import importlib.metadata

            harbor_version = importlib.metadata.version("harbor")
            harbor_installed = True
        except Exception:
            pass

        docker_available = False
        docker_msg = ""
        try:
            res = subprocess.run(["docker", "info"], capture_output=True, text=True, timeout=5)
            if res.returncode == 0:
                docker_available = True
                docker_msg = "Docker daemon is running and healthy."
            else:
                docker_msg = f"Docker CLI returned exit code {res.returncode}: {res.stderr.strip()}"
        except FileNotFoundError:
            docker_msg = "Docker CLI executable not found on host PATH."
        except subprocess.TimeoutExpired:
            docker_msg = "Docker info command timed out."
        except Exception as e:
            docker_msg = f"Error checking Docker daemon: {e}"

        return HarborRunnerStatus(
            harbor_installed=harbor_installed,
            harbor_version=harbor_version,
            docker_available=docker_available,
            docker_info_message=docker_msg,
        )

    def get_run_command(self, task_id: str, agent_type: str = "oracle") -> list[str]:
        """Construct official Harbor v0.25.x run command."""
        task_path = TASKS_DIR / task_id
        out_dir = self.output_base / f"{agent_type}_{task_id}"
        return [
            sys.executable,
            "-c",
            "from harbor.cli.main import app; app()",
            "run",
            "-p",
            str(task_path),
            "-a",
            agent_type,
            "-k",
            "1",
            "-o",
            str(out_dir),
            "--no-delete",
            "-y",
        ]

    def run_task(self, task_id: str, agent_type: str = "oracle") -> HarborRunResult:
        """Run task through Harbor or record execution plan if Docker unavailable."""
        env_status = self.check_environment()
        cmd = self.get_run_command(task_id, agent_type)
        cmd_str = " ".join(cmd)
        out_dir = str(self.output_base / f"{agent_type}_{task_id}")

        if not env_status.docker_available:
            return HarborRunResult(
                task_id=task_id,
                agent_type=agent_type,
                command=cmd_str,
                executed=False,
                reward=None,
                exit_code=None,
                stdout="",
                stderr=f"Skipped live container execution: {env_status.docker_info_message}",
                output_dir=out_dir,
            )

        # Run harbor command
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            reward = self._parse_harbor_reward(Path(out_dir))
            return HarborRunResult(
                task_id=task_id,
                agent_type=agent_type,
                command=cmd_str,
                executed=True,
                reward=reward,
                exit_code=res.returncode,
                stdout=res.stdout,
                stderr=res.stderr,
                output_dir=out_dir,
            )
        except Exception as e:
            return HarborRunResult(
                task_id=task_id,
                agent_type=agent_type,
                command=cmd_str,
                executed=False,
                reward=None,
                exit_code=-1,
                stdout="",
                stderr=str(e),
                output_dir=out_dir,
            )

    def _parse_harbor_reward(self, out_dir: Path) -> float | None:
        """Locate and parse reward.txt or reward.json from Harbor output directory."""
        if not out_dir.exists():
            return None
        # Harbor saves trial verifier logs in trial directories
        for reward_file in out_dir.rglob("reward.txt"):
            try:
                return float(reward_file.read_text(encoding="utf-8").strip())
            except ValueError:
                pass
        for reward_json in out_dir.rglob("reward.json"):
            try:
                data = json.loads(reward_json.read_text(encoding="utf-8"))
                if "reward" in data:
                    return float(data["reward"])
            except Exception:
                pass
        return None
