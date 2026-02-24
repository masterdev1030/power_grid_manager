class Consumer:
    def __init__(self, consumer_id, name, peak_demand_mw, category="residential",
                 power_factor=0.95):
        self.id = consumer_id
        self.name = name
        self.peak_demand_mw = peak_demand_mw
        self.category = category
        self.power_factor = power_factor

        self._current_demand = 0.0
        self._curtailed = False
        self._total_consumed_mwh = 0.0

    @property
    def current_demand(self):
        return self._current_demand

    @property
    def q_demand(self):
        import math
        angle = math.acos(self.power_factor)
        return self._current_demand * math.tan(angle)

    def set_demand(self, mw):
        self._current_demand = max(0.0, min(mw, self.peak_demand_mw))

    def curtail(self, pct):
        reduction = self._current_demand * (pct / 100.0)
        self._current_demand -= reduction
        self._curtailed = True
        return reduction

    def restore(self):
        self._curtailed = False

    def tick(self, dt_hours):
        self._total_consumed_mwh += self._current_demand * dt_hours

    @property
    def total_consumed_mwh(self):
        return self._total_consumed_mwh

    def __repr__(self):
        return f"Consumer({self.id}, {self._current_demand:.1f}MW, {self.category})"
