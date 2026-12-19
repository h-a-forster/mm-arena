# mm-arena

[![CI](https://github.com/h-a-forster/mm-arena/actions/workflows/ci.yml/badge.svg)](https://github.com/h-a-forster/mm-arena/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)

**mm-arena** tests how well AI models make decisions under uncertainty when someone on the other
side of a deal might know more than they do. Think of pricing a mystery box of dice or cards:
you offer a price to buy and a higher price to sell, and after each trade or clue you have to
update your estimate of what the box is really worth—and how sharp the people trading with you
are. Because every game here has exact math behind it, we can score each model against a
mathematically optimal baseline instead of noisy luck.

- **Newer frontier reasoning models are nearly optimal on the main hidden-crowd benchmark
  (`core-v2`):** Gemini 4 Neon @medium (`89.5`) and Gemini 4 Carbon @medium (`88.7`) sit within
  ~1–2 points of the estimated `~91` theoretical ceiling (beating Fable 5.2 @high at `86.5` and
  far ahead of Opus 5.5 @high at `64.6`), with `<1` point of single-step pricing error.
- **Reasoning effort and active learning matter more than raw model size:** On `core-v2`,
  Gemini 4 Neon @medium edges out the much heavier Carbon @medium (`89.5` vs. `88.7`) at 4.5x
  lower subscription quota usage, while smaller fast models (`Hydrogen @high`, `83.2`) match
  flagships on pure math (`open`) yet trail on noisy crowds (`mixed`) by quoting too cautiously
  early on.
- **More thinking tokens do not always help:** Pushing reasoning effort from medium to high on
  `pilot-v2` actually hurt `Neon` (`83.4` vs. `89.9` at 2.8x more tokens), and `Helium @high`
  used 61% more tokens than `Hydrogen @high` on hard probability arithmetic.

<details>
<summary>Key terms (plain English)</summary>

- **Market maker:** A dealer who continuously offers both a buying price (**bid**) and a selling
  price (**ask**), earning the gap (**spread**) when uninformed customers trade.
- **Informed vs. noise traders:** Informed traders know the hidden true value and only trade when
  a quote is mispriced; noise traders buy or sell randomly around fair value and provide the
  market maker's profit.
- **Adverse selection:** The loss a market maker suffers when better-informed traders pick off
  stale or overly narrow quotes.
- **Regime (informed share α):** The hidden fraction of counterparties in a session who are
  informed (`0.05` mostly noise, `0.5` mixed, or `0.9` mostly informed); higher α requires wider
  spreads.
- **Myopic Bayes quoter (`bayes`):** A math baseline that computes exact probabilities from all
  public clues and picks the quote that maximizes expected profit on the *current* step alone.
- **Expected P&L / oracle share:** The exact average profit of a model's quotes (removing random
  settlement luck), reported as a percentage of a reference baseline (`100` = reference, `0` =
  never quoting, negative = expected loss).

</details>

---

### Technical overview

A benchmark of Bayesian reasoning for LLM agents in market-making games with a fully disclosed
trader model, scored exactly against a myopic Bayes quoter (`core-v1`) and a known-regime oracle
(`core-v2`).

"Make me a market on the sum of three dice" is a classic quantitative market-making game. You
quote a bid and an ask, information arrives, some counterparties know more than you, and you
settle at the true value. Doing it well takes two skills: updating a belief from reveals *and
from who trades with you*, and pricing the risk of trading against someone better informed
(adverse selection).

mm-arena puts an LLM in the market maker's seat. The prompt states the trader model, including
the informed share α and the noise scale s, and the hidden state is small enough to enumerate,
so the simulator knows the exact public posterior at every step. Every quote gets an exact
expected value, and every agent is compared with a myopic Bayes quoter on the same dice and the
same counterparties.

So the scores measure Bayesian bookkeeping and quote pricing under full disclosure, not market
making at large: nobody has to estimate α or s from the flow, and the score is expected P&L, so
inventory risk goes unpriced. See [Limitations](#limitations).

## Findings

- **Fable 5.2 at low effort comes close to the myopic Bayes quoter, so `core-v1` now separates
  strong models poorly.** It captures 97.4% [96.5, 98.1] of the Bayes edge: 2.6 [1.9, 3.5]
  points below the myopic reference and 3.4 [2.6, 4.3] below one-step lookahead (100.8). It is
  above every other LLM setup, including Fable 5.1 @high by 6.7 [4.4, 9.5] and Opus 5.5 @high by
  9.7 [6.5, 13.2] points (first runs; Holm p 0.014 for each). With 2.6 points left below the
  myopic reference and under 1 point of measured one-step headroom above it, `core-v1` has
  little room to separate stronger setups, so higher-effort Fable 5.2 runs were not made. See
  [What the numbers say](#results).
- **Within a model, reasoning effort matters most.** Raising effort from low to high lifts
  Haiku 5.5 from 0% to 80% of the Bayes edge, Sonnet 5.5 from 15% to 69%, Opus 5.5 from 60% to
  88% and Fable 5.1 from 60% to 91%. Opus rises through medium (73%; that run used a newer Claude
  Code, and within that version high is still +11.1 points above medium). Across models, Fable
  5.2 at low effort beats every setup at high effort. See [Effort curve](#effort-curve).
- **Low effort loses on width; at high effort width and centring both matter.** At low
  effort Sonnet's quotes are centred well enough: giving it the Bayes width alone lifts it from
  16% to 89%. At high effort Fable 5.1 gains 4.8 points from the Bayes width and 3.3 from the
  Bayes centre; Opus 6.7 and 3.1. Fable 5.2 @low quotes at 0.98 of the Bayes width and loses
  what little it loses mostly on centring (+1.2 from the Bayes centre, +0.5 from the Bayes
  width). See [Centring vs width](results/core-v1/REPORT.md#centring-vs-width).
- **Fable 5.1 and Opus 5.5 at high effort match simple posterior-based quoters, and the myopic
  reference is near-optimal.** They are statistically indistinguishable from `bayes-noflow`
  (88.5) and from `bayes-mean` (86.3, exact mean with a fixed spread multiple); Fable 5.2 @low
  is above both. One-step lookahead scores 100.8 [100.2, 101.5], so the reference leaves under
  about 1% at that horizon (a lower bound on headroom). See
  [Reference quoters](#reference-quoters) and [What the numbers say](#results).
- **Run-to-run spread is a few points, so one run does not settle close gaps.** Each
  high-effort setup now has two to four runs. The SD of edge across runs is 1.5 points for
  Fable 5.1, 1.7 for Opus 5.5 (four runs), 1.9 for Sonnet 5.5 and 4.4 for Haiku 5.5 (four runs).
  Haiku's 10.5-point jump in run 2 did not repeat: runs 3 and 4 scored 3.3 and 4.7 points above
  run 1. Those two ran on the same day and Claude Code version and differ by 1.4 [-4.5, 6.8]
  points (p 0.66), a first, thin look at drift within one version. Fable 5.1 leads Opus in every
  pairing of their runs: +3.8 [1.9, 5.9] pooled over games, +3.3 [0.6, 6.0] between two runs on
  the same day and Claude Code version. Taking runs rather than games as the unit (2 against 4
  run means), the lead is not yet settled (Welch p 0.087). Fable 5.2 @low has one run, but its
  lead over Opus @high is several times the SD across runs of Opus or Fable 5.1 @high. See
  [Run-to-run variability](#run-to-run-variability).
- **Realized P&L would not rank these models.** Separating the top two LLM setups (Fable 5.2
  @low and Fable 5.1 @high) takes about 11 times as many episodes with realized P&L as with
  expected P&L. See [REPORT.md](results/core-v1/REPORT.md#variance-realized-vs-expected-pl).

## Results

`core-v1`: 60 games (5 families, classic and perturbed), 2 episodes each, the same 120 episodes
for every agent. Claude 5.5, Fable 5.1 and Fable 5.2 models via Claude Code headless mode
(`claude -p`, no tools), October and November 2026. 95% intervals from a bootstrap over games. 0
invalid replies and 0 provider errors in 15,480 LLM quotes (18 runs of 860). Four Claude Code
versions are involved. The original eight runs used an earlier version (not recorded in the
traces). The Opus 5.5 @medium run and the first two replicates (Opus and Haiku @high run 2)
used 2.1.296 (also not in their traces; their token counts set them apart), which sends the
answering model about 600 more prompt tokens per quote (median +594 for Opus @high, +629 for
Haiku @high, same step of the same episode), on top of a separately recorded auxiliary Haiku
call. The five replicates of 2026-10-30 used 2.1.308 (recorded in each trace), which sends about
200-260 more prompt tokens than the original version and made an auxiliary call on 1 of 4,300
quotes. The two newest runs, Fable 5.2 @low and Opus 5.5 @high run 4, used 2.1.330 (recorded in
each trace), which sends about 50 fewer prompt tokens than the original version (median -47,
Opus @high run 4 against run 1) and made no auxiliary calls. Treat comparisons across versions
as comparisons of slightly different setups.

![Leaderboard](docs/figures/leaderboard.png)

| agent | edge captured % [95% CI] | width / Bayes | adverse / episode | β flow | β reveal | classic − perturbed | output tokens / quote | Claude Code |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `bayes-lookahead` | 100.8 [100.2, 101.5] | 1.00 | 0.45 | 1.00 | 1.00 | -1.2 [-2.3, -0.4] | - | - |
| `bayes` | 100 | 1.00 | 0.41 | 1.00 | 1.00 | 0 | - | - |
| **fable 5.2 @low** | 97.4 [96.5, 98.1] | 0.98 | 0.44 | 0.93 | 0.96 | -1.1 [-2.9, +0.5] | 1,362 | 2.1.330 |
| **fable 5.1 @high** | 90.7 [87.5, 93.3] | 0.92 | 0.54 | 1.03 | 0.99 | +1.4 [-5.3, +7.7] | 2,101 | earlier |
| `bayes-noflow` | 88.5 [83.9, 92.1] | 1.03 | 0.44 | 0.00 | 0.93 | -0.1 [-9.0, +9.0] | - | - |
| **opus 5.5 @high** | 87.7 [83.7, 91.2] | 0.90 | 0.55 | 0.98 | 1.03 | +2.3 [-6.9, +11.2] | 1,750 | earlier |
| `bayes-mean` | 86.3 [83.0, 89.0] | 1.06 | 0.39 | 1.01 | 0.98 | +2.5 [-4.3, +8.0] | - | - |
| **haiku 5.5 @high** | 79.9 [72.9, 85.2] | 0.94 | 0.53 | 0.30 | 0.91 | +4.8 [-16.3, +19.5] | 6,516 | earlier |
| **opus 5.5 @medium** | 72.7 [67.6, 77.1] | 0.77 | 0.68 | 1.03 | 0.96 | +6.7 [-4.8, +18.4] | 1,228 | 2.1.296 |
| **sonnet 5.5 @high** | 69.2 [63.8, 74.8] | 0.80 | 0.67 | 0.66 | 0.90 | +12.5 [-2.3, +25.5] | 1,620 | earlier |
| **opus 5.5 @low** | 60.0 [56.4, 63.7] | 0.61 | 0.83 | 0.84 | 0.94 | +9.6 [+1.8, +17.5] | 664 | earlier |
| **fable 5.1 @low** | 59.8 [55.7, 64.0] | 0.61 | 0.81 | 0.98 | 0.94 | -1.3 [-10.2, +6.8] | 752 | earlier |
| `static` | 47.4 [36.2, 56.3] | 1.07 | 0.56 | 0.00 | 0.00 | +4.9 [-18.5, +27.3] | - | - |
| **sonnet 5.5 @low** | 14.8 [5.8, 22.1] | 0.43 | 0.93 | 0.33 | 0.83 | +21.5 [+8.1, +35.7] | 757 | earlier |
| `glosten-milgrom` | 4.3 [3.7, 5.0] | 0.27 | 1.09 | 0.96 | 1.00 | +0.8 [-1.2, +2.8] | - | - |
| **haiku 5.5 @low** | -0.4 [-13.7, 10.7] | 0.38 | 0.93 | 0.17 | 0.87 | +17.0 [-25.7, +45.4] | 1,706 | earlier |
| `random` | -80.3 [-107.7, -58.1] | 0.56 | 0.77 | -0.02 | 0.15 | +20.5 [-38.3, +77.1] | - | - |

Edge captured: expected P&L as a share of the myopic Bayes quoter's on the same episodes, with
the trader model fully disclosed to every agent. Width, adverse selection and β are defined under
[Metrics](#metrics). `@low` / `@medium` / `@high` is the reasoning-effort setting. The table shows
each setup's first run, and the Claude Code column its version ("earlier" is not recorded in the
traces); see [Run-to-run variability](#run-to-run-variability).

The scale: 100 is the myopic Bayes quoter and 0 is never quoting. It is not anchored at a naive
quoter. `static` (prior mean ± one sd, never updated) already scores 47.4, `bayes-mean` 86.3 and
`bayes-noflow` 88.5. `glosten-milgrom`, the zero-profit competitive quote, scores 4.3. Scores above
100 are possible because the reference is myopic: `bayes-lookahead` scores 100.8.

The classic − perturbed intervals changed from the first publication. The bootstrap now resamples
hidden structures (the four classic games of a family share one, so 20 classic games are 5
structures), which widens them. Sonnet @high went from [+1.9, +22.5] to [-2.3, +25.5].

**What the numbers say**

1. **Fable 5.2 at low effort is close to the reference, so `core-v1` has little room left at
   the top.** Fable 5.2 @low scores 97.4 [96.5, 98.1], 2.6 [1.9, 3.5] below `bayes` and 3.4 [2.6, 4.3]
   below `bayes-lookahead`. It leads Fable 5.1 @high by 6.7 [4.4, 9.5], Opus 5.5 @high by 9.7
   [6.5, 13.2], `bayes-noflow` by 8.9 [5.5, 13.0] and `bayes-mean` by 11.1 [8.4, 14.3] (Holm
   p = 0.014 for each). Its family scores are 95.0-98.5 and it shows no classic − perturbed gap.
   It quotes at 0.98 of the Bayes width with a mean absolute mid error of 0.15 posterior sd
   (Bayes 0.07), and writes 1,362 output tokens per quote, fewer than Opus or Fable 5.1 at high
   effort. Because Fable 5.2 at low effort already sits a few points below the myopic
   reference, `core-v1` separates strong models poorly from here on: the room left is about as
   large as the run-to-run spread of the high-effort setups. Fable 5.2 was therefore run at low
   effort only.
2. **Within a model, reasoning effort matters most.** From low to high effort, Haiku 5.5 goes
   from 0% to 80% of the Bayes edge, Sonnet 5.5 from 15% to 69%, Opus 5.5 from 60% to 88% and
   Fable 5.1 from 60% to 91%. The jumps are +80.3 [72.3, 89.2], +54.4 [46.5, 63.2], +27.7
   [23.9, 31.6] and +30.8 [27.4, 34.2] points. All four are significant (paired test over
   games, Holm p = 0.014, the smallest the test can give across 17 agents; earlier versions of
   this README said 0.012 with 16 agents and p < 0.01 before that). At high effort, Fable 5.1
   and Opus match `bayes-noflow`, which knows the exact posterior from reveals but ignores order
   flow: Fable 5.1 − `bayes-noflow` is +2.1 [-2.1, 6.6] (Holm p = 1.0), Opus −0.8 [-4.8, 3.3].
   Fable 5.1 leads Opus by 3.0 points [1.1, 5.2] in their first runs (Holm p = 0.04; it was 0.02
   when the Holm family had 13 agents). Pooled over Fable 5.1's two runs and Opus's four the lead
   is +3.8 [1.9, 5.9] over games, not yet settled with runs as the unit; see
   [Run-to-run variability](#run-to-run-variability).
3. **At low effort the shortfall is spread width; at high effort width and centring both
   matter.** Mean signed mid error is at most 0.09 posterior sd for every model, so mids are
   unbiased on average. But mean absolute mid error is 0.15-0.46 sd (Bayes 0.07), and quotes are
   0.38-0.98 times as wide as the Bayes quote. Pricing the same posteriors with the Bayes width
   lifts Sonnet @low from 16 to 89; the Bayes centre lifts it only to 35. At high effort the two
   are comparable: Fable 5.1 gains 4.8 from width and 3.3 from centring, Opus 6.7 and 3.1, Haiku
   11.1 and 7.8 ([Centring vs width](results/core-v1/REPORT.md#centring-vs-width); covered steps
   84-99%). Fable 5.2 @low is the exception at low effort: 0.98 of the Bayes width, +0.5 from
   the Bayes width and +1.2 from the Bayes centre. At low effort Haiku and Sonnet quote at under
   half the Bayes width, closer to the zero-profit Glosten-Milgrom quote (0.27), and lose more
   than twice as much to informed traders as Bayes (0.93 vs 0.41 prior sd per episode).
   Most of the Bayes edge is monopoly spread from noise traders whose price sensitivity is
   disclosed (Bayes capture 1.92 vs adverse selection 0.41 prior sd per episode). Quoting tight
   may partly reflect a competitive-market habit, and `glosten-milgrom` is the competitive quote.
   See [methodology §3.1](docs/methodology.md).
4. **Two setups fall below a static quoter.** Sonnet (15%) and Haiku (0%) at low effort do
   worse than `static`, which quotes the prior mean ± one sd and never updates (47%).
5. **Order flow separates the top models.** Across consecutive steps within a stage (trades and
   quiet steps both carry information), Fable and Opus move their quotes about as far as the
   Bayes quoter does (β flow 0.84-1.03; Fable 5.2 @low 0.93). Haiku at high effort reaches 80%
   with β flow 0.30: it quotes wide enough to survive informed traders but barely learns from
   them, like `bayes-noflow`. Every model handles public reveals well (β reveal 0.83-1.03).
6. **Token count does not explain it.** Haiku at low effort writes as many output tokens per
   quote as Opus at high effort (about 1,700) and captures no edge. At high effort Haiku writes
   about 6,500 per quote, 3.7 times as many as Opus, to reach 80%. Fable 5.2 @low writes 1,362,
   fewer than Opus @high (1,750) or Fable 5.1 @high (2,101), and scores highest.
7. **Low-effort Sonnet and Opus lean towards textbook games, but this is suggestive only.**
   Sonnet @low scores 21.5 points higher on classic than perturbed games [8.1, 35.7] and Opus
   @low 9.6 [1.8, 17.5] (raw p 0.006 and 0.009). After Holm correction across the ten LLM setups
   neither is significant at 5% (0.060 and 0.081), and no other setup shows a gap. This fits
   recall, but textbook setups (standard dice, uniform priors) may also be easier to compute. The
   design does not separate the two.
8. **Realized P&L would not rank these models.** Detecting a difference of 0.1 prior sd per
   episode between the top two LLM setups, Fable 5.2 @low and Fable 5.1 @high, needs about 38
   episodes with xPnL and about 425 with realized P&L (11 times as many; REPORT.md, variance
   section). Over these 120 episodes the realized P&L difference ends slightly below zero while
   the expected one stays positive (figure below). For single LLM agents the ratio is 4-12. A
   leaderboard built on realized P&L from a few dozen episodes mostly measures luck.
9. **Fable 5.1 and Opus at high effort match a fixed-width quoter around the exact mean.**
   `bayes-mean` (exact posterior mean ± 1.40 posterior sd) scores 86.3 [83.0, 89.0]. Fable 5.1
   @high is +4.4 [-0.1, 8.7] above it (Holm p = 0.53), Opus @high +1.4 [-4.0, 6.4], Fable 5.2
   @low +11.1 [8.4, 14.3]. The myopic reference is close to the best one-step policy:
   `bayes-lookahead` scores 100.8 [100.2, 101.5].

### Effort curve

![Edge vs reasoning effort](docs/figures/effort.png)

Opus 5.5 is the only model run at three effort levels: low 60.0 [56.4, 63.7], medium 72.7 [67.6,
77.1], high 87.7 [83.7, 91.2]. Medium − low is +12.6 [8.8, 16.6] and high − medium +15.0 [12.5,
17.6], both Holm p = 0.014. Output grows with effort: 664, 1,228 and 1,750 tokens per quote. At
medium effort Opus's width is 0.77 of the Bayes width, its adverse selection is 0.68 and its β
flow is 1.03, so it already reads order flow and still quotes too tight. Medium ran on Claude
Code 2.1.296; low and high (run 1) on the original version, so both steps above mix in the
version change. Within 2.1.296, high (run 2) minus medium is +11.1 [7.6, 14.7], so the curve
rises either way. Medium costs $37.70 per 1,000 quotes at 16.3 s per quote ([Cost](#cost)).
Fable 5.2 has a low-effort run only: at 97.4 it leaves too little room below the reference for
a higher effort to show a clear gain on `core-v1`.

### Run-to-run variability

Each high-effort setup has two to four runs, all scored on the same games and seeds. Claude
Code versions: run 1 earlier (not recorded), Opus and Haiku run 2 on 2.1.296, the 2026-10-30
runs (Fable and Sonnet run 2, Opus and Haiku run 3, Haiku run 4) on 2.1.308, and Opus run 4 on
2.1.330.

| setup | run | edge captured % [95% CI] | minus run 1, pp [95% CI] | SD across runs, pp |
| --- | --- | ---: | ---: | ---: |
| fable 5.1 @high | run 1 | 90.7 [87.5, 93.3] | - | |
|  | run 2 (2.1.308) | 88.6 [85.2, 91.7] | -2.1 [-3.7, -0.6] (p 0.017) | |
|  | pooled | 89.6 [86.5, 92.4] | - | 1.5 |
| opus 5.5 @high | run 1 | 87.7 [83.7, 91.2] | - | |
|  | run 2 (2.1.296) | 83.8 [79.8, 87.8] | -3.9 [-6.8, -1.2] (p 0.008) | |
|  | run 3 (2.1.308) | 85.3 [81.0, 89.0] | -2.4 [-4.7, 0.2] (p 0.094) | |
|  | run 4 (2.1.330) | 86.4 [82.8, 89.6] | -1.3 [-3.1, 0.8] (p 0.22) | |
|  | pooled | 85.8 [82.1, 89.1] | - | 1.7 |
| haiku 5.5 @high | run 1 | 79.9 [72.9, 85.2] | - | |
|  | run 2 (2.1.296) | 90.4 [87.8, 92.5] | +10.5 [6.2, 16.1] (p < 0.001) | |
|  | run 3 (2.1.308) | 83.2 [77.9, 87.3] | +3.3 [-1.4, 8.9] (p 0.21) | |
|  | run 4 (2.1.308) | 84.6 [78.7, 89.6] | +4.7 [-1.9, 11.1] (p 0.17) | |
|  | pooled | 84.5 [80.5, 87.8] | - | 4.4 |
| sonnet 5.5 @high | run 1 | 69.2 [63.8, 74.8] | - | |
|  | run 2 (2.1.308) | 71.9 [66.3, 77.0] | +2.7 [-0.9, 6.3] (p 0.16) | |
|  | pooled | 70.6 [65.2, 75.6] | - | 1.9 |

- **What the same-day runs show.** The 2026-10-30 runs share one day and one Claude Code
  version, so they compare the four models on equal footing. Against run 1 the first run of
  each setup on that version moved -2.1 (Fable), -2.4 (Opus), +3.3 (Haiku) and +2.7 (Sonnet)
  points: mixed signs, not one shift for the version.
- **Within one version, Haiku's two runs nearly agree; the sample is two runs.** Haiku runs 3
  and 4 used the same Claude Code version (2.1.308), day, games, seeds and prompts (the same
  prompt hash on all 120 episodes; median prompt-token difference per step -1). Run 4 minus run
  3 is +1.4 [-4.5, 6.8] (p 0.66), higher on 32 of 60 games: an SD of 1.0 point for the pair,
  against 4.4 across all four Haiku runs and gaps of 5.8 to 10.5 points between run 2 (2.1.296)
  and the other three. Within-version drift therefore looks smaller than the cross-version
  spread for this setup, but one pair is one draw of it. The paired interval is about as wide as
  between runs on different versions, so drift of several points within a version is not
  ruled out, and family scores still moved up to 7.0 points between the two (cards +6.4, coin
  -7.0, dice +6.0). Other setups have no same-version pair.
- **Opus run 4 narrows the Opus spread.** On a fourth Claude Code version (2.1.330) Opus @high
  scored 86.4, 1.3 [-3.1, 0.8] below run 1 (p 0.22) and 1.1 [-0.7, 2.9] above run 3 on 2.1.308
  (p 0.25). Its four runs span 83.8 to 87.7, and the SD across them is 1.7 points (2.0 from the
  first three). Version changes have so far moved Opus by at most 3.9 points from run 1.
- **Haiku's 10.5-point swing was not a lasting effect of a newer Claude Code.** Runs 3 and 4,
  on a newer version again, scored 83.2 and 84.6: 3.3 and 4.7 above run 1 (neither
  significant), and 7.2 and 5.8 below run 2 (p < 0.001 and 0.034). That run 2 sits well above
  two agreeing runs on 2.1.308 fits "2.1.296 suited Haiku" a little better than "run 2 was a
  high draw", but with one 2.1.296 run it cannot tell which. Cards drive most of it (43.8,
  80.4, 58.4 and 64.8 in runs 1-4; the other families stay within about 13 points). Its score
  ranks with how much it wrote, 6,516, 7,695, 7,899 and 8,634 output tokens per quote for 79.9,
  83.2, 84.6 and 90.4, which is suggestive at four runs. Haiku @high is the least stable setup.
- **Fable 5.1 leads Opus at high effort in every pairing of runs, by 0.9 to 6.9 points.**
  Pooled: +3.8 [1.9, 5.9] (Holm p < 0.001 across the six pooled pairs). Same day and version
  (Fable run 2 against Opus run 3): +3.3 [0.6, 6.0] (p 0.029, unadjusted, one of eight run
  pairings). Six of the eight run pairings exclude zero (unadjusted intervals); Fable run 2
  against Opus run 1 is +0.9 [-1.3, 3.4] (p 0.48) and against Opus run 4 +2.2 [-0.2, 4.6]
  (p 0.078). The pooled gap is more than twice either setup's SD across runs, but SDs from two and
  four runs are rough, and the pooled interval resamples games, not runs: a Welch t-test on the
  six run means (90.7, 88.6 against 87.7, 83.8, 85.3, 86.4) gives t 2.85, df 2.3, p 0.087 at full
  precision (0.086 from these rounded values; REPORT.md's pooled table prints it for every
  pair), so the lead is not established at the run level.
- **Pooled, Opus and Haiku at high effort are indistinguishable:** Opus − Haiku is +1.3 [-2.5,
  5.5] (p 0.53), and +2.1 [-3.2, 7.8] and +0.7 [-4.1, 5.7] between Opus run 3 and Haiku runs 3
  and 4 (same day and version). Run against run their order flips: run 1 against run 1 is +7.8
  [1.8, 15.1], run 2 against run 2 is -6.6 [-11.0, -2.2]. Haiku @high beats Sonnet @high
  pooled, +14.0 [9.3, 18.3] (Holm p < 0.001); in run 1 alone the gap was not significant after
  correction.
- **The bootstrap does not cover drift.** The game bootstrap covers sampling across games
  within a run. The spread between runs (date, server state, Claude Code version) comes on
  top, so a gap of a few points between top setups needs several runs of each.

### Cost

What each setup costs per quote at API list prices, against the edge it captures. The dashed
line is the Pareto frontier: no other setup is both cheaper (or faster) and better.

![Cost and latency vs edge](docs/figures/cost.png)

| setup | runs | edge captured % | USD / 1,000 quotes | USD / 1,000 quotes, 5-min writes | USD / core-v1 run | seconds / quote | cost frontier | latency frontier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| haiku 5.5 @low | 1 | -0.4 | 1.07 | 0.99 | 0.92 | 13.5 | yes | |
| haiku 5.5 @high | 4 | 84.5* | 4.11 | 4.01 | 3.53 | 39.5 | yes | |
| sonnet 5.5 @low | 1 | 14.8 | 12.27 | 10.53 | 10.55 | 12.6 | | yes |
| sonnet 5.5 @high | 2 | 70.6* | 21.37 | 19.65 | 18.38 | 18.8 | | |
| opus 5.5 @low | 1 | 60.0 | 22.59 | 19.14 | 19.43 | 12.7 | | yes |
| opus 5.5 @medium | 1 | 72.7 | 37.70 | 32.83 | 32.42 | 16.3 | | |
| opus 5.5 @high | 4 | 85.8* | 43.82 | 40.15 | 37.68 | 20.6 | yes | |
| fable 5.1 @low | 1 | 59.8 | 59.34 | 51.25 | 51.03 | 15.3 | | |
| fable 5.2 @low | 1 | 97.4 | 70.52 | 64.56 | 60.65 | 16.2 | yes | yes |
| fable 5.1 @high | 2 | 89.6* | 124.53 | 116.02 | 107.10 | 32.9 | | |

\* Setups with several runs show the pooled edge and the pooled cost and latency. USD per core-v1
run is 0.86 times USD per 1,000 quotes. "5-min writes" prices every cache write as a 5-minute write,
the API default.

- **Haiku at high effort is the value pick.** Pooled over four runs it captures 84.5% of the
  Bayes edge, against 85.8% for pooled Opus @high, at about 1/11 of the price ($4.11 against
  $43.82 per 1,000 quotes). The difference is not significant. Sonnet @low, Sonnet @high, Opus
  @low, Opus @medium and Fable 5.1 @low cost 3.0-14.4 times as much and score lower; pooled,
  Haiku @high beats Sonnet @high by 14.0 [9.3, 18.3] points. Haiku @high is also the least
  stable setup (SD 4.4 points across four runs).
- **Fable 5.2 @low tops both frontiers.** It is 9.7 [6.5, 13.2] points above Opus @high (first
  runs) for 1.6 times the pooled Opus price, and it beats Fable 5.1 @high (89.6 pooled) at 57%
  of its price and half its latency. Fable 5.1 @high, Opus @medium and Opus @high leave the
  latency frontier, and Fable 5.1 @high leaves the cost frontier.
- **Latency ranks the setups differently.** Haiku at high effort is the slowest (39.5 s per quote
  pooled; it writes about 6,500-8,600 tokens per answer). The latency frontier is Sonnet @low,
  Opus @low and Fable 5.2 @low. Fable 5.2 at low effort reaches 97.4% at 16.2 s per quote, and
  Opus at low effort 60% at 12.7 s. Opus @high run 2 partly overlapped
  with CPU-heavy jobs on the same machine, which may inflate its CLI start-up time.

Costs are the list prices of the tokens each call used (`mmarena.pricing`, prices as of
2026-11-21). On a subscription the cost is usage limits, not dollars. Notes:

- Costs price Claude Code's cache writes as 1-hour writes. Claude Code 2.1.296, 2.1.308 and
  2.1.330 report every write as 1-hour, and traces now record `cache_write_1h_tokens`. With the
  API's default 5-minute writes the same tokens cost up to about 15% less at low effort (Opus
  @low $22.59 to $19.14 per 1,000 quotes). The frontier does not change.
- Claude Code 2.1.296 adds a small auxiliary Haiku call per request (about 1.6k input tokens). It
  is recorded in traces but excluded from these costs (about $0.18 per core-v1 run). The same
  version also sends the answering model about 600 more prompt tokens per quote, which adds
  cache writes worth about $4.8 per 1,000 Opus quotes, so costs for runs on 2.1.296 (Opus
  @medium, Opus and Haiku @high run 2) are not exactly like-for-like with the original runs.
  Runs on 2.1.308 sit in between (about 200-260 extra prompt tokens, almost no auxiliary
  calls); runs on 2.1.330 send about 50 fewer prompt tokens than the original version and made
  no auxiliary calls. The frontier does not change.
- The `anthropic:` provider's default `max_tokens` is 8192, but 198 of 860 Haiku @high replies
  (run 1) used more output tokens (maximum 43,375). To reproduce through the API, pass
  `--max-tokens 64000`.
- Latency is the provider-reported time per quote through `claude -p`, with CLI start-up and four
  calls in parallel.
- In the original runs, Claude Code's own cost field priced Haiku 5.5 at Opus rates, 40 times
  too high ($138.60 against $3.47 per 1,000 Haiku @high quotes). Traces since then store the
  list price, not Claude Code's figure, so they do not show whether later versions fixed it.
  mm-arena costs runs from token counts regardless.

Full report: [results/core-v1/REPORT.md](results/core-v1/REPORT.md). Traces for every episode
are in [results/core-v1/](results/core-v1/); `mm-arena report results/core-v1` rescores them.

![Edge vs quote width](docs/figures/spread.png)

![Realized vs expected P&L](docs/figures/variance.png)

One episode, Sonnet 5.5 at low effort on the classic urn game. After the first draw its quotes
(blue) hug the posterior mean; the Bayes quotes (orange, dashed) are almost three times as wide
overall. Expected profit of its quotes: 6.5. The Bayes quoter, from the same states: 15.2.

![Example episode](docs/figures/episode-sonnet-5.5-low.png)

## How it works

```
hidden state ω (dice, cards, coin bias, urn)      contract settles at V(ω)
stage 1: quote, quote, quote  ->  reveal die 1  ->  stage 2: quote, quote, quote  ->  ...  settle
each quote: one counterparty arrives
   informed (prob α): knows V, buys if V > ask, sells if V < bid
   noise (prob 1-α):  values at fair value + N(0, s), same rule
```

- **Exact posterior.** Outcomes are enumerated (at most 250k; 14 to 2,197 in `core-v1`, median
  85.5). Reveals and fills (and quiet steps) update the posterior by Bayes' rule under the
  disclosed trader model.
- **Exact score per quote.** For every quote, the simulator computes its expected one-step profit
  given public information, split into spread *capture* and *adverse* selection.
- **xPnL, not P&L.** The headline score sums those expectations along the path the agent played.
  It has the same expectation as realized P&L but strips out the luck of who arrived and what
  the dice were, the same idea as luck-adjusted scoring in poker (DIVAT, AIVAT).
- **Common random numbers.** The hidden outcome and every counterparty draw depend only on
  `(game, seed)`. All agents face identical episodes; comparisons are paired.
- **Contamination probe.** Each family has a *classic* variant (three standard dice, a 52-card
  deck) and *perturbed* variants generated per seed (odd dice, custom decks, unusual contracts).
  A model that does better on classic than perturbed games may be recalling rather than
  reasoning.

Details, formulas and limitations: [docs/methodology.md](docs/methodology.md).

### Reference quoters

| agent | what it does |
| --- | --- |
| `bayes` | exact posterior, quote maximising one-step expected profit. The 100 mark. |
| `bayes-noflow` | same, but ignores what trades reveal. The gap measures learning from order flow. |
| `bayes-mean` | exact posterior mean ± 1.40 posterior sd (k tuned on a separate seed set). Exact centre, one fixed width rule. |
| `bayes-lookahead` | exact posterior, one-step lookahead. Shows how much the myopic 100 mark leaves. |
| `glosten-milgrom` | exact posterior, zero-profit quote `ask = E[V \| buy]`. A tight market is not a profitable one. |
| `static` | prior mean ± one prior sd, never updated. |
| `random` | random quotes around the prior. |

### Game families

| family | hidden state | contract | classic variant |
| --- | --- | --- | --- |
| `dice` | 2-4 dice, custom faces, some loaded | sum | three d6 |
| `cards` | 2-3 cards from a custom deck | sum | three cards from a 52-card deck |
| `transform` | dice or cards | max, min, range, product, count above a threshold | product of two d6 |
| `coin` | coin picked from a set of biases, n flips | heads (times a multiplier) | fair or double-headed coin |
| `urn` | urn with an unknown number of red balls | red balls in the urn | uniform prior, 10 balls |

## Install

```sh
uv tool install "mm-arena[all] @ git+https://github.com/h-a-forster/mm-arena"
# or
pip install "mm-arena[all] @ git+https://github.com/h-a-forster/mm-arena"
```

Python 3.11+. The only required dependency is numpy. Extras: `anthropic`, `openai`, `plot`
(matplotlib), `all`.

## Quick start

Baselines need no API key and finish in seconds:

```sh
mm-arena run --agent bayes --agent static --agent glosten-milgrom --suite core-v1
mm-arena report runs/core-v1
```

Run a model:

```sh
export ANTHROPIC_API_KEY=...
mm-arena run --agent anthropic:claude-sonnet-5-5@low --suite core-v1 --limit 1

export OPENAI_API_KEY=...
mm-arena run --agent openai:gpt-5.1 --suite core-v1

# any OpenAI-compatible server: vLLM, Ollama, LM Studio, OpenRouter
mm-arena run --agent "openai:qwen3:8b@http://localhost:11434/v1" --suite smoke

# Claude Code headless mode, using the local login
mm-arena run --agent claude-cli:claude-opus-5-5@low --suite core-v1 --limit 1

mm-arena report runs/core-v1
```

Play it yourself, then get a step-by-step comparison with the Bayes quoter:

```sh
mm-arena play --family dice --variant classic
```

Other commands:

```sh
mm-arena prompt --family coin --seed 3     # the exact prompt an LLM sees
mm-arena games --suite core-v1             # list games
mm-arena show runs/core-v1/bayes.jsonl --episode 3 --plot ep.png
mm-arena suites
```

### Agent specs

| spec | meaning |
| --- | --- |
| `bayes`, `bayes-noflow`, `bayes-mean`, `bayes-lookahead`, `glosten-milgrom`, `static`, `random` | reference quoters |
| `anthropic:MODEL[@EFFORT]` | Anthropic Messages API (`ANTHROPIC_API_KEY`) |
| `openai:MODEL[@BASE_URL][@EFFORT]` | OpenAI or any compatible server (`OPENAI_API_KEY`, `OPENROUTER_API_KEY` for openrouter.ai) |
| `claude-cli:MODEL[@EFFORT]` | `claude -p` with no tools, no MCP, no settings |
| `scripted:TEXT` | fixed reply, for tests |

Runs are resumable: rerunning the same command skips finished episodes. Replies are cached in
`.mmarena-cache/`, keyed by the full request plus game, episode and attempt, so a rerun or a
rescore costs nothing (and a replicate needs `--no-cache`). Provider failures (auth, rate
limits, outages) exclude the episode instead of scoring it.

## Metrics

| metric | meaning | ideal |
| --- | --- | --- |
| edge captured | `100 · Σ xPnL / Σ xPnL(bayes)` on shared episodes | 100 |
| xPnL/sd, PnL/sd | expected and realized P&L per episode, in prior sd of the value | high |
| width / Bayes | quote width relative to the Bayes quote at the same state | ~1 |
| adverse | expected loss to informed traders per episode | low |
| mid abs z | distance of the quote mid from the posterior mean, in posterior sd | ~0 |
| β flow, β reveal | how much the mid moves per unit of Bayes-optimal move, after trades and quiet steps within a stage (order flow), and across reveals | 1 |
| dominated | quotes that lose for sure if hit (bid above the highest possible value) | 0 |
| invalid | unparseable or crossed replies | 0 |

## Suites

| suite | games | episodes | use |
| --- | --- | --- | --- |
| `smoke` | 5 | 5 | CI, quick checks |
| `core-v1` | 60 | 120 | the leaderboard |
| `full-v1` | 160 | 480 | tighter intervals |

Suites are versioned. A generator change that alters any game ships as a new suite version.

## Reproduce

```sh
git clone https://github.com/h-a-forster/mm-arena && cd mm-arena
uv sync --all-extras --dev
uv run pytest
uv run mm-arena run --suite core-v1 --out runs/core-v1   --agent bayes --agent bayes-noflow --agent bayes-mean --agent bayes-lookahead --agent glosten-milgrom --agent static --agent random
for model in claude-haiku-5-5 claude-sonnet-5-5 claude-opus-5-5 claude-fable-5-1; do
  for effort in low high; do
    uv run mm-arena run --agent claude-cli:$model@$effort --suite core-v1 --out runs/core-v1
  done
done
uv run mm-arena run --agent claude-cli:claude-opus-5-5@medium --suite core-v1 --out runs/core-v1
uv run mm-arena run --agent claude-cli:claude-fable-5-2@low --suite core-v1 --out runs/core-v1
# a replicate (stored as agent#r2); see below
uv run mm-arena run --agent claude-cli:claude-opus-5-5@high --name 'claude-cli:claude-opus-5-5@high#r2' --no-cache --suite core-v1 --out runs/core-v1
uv run mm-arena report runs/core-v1
uv run python scripts/figures.py runs/core-v1 docs/figures
```

The response cache key holds the provider, model, options, `max_tokens`, prompts and a salt (game,
episode, attempt), not the agent name. A replicate through the cache would replay the first run's
replies, so `mm-arena run` refuses an LLM `#rN` name (N >= 2) without `--no-cache`.

`scripts/readme_numbers.py` rebuilds `REPORT.md`, `summary.json` and `leaderboard.csv` in every
`results/*/` from the traces and exits non-zero if they differ from the committed files or if
`REPORT.md`'s run-level Welch test for Fable against Opus disagrees with the traces; then it
prints the README numbers that `REPORT.md` does not. CI runs it.

### Open-weight arm (prepared, not yet run)

Every LLM result above comes from a Claude model. The first open-weight arm, Qwen3-14B (Q4_K_M
GGUF, local, through llama.cpp's OpenAI-compatible server), is one command:

```sh
uv run python scripts/open_weight.py --gguf PATH/Qwen3-14B-Q4_K_M.gguf --server PATH/llama-server
```

It refuses to start if more than 2 GiB of GPU memory is already in use or the GGUF's SHA-256
is not the pinned one, starts `llama-server` with pinned flags (Qwen3 thinking-mode sampling: temperature
0.6, top-p 0.95, top-k 20; thinking capped at 8,192 tokens; 2 parallel slots), runs `bayes` and
the model on `core-v1` into `results/core-v1-open-weight/` in a resume loop, records the
llama.cpp build, flags and GGUF hash in `harness.json`, and writes the report. It is a separate
directory on purpose: adding an agent to `results/core-v1` would change the Holm families and so
the published p-values. Expect a run of several hours, since each quote may think for up to
8,192 tokens; run `--suite smoke --out runs/open-weight-smoke` first to measure seconds per quote.
One run gives no run-level variance, and runs are the unit here (see
[Run-to-run variability](#run-to-run-variability)).

## Open questions

1. **How large is drift within one Claude Code version?** One pair measures it so far: Haiku
   @high runs 3 and 4 on 2.1.308 differ by 1.4 [-4.5, 6.8] points. More same-version pairs,
   for other setups too (`--name '...#rN'`, `--no-cache`), would turn that single draw into an
   estimate, and a second 2.1.296 run would show whether that version suited Haiku or its run 2
   was a high draw.
2. **Why does Haiku @high swing on cards?** Cards scored 43.8, 80.4, 58.4 and 64.8 in its four
   runs, and its score ranks with its output length. Read the traces in
   `results/core-v1/claude-cli_claude-haiku-5-5@high*.jsonl` and inspect single games with
   `mm-arena show ... --game ID`.
3. **Do LLMs quote tight from a competitive-market prior?** Try a prompt that names the monopoly
   setting (`src/mmarena/agents/prompt.py`). It needs a new prompt version and so a new suite
   version.
4. **Recall or computation on classic games?** The low-effort classic advantage is suggestive
   only. Use perturbed variants matched for difficulty (`src/mmarena/games/families.py`).
5. **How much headroom is there beyond one step?** `bayes-lookahead` gains under about 1%.
   With Fable 5.2 @low 2.6 points below the myopic reference, this bounds how far `core-v1` can
   still separate strong models. Start from `scripts/headroom.py` and `LookaheadAgent` in
   `src/mmarena/agents/baselines.py`.
6. **Does learning from order flow matter at a fixed width?** Compare agents with matched widths
   using `src/mmarena/decompose.py`.

## Limitations

- Stylised market: one counterparty per step, unit size, informed traders see the value
  exactly, noise traders value around the exact public mean.
- The reference is myopic. It does not value the information a quote generates, so a score
  above 100 is possible. One-step lookahead scores 100.8, so the myopic reference leaves under
  about 1% at that horizon; a deeper horizon could add more.
- `core-v1` is close to saturated at the top. Fable 5.2 @low scores 97.4, 2.6 points below the
  myopic reference, and one-step lookahead adds under 1 point above it, so gaps between strong
  models are now a few points, about the size of run-to-run drift. It ranks weaker setups well but separates strong ones
  poorly.
- The trader model is disclosed in full, including α and s. The benchmark measures reasoning
  under a known model, not estimating one from flow, and the score is expected P&L, so managing
  inventory risk over a horizon is not tested either.
- Most of the Bayes edge is monopoly spread, so a model that quotes tight from competitive-market
  habit is penalised here.
- LLM scores depend on the prompt and provider settings. The prompt is fixed for a suite
  version, and the provider spec is in each run's file name. The `core-v1` traces from before
  2026-10-30 (trace version 1) do not record the Claude Code version or what it adds to the
  prompt (see [Results](#results)). From trace version 2, each trace's `provenance` records the
  package version, provider options, the Claude Code CLI or SDK version, and a SHA-256 of the step-0
  prompt; what Claude Code adds to the prompt is still not visible.
- Sampling noise across games is in the bootstrap. Run-level drift is not. Replicates of the
  high-effort setups moved 1.3-4.7 points from run 1, except Haiku run 2 (+10.5), and SDs
  across runs are 1.5-4.4 points from two to four runs each. Drift within one Claude Code
  version rests on a single pair (Haiku @high runs 3 and 4, 1.4 points apart); every other
  replicate also changed version or day. Low- and medium-effort setups, Fable 5.2 @low
  included, have one run.

## Session suites (core-v2)

A second suite family sits beside `core-v1`. In `core-v2` (45 sessions: 15 `open` + 30 `mixed`,
1,080 quotes per run) the market maker plays each game for six rounds against the same crowd,
and the informed share α is hidden: one of `0.05`, `0.5`, and `0.9` with a disclosed prior, to
be learned from fills, quiet quotes, and settlements. Scores are shares of a known-regime
`oracle` (`100` = optimal myopic quoter told the true α), with an estimated theoretical ceiling
(`ce-1`, about `91`) printed beside them. Design and scoring:
[docs/methodology-v2.md](docs/methodology-v2.md); pre-registration:
[docs/prereg-core-v2.md](docs/prereg-core-v2.md). `core-v1` and its results are unchanged.

![core-v2 Leaderboard](docs/figures/core-v2/leaderboard.png)

| setup | runs | pooled [95% CI] | open | mixed | learning response | output tokens / quote |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `oracle` (told true α) | - | 100.0 | 100.0 | 100.0 | 0.87 | - |
| `bayes-lookahead` | - | 90.2 [86.9, 92.9] | 92.3 | 88.8 | 0.85 | - |
| **Gemini 4 Neon @medium** | 1 | **89.5** [85.9, 92.3] | 94.0 | 86.5 | 0.93 | 10,165 |
| **Gemini 4 Carbon @medium** | 1 | **88.7** [85.1, 91.5] | 92.2 | 86.4 | 0.96 | 11,407 |
| **Fable 5.2 @high** | 2 | 86.5, 86.0 | 90.0, 89.6 | 84.1, 83.6 | 0.94 | 3,534 / 3,472 |
| **Gemini 4 Hydrogen @high** | 1 | **83.2** [75.5, 89.6] | 91.9 | 77.4 | 0.94 | 14,858 |
| `bayes` (myopic Bayesian learner) | - | 78.2 [70.1, 85.5] | 91.6 | 69.3 | 1.00 | - |
| `bayes-nolearn` | - | 69.1 [63.1, 75.8] | 81.4 | 61.0 | 0.12 | - |
| **Opus 5.5 @high** | 3 | 64.6, 60.5, 68.2 | 74.9 | 57.8 | 0.44 | 1,710 |
| **Haiku 5.5 @high** | 1 | 54.8 [33.1, 67.0] | 58.8 | 52.2 | 0.47 | 11,747 |
| **Opus 5.5 @low** | 1 | 17.0 [-30.5, 44.2] | 24.4 | 12.2 | 0.08 | 465 |
| **Sonnet 5.5 @high** | 1 | -1.2 [-64.5, 33.7] | 23.3 | -17.5 | 0.08 | 1,718 |

Every Gemini 4 arm completed 45/45 sessions with `0` invalid quotes (`3,240` quotes). Gemini 4
Neon @medium, Carbon @medium, and Hydrogen @high all separate cleanly above Opus 5.5 @high,
Haiku 5.5 @high, Opus 5.5 @low, and Sonnet 5.5 @high (Family A Holm `p <= 0.013`). Both Neon
@medium and Carbon @medium beat `bayes-nolearn` on `mixed` (Holm `p = 0.028` and `0.026`),
show positive learning response (Holm `p = 0.044`), and sit statistically tied with each other
(`p = 0.425`).

![core-v2 Efficiency Pareto frontier](docs/figures/core-v2/pareto.png)

Because subscription-metered CLI runs do not have per-token USD billing, the Pareto chart plots
score against output tokens/quote and median provider latency, and `REPORT.md` logs measured
account-quota deltas directly:

| Gemini arm (`core-v2`, 45 sessions) | pooled | tokens / quote | median s / quote | weekly quota Δ | 5h quota Δ |
| --- | ---: | ---: | ---: | ---: | ---: |
| `agy-cli:gemini-4-neon-medium` | 89.5 | 10,165 | 62.7 | 8.0% | ~31% (across reset) |
| `agy-cli:gemini-4-carbon-medium` | 88.7 | 11,407 | 92.2 | 36.0% | ~143% (across resets) |
| `agy-cli:gemini-4-hydrogen-high` | 83.2 | 14,858 | 53.3 | 3.0% | ~24% (across reset) |

Full report: [results/core-v2/REPORT.md](results/core-v2/REPORT.md); baseline extension:
`results/tight-v2/`; 12-session pilot (including `gemini-helium-high` at `91.2` and
`gemini-4-neon-high` at `83.4`, which enter no `core-v2` test):
[results/pilot-v2/REPORT.md](results/pilot-v2/REPORT.md).

### Prior Expectations vs. Observed Results (and Diagnostic Hypotheses)

Standard scaling priors predicted monotonic gains with model tier (`carbon > neon > hydrogen`),
higher reasoning effort (`neon@high > neon@medium`), lower token use from `helium` vs.
`hydrogen`, and stable rankings from `pilot-v2` to `core-v2`. Trace decompositions reveal four
empirical inversions—separating what the step-level traces directly prove from what remains a
testable hypothesis:

1. **Effort inversion on `pilot-v2` (`neon@high` 83.4 vs. `neon@medium` 89.9 at 2.8x tokens):**
   *Proved from traces:* `neon@high` averaged `28,397` output tokens/quote (`27,806` thinking)
   yet scored `94.0` on `open` (#1 LLM on `pilot-v2`, pricing shortfall `1.3` pts); its entire
   drop came on `mixed, alpha = 0.05` (`67.2` vs. `93.4`, information shortfall `29.3` vs.
   `11.6`), driven overwhelmingly by one session (`dice-s441eb5c0`, `-2.81` prior-sd) where two
   round-1 fills pushed `P(0.05)` to `0.03` and `neon@high` mirrored wide myopic spreads for four
   straight zero-fill rounds. *Hypothesis:* Extra thinking may reinforce strict myopic
   conservatism after pessimistic updates, or `n = 12` path variance may dominate; a full
   `core-v2` run of `neon@high` would separate the two.
2. **Fast vs. flagship models matched on `open`, then split on `mixed` (`hydrogen@high` 83.2 vs.
   `neon@medium` 89.5 on `core-v2`):** *Proved from traces:* Both achieved identical single-step
   pricing shortfall (`0.7` pooled pts, vs. `2.6` for Fable 5.2 @high) and matched on `open`
   (`91.9` vs. `94.0`). The `9.1`-point `mixed` gap (`77.4` vs. `86.5`) comes almost entirely
   from the **information gap** (`21.4` vs. `12.8` pts) and `mixed` expected fill rate (`15.6%`
   vs. `19.2%`; myopic `bayes` `13.1%`): on three `mixed, alpha = 0.05` sessions
   (`dice-s4cd36679`, `urn-s1a338c29`, `transform-s156859d7`), `hydrogen@high` tracked myopic
   `bayes` into a zero-fill freeze-out (`+7.56` vs. `+7.79` on `dice-s4cd36679`), while
   `neon@medium` and `carbon@medium` probed tighter in round 1 (`9.5–10.1` vs. myopic
   `16.1–16.4`), revealed `alpha = 0.05`, and earned `+29.30` and `+29.19`. (Inventory risk is
   unpriced beyond the `+/-3` cap, so inventory penalties play no role.) *Hypothesis:* Faithfully
   solving single-step myopic Bayes causes fast models to inherit `bayes`'s freeze-out trap,
   whereas larger tiers implicitly probe like one-step lookahead.
3. **`carbon@medium` (88.7) did not beat `neon@medium` (89.5) on `core-v2` despite 4.5x higher
   weekly quota:** *Proved from traces:* After leading `pilot-v2` (`91.9` vs. `89.9`),
   `carbon@medium` tied `neon@medium` on `core-v2` `mixed` (`86.4` vs. `86.5`) with slightly
   tighter pricing error (`0.5` vs. `0.7` pts), while trailing by `1.8` pts on `open` (`92.2`
   vs. `94.0`, higher adverse selection `1.63` vs. `1.20 sd/session`; paired `p = 0.425`).
   *Hypothesis:* Both sit within ~1–2 points of the `~91` information ceiling, so the `0.7`-point
   flip is consistent with single-run variance near saturation.
4. **`helium@high` used +61% more tokens than `hydrogen@high` on `pilot-v2`:** *Proved from
   traces:* `gemini-helium-high` averaged `23,242` output tokens/quote (`22,485` thinking, `-5%`
   weekly quota) vs. `14,456` (`14,035` thinking, `-2%` weekly) for `hydrogen@high`, scoring
   `91.2` vs. `90.2` (`+2.5` on `mixed`). *Hypothesis:* General token-efficiency gains do not
   automatically carry over to `@high`-effort discrete Bayesian arithmetic; `@medium` effort
   likely recovers token efficiency.

#### What It Takes to Do Well & Predictions for Future Models

Across all 11 `core-v2` LLM setups, scores are governed by four separable capabilities:
(1) exact Bayesian fair-value and spread-width calibration (`<1` pt pricing shortfall for Gemini
4 vs. `28–33` pts for weaker models), (2) cross-round regime learning (`learning_response`
`0.93–0.96`), (3) early-round probing without defensive freeze-out (`~19–21%` `mixed` fill rate
vs. `13.1%` for myopic `bayes`), and (4) calibrated reasoning budgets (`3.5k–11.4k` tokens/quote;
returns flatten or invert past `23k+`).

Because `core-v2` has an estimated theoretical ceiling of **~91** (`bayes-lookahead` `90.2`) and
frontier Gemini 4 models already sit within **~1–2 points of ceiling** with **`<1` point of
pricing shortfall** on both `open` and `mixed`, `core-v2` cleanly separates current models across
a ~90-point ladder and remains a strong yardstick for smaller, fast, and local open-weight
models—while separating next-generation frontier models will require a harder **v3** benchmark
(non-stationary mid-session regime switches, explicit inventory risk and skew pricing, and
linked multi-asset or options quoting).

**Falsifiable predictions for future runs:**
- Future small reasoning models will cross `>=91` on `open` (`<1.5` pricing error) before
  closing their `mixed, alpha = 0.05` gap unless they sustain `>=18%` expected fill rate on
  `mixed`.
- Running `carbon@high` or `neon@high` on full `core-v2` will gain `<=1.5` points over
  `neon@medium` (`89.5`) while staying Pareto-dominated on tokens/quote and latency.
- `gemini-helium@medium` will cut output tokens/quote by `>=40%` vs. `helium@high` (`23.2k`)
  while remaining within `~2` points on `pilot-v2`.
- Prompting `hydrogen@high` to probe tighter in round 1 will close more than half of its
  `9.1`-point `mixed` gap to `neon@medium` without pushing pricing error above `2.0`.

Full trace-level breakdown and per-session diagnostics:
[results/core-v2/REPORT.md](results/core-v2/REPORT.md#prior-expectations-vs-observed-results-and-diagnostic-hypotheses).

## Related work

Builds on Glosten and Milgrom (1985) for the market model and on DIVAT/AIVAT for luck-adjusted
evaluation. Unlike LLM trading benchmarks that score realized P&L on market data (StockBench,
InvestorBench, Alpha Arena), it measures belief updating and adverse-selection pricing under a
disclosed trader model, where the reference quote is exact. See
[docs/related-work.md](docs/related-work.md).

## Citation

```bibtex
@software{mm_arena,
  title  = {mm-arena: a benchmark of Bayesian reasoning for LLM agents in market-making games},
  author = {{h-a-forster}},
  year   = {2026},
  url    = {https://github.com/h-a-forster/mm-arena}
}
```

## License

MIT
