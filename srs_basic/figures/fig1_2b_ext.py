"""Figure 1.2b: breakeven tc against the return r, one line per horizon N.

Fixed annual contribution C (exogenous). For each (r, N) the model computes the
balance at retirement B = C((1+r)^N - 1)/r, then its average exit rate. Under
the model's assumptions, SRS gives the higher after-tax outcome when tc is above
the line. With B fixed instead, every line would be flat at the exit rate of B.

Run from the repo root: python -m srs_basic.figures.fig1_2b_ext
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from srs_basic import config
from srs_basic.exit_rate import avg_exit_rate
from srs_basic.model1 import pot_from_contribution
from srs_basic.tax import load_schedule

HORIZONS = config.BREAKEVEN_N   # years from contribution to retirement, one line each
COLOURS = ["navy", "darkgreen", "darkorange", "firebrick"]   # line colours for each horizon

def breakeven_table(schedule, r_values):
    """Breakeven tc (= average exit rate) and pot for every (N, r) pair."""
    rows = []
    for N in HORIZONS:
        for r in r_values:
            pot = pot_from_contribution(config.C, r, N)
            rows.append({"N": N, "r": r, "pot": pot,
                         "breakeven_tc": avg_exit_rate(pot, config.K, config.OTHER,
                                                       config.I, schedule)})
    return pd.DataFrame(rows)


def main():
    output = Path(config.OUTPUT_DIR)
    schedule = load_schedule(config.SCHEDULE_CSV, config.REGIME)
    r_values = np.linspace(*config.R_RANGE, config.R_STEPS)
    df = breakeven_table(schedule, r_values)
    fixed_b = avg_exit_rate(config.B, config.K, config.OTHER, config.I, schedule)

    fig, ax = plt.subplots(figsize=(7.5, 5))
    if len(COLOURS) < len(HORIZONS):
        raise ValueError(f"Need a colour for each of the {len(HORIZONS)} horizons")
    for N, colour in zip(HORIZONS, COLOURS):
        sub = df[df["N"] == N]
        ax.plot(sub["r"] * 100, sub["breakeven_tc"], color=colour, lw=2)
        last = sub.iloc[-1]
        ax.annotate(f"N = {N}  (B = \\${last['pot']/1e6:.1f}M)",
                    (last["r"] * 100, last["breakeven_tc"]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=9, color=colour)
    ax.axhline(fixed_b, color="grey", ls="--", lw=1)
    ax.annotate(f"Fixed B = \\${config.B/1e6:g}M\nbenchmark: {fixed_b:.2%}",
                (config.R_RANGE[1] * 100, fixed_b), xytext=(6, -4),
                textcoords="offset points", va="top", fontsize=8, color="grey")

    ax.set_xlim(config.R_RANGE[0] * 100, config.R_RANGE[1] * 100 + 2.6)
    ax.set_ylim(-0.002, None)
    ax.set_xticks(range(3, 13))
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=1))
    ax.set_xlabel("Annual return, r (%)")
    ax.set_ylabel("Breakeven tc (average exit rate)")
    lowest = min(rate for _, rate in schedule if rate > 0)
    ax.axhline(lowest, color="black", ls=":", lw=1)
    ax.text(config.R_RANGE[0] * 100 + 0.1, lowest,
            f"{lowest:.0%}: lowest positive tax band ({config.REGIME})", va="bottom", fontsize=8)
    ax.text(3.3, ax.get_ylim()[1] * 0.92,
            "Under the model's assumptions:\ntc above a line: SRS gives the higher after-tax outcome.\ntc below: investing outside SRS does.",
            fontsize=9, va="top")
    ax.set_title(f"Figure 1.2b: breakeven tax rate by return and horizon "
                 f"(C = \\${config.C:,}/yr)", fontsize=10)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()

    output.mkdir(parents=True, exist_ok=True)
    fig.savefig(output / "fig1_2b_ext.png", dpi=200)
    df.to_csv(output / "fig1_2b_ext.csv", index=False)
    print("Saved", output / "fig1_2b_ext.png")


if __name__ == "__main__":
    main()