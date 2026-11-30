"""Tests for ClickForge CLI commands."""

from click.testing import CliRunner

from clickforge.cli import cli


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "ClickForge" in result.output
    assert "analyze" in result.output
    assert "generate" in result.output
    assert "validate" in result.output
    assert "mutate" in result.output
    assert "report" in result.output


def test_cli_init_repo():
    runner = CliRunner()
    result = runner.invoke(cli, ["init-repo"])
    assert result.exit_code == 0
    assert "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1" in result.output


def test_cli_analyze():
    runner = CliRunner()
    result = runner.invoke(cli, ["analyze"])
    assert result.exit_code == 0
    assert "mutually_exclus" in result.output
    assert "Duration" in result.output
    assert "aliases" in result.output
    assert "0 collisions" in result.output
