from abc import ABC, abstractmethod


class BaseGenerator(ABC):
    def __init__(self, gen_id, name, capacity_mw, min_output_mw=0.0,
                 ramp_rate_mw_per_min=None, fuel_type="unknown"):
        self.id = gen_id
        self.name = name
        self.capacity_mw = capacity_mw
        self.min_output_mw = min_output_mw
        self.ramp_rate = ramp_rate_mw_per_min or capacity_mw * 0.1
        self.fuel_type = fuel_type

        self._output_mw = 0.0
        self._online = False
        self._hours_running = 0
        self._total_energy_mwh = 0.0

    @property
    def current_output(self):
        return self._output_mw if self._online else 0.0

    @property
    def is_online(self):
        return self._online

    def start(self):
        self._online = True
        self._output_mw = self.min_output_mw

    def stop(self):
        self._online = False
        self._output_mw = 0.0

    def set_output(self, mw):
        if not self._online:
            return
        self._output_mw = max(self.min_output_mw, min(mw, self.capacity_mw))

    @abstractmethod
    def marginal_cost(self):
        """$/MWh at current output level"""
        pass

    @abstractmethod
    def emission_factor(self):
        """tons CO2 per MWh"""
        pass

    def tick(self, dt_hours):
        if self._online:
            self._hours_running += dt_hours
            self._total_energy_mwh += self._output_mw * dt_hours

    @property
    def total_energy_mwh(self):
        return self._total_energy_mwh

    def __repr__(self):
        status = "ON" if self._online else "OFF"
        return f"{self.__class__.__name__}({self.id}, {self._output_mw:.1f}/{self.capacity_mw}MW, {status})"
