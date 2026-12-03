"""Risk and robustness of the inventory-accounted results, every coin of one run side by side.

    .venv/bin/python analysis/risk_report.py [--tag _v10_real] [--cap "$50k cap"] [--block 6]

Reads inventory_by_day.csv and meta.json from each data/reports/pnl/<pair><tag>/ folder (written by
analysis/inventory_check.py), so it needs no data folders. Every validation day counts, $0 on days
without a trade, in date order. Writes data/reports/risk/risk<tag>.md with three tables:

1. Risk of each strategy's daily P&L: Sharpe, Sortino, drawdown, worst day, CVaR, how much of the
   P&L comes from the best days, and the mean without the five best days.
2. The paired comparisons that decide whether the models help (cascade minus gap size only, cascade
   minus slow always), with the day bootstrap and a block bootstrap (runs of consecutive days, since
   busy and quiet days come in streaks), and Holm-adjusted p-values over every coin and comparison
   of a fill bound. Many cells are compared at once; a few will clear 5% by luck.
3. The cascade's P&L by volatility regime: terciles of the second leg's daily realised volatility.

These are development (validation) days. The v10 design was chosen by looking at them, so nothing
here is out of sample.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from arbdata.config import load_config
from arbtrade.stats import block_boot_ci, boot_ci, boot_pvalue, default_block, holm, risk_summary

STRATS = {"latency-aware cascade": "Cascade", "slow model always": "Slow always", "gap size only": "Gap size only"}
COMPARISONS = [("latency-aware cascade", "gap size only"), ("latency-aware cascade", "slow model always")]


def run_days(meta: dict, fee: float) -> list[str]:
    """Every validation day of the run at this fee, sorted. Empty when meta.json has no day list."""
    per_fold = meta.get("val_days", {}).get(str(float(fee)), {})
    return sorted({d for days in per_fold.values() for d in days})


def daily_series(df: pd.DataFrame, days: list[str], strategy: str, mode: str, cap: str) -> np.ndarray:
    """Realised P&L per day for one strategy, in date order, $0 on days without a trade."""
    g = df[(df.strategy == strategy) & (df["mode"] == mode) & (df.cap == cap)]
    return g.groupby("date")["realised"].sum().reindex(days, fill_value=0.0).to_numpy(float)


def comparison_rows(series: dict, block: int | None) -> pd.DataFrame:
    """Paired comparisons for one fill bound. series maps (coin, strategy) to a daily array; all
    arrays of a coin cover the same days. Holm adjusts over every row returned."""
    rows = []
    coins = sorted({c for c, _ in series})
    for coin in coins:
        for s, o in COMPARISONS:
            if (coin, s) not in series or (coin, o) not in series:
                continue
            d = series[(coin, s)] - series[(coin, o)]
            b = block or default_block(len(d))
            rows.append({"coin": coin, "comparison": f"{STRATS[s]} − {STRATS[o]}", "days": len(d),
                         "mean": d.mean(), "iid": boot_ci(d), "block": block_boot_ci(d, b), "block_len": b,
                         "p": boot_pvalue(d, b)})
    out = pd.DataFrame(rows)
    if not out.empty:
        out["p_holm"] = holm(out.p.to_numpy())
    return out


def regime_means(x: np.ndarray, days: list[str], rv: dict) -> dict:
    """Mean daily P&L in each tercile of the days' realised volatility. Days without a volatility
    figure are left out; fewer than six such days gives an empty result."""
    s = pd.Series(x, index=days)
    v = pd.Series({d: rv[d] for d in days if d in rv})
    if len(v) < 6:
        return {}
    bucket = pd.qcut(v, 3, labels=["calm", "normal", "volatile"])
    return {str(k): (float(s[g.index].mean()), len(g)) for k, g in v.groupby(bucket, observed=True)}


def fmt_ci(ci: tuple[float, float]) -> str:
    return f"[{ci[0]:+,.1f}, {ci[1]:+,.1f}]"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="_v10_real")
    ap.add_argument("--cap", default="$50k cap", choices=["$50k cap", "no cap"])
    ap.add_argument("--block", type=int, default=None, help="block length in days (default: days^(1/3))")
    args = ap.parse_args()
    cfg = load_config()
    runs = sorted(p for p in (cfg.reports_dir / "pnl").glob(f"*{args.tag}")
                  if (p / "inventory_by_day.csv").exists() and (p / "meta.json").exists())
    if not runs:
        raise SystemExit(f"no runs with tag {args.tag} in {cfg.reports_dir / 'pnl'}")

    series: dict[str, dict] = {"optimistic": {}, "conservative": {}}
    regimes, info = {}, {}
    for d in runs:
        pair = d.name[: -len(args.tag)]
        coin = pair.split("_")[0].upper()
        df = pd.read_csv(d / "inventory_by_day.csv")
        meta = json.loads((d / "meta.json").read_text())
        fee = float(df.fee.max())                                  # the run's realistic fee (one per v10 run)
        df = df[df.fee == fee]
        tau = float(df.tau_ms.max())
        df = df[df.tau_ms == tau]
        days = run_days(meta, fee) or sorted(df.date.unique())
        info[coin] = (len(days), fee, tau)
        for mode in series:
            for s in STRATS:
                if (df.strategy == s).any():
                    series[mode][(coin, s)] = daily_series(df, days, s, mode, args.cap)
        leg = cfg.pairs[pair].b if pair in cfg.pairs else None
        rv = {}
        if leg:
            rv = {q.stem: json.loads(q.read_text()).get("daily_rv_bps")
                  for q in (cfg.reports_dir / "quality" / leg).glob("*.json")}
            rv = {k: v for k, v in rv.items() if v is not None}
        if (coin, "latency-aware cascade") in series["optimistic"]:
            regimes[coin] = regime_means(series["optimistic"][(coin, "latency-aware cascade")], days, rv)

    coins = sorted(info)
    lines = [f"# Risk and robustness: {args.tag.strip('_')} run, {args.cap}", "",
             "Realised P&L per validation day (USD), positions, funding and the close accounted "
             "(analysis/inventory_check.py). Every validation day counts, $0 without a trade. "
             "These are development days and the design was chosen on them: nothing here is out of sample. "
             "Sharpe and Sortino are annualised from daily values with 365 days; they describe the scored days, "
             "not a live year. Sortino is shown at most 100 and the best days' share at most 100% (100% can mean "
             "more than all of it, when the other days lose). "
             "Command: `python analysis/risk_report.py --tag " + args.tag + "`.", "",
             "| Coin | Validation days | Fee per leg (avg, bps) | Latency (ms) |", "|---|---|---|---|"]
    lines += [f"| {c} | {info[c][0]} | {info[c][1]:g} | {info[c][2]:g} |" for c in coins]

    for mode in ("optimistic", "conservative"):
        lines += ["", f"## Risk of daily P&L, {mode} fills", "",
                  "| Coin | Strategy | Mean | Sharpe (ann.) | Sortino (ann.) | Max drawdown | Worst day | CVaR 5% "
                  "| Days > 0 | P&L from best 10% of days | Mean without best 5 days | Lag-1 autocorr |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for c in coins:
            for s, short in STRATS.items():
                x = series[mode].get((c, s))
                if x is None:
                    continue
                r = risk_summary(x)
                # Ratios past these limits only say "almost no losing days" or "losses offset most of it".
                r["sortino_ann"] = min(r["sortino_ann"], 100.0) if not np.isnan(r["sortino_ann"]) else np.nan
                r["top10_share"] = min(r["top10_share"], 1.0) if not np.isnan(r["top10_share"]) else np.nan
                f = lambda k, spec="{:,.1f}": "n/a" if np.isnan(r[k]) else spec.format(r[k])  # noqa: E731
                lines.append(f"| {c} | {short} | {f('mean')} | {f('sharpe_ann', '{:.1f}')} | {f('sortino_ann', '{:.1f}')} "
                             f"| {f('max_drawdown', '{:,.0f}')} | {f('worst_day', '{:,.0f}')} | {f('cvar5', '{:,.0f}')} "
                             f"| {f('positive_share', '{:.0%}')} | {f('top10_share', '{:.0%}')} | {f('mean_ex_best5')} "
                             f"| {f('lag1_autocorr', '{:+.2f}')} |")

        comp = comparison_rows(series[mode], args.block)
        lines += ["", f"## Do the models help? Paired differences, {mode} fills", "",
                  f"{len(comp)} comparisons in this family. p is two-sided, from the block bootstrap; "
                  "Holm p corrects for every row of this table. Significant means Holm p < 0.05.", "",
                  "| Coin | Comparison | Days | Mean per day | Day bootstrap 95% | Block bootstrap 95% (block) | p | Holm p | Significant |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for r in comp.itertuples():
            lines.append(f"| {r.coin} | {r.comparison} | {r.days} | {r.mean:+,.1f} | {fmt_ci(r.iid)} | "
                         f"{fmt_ci(r.block)} ({r.block_len} d) | {r.p:.4f} | {r.p_holm:.4f} | "
                         f"{'yes' if r.p_holm < 0.05 else 'no'} |")

    lines += ["", "## Cascade by volatility regime, optimistic fills", "",
              "Terciles of the second leg's daily realised volatility over each coin's validation days.", "",
              "| Coin | Calm | Normal | Volatile |", "|---|---|---|---|"]
    for c in coins:
        r = regimes.get(c) or {}
        cell = lambda k: f"{r[k][0]:,.1f} ({r[k][1]} d)" if k in r else "n/a"  # noqa: E731
        lines.append(f"| {c} | {cell('calm')} | {cell('normal')} | {cell('volatile')} |")

    out = cfg.reports_dir / "risk" / f"risk{args.tag}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nwritten to {Path(out)}")


if __name__ == "__main__":
    main()
