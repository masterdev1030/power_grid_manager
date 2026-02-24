import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from generators.solar_farm import SolarFarm
from generators.wind_turbine import WindTurbine
from generators.natural_gas import NaturalGasPlant
from generators.hydroelectric import HydroelectricPlant
from generators.generator_registry import GeneratorRegistry


class TestSolarFarm(unittest.TestCase):
    def test_no_output_at_night(self):
        s = SolarFarm("S1", "Test Solar", 100)
        s.start()
        s.update_irradiance(0)
        self.assertEqual(s.current_output, 0)

    def test_output_with_sun(self):
        s = SolarFarm("S1", "Test Solar", 100)
        s.start()
        s.update_irradiance(800)
        self.assertGreater(s.current_output, 0)

    def test_zero_marginal_cost(self):
        s = SolarFarm("S1", "Test", 100)
        self.assertEqual(s.marginal_cost(), 0)


class TestWindTurbine(unittest.TestCase):
    def test_below_cut_in(self):
        w = WindTurbine("W1", "Test Wind", 50)
        w.start()
        w.update_wind(2.0)
        self.assertEqual(w.current_output, 0)

    def test_at_rated(self):
        w = WindTurbine("W1", "Test Wind", 50)
        w.start()
        w.update_wind(15.0)
        self.assertAlmostEqual(w.current_output, 50)

    def test_above_cutout(self):
        w = WindTurbine("W1", "Test Wind", 50)
        w.start()
        w.update_wind(30.0)
        self.assertEqual(w.current_output, 0)


class TestGasPlant(unittest.TestCase):
    def test_marginal_cost(self):
        g = NaturalGasPlant("G1", "Test CCGT", 400)
        cost = g.marginal_cost()
        self.assertGreater(cost, 0)

    def test_min_output(self):
        g = NaturalGasPlant("G1", "Test CCGT", 400, plant_type="ccgt")
        g.start()
        self.assertGreater(g.current_output, 0)

    def test_efficiency(self):
        g = NaturalGasPlant("G1", "Test", 400)
        self.assertGreater(g.efficiency_pct, 30)
        self.assertLess(g.efficiency_pct, 70)


class TestHydro(unittest.TestCase):
    def test_reservoir_depletion(self):
        h = HydroelectricPlant("H1", "Test Hydro", 200, reservoir_gwh=1.0)
        h.start()
        h.set_output(200)
        h.tick(1.0)
        self.assertLess(h.reservoir_gwh, 1.0)


class TestRegistry(unittest.TestCase):
    def test_create(self):
        reg = GeneratorRegistry()
        gen = reg.create("solar", gen_id="S1", name="Test", capacity_mw=50)
        self.assertIsInstance(gen, SolarFarm)
        self.assertEqual(reg.get("S1").id, "S1")

    def test_unknown_type(self):
        reg = GeneratorRegistry()
        with self.assertRaises(ValueError):
            reg.create("fusion", gen_id="X1", name="X", capacity_mw=1000)


if __name__ == "__main__":
    unittest.main()
