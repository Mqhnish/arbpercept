import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "analysis"))
import risk_report as R  # noqa: E402


def test_run_days_merges_folds_and_sorts():
    meta = {"val_days": {"2.35": {"0": ["2024-01-03", "2024-01-01"], "1": ["2024-01-02"]}}}
    assert R.run_days(meta, 2.35) == ["2024-01-01", "2024-01-02", "2024-01-03"]
    assert R.run_days(meta, 1.0) == []
    assert R.run_days({}, 2.35) == []


def test_daily_series_fills_missing_days_with_zero():
    df = pd.DataFrame({"date": ["d1", "d3", "d1"], "strategy": ["latency-aware cascade"] * 3,
                       "mode": ["optimistic", "optimistic", "conservative"], "cap": ["$50k cap"] * 3,
                       "realised": [5.0, -2.0, 99.0]})
    x = R.daily_series(df, ["d1", "d2", "d3"], "latency-aware cascade", "optimistic", "$50k cap")
    assert np.allclose(x, [5.0, 0.0, -2.0])


def test_comparison_rows_pairs_by_day_and_adjusts_over_the_family():
    rng = np.random.default_rng(0)
    base = rng.normal(0, 5, 100)
    series = {
        ("BTC", "latency-aware cascade"): base + 3.0,     # clearly better than gap size only
        ("BTC", "gap size only"): base,
        ("BTC", "slow model always"): base + 3.0 + rng.normal(0, 0.1, 100),
        ("ETH", "latency-aware cascade"): base,           # no slow-always row: one comparison only
        ("ETH", "gap size only"): base + rng.normal(0, 1, 100),
    }
    out = R.comparison_rows(series, block=None)
    assert len(out) == 3
    btc = out[(out.coin == "BTC") & (out.comparison == "Cascade − Gap size only")].iloc[0]
    assert np.isclose(btc["mean"], 3.0) and btc.p_holm < 0.01
    assert (out.p_holm >= out.p - 1e-12).all()            # adjusting never lowers a p-value
    assert R.comparison_rows({}, block=None).empty


def test_regime_means_splits_days_into_terciles():
    days = [f"d{i}" for i in range(9)]
    x = np.arange(9, dtype=float)
    rv = {d: float(i) for i, d in enumerate(days)}       # volatility rises with the day number
    r = R.regime_means(x, days, rv)
    assert r["calm"] == (1.0, 3) and r["volatile"] == (7.0, 3)
    assert R.regime_means(x[:5], days[:5], rv) == {}      # too few days
