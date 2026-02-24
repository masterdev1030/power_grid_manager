class BatteryStorage:
    def __init__(self, storage_id, name, capacity_mwh, max_charge_mw,
                 max_discharge_mw=None, efficiency=0.90, initial_soc=0.5):
        self.id = storage_id
        self.name = name
        self.capacity_mwh = capacity_mwh
        self.max_charge_mw = max_charge_mw
        self.max_discharge_mw = max_discharge_mw or max_charge_mw
        self.efficiency = efficiency

        self.soc_mwh = capacity_mwh * initial_soc
        self._charging = False
        self._discharging = False
        self._current_mw = 0.0
        self._cycles = 0.0

    @property
    def soc_pct(self):
        return (self.soc_mwh / self.capacity_mwh) * 100 if self.capacity_mwh > 0 else 0

    @property
    def current_demand(self):
        # when charging, this is load on the grid
        if self._charging:
            return abs(self._current_mw)
        return 0.0

    @property
    def current_output(self):
        if self._discharging:
            return abs(self._current_mw)
        return 0.0

    def charge(self, mw):
        mw = min(abs(mw), self.max_charge_mw)
        space = self.capacity_mwh - self.soc_mwh
        if space <= 0:
            self._current_mw = 0
            self._charging = False
            return 0.0
        self._current_mw = mw
        self._charging = True
        self._discharging = False
        return mw

    def discharge(self, mw):
        mw = min(abs(mw), self.max_discharge_mw)
        if self.soc_mwh <= 0:
            self._current_mw = 0
            self._discharging = False
            return 0.0
        self._current_mw = mw
        self._discharging = True
        self._charging = False
        return mw

    def idle(self):
        self._current_mw = 0
        self._charging = False
        self._discharging = False

    def tick(self, dt_hours):
        if self._charging:
            added = self._current_mw * dt_hours * self.efficiency
            self.soc_mwh = min(self.soc_mwh + added, self.capacity_mwh)
            self._cycles += added / self.capacity_mwh
        elif self._discharging:
            removed = self._current_mw * dt_hours
            self.soc_mwh = max(self.soc_mwh - removed, 0)
            self._cycles += removed / self.capacity_mwh
            if self.soc_mwh <= 0:
                self.idle()

    @property
    def cycle_count(self):
        return self._cycles / 2  # full cycle = charge + discharge

    def __repr__(self):
        mode = "CHG" if self._charging else ("DIS" if self._discharging else "IDLE")
        return f"Battery({self.id}, {self.soc_pct:.0f}%, {mode})"
