import random
from .solar_irradiance import SolarIrradianceModel
from .wind_forecast import WindForecast


class WeatherService:
    def __init__(self, latitude=35.0, day_of_year=172,
                 base_wind_ms=8.0, base_cloud_pct=20):
        self.solar = SolarIrradianceModel(latitude, day_of_year)
        self.wind = WindForecast(base_wind_ms)
        self.base_cloud_pct = base_cloud_pct
        self._temperature_c = 25.0

    def get_conditions(self, hour):
        cloud = self._cloud_cover(hour)
        return {
            "hour": hour,
            "irradiance_w_m2": self.solar.get_irradiance(hour, cloud),
            "wind_speed_ms": self.wind.get_speed(hour),
            "cloud_cover_pct": cloud,
            "temperature_c": self._get_temp(hour),
        }

    def _cloud_cover(self, hour):
        # clouds tend to build in the afternoon
        base = self.base_cloud_pct
        afternoon_boost = max(0, 10 * (1 - abs(hour - 14) / 8))
        noise = random.gauss(0, 5)
        return max(0, min(100, base + afternoon_boost + noise))

    def _get_temp(self, hour):
        # simple diurnal temperature curve
        import math
        daily_range = 12
        avg = self._temperature_c
        return avg + (daily_range / 2) * math.sin(math.radians((hour - 6) * 15))

    def set_day(self, day_of_year):
        self.solar.day_of_year = day_of_year
        self.wind.reset_cache()

    def get_forecast(self, start_hour, hours_ahead=24):
        return [self.get_conditions(start_hour + h) for h in range(hours_ahead)]
