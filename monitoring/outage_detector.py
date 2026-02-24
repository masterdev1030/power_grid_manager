import logging
from .alarm_system import Severity

log = logging.getLogger(__name__)


class OutageDetector:
    LINE_OVERLOAD = "line_overload"
    LINE_TRIP = "line_trip"
    GEN_TRIP = "gen_trip"
    UNDERVOLTAGE = "undervoltage"
    UNDERFREQUENCY = "underfrequency"

    def __init__(self, alarm_system, overload_threshold_pct=95.0):
        self.alarms = alarm_system
        self.overload_threshold = overload_threshold_pct
        self._tripped_lines = set()
        self._tripped_gens = set()

    def check_lines(self, lines):
        events = []
        for line in lines:
            if not line.in_service:
                if line.id not in self._tripped_lines:
                    self._tripped_lines.add(line.id)
                    self.alarms.raise_alarm(
                        self.LINE_TRIP,
                        f"Line {line.id} ({line.from_bus}->{line.to_bus}) tripped",
                        Severity.CRITICAL, source=line.id
                    )
                    events.append(("trip", line.id))
                continue

            if line.loading_pct > self.overload_threshold:
                self.alarms.raise_alarm(
                    self.LINE_OVERLOAD,
                    f"Line {line.id} at {line.loading_pct:.1f}% loading",
                    Severity.WARNING if line.loading_pct < 100 else Severity.CRITICAL,
                    source=line.id
                )
                events.append(("overload", line.id))

        return events

    def check_generators(self, generators):
        events = []
        for gen in generators:
            if not gen.is_online and gen.id not in self._tripped_gens:
                if gen._hours_running > 0:  # was running before
                    self._tripped_gens.add(gen.id)
                    self.alarms.raise_alarm(
                        self.GEN_TRIP,
                        f"Generator {gen.id} ({gen.name}) tripped offline",
                        Severity.CRITICAL, source=gen.id
                    )
                    events.append(("gen_trip", gen.id))
        return events

    def check_frequency(self, freq_hz, low=59.5, high=60.5):
        if freq_hz < low:
            self.alarms.raise_alarm(
                self.UNDERFREQUENCY,
                f"System frequency low: {freq_hz:.3f} Hz",
                Severity.EMERGENCY if freq_hz < 59.0 else Severity.CRITICAL
            )
            return True
        if freq_hz > high:
            self.alarms.raise_alarm(
                self.UNDERFREQUENCY,
                f"System frequency high: {freq_hz:.3f} Hz",
                Severity.WARNING
            )
            return True
        return False

    def reset(self):
        self._tripped_lines.clear()
        self._tripped_gens.clear()
