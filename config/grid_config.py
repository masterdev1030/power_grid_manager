import json
import os


class GridConfig:
    """Loads grid topology and component specs from a JSON file."""

    def __init__(self, path):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Grid config not found: {path}")
        with open(path) as f:
            self._raw = json.load(f)

    @property
    def buses(self):
        return self._raw.get("buses", [])

    @property
    def lines(self):
        return self._raw.get("lines", [])

    @property
    def generators(self):
        return self._raw.get("generators", [])

    @property
    def storage_units(self):
        return self._raw.get("storage", [])

    @property
    def consumers(self):
        return self._raw.get("consumers", [])

    @property
    def metadata(self):
        return self._raw.get("metadata", {})

    def get_generator_specs(self, gen_id):
        for g in self.generators:
            if g["id"] == gen_id:
                return g
        return None

    def get_bus(self, bus_id):
        for b in self.buses:
            if b["id"] == bus_id:
                return b
        return None
