import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from simulation.simulator import Simulator


class TestSimulator(unittest.TestCase):
    def test_short_run(self):
        sim = Simulator(hours=2, step_minutes=60)
        sim.setup()
        results = sim.run()

        self.assertIn("generation_history", results)
        self.assertIn("summary", results)
        self.assertEqual(len(results["generation_history"]), 2)

    def test_results_have_prices(self):
        sim = Simulator(hours=4, step_minutes=60)
        sim.setup()
        results = sim.run()
        self.assertEqual(len(results["prices"]), 4)
        self.assertTrue(all(p >= 0 for p in results["prices"]))

    def test_renewable_pct(self):
        sim = Simulator(hours=6, step_minutes=60)
        sim.setup()
        results = sim.run()
        summary = results["summary"]
        self.assertIn("renewable_pct", summary)
        self.assertGreaterEqual(summary["renewable_pct"], 0)
        self.assertLessEqual(summary["renewable_pct"], 100)


if __name__ == "__main__":
    unittest.main()
