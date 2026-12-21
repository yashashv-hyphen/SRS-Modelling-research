import numpy as np
import pytest
from srs_basic.config import SCHEDULE_CSV, REGIME
from srs_basic.tax import load_schedule
from srs_basic.exit_rate import avg_exit_rate
from srs_basic.model1 import (advantage, ratio, pot_from_contribution,
                              terminal_wealth, grid)

S = load_schedule(SCHEDULE_CSV, REGIME)

def test_breakeven_independent_of_r_and_N():
    for r in (0.03, 0.08, 0.12):
        for N in (10, 40):
            assert advantage(0.0125, r, N, 0.0125) == pytest.approx(0)

def test_advantage_matches_terminal_wealth():
    srs, non = terminal_wealth(0.07, 0.05, 20, 0.0125)
    assert advantage(0.07, 0.05, 20, 0.0125) == pytest.approx(srs - non)

def test_ratio():
    assert ratio(0.07, 0.07) == pytest.approx(1)
    assert ratio(0.07, 0.0125) == pytest.approx(0.9875 / 0.93)

def test_pot_from_contribution():
    assert pot_from_contribution(15_300, 0.05, 20) == pytest.approx(505_904, rel=1e-4)
    assert pot_from_contribution(15_300, 0.0, 20) == pytest.approx(306_000)

def test_grid_fixed_B_breakeven_is_vertical():
    tc = np.linspace(0, 0.24, 97)   # step 0.25%
    r = np.linspace(0.03, 0.12, 10)
    TC, R, EW, A = grid(tc, r, 20, S, B=1_000_000)
    assert A.shape == (10, 97)
    col = np.argmin(np.abs(tc - 0.0125))
    assert np.allclose(A[:, col], 0)
    assert (A[:, :col] < 0).all() and (A[:, col + 1:] > 0).all()

def test_grid_integer_inputs_keep_fractional_exit_rate():
    TC, R, EW, A = grid([0, 1], [0, 1], 20, S, B=1_000_000)
    assert EW.dtype == float
    assert EW[0, 0] == pytest.approx(0.0125)

def test_grid_fixed_C_exit_rate_rises_with_r():
    TC, R, EW, A = grid(np.linspace(0, 0.24, 5), np.linspace(0.03, 0.12, 10), 20, S, C=15_300)
    assert (np.diff(EW[:, 0]) >= 0).all()

def test_grid_fixed_C_uses_contribution_scaling():
    C, N, r, tc = 15_300, 20, 0.05, 0.07
    TC, R, EW, A = grid([tc], [r], N, S, C=C)
    pot = pot_from_contribution(C, r, N)
    ew = avg_exit_rate(pot, 10, 0, 0.5, S)
    # Simulate year by year: each contribution grows to the end
    srs = sum(C * (1 + r) ** (N - t) for t in range(1, N + 1)) * (1 - ew)
    non = sum(C * (1 - tc) * (1 + r) ** (N - t) for t in range(1, N + 1))
    assert A[0, 0] == pytest.approx((srs - non) / (C * N))

def test_grid_needs_exactly_one_of_B_or_C():
    with pytest.raises(ValueError):
        grid([0.1], [0.05], 20, S)

# Test runs the model for 20, 30, 40 years with the same fixed contribution of $15_300 per year. A longer horizon means a bigger pot, so the breakeven tax rate should increase. The test checks that this trend is observed at every return
def test_grid_fixed_C_exit_rate_rises_with_N():
    """Longer horizon -> bigger pot -> higher breakeven tc, at every r."""
    tc, r = np.linspace(0, 0.24, 5), np.linspace(0.03, 0.12, 10)
    ew_by_N = [grid(tc, r, N, S, C=15_300)[2][:, 0] for N in (20, 30, 40)]
    assert (np.diff(ew_by_N, axis=0) > 0).all()

#Test swaps Singapore's progressive tax schedule for a flat 10% tax. This will then ensure that every pot pays the same exit rate, checking that tc sits at 5% for every (r,N)
def test_grid_fixed_C_flat_tax_is_vertical():
    """With a flat tax the breakeven no longer moves with r or N, even with C fixed:
    the tilt in fixed-C mode comes only from progressive brackets."""
    flat = [(float("inf"), 0.10)]          # one band: 10% on every dollar
    tc, r = np.linspace(0, 0.24, 97), np.linspace(0.03, 0.12, 10)
    for N in (10, 40):
        TC, R, EW, A = grid(tc, r, N, flat, C=15_300)
        assert np.allclose(EW, 0.05)       # 50% taxable x 10%
        col = np.argmin(np.abs(tc - 0.05))
        assert np.allclose(A[:, col], 0)
        assert (A[:, :col] < 0).all() and (A[:, col + 1:] > 0).all()
