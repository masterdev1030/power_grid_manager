from .base_generator import BaseGenerator


class NaturalGasPlant(BaseGenerator):
    def __init__(self, gen_id, name, capacity_mw, heat_rate_btu_per_kwh=7000,
                 gas_price_per_mmbtu=3.50, plant_type="ccgt"):
        min_out = capacity_mw * 0.3 if plant_type == "ccgt" else capacity_mw * 0.2
        ramp = capacity_mw * 0.08 if plant_type == "ccgt" else capacity_mw * 0.15

        super().__init__(gen_id, name, capacity_mw, min_output_mw=min_out,
                         ramp_rate_mw_per_min=ramp, fuel_type="natural_gas")

        self.heat_rate = heat_rate_btu_per_kwh
        self.gas_price = gas_price_per_mmbtu
        self.plant_type = plant_type  # ccgt or peaker

        # ccgt startup takes ~2hrs, peaker ~10min
        self.startup_time_min = 120 if plant_type == "ccgt" else 10
        self._startup_cost = capacity_mw * (25 if plant_type == "ccgt" else 8)

    def marginal_cost(self):
        # fuel cost per MWh = heat_rate * gas_price / 1000
        fuel = self.heat_rate * self.gas_price / 1000.0
        vom = 2.5  # variable O&M
        return fuel + vom

    def emission_factor(self):
        # tons CO2/MWh depends on efficiency
        if self.plant_type == "ccgt":
            return 0.35
        return 0.50  # peaker is less efficient

    @property
    def startup_cost(self):
        return self._startup_cost

    @property
    def efficiency_pct(self):
        # heat rate to efficiency: 3412 BTU/kWh = 100% efficient
        return (3412.0 / self.heat_rate) * 100
