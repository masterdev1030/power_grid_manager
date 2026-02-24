class Bus:
    SLACK = "slack"
    PV = "pv"
    PQ = "pq"

    def __init__(self, bus_id, name, bus_type=None, voltage_pu=1.0, zone=None):
        self.id = bus_id
        self.name = name
        self.bus_type = bus_type or self.PQ
        self.voltage_pu = voltage_pu
        self.angle_deg = 0.0
        self.zone = zone

        self.p_gen = 0.0
        self.q_gen = 0.0
        self.p_load = 0.0
        self.q_load = 0.0

        self._generators = []
        self._loads = []

    @property
    def net_power(self):
        return self.p_gen - self.p_load

    def attach_generator(self, gen):
        self._generators.append(gen)

    def attach_load(self, load):
        self._loads.append(load)

    @property
    def generators(self):
        return list(self._generators)

    @property
    def loads(self):
        return list(self._loads)

    def update_injections(self):
        self.p_gen = sum(g.current_output for g in self._generators)
        self.q_gen = sum(getattr(g, "q_output", 0.0) for g in self._generators)
        self.p_load = sum(l.current_demand for l in self._loads)
        self.q_load = sum(getattr(l, "q_demand", 0.0) for l in self._loads)

    def __repr__(self):
        return f"Bus({self.id}, {self.name}, {self.bus_type})"
