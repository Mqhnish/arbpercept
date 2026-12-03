import numpy as np

from arbtrade.stats import block_boot_ci, boot_ci, boot_pvalue, default_block, holm, risk_summary


def test_default_block_is_cube_root():
    assert default_block(205) == 6
    assert default_block(1) == 1


def test_block_interval_widens_for_streaky_days():
    rng = np.random.default_rng(0)
    # Regimes of 20 days: each regime has its own level, so neighbouring days move together.
    x = np.repeat(rng.normal(0, 10, 10), 20) + rng.normal(0, 1, 200)
    lo_iid, hi_iid = boot_ci(x)
    lo_blk, hi_blk = block_boot_ci(x, block=20)
    assert hi_blk - lo_blk > 2 * (hi_iid - lo_iid)
    assert lo_blk < x.mean() < hi_blk


def test_block_one_matches_the_day_bootstrap_on_independent_days():
    x = np.random.default_rng(1).normal(3, 2, 300)
    lo1, hi1 = block_boot_ci(x, block=1)
    lo, hi = boot_ci(x)
    assert abs((hi1 - lo1) - (hi - lo)) < 0.1


def test_block_interval_of_empty_series_is_nan():
    assert all(np.isnan(v) for v in block_boot_ci([]))


def test_pvalue_small_for_clear_effect_and_large_for_noise():
    rng = np.random.default_rng(2)
    assert boot_pvalue(rng.normal(1.0, 1.0, 200), block=1) < 0.001
    noise = [boot_pvalue(rng.normal(0, 1, 100), block=1, reps=2000, seed=s) for s in range(40)]
    assert 0.01 < np.mean(np.array(noise) < 0.05) < 0.15     # about 5% false positives under the null


def test_pvalue_needs_two_days():
    assert np.isnan(boot_pvalue([1.0]))


def test_holm_matches_hand_computation():
    p = [0.01, 0.04, 0.03, 0.005]
    # sorted: 0.005*4=0.02, 0.01*3=0.03, 0.03*2=0.06, 0.04*1=0.04 -> running max 0.02, 0.03, 0.06, 0.06
    assert np.allclose(holm(p), [0.03, 0.06, 0.06, 0.02])


def test_holm_keeps_nan_and_caps_at_one():
    out = holm([0.5, np.nan, 0.6])
    assert np.isnan(out[1])
    assert np.allclose(out[[0, 2]], [1.0, 1.0])
    assert np.isnan(holm([np.nan])).all()


def test_risk_summary_on_a_known_series():
    x = np.array([10.0, -5.0, -5.0, 20.0, -30.0, 10.0])
    r = risk_summary(x)
    assert r["days"] == 6 and np.isclose(r["mean"], 0.0)
    # cumulative: 0, 10, 5, 0, 20, -10, 0 -> worst fall from the 20 peak is 30
    assert np.isclose(r["max_drawdown"], 30.0)
    assert r["worst_day"] == -30.0 and r["cvar5"] == -30.0
    assert np.isclose(r["positive_share"], 0.5)
    assert np.isnan(r["top10_share"])                 # total is not positive
    assert np.isclose(r["mean_ex_best5"], -30.0)


def test_risk_summary_ratios_and_concentration():
    x = np.array([1.0] * 9 + [91.0])
    r = risk_summary(x)
    assert np.isclose(r["top10_share"], 91 / 100)     # one day out of ten makes 91% of the P&L
    assert np.isnan(r["sortino_ann"])                 # no losing day
    assert r["max_drawdown"] == 0.0
    y = np.array([1.0, -1.0] * 50) + 0.5
    ry = risk_summary(y)
    assert np.isclose(ry["sharpe_ann"], y.mean() / y.std(ddof=1) * np.sqrt(365))
    assert ry["lag1_autocorr"] < -0.9                 # strictly alternating days


def test_risk_summary_of_empty_series():
    assert risk_summary([]) == {"days": 0}
