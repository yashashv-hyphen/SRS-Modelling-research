"""Figure 1.2: Model 1 base case heatmap, x = tc, y = r, N and C fixed.

The annual contribution C is the input (exogenous); the balance at retirement
B = C((1+r)^N - 1)/r is calculated by the model (endogenous), so the exit rate
and the breakeven tc change with r. The fixed-B benchmark is Figure 1.6.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import TwoSlopeNorm

from srs_basic import config
from srs_basic.model1 import grid, pot_from_contribution
from srs_basic.tax import load_schedule

LEVELS = [0.1, 0.25, 0.5, 0.75]      # labelled contour lines ($ per $1 contributed)


def plot_advantage(ax, TC, R, A, vmin, vmax):
    """Draw one heatmap panel."""
    norm = TwoSlopeNorm(vmin=min(vmin, -0.01), vcenter=0, vmax=vmax)
    fill = ax.contourf(TC * 100, R * 100, A, levels=60, cmap="RdBu", norm=norm)
    lines = ax.contour(TC * 100, R * 100, A, levels=LEVELS,
                       colors="grey", linewidths=0.6)
    ax.clabel(lines, fmt=lambda v: f"+\\${v:g}", fontsize=7)
    ax.contour(TC * 100, R * 100, A, levels=[0], colors="black", linewidths=2)
    ax.set_xlabel("Tax rate saved on contribution, tc (%)")
    ax.set_ylabel("Annual return, r (%)")
    return fill


def main():
    output = Path(config.OUTPUT_DIR)
    schedule = load_schedule(config.SCHEDULE_CSV, config.REGIME)
    tc_values = np.linspace(*config.TC_RANGE, config.TC_STEPS)
    r_values = np.linspace(*config.R_RANGE, config.R_STEPS)
    TC, R, EW, A = grid(tc_values, r_values, config.N, schedule, C=config.C,
                        k=config.K, other=config.OTHER, I=config.I)

    # Breakeven tc = average exit rate, which now differs by r (one value per row)
    ew_by_r = EW[:, 0]
    pot_lo = pot_from_contribution(config.C, r_values[0], config.N)
    pot_hi = pot_from_contribution(config.C, r_values[-1], config.N)

    fig, ax = plt.subplots(figsize=(7.5, 5))
    fill = plot_advantage(ax, TC, R, A, vmin=A.min(), vmax=A.max())
    ax.annotate(f"Breakeven: tc = average exit rate,\n"
                f"rising from {ew_by_r[0]:.2%} (r = {r_values[0]:.0%}, B = \\${pot_lo/1e6:.2f}M)\n"
                f"to {ew_by_r[-1]:.2%} (r = {r_values[-1]:.0%}, B = \\${pot_hi/1e6:.2f}M)",
                xy=(ew_by_r[-1] * 100, r_values[-1] * 100 - 0.3), xytext=(4, 10.2),
                fontsize=9, arrowprops=dict(arrowstyle="->", color="black"))
    ax.text(16, 4.0, "SRS wins", fontsize=10, ha="center", color="navy")

    cbar = fig.colorbar(fill, ax=ax)
    cbar.set_label(r"SRS advantage per \$1 contributed (\$)")
    ax.set_title(f"Figure 1.2: SRS vs investing outside SRS (whole-balance evaluation)\n"
                 f"N = {config.N} years, contribution = \\${config.C:,}/yr, "
                 f"{config.K}-year withdrawal, {config.REGIME} rates", fontsize=10)
    fig.tight_layout()

    output.mkdir(parents=True, exist_ok=True)
    fig.savefig(output / "fig1_2_base.png", dpi=200)
    pd.DataFrame({"tc": TC.ravel(), "r": R.ravel(), "exit_rate": EW.ravel(),
                  "advantage": A.ravel()}).to_csv(output / "fig1_2_base.csv", index=False)
    print("Saved", output / "fig1_2_base.png")


if __name__ == "__main__":
    main()