# Risk and robustness: v10_real run, $50k cap

Realised P&L per validation day (USD), positions, funding and the close accounted (analysis/inventory_check.py). Every validation day counts, $0 without a trade. These are development days and the design was chosen on them: nothing here is out of sample. Sharpe and Sortino are annualised from daily values with 365 days; they describe the scored days, not a live year. Sortino is shown at most 100 and the best days' share at most 100% (100% can mean more than all of it, when the other days lose). Command: `python analysis/risk_report.py --tag _v10_real`.

| Coin | Validation days | Fee per leg (avg, bps) | Latency (ms) |
|---|---|---|---|
| AAVE | 64 | 2.35 | 50 |
| ARB | 73 | 2.35 | 50 |
| BTC | 205 | 2.35 | 50 |
| DOGE | 73 | 2.35 | 50 |
| ETH | 180 | 2.35 | 50 |
| SOL | 68 | 2.35 | 50 |
| TIA | 42 | 2.35 | 50 |
| WLD | 71 | 2.35 | 50 |
| XRP | 73 | 2.35 | 50 |

## Risk of daily P&L, optimistic fills

| Coin | Strategy | Mean | Sharpe (ann.) | Sortino (ann.) | Max drawdown | Worst day | CVaR 5% | Days > 0 | P&L from best 10% of days | Mean without best 5 days | Lag-1 autocorr |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AAVE | Cascade | 5.3 | 7.9 | 26.2 | 35 | -19 | -14 | 77% | 71% | 2.2 | +0.23 |
| AAVE | Slow always | 6.5 | 10.6 | 53.5 | 17 | -15 | -8 | 81% | 57% | 3.6 | +0.21 |
| AAVE | Gap size only | 2.5 | 6.8 | 23.1 | 20 | -12 | -7 | 45% | 79% | 0.9 | +0.17 |
| ARB | Cascade | 4.0 | 6.2 | 19.1 | 57 | -15 | -13 | 60% | 89% | 1.3 | +0.20 |
| ARB | Slow always | 4.1 | 5.6 | 16.9 | 63 | -18 | -15 | 63% | 100% | 1.0 | +0.11 |
| ARB | Gap size only | 1.4 | 3.6 | 9.1 | 42 | -13 | -11 | 38% | 100% | -0.1 | +0.22 |
| BTC | Cascade | 19.9 | 5.2 | 10.3 | 543 | -521 | -64 | 64% | 77% | 12.1 | +0.42 |
| BTC | Slow always | 19.8 | 5.2 | 10.4 | 544 | -519 | -63 | 63% | 77% | 12.0 | +0.42 |
| BTC | Gap size only | 7.8 | 4.9 | 20.8 | 110 | -86 | -22 | 34% | 90% | 4.0 | +0.43 |
| DOGE | Cascade | 1.4 | 1.1 | 1.7 | 237 | -82 | -54 | 48% | 100% | -3.1 | -0.11 |
| DOGE | Slow always | 4.3 | 3.8 | 9.2 | 112 | -36 | -28 | 45% | 100% | -0.0 | -0.08 |
| DOGE | Gap size only | -2.2 | -1.1 | -1.3 | 362 | -275 | -90 | 27% | n/a | -5.7 | +0.00 |
| ETH | Cascade | 15.6 | 8.6 | 52.0 | 85 | -41 | -21 | 63% | 59% | 11.0 | +0.08 |
| ETH | Slow always | 15.5 | 8.6 | 47.5 | 87 | -47 | -22 | 62% | 59% | 11.0 | +0.07 |
| ETH | Gap size only | 7.1 | 6.5 | 42.0 | 49 | -27 | -11 | 43% | 78% | 4.2 | +0.06 |
| SOL | Cascade | 33.6 | 11.5 | 100.0 | 27 | -21 | -16 | 88% | 53% | 20.3 | +0.56 |
| SOL | Slow always | 34.2 | 11.6 | 100.0 | 27 | -21 | -16 | 88% | 53% | 20.9 | +0.55 |
| SOL | Gap size only | 16.1 | 9.0 | 81.3 | 31 | -16 | -13 | 62% | 67% | 7.7 | +0.47 |
| TIA | Cascade | 29.2 | 18.1 | 100.0 | 1 | -1 | -0 | 98% | 40% | 19.9 | +0.44 |
| TIA | Slow always | 29.6 | 18.1 | 100.0 | 1 | -1 | -0 | 98% | 40% | 20.1 | +0.44 |
| TIA | Gap size only | 7.7 | 12.1 | 100.0 | 5 | -5 | -3 | 81% | 58% | 3.7 | -0.04 |
| WLD | Cascade | 25.3 | 11.9 | 100.0 | 20 | -20 | -8 | 65% | 53% | 16.8 | +0.45 |
| WLD | Slow always | 29.1 | 12.8 | 100.0 | 37 | -20 | -15 | 79% | 50% | 20.0 | +0.42 |
| WLD | Gap size only | 2.1 | 3.0 | 9.8 | 70 | -20 | -14 | 24% | 100% | -0.6 | +0.41 |
| XRP | Cascade | 7.6 | 3.8 | 12.8 | 114 | -60 | -40 | 49% | 100% | 0.2 | -0.04 |
| XRP | Slow always | 2.9 | 1.5 | 3.1 | 280 | -78 | -64 | 42% | 100% | -4.7 | +0.09 |
| XRP | Gap size only | -12.3 | -2.9 | -2.9 | 952 | -655 | -234 | 12% | n/a | -14.9 | -0.03 |

## Do the models help? Paired differences, optimistic fills

18 comparisons in this family. p is two-sided, from the block bootstrap; Holm p corrects for every row of this table. Significant means Holm p < 0.05.

| Coin | Comparison | Days | Mean per day | Day bootstrap 95% | Block bootstrap 95% (block) | p | Holm p | Significant |
|---|---|---|---|---|---|---|---|---|
| AAVE | Cascade − Gap size only | 64 | +2.8 | [+0.7, +5.2] | [+0.5, +5.1] (4 d) | 0.0190 | 0.2618 | no |
| AAVE | Cascade − Slow always | 64 | -1.2 | [-2.2, -0.4] | [-2.6, -0.2] (4 d) | 0.0523 | 0.4560 | no |
| ARB | Cascade − Gap size only | 73 | +2.6 | [+0.4, +5.1] | [+0.2, +5.3] (4 d) | 0.0456 | 0.4560 | no |
| ARB | Cascade − Slow always | 73 | -0.1 | [-1.4, +0.8] | [-1.3, +0.7] (4 d) | 0.8516 | 1.0000 | no |
| BTC | Cascade − Gap size only | 205 | +12.1 | [+4.0, +19.1] | [+2.7, +22.5] (6 d) | 0.0187 | 0.2618 | no |
| BTC | Cascade − Slow always | 205 | +0.1 | [-0.1, +0.2] | [-0.1, +0.2] (6 d) | 0.5178 | 1.0000 | no |
| DOGE | Cascade − Gap size only | 73 | +3.5 | [-3.7, +13.3] | [-3.1, +13.0] (4 d) | 0.4124 | 1.0000 | no |
| DOGE | Cascade − Slow always | 73 | -3.0 | [-5.7, -0.7] | [-6.3, -0.4] (4 d) | 0.0459 | 0.4560 | no |
| ETH | Cascade − Gap size only | 180 | +8.5 | [+5.5, +11.7] | [+5.0, +12.4] (6 d) | 0.0002 | 0.0034 | yes |
| ETH | Cascade − Slow always | 180 | +0.1 | [-0.4, +0.6] | [-0.3, +0.6] (6 d) | 0.6655 | 1.0000 | no |
| SOL | Cascade − Gap size only | 68 | +17.5 | [+11.6, +24.3] | [+9.4, +27.9] (4 d) | 0.0008 | 0.0120 | yes |
| SOL | Cascade − Slow always | 68 | -0.6 | [-1.7, +0.0] | [-1.6, +0.0] (4 d) | 0.1231 | 0.6154 | no |
| TIA | Cascade − Gap size only | 42 | +21.5 | [+15.0, +28.8] | [+12.7, +32.6] (3 d) | 0.0001 | 0.0018 | yes |
| TIA | Cascade − Slow always | 42 | -0.4 | [-0.7, -0.1] | [-0.8, -0.1] (3 d) | 0.0265 | 0.3180 | no |
| WLD | Cascade − Gap size only | 71 | +23.2 | [+15.3, +32.2] | [+12.4, +36.3] (4 d) | 0.0004 | 0.0064 | yes |
| WLD | Cascade − Slow always | 71 | -3.9 | [-7.1, -1.0] | [-7.7, -0.6] (4 d) | 0.0320 | 0.3520 | no |
| XRP | Cascade − Gap size only | 73 | +19.9 | [+3.0, +43.6] | [+1.7, +44.4] (4 d) | 0.0599 | 0.4560 | no |
| XRP | Cascade − Slow always | 73 | +4.8 | [-0.0, +10.2] | [+0.3, +11.2] (4 d) | 0.0763 | 0.4578 | no |

## Risk of daily P&L, conservative fills

| Coin | Strategy | Mean | Sharpe (ann.) | Sortino (ann.) | Max drawdown | Worst day | CVaR 5% | Days > 0 | P&L from best 10% of days | Mean without best 5 days | Lag-1 autocorr |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AAVE | Cascade | -0.2 | -5.7 | -5.5 | 10 | -3 | -2 | 2% | n/a | -0.2 | -0.09 |
| AAVE | Slow always | -0.1 | -3.1 | -3.8 | 13 | -4 | -3 | 9% | n/a | -0.3 | -0.03 |
| AAVE | Gap size only | 0.0 | n/a | n/a | 0 | 0 | 0 | 0% | n/a | 0.0 | n/a |
| ARB | Cascade | -0.1 | -3.2 | -3.2 | 7 | -5 | -2 | 0% | n/a | -0.1 | +0.20 |
| ARB | Slow always | -2.0 | -10.3 | -9.1 | 150 | -19 | -14 | 7% | n/a | -2.2 | +0.34 |
| ARB | Gap size only | -1.2 | -6.2 | -6.7 | 89 | -15 | -11 | 7% | n/a | -1.7 | +0.07 |
| BTC | Cascade | -0.7 | -3.3 | -3.5 | 144 | -38 | -13 | 3% | n/a | -0.9 | -0.00 |
| BTC | Slow always | -1.2 | -3.9 | -4.1 | 248 | -54 | -19 | 7% | n/a | -1.6 | +0.04 |
| BTC | Gap size only | -0.4 | -3.1 | -3.2 | 89 | -24 | -9 | 1% | n/a | -0.5 | -0.18 |
| DOGE | Cascade | 0.4 | 2.7 | 21.2 | 4 | -3 | -1 | 3% | 100% | -0.1 | -0.02 |
| DOGE | Slow always | -1.7 | -8.2 | -7.9 | 123 | -18 | -14 | 5% | n/a | -2.0 | +0.06 |
| DOGE | Gap size only | -1.6 | -5.8 | -5.8 | 114 | -33 | -18 | 3% | n/a | -1.8 | -0.05 |
| ETH | Cascade | -0.6 | -3.5 | -3.5 | 110 | -31 | -11 | 1% | n/a | -0.6 | +0.04 |
| ETH | Slow always | -0.6 | -3.9 | -4.0 | 113 | -35 | -9 | 2% | n/a | -0.7 | -0.05 |
| ETH | Gap size only | 0.0 | n/a | n/a | 0 | 0 | 0 | 0% | n/a | 0.0 | n/a |
| SOL | Cascade | -0.1 | -1.3 | -2.1 | 19 | -6 | -4 | 6% | n/a | -0.4 | -0.29 |
| SOL | Slow always | -0.4 | -1.6 | -2.3 | 57 | -22 | -12 | 16% | n/a | -1.5 | +0.08 |
| SOL | Gap size only | -1.0 | -4.9 | -5.4 | 77 | -14 | -12 | 12% | n/a | -1.5 | +0.10 |
| TIA | Cascade | -0.1 | -1.1 | -1.3 | 10 | -4 | -3 | 40% | n/a | -0.2 | +0.37 |
| TIA | Slow always | -0.1 | -1.1 | -1.2 | 10 | -4 | -3 | 43% | n/a | -0.2 | +0.43 |
| TIA | Gap size only | -0.2 | -5.4 | -5.3 | 10 | -5 | -2 | 0% | n/a | -0.3 | +0.16 |
| WLD | Cascade | 0.0 | 0.2 | 0.4 | 13 | -8 | -3 | 1% | 100% | -0.2 | -0.38 |
| WLD | Slow always | -1.4 | -7.2 | -6.8 | 99 | -21 | -14 | 4% | n/a | -1.5 | +0.09 |
| WLD | Gap size only | -0.3 | -4.5 | -4.8 | 24 | -7 | -5 | 3% | n/a | -0.4 | +0.27 |
| XRP | Cascade | -0.5 | -3.4 | -3.3 | 35 | -23 | -8 | 0% | n/a | -0.5 | +0.08 |
| XRP | Slow always | -2.6 | -6.2 | -6.0 | 192 | -61 | -26 | 1% | n/a | -3.0 | -0.01 |
| XRP | Gap size only | -0.3 | -4.7 | -4.6 | 19 | -6 | -4 | 0% | n/a | -0.3 | -0.06 |

## Do the models help? Paired differences, conservative fills

18 comparisons in this family. p is two-sided, from the block bootstrap; Holm p corrects for every row of this table. Significant means Holm p < 0.05.

| Coin | Comparison | Days | Mean per day | Day bootstrap 95% | Block bootstrap 95% (block) | p | Holm p | Significant |
|---|---|---|---|---|---|---|---|---|
| AAVE | Cascade − Gap size only | 64 | -0.2 | [-0.3, -0.0] | [-0.3, -0.1] (4 d) | 0.0060 | 0.0900 | no |
| AAVE | Cascade − Slow always | 64 | -0.0 | [-0.2, +0.2] | [-0.2, +0.1] (4 d) | 0.9197 | 1.0000 | no |
| ARB | Cascade − Gap size only | 73 | +1.1 | [+0.3, +2.0] | [+0.2, +2.1] (4 d) | 0.0195 | 0.2340 | no |
| ARB | Cascade − Slow always | 73 | +1.9 | [+1.1, +2.9] | [+0.9, +3.2] (4 d) | 0.0022 | 0.0396 | yes |
| BTC | Cascade − Gap size only | 205 | -0.3 | [-0.9, +0.3] | [-0.9, +0.3] (6 d) | 0.3760 | 1.0000 | no |
| BTC | Cascade − Slow always | 205 | +0.5 | [-0.2, +1.3] | [-0.2, +1.4] (6 d) | 0.2074 | 1.0000 | no |
| DOGE | Cascade − Gap size only | 73 | +2.0 | [+0.9, +3.3] | [+0.7, +3.4] (4 d) | 0.0044 | 0.0704 | no |
| DOGE | Cascade − Slow always | 73 | +2.1 | [+1.2, +3.2] | [+0.9, +3.5] (4 d) | 0.0034 | 0.0578 | no |
| ETH | Cascade − Gap size only | 180 | -0.6 | [-1.1, -0.2] | [-1.1, -0.2] (6 d) | 0.0138 | 0.1794 | no |
| ETH | Cascade − Slow always | 180 | +0.0 | [-0.3, +0.3] | [-0.3, +0.3] (6 d) | 0.8237 | 1.0000 | no |
| SOL | Cascade − Gap size only | 68 | +0.8 | [+0.1, +1.7] | [-0.0, +1.9] (4 d) | 0.0764 | 0.7639 | no |
| SOL | Cascade − Slow always | 68 | +0.3 | [-1.0, +1.7] | [-0.8, +1.7] (4 d) | 0.6215 | 1.0000 | no |
| TIA | Cascade − Gap size only | 42 | +0.2 | [-0.1, +0.4] | [-0.0, +0.4] (3 d) | 0.1059 | 0.9530 | no |
| TIA | Cascade − Slow always | 42 | -0.0 | [-0.1, +0.0] | [-0.1, +0.1] (3 d) | 0.9461 | 1.0000 | no |
| WLD | Cascade − Gap size only | 71 | +0.3 | [-0.1, +0.9] | [-0.1, +0.9] (4 d) | 0.2152 | 1.0000 | no |
| WLD | Cascade − Slow always | 71 | +1.4 | [+0.6, +2.4] | [+0.5, +2.5] (4 d) | 0.0082 | 0.1148 | no |
| XRP | Cascade − Gap size only | 73 | -0.2 | [-1.0, +0.3] | [-1.0, +0.4] (4 d) | 0.5517 | 1.0000 | no |
| XRP | Cascade − Slow always | 73 | +2.2 | [+0.2, +4.4] | [+0.2, +4.6] (4 d) | 0.0548 | 0.6027 | no |

## Cascade by volatility regime, optimistic fills

Terciles of the second leg's daily realised volatility over each coin's validation days.

| Coin | Calm | Normal | Volatile |
|---|---|---|---|
| AAVE | 0.3 (22 d) | 2.8 (21 d) | 13.1 (21 d) |
| ARB | -0.1 (25 d) | 3.6 (23 d) | 8.4 (25 d) |
| BTC | 2.6 (69 d) | 9.6 (68 d) | 47.8 (68 d) |
| DOGE | -3.0 (25 d) | 1.1 (24 d) | 6.1 (24 d) |
| ETH | 4.6 (60 d) | 9.9 (60 d) | 32.3 (60 d) |
| SOL | 8.3 (23 d) | 27.7 (22 d) | 64.5 (23 d) |
| TIA | 10.9 (14 d) | 22.8 (14 d) | 53.8 (14 d) |
| WLD | 7.2 (24 d) | 11.2 (23 d) | 56.8 (24 d) |
| XRP | 2.5 (24 d) | -1.8 (25 d) | 22.6 (24 d) |
