import click
from click.testing import CliRunner


def test_before_invoke_runs_before_command():
    execution = []

    @click.group()
    def cli():
        pass

    @cli.before_invoke
    def hook():
        execution.append("before")

    @cli.command()
    def cmd():
        execution.append("command")

    runner = CliRunner()
    result = runner.invoke(cli, ["cmd"])
    assert result.exit_code == 0
    assert execution == ["before", "command"]


def test_after_invoke_runs_after_command():
    execution = []

    @click.group()
    def cli():
        pass

    @cli.after_invoke
    def hook():
        execution.append("after")

    @cli.command()
    def cmd():
        execution.append("command")

    runner = CliRunner()
    result = runner.invoke(cli, ["cmd"])
    assert result.exit_code == 0
    assert execution == ["command", "after"]


def test_multiple_hooks_execution_order():
    order = []

    @click.group()
    def cli():
        pass

    @cli.before_invoke
    def b1():
        order.append("b1")

    @cli.before_invoke
    def b2():
        order.append("b2")

    @cli.after_invoke
    def a1():
        order.append("a1")

    @cli.after_invoke
    def a2():
        order.append("a2")

    @cli.command()
    def run():
        order.append("run")

    runner = CliRunner()
    result = runner.invoke(cli, ["run"])
    assert result.exit_code == 0
    assert order == ["b1", "b2", "run", "a1", "a2"]


def test_hooks_share_context_meta():
    @click.group()
    def cli():
        pass

    @cli.before_invoke
    def setup(ctx):
        ctx.meta["session_user"] = "admin"

    @cli.command()
    @click.pass_context
    def whoami(ctx):
        click.echo(f"user: {ctx.meta.get('session_user')}")

    runner = CliRunner()
    result = runner.invoke(cli, ["whoami"])
    assert result.exit_code == 0
    assert "user: admin" in result.output


def test_after_invoke_teardown_safety():
    cleaned_up = False

    @click.group()
    def cli():
        pass

    @cli.after_invoke
    def cleanup():
        nonlocal cleaned_up
        cleaned_up = True

    @cli.command()
    def fails():
        raise RuntimeError("boom")

    runner = CliRunner()
    result = runner.invoke(cli, ["fails"])
    assert result.exit_code != 0
    assert cleaned_up is True


def test_hooks_with_chained_group():
    events = []

    @click.group(chain=True)
    def cli():
        pass

    @cli.before_invoke
    def setup():
        events.append("chain_start")

    @cli.after_invoke
    def teardown():
        events.append("chain_end")

    @cli.command()
    def one():
        events.append("1")

    @cli.command()
    def two():
        events.append("2")

    runner = CliRunner()
    result = runner.invoke(cli, ["one", "two"])
    assert result.exit_code == 0
    assert events == ["chain_start", "1", "2", "chain_end"]
