MW = "MW"
MWh = "MWh"
kV = "kV"

_BASE_MVA = 100.0
_BASE_KV = 230.0


def per_unit(value_mw, base_mva=None):
    base = base_mva or _BASE_MVA
    return value_mw / base


def from_per_unit(pu, base_mva=None):
    base = base_mva or _BASE_MVA
    return pu * base


def mw_to_gwh(mw, hours):
    return (mw * hours) / 1000.0


def tons_co2(mwh, emission_factor):
    return mwh * emission_factor


def capacity_factor(actual_mwh, max_mw, hours):
    if max_mw <= 0 or hours <= 0:
        return 0.0
    return actual_mwh / (max_mw * hours)
