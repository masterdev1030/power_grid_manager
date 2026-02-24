import numpy as np


def clamp(val, lo, hi):
    return max(lo, min(hi, val))


def lerp(a, b, t):
    return a + (b - a) * t


def moving_average(data, window):
    if len(data) < window:
        return data[:]
    kernel = np.ones(window) / window
    return np.convolve(data, kernel, mode="valid").tolist()


def rms(values):
    if not values:
        return 0.0
    arr = np.array(values)
    return float(np.sqrt(np.mean(arr ** 2)))


def weighted_avg(values, weights):
    if not values:
        return 0.0
    v = np.array(values)
    w = np.array(weights)
    return float(np.average(v, weights=w))


def pct_change(old, new):
    if old == 0:
        return 0.0
    return ((new - old) / abs(old)) * 100.0
