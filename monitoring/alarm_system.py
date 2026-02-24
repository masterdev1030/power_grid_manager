import logging
from enum import Enum

log = logging.getLogger(__name__)


class Severity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class Alarm:
    def __init__(self, alarm_type, message, severity, source=""):
        self.type = alarm_type
        self.message = message
        self.severity = severity
        self.source = source
        self.acknowledged = False
        self.timestamp = None

    def acknowledge(self):
        self.acknowledged = True

    def __repr__(self):
        ack = "ACK" if self.acknowledged else "NEW"
        return f"[{self.severity.value}] {self.type}: {self.message} ({ack})"


class AlarmSystem:
    def __init__(self):
        self._alarms = []
        self._handlers = {}

    def raise_alarm(self, alarm_type, message, severity=Severity.WARNING, source=""):
        alarm = Alarm(alarm_type, message, severity, source)
        self._alarms.append(alarm)

        if severity in (Severity.CRITICAL, Severity.EMERGENCY):
            log.warning(f"ALARM [{severity.value}]: {message}")

        handler = self._handlers.get(alarm_type)
        if handler:
            handler(alarm)

        return alarm

    def register_handler(self, alarm_type, callback):
        self._handlers[alarm_type] = callback

    @property
    def active_alarms(self):
        return [a for a in self._alarms if not a.acknowledged]

    @property
    def all_alarms(self):
        return list(self._alarms)

    def acknowledge_all(self):
        for a in self._alarms:
            a.acknowledge()

    def clear_acknowledged(self):
        self._alarms = [a for a in self._alarms if not a.acknowledged]

    def count_by_severity(self):
        counts = {}
        for a in self.active_alarms:
            key = a.severity.value
            counts[key] = counts.get(key, 0) + 1
        return counts
