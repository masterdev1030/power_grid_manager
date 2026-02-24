import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from demand.consumer import Consumer
from demand.load_profile import LoadProfile
from demand.demand_forecaster import DemandForecaster


class TestConsumer(unittest.TestCase):
    def test_set_demand(self):
        c = Consumer("C1", "Test", 100)
        c.set_demand(80)
        self.assertEqual(c.current_demand, 80)

    def test_demand_capped_at_peak(self):
        c = Consumer("C1", "Test", 100)
        c.set_demand(150)
        self.assertEqual(c.current_demand, 100)

    def test_curtailment(self):
        c = Consumer("C1", "Test", 100)
        c.set_demand(100)
        reduction = c.curtail(20)
        self.assertAlmostEqual(reduction, 20)
        self.assertAlmostEqual(c.current_demand, 80)


class TestLoadProfile(unittest.TestCase):
    def test_residential_shape(self):
        p = LoadProfile("residential")
        night = p.get_factor(3)
        evening = p.get_factor(18)
        self.assertGreater(evening, night)

    def test_get_demand(self):
        p = LoadProfile("commercial")
        d = p.get_demand(12, 500)
        self.assertGreater(d, 0)
        self.assertLessEqual(d, 500)


class TestForecaster(unittest.TestCase):
    def test_naive_forecast(self):
        f = DemandForecaster()
        for i in range(10):
            f.record(i, 100 + i)
        result = f.forecast_next(5)
        self.assertEqual(len(result), 5)
        self.assertTrue(all(v > 0 for v in result))


if __name__ == "__main__":
    unittest.main()
