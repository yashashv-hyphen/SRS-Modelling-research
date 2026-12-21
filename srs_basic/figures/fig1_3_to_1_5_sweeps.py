"""Figures 1.3 to 1.5: change one parameter at a time from the base case.

All panels hold the annual contribution C fixed (exogenous); the balance at
retirement is calculated by the model. Fixed-B benchmark: Figure 1.6.

Run from the repo root: python -m srs_basic.figures.fig1_3_to_1_5_sweeps
"""

from srs_basic import config
from srs_basic.figures.panels import sweep_figure

CBAR = r"SRS advantage per \$1 contributed (\$)"


def main():
    N, C = config.N, config.C

    sweep_figure(
        "fig1_3_horizon",
        f"Figure 1.3: varying the horizon N (C = \\${C:,}/yr, whole-balance evaluation)",
        [(f"N = {n} years", {"N": n, "C": C}) for n in (10, 20, 30, 40)],
        cbar_label=CBAR,
    )
    sweep_figure(
        "fig1_4_contribution",
        f"Figure 1.4: varying the annual contribution C (N = {N}, whole-balance evaluation)",
        [(f"C = \\${c:,}/yr", {"N": N, "C": c}) for c in config.C_SWEEP],
        cbar_label=CBAR,
    )
    sweep_figure(
        "fig1_5_other_income",
        f"Figure 1.5: varying other retirement income (N = {N}, C = \\${C:,}/yr)",
        [(f"Other income = \\${y/1000:g}k", {"N": N, "C": C, "other": y})
         for y in (0, 30_000, 60_000)],
        cbar_label=CBAR,
    )


if __name__ == "__main__":
    main()
