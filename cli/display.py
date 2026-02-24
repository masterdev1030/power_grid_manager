from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

console = Console()


def print_grid_summary(summary):
    table = Table(title=f"Grid: {summary['name']}")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green", justify="right")

    table.add_row("Buses", str(summary["buses"]))
    table.add_row("Lines", str(summary["lines"]))
    table.add_row("Generators", str(summary["generators"]))
    table.add_row("Loads", str(summary["loads"]))
    table.add_row("Generation", f"{summary['total_gen_mw']} MW")
    table.add_row("Demand", f"{summary['total_load_mw']} MW")
    table.add_row("Frequency", f"{summary['frequency_hz']} Hz")
    table.add_row("Losses", f"{summary['losses_mw']} MW")

    console.print(table)


def print_generator_table(generators):
    table = Table(title="Generators")
    table.add_column("ID")
    table.add_column("Name")
    table.add_column("Type")
    table.add_column("Capacity", justify="right")
    table.add_column("Output", justify="right")
    table.add_column("Status")
    table.add_column("Cost $/MWh", justify="right")

    for gen in generators:
        status = "[green]ONLINE[/]" if gen.is_online else "[red]OFFLINE[/]"
        table.add_row(
            gen.id, gen.name, gen.fuel_type,
            f"{gen.capacity_mw:.0f} MW",
            f"{gen.current_output:.1f} MW",
            status,
            f"{gen.marginal_cost():.2f}",
        )

    console.print(table)


def print_line_table(lines):
    table = Table(title="Transmission Lines")
    table.add_column("ID")
    table.add_column("From")
    table.add_column("To")
    table.add_column("Rating", justify="right")
    table.add_column("Flow", justify="right")
    table.add_column("Loading", justify="right")
    table.add_column("Status")

    for line in lines:
        loading = line.loading_pct
        if loading > 100:
            load_str = f"[red]{loading:.1f}%[/]"
        elif loading > 80:
            load_str = f"[yellow]{loading:.1f}%[/]"
        else:
            load_str = f"{loading:.1f}%"

        status = "[green]IN SERVICE[/]" if line.in_service else "[red]TRIPPED[/]"

        table.add_row(
            line.id, line.from_bus, line.to_bus,
            f"{line.rating_mw:.0f} MW",
            f"{line.flow_mw:.1f} MW",
            load_str,
            status,
        )

    console.print(table)


def print_simulation_summary(results):
    summary = results.get("summary", {})
    if not summary:
        console.print("[yellow]No simulation results available[/]")
        return

    console.print()
    panel_text = Text()
    panel_text.append(f"Total Energy:     {summary.get('total_energy_mwh', 0):>10.0f} MWh\n")
    panel_text.append(f"Renewable:        {summary.get('renewable_energy_mwh', 0):>10.0f} MWh ")
    panel_text.append(f"({summary.get('renewable_pct', 0):.1f}%)\n")
    panel_text.append(f"Avg Price:        {summary.get('avg_price', 0):>10.2f} $/MWh\n")
    panel_text.append(f"Peak Price:       {summary.get('peak_price', 0):>10.2f} $/MWh\n")
    panel_text.append(f"Events:           {summary.get('events', 0):>10}\n")
    panel_text.append(f"Alarms:           {summary.get('alarms', 0):>10}")

    console.print(Panel(panel_text, title="Simulation Results", border_style="blue"))

    carbon = summary.get("carbon", {})
    if carbon:
        console.print()
        ct = Table(title="Carbon Emissions")
        ct.add_column("Metric", style="cyan")
        ct.add_column("Value", justify="right")
        ct.add_row("Total CO2", f"{carbon.get('total_tons_co2', 0):.1f} tons")
        ct.add_row("Carbon Cost", f"${carbon.get('carbon_cost_usd', 0):,.0f}")
        for fuel, tons in carbon.get("by_fuel", {}).items():
            ct.add_row(f"  {fuel}", f"{tons:.1f} tons")
        console.print(ct)


def print_alarms(alarms):
    if not alarms:
        console.print("[green]No active alarms[/]")
        return

    table = Table(title="Active Alarms")
    table.add_column("Severity")
    table.add_column("Type")
    table.add_column("Message")
    table.add_column("Source")

    for alarm in alarms:
        sev = alarm.severity.value
        if sev == "emergency":
            sev_str = f"[red bold]{sev.upper()}[/]"
        elif sev == "critical":
            sev_str = f"[red]{sev.upper()}[/]"
        elif sev == "warning":
            sev_str = f"[yellow]{sev.upper()}[/]"
        else:
            sev_str = sev

        table.add_row(sev_str, alarm.type, alarm.message, alarm.source)

    console.print(table)
