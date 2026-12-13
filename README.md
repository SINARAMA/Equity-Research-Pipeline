# Equity Research Pipeline

[![tests](https://github.com/SINARAMA/Equity-Research-Pipeline/actions/workflows/tests.yml/badge.svg)](https://github.com/SINARAMA/Equity-Research-Pipeline/actions/workflows/tests.yml)
![checks](https://img.shields.io/badge/checks-1%2C646%20passing-brightgreen)
![release](https://img.shields.io/badge/release-v78.1-blue)
![python](https://img.shields.io/badge/python-3.10%2B-blue)

**A reproducible, price-blind equity valuation and scoring system for US large caps.**

It values a company from fundamentals first, locks that valuation *before* it is allowed to see
the share price, and then turns the gap between value and price into a standardized
0–10 **Investment Opportunity Score** for a long-only, six-month horizon.

The design rule behind everything here: **code does every deterministic step, and judgment is
only used where judgment is genuinely needed.** Every number in a finished analysis has to be
reproducible by machine from that run's saved inputs.

## Sample result

[Microsoft, backtested as of 1 April 2026](samples/MSFT-backtest-2026-04-01.md): **Investment
Opportunity Score 4.2 / 10** at a price of $369.37, with a buy price of **$283.51**. The
probability-weighted intrinsic return was −34.6%: the business was executing well, but the price
sat above every scenario the valuation could defend.

## Timeline

| When (2026) | Versions | What happened |
|---|---|---|
| Mid August | v6 to v12 | The method written as a rulebook: owner earnings, up to four valuation methods, the price-blind lock |
| 17 to 25 Aug | v13 to v20 | Rules certified, then the first full backtest (Microsoft as of 1 April 2026) |
| 26 to 27 Aug | v21 to v33 | Review of the first five analyses; the score cut from five factors to two |
| 29 to 30 Aug | v33 to v39 | Blind-pair acceptance tests failed four times, and the arithmetic moved from prose into code |
| 30 to 31 Aug | v44 to v64 | Pinned data layer, consistency gate, and an audit that found 89 defects |
| 31 Aug to 9 Sep | v65 to v78 | Automated audit loop, each pass attacking the system from a new angle |
| 13 Dec | v78.1 | Repository tidied for publication (packages moved to `releases/`), no change to the method |

The git history starts on 30 August at v62, when the project moved into a repository; v6 to v61
are recorded in [CHANGELOG.md](CHANGELOG.md) and [docs/milestones/](docs/milestones/). Each
release from v62 to v78.1 is listed in [docs/releases.md](docs/releases.md) with its date and a
link to the commit that shipped it, so the progression is visible commit by commit.

---

## What it does

| Stage | What happens |
|---|---|
| **1. Collect fundamentals** | Pulls as-filed financials from SEC EDGAR (XBRL company facts, 8-Ks, Form 4 insider filings), the Treasury yield curve, and Damodaran's betas and equity risk premium. No price data is touched at this stage. |
| **2. Price-blind valuation** | Builds owner earnings and a year-1 bridge to management guidance, pre-registers the assumptions (discount rate, growth, terminal margin, ROIC), then runs up to four methods: DCF (owner earnings / FCFF / FCFE), residual income, growth-free earnings power value, and DDM where payout drives value. Bear, base and bull scenarios are weighted 25 / 50 / 25. |
| **3. Lock** | The intrinsic value is locked. Only now may the pipeline read the price, market cap, multiples or analyst targets. A check called the *price-blind wall* fails the build if any price-bearing data leaks in earlier. |
| **4. Research** | Consensus estimates, earnings surprises, short interest, transcripts and filings are layered on for the market and company research. |
| **5. Score** | Score = **0.70 × E + 0.30 × Q**. **E** is the probability-weighted expected return and the upside/downside asymmetry from the locked valuation. **Q** is business durability and structural risk. A six-month target price comes from a warranted-multiple bridge, and every score is printed with its sensitivity to beta, the speed at which the value gap closes, and the growth path. |
| **6. Memo** | A standard research memo with the valuation tables, scenario ledger, an adversarial "what would make this wrong" section and the score. |

**How it got here:** [docs/evolution.md](docs/evolution.md) walks through the versions, from a
written rulebook to a tested codebase, and what each failed test changed.

**See it in action:** [samples/](samples/) has a full research memo on Microsoft, run as a
backtest as of 1 April 2026.

## Why it is built this way

- **Anchoring is the enemy.** Seeing the price first pulls every estimate toward it, so the
  valuation is finished and locked before the price is retrieved.
- **Two analysts should get the same answer.** The acceptance test is a *blind pair*: two
  independent runs on the same company, without seeing each other's work, must agree.
- **One field, one data provider.** Each input is pinned to a single source. If that source
  fails, the run stops and says so rather than quietly switching vendors and producing a
  plausible but incomparable number.
- **A fix without a test is a claim, not a repair.** Every defect found is logged in a register
  (`pipeline/defects.py`) and can only be marked fixed when it names a test that fails on the
  old code and passes on the new.

## Engineering

- **About 33,000 lines of Python and Bash**, nearly half of it tests.
- **11 test suites, 1,646 checks, all passing** (as of v78.1).
- **A release gate** (`scripts/release.sh`) that runs every suite, builds the package
  deterministically (byte-identical rebuilds), and runs 15 consistency checks, from
  contradictions between the rulebook and the code to the price-blind wall. It deletes the
  package if anything fails.
- **CI on GitHub Actions** that re-runs the gate from the default branch before anything merges,
  so a branch cannot weaken the check that guards it.
- **CI on every push** runs all eleven suites (the badge at the top).

## How this was built

I designed the methodology, the scoring model and the rules, and decided what each audit finding
meant for the method. Claude Code, an AI coding agent, wrote most of the code and almost all of
the commits, which is why the commit messages read as an engineer's working notes. The repo
includes the multi-agent audit loop (an auditor agent and a fixer agent, each pass attacking the
system from a different angle) that found and closed the defects.

## Repository layout

```
SKILL.md                 The rulebook: method, phase order, scoring rules
references/              Detailed specs: valuation methods, scoring, data sources, memo format, backtesting
scripts/
  valuation_model.py     Valuation library: DCF variants, residual income, EPV, DDM, scenario lattice, Monte Carlo
  f1_engine.py           Deterministic scoring engine: discount rate, adequacy test, expected return, score
  edgar.py, xbrl.py      SEC EDGAR and XBRL readers
  macro.py               Treasury curve, Damodaran ERP and betas, Fama-French industry betas
  release.sh             The only build path: suites, package, gate
pipeline/
  sources.py             Pinned provider registry (one provider per field)
  primitives.py          Data-layer primitives
  consensus.py           Consensus estimates and surprise history
  consistency.py         The consistency gate (checks C0 to C14)
  defects.py             Defect register
  test_*.py              The 11 test suites
harvest/                 SEC company-facts fixtures used by the tests
docs/evolution.md        How the system changed from version to version, and why
docs/releases.md         Every release since v62, with its date and commit
docs/milestones/         Working documents from the turning points: audits, handoffs, defect register
samples/                 A complete sample memo (Microsoft backtest)
CHANGELOG.md             Every release and every rule change, v6 to v78.1
releases/                Built release packages; the regression suites test against earlier ones
```

## Running the tests

Python 3.10 or newer. The core runs on the standard library; `openpyxl` is needed only for the drawdown module's Excel input.

```bash
cd pipeline
for t in test_*.py; do echo "$t"; python3 "$t" | grep -E "passed|/[0-9]+$" | tail -1; done
```

The data scripts read the SEC contact string from an environment variable, because SEC EDGAR
asks every client to identify itself:

```bash
export SEC_USER_AGENT="Your Name you@example.com"
```

To build and gate a release package:

```bash
scripts/release.sh v79 releases
```

## Tech stack

Python · Bash · GitHub Actions · SEC EDGAR / XBRL · US Treasury · Damodaran · Fama-French ·
Alpha Vantage · Polygon · Claude Code

## Status

The valuation engine, scoring engine and data layer are complete and tested. The system is in
validation: the blind-pair acceptance test is the remaining gate before it is treated as
production-ready.

*This is a personal research project, not investment advice.*
