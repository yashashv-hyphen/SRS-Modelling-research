"""Base case for the from-scratch SRS model. Change values here only."""

SCHEDULE_CSV = "data/sg_resident_tax_schedules_YA2003_present.csv"
REGIME = "YA2024-present"
OUTPUT_DIR = "srs_basic/output"

# Model 1
I = 0.5            # taxable share of each qualifying SRS withdrawal
K = 10             # years the balance is withdrawn over (even split)
OTHER = 0          # other taxable income in each retirement year ($)
N = 20             # years from contribution to retirement
B = 1_000_000      # SRS balance at retirement ($), fixed-pot mode
C = 15_300         # annual contribution ($), fixed-contribution mode
C_SWEEP = (5_000, 10_000, 15_300)   # annual contribution sweep ($)
BREAKEVEN_N = (10, 15, 20, 25)        # horizons in Figure 1.2b (breakeven tc against r)

TC_RANGE = (0.0, 0.24)   # x axis: tax rate saved on contribution
R_RANGE = (0.03, 0.12)   # y axis: annual return
TC_STEPS = 241           # 0.1% steps
R_STEPS = 91             # 0.1% steps

# --- Model 2: withdrawal model ---
R2 = 0.05                    # base return during the withdrawal period
B_MAX = 4_000_000            # top of the balance grid ($)
DB = 5_000                  # balance grid step ($)
B_PLOT_MAX = 3_000_000       # top of the y axis in Model 2 figures ($)
YO_PANELS = (0, 20_000, 50_000, 100_000)   # other taxable income panels ($)
DISCOUNT = True              # True: minimise PV of tax; False: total nominal tax
DEEMED_SEPARATE = False      # True: leftover balance taxed in its own (11th) year
# Difference between the return on withdrawn money and the return on SRS money. Used in Figure 2.6.
R_OUT_GAPS = (-0.02, -0.005, 0.0, 0.005, 0.02)   # r_out - r_in tested in Figure 2.6
