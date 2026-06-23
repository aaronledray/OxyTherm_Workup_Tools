import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# Parameters
k1 = -3.0     # Initial slope (μM/s)
k2 = -0.2     # Final slope (μM/s)
kmod = 0.2    # Transition rate (s⁻¹)
O2_0 = 100.0  # Initial oxygen concentration (μM)
t_max = 120   # Duration (seconds)

# Time vector
t = np.linspace(0, t_max, 500)

# Define O2(t)
def O2_conc(t, k1, k2, kmod, O2_0):
    A1 = (k1 - k2) / kmod
    A2 = k2
    return O2_0 + A1 * (1 - np.exp(-kmod * t)) + A2 * t

# True curve
true_curve = O2_conc(t, k1, k2, kmod, O2_0)

# Setup plot
fig, ax = plt.subplots(figsize=(6, 4))
line, = ax.plot([], [], lw=2)
ax.set_xlim(0, t_max)
ax.set_ylim(min(true_curve)-5, O2_0 + 5)
ax.set_xlabel("Time (s)")
ax.set_ylabel("O$_2$ (μM)")
ax.set_title("Catalytic Transition Model")

# Animation function
def animate(i):
    ti = t[:i]
    yi = true_curve[:i]
    line.set_data(ti, yi)
    return line,

# Create animation
ani = FuncAnimation(fig, animate, frames=len(t), interval=20, blit=True)

plt.show()
