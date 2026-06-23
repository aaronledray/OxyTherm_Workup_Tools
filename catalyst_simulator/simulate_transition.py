import numpy as np
from scipy.integrate import odeint

def simulate_catalyst_transition(
    E0=100.0,
    k1=-0.1,
    k2=-0.007,
    k_mod=0.1,
    O2_initial=500.0,
    t_range=(0, 120),
    num_points=500
) -> dict:
    """
    Simulates O₂ concentration over time using a catalyst-transition model.
    Returns a dictionary with time, O2_model, E1_t, E2_t, midpoint2, O2_k1, O2_k2.
    """
    t = np.linspace(t_range[0], t_range[1], num_points)

    E1_t = E0 * np.exp(-k_mod * t)
    E2_t = E0 - E1_t

    def dO2_dt(O2, t_val):
        E1 = E0 * np.exp(-k_mod * t_val)
        E2 = E0 - E1
        rate = k1 * E1 + k2 * E2
        return rate if O2 > 1e-6 else 0  # stabilize integration

    O2_model = odeint(lambda O2, t_val: dO2_dt(O2, t_val), [O2_initial], t).flatten()

    midpoint2 = np.log(2) / k_mod
    t_linear = np.array([t[0], t[-1]])
    O2_k1 = O2_initial + k1 * E0 * (t_linear - t_linear[0])
    O2_k2 = O2_initial + k2 * E0 * (t_linear - t_linear[0])

    return {
        "t": t,
        "O2_model": O2_model,
        "E1_t": E1_t,
        "E2_t": E2_t,
        "midpoint2": midpoint2,
        "O2_k1": O2_k1,
        "O2_k2": O2_k2,
        "t_linear": t_linear
    }
