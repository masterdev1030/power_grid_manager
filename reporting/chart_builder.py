import os
import logging

log = logging.getLogger(__name__)

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


class ChartBuilder:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir

    def _check(self):
        if not HAS_MPL:
            log.warning("matplotlib not available, skipping chart")
            return False
        return True

    def generation_mix(self, history):
        if not self._check() or not history:
            return

        hours = list(range(len(history)))
        fuels = {}
        for step in history:
            for fuel, mw in step.get("by_fuel", {}).items():
                fuels.setdefault(fuel, []).append(mw)

        fig, ax = plt.subplots(figsize=(12, 6))
        bottom = [0] * len(hours)

        colors = {
            "solar": "#f4c430", "wind": "#4a90d9", "hydro": "#2ecc71",
            "natural_gas": "#e67e22", "nuclear": "#9b59b6",
        }

        for fuel, values in fuels.items():
            color = colors.get(fuel, "#999999")
            ax.bar(hours, values, bottom=bottom, label=fuel, color=color, width=1.0)
            bottom = [b + v for b, v in zip(bottom, values)]

        ax.set_xlabel("Hour")
        ax.set_ylabel("Generation (MW)")
        ax.set_title("Generation Mix")
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(self.output_dir, "generation_mix.png"), dpi=150)
        plt.close(fig)

    def price_curve(self, prices):
        if not self._check():
            return

        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(prices, color="#e74c3c", linewidth=1.5)
        ax.fill_between(range(len(prices)), prices, alpha=0.15, color="#e74c3c")
        ax.set_xlabel("Hour")
        ax.set_ylabel("Price ($/MWh)")
        ax.set_title("Energy Price")
        fig.tight_layout()
        fig.savefig(os.path.join(self.output_dir, "price_curve.png"), dpi=150)
        plt.close(fig)

    def emissions_chart(self, hourly_tons):
        if not self._check():
            return

        fig, ax = plt.subplots(figsize=(10, 4))
        ax.bar(range(len(hourly_tons)), hourly_tons, color="#7f8c8d", width=0.8)
        ax.set_xlabel("Hour")
        ax.set_ylabel("CO2 (tons)")
        ax.set_title("Hourly Carbon Emissions")
        fig.tight_layout()
        fig.savefig(os.path.join(self.output_dir, "emissions.png"), dpi=150)
        plt.close(fig)

    def system_load_chart(self, gen_data, load_data):
        if not self._check():
            return

        fig, ax = plt.subplots(figsize=(10, 5))
        hours = range(len(gen_data))
        ax.plot(hours, gen_data, label="Generation", color="#27ae60", linewidth=1.5)
        ax.plot(hours, load_data, label="Load", color="#c0392b", linewidth=1.5)
        ax.fill_between(hours, gen_data, load_data, alpha=0.1, color="#3498db")
        ax.set_xlabel("Hour")
        ax.set_ylabel("MW")
        ax.set_title("System Generation vs Load")
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(self.output_dir, "system_load.png"), dpi=150)
        plt.close(fig)
