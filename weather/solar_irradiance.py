import math
import random


class SolarIrradianceModel:
    """
    Simplified solar irradiance based on hour of day and cloud cover.
    Peak ~1000 W/m² at solar noon on a clear day.
    """

    def __init__(self, latitude=35.0, day_of_year=172):
        self.latitude = latitude
        self.day_of_year = day_of_year

    def clear_sky_irradiance(self, hour):
        # solar declination
        decl = 23.45 * math.sin(math.radians(360 / 365 * (self.day_of_year - 81)))
        # hour angle (solar noon = 0)
        ha = (hour - 12) * 15
        lat_r = math.radians(self.latitude)
        decl_r = math.radians(decl)
        ha_r = math.radians(ha)

        sin_alt = (math.sin(lat_r) * math.sin(decl_r) +
                   math.cos(lat_r) * math.cos(decl_r) * math.cos(ha_r))

        if sin_alt <= 0:
            return 0.0

        # atmosphere attenuation
        alt_deg = math.degrees(math.asin(sin_alt))
        am = 1.0 / (sin_alt + 0.50572 * (6.07995 + alt_deg) ** -1.6364)
        irr = 1361 * 0.7 ** (am ** 0.678)

        return max(0.0, irr)

    def get_irradiance(self, hour, cloud_cover_pct=0):
        clear = self.clear_sky_irradiance(hour)
        cloud_factor = 1.0 - (cloud_cover_pct / 100.0) * 0.75
        # add a tiny random fluctuation
        noise = random.gauss(1.0, 0.02)
        return max(0.0, clear * cloud_factor * noise)
