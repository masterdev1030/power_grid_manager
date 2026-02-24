import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from core.bus import Bus
from core.transmission_line import TransmissionLine
from core.grid import Grid
from core.power_flow import PowerFlowSolver


class TestBus(unittest.TestCase):
    def test_create(self):
        b = Bus("B1", "Test Bus", Bus.PQ)
        self.assertEqual(b.id, "B1")
        self.assertEqual(b.bus_type, "pq")
        self.assertAlmostEqual(b.voltage_pu, 1.0)

    def test_net_power(self):
        b = Bus("B1", "Test", Bus.PQ)
        b.p_gen = 100
        b.p_load = 60
        self.assertAlmostEqual(b.net_power, 40)


class TestTransmissionLine(unittest.TestCase):
    def test_flow_computation(self):
        line = TransmissionLine("L1", "A", "B", 0.1, 0.01, 200)
        flow = line.compute_flow(5.0, 0.0, 100)
        self.assertNotEqual(flow, 0)
        self.assertTrue(line.loading_pct >= 0)

    def test_trip(self):
        line = TransmissionLine("L1", "A", "B", 0.1)
        line.trip()
        self.assertFalse(line.in_service)
        flow = line.compute_flow(10, 0)
        self.assertEqual(flow, 0)

    def test_restore(self):
        line = TransmissionLine("L1", "A", "B", 0.1)
        line.trip()
        line.restore()
        self.assertTrue(line.in_service)


class TestGrid(unittest.TestCase):
    def test_add_bus(self):
        g = Grid("test")
        g.add_bus(Bus("B1", "Bus1", Bus.SLACK))
        self.assertIn("B1", g.buses)

    def test_add_line(self):
        g = Grid("test")
        g.add_line(TransmissionLine("L1", "B1", "B2", 0.1))
        self.assertIn("L1", g.lines)


class TestPowerFlow(unittest.TestCase):
    def test_two_bus(self):
        from generators.natural_gas import NaturalGasPlant
        from demand.consumer import Consumer

        b1 = Bus("B1", "Slack", Bus.SLACK)
        b2 = Bus("B2", "Load", Bus.PQ)

        gen = NaturalGasPlant("G1", "Gen", 200)
        gen.start()
        gen.set_output(100)
        b1.attach_generator(gen)

        load = Consumer("C1", "Load", 100)
        load.set_demand(80)
        b2.attach_load(load)

        line = TransmissionLine("L1", "B1", "B2", 0.1)

        solver = PowerFlowSolver([b1, b2], [line])
        ok = solver.solve()
        self.assertTrue(ok)
        self.assertNotEqual(b2.angle_deg, 0)


if __name__ == "__main__":
    unittest.main()
