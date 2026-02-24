import logging
from .alarm_system import AlarmSystem
from .outage_detector import OutageDetector

log = logging.getLogger(__name__)


class GridMonitor:
    def __init__(self, grid, overload_threshold=95.0):
        self.grid = grid
        self.alarms = AlarmSystem()
        self.outages = OutageDetector(self.alarms, overload_threshold)
        self._snapshots = []

    def scan(self):
        self.outages.check_lines(list(self.grid.lines.values()))
        self.outages.check_generators(self.grid.all_generators)
        self.outages.check_frequency(self.grid.frequency.current_hz)

        snapshot = self._take_snapshot()
        self._snapshots.append(snapshot)
        return snapshot

    def _take_snapshot(self):
        overloaded = self.grid.get_overloaded_lines()
        return {
            "total_gen_mw": round(self.grid.total_generation, 2),
            "total_load_mw": round(self.grid.total_demand, 2),
            "frequency_hz": round(self.grid.frequency.current_hz, 3),
            "losses_mw": round(self.grid.get_losses(), 2),
            "overloaded_lines": len(overloaded),
            "active_alarms": len(self.alarms.active_alarms),
            "online_generators": len([g for g in self.grid.all_generators if g.is_online]),
        }

    @property
    def snapshots(self):
        return list(self._snapshots)

    @property
    def latest(self):
        return self._snapshots[-1] if self._snapshots else {}

    def get_alarm_summary(self):
        return self.alarms.count_by_severity()
