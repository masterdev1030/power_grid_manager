class PricingEngine:
    """
    Locational marginal pricing (simplified).
    Price = marginal cost of the most expensive dispatched generator
    + scarcity adder when reserve margin is tight.
    """

    SCARCITY_THRESHOLD_PCT = 5.0
    PRICE_CAP = 9000.0  # $/MWh FERC-style cap

    def __init__(self):
        self._price_history = []

    def calculate_lmp(self, dispatched_generators, total_load_mw, total_capacity_mw):
        if not dispatched_generators:
            return 0.0

        marginal = max(g.marginal_cost() for g in dispatched_generators)

        reserve_margin = ((total_capacity_mw - total_load_mw) /
                          total_capacity_mw * 100) if total_capacity_mw > 0 else 0

        scarcity = 0.0
        if reserve_margin < self.SCARCITY_THRESHOLD_PCT:
            # exponential scarcity pricing as reserves drop
            scarcity = marginal * (self.SCARCITY_THRESHOLD_PCT - reserve_margin) ** 2

        price = min(marginal + scarcity, self.PRICE_CAP)
        self._price_history.append(price)
        return round(price, 2)

    @property
    def history(self):
        return list(self._price_history)

    @property
    def avg_price(self):
        if not self._price_history:
            return 0.0
        return sum(self._price_history) / len(self._price_history)

    @property
    def peak_price(self):
        return max(self._price_history) if self._price_history else 0.0
