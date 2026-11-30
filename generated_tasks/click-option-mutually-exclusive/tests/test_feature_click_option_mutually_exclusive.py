import click
from click.testing import CliRunner


def test_mutually_exclusive_single_option_passes():
    @click.command()
    @click.option("--json", "output_format", flag_value="json", mutually_exclusive_group="fmt")
    @click.option("--yaml", "output_format", flag_value="yaml", mutually_exclusive_group="fmt")
    def cli(output_format):
        click.echo(f"format: {output_format}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--json"])
    assert result.exit_code == 0
    assert "format: json" in result.output


def test_mutually_exclusive_conflict_raises_usage_error():
    @click.command()
    @click.option("--json", "output_format", flag_value="json", mutually_exclusive_group="fmt")
    @click.option("--yaml", "output_format", flag_value="yaml", mutually_exclusive_group="fmt")
    def cli(output_format):
        click.echo(f"format: {output_format}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--json", "--yaml"])
    assert result.exit_code != 0
    assert "Mutually exclusive group 'fmt'" in result.output
    assert "--json" in result.output
    assert "--yaml" in result.output


def test_mutually_exclusive_different_groups_independent():
    @click.command()
    @click.option("--json", is_flag=True, mutually_exclusive_group="format")
    @click.option("--yaml", is_flag=True, mutually_exclusive_group="format")
    @click.option("--verbose", is_flag=True, mutually_exclusive_group="verbosity")
    @click.option("--quiet", is_flag=True, mutually_exclusive_group="verbosity")
    def cli(json, yaml, verbose, quiet):
        click.echo(f"j:{json} v:{verbose}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--json", "--verbose"])
    assert result.exit_code == 0
    assert "j:True v:True" in result.output


def test_mutually_exclusive_help_formatting():
    @click.command()
    @click.option("--json", is_flag=True, help="Output JSON.", mutually_exclusive_group="fmt")
    def cli(json):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "[mutually exclusive: fmt]" in result.output


def test_mutually_exclusive_defaults_do_not_conflict():
    @click.command()
    @click.option("--mode-a", default="alpha", mutually_exclusive_group="mode")
    @click.option("--mode-b", default="beta", mutually_exclusive_group="mode")
    def cli(mode_a, mode_b):
        click.echo("ok")

    runner = CliRunner()
    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "ok" in result.output


def test_mutually_exclusive_envvar_conflicts(monkeypatch):
    @click.command()
    @click.option("--opt-a", is_flag=True, envvar="OPT_A", mutually_exclusive_group="grp")
    @click.option("--opt-b", is_flag=True, mutually_exclusive_group="grp")
    def cli(opt_a, opt_b):
        pass

    monkeypatch.setenv("OPT_A", "1")
    runner = CliRunner()
    result = runner.invoke(cli, ["--opt-b"])
    assert result.exit_code != 0
    assert "Mutually exclusive group 'grp'" in result.output
