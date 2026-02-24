import logging
import random

log = logging.getLogger(__name__)


class Event:
    def __init__(self, hour, event_type, target_id, params=None):
        self.hour = hour
        self.type = event_type
        self.target = target_id
        self.params = params or {}
        self.executed = False

    def __repr__(self):
        return f"Event(h={self.hour}, {self.type}, {self.target})"


class EventEngine:
    def __init__(self):
        self._events = []
        self._log = []

    def add_event(self, hour, event_type, target_id, **params):
        ev = Event(hour, event_type, target_id, params)
        self._events.append(ev)
        return ev

    def add_random_line_fault(self, lines, probability=0.02, sim_hours=24):
        """Randomly schedule line faults based on probability per hour."""
        for line in lines:
            for h in range(sim_hours):
                if random.random() < probability:
                    self.add_event(h, "line_trip", line.id)
                    # auto-restore after 1-3 hours
                    restore_h = h + random.randint(1, 3)
                    if restore_h < sim_hours:
                        self.add_event(restore_h, "line_restore", line.id)
                    break  # one fault per line max

    def get_events(self, hour):
        return [e for e in self._events if e.hour == hour and not e.executed]

    def execute(self, hour, grid, generators):
        events = self.get_events(hour)
        for ev in events:
            self._apply(ev, grid, generators)
            ev.executed = True
            self._log.append(ev)

    def _apply(self, event, grid, generators):
        if event.type == "line_trip":
            line = grid.get_line(event.target)
            if line:
                line.trip()
                log.info(f"EVENT: Line {event.target} tripped at hour {event.hour}")

        elif event.type == "line_restore":
            line = grid.get_line(event.target)
            if line:
                line.restore()
                log.info(f"EVENT: Line {event.target} restored at hour {event.hour}")

        elif event.type == "gen_trip":
            for gen in generators:
                if gen.id == event.target:
                    gen.stop()
                    log.info(f"EVENT: Generator {event.target} tripped at hour {event.hour}")
                    break

        elif event.type == "load_spike":
            # handled externally by the simulator
            pass

    @property
    def event_log(self):
        return list(self._log)

    @property
    def pending(self):
        return [e for e in self._events if not e.executed]
