import numpy as np


class StabilityAnalyzer:
    def __init__(self, grid):
        self.grid = grid

    def voltage_profile(self):
        return {b.id: b.voltage_pu for b in self.grid.buses.values()}

    def voltage_violations(self, low=0.95, high=1.05):
        violations = []
        for bus in self.grid.buses.values():
            if bus.voltage_pu < low or bus.voltage_pu > high:
                violations.append({
                    "bus": bus.id,
                    "voltage_pu": bus.voltage_pu,
                    "violation": "low" if bus.voltage_pu < low else "high",
                })
        return violations

    def line_loading_summary(self):
        results = []
        for line in self.grid.lines.values():
            if not line.in_service:
                continue
            results.append({
                "line": line.id,
                "flow_mw": round(line.flow_mw, 2),
                "rating_mw": line.rating_mw,
                "loading_pct": round(line.loading_pct, 1),
            })
        return sorted(results, key=lambda x: x["loading_pct"], reverse=True)

    def reserve_margin(self):
        cap = self.grid.total_capacity
        load = self.grid.total_demand
        if load <= 0:
            return 100.0
        return ((cap - load) / load) * 100

    def n_minus_1_check(self):
        """
        Check if system survives losing any single generator.
        Returns list of generators whose loss would cause deficit.
        """
        total_cap = self.grid.total_capacity
        total_load = self.grid.total_demand
        vulnerable = []

        for gen in self.grid.all_generators:
            if not gen.is_online:
                continue
            remaining = total_cap - gen.capacity_mw
            if remaining < total_load:
                vulnerable.append({
                    "generator": gen.id,
                    "capacity_mw": gen.capacity_mw,
                    "shortfall_mw": round(total_load - remaining, 2),
                })

        return vulnerable

    def frequency_stability(self):
        freq = self.grid.frequency
        return {
            "current_hz": round(freq.current_hz, 3),
            "deviation_hz": round(freq.deviation, 4),
            "stable": freq.is_stable(),
            "history_points": len(freq.history),
        }
