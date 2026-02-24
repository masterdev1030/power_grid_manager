class PumpedHydroStorage:
    def __init__(self, storage_id, name, capacity_mwh, max_pump_mw,
                 max_gen_mw=None, round_trip_eff=0.78):
        self.id = storage_id
        self.name = name
        self.capacity_mwh = capacity_mwh
        self.max_pump_mw = max_pump_mw
        self.max_gen_mw = max_gen_mw or max_pump_mw
        self.efficiency = round_trip_eff

        self.upper_reservoir_mwh = capacity_mwh * 0.6
        self._mode = "idle"  # pump, generate, idle
        self._power_mw = 0.0

    @property
    def soc_pct(self):
        if self.capacity_mwh <= 0:
            return 0
        return (self.upper_reservoir_mwh / self.capacity_mwh) * 100

    @property
    def current_output(self):
        return self._power_mw if self._mode == "generate" else 0.0

    @property
    def current_demand(self):
        return self._power_mw if self._mode == "pump" else 0.0

    def pump(self, mw):
        mw = min(abs(mw), self.max_pump_mw)
        self._mode = "pump"
        self._power_mw = mw

    def generate(self, mw):
        mw = min(abs(mw), self.max_gen_mw)
        if self.upper_reservoir_mwh <= 0:
            self._mode = "idle"
            self._power_mw = 0
            return 0.0
        self._mode = "generate"
        self._power_mw = mw
        return mw

    def idle(self):
        self._mode = "idle"
        self._power_mw = 0.0

    def tick(self, dt_hours):
        if self._mode == "pump":
            stored = self._power_mw * dt_hours * self.efficiency
            self.upper_reservoir_mwh = min(
                self.upper_reservoir_mwh + stored, self.capacity_mwh
            )
        elif self._mode == "generate":
            used = self._power_mw * dt_hours
            self.upper_reservoir_mwh = max(
                self.upper_reservoir_mwh - used, 0
            )
            if self.upper_reservoir_mwh <= 0:
                self.idle()
