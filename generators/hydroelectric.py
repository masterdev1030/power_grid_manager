from .base_generator import BaseGenerator


class HydroelectricPlant(BaseGenerator):
    def __init__(self, gen_id, name, capacity_mw, reservoir_gwh=500.0,
                 inflow_mw=50.0, min_flow_mw=10.0):
        super().__init__(gen_id, name, capacity_mw, min_output_mw=min_flow_mw,
                         ramp_rate_mw_per_min=capacity_mw * 0.5,
                         fuel_type="hydro")
        self.reservoir_max_gwh = reservoir_gwh
        self.reservoir_gwh = reservoir_gwh * 0.7  # start 70% full
        self.inflow_mw = inflow_mw
        self.min_flow_mw = min_flow_mw

    def marginal_cost(self):
        return 5.0  # very low, mostly water rights + O&M

    def emission_factor(self):
        return 0.0

    def tick(self, dt_hours):
        super().tick(dt_hours)
        if self._online:
            energy_used = self._output_mw * dt_hours / 1000.0
            energy_inflow = self.inflow_mw * dt_hours / 1000.0
            self.reservoir_gwh = max(0, min(
                self.reservoir_gwh - energy_used + energy_inflow,
                self.reservoir_max_gwh
            ))

    @property
    def reservoir_pct(self):
        if self.reservoir_max_gwh <= 0:
            return 0
        return (self.reservoir_gwh / self.reservoir_max_gwh) * 100

    @property
    def can_generate(self):
        return self.reservoir_gwh > 0

    def available_capacity(self):
        if not self.can_generate:
            return 0.0
        return self.capacity_mw
