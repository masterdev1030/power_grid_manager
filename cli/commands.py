import click
import logging
from simulation.simulator import Simulator
from reporting.report_generator import ReportGenerator
from analysis.stability_analyzer import StabilityAnalyzer
from . import display

log = logging.getLogger(__name__)


def run_simulation(hours, output_dir, verbose):
    sim = Simulator(hours=hours)
    sim.setup()

    if verbose:
        click.echo(f"Grid: {sim.grid.name}")
        click.echo(f"Generators: {len(sim.scenario.generators)}")
        click.echo(f"Consumers: {len(sim.scenario.consumers)}")
        click.echo(f"Lines: {len(sim.grid.lines)}")
        click.echo(f"Running {hours}h simulation...")

    results = sim.run()

    display.print_simulation_summary(results)

    if output_dir:
        reporter = ReportGenerator(output_dir)
        reporter.full_report(results)
        reporter.grid_snapshot_report(sim.monitor.snapshots)
        click.echo(f"\nReports saved to {output_dir}/")

    return sim, results


def show_status(sim):
    if not sim:
        click.echo("Run a simulation first.")
        return

    display.print_grid_summary(sim.grid.summary())
    click.echo()
    display.print_generator_table(sim.scenario.generators)
    click.echo()
    display.print_line_table(list(sim.grid.lines.values()))
    click.echo()
    display.print_alarms(sim.monitor.alarms.active_alarms)


def show_analysis(sim):
    if not sim:
        click.echo("Run a simulation first.")
        return

    analyzer = StabilityAnalyzer(sim.grid)

    click.echo("\n--- Stability Analysis ---")
    freq = analyzer.frequency_stability()
    click.echo(f"Frequency: {freq['current_hz']} Hz (stable: {freq['stable']})")
    click.echo(f"Reserve margin: {analyzer.reserve_margin():.1f}%")

    violations = analyzer.voltage_violations()
    if violations:
        click.echo(f"\nVoltage violations: {len(violations)}")
        for v in violations:
            click.echo(f"  Bus {v['bus']}: {v['voltage_pu']:.4f} pu ({v['violation']})")
    else:
        click.echo("No voltage violations")

    vuln = analyzer.n_minus_1_check()
    if vuln:
        click.echo(f"\nN-1 vulnerable generators: {len(vuln)}")
        for v in vuln:
            click.echo(f"  {v['generator']}: loss causes {v['shortfall_mw']}MW shortfall")
    else:
        click.echo("System passes N-1 contingency check")

    loading = analyzer.line_loading_summary()[:5]
    if loading:
        click.echo("\nTop loaded lines:")
        for l in loading:
            click.echo(f"  {l['line']}: {l['loading_pct']}% ({l['flow_mw']}/{l['rating_mw']} MW)")
