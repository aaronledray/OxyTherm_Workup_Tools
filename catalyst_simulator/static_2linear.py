import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import matplotlib.pyplot as plt
from catalyst_simulator.simulate_transition import simulate_catalyst_transition

def main():
    result = simulate_catalyst_transition()

    t = result["t"]
    O2_model = result["O2_model"]
    E1_t = result["E1_t"]
    E2_t = result["E2_t"]
    midpoint2 = result["midpoint2"]
    O2_k1 = result["O2_k1"]
    O2_k2 = result["O2_k2"]
    t_linear = result["t_linear"]

    fig, ax1 = plt.subplots(figsize=(5, 6))
    ax1.plot(t, O2_model, 'k-', label='[O₂](t)', linewidth=2)
    ax1.plot(t_linear, O2_k1, 'r--', label='Pure k₁ slope', linewidth=1.5)
    ax1.plot(t_linear, O2_k2, 'b--', label='Pure k₂ slope', linewidth=1.5)
    ax1.axvline(midpoint2, color='gray', linestyle=':', label=f'midpoint₂ ≈ {midpoint2:.1f} s')

    ax1.set_xlabel('Time (s)')
    ax1.set_ylabel('[O₂] (μM)', color='k')
    ax1.tick_params(axis='y', labelcolor='k')
    ax1.set_ylim(O2_model.min() - 5, O2_model.max() + 5)

    ax2 = ax1.twinx()
    ax2.plot(t, E1_t, 'orange', label='[E₁](t)', linestyle='--')
    ax2.plot(t, E2_t, 'purple', label='[E₂](t)', linestyle='-.')
    ax2.set_ylabel('Enzyme States (μM)', color='gray')
    ax2.tick_params(axis='y', labelcolor='gray')
    ax2.set_ylim(0, max(E1_t[0], E2_t[-1]))

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right')

    plt.title('Catalyst-Transition Simulation with Theoretical Slopes')
    plt.grid(True)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
