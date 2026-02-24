import math
import random


class WindForecast:
    def __init__(self, base_speed_ms=8.0, variability=0.3):
        self.base_speed = base_speed_ms
        self.variability = variability
        self._hour_cache = {}

    def get_speed(self, hour):
        """Wind speed at a given hour. Loosely models diurnal wind patterns."""
        h = round(hour, 2)
        if h in self._hour_cache:
            return self._hour_cache[h]

        # wind tends to pick up in late afternoon, drop at night
        diurnal = 1.0 + 0.15 * math.sin(math.radians((hour - 6) * 15))

        gust = random.gauss(0, self.variability * self.base_speed)
        speed = max(0, self.base_speed * diurnal + gust)

        self._hour_cache[h] = speed
        return speed

    def get_forecast(self, start_hour, hours_ahead=24):
        speeds = []
        for i in range(hours_ahead):
            s = self.get_speed(start_hour + i)
            speeds.append(round(s, 2))
        return speeds

    def adjust_for_height(self, speed_at_10m, target_height_m, roughness=0.15):
        """Wind shear power law: v2 = v1 * (h2/h1)^alpha"""
        if target_height_m <= 10:
            return speed_at_10m
        return speed_at_10m * (target_height_m / 10.0) ** roughness

    def reset_cache(self):
        self._hour_cache.clear()
