import numpy as np
from scipy.optimize import curve_fit






# def first_order_model(t, A0, k):
#     return A0 * np.exp(-k * t)




# def fit_k1_first_order(time, signal, start2, end2):
#     """Fit a first-order exponential decay to region s2–e2."""
#     mask = (time >= start2) & (time <= end2)
#     x = time[mask]
#     y = signal[mask]

#     if len(x) < 3:
#         raise ValueError("Insufficient points in fit window for first-order fit.")

#     A0_guess = y[0]
#     k_guess = 0.01

#     popt, _ = curve_fit(first_order_model, x, y, p0=(A0_guess, k_guess))
#     A0_fit, k_fit = popt

#     y_fit = first_order_model(x, *popt)
#     residuals = y - y_fit
#     r_squared = 1 - np.sum(residuals**2) / np.sum((y - np.mean(y))**2)

#     rate = -A0_fit * k_fit  # instantaneous rate at t=0
#     return {
#         "rate": rate,
#         "A0": A0_fit,
#         "k": k_fit,
#         "r_squared": r_squared,
#         "fit_x": x,
#         "fit_y": y_fit
#     }


from scipy.optimize import curve_fit
import numpy as np

def first_order_model(t, A0, k):
    return A0 * np.exp(-k * t)


def fit_k1_first_order(t, O2, s2, e2):
    """
    Fit a first-order decay to catalytic region s2 to e2.

    Parameters:
        t (np.ndarray): Time array.
        O2 (np.ndarray): O2 values.
        s2 (float): Start of catalytic window.
        e2 (float): End of catalytic window.

    Returns:
        dict with fitted rate, A0, k, r_squared, and fit_x/y
    """
    if e2 <= s2:
        raise ValueError(f"e2 ({e2}) must be after s2 ({s2})")

    mask = (t >= s2) & (t <= e2)
    if not np.any(mask):
        raise ValueError(f"No data points between s2={s2} and e2={e2} for first-order fit")

    t_slice = t[mask]
    O2_slice = O2[mask]

    if len(t_slice) < 3:
        raise ValueError("Not enough data points to perform first-order fit")

    A0_guess = O2_slice[0]
    k_guess = 0.01

    popt, _ = curve_fit(first_order_model, t_slice, O2_slice, p0=(A0_guess, k_guess))
    A0_fit, k_fit = popt
    y_fit = first_order_model(t_slice, *popt)

    residuals = O2_slice - y_fit
    ss_res = np.sum(residuals**2)
    ss_tot = np.sum((O2_slice - np.mean(O2_slice))**2)
    r_squared = 1 - ss_res / ss_tot

    rate = -A0_fit * k_fit  # Instantaneous rate at t=0

    print(f"[DEBUG] fit_k1_first_order: rate = {rate:.4f}, k = {k_fit:.4f}, R² = {r_squared:.4f}, points = {len(t_slice)}")

    return {
        "rate": rate,
        "A0": A0_fit,
        "k": k_fit,
        "r_squared": r_squared,
        "fit_x": t_slice,
        "fit_y": y_fit
    }
