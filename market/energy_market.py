import logging
from .pricing_engine import PricingEngine
from .auction import Auction, Bid
from .contracts import ContractBook

log = logging.getLogger(__name__)


class EnergyMarket:
    def __init__(self):
        self.pricing = PricingEngine()
        self.auction = Auction()
        self.contracts = ContractBook()
        self._settlement_log = []

    def run_auction(self, generators, demand_mw):
        bids = []
        for gen in generators:
            if gen.is_online and gen.current_output > 0:
                bids.append(Bid(gen.id, gen.marginal_cost(), gen.current_output))

        result, accepted = self.auction.clear(bids, demand_mw)

        self._settlement_log.append({
            "demand_mw": demand_mw,
            "clearing_price": result["clearing_price"],
            "cleared_mw": result["cleared_mw"],
        })

        return result

    def get_current_price(self, generators, total_load, total_capacity):
        online = [g for g in generators if g.is_online and g.current_output > 0]
        return self.pricing.calculate_lmp(online, total_load, total_capacity)

    @property
    def settlement_log(self):
        return list(self._settlement_log)

    def hourly_revenue(self, gen, price):
        return gen.current_output * price

    def tick(self, dt_hours):
        self.contracts.tick_all(dt_hours)
