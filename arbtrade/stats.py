"""Day-bootstrap intervals shared by the analysis scripts.

Days are the resampling unit, since trades within a day are not independent. Intervals are
percentile 95% intervals over 10,000 draws. A comparison between two strategies resamples the
same days for both (paired), which is much tighter than comparing two separate intervals.

Also here: a block bootstrap for days that come in streaks, bootstrap p-values with the
Holm correction for many comparisons, and a risk summary of a daily P&L series.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def boot_ci(x: np.ndarray, reps: int = 10_000, seed: int = 0) -> tuple[float, float]:
    """95% interval of the mean of x (one value per day)."""
    x = np.asarray(x, float)
    if len(x) == 0:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), (reps, len(x)))].mean(1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def paired_diff(a: pd.Series, b: pd.Series, days: list | None = None, reps: int = 10_000,
                seed: int = 0) -> tuple[float, float, float]:
    """Mean of a - b per day with its 95% interval. a and b are indexed by day; a day missing from
    either side counts as $0 there (no trade that day). days fixes the set of days compared."""
    idx = pd.Index(days) if days is not None else a.index.union(b.index)
    d = (a.reindex(idx, fill_value=0.0) - b.reindex(idx, fill_value=0.0)).to_numpy(float)
    lo, hi = boot_ci(d, reps, seed)
    return float(d.mean()) if len(d) else float("nan"), lo, hi


def default_block(n: int) -> int:
    """Block length for the block bootstrap: n^(1/3), the usual rule of thumb (6 for 205 days)."""
    return max(1, int(round(n ** (1 / 3))))


def _block_means(x: np.ndarray, block: int, reps: int, seed: int) -> np.ndarray:
    """Means of circular moving-block resamples of x. Block 1 is the plain day bootstrap."""
    n = len(x)
    block = min(max(1, block), n)
    k = -(-n // block)                                            # blocks needed to cover n days
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n, (reps, k))
    idx = (starts[:, :, None] + np.arange(block)) % n            # reps x k x block
    return x[idx.reshape(reps, -1)[:, :n]].mean(1)


def block_boot_ci(x: np.ndarray, block: int | None = None, reps: int = 10_000,
                  seed: int = 0) -> tuple[float, float]:
    """95% interval of the mean of x (one value per day, in date order), resampling runs of
    `block` consecutive days. Good and bad days come in streaks (busy markets last), and the plain
    day bootstrap treats them as independent, so its interval is too narrow when they do."""
    x = np.asarray(x, float)
    if len(x) == 0:
        return float("nan"), float("nan")
    means = _block_means(x, block or default_block(len(x)), reps, seed)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def boot_pvalue(x: np.ndarray, block: int | None = None, reps: int = 10_000, seed: int = 0) -> float:
    """Two-sided bootstrap p-value for "the mean of x is zero". The resampled means are centred on
    the observed mean, so their spread is the spread under the null. block=1 is the day bootstrap;
    None uses default_block."""
    x = np.asarray(x, float)
    if len(x) < 2:
        return float("nan")
    m = x.mean()
    means = _block_means(x, block or default_block(len(x)), reps, seed)
    extreme = np.abs(means - m) >= abs(m)
    return float((extreme.sum() + 1) / (reps + 1))


def holm(p: np.ndarray | list) -> np.ndarray:
    """Holm-Bonferroni adjusted p-values, in the input order. A comparison is significant at level
    a after correcting for the whole family when its adjusted p-value is below a. NaNs stay NaN and
    do not count towards the family."""
    p = np.asarray(p, float)
    out = np.full(len(p), np.nan)
    ok = np.flatnonzero(~np.isnan(p))
    m = len(ok)
    if m == 0:
        return out
    order = ok[np.argsort(p[ok], kind="stable")]
    adj = np.minimum(1.0, np.maximum.accumulate(p[order] * (m - np.arange(m))))
    out[order] = adj
    return out


def risk_summary(daily: np.ndarray, periods_per_year: int = 365) -> dict:
    """Risk of a daily P&L series (USD, one value per day in date order, $0 on days without a trade).

    Sharpe and Sortino are per day and annualised with periods_per_year (crypto trades every day).
    They describe the scored days only: these are walk-forward validation days, not a calendar year.
    Drawdown is the largest fall of cumulative P&L from its running peak, starting from zero.
    CVaR 5% is the mean of the worst 5% of days. top10_share is the share of total P&L made on the
    best 10% of days (NaN when the total is not positive). mean_ex_best5 drops the five best days.
    """
    x = np.asarray(daily, float)
    n = len(x)
    nan = float("nan")
    if n == 0:
        return {"days": 0}
    sd = x.std(ddof=1) if n > 1 else nan
    down = np.sqrt(np.mean(np.minimum(x, 0.0) ** 2))
    ann = np.sqrt(periods_per_year)
    cum = np.concatenate([[0.0], np.cumsum(x)])
    k5 = max(1, int(np.ceil(0.05 * n)))
    k10 = max(1, int(np.ceil(0.10 * n)))
    srt = np.sort(x)
    total = x.sum()
    return {
        "days": n,
        "mean": float(x.mean()),
        "sd": float(sd),
        "sharpe_ann": float(x.mean() / sd * ann) if sd and sd > 0 else nan,
        "sortino_ann": float(x.mean() / down * ann) if down > 0 else nan,
        "max_drawdown": float(np.max(np.maximum.accumulate(cum) - cum)),
        "worst_day": float(srt[0]),
        "cvar5": float(srt[:k5].mean()),
        "positive_share": float((x > 0).mean()),
        "top10_share": float(srt[-k10:].sum() / total) if total > 0 else nan,
        "mean_ex_best5": float(srt[:-5].mean()) if n > 5 else nan,
        "lag1_autocorr": float(np.corrcoef(x[:-1], x[1:])[0, 1]) if n > 2 and x[:-1].std() > 0 and x[1:].std() > 0 else nan,
    }
