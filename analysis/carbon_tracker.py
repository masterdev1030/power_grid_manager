class CarbonTracker:
    def __init__(self, carbon_price_per_ton=45.0):
        self.carbon_price = carbon_price_per_ton
        self._hourly_emissions = []
        self._by_fuel = {}

    def record(self, generators, dt_hours):
        total_tons = 0.0
        for gen in generators:
            if not gen.is_online:
                continue
            mwh = gen.current_output * dt_hours
            tons = mwh * gen.emission_factor()
            total_tons += tons

            fuel = gen.fuel_type
            self._by_fuel[fuel] = self._by_fuel.get(fuel, 0) + tons

        self._hourly_emissions.append(total_tons)
        return total_tons

    @property
    def total_tons(self):
        return sum(self._hourly_emissions)

    @property
    def total_cost(self):
        return self.total_tons * self.carbon_price

    @property
    def emissions_by_fuel(self):
        return dict(self._by_fuel)

    @property
    def hourly_history(self):
        return list(self._hourly_emissions)

    def intensity(self, total_mwh):
        """tons CO2 per MWh generated"""
        if total_mwh <= 0:
            return 0.0
        return self.total_tons / total_mwh

    def summary(self):
        return {
            "total_tons_co2": round(self.total_tons, 2),
            "carbon_cost_usd": round(self.total_cost, 2),
            "by_fuel": {k: round(v, 2) for k, v in self._by_fuel.items()},
            "hours_tracked": len(self._hourly_emissions),
        }
