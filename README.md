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

- **Frontier reasoning models are now locked against the mathematical ceiling on `core-v2`
  (hidden crowd toxicity α):** Gemini 4 Neon @medium (**89.5**, **88.5**, **89.1**; mean **89.0**,
  run SD **0.47**), Gemini 4 Neon @high (**89.4**), and Gemini 4 Carbon @medium (**88.7**,
  **88.6**; mean **88.7**, run SD **0.07**) sit within ~1–2 points of the estimated **~91**
  theoretical ceiling (`bayes-lookahead` **90.2**), separating above Fable 5.2 @high (**86.5**,
  **86.0**; Neon @medium Welch `p = 0.005`) and far ahead of Opus 5.5 @high (**64.6**), with
  **`<=1.2` points** of pooled single-step pricing error and `0%` invalid quotes across `7,560`
  Gemini 4 quotes.
- **Active probing separates top models better than raw size:** On `core-v2`, Gemini 4 Neon
  @medium matches the much heavier Carbon @medium (`89.0` three-run mean vs. `88.7` two-run mean,
  Welch `p = 0.326`) at **4.3–4.5x lower subscription quota usage**, while smaller fast models
  (`Hydrogen @high`, `83.2`) match flagships on pure math (`open`, `91.9`) yet lose ~9 points on
  noisy crowds (`mixed`, `77.4`) by quoting too cautiously early on and freezing themselves out of
  learning.
- **Extra thinking tokens plateau past ~10–11k tokens/quote:** On full `core-v2`, raising Neon
  from `@medium` to `@high` (`89.4` vs. `89.0` mean, paired `p = 0.806`) adds only `+0.3` points
  of statistically indistinguishable gain at **2.6x tokens, 2.4x latency, and 3.0x weekly quota**
  (confirming the `pilot-v2` drop `83.4` vs. `89.9` was single-session path variance), and
  `Helium @high` used `61%` more tokens than `Hydrogen @high` on hard discrete probability
  arithmetic.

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
- **Lookahead Bayes quoter (`bayes-lookahead`):** A stronger baseline that accounts for the
  information value of early quotes (quoting slightly tighter early to learn whether the crowd is
  informed).
- **Expected P&L (`xPnL`) / oracle share:** The exact average profit of a model's quotes (removing
  random settlement luck), reported as a percentage of a reference baseline (`100` = reference,
  `0` = never quoting, negative = expected loss).

</details>

---

## Main Benchmark: `core-v2` (Hidden Regime α)

In **`core-v2`** (45 sessions: 15 `open` + 30 `mixed`, 6 rounds × 4 quotes = **1,080 quotes per
arm**), the market maker quotes against the same crowd across six rounds while the informed share
**α is hidden**—drawn from `{0.05, 0.5, 0.9}` with a disclosed prior—and must be learned from
fills, quiet quotes, and round settlements. Scores are shares of a known-regime `oracle` (`100` =
optimal myopic quoter secretly told the true α), alongside an estimated theoretical ceiling
(`ce-1`, about **91**) for any quoter that must learn α from public flow.

Design & scoring: [docs/methodology-v2.md](docs/methodology-v2.md) · Pre-registration:
[docs/prereg-core-v2.md](docs/prereg-core-v2.md) · Full report & traces:
[results/core-v2/REPORT.md](results/core-v2/REPORT.md).

![core-v2 Leaderboard](docs/figures/core-v2/leaderboard.png)

| setup | runs | pooled [95% CI] | open | mixed | learning response | output tokens / quote |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `oracle` (told true α) | - | 100.0 | 100.0 | 100.0 | 0.87 | - |
| `bayes-lookahead` | - | 90.2 [86.9, 92.9] | 92.3 | 88.8 | 0.85 | - |
| **Gemini 4 Neon @medium** | 3 | 89.5, 88.5, 89.1 | 94.0, 91.9, 92.3 | 86.5, 86.3, 86.9 | 0.93, 0.95, 0.92 | 10,165 / 10,239 / 10,329 |
| **Gemini 4 Neon @high** | 1 | **89.4** [84.8, 92.7] | 93.0 | 86.9 | 0.78 | 26,787 |
| **Gemini 4 Carbon @medium** | 2 | 88.7, 88.6 | 92.2, 91.5 | 86.4, 86.7 | 0.96, 0.94 | 11,407 / 11,407 |
| **Fable 5.2 @high** | 2 | 86.5, 86.0 | 90.0, 89.6 | 84.1, 83.6 | 0.94, 0.94 | 3,533 / 3,472 |
| **Gemini 4 Hydrogen @high** | 1 | **83.2** [75.5, 89.6] | 91.9 | 77.4 | 0.94 | 14,858 |
| `bayes` (myopic Bayesian learner) | - | 78.2 [70.1, 85.5] | 91.6 | 69.3 | 1.00 | - |
| `bayes-nolearn` | - | 69.1 [63.1, 75.8] | 81.4 | 61.0 | 0.12 | - |
| **Opus 5.5 @high** | 3 | 64.6, 60.5, 68.2 | 74.9, 69.9, 77.0 | 57.8, 54.3, 62.3 | 0.44, 0.45, 0.56 | 1,710 / 1,703 / 1,658 |
| **Haiku 5.5 @high** | 1 | 54.8 [33.1, 67.0] | 58.8 | 52.2 | 0.47 | 11,747 |
| **Opus 5.5 @low** | 1 | 17.0 [-30.5, 44.2] | 24.4 | 12.2 | 0.08 | 465 |
| **Sonnet 5.5 @high** | 1 | -1.2 [-64.5, 33.7] | 23.3 | -17.5 | 0.08 | 1,718 |

Every Gemini 4 run completed 45/45 sessions with `0` invalid quotes (`7,560` quotes across seven
runs). Gemini 4 Neon @medium, Neon @high, Carbon @medium, and Hydrogen @high all separate cleanly
above Opus 5.5 @high, Haiku 5.5 @high, Opus 5.5 @low, and Sonnet 5.5 @high (Family A Holm
`p <= 0.018`). Neon @medium, Neon @high, and Carbon @medium all beat `bayes-nolearn` on `mixed`
(Holm `p = 0.022`, `0.032`, and `0.031`), show positive learning response (Holm `p = 0.048`), and
sit statistically tied with each other (`p >= 0.465`, Holm `p = 1.000`). Across three independent
runs, Neon @medium scored `89.5`, `88.5`, and `89.1` (mean `89.0`, run SD `0.47`; `mixed`
`86.5` / `86.3` / `86.9`), separating cleanly above Fable 5.2 @high (`86.5`, `86.0`; gap `+2.8`,
pooled run SD `0.40`, Welch `t = 7.90`, `df = 2.9`, `p = 0.005`), while Carbon @medium reproduced
within `0.09` points (`88.7`, `88.6`, run SD `0.07`; Welch vs. Neon @medium `t = -1.27`,
`df = 2.1`, `p = 0.326`; vs. Fable 5.2 @high `t = 10.54`, `df = 1.1`, `p = 0.050`).

### Efficiency & Shortfall Breakdown

![core-v2 Efficiency Pareto frontier](docs/figures/core-v2/pareto.png)

Because subscription-metered CLI runs do not have per-token USD billing, the Pareto chart plots
score against output tokens/quote and median provider latency, and `REPORT.md` logs measured
account-quota deltas directly:

| Gemini arm (`core-v2`, 45 sessions) | pooled | tokens / quote | median s / quote | weekly quota Δ | 5h quota Δ |
| --- | ---: | ---: | ---: | ---: | ---: |
| `agy-cli:gemini-4-neon-medium` | 89.5 | 10,165 | 62.7 | 8.0% | ~31% (across reset) |
| `agy-cli:gemini-4-neon-medium#r2` | 88.5 | 10,239 | 63.4 | 8.0% | ~34% (across reset) |
| `agy-cli:gemini-4-neon-medium#r3` | 89.1 | 10,329 | 69.1 | 8.0% | 37.0% |
| `agy-cli:gemini-4-neon-high` | 89.4 | 26,787 | 156.8 | 24.0% | ~91% (across reset) |
| `agy-cli:gemini-4-carbon-medium` | 88.7 | 11,407 | 92.2 | 36.0% | ~143% (across resets) |
| `agy-cli:gemini-4-carbon-medium#r2` | 88.6 | 11,407 | 97.3 | 34.0% | ~139% (across resets) |
| `agy-cli:gemini-4-hydrogen-high` | 83.2 | 14,858 | 53.3 | 3.0% | ~24% (across reset) |

![core-v2 Shortfall decomposition](docs/figures/core-v2/shortfall.png)

### Prior Expectations vs. Observed Results (and Diagnostic Hypotheses)

Standard scaling priors predicted monotonic gains with model tier (`carbon > neon > hydrogen`),
higher reasoning effort (`neon@high > neon@medium`), lower token use from `helium` vs.
`hydrogen`, and stable rankings from `pilot-v2` to `core-v2`. Trace decompositions reveal four
empirical findings—separating what the step-level traces directly prove from what remains a
testable hypothesis:

1. **Effort plateau on `core-v2` (`neon@high` 89.4 vs. `neon@medium` 89.0 mean) after inverting
   on `pilot-v2` (83.4 vs. 89.9):** *Proved from traces:* The `pilot-v2` drop came from one
   `mixed, alpha = 0.05` session (`dice-s441eb5c0`, `-2.81` prior-sd gap vs. `neon@medium`). On
   full 45-session `core-v2`, `neon@high` scored `89.4 [84.8, 92.7]` (`open` `93.0`, `mixed`
   `86.9`), statistically tied with `neon@medium`'s three-run mean `89.0` (paired `p = 0.806`,
   Holm `p = 1.000`). Rather than freezing out, `neon@high` probed **more** aggressively on
   `core-v2` (`73%` vs. `33–35%` probing in rounds 1–2, width `0.94x` vs. `0.98x`, `mixed` fill
   rate `24.9%` vs. `18.7–19.2%`, reaching `0.78` mass on the true regime by round 6), trading
   slightly higher pooled pricing error (`1.2` vs. `0.5–0.7`) for a `-2.8`-point favorable path
   term—technically extending the mean-score Pareto frontier by `+0.3` points at `2.6x` output
   tokens (`26,787`), `2.4x` median provider latency (`156.8 s`), and `3.0x` weekly quota
   (`24.0%`). *Hypothesis:* Extra thinking tokens past `@medium` shift toward tighter probing
   without breaking `core-v2`'s `~91` ceiling.
2. **Fast vs. flagship models matched on `open`, then split on `mixed` (`hydrogen@high` 83.2 vs.
   `neon@medium` 89.5 / 88.5 / 89.1 on `core-v2`):** *Proved from traces:* Both achieved
   near-identical single-step pricing shortfall (`0.7` pooled pts for `hydrogen@high` and
   `neon@medium` `#r1`, `0.6` for `#r2`, `0.5` for `#r3`, vs. `2.5–2.6` for Fable 5.2 @high) and
   matched on `open` (`91.9` vs. `94.0` / `91.9` / `92.3`). The `~9`-point `mixed` gap (`77.4` vs.
   `86.5` / `86.3` / `86.9`; run-averaged Family A paired `p = 0.065`, Holm `p = 0.520`) comes
   almost entirely from the **information gap** (`21.4` vs. `12.6–13.2` pts) and `mixed` expected
   fill rate (`15.6%` vs. `18.7–19.2%`; myopic `bayes` `13.1%`): on three `mixed, alpha = 0.05`
   sessions (`dice-s4cd36679`, `urn-s1a338c29`, `transform-s156859d7`), `hydrogen@high` tracked
   myopic `bayes` into a zero-fill freeze-out (`+7.56` vs. `+7.79` on `dice-s4cd36679`), while
   `neon@medium` and `carbon@medium` probed tighter in round 1 (`9.5–10.1` vs. myopic
   `16.1–16.4`), revealed `alpha = 0.05`, and earned `+29.30` and `+29.19`. (Inventory risk is
   unpriced beyond each game's `+/-3` to `+/-5` position cap, so inventory penalties play no role.)
   *Hypothesis:* Faithfully solving single-step myopic Bayes causes fast models to inherit
   `bayes`'s freeze-out trap, whereas larger tiers implicitly probe like one-step lookahead.
3. **`carbon@medium` (88.7 / 88.6, mean 88.7) did not beat `neon@medium` (89.5 / 88.5 / 89.1,
   mean 89.0) on `core-v2` despite ~4.4x higher weekly quota:** *Proved from traces:* After
   leading `pilot-v2` (`91.9` vs. `89.9`), `carbon@medium` reproduced tightly across two
   independent runs (`88.7` and `88.6`, run SD `0.07`, identical `11,407` tokens/quote) and tied
   `neon@medium` across three runs (`89.5`, `88.5`, `89.1`, run SD `0.47`; Welch `p = 0.326`,
   paired `p = 0.682`, Holm `p = 1.000`) on both `mixed` (`86.4` / `86.7` vs. `86.5` / `86.3` /
   `86.9`) and pricing error (`0.5` vs. `0.5–0.7` pts), while using `4.3–4.5x` more weekly quota
   (`34–36%` vs. `8%`). *Hypothesis:* Sub-`0.5`-point run SDs on both setups show ceiling
   saturation near `~91` rather than measurement noise.
4. **`helium@high` used +61% more tokens than `hydrogen@high` on `pilot-v2`:** *Proved from
   traces:* `gemini-helium-high` averaged `23,242` output tokens/quote (`22,485` thinking, `-5%`
   weekly quota) vs. `14,456` (`14,035` thinking, `-2%` weekly) for `hydrogen@high`, scoring
   `91.2` vs. `90.2` (`+2.5` on `mixed`). *Hypothesis:* General token-efficiency gains do not
   automatically carry over to `@high`-effort discrete Bayesian arithmetic; `@medium` effort
   likely recovers token efficiency.

### What It Takes to Do Well & Predictions for Future Models

Across all 15 `core-v2` LLM runs (9 distinct setups), scores are governed by four separable
capabilities:
1. **Exact Bayesian fair-value & spread-width calibration** (`0.5–1.2` pts pooled pricing shortfall
   for Gemini 4 vs. `25.9–32.5` pts for Opus/Haiku @high and `76.4–95.3` pts for Opus @low /
   Sonnet @high).
2. **Cross-round regime learning** (`learning_response` `0.92–0.96` for top `@medium`/`@high`
   arms, `0.78` with `73%` probing for `neon@high`, vs. `0.08–0.56` for weaker models).
3. **Early-round probing without defensive freeze-out** (`~19–25%` `mixed` fill rate vs. `13.1%`
   for myopic `bayes`).
4. **Calibrated reasoning budgets** (`3.5k–11.4k` tokens/quote; pushing to `26.8k` on `neon@high`
   yields `+0.3` pts at `2.6x` tokens and `3.0x` quota).

**Ceiling and outlook for v3:** Because `core-v2` has an estimated theoretical ceiling of **~91**
(`bayes-lookahead` `90.2`) and replicated frontier Gemini 4 models already sit within **~1–2
points of ceiling** with **`<=1.2` points of pooled pricing shortfall**, `core-v2` cleanly spans a
~90-point ladder for current, small, fast, and local open-weight models—while future frontier
separation will require a harder **v3** benchmark (non-stationary mid-session regime switches,
explicit inventory risk and skew pricing, and linked multi-asset or options quoting).

**Falsifiable predictions for future runs:**
- Future small reasoning models will cross `>=91` on `open` (`<1.5` pricing error) before closing
  their `mixed, alpha = 0.05` gap unless they sustain `>=18%` expected fill rate on `mixed`.
- Extra thinking tokens plateau past `~12k–15k` tokens/quote on `core-v2` (**confirmed for
  `neon@high`:** `89.4` vs. `neon@medium` `89.5` `#r1` / `89.0` mean, paired `p = 0.806`, at `2.6x`
  tokens and `2.4x` latency); the same ceiling bound should hold for `carbon@high`.
- `gemini-helium@medium` will cut output tokens/quote by `>=40%` vs. `helium@high` (`23.2k`) while
  remaining within `~2` points on `pilot-v2`.
- Prompting `hydrogen@high` to probe tighter in round 1 will close more than half of its
  `~9`-point `mixed` gap to `neon@medium` without pushing pricing error above `2.0`.

Full trace-level diagnostics: [results/core-v2/analysis.md](results/core-v2/analysis.md) and
[results/core-v2/REPORT.md](results/core-v2/REPORT.md).

### Pilot Suite (`pilot-v2`, 12 sessions) & Extensions

The 12-session `pilot-v2` suite (288 quotes/arm, separate from `core-v2` Holm families) includes
two additional arms not run on `core-v2`—**`gemini-helium-high` (91.2)** and a local open-weight
run, **Qwen4-35B-A3B (Spellbreaker IQ4_XS, local) (`-52.1`)**—alongside early pilot runs of the
four `core-v2` Gemini 4 setups:

| `pilot-v2` arm (12 sessions) | pooled [95% CI] | open | mixed | tokens / quote | weekly quota Δ |
| --- | ---: | ---: | ---: | ---: | ---: |
| `agy-cli:gemini-4-carbon-medium` | **91.9** [87.4, 94.4] | 92.3 | 91.4 | 11,139 | 9.0% |
| `agy-cli:gemini-helium-high` | **91.2** [85.1, 94.0] | 92.2 | 89.9 | 23,242 | 5.0% |
| `agy-cli:gemini-4-hydrogen-high` | **90.2** [82.6, 93.5] | 92.4 | 87.4 | 14,456 | 2.0% |
| `agy-cli:gemini-4-neon-medium` | **89.9** [82.4, 93.1] | 92.5 | 86.6 | 10,140 | 2.0% |
| `agy-cli:gemini-4-neon-high` | **83.4** [64.8, 95.1] | 94.0 | 69.8 | 28,397 | - |
| **Qwen4-35B-A3B (Spellbreaker IQ4_XS, local)** | **-52.1** [-298.6, 31.4] | -40.7 | -66.5 | 8,430 | - (local) |

`openai:qwen4-35b-a3b-iq4xs` is a local 4-bit quantized uncensored fine-tune (Spellbreaker IQ4_XS,
8,192 thinking-token cap; `0.7%` invalid quotes, `-0.01` learning response, `147.9` pricing
shortfall), not official FP16 Qwen 4 weights; it stays strictly in `pilot-v2` and is never mixed
into `core-v2`.

Full pilot report & figures: [results/pilot-v2/REPORT.md](results/pilot-v2/REPORT.md) · High-probe
extension (`tight-v2` baselines): [results/tight-v2/REPORT.md](results/tight-v2/REPORT.md).

---

## How It Works

```text
core-v2 session: hidden regime α ∈ {0.05, 0.5, 0.9} fixed across 6 rounds against the same crowd
  each round: hidden state ω (dice, cards, coin, urn, transform), contract settles at V(ω)
    quote -> quote -> reveal -> quote -> quote -> settle at V(ω)
  each quote: one counterparty arrives
    informed (prob α):  knows V, buys if V > ask, sells if V < bid
    noise    (prob 1-α): values at fair value + N(0, s), same rule
```

- **Exact posterior:** Hidden outcomes are small enough to enumerate exactly (`14` to `2,197`
  states), so the simulator tracks the exact public posterior over both `V(ω)` and `α` after
  every reveal, fill, quiet quote, and settlement.
- **Exact luck-free scoring (`xPnL`) & shortfall decomposition:** Every quote is scored by its
  exact expected one-step profit (cutting variance **11–18x** vs. realized P&L, like DIVAT/AIVAT
  in poker). In `core-v2`, total shortfall to the known-α oracle decomposes cleanly into
  `pricing + information + path + residual`.
- **Common random numbers & contamination probes:** Every agent sees identical hidden outcomes and
  counterparty draws (paired comparisons, session-level bootstrap 95% CIs, Holm-corrected tests).
  Each game family includes both *classic* and *perturbed* variants.

### Reference Quoters & Game Families

| baseline | what it does |
| --- | --- |
| `oracle` (`v2`) | Optimal myopic quoter secretly told the true informed share α (`100` mark in `core-v2`). |
| `bayes-lookahead` | Exact posterior + one-step lookahead valuing information from early quotes (`90.2` in `core-v2`, `100.8` in `core-v1`). |
| `bayes` | Exact posterior, myopic one-step optimum (`78.2` in `core-v2`; `100` mark in `core-v1`). |
| `bayes-nolearn` (`v2`) | Exact value posterior, never updates prior over α (`69.1` in `core-v2`). |
| `bayes-noflow` | Ignores what trades reveal; updates only on public reveals. |
| `bayes-mean` | Exact posterior mean with a fixed spread multiple. |
| `glosten-milgrom` | Zero-profit competitive quote `ask = E[V \| buy]`. |
| `static` / `random` | Unupdated prior quote / random quotes around prior. |

| family | hidden state | contract | classic variant |
| --- | --- | --- | --- |
| `dice` | 2–4 dice, custom faces, some loaded | sum | three d6 |
| `cards` | 2–3 cards from a custom deck | sum | three cards from a 52-card deck |
| `transform` | dice or cards | max, min, range, product, threshold count | product of two d6 |
| `coin` | coin picked from a set of biases, `n` flips | heads (× multiplier) | fair or double-headed coin |
| `urn` | urn with unknown red-ball count | red balls in the urn | uniform prior, 10 balls |

---

## Install & Quick Start

```sh
uv tool install "mm-arena[all] @ git+https://github.com/h-a-forster/mm-arena"
# or
pip install "mm-arena[all] @ git+https://github.com/h-a-forster/mm-arena"
```

Python 3.11+. Only `numpy` is required; optional extras: `anthropic`, `openai`, `plot`, `all`.

```sh
# Run reference baselines on core-v2 (seconds, no API key)
mm-arena run --agent baselines --suite core-v2 --out runs/core-v2
mm-arena report runs/core-v2

# Run an LLM on smoke-v2 (3 sessions), pilot-v2 (12), or core-v2 (45)
mm-arena run --agent agy-cli:gemini-4-neon-medium --suite smoke-v2 --out runs/smoke-v2
mm-arena run --agent claude-cli:claude-fable-5-2@high --suite smoke-v2 --out runs/smoke-v2
mm-arena run --agent "openai:local-model@http://127.0.0.1:8080/v1" --suite smoke-v2 --out runs/smoke-v2

# Interactive human play against the Bayes quoter
mm-arena play --family dice --variant classic
```

### Agent Specs & Suites

| spec | meaning |
| --- | --- |
| `baselines` (or individual names above) | reference quoters for the suite's format |
| `agy-cli:MODEL` | Antigravity CLI headless (`agy -p`, no tools, local login) |
| `claude-cli:MODEL[@EFFORT]` | Claude Code headless (`claude -p`, no tools, local login) |
| `anthropic:MODEL[@EFFORT]` | Anthropic Messages API (`ANTHROPIC_API_KEY`) |
| `openai:MODEL[@BASE_URL][@EFFORT]` | OpenAI or any OpenAI-compatible server (llama.cpp, vLLM, Ollama, OpenRouter) |
| `scripted:TEXT` | fixed reply, for tests |

| suite | size | regime α | use |
| --- | --- | --- | --- |
| `smoke-v2` / `pilot-v2` / **`core-v2`** | 3 / 12 / 45 sessions (72 / 288 / 1,080 quotes) | **hidden** (`{0.05, 0.5, 0.9}`) | **main active benchmark** |
| `tight-v2` | 15 sessions (360 quotes) | hidden | high-probe extension |
| `smoke` / `core-v1` / `full-v1` | 5 / 120 / 480 episodes | disclosed | archived v1 benchmark |

Runs are resumable and cached in `.mmarena-cache/` (replicates `#r2+` require `--no-cache`).
CI runs `uv run python scripts/readme_numbers.py` to confirm every committed `REPORT.md`,
`summary.json`, and `leaderboard.csv` under `results/*/` rebuilds byte-for-byte from the raw
JSONL traces.

---

## Archive: `core-v1` (Disclosed-Regime Benchmark)

> **Archived (Oct–Nov 2026):** In `core-v1` (60 games, 120 episodes, `15,480` Claude quotes, `0`
> invalid), the informed share α was disclosed upfront. **Fable 5.2 @low captured 97.4% [96.5,
> 98.1]** of the myopic Bayes edge—leaving under 3 points below `bayes` and `<1` point below
> `bayes-lookahead` (`100.8`)—which motivated creating `core-v2`.

![core-v1 Leaderboard](docs/figures/leaderboard.png)

![Edge vs reasoning effort](docs/figures/effort.png)

- **Reasoning effort dominated model tier in `v1`:** Going low → high lifted Haiku `0% → 80%`,
  Sonnet `15% → 69%`, Opus `60% → 88%`, and Fable 5.1 `60% → 91%` (all Holm `p = 0.014`).
- **Low effort failed on spread width:** Giving Sonnet @low the Bayes spread width alone lifted it
  from `16%` to `89%`.
- **Order flow separated the top models:** Fable and Opus updated quotes from order flow at
  `β flow = 0.84–1.03`, whereas Haiku @high reached `80%` with `β flow = 0.30`.
- **xPnL cut required episodes ~11x** vs. realized P&L for separating the top setups.

All `core-v1` tables, replicate variability runs, Claude Code version-drift notes, API cost
frontiers, and episode plots are preserved verbatim in **[docs/core-v1.md](docs/core-v1.md)** and
[results/core-v1/REPORT.md](results/core-v1/REPORT.md).

---

## Limitations

- **Stylized single-asset market:** One counterparty per step, unit size, exact value knowledge for
  informed traders, and no inventory-holding penalty beyond each game's `+/-3` to `+/-5` position
  cap in `core-v2`.
- **Frontier saturation on both suites:** `core-v1` saturated at `97.4%` (`Fable 5.2 @low`), and
  frontier Gemini 4 arms now sit within `~1–2` points of `core-v2`'s `~91` theoretical ceiling.
  Both suites remain sharp for small, fast, and local models, while future frontier separation will
  need non-stationary regimes, inventory risk/skew, and linked multi-asset or options quoting (`v3`).
- **Limited replicates on remaining arms:** Gemini 4 Neon @medium (`89.5`, `88.5`, `89.1`, run SD
  `0.47`), Gemini 4 Carbon @medium (`88.7`, `88.6`, run SD `0.07`), Fable 5.2 @high (`86.5`,
  `86.0`, run SD `0.32`), and Opus 5.5 @high (`64.6`, `60.5`, `68.2`, run SD `3.83`) now have two
  to three `core-v2` runs, whereas Neon @high, Hydrogen @high, Haiku 5.5 @high, Opus 5.5 @low, and
  Sonnet 5.5 @high have one run each; single-run gaps near the top (such as Neon @high `89.4` vs.
  Neon @medium `89.0` mean) remain within replicate variance.
- **Disclosed noise model:** Even in `core-v2` where α is hidden, the discrete α grid and noise
  scale `s` are disclosed in the prompt.

## Related Work

Builds on Glosten and Milgrom (1985) for the market model and on DIVAT/AIVAT for luck-adjusted
evaluation. Unlike LLM trading benchmarks that score realized P&L on historical market data
(StockBench, InvestorBench, Alpha Arena), `mm-arena` measures Bayesian belief updating and
adverse-selection pricing against exact mathematical baselines. See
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
