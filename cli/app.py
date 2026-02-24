import click
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config.logging_config import setup_logging


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
@click.pass_context
def main(ctx, verbose):
    """Power Grid Manager — regional grid simulation and analysis."""
    ctx.ensure_object(dict)
    level = "DEBUG" if verbose else "INFO"
    setup_logging(level)
    ctx.obj["verbose"] = verbose


@main.command()
@click.option("--hours", "-h", default=24, help="Simulation duration in hours")
@click.option("--output", "-o", default="output", help="Output directory for reports")
@click.pass_context
def simulate(ctx, hours, output):
    """Run a grid simulation."""
    from .commands import run_simulation
    run_simulation(hours, output, ctx.obj["verbose"])


@main.command()
@click.option("--hours", "-h", default=24)
@click.pass_context
def status(ctx, hours):
    """Show grid status after a quick simulation."""
    from .commands import run_simulation, show_status
    sim, _ = run_simulation(hours, None, ctx.obj["verbose"])
    show_status(sim)


@main.command()
@click.option("--hours", "-h", default=24)
@click.pass_context
def analyze(ctx, hours):
    """Run simulation and show stability analysis."""
    from .commands import run_simulation, show_analysis
    sim, _ = run_simulation(hours, None, ctx.obj["verbose"])
    show_analysis(sim)


@main.command()
@click.option("--hours", "-h", default=24)
@click.option("--output", "-o", default="output")
def report(hours, output):
    """Generate full reports with charts."""
    from .commands import run_simulation
    run_simulation(hours, output, verbose=False)


if __name__ == "__main__":
    main()
