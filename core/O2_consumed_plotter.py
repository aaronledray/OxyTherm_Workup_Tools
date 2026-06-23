import matplotlib.pyplot as plt
import os
from pathlib import Path
from core.load_experiments import ORRExperiment


import matplotlib.pyplot as plt
import os
from core.load_experiments import ORRExperiment


from core.fit_linear import fit_linear_background






def plot_O2_consumed(exp: ORRExperiment, output_dir: str = "output") -> str:
    """
    Plots [O₂] concentration vs. time and saves the figure.

    Returns the path to the saved plot.
    """
    # Plotting raw oxygen concentration
    plt.figure(figsize=(6, 4))
    plt.plot(exp.time, exp.oxygen, label="[O₂] μM", color="darkblue")
    plt.xlabel("Time (s)")
    plt.ylabel("[O₂] (μM)")
    plt.title(f"O₂ Consumed Assay – {exp.title}")
    plt.grid(True)
    plt.tight_layout()

    # Draw background fit line
    try:
        m, b = fit_linear_background(exp.time, exp.oxygen, s1, e1)
        x_fit = np.linspace(s1, e1, 100)
        y_fit = m * x_fit + b
        plt.plot(x_fit, y_fit, color="blue", linestyle="-", linewidth=2, label="Background Fit")
    except Exception as e:
        print(f"[WARN] Could not fit background: {e}")


    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Save the figure
    outfile = os.path.join(output_dir, f"{exp.title}_O2trace.png")
    plt.savefig(outfile, dpi=300)
    plt.show()
    plt.close()

    return outfile


import matplotlib.pyplot as plt
import os
import numpy as np
from core.load_experiments import ORRExperiment







def plot_with_intervals(
    exp: ORRExperiment,
    s1: float,
    e1: float,
    s2: float,
    e2: float,
    m_bg: float = None,
    b_bg: float = None,
    O2_catalytic_fit: np.ndarray = None,
    t_catalytic_fit: np.ndarray = None,
    svd_segments: list = None,
    output_file: str = None  # NEW
) -> str:
    """
    Plot [O₂] vs. time and annotate regions with vertical lines:
      - s1/e1: background fit window (gray)
      - s2/e2: catalytic fit window (red)
    Handles missing values (None/NaN) by skipping or defaulting to max time.
    Returns the path to the saved figure.
    """

    max_time = float(exp.time[-1])

    def safe_val(val, fallback=None):
        if val is None:
            return fallback
        if isinstance(val, float) and np.isnan(val):
            return fallback
        return val

    s1 = safe_val(s1)
    e1 = safe_val(e1)
    s2 = safe_val(s2)
    e2 = safe_val(e2, fallback=max_time)

    # Launch the figure
    plt.figure(figsize=(6, 4))

    # Background fit
    if m_bg is not None and b_bg is not None:
        x_fit = np.linspace(s1, e1, 100)
        y_fit = m_bg * x_fit + b_bg
        plt.plot(x_fit, y_fit, color="blue", linestyle="-", linewidth=2, label="Background Fit")

    # Raw oxygen trace
    plt.plot(exp.time, exp.oxygen, label="[O₂] μM", color="black", linewidth=0.75)

    # Catalytic fit
    if O2_catalytic_fit is not None and t_catalytic_fit is not None:
        plt.plot(t_catalytic_fit, O2_catalytic_fit, color="red", linestyle="-", linewidth=2, label="Catalytic Fit")
        print(f"[DEBUG] Catalytic fit – t range: {t_catalytic_fit[0]:.2f} to {t_catalytic_fit[-1]:.2f}")
        print(f"[DEBUG] Catalytic fit – O2 range: {np.nanmin(O2_catalytic_fit):.2f} to {np.nanmax(O2_catalytic_fit):.2f}")

    # Vertical lines
    for x, label, color in zip([s1, e1, s2, e2], ['Start1', 'End1', 'Start2', 'End2'], ['gray', 'gray', 'red', 'red']):
        if x is not None:
            plt.axvline(x=x, linestyle="--", color=color, alpha=0.8, label=label, linewidth=0.75)

    # SVD segments
    if svd_segments:
        for (x_vals, y_vals) in svd_segments:
            plt.plot(x_vals, y_vals, color="green", linestyle="--", linewidth=2, label="SVD Fit Segment")

    # Final formatting
    plt.xlabel("Time (s)")
    plt.ylabel("[O₂] (μM)")
    plt.title(f"O₂ Assay with Fit Intervals – {exp.title}")
    plt.legend(loc="best", fontsize="small")
    plt.tight_layout()

    # Save
    if output_file:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        plt.savefig(output_file, dpi=300)
        print(f"[PLOT] Saved annotated plot to: {output_file}")
        plt.show()
    else:
        plt.show()

    plt.close()

    return output_file if output_file else ""


