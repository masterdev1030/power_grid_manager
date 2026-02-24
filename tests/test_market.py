import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from market.auction import Auction, Bid
from market.pricing_engine import PricingEngine
from market.contracts import ContractBook


class TestAuction(unittest.TestCase):
    def test_merit_order(self):
        auction = Auction()
        bids = [
            Bid("G1", 30, 100),
            Bid("G2", 10, 100),
            Bid("G3", 50, 100),
        ]
        result, accepted = auction.clear(bids, 180)
        # cheapest should fill first
        self.assertEqual(result["clearing_price"], 30)
        self.assertAlmostEqual(result["cleared_mw"], 180)

    def test_excess_supply(self):
        auction = Auction()
        bids = [Bid("G1", 20, 500)]
        result, _ = auction.clear(bids, 200)
        self.assertEqual(result["unmet_mw"], 0)

    def test_deficit(self):
        auction = Auction()
        bids = [Bid("G1", 20, 50)]
        result, _ = auction.clear(bids, 100)
        self.assertEqual(result["unmet_mw"], 50)


class TestPricing(unittest.TestCase):
    def test_scarcity_pricing(self):
        from generators.natural_gas import NaturalGasPlant
        g = NaturalGasPlant("G1", "Test", 100, plant_type="peaker")
        g.start()
        g.set_output(95)

        engine = PricingEngine()
        # tight supply: 100MW capacity, 97MW load
        price_tight = engine.calculate_lmp([g], 97, 100)
        # loose supply
        price_loose = engine.calculate_lmp([g], 50, 100)
        self.assertGreater(price_tight, price_loose)


class TestContracts(unittest.TestCase):
    def test_contract_lifecycle(self):
        book = ContractBook()
        c = book.add("seller1", "buyer1", 50, 35.0, 24)
        self.assertTrue(c.active)

        book.tick_all(20)
        self.assertTrue(c.active)

        book.tick_all(5)
        self.assertFalse(c.active)


if __name__ == "__main__":
    unittest.main()
