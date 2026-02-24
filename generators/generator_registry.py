from .solar_farm import SolarFarm
from .wind_turbine import WindTurbine
from .natural_gas import NaturalGasPlant
from .hydroelectric import HydroelectricPlant

_TYPES = {
    "solar": SolarFarm,
    "wind": WindTurbine,
    "natural_gas": NaturalGasPlant,
    "gas": NaturalGasPlant,
    "hydro": HydroelectricPlant,
    "hydroelectric": HydroelectricPlant,
}


class GeneratorRegistry:
    def __init__(self):
        self._generators = {}

    def create(self, gen_type, **kwargs):
        cls = _TYPES.get(gen_type.lower())
        if cls is None:
            raise ValueError(f"Unknown generator type: {gen_type}. "
                             f"Available: {list(_TYPES.keys())}")
        gen = cls(**kwargs)
        self._generators[gen.id] = gen
        return gen

    def get(self, gen_id):
        return self._generators.get(gen_id)

    def all(self):
        return list(self._generators.values())

    def by_type(self, fuel_type):
        return [g for g in self._generators.values() if g.fuel_type == fuel_type]

    def online(self):
        return [g for g in self._generators.values() if g.is_online]

    def total_capacity(self):
        return sum(g.capacity_mw for g in self._generators.values())

    def total_output(self):
        return sum(g.current_output for g in self._generators.values())

    @staticmethod
    def available_types():
        return list(_TYPES.keys())
