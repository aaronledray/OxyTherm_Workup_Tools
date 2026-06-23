import numpy as np
from scipy.integrate import odeint
from scipy.optimize import curve_fit

def simulate_O2_curve(t, k1, k2, kmod, E0, O2_initial):
    def dO2_dt(O2, t_val):
        E1 = E0 * np.exp(-kmod * t_val)
        E2 = E0 - E1
        rate = k1 * E1 + k2 * E2
        return rate if O2 > 1e-6 else 0

    O2_sim = odeint(lambda O2, t_val: dO2_dt(O2, t_val), [O2_initial], t).flatten()
    return O2_sim



import numpy as np
from scipy.integrate import odeint

def simulate_O2_curve_absorbed(t, k1p, k2p, kmod, O2_initial):
    """
    Simulates [O₂](t) for absorbed catalyst-transition model.
    k1p and k2p are rate constants pre-multiplied by E₀.
    """
    def dO2_dt(O2, t_val):
        E1_frac = np.exp(-kmod * t_val)
        E2_frac = 1 - E1_frac
        rate = k1p * E1_frac + k2p * E2_frac
        return rate if O2 > 1e-6 else 0

    return odeint(lambda O2, t_val: dO2_dt(O2, t_val), [O2_initial], t).flatten()




def fit_catalyst_transition_model(time, oxygen, O2_initial, p0=None, bounds=None):
    """
    Fits O₂ vs time data using the absorbed form: 
        d[O₂]/dt = k1'·exp(-kmod·t) + k2'·(1 - exp(-kmod·t))

    Returns simulated O₂ and [k1', k2', kmod]
    """
    if p0 is None:
        p0 = [-5.0, -0.5, 0.05]
    if bounds is None:
        bounds = ([-3000, -100, 0.001], [0, 0, 0.613]) # upperbound is rightmost for kmod!, leftmost 3 is lowerbound

    def wrapped_model(t, k1p, k2p, kmod):
        return simulate_O2_curve_absorbed(t, k1p, k2p, kmod, O2_initial)

    popt, _ = curve_fit(wrapped_model, time, oxygen, p0=p0, bounds=bounds)
    best_fit = simulate_O2_curve_absorbed(time, *popt, O2_initial)
    return best_fit, popt










def fit_catalyst_transition_svd(t, O2):
    """
    Fit a two-component linear model using SVD:
        O2(t) ≈ a * f1(t) + b * f2(t), where f1 and f2 are linearly independent functions.
    For our catalytic case, this corresponds to:
        O2(t) ≈ a * (1 - t / T) + b * (t / T)  over the interval [0, T]
    The coefficients a and b define the linear segments' rates and intercepts.

    Returns simulated O2 and inferred slopes (k1, k2)
    """
    import numpy as np

    if len(t) != len(O2):
        raise ValueError("Time and O2 arrays must be of equal length")

    T = t[-1] - t[0]
    if T <= 0:
        raise ValueError("Time range must be positive")

    # Normalize time for basis construction
    t_norm = (t - t[0]) / T
    f1 = 1 - t_norm  # early-phase
    f2 = t_norm      # late-phase

    A = np.vstack([f1, f2]).T
    coeffs, residuals, rank, s = np.linalg.lstsq(A, O2, rcond=None)

    O2_fit = A @ coeffs
    slope1 = (coeffs[1] - coeffs[0]) / T
    slope2 = (coeffs[1] - coeffs[0]) / T

    return O2_fit, slope1, slope2


def simulate_from_svd_segments(t_range, k1, k2, split_t, O2_initial):
    """
    Generate two line segments using k1 and k2 slopes anchored to actual O₂ data.

    Parameters:
        t_range (np.ndarray): Time values for the catalytic region.
        k1 (float): Slope before the split point.
        k2 (float): Slope after the split point.
        split_t (float): Time of the transition from k1 to k2.
        O2_initial (float): Starting O₂ concentration.

    Returns:
        list of (x, y) tuples: one for each segment.
    """
    t1 = t_range[t_range <= split_t]
    t2 = t_range[t_range > split_t]

    if len(t1) == 0 or len(t2) == 0:
        return []

    # First segment starts at actual O₂ value
    y1 = k1 * (t1 - t1[0]) + O2_initial

    # Second segment starts where first ends
    y2 = k2 * (t2 - t2[0]) + y1[-1]

    return [(t1, y1), (t2, y2)]





def estimate_k2p(t_fit, O2_fit, tail_fraction=0.3):
    n_tail = int(len(t_fit) * tail_fraction)
    t_tail = t_fit[-n_tail:]
    O_tail = O2_fit[-n_tail:]
    slope, intercept = np.polyfit(t_tail, O_tail, 1)
    return slope  # μM/s


def isolate_k1_component(t_fit, O2_fit, k2p, E0, split_t):
    E1 = E0 * np.exp(-0.1 * (t_fit - split_t))  # choose a guessed kmod
    E2 = E0 - E1
    # Subtract k₂ component
    residual = O2_fit - (k2p * E2)
    coeffs = np.polyfit(t_fit, residual, 1)
    return coeffs[0]  # estimated k1·E₀



import numpy as np

from scipy.integrate import odeint
from scipy.optimize import curve_fit
import numpy as np

import numpy as np
from scipy.integrate import odeint

import numpy as np
from scipy.stats import linregress











def fit_two_slope_guided(t, O2, anchor_fraction=0.05):


    # Determine anchor size
    n_total = len(t)
    anchor_pts = max(3, int(n_total * anchor_fraction))
    print(f"[DEBUG] Full early points: {n_total//2}, late points: {n_total - n_total//2}")
    print(f"[DEBUG] Final slice: {anchor_pts} pts early, {anchor_pts} pts late")

    # Slice early and late windows
    t1 = t[:anchor_pts]
    y1 = O2[:anchor_pts]
    t2 = t[-anchor_pts:]
    y2 = O2[-anchor_pts:]



    # Fit both linear segments
    k1p, _, _, _, _ = linregress(t1, y1)
    k2p, _, _, _, _ = linregress(t2, y2)

    # Flip slope signs if they’re “wrong” (e.g., increasing instead of decaying)
    if k1p > 0:
        k1p *= -1
        print("[WARN] k1p is positive, reversing sign for proper decay fit")
    if k2p > 0:
        k2p *= -1
        print("[WARN] k2p is positive, reversing sign for proper decay fit")



    # Build fit lines for plotting
    anchor1 = y1[0]
    anchor2 = y2[0]
    y1_fit = anchor1 + k1p * (t1 - t1[0])
    y2_fit = anchor2 + k2p * (t2 - t2[0])

    print(f"[DEBUG] k1p = {k1p:.4f}, anchor = {anchor1:.2f}")
    print(f"[DEBUG] k2p = {k2p:.4f}, anchor = {anchor2:.2f}")

    return (t1, y1_fit), (t2, y2_fit), k1p, k2p













def simulate_kmod_blending(t, k1, k2, kmod, O2_initial):
    """
    Smooth exponential blend from t-k1->t-k2 starting at t0,
    with no discontinuity and O2 clamped ≥1e-6.
    """






    def dO2_dt(O2, t_val):
        # Prevent O2 underflow
        O2 = max(O2, 1e-6)


        dt = max(t_val - t[0], 0.0)

        # E1 decays exponentially, E2 = E0 - E1, builds into E2.
        E1 = 1 * np.exp(-kmod * dt)
        #E1 = min(E1, E0)    # safety clamp
        E2 = 1 - E1

        # Rate law
        return k1 * E1 + k2 * E2

    # integrate starting from the true initial O2
    return odeint(lambda O2, tv: dO2_dt(O2, tv), [O2_initial], t).flatten()









def fit_kmod_from_fixed_k1_k2(t, O2, k1, k2):
    # anchor at the first measured point in the catalytic window
    O2_initial = O2[0]

    def wrapped_model(t_vals, kmod):
        sim = simulate_kmod_blending(t_vals, k1, k2, kmod, O2_initial)
        if not np.all(np.isfinite(sim)):
            raise ValueError("Simulation produced NaNs or infs")
        print(f"[DEBUG] Trying kmod={kmod:.4f}")
        return sim

    # fit only kmod
    popt, _ = curve_fit(wrapped_model, t, O2, p0=[0.1], bounds=(1e-4, 10.0))
    kmod_fitted = popt[0]
    O2_fit = simulate_kmod_blending(t, k1, k2, kmod_fitted, O2_initial)
    return O2_fit, kmod_fitted





from scipy.integrate import odeint
from scipy.optimize import curve_fit
import numpy as np

def simulate_k1_blending(t, k1, k2, kmod, O2_initial):
    """
    Simulate the transition from 100% E1 (with unknown k1) to E2 (fixed k2),
    via an exponential decay of E1 and growth of E2.
    Total enzyme remains 1.0 throughout.
    """
    def dO2_dt(O2, t_val):
        O2 = max(O2, 1e-6)
        dt = max(t_val - t[0], 0.0)
        E1 = np.exp(-kmod * dt)
        E2 = 1.0 - E1
        return k1 * E1 + k2 * E2

    return odeint(lambda O2, tv: dO2_dt(O2, tv), [O2_initial], t).flatten()






def fit_kmod_from_fixed_k2_fit_k1(t, O2, k2):
    """
    Fit the catalytic curve assuming fixed k2, but solve for the best k1 and kmod
    that describe the blending from E1 to E2.
    """
    O2_initial = O2[0]

    def wrapped_model(t_vals, k1, kmod):
        sim = simulate_k1_blending(t_vals, k1, k2, kmod, O2_initial)
        if not np.all(np.isfinite(sim)):
            raise ValueError("Simulation produced NaNs or infs")
        print(f"[DEBUG] Trying k1={k1:.4f}, kmod={kmod:.4f}")
        return sim

    p0 = [-1.0, 0.1]  # Initial guess for [k1, kmod]
    bounds = ([-10.0, 1e-4], [0.0, 10.0])  # k1 must be negative or zero, kmod positive

    popt, _ = curve_fit(wrapped_model, t, O2, p0=p0, bounds=bounds)
    k1_fitted, kmod_fitted = popt

    O2_fit = simulate_k1_blending(t, k1_fitted, k2, kmod_fitted, O2_initial)
    return O2_fit, k1_fitted, kmod_fitted







def fit_linear_k2(t, O2, s3, e2):
    """
    Computes the slope of the linear region between s3 and e2.
    Assumes s3 is not None and within bounds.
    """
    mask = (t >= s3) & (t <= e2)
    t_sub = t[mask]
    O2_sub = O2[mask]

    if len(t_sub) < 2:
        raise ValueError(f"Not enough points to fit k2 in s3={s3} to e2={e2}")

    A = np.vstack([t_sub, np.ones_like(t_sub)]).T
    k2_slope, intercept = np.linalg.lstsq(A, O2_sub, rcond=None)[0]
    return k2_slope







import numpy as np
from scipy.stats import linregress




def fit_linear_k1(t, O2, s2, e2):
    """
    Fit a linear slope (k1) from the catalytic start (s2) up the endpoint (e2)

    Parameters:
        t (np.ndarray): Full time array for the catalytic region.
        O2 (np.ndarray): Corresponding O₂ values.
        s2 (float): Start time of the catalytic window.
        anchor_point (float): Cutoff time for the linear region to use for fitting.

    Returns:
        k1_slope (float): The linear slope (k1) fitted from s2 to anchor_point.
    """
    if e2 <= s2:
        raise ValueError(f"e2 ({e2}) must be after s2 ({s2})")

    mask = (t >= s2) & (t <= e2)
    if not np.any(mask):
        raise ValueError(f"No data points between s2={s2} and anchor={e2} for linear k1 fit")

    t_slice = t[mask]
    O2_slice = O2[mask]

    if len(t_slice) < 2:
        raise ValueError("Not enough data points to perform linear fit for k1")

    slope, intercept, r_value, p_value, std_err = linregress(t_slice, O2_slice)
    print(f"[DEBUG] fit_linear_k1: slope = {slope:.4f}, points = {len(t_slice)}")

    return slope






import numpy as np




def simulate_linear_decay(t, k1, O2_start, t_start):
    """
    Generate a linear decay curve for visualization based on k1.

    Parameters:
        t (np.ndarray): Time values over which to simulate.
        k1 (float): Fitted slope of the decay (usually negative).
        O2_start (float): Starting O₂ value at t_start.
        t_start (float): The time corresponding to O2_start.

    Returns:
        np.ndarray: Simulated O₂ values using the linear model.
    """
    return O2_start + k1 * (t - t_start)
