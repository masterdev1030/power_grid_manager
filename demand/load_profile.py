import math
import csv
import os


# typical normalized 24-hour load shapes (fraction of peak)
_RESIDENTIAL = [
    0.55, 0.50, 0.47, 0.45, 0.45, 0.50,
    0.62, 0.75, 0.80, 0.78, 0.75, 0.73,
    0.72, 0.74, 0.78, 0.82, 0.90, 0.98,
    1.00, 0.95, 0.88, 0.78, 0.68, 0.60,
]

_COMMERCIAL = [
    0.30, 0.28, 0.27, 0.27, 0.28, 0.35,
    0.50, 0.72, 0.88, 0.95, 0.98, 1.00,
    0.97, 0.98, 0.99, 0.97, 0.92, 0.80,
    0.60, 0.45, 0.38, 0.35, 0.33, 0.31,
]

_INDUSTRIAL = [
    0.80, 0.80, 0.80, 0.82, 0.85, 0.88,
    0.92, 0.95, 0.98, 1.00, 1.00, 0.98,
    0.95, 0.97, 0.99, 1.00, 0.98, 0.95,
    0.90, 0.88, 0.85, 0.83, 0.82, 0.80,
]

_PROFILES = {
    "residential": _RESIDENTIAL,
    "commercial": _COMMERCIAL,
    "industrial": _INDUSTRIAL,
}


class LoadProfile:
    def __init__(self, category="residential", custom_profile=None):
        if custom_profile:
            self._profile = list(custom_profile)
        else:
            self._profile = _PROFILES.get(category, _RESIDENTIAL)
        self.category = category

    def get_factor(self, hour):
        """Returns load factor (0-1) for a given hour (fractional ok)."""
        h = hour % 24
        idx = int(h)
        frac = h - idx
        curr = self._profile[idx % 24]
        nxt = self._profile[(idx + 1) % 24]
        return curr + (nxt - curr) * frac

    def get_demand(self, hour, peak_mw):
        return self.get_factor(hour) * peak_mw

    @classmethod
    def from_csv(cls, path):
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        values = []
        with open(path, newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                if row and row[0].replace(".", "").replace("-", "").isdigit():
                    values.append(float(row[-1]))
        if len(values) < 24:
            raise ValueError(f"Need 24 values, got {len(values)}")
        return cls(custom_profile=values[:24])

    @staticmethod
    def available_categories():
        return list(_PROFILES.keys())
