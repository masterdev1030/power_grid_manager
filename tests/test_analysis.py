import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from analysis.carbon_tracker import CarbonTracker
from analysis.efficiency_calculator import EfficiencyCalculator
from analysis.reliability_metrics import ReliabilityMetrics


class TestCarbonTracker(unittest.TestCase):
    def test_zero_emissions_renewables(self):
        from generators.solar_farm import SolarFarm
        s = SolarFarm("S1", "Test", 100)
        s.start()
        s.update_irradiance(500)

        tracker = CarbonTracker()
        tons = tracker.record([s], 1.0)
        self.assertEqual(tons, 0.0)

    def test_gas_emissions(self):
        from generators.natural_gas import NaturalGasPlant
        g = NaturalGasPlant("G1", "Test", 200)
        g.start()
        g.set_output(200)

        tracker = CarbonTracker()
        tons = tracker.record([g], 1.0)
        self.assertGreater(tons, 0)


class TestEfficiency(unittest.TestCase):
    def test_system_efficiency(self):
        calc = EfficiencyCalculator()
        calc.record_step(1000, 950, 50)
        eff = calc.system_efficiency()
        self.assertAlmostEqual(eff, 95.0)

    def test_load_factor(self):
        calc = EfficiencyCalculator()
        calc.record_step(100, 80, 5)
        calc.record_step(100, 100, 5)
        calc.record_step(100, 60, 5)
        self.assertAlmostEqual(calc.load_factor(), 80.0)


class TestReliability(unittest.TestCase):
    def test_saidi(self):
        rm = ReliabilityMetrics(total_customers=1000)
        rm.record_interruption(100, 2.0)
        # 100 * 2h * 60min / 1000 = 12 min
        self.assertAlmostEqual(rm.saidi, 12.0)

    def test_saifi(self):
        rm = ReliabilityMetrics(total_customers=1000)
        rm.record_interruption(100, 1.0)
        rm.record_interruption(200, 1.0)
        self.assertAlmostEqual(rm.saifi, 0.3)


if __name__ == "__main__":
    unittest.main()
