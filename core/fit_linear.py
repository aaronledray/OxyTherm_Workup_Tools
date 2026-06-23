# core/fit_linear.py
import numpy as np

def fit_linear_background(time: np.ndarray, oxygen: np.ndarray, start: float, end: float) -> tuple[float, float]:
    """
    Fits a straight line to [O₂] vs time in the interval [start, end].
    Returns slope (μM/s) and intercept.
    """
    mask = (time >= start) & (time <= end)
    x = time[mask]
    y = oxygen[mask]

    if len(x) < 2:
        raise ValueError("Not enough points in background interval to fit.")

    m, b = np.polyfit(x, y, 1)
    return m, b
