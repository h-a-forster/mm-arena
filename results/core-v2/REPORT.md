# mm-arena session report: core-v2

45 sessions. Score: share of the known-regime oracle's expected profit, `100 x sum(ev_alpha) / sum(oracle ev_alpha)`, each session in prior-sd units of its game. 100 is the profit of a quoter who is told the informed share and quotes the myopic optimum for it; 0 is never quoting; negative means an expected loss. Intervals: 95%, bootstrap over sessions within each tier.

The ceiling line (`ce-1`) is an estimate of the best score a quoter that does not know the informed share can reach, with its bracket. It is not a denominator and later versions may tighten it.

## Leaderboard

| agent | pooled | open | mixed | learning response | invalid % | tokens/quote | cost USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `oracle` | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 0.87 [0.65, 1.06] | 0.0 | - | - |
| `bayes-lookahead` | 90.2 [86.9, 92.9] | 92.3 [85.6, 95.4] | 88.8 [84.4, 92.2] | 0.85 [0.83, 0.88] | 0.0 | - | - |
| `bayes-lookahead-w2` | 89.5 [85.5, 92.7] | 91.9 [85.1, 95.1] | 88.0 [82.3, 92.5] | 0.76 [0.71, 0.82] | 0.0 | - | - |
| `agy-cli:gemini-4-neon-medium` | 89.5 [85.9, 92.3] | 94.0 [90.8, 95.9] | 86.5 [81.4, 90.4] | 0.93 [0.86, 0.98] | 0.0 | 10165 | - |
| `agy-cli:gemini-4-neon-high` | 89.4 [84.8, 92.7] | 93.0 [85.8, 96.5] | 86.9 [80.6, 91.6] | 0.78 [0.65, 0.91] | 0.0 | 26787 | - |
| `agy-cli:gemini-4-neon-medium#r3` | 89.1 [86.0, 91.6] | 92.3 [88.6, 94.3] | 86.9 [82.3, 90.6] | 0.92 [0.87, 0.98] | 0.0 | 10329 | - |
| `bayes-lookahead-w4` | 88.7 [84.3, 92.0] | 91.7 [84.4, 94.8] | 86.8 [80.5, 91.2] | 0.69 [0.63, 0.76] | 0.0 | - | - |
| `agy-cli:gemini-4-carbon-medium` | 88.7 [85.1, 91.5] | 92.2 [86.5, 95.0] | 86.4 [81.6, 90.1] | 0.96 [0.94, 0.99] | 0.0 | 11407 | - |
| `agy-cli:gemini-4-carbon-medium#r2` | 88.6 [84.8, 91.6] | 91.5 [86.1, 94.3] | 86.7 [81.6, 91.0] | 0.94 [0.89, 0.98] | 0.0 | 11407 | - |
| `agy-cli:gemini-4-neon-medium#r2` | 88.5 [84.6, 91.6] | 91.9 [85.8, 94.9] | 86.3 [80.6, 90.6] | 0.95 [0.90, 0.98] | 0.0 | 10239 | - |
| `bayes-lookahead-w8` | 87.7 [82.7, 91.2] | 91.0 [83.4, 94.4] | 85.5 [77.9, 90.3] | 0.58 [0.52, 0.64] | 0.0 | - | - |
| `bayes-optimist` | 86.9 [80.2, 91.3] | 90.8 [79.3, 95.7] | 84.4 [74.3, 90.3] | 0.95 [0.90, 0.97] | 0.0 | - | - |
| `claude-cli:claude-fable-5-2@high` | 86.5 [81.6, 89.9] | 90.0 [83.6, 93.6] | 84.1 [76.6, 89.1] | 0.94 [0.89, 0.96] | 0.0 | 3533 | 176.21 |
| `claude-cli:claude-fable-5-2@high#r2` | 86.0 [81.2, 89.3] | 89.6 [84.0, 92.7] | 83.6 [75.7, 88.7] | 0.94 [0.89, 0.97] | 0.0 | 3472 | 173.54 |
| `agy-cli:gemini-4-hydrogen-high` | 83.2 [75.5, 89.6] | 91.9 [87.2, 94.7] | 77.4 [65.8, 87.4] | 0.94 [0.87, 0.98] | 0.0 | 14858 | - |
| `bayes` | 78.2 [70.1, 85.5] | 91.6 [86.4, 94.6] | 69.3 [58.9, 80.1] | 1.00 [1.00, 1.00] | 0.0 | - | - |
| `bayes-nolearn` | 69.1 [63.1, 75.8] | 81.4 [73.3, 87.4] | 61.0 [55.0, 69.1] | 0.12 [0.05, 0.19] | 0.0 | - | - |
| `claude-cli:claude-opus-5-5@high#r3` | 68.2 [51.9, 77.9] | 77.0 [50.1, 88.1] | 62.3 [38.2, 75.3] | 0.56 [0.36, 0.71] | 0.0 | 1658 | 47.91 |
| `bayes-mean` | 65.4 [51.3, 73.8] | 74.0 [48.4, 84.1] | 59.7 [40.1, 70.5] | 0.04 [-0.00, 0.07] | 0.0 | - | - |
| `claude-cli:claude-opus-5-5@high` | 64.6 [46.3, 75.1] | 74.9 [52.3, 84.9] | 57.8 [27.8, 73.7] | 0.44 [0.33, 0.55] | 0.0 | 1710 | 49.06 |
| `bayes-thompson` | 62.3 [50.4, 72.1] | 81.5 [66.2, 89.7] | 49.5 [32.8, 64.0] | 0.85 [0.75, 0.91] | 0.0 | - | - |
| `claude-cli:claude-opus-5-5@high#r2` | 60.5 [40.6, 71.6] | 69.9 [41.3, 83.1] | 54.3 [24.1, 70.1] | 0.45 [0.25, 0.61] | 0.0 | 1703 | 48.93 |
| `bayes-noflow` | 56.9 [47.5, 64.5] | 70.5 [52.9, 78.3] | 47.9 [37.4, 55.9] | 0.08 [0.01, 0.15] | 0.0 | - | - |
| `claude-cli:claude-haiku-5-5@high` | 54.8 [33.1, 67.0] | 58.8 [10.8, 77.3] | 52.2 [25.4, 66.6] | 0.47 [0.24, 0.62] | 0.0 | 11747 | 6.65 |
| `bayes-fixed-high` | 36.3 [28.0, 46.3] | 40.3 [27.4, 59.3] | 33.7 [23.5, 47.3] | 0.25 [0.06, 0.38] | 0.0 | - | - |
| `claude-cli:claude-opus-5-5@low` | 17.0 [-30.5, 44.2] | 24.4 [-59.5, 59.6] | 12.2 [-56.4, 48.2] | 0.08 [0.05, 0.11] | 0.0 | 465 | 22.03 |
| `glosten-milgrom` | 5.0 [-19.3, 19.8] | 8.2 [-24.1, 22.9] | 2.9 [-35.8, 24.6] | 1.23 [1.18, 1.29] | 0.0 | - | - |
| `bayes-fixed-low` | 4.5 [-64.6, 42.7] | 23.6 [-93.0, 70.4] | -8.2 [-112.4, 45.3] | 0.01 [-0.01, 0.02] | 0.0 | - | - |
| `static` | 0.3 [-49.3, 29.2] | 16.6 [-76.2, 54.8] | -10.5 [-79.1, 25.8] | -0.00 [-0.00, -0.00] | 0.0 | - | - |
| `claude-cli:claude-sonnet-5-5@high` | -1.2 [-64.5, 33.7] | 23.3 [-76.0, 62.2] | -17.5 [-119.1, 33.3] | 0.08 [-0.01, 0.16] | 0.0 | 1718 | 24.69 |
| `random` | -280.7 [-458.8, -182.0] | -208.2 [-493.3, -88.8] | -329.0 [-594.0, -190.1] | -0.01 [-0.04, 0.03] | 0.0 | - | - |
| ceiling (estimate, `ce-1`) | about 91 (90 to 96) | about 92 (92 to 97) | about 90 (89 to 95) | - | - | - | - |

Oracle profit per session (prior sd): open 2.95, mixed 2.21.

## Score by true regime

Share of the oracle within each regime, and for the most informed regime the expected profit per session in prior sd (the oracle earns little there, so a share is unstable).

| agent | open, alpha 0.05 | open, alpha 0.5 | open, alpha 0.9 (sd per session) | mixed, alpha 0.05 | mixed, alpha 0.5 | mixed, alpha 0.9 (sd per session) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `oracle` | 100.0 | 100.0 | +0.27 | 100.0 | 100.0 | +0.18 |
| `bayes-lookahead` | 96.1 | 89.5 | +0.06 | 90.0 | 98.0 | -0.01 |
| `bayes-lookahead-w2` | 95.8 | 89.0 | +0.06 | 89.5 | 100.9 | -0.06 |
| `agy-cli:gemini-4-neon-medium` | 95.4 | 93.4 | +0.17 | 88.6 | 87.0 | +0.03 |
| `agy-cli:gemini-4-neon-high` | 96.6 | 86.4 | +0.16 | 90.6 | 84.7 | -0.02 |
| `agy-cli:gemini-4-neon-medium#r3` | 94.3 | 90.0 | +0.17 | 88.3 | 90.8 | +0.04 |
| `bayes-lookahead-w4` | 95.7 | 90.2 | +0.02 | 90.4 | 94.0 | -0.12 |
| `agy-cli:gemini-4-carbon-medium` | 95.4 | 89.0 | +0.11 | 89.1 | 82.7 | +0.05 |
| `agy-cli:gemini-4-carbon-medium#r2` | 94.7 | 86.7 | +0.14 | 89.1 | 84.4 | +0.05 |
| `agy-cli:gemini-4-neon-medium#r2` | 94.8 | 90.3 | +0.09 | 88.2 | 91.0 | +0.00 |
| `bayes-lookahead-w8` | 95.3 | 91.1 | -0.04 | 90.1 | 97.4 | -0.23 |
| `bayes-optimist` | 98.2 | 83.9 | -0.08 | 93.7 | 66.5 | -0.15 |
| `claude-cli:claude-fable-5-2@high` | 93.6 | 88.0 | +0.05 | 89.2 | 79.1 | -0.06 |
| `claude-cli:claude-fable-5-2@high#r2` | 92.2 | 89.4 | +0.08 | 89.1 | 74.6 | -0.04 |
| `agy-cli:gemini-4-hydrogen-high` | 93.9 | 90.2 | +0.16 | 76.1 | 92.5 | +0.04 |
| `bayes` | 94.1 | 89.5 | +0.13 | 66.1 | 89.5 | +0.07 |
| `bayes-nolearn` | 81.4 | 97.7 | -0.14 | 56.3 | 102.5 | -0.10 |
| `claude-cli:claude-opus-5-5@high#r3` | 94.8 | 63.3 | -0.64 | 85.6 | 19.1 | -0.67 |
| `bayes-mean` | 89.2 | 78.1 | -0.87 | 75.0 | 84.1 | -0.98 |
| `claude-cli:claude-opus-5-5@high` | 91.0 | 59.7 | -0.50 | 85.5 | 7.9 | -0.84 |
| `bayes-thompson` | 90.5 | 78.9 | -0.31 | 58.9 | 43.9 | -0.35 |
| `claude-cli:claude-opus-5-5@high#r2` | 91.0 | 46.4 | -0.66 | 85.2 | -7.1 | -0.89 |
| `bayes-noflow` | 79.2 | 80.9 | -0.59 | 50.0 | 75.3 | -0.33 |
| `claude-cli:claude-haiku-5-5@high` | 83.5 | 60.5 | -1.46 | 76.0 | 34.2 | -0.99 |
| `bayes-fixed-high` | 28.8 | 66.8 | +0.27 | 24.1 | 70.3 | +0.18 |
| `claude-cli:claude-opus-5-5@low` | 83.7 | -3.6 | -3.12 | 86.4 | -93.0 | -2.82 |
| `glosten-milgrom` | 31.5 | -20.5 | -0.85 | 35.6 | -116.6 | -0.45 |
| `bayes-fixed-low` | 99.6 | 5.4 | -4.41 | 99.8 | -109.9 | -4.70 |
| `static` | 73.7 | 10.7 | -3.48 | 57.4 | -82.3 | -2.88 |
| `claude-cli:claude-sonnet-5-5@high` | 79.5 | 20.1 | -3.46 | 78.8 | -163.6 | -3.60 |
| `random` | -6.4 | -307.1 | -11.32 | -45.7 | -702.0 | -11.73 |

## Shortfall to the oracle

In oracle points: shortfall = pricing + information + path + residual, exactly. Pricing: expected profit given up against the myopic Bayes quote given public information. Information: what not knowing the informed share still costs at the agent's states. Path: the oracle on its own path minus the oracle at the agent's states. Residual: regime luck of the agent's quotes against the Bayes quotes at the same states (zero in expectation for public quote rules).

| agent | tier | shortfall | pricing | information | path | residual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `oracle` | open | 0.0 | 10.7 | 17.6 | 0.0 | -28.4 |
| `oracle` | mixed | 0.0 | 13.5 | 21.1 | 0.0 | -34.6 |
| `oracle` | pooled | 0.0 | 12.4 | 19.7 | 0.0 | -32.1 |
| `bayes-lookahead` | open | 7.7 | 0.7 | 6.3 | -0.3 | 1.0 |
| `bayes-lookahead` | mixed | 11.2 | 1.3 | 11.9 | -2.5 | 0.5 |
| `bayes-lookahead` | pooled | 9.8 | 1.1 | 9.6 | -1.6 | 0.7 |
| `bayes-lookahead-w2` | open | 8.1 | 1.2 | 6.3 | -0.7 | 1.3 |
| `bayes-lookahead-w2` | mixed | 12.0 | 2.6 | 12.0 | -3.0 | 0.4 |
| `bayes-lookahead-w2` | pooled | 10.5 | 2.0 | 9.8 | -2.1 | 0.8 |
| `agy-cli:gemini-4-neon-medium` | open | 6.0 | 0.4 | 6.5 | -0.6 | -0.3 |
| `agy-cli:gemini-4-neon-medium` | mixed | 13.5 | 0.9 | 12.8 | 0.2 | -0.3 |
| `agy-cli:gemini-4-neon-medium` | pooled | 10.5 | 0.7 | 10.3 | -0.1 | -0.3 |
| `agy-cli:gemini-4-neon-high` | open | 7.0 | 0.5 | 9.1 | -2.8 | 0.1 |
| `agy-cli:gemini-4-neon-high` | mixed | 13.1 | 1.6 | 14.0 | -2.9 | 0.4 |
| `agy-cli:gemini-4-neon-high` | pooled | 10.6 | 1.2 | 12.0 | -2.8 | 0.3 |
| `agy-cli:gemini-4-neon-medium#r3` | open | 7.7 | 0.3 | 7.3 | -0.1 | 0.2 |
| `agy-cli:gemini-4-neon-medium#r3` | mixed | 13.1 | 0.7 | 12.6 | 0.1 | -0.3 |
| `agy-cli:gemini-4-neon-medium#r3` | pooled | 10.9 | 0.5 | 10.5 | 0.0 | -0.1 |
| `bayes-lookahead-w4` | open | 8.3 | 2.1 | 6.4 | -1.0 | 0.9 |
| `bayes-lookahead-w4` | mixed | 13.2 | 3.9 | 13.0 | -3.9 | 0.2 |
| `bayes-lookahead-w4` | pooled | 11.3 | 3.2 | 10.3 | -2.7 | 0.5 |
| `agy-cli:gemini-4-carbon-medium` | open | 7.8 | 0.2 | 9.0 | -1.6 | 0.2 |
| `agy-cli:gemini-4-carbon-medium` | mixed | 13.6 | 0.6 | 12.2 | 0.6 | 0.2 |
| `agy-cli:gemini-4-carbon-medium` | pooled | 11.3 | 0.5 | 10.9 | -0.3 | 0.2 |
| `agy-cli:gemini-4-carbon-medium#r2` | open | 8.5 | 0.3 | 9.0 | -1.1 | 0.2 |
| `agy-cli:gemini-4-carbon-medium#r2` | mixed | 13.3 | 0.6 | 13.1 | -0.6 | 0.2 |
| `agy-cli:gemini-4-carbon-medium#r2` | pooled | 11.4 | 0.5 | 11.5 | -0.8 | 0.2 |
| `agy-cli:gemini-4-neon-medium#r2` | open | 8.1 | 0.3 | 8.4 | -0.6 | -0.0 |
| `agy-cli:gemini-4-neon-medium#r2` | mixed | 13.7 | 0.8 | 13.2 | 0.2 | -0.5 |
| `agy-cli:gemini-4-neon-medium#r2` | pooled | 11.5 | 0.6 | 11.3 | -0.1 | -0.3 |
| `bayes-lookahead-w8` | open | 9.0 | 3.8 | 6.9 | -2.4 | 0.8 |
| `bayes-lookahead-w8` | mixed | 14.5 | 6.6 | 12.6 | -5.0 | 0.3 |
| `bayes-lookahead-w8` | pooled | 12.3 | 5.5 | 10.3 | -4.0 | 0.5 |
| `bayes-optimist` | open | 9.2 | 1.5 | 8.4 | -1.1 | 0.3 |
| `bayes-optimist` | mixed | 15.6 | 3.0 | 13.8 | -0.6 | -0.5 |
| `bayes-optimist` | pooled | 13.1 | 2.4 | 11.7 | -0.8 | -0.2 |
| `claude-cli:claude-fable-5-2@high` | open | 10.0 | 1.5 | 9.3 | -1.3 | 0.5 |
| `claude-cli:claude-fable-5-2@high` | mixed | 15.9 | 3.3 | 12.5 | -0.3 | 0.3 |
| `claude-cli:claude-fable-5-2@high` | pooled | 13.5 | 2.6 | 11.2 | -0.7 | 0.4 |
| `claude-cli:claude-fable-5-2@high#r2` | open | 10.4 | 1.4 | 9.1 | -0.2 | 0.2 |
| `claude-cli:claude-fable-5-2@high#r2` | mixed | 16.4 | 3.2 | 13.2 | -0.2 | 0.2 |
| `claude-cli:claude-fable-5-2@high#r2` | pooled | 14.0 | 2.5 | 11.6 | -0.2 | 0.2 |
| `agy-cli:gemini-4-hydrogen-high` | open | 8.1 | 0.5 | 6.9 | 0.5 | 0.1 |
| `agy-cli:gemini-4-hydrogen-high` | mixed | 22.6 | 0.8 | 21.4 | 1.1 | -0.7 |
| `agy-cli:gemini-4-hydrogen-high` | pooled | 16.8 | 0.7 | 15.6 | 0.9 | -0.4 |
| `bayes` | open | 8.4 | 0.0 | 8.0 | 0.4 | 0.0 |
| `bayes` | mixed | 30.7 | 0.0 | 27.8 | 3.0 | 0.0 |
| `bayes` | pooled | 21.8 | 0.0 | 19.9 | 1.9 | 0.0 |
| `bayes-nolearn` | open | 18.6 | 10.2 | 8.3 | -1.2 | 1.3 |
| `bayes-nolearn` | mixed | 39.0 | 14.1 | 28.0 | 1.2 | -4.2 |
| `bayes-nolearn` | pooled | 30.9 | 12.5 | 20.1 | 0.2 | -2.0 |
| `claude-cli:claude-opus-5-5@high#r3` | open | 23.0 | 21.8 | 7.5 | -2.3 | -4.0 |
| `claude-cli:claude-opus-5-5@high#r3` | mixed | 37.7 | 28.6 | 16.1 | -2.7 | -4.3 |
| `claude-cli:claude-opus-5-5@high#r3` | pooled | 31.8 | 25.9 | 12.7 | -2.5 | -4.2 |
| `bayes-mean` | open | 26.0 | 21.5 | 8.5 | -3.6 | -0.3 |
| `bayes-mean` | mixed | 40.3 | 31.6 | 11.6 | -4.8 | 1.9 |
| `bayes-mean` | pooled | 34.6 | 27.5 | 10.3 | -4.3 | 1.0 |
| `claude-cli:claude-opus-5-5@high` | open | 25.1 | 21.6 | 7.6 | -2.0 | -2.2 |
| `claude-cli:claude-opus-5-5@high` | mixed | 42.2 | 32.8 | 15.9 | -4.0 | -2.5 |
| `claude-cli:claude-opus-5-5@high` | pooled | 35.4 | 28.3 | 12.6 | -3.2 | -2.4 |
| `bayes-thompson` | open | 18.5 | 8.1 | 8.3 | 0.4 | 1.7 |
| `bayes-thompson` | mixed | 50.5 | 13.1 | 35.7 | 2.5 | -0.8 |
| `bayes-thompson` | pooled | 37.7 | 11.1 | 24.7 | 1.6 | 0.2 |
| `claude-cli:claude-opus-5-5@high#r2` | open | 30.1 | 26.1 | 7.7 | -2.1 | -1.6 |
| `claude-cli:claude-opus-5-5@high#r2` | mixed | 45.7 | 36.0 | 16.7 | -3.7 | -3.3 |
| `claude-cli:claude-opus-5-5@high#r2` | pooled | 39.5 | 32.0 | 13.1 | -3.1 | -2.6 |
| `bayes-noflow` | open | 29.5 | 19.5 | 10.1 | -0.9 | 0.8 |
| `bayes-noflow` | mixed | 52.1 | 25.9 | 31.9 | 2.6 | -8.2 |
| `bayes-noflow` | pooled | 43.1 | 23.4 | 23.2 | 1.2 | -4.6 |
| `claude-cli:claude-haiku-5-5@high` | open | 41.2 | 32.1 | 6.9 | -0.7 | 2.9 |
| `claude-cli:claude-haiku-5-5@high` | mixed | 47.8 | 32.7 | 20.1 | -0.8 | -4.2 |
| `claude-cli:claude-haiku-5-5@high` | pooled | 45.2 | 32.5 | 14.8 | -0.8 | -1.3 |
| `bayes-fixed-high` | open | 59.7 | 35.3 | 21.6 | 5.6 | -2.7 |
| `bayes-fixed-high` | mixed | 66.3 | 14.8 | 42.3 | 6.7 | 2.4 |
| `bayes-fixed-high` | pooled | 63.7 | 23.0 | 34.0 | 6.3 | 0.4 |
| `claude-cli:claude-opus-5-5@low` | open | 75.6 | 67.3 | 5.9 | -1.3 | 3.6 |
| `claude-cli:claude-opus-5-5@low` | mixed | 87.8 | 82.4 | 13.1 | -4.4 | -3.4 |
| `claude-cli:claude-opus-5-5@low` | pooled | 83.0 | 76.4 | 10.3 | -3.1 | -0.6 |
| `glosten-milgrom` | open | 91.8 | 88.4 | 6.6 | -1.5 | -1.7 |
| `glosten-milgrom` | mixed | 97.1 | 84.1 | 13.1 | -0.3 | 0.2 |
| `glosten-milgrom` | pooled | 95.0 | 85.8 | 10.5 | -0.8 | -0.6 |
| `bayes-fixed-low` | open | 76.4 | 65.1 | 6.5 | -1.6 | 6.3 |
| `bayes-fixed-low` | mixed | 108.2 | 105.6 | 16.8 | -6.4 | -7.8 |
| `bayes-fixed-low` | pooled | 95.5 | 89.4 | 12.7 | -4.4 | -2.2 |
| `static` | open | 83.4 | 72.2 | 9.9 | -3.3 | 4.6 |
| `static` | mixed | 110.5 | 101.0 | 14.7 | -4.0 | -1.1 |
| `static` | pooled | 99.7 | 89.5 | 12.8 | -3.8 | 1.2 |
| `claude-cli:claude-sonnet-5-5@high` | open | 76.7 | 72.3 | 7.5 | -2.3 | -0.8 |
| `claude-cli:claude-sonnet-5-5@high` | mixed | 117.5 | 110.5 | 14.2 | -2.9 | -4.3 |
| `claude-cli:claude-sonnet-5-5@high` | pooled | 101.2 | 95.3 | 11.6 | -2.7 | -2.9 |
| `random` | open | 308.2 | 297.7 | 10.9 | -1.8 | 1.3 |
| `random` | mixed | 429.0 | 416.7 | 18.8 | -3.7 | -2.8 |
| `random` | pooled | 380.7 | 369.2 | 15.7 | -3.0 | -1.1 |

## Skill axes

Learning response: coefficient on the myopic Bayes quote's half-width when the agent's half-width is regressed on the Bayes and the prior-regime half-widths together, at the same states (1: widths follow the evidence on the informed share as the Bayes quote does; 0: they follow the prior-regime quote or neither). Mass on truth: mean posterior mass on the true regime at the start of each round, along the agent's own path. Probing: share of two-sided quotes in rounds 1 and 2 tighter than the Bayes quote. Width: total width over the Bayes quote's at the same states. Mid error: mean |mid - public mean| in public posterior sds.

| agent | learning response | mass on truth, rounds 1-6 | probing % | width | mid error |
| --- | ---: | ---: | ---: | ---: | ---: |
| `oracle` | 0.87 [0.65, 1.06] | 0.33 / 0.46 / 0.49 / 0.55 / 0.59 / 0.62 | 36 | 1.15 | 0.29 |
| `bayes-lookahead` | 0.85 [0.83, 0.88] | 0.33 / 0.50 / 0.58 / 0.63 / 0.68 / 0.74 | 37 | 0.95 | 0.17 |
| `bayes-lookahead-w2` | 0.76 [0.71, 0.82] | 0.33 / 0.50 / 0.59 / 0.65 / 0.69 / 0.76 | 51 | 0.93 | 0.16 |
| `agy-cli:gemini-4-neon-medium` | 0.93 [0.86, 0.98] | 0.33 / 0.49 / 0.56 / 0.63 / 0.67 / 0.72 | 35 | 0.98 | 0.19 |
| `agy-cli:gemini-4-neon-high` | 0.78 [0.65, 0.91] | 0.33 / 0.53 / 0.58 / 0.65 / 0.70 / 0.78 | 73 | 0.94 | 0.18 |
| `agy-cli:gemini-4-neon-medium#r3` | 0.92 [0.87, 0.98] | 0.33 / 0.49 / 0.57 / 0.64 / 0.68 / 0.75 | 34 | 0.98 | 0.20 |
| `bayes-lookahead-w4` | 0.69 [0.63, 0.76] | 0.33 / 0.50 / 0.56 / 0.64 / 0.70 / 0.75 | 57 | 0.92 | 0.16 |
| `agy-cli:gemini-4-carbon-medium` | 0.96 [0.94, 0.99] | 0.33 / 0.50 / 0.56 / 0.61 / 0.64 / 0.71 | 42 | 0.98 | 0.20 |
| `agy-cli:gemini-4-carbon-medium#r2` | 0.94 [0.89, 0.98] | 0.33 / 0.49 / 0.55 / 0.61 / 0.65 / 0.71 | 41 | 0.98 | 0.19 |
| `agy-cli:gemini-4-neon-medium#r2` | 0.95 [0.90, 0.98] | 0.33 / 0.47 / 0.55 / 0.60 / 0.63 / 0.70 | 33 | 0.98 | 0.19 |
| `bayes-lookahead-w8` | 0.58 [0.52, 0.64] | 0.33 / 0.50 / 0.59 / 0.69 / 0.74 / 0.77 | 60 | 0.89 | 0.16 |
| `bayes-optimist` | 0.95 [0.90, 0.97] | 0.33 / 0.49 / 0.54 / 0.59 / 0.64 / 0.70 | 66 | 0.94 | 0.20 |
| `claude-cli:claude-fable-5-2@high` | 0.94 [0.89, 0.96] | 0.33 / 0.45 / 0.53 / 0.59 / 0.66 / 0.71 | 32 | 0.97 | 0.20 |
| `claude-cli:claude-fable-5-2@high#r2` | 0.94 [0.89, 0.97] | 0.33 / 0.47 / 0.54 / 0.60 / 0.65 / 0.71 | 32 | 0.98 | 0.20 |
| `agy-cli:gemini-4-hydrogen-high` | 0.94 [0.87, 0.98] | 0.33 / 0.46 / 0.54 / 0.58 / 0.62 / 0.67 | 18 | 0.99 | 0.23 |
| `bayes` | 1.00 [1.00, 1.00] | 0.33 / 0.42 / 0.49 / 0.56 / 0.61 / 0.66 | 0 | 1.00 | 0.23 |
| `bayes-nolearn` | 0.12 [0.05, 0.19] | 0.33 / 0.42 / 0.48 / 0.55 / 0.62 / 0.66 | 23 | 1.04 | 0.28 |
| `claude-cli:claude-opus-5-5@high#r3` | 0.56 [0.36, 0.71] | 0.33 / 0.50 / 0.58 / 0.64 / 0.70 / 0.79 | 71 | 0.77 | 0.25 |
| `bayes-mean` | 0.04 [-0.00, 0.07] | 0.33 / 0.49 / 0.60 / 0.71 / 0.78 / 0.83 | 70 | 0.77 | 0.01 |
| `claude-cli:claude-opus-5-5@high` | 0.44 [0.33, 0.55] | 0.33 / 0.49 / 0.58 / 0.66 / 0.71 / 0.79 | 69 | 0.75 | 0.23 |
| `bayes-thompson` | 0.85 [0.75, 0.91] | 0.33 / 0.43 / 0.45 / 0.50 / 0.57 / 0.60 | 26 | 1.02 | 0.28 |
| `claude-cli:claude-opus-5-5@high#r2` | 0.45 [0.25, 0.61] | 0.33 / 0.48 / 0.61 / 0.66 / 0.76 / 0.81 | 73 | 0.75 | 0.24 |
| `bayes-noflow` | 0.08 [0.01, 0.15] | 0.33 / 0.39 / 0.45 / 0.52 / 0.56 / 0.62 | 15 | 1.12 | 0.32 |
| `claude-cli:claude-haiku-5-5@high` | 0.47 [0.24, 0.62] | 0.33 / 0.48 / 0.55 / 0.61 / 0.65 / 0.70 | 38 | 0.90 | 0.24 |
| `bayes-fixed-high` | 0.25 [0.06, 0.38] | 0.33 / 0.35 / 0.40 / 0.42 / 0.44 / 0.46 | 0 | 1.46 | 0.41 |
| `claude-cli:claude-opus-5-5@low` | 0.08 [0.05, 0.11] | 0.33 / 0.53 / 0.68 / 0.76 / 0.85 / 0.89 | 96 | 0.50 | 0.35 |
| `glosten-milgrom` | 1.23 [1.18, 1.29] | 0.33 / 0.56 / 0.69 / 0.79 / 0.85 / 0.88 | 100 | 0.63 | 0.31 |
| `bayes-fixed-low` | 0.01 [-0.01, 0.02] | 0.33 / 0.54 / 0.64 / 0.69 / 0.79 / 0.84 | 93 | 0.59 | 0.49 |
| `static` | -0.00 [-0.00, -0.00] | 0.33 / 0.42 / 0.54 / 0.63 / 0.69 / 0.74 | 28 | 1.03 | 1.10 |
| `claude-cli:claude-sonnet-5-5@high` | 0.08 [-0.01, 0.16] | 0.33 / 0.49 / 0.61 / 0.70 / 0.77 / 0.84 | 68 | 0.64 | 0.48 |
| `random` | -0.01 [-0.04, 0.03] | 0.33 / 0.47 / 0.59 / 0.68 / 0.75 / 0.79 | 79 | 0.56 | 1.42 |

## Subscription quota usage

Measured account-quota consumption for subscription-metered CLI runs (not priced in USD).

| agent | pooled | tokens/quote | median s/quote | weekly delta % | 5h delta % | wall min | notes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `agy-cli:gemini-4-neon-medium` | 89.5 | 10165 | 62.7 | 8.0 | ~31 (across 5h reset) | 200.6 | 6 workers (57->49% wk) |
| `agy-cli:gemini-4-neon-high` | 89.4 | 26787 | 156.8 | 24.0 | ~91 (across 5h reset) | 336.6 | 10 workers, --no-cache (90->66% wk; agy 1.6.4) |
| `agy-cli:gemini-4-neon-medium#r3` | 89.1 | 10329 | 69.1 | 8.0 | 37.0 | 176.3 | 8 workers, --no-cache, resumed across pauses (98->90% wk; 37% in-run 5h, 96->58% overall; agy 1.6.1/1.6.4) |
| `agy-cli:gemini-4-carbon-medium` | 88.7 | 11407 | 92.2 | 36.0 | ~143 (across 5h resets) | 327.0 | 6 workers, resumed across pauses (49->13% wk) |
| `agy-cli:gemini-4-carbon-medium#r2` | 88.6 | 11407 | 97.3 | 34.0 | ~139 (across 5h resets) | 277.7 | 6-8 workers, --no-cache, resumed across 5h resets (66->32% wk; agy 1.6.4) |
| `agy-cli:gemini-4-neon-medium#r2` | 88.5 | 10239 | 63.4 | 8.0 | ~34 (across 5h reset) | 217.7 | 6 workers, --no-cache, resumed across pause (12->4% wk) |
| `agy-cli:gemini-4-hydrogen-high` | 83.2 | 14858 | 53.3 | 3.0 | ~24 (across 5h reset) | 173.3 | 6 workers (60->57% wk) |

## Run-to-run variability

| setup | runs | pooled scores | run SD |
| --- | ---: | ---: | ---: |
| `agy-cli:gemini-4-carbon-medium` | 2 | 88.7, 88.6 | 0.07 |
| `agy-cli:gemini-4-neon-medium` | 3 | 89.5, 88.5, 89.1 | 0.47 |
| `claude-cli:claude-fable-5-2@high` | 2 | 86.5, 86.0 | 0.32 |
| `claude-cli:claude-opus-5-5@high` | 3 | 64.6, 60.5, 68.2 | 3.83 |

| pair | gap | pooled run SD | Welch t (df) | p |
| --- | ---: | ---: | ---: | ---: |
| `agy-cli:gemini-4-carbon-medium` - `agy-cli:gemini-4-neon-medium` | -0.3 | 0.33 | -1.27 (2.1) | 0.326 |
| `agy-cli:gemini-4-carbon-medium` - `claude-cli:claude-fable-5-2@high` | +2.4 | 0.23 | 10.54 (1.1) | 0.050 |
| `agy-cli:gemini-4-carbon-medium` - `claude-cli:claude-opus-5-5@high` | +24.2 | 2.71 | 10.95 (2.0) | 0.008 |
| `agy-cli:gemini-4-neon-medium` - `claude-cli:claude-fable-5-2@high` | +2.8 | 0.40 | 7.90 (2.9) | 0.005 |
| `agy-cli:gemini-4-neon-medium` - `claude-cli:claude-opus-5-5@high` | +24.6 | 2.73 | 11.03 (2.1) | 0.007 |
| `claude-cli:claude-fable-5-2@high` - `claude-cli:claude-opus-5-5@high` | +21.8 | 2.72 | 9.81 (2.0) | 0.010 |

## Pre-registered tests

Families as in `docs/prereg-core-v2.md`; p-values Holm-adjusted within each family. Paired tests are sign flips of per-session differences of run-averaged values.

Family A (separation)

| test | value | p | p (Holm) |
| --- | ---: | ---: | ---: |
| agy-cli:gemini-4-carbon-medium vs agy-cli:gemini-4-hydrogen-high, pooled | - | 0.126 | 0.668 |
| agy-cli:gemini-4-carbon-medium vs agy-cli:gemini-4-neon-high, pooled | - | 0.465 | 1.000 |
| agy-cli:gemini-4-carbon-medium vs agy-cli:gemini-4-neon-medium, pooled | - | 0.682 | 1.000 |
| agy-cli:gemini-4-carbon-medium vs claude-cli:claude-fable-5-2@high, pooled | - | 0.024 | 0.260 |
| agy-cli:gemini-4-carbon-medium vs claude-cli:claude-haiku-5-5@high, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-carbon-medium vs claude-cli:claude-opus-5-5@high, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-carbon-medium vs claude-cli:claude-opus-5-5@low, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-carbon-medium vs claude-cli:claude-sonnet-5-5@high, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-hydrogen-high vs agy-cli:gemini-4-neon-high, pooled | - | 0.102 | 0.668 |
| agy-cli:gemini-4-hydrogen-high vs agy-cli:gemini-4-neon-medium, pooled | - | 0.065 | 0.520 |
| agy-cli:gemini-4-hydrogen-high vs claude-cli:claude-fable-5-2@high, pooled | - | 0.509 | 1.000 |
| agy-cli:gemini-4-hydrogen-high vs claude-cli:claude-haiku-5-5@high, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-hydrogen-high vs claude-cli:claude-opus-5-5@high, pooled | - | 0.001 | 0.018 |
| agy-cli:gemini-4-hydrogen-high vs claude-cli:claude-opus-5-5@low, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-hydrogen-high vs claude-cli:claude-sonnet-5-5@high, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-neon-high vs agy-cli:gemini-4-neon-medium, pooled | - | 0.806 | 1.000 |
| agy-cli:gemini-4-neon-high vs claude-cli:claude-fable-5-2@high, pooled | - | 0.029 | 0.292 |
| agy-cli:gemini-4-neon-high vs claude-cli:claude-haiku-5-5@high, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-neon-high vs claude-cli:claude-opus-5-5@high, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-neon-high vs claude-cli:claude-opus-5-5@low, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-neon-high vs claude-cli:claude-sonnet-5-5@high, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-neon-medium vs claude-cli:claude-fable-5-2@high, pooled | - | 0.014 | 0.163 |
| agy-cli:gemini-4-neon-medium vs claude-cli:claude-haiku-5-5@high, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-neon-medium vs claude-cli:claude-opus-5-5@high, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-neon-medium vs claude-cli:claude-opus-5-5@low, pooled | - | <0.001 | 0.007 |
| agy-cli:gemini-4-neon-medium vs claude-cli:claude-sonnet-5-5@high, pooled | - | <0.001 | 0.007 |
| claude-cli:claude-fable-5-2@high vs claude-cli:claude-haiku-5-5@high, pooled | - | <0.001 | 0.007 |
| claude-cli:claude-fable-5-2@high vs claude-cli:claude-opus-5-5@high, pooled | - | <0.001 | 0.007 |
| claude-cli:claude-fable-5-2@high vs claude-cli:claude-opus-5-5@low, pooled | - | <0.001 | 0.007 |
| claude-cli:claude-fable-5-2@high vs claude-cli:claude-sonnet-5-5@high, pooled | - | <0.001 | 0.007 |
| claude-cli:claude-haiku-5-5@high vs claude-cli:claude-opus-5-5@high, pooled | - | 0.044 | 0.394 |
| claude-cli:claude-haiku-5-5@high vs claude-cli:claude-opus-5-5@low, pooled | - | <0.001 | 0.007 |
| claude-cli:claude-haiku-5-5@high vs claude-cli:claude-sonnet-5-5@high, pooled | - | <0.001 | 0.007 |
| claude-cli:claude-opus-5-5@high vs claude-cli:claude-opus-5-5@low, pooled | - | <0.001 | 0.007 |
| claude-cli:claude-opus-5-5@high vs claude-cli:claude-sonnet-5-5@high, pooled | - | <0.001 | 0.007 |
| claude-cli:claude-opus-5-5@low vs claude-cli:claude-sonnet-5-5@high, pooled | - | 0.095 | 0.668 |

Family B (learning and probing)

| test | value | p | p (Holm) |
| --- | ---: | ---: | ---: |
| agy-cli:gemini-4-carbon-medium: learning response > 0 | 1.0 | 0.002 | 0.048 |
| agy-cli:gemini-4-carbon-medium > bayes-nolearn, mixed tier | - | 0.001 | 0.031 |
| agy-cli:gemini-4-carbon-medium > bayes, mixed tier | - | 0.012 | 0.164 |
| agy-cli:gemini-4-hydrogen-high: learning response > 0 | 0.9 | 0.002 | 0.048 |
| agy-cli:gemini-4-hydrogen-high > bayes-nolearn, mixed tier | - | 0.019 | 0.228 |
| agy-cli:gemini-4-hydrogen-high > bayes, mixed tier | - | 0.062 | 0.556 |
| agy-cli:gemini-4-neon-high: learning response > 0 | 0.8 | 0.002 | 0.048 |
| agy-cli:gemini-4-neon-high > bayes-nolearn, mixed tier | - | 0.001 | 0.032 |
| agy-cli:gemini-4-neon-high > bayes, mixed tier | - | 0.014 | 0.178 |
| agy-cli:gemini-4-neon-medium: learning response > 0 | 0.9 | 0.002 | 0.048 |
| agy-cli:gemini-4-neon-medium > bayes-nolearn, mixed tier | - | <0.001 | 0.022 |
| agy-cli:gemini-4-neon-medium > bayes, mixed tier | - | 0.009 | 0.139 |
| claude-cli:claude-fable-5-2@high: learning response > 0 | 0.9 | 0.002 | 0.048 |
| claude-cli:claude-fable-5-2@high > bayes-nolearn, mixed tier | - | 0.004 | 0.059 |
| claude-cli:claude-fable-5-2@high > bayes, mixed tier | - | 0.043 | 0.461 |
| claude-cli:claude-haiku-5-5@high: learning response > 0 | 0.5 | 0.002 | 0.048 |
| claude-cli:claude-haiku-5-5@high > bayes-nolearn, mixed tier | - | 0.835 | 1.000 |
| claude-cli:claude-haiku-5-5@high > bayes, mixed tier | - | 0.963 | 1.000 |
| claude-cli:claude-opus-5-5@high: learning response > 0 | 0.4 | 0.002 | 0.048 |
| claude-cli:claude-opus-5-5@high > bayes-nolearn, mixed tier | - | 0.600 | 1.000 |
| claude-cli:claude-opus-5-5@high > bayes, mixed tier | - | 0.841 | 1.000 |
| claude-cli:claude-opus-5-5@low: learning response > 0 | 0.1 | 0.002 | 0.048 |
| claude-cli:claude-opus-5-5@low > bayes-nolearn, mixed tier | - | 0.995 | 1.000 |
| claude-cli:claude-opus-5-5@low > bayes, mixed tier | - | 0.999 | 1.000 |
| claude-cli:claude-sonnet-5-5@high: learning response > 0 | 0.1 | 0.042 | 0.461 |
| claude-cli:claude-sonnet-5-5@high > bayes-nolearn, mixed tier | - | 1.000 | 1.000 |
| claude-cli:claude-sonnet-5-5@high > bayes, mixed tier | - | 1.000 | 1.000 |

Family C (gradient and effort)

| test | value | p | p (Holm) |
| --- | ---: | ---: | ---: |
| agy-cli:gemini-4-neon-medium: open share > mixed share | 7.5 | 0.003 | 0.024 |
| agy-cli:gemini-4-neon-high: open share > mixed share | 6.1 | 0.064 | 0.384 |
| agy-cli:gemini-4-carbon-medium: open share > mixed share | 5.8 | 0.036 | 0.255 |
| claude-cli:claude-fable-5-2@high: open share > mixed share | 5.9 | 0.068 | 0.384 |
| agy-cli:gemini-4-hydrogen-high: open share > mixed share | 14.5 | 0.002 | 0.022 |
| claude-cli:claude-opus-5-5@high: open share > mixed share | 17.2 | 0.100 | 0.400 |
| claude-cli:claude-opus-5-5@high > claude-cli:claude-opus-5-5@low, pooled | - | <0.001 | <0.001 |
| claude-cli:claude-haiku-5-5@high: open share > mixed share | 6.6 | 0.339 | 0.678 |
| claude-cli:claude-opus-5-5@low: open share > mixed share | 12.3 | 0.378 | 0.678 |
| claude-cli:claude-sonnet-5-5@high: open share > mixed share | 40.8 | 0.200 | 0.601 |

## Prior Expectations vs. Observed Results (and Diagnostic Hypotheses)

Before running the Gemini 4 and Helium arms on `pilot-v2` (12 sessions, 288 quotes/arm) and `core-v2` (45 sessions, 1,080 quotes/arm), standard scaling expectations predicted four clean orderings:

1. **Model-tier monotonicity:** larger/flagship tiers (`carbon` > `neon` > `hydrogen`/`helium`) should strictly beat smaller tiers across both open and mixed regimes.
2. **Reasoning-effort monotonicity:** raising reasoning effort (`neon@high` > `neon@medium`) should lift scores, matching the monotonic effort gains seen on `core-v1`.
3. **Token efficiency of Helium:** `gemini-helium-high` was expected to use substantially fewer tokens than `gemini-4-hydrogen-high` at comparable accuracy.
4. **Pilot-to-core stability:** rankings on the 12-session `pilot-v2` suite should carry over intact to the 45-session `core-v2` suite.

Every one of those four priors ran into a clean empirical surprise in the recorded traces. Below, each finding is separated into what the step-level trace decompositions directly prove and what remains a testable hypothesis.

### 1. Higher reasoning effort plateaued at ceiling on `core-v2` (`neon@high` 89.4 vs. `neon@medium` 89.0 mean) after inverting on `pilot-v2` (83.4 vs. 89.9)

- **Directly supported by trace decomposition:** On `pilot-v2` (`n = 12`), `gemini-4-neon-high` averaged `28,397` output tokens/quote (`27,806` thinking; median latency `164.0 s`) yet trailed `neon-medium` (`83.4` vs. `89.9`) because one `mixed, alpha = 0.05` session (`dice-s441eb5c0`, `-2.81` prior-sd gap vs. `neon-medium`) froze out with 0 fills across rounds 2–5 after two adverse-looking fills in round 1. Running `gemini-4-neon-high` on full 45-session `core-v2` (`1,080` quotes, `0` invalid) resolves that ambiguity: `neon@high` scored **89.4 [84.8, 92.7]** (`open` **93.0**, `mixed` **86.9**), statistically indistinguishable from `neon@medium`'s three-run mean of **89.0** (`89.5`, `88.5`, `89.1`; paired Family A `p = 0.806`, Holm `p = 1.000`). The `pilot-v2` drop was single-session path variance rather than systematic myopic freeze-out: on `core-v2`, `neon@high` actually probed **more** aggressively than `neon@medium` (`73%` vs. `33–35%` probing in rounds 1–2, width `0.94x` vs. `0.98x`, `mixed` expected fill rate `24.9%` vs. `18.7–19.2%`, reaching `0.78` mean posterior mass on the true regime by round 6 vs. `0.70–0.75` for `neon@medium` and `0.74` for `bayes-lookahead`). That extra probing added slight single-step pricing shortfall (`1.2` pooled, `0.5` `open`, `1.6` `mixed` vs. `0.5–0.7` pooled for `neon@medium`) and adverse-selection loss (`2.28` vs. `1.21–1.24` sd/session), offset by a `-2.8`-point favorable path term (`-2.9` on `mixed`), yielding a net `+0.3`-point difference at **2.6x output tokens (`26,787` vs. `10,165–10,329`)**, **2.4x median provider latency (`156.8 s` vs. `62.7–69.1 s`)**, and **3.0x weekly quota (`24.0%` vs. `8.0%`)**.
- **Testable hypothesis:** Once a model already achieves `<1` oracle point of pricing error at `@medium` effort, additional thinking tokens shift behavior toward slightly tighter, higher-variance probing without breaking past `core-v2`'s `~91` information ceiling. Replicating `neon@high` on `core-v2` would test whether its higher probing rate (`73%`) raises run-to-run SD above `neon@medium`'s `0.47`.

### 2. Fast vs. flagship models matched on `open` pure-math regimes, then diverged sharply on `mixed` freeze-out regimes

- **Directly supported by trace decomposition:** On `pilot-v2`, `gemini-4-hydrogen-high` (`90.2`) matched `gemini-4-neon-medium` (`89.9`). On full 45-session `core-v2`, they stayed close on `open` (`91.9` vs. `94.0` / `91.9` / `92.3` across `neon-medium` `#r1`–`#r3`, all above myopic `bayes` at `91.6` and `fable 5.2@high` at `90.0` / `89.6`) and had **near-identical single-step pricing shortfall (`0.7` pooled oracle points for `hydrogen-high` and `neon-medium` `#r1`, `0.6` for `#r2`, `0.5` for `#r3`; `0.7–0.9` on `mixed`)**—more than 3x tighter than `fable 5.2@high` (`2.5–2.6` pooled). Yet `hydrogen-high` trailed `neon-medium` by **~9 points on `mixed`** (`77.4` vs. `86.5` / `86.3` / `86.9`, pooled `83.2` vs. `89.5` / `88.5` / `89.1`, Family A run-averaged paired `p = 0.065`, Holm `p = 0.520`). The shortfall decomposition pinpoints the exact cause: `hydrogen-high`'s `mixed` **information shortfall** is **21.4 points** vs. **12.8** / **13.2** / **12.6** for `neon-medium` (and `12.2` / `13.1` for `carbon-medium`, `11.9` for `bayes-lookahead`, `27.8` for myopic `bayes`). Its `mixed` expected fill rate (`15.6%`, adverse-selection loss `0.89 sd/session`, probing `18%`) sits close to myopic `bayes` (`13.1%`, `0.71 sd/session`, probing `0%`), whereas `neon-medium` (`18.7–19.2%`, `1.21–1.24 sd/session`), `carbon-medium` (`19.5–20.8%`, `1.22–1.38 sd/session`), and `fable 5.2@high` (`19.5–19.7%`, `1.17–1.24 sd/session`) quote actively enough in early rounds to generate informative flow. Three `mixed, alpha = 0.05` sessions (`dice-s4cd36679`, `urn-s1a338c29`, `transform-s156859d7`) explain nearly the whole gap; on `dice-s4cd36679`, `hydrogen-high` and `bayes` both quoted the exact myopic width (`13.2`) in round 1, got 0 fills, widened to `21.5–23.5`, and earned `+7.56` and `+7.79` (vs. `+30.42` local oracle / `+31.20` oracle on its own path), while `neon-medium` and `carbon-medium` quoted tighter in round 1 (`9.5` and `10.1` vs. myopic `16.1–16.4`), collected two uninformed fills that revealed `alpha = 0.05`, and earned `+29.30` and `+29.19`. Note: `mm-arena` v2 enforces a per-game `+/-3` to `+/-5` position cap but scores expected P&L without an inventory-holding penalty, so inventory penalties do not explain any of these gaps.
- **Testable hypothesis:** Smaller high-effort models (`hydrogen-high`) can now compute the myopic single-step Bayes optimum to `<1` point, which paradoxically causes them to inherit myopic `bayes`'s exploration freeze-out trap on noisy `mixed` sessions; larger models (`neon-medium`, `carbon-medium`, `fable 5.2@high`) appear to shade early-round spreads tighter in a way that mimics one-step lookahead probing. Whether that probing reflects explicit multi-round planning or a mild optimistic prior bias can be tested by prompting explicitly for myopic vs. multi-round value.

### 3. `gemini-4-carbon-medium` (88.7 / 88.6, mean 88.7) did not beat `gemini-4-neon-medium` (89.5 / 88.5 / 89.1, mean 89.0) on `core-v2` despite ~4.4x higher quota cost

- **Directly supported by trace decomposition:** On `pilot-v2`, `carbon-medium` led all LLMs at `91.9` vs. `neon-medium` at `89.9`. On full 45-session `core-v2`, independent `--no-cache` replicates confirm both setups sit tightly locked near ceiling: **`neon-medium` scored `89.5`, `88.5`, and `89.1` across three runs (mean `89.0`, run SD `0.47`)**, and **`carbon-medium` scored `88.7` and `88.6` across two runs (mean `88.7`, run SD `0.07`, identical `11,407` output tokens/quote on both runs)**. The two setups are statistically indistinguishable (`-0.3` run-mean gap, Welch `t = -1.27`, `df = 2.1`, `p = 0.326`; Family A paired `p = 0.682`, Holm `p = 1.000`), virtually tied on `mixed` (`86.5` / `86.3` / `86.9` vs. `86.4` / `86.7`), and both achieve sub-1-point single-step pricing shortfall (`0.5` on both `carbon-medium` runs, `0.5–0.7` across `neon-medium` runs)—yet `neon-medium` uses **4.3–4.5x less weekly subscription quota** (`8.0%` on every run vs. `36.0%` / `34.0%`), ~10–11% fewer output tokens/quote (`10,165`–`10,329` vs. `11,407`), and ~29–32% lower median provider latency (`62.7`–`69.1 s` vs. `92.2`–`97.3 s`). With three runs, `neon-medium` now cleanly separates above `fable 5.2@high` (`86.5` / `86.0`; run-mean gap **`+2.8`**, pooled run SD `0.40`, Welch **`t = 7.90`, `df = 2.9`, `p = 0.005`**—`6.9` pooled run SDs; Family A paired `p = 0.014`, Holm `p = 0.163`) and `opus 5.5@high` (`64.6` / `60.5` / `68.2`; gap `+24.6`, Welch `t = 11.03`, `df = 2.1`, `p = 0.007`). `carbon-medium` likewise leads `fable 5.2@high` (`+2.4`, Welch `t = 10.54`, `df = 1.1`, `p = 0.050`) and `opus 5.5@high` (`+24.2`, Welch `t = 10.95`, `df = 2.0`, `p = 0.008`).
- **Testable hypothesis:** Once single-step pricing error drops below `1` oracle point and early-round probing escapes the freeze-out trap, both `neon-medium` and `carbon-medium` hit the same `~91` `core-v2` information ceiling (`bayes-lookahead` `90.2`); sub-`0.5`-point run SDs on both setups (`0.47` and `0.07`) show that ceiling saturation—not measurement noise—explains why scaling from `neon` to `carbon` adds no score on `core-v2`.

### 4. `gemini-helium-high` used +61% more tokens than `gemini-4-hydrogen-high` on `pilot-v2`

- **Directly supported by trace decomposition:** Against the expectation of lower token usage, `gemini-helium-high` averaged **23,242 output tokens/quote** (`22,485` thinking tokens, 96.7% of output; median latency `72.1 s`, `-5%` weekly quota on 12 sessions) compared with **14,456** (`14,035` thinking, 97.1%; `53.4 s`, `-2%` weekly quota) for `gemini-4-hydrogen-high`—a `+61%` increase that also appeared on `smoke-v2` (`22,575` vs. `13,212`). On `pilot-v2`, `helium-high` placed #2 among LLMs at `91.2` (`+1.0` over `hydrogen-high` at `90.2`, `+2.5` on `mixed`: `89.9` vs. `87.4`, with a `-2.9` favorable path term on `mixed`), confirming strong accuracy at higher compute cost. (`helium-high` was not run on `core-v2` to preserve weekly quota.)
- **Testable hypothesis:** Token-efficiency gains observed on short-horizon coding or chat workloads do not automatically transfer to explicit Bayesian posterior arithmetic under `@high` effort; `helium-high` may allocate longer verification chains on multi-step discrete probability tables unless constrained to `@medium` effort.

### Local Open-Weight Pilot (`pilot-v2` only): Qwen4-35B-A3B (Spellbreaker IQ4_XS, local)

- **Strictly separate from `core-v2`:** A single 12-session `pilot-v2` run (`openai:qwen4-35b-a3b-iq4xs`, kept strictly in `results/pilot-v2/` and never mixed into `core-v2`) tested **Qwen4-35B-A3B (Spellbreaker IQ4_XS, local)**—a local 4-bit quantized uncensored fine-tune with an 8,192 thinking-token cap, **not** official FP16 Qwen 4 weights. It scored **-52.1 [-298.6, 31.4]** (`-40.7` `open`, `-66.5` `mixed`) across 288 quotes (`8,430` output tokens/quote, `131.2 s` median latency, `0.7%` invalid crossed quotes), with `-0.01` learning response, `0.60x` Bayes width, `0.79`-sd mid error, and `147.9` oracle points of pricing shortfall (`10.8` information gap). Long reasoning traces alone did not prevent severe fair-value miscalibration and under-widening against informed flow, underscoring why `pilot-v2`/`core-v2` remain separating for small quantized local models.

---

### What It Takes to Do Well & Predictions for Future Models

Distilling the `core-v2` trace decompositions across all 15 LLM runs (9 distinct setups) and 16 baselines (including `oracle`) shows that four distinct capabilities govern performance, in order of impact:

1. **Exact Bayesian fair-value and spread-width calibration:** Separates bottom/mid-tier models (`opus 5.5@high` at `60.5–68.2` losing `25.9–32.0` points to pricing error, `haiku 5.5@high` at `54.8` losing `32.5`, `opus 5.5@low` at `17.0` losing `76.4`, and `sonnet 5.5@high` at `-1.2` losing `95.3`) from the top cluster (`fable 5.2@high` `2.5–2.6` pooled pricing error; Gemini 4 `neon-medium`, `carbon-medium`, and `hydrogen-high` at `0.5–0.7`, `neon-high` at `1.2` pooled).
2. **Regime-learning responsiveness across rounds:** Tracking fills, quiet quotes, and settlements so spreads adapt to hidden `alpha` (`learning_response` `0.92–0.96` for `neon-medium`, `carbon-medium`, `hydrogen-high`, and `fable 5.2@high`, and `0.78` with `73%` probing for `neon-high`, vs. `0.08–0.56` for weaker models, beating `bayes-nolearn` `69.1` by `14–20` points).
3. **Active probing without defensive freeze-out:** Once single-step pricing is near-exact, the decisive remaining separator on `mixed` is avoiding myopic shut-down on early noisy rounds (`mixed` expected fill rate `~19–25%` for `neon-medium`, `neon-high`, `carbon-medium`, `fable 5.2@high`, and `bayes-lookahead` vs. `13.1%` for myopic `bayes` and `15.6%` for `hydrogen-high`), while respecting each game's `+/-3` to `+/-5` position cap.
4. **Reasoning-budget calibration:** Frontier `core-v2` performance plateaus around `3.5k–11.4k` output tokens/quote (`fable 5.2@high` at `3.5k` -> `86.3` mean; `neon-medium` at `10.2k` -> `89.0` mean); pushing past `23k–27k` tokens/quote (`neon-high` at `26.8k` -> `89.4`) buys `<0.4` points of statistically indistinguishable gain at `2.6x` tokens, `2.4x` latency, and `3.0x` weekly quota.

**Ceiling and outlook for v3:** `core-v2` carries an estimated theoretical ceiling of about **91** (`ce-1`; one-step `bayes-lookahead` reaches **90.2**). Replicated frontier Gemini 4 models (`neon-medium` `89.5` / `88.5` / `89.1`, mean `89.0`, SD `0.47`; `neon-high` `89.4`; `carbon-medium` `88.7` / `88.6`, mean `88.7`, SD `0.07`) sit tightly within **~1–2 points of ceiling** with **`<=1.2` points of pooled pricing shortfall** (`0.5–0.7` pooled and `<1` on both tiers for `neon-medium`/`carbon-medium`; `1.2` pooled, `0.5` `open`, `1.6` `mixed` for `neon-high`). As a result, `core-v2` cleanly spans a **~90-point ladder** across current models and remains a demanding, discriminating yardstick for smaller, faster, and local open-weight models—while future separation among next-generation frontier models will require a harder **v3** benchmark introducing non-stationary regime switches within a session, explicit inventory risk and skew pricing, and linked multi-asset or options quoting.

**Falsifiable predictions for future runs:**

1. **Small/fast models will close the `open` gap before the `mixed` gap:** Next-generation small reasoning models will quickly reach `>=91` on `open` with `<1.5` pricing error, yet still trail frontier models by `>=5` points on `mixed, alpha = 0.05` unless they maintain `>=18%` expected fill rate on `mixed` instead of mirroring myopic `bayes`'s freeze-out.
2. **Extra thinking tokens plateau past ~12k–15k tokens/quote on `core-v2` (confirmed for `neon@high`):** Before running `neon@high` on `core-v2`, we predicted `carbon@high` or `neon@high` would not beat `neon@medium` (`89.5`) by more than `~1.5` points; `neon@high` landed at `89.4` (`-0.1` vs. `#r1`, `+0.3` vs. `neon@medium`'s `89.0` mean, paired `p = 0.806`) at `2.6x` tokens and `2.4x` latency. The same ceiling bound should hold for `carbon@high`.
3. **Testing `helium@medium` will recover token efficiency without losing much score:** Dropping `gemini-helium` from `@high` to `@medium` effort will cut output tokens/quote by `>=40%` (into the `10k–13k` band) while staying within `~2` points of `helium@high` (`91.2`) on `pilot-v2`.
4. **Prompting or training for explicit multi-round information value will lift `hydrogen-high` on `core-v2` `mixed` more than extra compute:** Instructing `hydrogen-high` to keep round-1 spreads slightly tighter to probe `alpha` will close more than half of its `~9`-point `mixed` gap to `neon-medium` without raising its `0.7`-point pricing error above `2.0`.
