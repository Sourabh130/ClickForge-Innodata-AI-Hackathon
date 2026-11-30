import datetime

import click
import pytest
from click.testing import CliRunner


def test_duration_compound_parsing():
    d = click.Duration()
    assert d.convert("1h30m", None, None) == 5400.0
    assert d.convert("45s", None, None) == 45.0
    assert d.convert("2d", None, None) == 172800.0
    assert d.convert("500ms", None, None) == 0.5
    assert d.convert("1h 30m 10s", None, None) == 5410.0


def test_duration_plain_number():
    d = click.Duration()
    assert d.convert("120", None, None) == 120.0
    assert d.convert("0.5", None, None) == 0.5
    assert d.convert(60, None, None) == 60.0


def test_duration_min_max_bounds():
    d = click.Duration(min_seconds=10.0, max_seconds=60.0)
    assert d.convert("30s", None, None) == 30.0

    with pytest.raises(click.BadParameter, match="less than minimum 10.0s"):
        d.convert("5s", None, None)

    with pytest.raises(click.BadParameter, match="greater than maximum 60.0s"):
        d.convert("2m", None, None)


def test_duration_as_timedelta():
    d = click.Duration(as_timedelta=True)
    res = d.convert("1h30m", None, None)
    assert isinstance(res, datetime.timedelta)
    assert res == datetime.timedelta(hours=1, minutes=30)


def test_duration_invalid_string():
    d = click.Duration()
    with pytest.raises(click.BadParameter, match="not a valid duration"):
        d.convert("invalid_string", None, None)

    with pytest.raises(click.BadParameter, match="not a valid duration"):
        d.convert("10x", None, None)


def test_duration_cli_integration():
    @click.command()
    @click.option("--timeout", type=click.Duration(as_timedelta=True))
    def cli(timeout):
        click.echo(f"seconds: {timeout.total_seconds()}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--timeout", "1m30s"])
    assert result.exit_code == 0
    assert "seconds: 90.0" in result.output
