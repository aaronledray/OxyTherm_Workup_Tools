import numpy as np


import matplotlib as mpl

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import argparse
from pathlib import Path



mpl.rcParams['font.family'] = 'DejaVu Sans'

# ─── Command Line Argument ───────────────────────────────────────────────────────
parser = argparse.ArgumentParser()
parser.add_argument("--gif", action="store_true", help="Save GIF and auto-run animation")
args = parser.parse_args()

# ─── Parameters ──────────────────────────────────────────────────────────────────
k = 0.053   # s⁻¹ (first-order rate constant)
O2_0 = 400.0  # μM initial concentration
t_max = 120   # seconds
fps = 10
duration_seconds = 30
n_frames = fps * duration_seconds
t = np.linspace(0, t_max, n_frames)

# ─── Model ───────────────────────────────────────────────────────────────────────
def O2_first_order(t, k, O2_0):
    return O2_0 * np.exp(-k * t)

O2_decay = O2_first_order(t, k, O2_0)

# ─── Plot Setup ──────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(4.5, 4.5))
ax.set_xlim(0, t_max)
ax.set_ylim(0, O2_0 + 20)
line_decay, = ax.plot([], [], 'k-', lw=2, label='Simulated O.R.R. trace')

# Add symbolic equation
eqn_text = r"$[O_2](t) = [O_2]_0 \cdot e^{-kt}$"
params_text = rf"$[O_2]_0 = {O2_0:.0f}\ \mu M,\quad k = {k:.3f}\ s^{{-1}}$"
ax.text(0.5, 0.88, eqn_text, transform=ax.transAxes, fontsize=13, ha='center')
ax.text(0.5, 0.75, params_text, transform=ax.transAxes, fontsize=11, ha='center')

ax.set_xlabel('Time (s)')
ax.set_ylabel('O₂ Concentration (μM)')
fig.suptitle("O₂ consumption as a first-order reaction", fontsize=14)
ax.legend(loc='center left', bbox_to_anchor=(0.25, 0.5), frameon=False)


# ─── Animation Function ──────────────────────────────────────────────────────────
def animate(i):
    ti = t[:i]
    O2i = O2_decay[:i]
    line_decay.set_data(ti, O2i)
    return line_decay,

# ─── Animation Execution ─────────────────────────────────────────────────────────
anim = FuncAnimation(fig, animate, frames=n_frames, interval=1000 / fps, blit=True)

if args.gif:
    output_path = Path("first_order_O2_decay.gif")
    anim.save(output_path, writer="pillow", fps=fps)
    print(f"[GIF SAVED] Animation written to: {output_path}")
else:
    plt.tight_layout()
    plt.show()
