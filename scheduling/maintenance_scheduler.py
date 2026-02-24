import logging

log = logging.getLogger(__name__)


class MaintenanceWindow:
    def __init__(self, gen_id, start_hour, duration_hours, maint_type="routine"):
        self.gen_id = gen_id
        self.start = start_hour
        self.duration = duration_hours
        self.end = start_hour + duration_hours
        self.type = maint_type
        self.completed = False

    def is_active(self, hour):
        return self.start <= hour < self.end and not self.completed


class MaintenanceScheduler:
    def __init__(self):
        self._schedule = []

    def schedule(self, gen_id, start_hour, duration_hours, maint_type="routine"):
        window = MaintenanceWindow(gen_id, start_hour, duration_hours, maint_type)
        self._schedule.append(window)
        return window

    def generators_in_maintenance(self, hour):
        return [w.gen_id for w in self._schedule if w.is_active(hour)]

    def apply(self, generators, hour):
        """Take generators offline if they have maintenance this hour."""
        in_maint = self.generators_in_maintenance(hour)
        affected = []
        for gen in generators:
            if gen.id in in_maint and gen.is_online:
                gen.stop()
                affected.append(gen.id)
                log.info(f"Generator {gen.id} taken offline for maintenance")
        return affected

    def complete_expired(self, hour):
        for w in self._schedule:
            if hour >= w.end and not w.completed:
                w.completed = True

    @property
    def upcoming(self):
        return [w for w in self._schedule if not w.completed]

    @property
    def all_windows(self):
        return list(self._schedule)
