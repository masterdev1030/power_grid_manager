import math


class TransmissionLine:
    def __init__(self, line_id, from_bus, to_bus, reactance_pu,
                 resistance_pu=0.0, rating_mw=200.0, length_km=0.0):
        self.id = line_id
        self.from_bus = from_bus
        self.to_bus = to_bus
        self.x = reactance_pu
        self.r = resistance_pu
        self.rating_mw = rating_mw
        self.length_km = length_km
        self.in_service = True

        self._flow_mw = 0.0
        self._losses_mw = 0.0

    @property
    def impedance(self):
        return complex(self.r, self.x)

    @property
    def flow_mw(self):
        return self._flow_mw

    @property
    def loading_pct(self):
        if self.rating_mw <= 0:
            return 0.0
        return abs(self._flow_mw) / self.rating_mw * 100.0

    @property
    def losses_mw(self):
        return self._losses_mw

    @property
    def is_overloaded(self):
        return self.loading_pct > 100.0

    def compute_flow(self, angle_from_deg, angle_to_deg, base_mva=100.0):
        if not self.in_service:
            self._flow_mw = 0.0
            self._losses_mw = 0.0
            return 0.0

        angle_diff = math.radians(angle_from_deg - angle_to_deg)
        # DC power flow approximation: P = (theta_i - theta_j) / x
        self._flow_mw = (angle_diff / self.x) * base_mva
        self._losses_mw = self.r * (self._flow_mw / base_mva) ** 2 * base_mva
        return self._flow_mw

    def trip(self):
        self.in_service = False
        self._flow_mw = 0.0

    def restore(self):
        self.in_service = True

    def __repr__(self):
        return f"Line({self.id}: {self.from_bus}->{self.to_bus}, {self.rating_mw}MW)"
