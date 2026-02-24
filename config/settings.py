import json
import os

_DEFAULT = {
    "grid_frequency_hz": 60.0,
    "voltage_base_kv": 230.0,
    "power_base_mva": 100.0,
    "simulation_step_minutes": 15,
    "max_line_loading_pct": 95.0,
    "min_frequency_hz": 59.5,
    "max_frequency_hz": 60.5,
    "carbon_price_per_ton": 45.0,
    "reserve_margin_pct": 15.0,
    "data_dir": "data",
    "output_dir": "output",
}


class Settings:
    _instance = None

    def __init__(self, config_path=None):
        self._values = dict(_DEFAULT)
        if config_path and os.path.exists(config_path):
            with open(config_path) as f:
                overrides = json.load(f)
            self._values.update(overrides)

    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def load(cls, path):
        cls._instance = cls(path)
        return cls._instance

    def __getattr__(self, name):
        if name.startswith("_"):
            return super().__getattribute__(name)
        try:
            return self._values[name]
        except KeyError:
            raise AttributeError(f"No setting '{name}'")

    def as_dict(self):
        return dict(self._values)
