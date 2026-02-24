import logging

log = logging.getLogger(__name__)


class StorageManager:
    def __init__(self):
        self._units = {}

    def add(self, unit):
        self._units[unit.id] = unit

    def get(self, unit_id):
        return self._units.get(unit_id)

    def all(self):
        return list(self._units.values())

    @property
    def total_stored_mwh(self):
        total = 0
        for u in self._units.values():
            if hasattr(u, "soc_mwh"):
                total += u.soc_mwh
            elif hasattr(u, "upper_reservoir_mwh"):
                total += u.upper_reservoir_mwh
        return total

    @property
    def total_capacity_mwh(self):
        return sum(u.capacity_mwh for u in self._units.values())

    def dispatch_storage(self, excess_mw, deficit_mw, dt_hours):
        """
        If excess > 0, charge storage.
        If deficit > 0, discharge storage.
        Returns (charged_mw, discharged_mw).
        """
        charged = 0.0
        discharged = 0.0

        if excess_mw > 0:
            remaining = excess_mw
            for u in self._units.values():
                if remaining <= 0:
                    break
                if u.soc_pct >= 99:
                    continue
                max_charge = getattr(u, "max_charge_mw", getattr(u, "max_pump_mw", 0))
                take = min(remaining, max_charge)
                if hasattr(u, "charge"):
                    u.charge(take)
                elif hasattr(u, "pump"):
                    u.pump(take)
                charged += take
                remaining -= take

        elif deficit_mw > 0:
            remaining = deficit_mw
            for u in self._units.values():
                if remaining <= 0:
                    break
                if u.soc_pct <= 1:
                    continue
                max_dis = getattr(u, "max_discharge_mw", getattr(u, "max_gen_mw", 0))
                give = min(remaining, max_dis)
                if hasattr(u, "discharge"):
                    u.discharge(give)
                elif hasattr(u, "generate"):
                    u.generate(give)
                discharged += give
                remaining -= give

        return charged, discharged

    def tick_all(self, dt_hours):
        for u in self._units.values():
            u.tick(dt_hours)
