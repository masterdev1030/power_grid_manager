class EfficiencyCalculator:
    def __init__(self):
        self._records = []

    def record_step(self, total_gen_mw, total_load_mw, losses_mw, storage_mw=0):
        self._records.append({
            "gen": total_gen_mw,
            "load": total_load_mw,
            "losses": losses_mw,
            "storage": storage_mw,
        })

    def system_efficiency(self):
        if not self._records:
            return 100.0
        total_gen = sum(r["gen"] for r in self._records)
        total_loss = sum(r["losses"] for r in self._records)
        if total_gen <= 0:
            return 100.0
        return ((total_gen - total_loss) / total_gen) * 100

    def avg_losses_mw(self):
        if not self._records:
            return 0.0
        return sum(r["losses"] for r in self._records) / len(self._records)

    def peak_demand(self):
        if not self._records:
            return 0.0
        return max(r["load"] for r in self._records)

    def load_factor(self):
        if not self._records:
            return 0.0
        peak = self.peak_demand()
        if peak <= 0:
            return 0.0
        avg = sum(r["load"] for r in self._records) / len(self._records)
        return (avg / peak) * 100

    def renewable_penetration(self, renewable_gen_mwh, total_gen_mwh):
        if total_gen_mwh <= 0:
            return 0.0
        return (renewable_gen_mwh / total_gen_mwh) * 100

    def summary(self):
        return {
            "system_efficiency_pct": round(self.system_efficiency(), 2),
            "avg_losses_mw": round(self.avg_losses_mw(), 2),
            "peak_demand_mw": round(self.peak_demand(), 2),
            "load_factor_pct": round(self.load_factor(), 2),
            "data_points": len(self._records),
        }
