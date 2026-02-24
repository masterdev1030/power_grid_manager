import logging
from .bus import Bus
from .transmission_line import TransmissionLine
from .power_flow import PowerFlowSolver
from .frequency_controller import FrequencyController

log = logging.getLogger(__name__)


class Grid:
    def __init__(self, name="DefaultGrid"):
        self.name = name
        self.buses = {}
        self.lines = {}
        self.frequency = FrequencyController()
        self._solver = None

    def add_bus(self, bus):
        self.buses[bus.id] = bus
        self._solver = None

    def add_line(self, line):
        self.lines[line.id] = line
        self._solver = None

    def get_bus(self, bus_id):
        return self.buses.get(bus_id)

    def get_line(self, line_id):
        return self.lines.get(line_id)

    @property
    def all_generators(self):
        gens = []
        for bus in self.buses.values():
            gens.extend(bus.generators)
        return gens

    @property
    def all_loads(self):
        loads = []
        for bus in self.buses.values():
            loads.extend(bus.loads)
        return loads

    @property
    def total_generation(self):
        return sum(g.current_output for g in self.all_generators)

    @property
    def total_demand(self):
        return sum(l.current_demand for l in self.all_loads)

    @property
    def total_capacity(self):
        return sum(g.capacity_mw for g in self.all_generators if g.is_online)

    def solve_power_flow(self):
        bus_list = list(self.buses.values())
        line_list = list(self.lines.values())
        self._solver = PowerFlowSolver(bus_list, line_list)
        ok = self._solver.solve()
        if not ok:
            log.error("Power flow failed to converge")
        return ok

    def update_frequency(self):
        return self.frequency.update(
            self.total_generation,
            self.total_demand,
            self.total_capacity
        )

    def get_overloaded_lines(self):
        return [l for l in self.lines.values() if l.is_overloaded and l.in_service]

    def get_losses(self):
        if self._solver:
            return self._solver.get_total_losses()
        return 0.0

    def summary(self):
        return {
            "name": self.name,
            "buses": len(self.buses),
            "lines": len(self.lines),
            "generators": len(self.all_generators),
            "loads": len(self.all_loads),
            "total_gen_mw": round(self.total_generation, 2),
            "total_load_mw": round(self.total_demand, 2),
            "frequency_hz": round(self.frequency.current_hz, 3),
            "losses_mw": round(self.get_losses(), 2),
        }
