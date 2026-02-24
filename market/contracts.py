from datetime import datetime


class Contract:
    def __init__(self, contract_id, seller_id, buyer_id, quantity_mw,
                 price_per_mwh, duration_hours):
        self.id = contract_id
        self.seller = seller_id
        self.buyer = buyer_id
        self.quantity_mw = quantity_mw
        self.price = price_per_mwh
        self.duration_hours = duration_hours
        self.hours_remaining = duration_hours
        self.active = True

    @property
    def total_value(self):
        return self.quantity_mw * self.price * self.duration_hours

    def tick(self, dt_hours):
        self.hours_remaining -= dt_hours
        if self.hours_remaining <= 0:
            self.active = False

    def __repr__(self):
        return f"Contract({self.id}, {self.quantity_mw}MW @ ${self.price})"


class ContractBook:
    def __init__(self):
        self._contracts = []
        self._next_id = 1

    def add(self, seller_id, buyer_id, quantity_mw, price, duration_hours):
        c = Contract(f"CTR-{self._next_id:04d}", seller_id, buyer_id,
                     quantity_mw, price, duration_hours)
        self._contracts.append(c)
        self._next_id += 1
        return c

    def active_contracts(self):
        return [c for c in self._contracts if c.active]

    def expired_contracts(self):
        return [c for c in self._contracts if not c.active]

    def tick_all(self, dt_hours):
        for c in self._contracts:
            if c.active:
                c.tick(dt_hours)

    def total_contracted_mw(self):
        return sum(c.quantity_mw for c in self.active_contracts())

    def total_revenue(self):
        return sum(c.total_value for c in self._contracts)
