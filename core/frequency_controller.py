import logging

log = logging.getLogger(__name__)


class FrequencyController:
    """
    Simplified frequency response model.
    Tracks generation-load imbalance and calculates frequency deviation.
    Real grids use governor droop + AGC — we approximate that here.
    """

    NOMINAL_HZ = 60.0
    # system inertia constant in seconds (typical for large grids: 3-6s)
    H_SYSTEM = 5.0
    # governor droop in per-unit (typically 4-5%)
    DROOP = 0.05

    def __init__(self, nominal_hz=None):
        self.nominal = nominal_hz or self.NOMINAL_HZ
        self.current_hz = self.nominal
        self._history = []

    def update(self, total_gen_mw, total_load_mw, total_capacity_mw):
        if total_capacity_mw <= 0:
            return self.current_hz

        imbalance_pu = (total_gen_mw - total_load_mw) / total_capacity_mw

        # steady-state frequency deviation from droop response
        # clamp the imbalance to avoid unrealistic swings in a dispatch sim
        delta_f = (imbalance_pu / self.DROOP) * self.nominal
        self.current_hz = self.nominal + delta_f * 0.005

        self._history.append(self.current_hz)

        if self.current_hz < 59.0 or self.current_hz > 61.0:
            log.warning(f"Frequency out of bounds: {self.current_hz:.3f} Hz")

        return self.current_hz

    @property
    def deviation(self):
        return self.current_hz - self.nominal

    @property
    def history(self):
        return list(self._history)

    def is_stable(self, threshold_hz=0.5):
        return abs(self.deviation) < threshold_hz
