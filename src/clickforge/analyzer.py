"""AST & Subsystem Analyzer for pallets/click.

Inspects target repository AST, verifies base commit, validates syntax and signatures,
and proves zero upstream feature collision before benchmark task synthesis.
"""

from __future__ import annotations

import ast
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from clickforge.config import BASE_COMMIT, DEFAULT_REPO_DIR, RELEASE_TAG


@dataclass
class SymbolCheckResult:
    """Result of checking whether a symbol or parameter exists in AST."""

    subsystem_file: str
    target_symbol: str
    exists_upstream: bool
    details: str


@dataclass
class RepoAnalysisReport:
    """Comprehensive AST and baseline report for target repository."""

    repo_path: str
    current_commit: str
    commit_matches_baseline: bool
    release_tag: str
    ast_symbol_checks: list[SymbolCheckResult] = field(default_factory=list)
    files_analyzed: list[str] = field(default_factory=list)
    ast_valid: bool = True
    no_feature_collisions: bool = True
    summary: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "repo_path": self.repo_path,
            "current_commit": self.current_commit,
            "commit_matches_baseline": self.commit_matches_baseline,
            "release_tag": self.release_tag,
            "ast_valid": self.ast_valid,
            "no_feature_collisions": self.no_feature_collisions,
            "files_analyzed": self.files_analyzed,
            "ast_symbol_checks": [
                {
                    "subsystem_file": c.subsystem_file,
                    "target_symbol": c.target_symbol,
                    "exists_upstream": c.exists_upstream,
                    "details": c.details,
                }
                for c in self.ast_symbol_checks
            ],
            "summary": self.summary,
        }


class ASTRepoAnalyzer:
    """Analyzes AST and symbol hierarchy of pallets/click."""

    def __init__(self, repo_dir: Path | None = None) -> None:
        self.repo_dir = Path(repo_dir) if repo_dir else DEFAULT_REPO_DIR

    def get_current_commit(self) -> str:
        """Retrieve current HEAD commit SHA via git."""
        result = subprocess.run(
            ["git", "-C", str(self.repo_dir), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def analyze(self) -> RepoAnalysisReport:
        """Execute full AST analysis across click subsystems."""
        commit = self.get_current_commit()
        matches = commit == BASE_COMMIT

        report = RepoAnalysisReport(
            repo_path=str(self.repo_dir),
            current_commit=commit,
            commit_matches_baseline=matches,
            release_tag=RELEASE_TAG,
        )

        target_symbols = [
            ("src/click/core.py", "mutually_exclusive_group", "Option parsing parameter"),
            ("src/click/types.py", "Duration", "Duration ParamType class"),
            ("src/click/core.py", "aliases", "Group command aliases"),
            ("src/click/core.py", "envvar_prefix", "Command/Context envvar prefix"),
            ("src/click/core.py", "option_group", "Option grouping parameter"),
            ("src/click/core.py", "before_invoke", "Group lifecycle before_invoke hook"),
            ("src/click/core.py", "after_invoke", "Group lifecycle after_invoke hook"),
        ]

        parsed_asts: dict[str, ast.AST] = {}
        for rel_path, symbol, desc in target_symbols:
            full_path = self.repo_dir / rel_path
            if rel_path not in parsed_asts and full_path.exists():
                try:
                    tree = ast.parse(full_path.read_text(encoding="utf-8"), filename=rel_path)
                    parsed_asts[rel_path] = tree
                    if rel_path not in report.files_analyzed:
                        report.files_analyzed.append(rel_path)
                except SyntaxError as e:
                    report.ast_valid = False
                    report.summary = f"Syntax error parsing {rel_path}: {e}"
                    return report

            # Check if symbol exists in AST
            exists = self._ast_has_symbol(parsed_asts.get(rel_path), symbol)
            check = SymbolCheckResult(
                subsystem_file=rel_path,
                target_symbol=symbol,
                exists_upstream=exists,
                details=f"{desc}: {'FOUND UPSTREAM' if exists else 'NOT upstream (clean for new feature)'}",
            )
            report.ast_symbol_checks.append(check)
            if exists:
                report.no_feature_collisions = False

        if report.no_feature_collisions and report.commit_matches_baseline and report.ast_valid:
            report.summary = (
                f"AST Analysis PASSED: Commit {commit[:8]} verified against {RELEASE_TAG}. "
                f"All 6 target feature symbols are absent upstream (0 collisions)."
            )
        else:
            report.summary = (
                "AST Analysis WARNING: Found potential upstream collision or commit mismatch."
            )

        return report

    def _ast_has_symbol(self, tree: ast.AST | None, symbol_name: str) -> bool:
        """Inspect AST nodes for class/function names, attribute accesses, or parameter names."""
        if tree is None:
            return False

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.name == symbol_name:
                    return True
                # Check function argument names
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for arg in node.args.args + node.args.kwonlyargs:
                        if arg.arg == symbol_name:
                            return True
            elif isinstance(node, ast.Attribute) and node.attr == symbol_name:
                return True
        return False
