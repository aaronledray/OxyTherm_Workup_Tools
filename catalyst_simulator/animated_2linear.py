import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import argparse
from pathlib import Path
import matplotlib as mpl




# ─── Global Styling ──────────────────────────────────────────────────────────────
mpl.rcParams['font.family'] = 'DejaVu Sans'





# ─── Argument Parser ─────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser()
parser.add_argument("--gif", action="store_true", help="Save animation as GIF instead of displaying it")
args = parser.parse_args()

# ─── Simulation Parameters ───────────────────────────────────────────────────────
k1 = -9.0     # μM/s
k2 = -0.4     # μM/s
kmod = 0.1    # s⁻¹
O2_0 = 400.0
t_max = 120
fps = 10
duration_seconds = 30
n_frames = fps * duration_seconds
t = np.linspace(0, t_max, n_frames)

# ─── Models ──────────────────────────────────────────────────────────────────────
def O2_model(t, k1, k2, kmod, O2_0):
    A1 = (k1 - k2) / kmod
    A2 = k2
    return O2_0 + A1 * (1 - np.exp(-kmod * t)) + A2 * t

def E1_frac(t, kmod): return np.exp(-kmod * t)
def E2_frac(t, kmod): return 1 - E1_frac(t, kmod)

# ─── Precompute Traces ───────────────────────────────────────────────────────────
O2_true = O2_model(t, k1, k2, kmod, O2_0)
O2_k1 = O2_0 + k1 * t
O2_k2 = O2_0 + k2 * t
E1 = E1_frac(t, kmod) * 100
E2 = E2_frac(t, kmod) * 100

# ─── Plot Setup ──────────────────────────────────────────────────────────────────
fig, ax1 = plt.subplots(figsize=(4.5, 4.5))
ax2 = ax1.twinx()
ax1.set_xlim(0, t_max)
ax1.set_ylim(O2_0 / 2, O2_0 + 5)
ax2.set_ylim(0, 100)


faded_red = (1.0, 0.2, 0.2, 0.5)    # light transparent red
faded_blue = (0.2, 0.4, 1.0, 0.5)   # light transparent blue


line_k1, = ax1.plot(t, O2_k1, 'r--', label='k₁')
line_k2, = ax1.plot(t, O2_k2, 'b--', label='k₂')
line_true, = ax1.plot([], [], 'k-', lw=2, label='Simulated O.R.R. trace')
line_E1, = ax2.plot([], [], linestyle="-", color=faded_red, lw=1.5, label='%E₁')
line_E2, = ax2.plot([], [], linestyle="-", color=faded_blue, lw=1.5, label='%E₂')

ax1.set_xlabel('Time (s)')
ax1.set_ylabel('O₂ (μM)')
ax2.set_ylabel('% Enzyme State')

fig.suptitle("O₂ consumption as 2 linear rates", fontsize=14)

# ─── Legends ─────────────────────────────────────────────────────────────────────
ax1.legend(loc='upper right', bbox_to_anchor=(1.0, 0.75), frameon=False)
ax2.legend(loc='lower right', frameon=False)


# ─── Animation Function ──────────────────────────────────────────────────────────
def animate(i):
    ti = t[:i]
    line_true.set_data(ti, O2_true[:i])
    line_E1.set_data(ti, E1[:i])
    line_E2.set_data(ti, E2[:i])
    return line_true, line_E1, line_E2

# ─── Run or Save Animation ───────────────────────────────────────────────────────
anim = FuncAnimation(fig, animate, frames=n_frames, interval=1000 / fps, blit=True)

if args.gif:
    output_path = Path("catalyst_transition.gif")
    anim.save(output_path, writer="pillow", fps=fps)
    print(f"[GIF SAVED] Animation written to: {output_path}")
else:
    plt.tight_layout()
    plt.show()
    plt.close()


# ─── Static Equation Figure ─────────────────────────────────────────────────────
import matplotlib.pyplot as plt

fig_eq, ax_eq = plt.subplots(figsize=(7, 3))
ax_eq.axis('off')

# Equation and definitions
equation = r"$O_2(t) = O_2(0) + \left( \frac{k_1 - k_2}{k_{mod}} \right) \left(1 - e^{-k_{mod} t}\right) + k_2 t$"
definitions = (
    r"$O_2(0) = 400\ \mu M$" + "\n"
    r"$k_1 = -9.0\ \mu M/s$" + "\n"
    r"$k_2 = -0.4\ \mu M/s$" + "\n"
    r"$k_{mod} = 0.1\ s^{-1}$"
)


# Display the equation and definitions
ax_eq.text(0.5, 0.85, equation, fontsize=18, ha='center', va='center')
ax_eq.text(0.5, 0.35, definitions, fontsize=14, ha='center', va='center')

fig_eq.suptitle("Catalyst-Transition Model Equation", fontsize=20)

plt.tight_layout()
plt.show()
plt.close()

