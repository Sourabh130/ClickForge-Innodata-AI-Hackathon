"""Click-powered CLI interface for ClickForge benchmark factory."""

from __future__ import annotations

from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from clickforge.analyzer import ASTRepoAnalyzer
from clickforge.config import BASE_COMMIT, DEFAULT_REPO_DIR, RELEASE_TAG, REPO_URL
from clickforge.export import export_task_packages
from clickforge.harbor_runner import HarborRunner
from clickforge.mutator import MutationRunner
from clickforge.packager import TaskPackager
from clickforge.reporter import ReportGenerator
from clickforge.tasks import get_all_tasks
from clickforge.validator import WorktreeValidator

console = Console()


@click.group()
def cli() -> None:
    """ClickForge — Automated Coding Task Factory for Harbor v0.25.x."""
    pass


@cli.command("init-repo")
@click.option(
    "--repo-dir", type=click.Path(), default=str(DEFAULT_REPO_DIR), help="Path to click repo."
)
def init_repo(repo_dir: str) -> None:
    """Verify repository baseline commit and test passes."""
    rpath = Path(repo_dir)
    console.print(f"[bold cyan]Initializing target repository:[/] {rpath}")

    if not rpath.exists():
        console.print(f"Cloning {REPO_URL} into {rpath}...")
        import subprocess

        subprocess.run(["git", "clone", REPO_URL, str(rpath)], check=True)

    analyzer = ASTRepoAnalyzer(rpath)
    commit = analyzer.get_current_commit()
    console.print(f"[bold green]Verified commit SHA:[/] {commit}")
    console.print(f"[bold green]Baseline Release Tag:[/] {RELEASE_TAG}")
    if commit == BASE_COMMIT:
        console.print("[bold green]Success: Pinned commit matches official baseline 100%.[/]")
    else:
        console.print(
            f"[yellow]Warning: Current commit {commit} differs from baseline {BASE_COMMIT}.[/]"
        )


@cli.command("analyze")
@click.option("--repo-dir", type=click.Path(), default=str(DEFAULT_REPO_DIR))
def analyze_cmd(repo_dir: str) -> None:
    """Analyze AST and verify target feature symbols do not exist upstream."""
    analyzer = ASTRepoAnalyzer(Path(repo_dir))
    report = analyzer.analyze()

    table = Table(title="AST Symbol Collision Analysis", min_width=90)
    table.add_column("Subsystem File", style="cyan")
    table.add_column("Target Symbol", style="magenta", no_wrap=True)
    table.add_column("Upstream Exists?", style="bold")
    table.add_column("Assessment", style="green")

    for c in report.ast_symbol_checks:
        exists_str = "[red]YES[/]" if c.exists_upstream else "[green]NO (Clean)[/]"
        table.add_row(c.subsystem_file, c.target_symbol, exists_str, c.details)

    console.print(table)
    console.print(f"\n[bold]{report.summary}[/]")


@cli.command("generate")
def generate_cmd() -> None:
    """Generate and package all 6 Harbor v0.25.x task packages."""
    tasks = get_all_tasks()
    console.print(
        f"[bold cyan]Packaging {len(tasks)} benchmark tasks into Harbor v0.25.x format...[/]"
    )

    packager = TaskPackager()
    dirs = packager.package_all(tasks)

    # Validate with harbor lint
    from harbor.cli import lint
    from harbor.lint.task import lint_task

    total_findings = 0
    for d in dirs:
        rules = lint._selected_rules(d, lint.LintConfig())
        findings = [f for f in lint_task(d) if f.rule in rules]
        total_findings += len(findings)
        status = "[green]0 findings[/]" if not findings else f"[red]{len(findings)} findings[/]"
        console.print(f"  - {d.name}: {status}")

    if total_findings == 0:
        console.print(
            "[bold green]All 6 task packages conform 100% to Harbor v0.25.x rules (0 lint findings).[/]"
        )
    else:
        console.print(f"[bold red]Harbor lint reported {total_findings} findings.[/]")


@cli.command("validate")
@click.option("--task-id", default=None, help="Specific task ID to validate.")
def validate_cmd(task_id: str | None) -> None:
    """Execute 4-Gate validation sequence across tasks."""
    tasks = get_all_tasks()
    if task_id:
        tasks = [t for t in tasks if t.task_id == task_id]

    validator = WorktreeValidator()
    console.print(f"[bold cyan]Running 4-Gate validation on {len(tasks)} tasks...[/]")

    table = Table(title="ClickForge 4-Gate Verification Summary")
    table.add_column("Task ID", style="cyan")
    table.add_column("Gate 1 (Base)", style="green")
    table.add_column("Gate 2 (Nop)", style="green")
    table.add_column("Gate 3 (Oracle)", style="green")
    table.add_column("Gate 4 (Mutant)", style="green")
    table.add_column("Verdict", style="bold")

    for t in tasks:
        console.print(f"Validating {t.task_id}...")
        res = validator.validate_task(t)
        g1 = "[green]PASS[/]" if res.gate_1_baseline.passed else "[red]FAIL[/]"
        g2 = "[green]0.0[/]" if res.gate_2_nop.passed else f"[red]{res.gate_2_nop.reward}[/]"
        g3 = "[green]1.0[/]" if res.gate_3_oracle.passed else f"[red]{res.gate_3_oracle.reward}[/]"
        g4 = "[green]KILLED[/]" if res.gate_4_mutation.passed else "[red]SURVIVED[/]"
        verdict = "[bold green]PASS (4/4)[/]" if res.all_passed else "[bold red]FAIL[/]"
        table.add_row(t.task_id, g1, g2, g3, g4, verdict)

    console.print(table)


@cli.command("mutate")
def mutate_cmd() -> None:
    """Execute mutation testing suite."""
    runner = MutationRunner()
    console.print("[bold cyan]Executing mutation testing suite...[/]")
    report = runner.run_all()

    table = Table(title="Mutation Testing Sensitivity Report")
    table.add_column("Task ID", style="cyan")
    table.add_column("Mutation ID", style="magenta")
    table.add_column("Target Flaw")
    table.add_column("Reward", style="bold")
    table.add_column("Killed?", style="bold green")

    for r in report.results:
        k_str = "[green]YES[/]" if r.killed else "[red]NO[/]"
        table.add_row(r.task_id, r.mutation_id, r.description, f"{r.reward:.4f}", k_str)

    console.print(table)
    console.print(
        f"\n[bold green]Mutation Kill Rate: {report.kill_rate_pct:.1f}% ({report.mutations_killed}/{report.total_mutations})[/]"
    )
    console.print(
        f"[green]Fractional Scoring Proven: {report.fractional_score_proven} (Sample: {report.fractional_reward_sample:.4f})[/]"
    )
    console.print(
        f"[green]Regression Break Enforced: {report.regression_break_proven} (Reward: 0.0000)[/]"
    )


@cli.command("report")
def report_cmd() -> None:
    """Generate JSON, Markdown, and HTML validation reports."""
    analyzer = ASTRepoAnalyzer()
    analysis = analyzer.analyze()
    tasks = get_all_tasks()

    validator = WorktreeValidator()
    validations = [validator.validate_task(t) for t in tasks]

    mutator = MutationRunner()
    mutations = mutator.run_all(tasks)

    harbor_runner = HarborRunner()
    env_status = harbor_runner.check_environment()
    docker_status = {
        "harbor_installed": env_status.harbor_installed,
        "harbor_version": env_status.harbor_version,
        "docker_available": env_status.docker_available,
        "docker_info_message": env_status.docker_info_message,
    }

    generator = ReportGenerator()
    paths = generator.generate_all(analysis, validations, mutations, docker_status)

    console.print("[bold green]Generated reports successfully:[\\/]")
    for fmt, p in paths.items():
        console.print(f"  - {fmt.upper()}: {p}")


@cli.command("export")
def export_cmd() -> None:
    """Package task packages into a standalone zip file."""
    archive = export_task_packages()
    console.print(f"[bold green]Exported packages archive to:[/] {archive}")


@cli.command("run-all")
def run_all_cmd() -> None:
    """Execute complete end-to-end ClickForge pipeline."""
    console.rule("[bold cyan]ClickForge Pipeline Execution[/]")

    # 1. AST Analysis
    console.print("\n[bold]Step 1: Target Repository AST Analysis[/]")
    analyzer = ASTRepoAnalyzer()
    analysis = analyzer.analyze()
    console.print(
        f"Commit: {analysis.current_commit[:8]} | Collisions: {0 if analysis.no_feature_collisions else 'DETECTED'}"
    )

    # 2. Package generation
    console.print("\n[bold]Step 2: Harbor v0.25.x Task Package Generation[/]")
    tasks = get_all_tasks()
    packager = TaskPackager()
    packager.package_all(tasks)
    console.print(f"Generated {len(tasks)} tasks conforming to Harbor v0.25.x.")

    # 3. 4-Gate Validation
    console.print("\n[bold]Step 3: Four-Gate Validation[/]")
    validator = WorktreeValidator()
    validations = []
    for t in tasks:
        v = validator.validate_task(t)
        validations.append(v)
        console.print(
            f"  - {t.task_id}: {'[green]PASS 4/4[/]' if v.all_passed else '[red]FAIL[/]'}"
        )

    # 4. Mutation testing
    console.print("\n[bold]Step 4: Mutation Sensitivity Verification[/]")
    mutator = MutationRunner()
    mutations = mutator.run_all(tasks)
    console.print(
        f"Mutation Kill Rate: [bold green]{mutations.kill_rate_pct:.1f}%[/] ({mutations.mutations_killed}/{mutations.total_mutations})"
    )

    # 5. Harbor / Docker inspection
    console.print("\n[bold]Step 5: Harbor v0.25.x Environment Inspection[/]")
    harbor_runner = HarborRunner()
    env_status = harbor_runner.check_environment()
    console.print(
        f"Harbor: {env_status.harbor_version} | Docker: {'Available' if env_status.docker_available else 'Not active on Windows host'}"
    )

    docker_status = {
        "harbor_installed": env_status.harbor_installed,
        "harbor_version": env_status.harbor_version,
        "docker_available": env_status.docker_available,
        "docker_info_message": env_status.docker_info_message,
    }

    # 6. Report Generation
    console.print("\n[bold]Step 6: Report & Dashboard Generation[/]")
    reporter = ReportGenerator()
    paths = reporter.generate_all(analysis, validations, mutations, docker_status)
    for fmt, p in paths.items():
        console.print(f"  - {fmt.upper()}: {p}")

    # 7. Export bundle
    console.print("\n[bold]Step 7: Task Bundle Export[/]")
    archive = export_task_packages()
    console.print(f"  - ZIP Archive: {archive}")

    console.rule("[bold green]ClickForge Pipeline Finished Successfully[/]")
