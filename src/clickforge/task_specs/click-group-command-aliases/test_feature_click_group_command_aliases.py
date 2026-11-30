import click
import pytest
from click.testing import CliRunner


def test_alias_invocation_matches_primary():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["st"])
    def status():
        click.echo("status_ok")

    runner = CliRunner()
    res1 = runner.invoke(cli, ["status"])
    assert res1.exit_code == 0
    assert "status_ok" in res1.output

    res2 = runner.invoke(cli, ["st"])
    assert res2.exit_code == 0
    assert "status_ok" in res2.output


def test_multiple_aliases_for_single_command():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["co", "chk"])
    def checkout():
        click.echo("checked_out")

    runner = CliRunner()
    for cmd in ["checkout", "co", "chk"]:
        res = runner.invoke(cli, [cmd])
        assert res.exit_code == 0
        assert "checked_out" in res.output


def test_alias_collision_with_existing_command():
    @click.group()
    def cli():
        pass

    @cli.command()
    def test():
        pass

    with pytest.raises(ValueError, match="conflicts with existing command or alias"):

        @cli.command(aliases=["test"])
        def other():
            pass


def test_alias_collision_with_existing_alias():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["t"])
    def test_cmd():
        pass

    with pytest.raises(ValueError, match="conflicts with existing command or alias"):

        @cli.command(aliases=["t"])
        def other_cmd():
            pass


def test_alias_self_reference_rejected():
    @click.group()
    def cli():
        pass

    with pytest.raises(ValueError, match="Cannot alias command 'foo' to itself"):

        @cli.command("foo", aliases=["foo"])
        def foo():
            pass


def test_format_commands_renders_aliases():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["b", "br"])
    def branch():
        """List branches."""
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "branch (b, br)" in result.output
