from .base_generator import BaseGenerator


class SolarFarm(BaseGenerator):
    def __init__(self, gen_id, name, capacity_mw, panel_efficiency=0.20,
                 tracking=False):
        super().__init__(gen_id, name, capacity_mw, min_output_mw=0.0,
                         fuel_type="solar")
        self.panel_efficiency = panel_efficiency
        self.tracking = tracking  # single-axis tracking bumps output ~15-25%
        self._irradiance = 0.0

    def update_irradiance(self, w_per_m2):
        self._irradiance = max(0.0, w_per_m2)
        if self._online:
            fraction = min(self._irradiance / 1000.0, 1.0)
            if self.tracking:
                fraction *= 1.2
            self._output_mw = self.capacity_mw * fraction * self.panel_efficiency / 0.20

    def marginal_cost(self):
        return 0.0  # no fuel cost

    def emission_factor(self):
        return 0.0

    @property
    def capacity_factor_current(self):
        if self.capacity_mw <= 0:
            return 0
        return self._output_mw / self.capacity_mw
