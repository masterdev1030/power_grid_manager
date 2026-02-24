from .base_generator import BaseGenerator


class WindTurbine(BaseGenerator):
    # typical cut-in/rated/cut-out speeds for a modern turbine
    CUT_IN = 3.0    # m/s
    RATED = 12.0    # m/s
    CUT_OUT = 25.0  # m/s

    def __init__(self, gen_id, name, capacity_mw, hub_height_m=80,
                 num_turbines=1):
        super().__init__(gen_id, name, capacity_mw, min_output_mw=0.0,
                         fuel_type="wind")
        self.hub_height = hub_height_m
        self.num_turbines = num_turbines
        self._wind_speed = 0.0

    def update_wind(self, speed_m_s):
        self._wind_speed = max(0.0, speed_m_s)
        if not self._online:
            return

        if self._wind_speed < self.CUT_IN or self._wind_speed > self.CUT_OUT:
            self._output_mw = 0.0
        elif self._wind_speed >= self.RATED:
            self._output_mw = self.capacity_mw
        else:
            # cubic relationship between cut-in and rated
            frac = ((self._wind_speed - self.CUT_IN) /
                    (self.RATED - self.CUT_IN)) ** 3
            self._output_mw = self.capacity_mw * min(frac, 1.0)

    def marginal_cost(self):
        return 0.0

    def emission_factor(self):
        return 0.0

    @property
    def wind_speed(self):
        return self._wind_speed
