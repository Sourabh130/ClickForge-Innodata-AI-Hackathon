import click
from click.testing import CliRunner


def test_option_groups_separate_sections():
    @click.command()
    @click.option("--db-host", help="Host address.", option_group="Database Options")
    @click.option("--db-port", type=int, help="Port number.", option_group="Database Options")
    @click.option("--api-key", help="API token.", option_group="Auth Options")
    @click.option("--verbose", is_flag=True, help="Verbose output.")
    def cli(db_host, db_port, api_key, verbose):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Options:" in result.output
    assert "--verbose" in result.output
    assert "Database Options:" in result.output
    assert "--db-host" in result.output
    assert "--db-port" in result.output
    assert "Auth Options:" in result.output
    assert "--api-key" in result.output


def test_ungrouped_options_stay_in_options_section():
    @click.command()
    @click.option("--flag-a", help="Flag A.")
    @click.option("--flag-b", option_group="Custom Group", help="Flag B.")
    def cli(flag_a, flag_b):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    # Both sections must be present
    assert "Options:" in result.output
    assert "Custom Group:" in result.output


def test_option_groups_order_preserved():
    @click.command()
    @click.option("--opt-z", option_group="Zebra Group")
    @click.option("--opt-a", option_group="Alpha Group")
    def cli(opt_z, opt_a):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    # Zebra defined before Alpha, must appear before Alpha
    zebra_pos = result.output.find("Zebra Group:")
    alpha_pos = result.output.find("Alpha Group:")
    assert zebra_pos != -1
    assert alpha_pos != -1
    assert zebra_pos < alpha_pos


def test_options_all_grouped():
    @click.command()
    @click.option("--user", option_group="Credentials")
    @click.option("--pass", "password", option_group="Credentials")
    def cli(user, password):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Credentials:" in result.output
    assert "--help" in result.output


def test_option_group_decorator_parameter():
    opt = click.Option(["--test"], option_group="MyGroup")
    assert opt.option_group == "MyGroup"
