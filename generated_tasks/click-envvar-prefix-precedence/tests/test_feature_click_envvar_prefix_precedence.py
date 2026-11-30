import click
from click.core import ParameterSource
from click.testing import CliRunner


def test_prefixed_envvar_resolved(monkeypatch):
    @click.command(envvar_prefix="APP")
    @click.option("--host", default="localhost")
    def cli(host):
        click.echo(f"host: {host}")

    monkeypatch.setenv("APP_HOST", "remote.server")
    runner = CliRunner()
    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "host: remote.server" in result.output


def test_cli_overrides_prefixed_envvar(monkeypatch):
    @click.command(envvar_prefix="APP")
    @click.option("--port", type=int, default=8000)
    def cli(port):
        click.echo(f"port: {port}")

    monkeypatch.setenv("APP_PORT", "9000")
    runner = CliRunner()
    result = runner.invoke(cli, ["--port", "9090"])
    assert result.exit_code == 0
    assert "port: 9090" in result.output


def test_explicit_envvar_overrides_prefixed(monkeypatch):
    @click.command(envvar_prefix="APP")
    @click.option("--token", envvar="CUSTOM_TOKEN", default="none")
    def cli(token):
        click.echo(f"token: {token}")

    monkeypatch.setenv("CUSTOM_TOKEN", "custom_val")
    monkeypatch.setenv("APP_TOKEN", "prefixed_val")
    runner = CliRunner()
    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "token: custom_val" in result.output


def test_prefixed_envvar_overrides_default_map(monkeypatch):
    @click.command(envvar_prefix="APP")
    @click.option("--db")
    def cli(db):
        click.echo(f"db: {db}")

    monkeypatch.setenv("APP_DB", "postgres")
    runner = CliRunner()
    result = runner.invoke(cli, [], default_map={"db": "sqlite"})
    assert result.exit_code == 0
    assert "db: postgres" in result.output


def test_prefixed_envvar_overrides_default(monkeypatch):
    @click.command(envvar_prefix="APP")
    @click.option("--mode", default="standard")
    def cli(mode):
        click.echo(f"mode: {mode}")

    monkeypatch.setenv("APP_MODE", "cluster")
    runner = CliRunner()
    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "mode: cluster" in result.output


def test_parameter_source_is_environment(monkeypatch):
    captured_source = None

    @click.command(envvar_prefix="APP")
    @click.option("--setting")
    @click.pass_context
    def cli(ctx, setting):
        nonlocal captured_source
        captured_source = ctx.get_parameter_source("setting")

    monkeypatch.setenv("APP_SETTING", "active")
    runner = CliRunner()
    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert captured_source == ParameterSource.ENVIRONMENT
