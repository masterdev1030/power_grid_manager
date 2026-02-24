import logging

log = logging.getLogger(__name__)


class DispatchOptimizer:
    """
    Economic dispatch — assign output levels to generators to meet load
    at minimum cost, respecting capacity limits.
    Uses merit order (sort by marginal cost, load cheapest first).
    """

    def __init__(self, reserve_margin_pct=15.0):
        self.reserve_margin_pct = reserve_margin_pct

    def dispatch(self, generators, demand_mw):
        online = [g for g in generators if g.is_online]
        if not online:
            log.warning("No generators online")
            return 0.0, []

        # merit order: cheapest first
        merit = sorted(online, key=lambda g: g.marginal_cost())

        remaining = demand_mw
        dispatched = []

        for gen in merit:
            if remaining <= 0:
                gen.set_output(gen.min_output_mw)
                dispatched.append(gen)
                continue

            output = min(gen.capacity_mw, remaining + gen.min_output_mw)
            output = max(output, gen.min_output_mw)
            gen.set_output(output)
            remaining -= (output - 0)  # all output counts
            dispatched.append(gen)

        unmet = max(0, remaining)
        if unmet > 0:
            log.warning(f"Demand not met: {unmet:.1f} MW shortfall")

        total_dispatched = sum(g.current_output for g in dispatched)
        return total_dispatched, dispatched

    def check_reserves(self, generators, demand_mw):
        total_cap = sum(g.capacity_mw for g in generators if g.is_online)
        required = demand_mw * (1 + self.reserve_margin_pct / 100)
        return {
            "capacity_mw": total_cap,
            "required_mw": required,
            "adequate": total_cap >= required,
            "margin_pct": ((total_cap - demand_mw) / demand_mw * 100) if demand_mw > 0 else 999,
        }

    def recommend_startups(self, generators, forecast_demand_mw):
        """Which offline generators should we start to meet forecast?"""
        online_cap = sum(g.capacity_mw for g in generators if g.is_online)
        needed = forecast_demand_mw * (1 + self.reserve_margin_pct / 100) - online_cap
        if needed <= 0:
            return []

        offline = [g for g in generators if not g.is_online]
        offline.sort(key=lambda g: g.marginal_cost())

        to_start = []
        for gen in offline:
            if needed <= 0:
                break
            to_start.append(gen)
            needed -= gen.capacity_mw

        return to_start
