"""Figure 2.6: what happens when money earns a different return outside SRS.

The base Model 2 discounts tax at the growth rate r. With no capital gains tax
outside SRS, that is the same as assuming withdrawn money earns r too. Here SRS
grows at r_in = config.R2 and withdrawn money at r_out = r_in + gap; the solver
maximises the present value (at r_out) of after-tax withdrawals.

Left: % of the balance withdrawn with 10 years left, against the balance.
Right: the withdrawal path from a $1M start.
Other income $0. Also writes a CSV of both panels.

Run from the repo root: python -m srs_basic.figures.fig2_6_return_gap
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from srs_basic import config
from srs_basic.model2 import simulate_path, solve_wealth
from srs_basic.tax import load_schedule

OUTPUT = Path(config.OUTPUT_DIR)
B_GRID = np.arange(0, config.B_MAX + config.DB, config.DB)
BALANCES = np.arange(250_000, config.B_PLOT_MAX + 1, 50_000)
START = 1_000_000
OTHER = 0
COLOURS = {-0.02: "#08519c", -0.005: "#6baed6", 0.0: "black",
           0.005: "#fc9272", 0.02: "#cb181d"}


def label(gap):
    if gap == 0:
        return "r_out = r_in (base case)"
    return f"r_out = r_in {'+' if gap > 0 else '-'} {abs(gap) * 100:g}pp"


def main():
    schedule = load_schedule(config.SCHEDULE_CSV, config.REGIME)
    r_in, K = config.R2, config.K
    if BALANCES.max() > B_GRID[-1] or START > B_GRID[-1]:
        raise ValueError(f"Plot range (up to ${max(BALANCES.max(), START):,.0f}) is beyond the "
                         f"solved grid (B_MAX = ${B_GRID[-1]:,.0f}); raise B_MAX or lower B_PLOT_MAX.")

    rows, paths = [], {}
    for gap in config.R_OUT_GAPS:
        _, W, _, _ = solve_wealth(r_in, r_in + gap, OTHER, K, B_GRID, schedule,
                                  I=config.I, deemed_separate=config.DEEMED_SEPARATE)
        # interpolate so plotted balances need not sit exactly on the grid (any DB works)
        w_10_left = np.interp(BALANCES, B_GRID, W[K])
        for b, w in zip(BALANCES, w_10_left):
            rows.append({"gap": gap, "balance": b, "pct_withdrawn_10_left": w / b})
        paths[gap] = simulate_path(W, B_GRID, START, r_in, K, config.DEEMED_SEPARATE)
    df = pd.DataFrame(rows)

    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5), constrained_layout=True)
    for gap in config.R_OUT_GAPS:
        d = df[df.gap == gap]
        style = dict(color=COLOURS.get(gap, "grey"), lw=2.5 if gap == 0 else 1.6)
        left.plot(d.balance / 1e6, d.pct_withdrawn_10_left, label=label(gap), **style)
        years = np.arange(1, len(paths[gap]) + 1)
        right.plot(years, paths[gap] / 1e3, marker="o", ms=3, **style)

    left.set_xlabel("SRS balance with 10 years left ($M)")
    left.set_ylabel("Optimal withdrawal this year (% of balance)")
    left.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    left.set_title("Equal returns: about the same % at every balance.\n"
                   "Unequal returns: the % depends on the balance.", fontsize=10)
    left.grid(alpha=0.3)

    right.set_xlabel("Year of withdrawal window")
    right.set_ylabel("Withdrawal ($k)")
    n_years = max(len(p) for p in paths.values())  # K, or K + 1 with a separate deemed year
    right.set_xticks(range(1, n_years + 1))
    if n_years > K:
        right.set_xticklabels([str(y) for y in range(1, K + 1)] + ["deemed"])
    right.set_title(f"Withdrawal path from \\${START/1e6:g}M: rises when SRS earns more,\n"
                    f"falls when money earns more outside", fontsize=10)
    right.grid(alpha=0.3)
    right.legend(*left.get_legend_handles_labels(), fontsize=8, loc="upper center")

    fig.suptitle(f"Figure 2.6: returns inside vs outside SRS (r_in = {r_in:.0%}, "
                 f"other income \\$0, {config.REGIME} rates)", fontsize=11)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT / "fig2_6_return_gap.png", dpi=200)
    plt.close(fig)
    path_df = pd.DataFrame({label(g): p for g, p in paths.items()})
    path_df.index = np.arange(1, len(path_df) + 1)
    path_df.index.name = "year"
    df.to_csv(OUTPUT / "fig2_6_pct_by_balance.csv", index=False)
    path_df.to_csv(OUTPUT / "fig2_6_paths_1M.csv")
    print((path_df / 1e3).round(0).to_string())
    print("Saved", OUTPUT / "fig2_6_return_gap.png")


if __name__ == "__main__":
    main()
