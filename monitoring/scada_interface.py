"""
Simulated SCADA (Supervisory Control and Data Acquisition) interface.
In a real system this would talk to RTUs over DNP3/IEC 61850.
Here we just wrap grid state into SCADA-like measurement points.
"""

import logging

log = logging.getLogger(__name__)


class MeasurementPoint:
    def __init__(self, point_id, name, unit, value=0.0):
        self.id = point_id
        self.name = name
        self.unit = unit
        self.value = value
        self.quality = "good"
        self.stale = False


class ScadaInterface:
    def __init__(self, grid):
        self.grid = grid
        self._points = {}

    def poll(self):
        self._points.clear()

        for bus_id, bus in self.grid.buses.items():
            self._add_point(f"{bus_id}_V", f"{bus.name} voltage", "pu", bus.voltage_pu)
            self._add_point(f"{bus_id}_ANGLE", f"{bus.name} angle", "deg", bus.angle_deg)
            self._add_point(f"{bus_id}_PGEN", f"{bus.name} gen", "MW", bus.p_gen)
            self._add_point(f"{bus_id}_PLOAD", f"{bus.name} load", "MW", bus.p_load)

        for line_id, line in self.grid.lines.items():
            self._add_point(f"{line_id}_FLOW", f"Line {line_id} flow", "MW", line.flow_mw)
            self._add_point(f"{line_id}_LOADING", f"Line {line_id} loading", "%", line.loading_pct)

        self._add_point("SYS_FREQ", "System frequency", "Hz",
                        self.grid.frequency.current_hz)
        self._add_point("SYS_GEN", "Total generation", "MW",
                        self.grid.total_generation)
        self._add_point("SYS_LOAD", "Total load", "MW",
                        self.grid.total_demand)

        return self._points

    def _add_point(self, pid, name, unit, value):
        self._points[pid] = MeasurementPoint(pid, name, unit, value)

    def get_point(self, point_id):
        return self._points.get(point_id)

    def all_points(self):
        return dict(self._points)

    def as_dict(self):
        return {pid: {"name": p.name, "value": round(p.value, 4), "unit": p.unit}
                for pid, p in self._points.items()}
