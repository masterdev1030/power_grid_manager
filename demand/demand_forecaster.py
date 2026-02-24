import numpy as np
import logging

log = logging.getLogger(__name__)


class DemandForecaster:
    def __init__(self, history_hours=168):
        self._history = []
        self._max_history = history_hours

    def record(self, hour, demand_mw):
        self._history.append((hour, demand_mw))
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]

    def forecast_next(self, hours_ahead=24, current_hour=0):
        if len(self._history) < 24:
            return self._naive_forecast(hours_ahead, current_hour)
        return self._moving_avg_forecast(hours_ahead, current_hour)

    def _naive_forecast(self, hours_ahead, current_hour):
        if not self._history:
            return [0.0] * hours_ahead
        avg = np.mean([d for _, d in self._history])
        return [avg] * hours_ahead

    def _moving_avg_forecast(self, hours_ahead, current_hour):
        demands = np.array([d for _, d in self._history])
        daily_pattern = np.zeros(24)
        counts = np.zeros(24)

        for hour, demand in self._history:
            h = int(hour) % 24
            daily_pattern[h] += demand
            counts[h] += 1

        for i in range(24):
            if counts[i] > 0:
                daily_pattern[i] /= counts[i]

        # apply a small trend from recent data
        recent = demands[-24:] if len(demands) >= 24 else demands
        older = demands[-48:-24] if len(demands) >= 48 else demands[:len(demands)//2]
        if len(older) > 0:
            trend = (np.mean(recent) - np.mean(older)) / np.mean(older) if np.mean(older) != 0 else 0
        else:
            trend = 0

        forecast = []
        for i in range(hours_ahead):
            h = int(current_hour + i) % 24
            val = daily_pattern[h] * (1 + trend * 0.1)
            forecast.append(max(0, val))

        return forecast

    @property
    def history_length(self):
        return len(self._history)

    def clear(self):
        self._history.clear()
