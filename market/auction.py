import logging

log = logging.getLogger(__name__)


class Bid:
    def __init__(self, gen_id, price_per_mwh, quantity_mw):
        self.gen_id = gen_id
        self.price = price_per_mwh
        self.quantity = quantity_mw
        self.accepted_mw = 0.0

    def __repr__(self):
        return f"Bid({self.gen_id}, ${self.price}/MWh, {self.quantity}MW)"


class Auction:
    """
    Simple merit-order auction. Sort bids by price, accept cheapest first
    until demand is met. Clearing price = last accepted bid's price.
    """

    def __init__(self):
        self._rounds = []

    def clear(self, bids, demand_mw):
        sorted_bids = sorted(bids, key=lambda b: b.price)
        remaining = demand_mw
        accepted = []
        clearing_price = 0.0

        for bid in sorted_bids:
            if remaining <= 0:
                break
            accept = min(bid.quantity, remaining)
            bid.accepted_mw = accept
            remaining -= accept
            accepted.append(bid)
            clearing_price = bid.price

        result = {
            "demand_mw": demand_mw,
            "cleared_mw": demand_mw - remaining,
            "clearing_price": clearing_price,
            "accepted_bids": len(accepted),
            "unmet_mw": max(0, remaining),
        }
        self._rounds.append(result)
        return result, accepted

    @property
    def rounds(self):
        return list(self._rounds)

    @property
    def last_clearing_price(self):
        if not self._rounds:
            return 0.0
        return self._rounds[-1]["clearing_price"]
