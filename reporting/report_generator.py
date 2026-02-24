import os
import logging
from .chart_builder import ChartBuilder
from .export_handlers import CsvExporter, JsonExporter

log = logging.getLogger(__name__)


class ReportGenerator:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.charts = ChartBuilder(output_dir)
        self.csv = CsvExporter(output_dir)
        self.json = JsonExporter(output_dir)

    def generation_report(self, sim_results):
        data = sim_results.get("generation_history", [])
        if not data:
            log.warning("No generation data to report")
            return

        self.csv.export("generation.csv", data)
        self.charts.generation_mix(data)
        log.info(f"Generation report saved to {self.output_dir}")

    def price_report(self, price_history):
        if not price_history:
            return
        rows = [{"hour": i, "price_usd_mwh": p} for i, p in enumerate(price_history)]
        self.csv.export("prices.csv", rows)
        self.charts.price_curve(price_history)

    def carbon_report(self, carbon_data):
        if not carbon_data:
            return
        self.json.export("carbon_summary.json", carbon_data)
        if "hourly" in carbon_data:
            self.charts.emissions_chart(carbon_data["hourly"])

    def full_report(self, sim_results):
        self.generation_report(sim_results)
        self.price_report(sim_results.get("prices", []))
        self.carbon_report(sim_results.get("carbon", {}))

        summary = sim_results.get("summary", {})
        self.json.export("simulation_summary.json", summary)
        log.info("Full report generated")

    def grid_snapshot_report(self, snapshots):
        if not snapshots:
            return
        self.csv.export("grid_snapshots.csv", snapshots)
        self.charts.system_load_chart(
            [s.get("total_gen_mw", 0) for s in snapshots],
            [s.get("total_load_mw", 0) for s in snapshots],
        )
