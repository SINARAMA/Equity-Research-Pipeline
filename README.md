# Equity Research Pipeline

[![tests](https://github.com/SINARAMA/Equity-Research-Pipeline/actions/workflows/tests.yml/badge.svg)](https://github.com/SINARAMA/Equity-Research-Pipeline/actions/workflows/tests.yml)
![checks](https://img.shields.io/badge/checks-1%2C646%20passing-brightgreen)
![python](https://img.shields.io/badge/python-3.10%2B-blue)

**A price-blind stock valuation and scoring system.** It values a company from its SEC filings,
locks that value *before* it is allowed to see the share price, then scores the gap between value
and price from 0 to 10 for a six-month, long-only horizon.

## In one minute

- **What it does:** turns a ticker into a full research memo: four valuation methods, bear, base and bull cases, a buy price and a score.
- **What I did:** designed the method, the scoring model and the rules, and ran it on real companies to find where it broke.
- **How it is checked:** 11 test suites with 1,646 checks run on every change, and a release gate stops any build that breaks a rule.

## Featured call: Novo Nordisk (August 2026)

| | |
|---|---|
| Verdict | **3.0 / 10, sell / do not buy** (risk class: speculative) |
| Price on the memo date | $47.19 per ADR (26 Aug 2026 close) |
| Locked value per ADR, bear / base / bull | $14.78 / **$32.66** / $58.00 |
| Buy price set by the model | **$35.03** |
| Expected six-month return | −12.7%, with 83.1% of 10,000 simulated paths valuing it below the price |
| Price on 11 Dec 2026 | $40.67, **down 13.8%** (52-week low $35.12) |

**Why:** semaglutide was 73.9% of FY2025 revenue and its US compound patent expires in 2032, and
owner earnings fell 61% in FY2025 while revenue grew 6.4%.

**What could have flipped it:** the memo says the call hinges on one input it could not settle.
At Capital IQ's measured beta of 0.35, instead of the industry beta of 1.02, the same model
scores Novo 7.3, a buy. The memo reports both rather than picking the one it liked.

[Read the full memo](example/NVO-2026-08-27.md) · prices only, no dividends.

## How it works

1. **Collect:** as-filed financials from SEC EDGAR, the Treasury curve, industry betas. No prices.
2. **Value, blind:** DCF, residual income, earnings power and dividend models, weighted 25 / 50 / 25 across bear, base and bull.
3. **Lock:** the value is frozen. A check fails the build if any price data was read before this point.
4. **Score:** 0.70 × expected return and asymmetry + 0.30 × business quality, with a six-month target price.
5. **Memo:** valuation tables, the scenarios, what would prove the call wrong, and the score.

## What I did, and what Claude did

| I did | Claude Code (AI coding agent) did |
|---|---|
| Designed the valuation method and the 0 to 10 score | Wrote most of the Python and the tests |
| Wrote and certified the rules the system follows | Turned each rule into code and checks |
| Ran it on real companies and judged where it went wrong | Ran the audit passes that hunted for defects |
| Decided what each finding meant for the method | Made almost all of the commits |

## Repository

```
README.md   You are here
example/    The Novo Nordisk memo
docs/       How it was built, version by version, and the working documents
skill/      The system: rulebook (SKILL.md), code, tests, data fixtures, release packages
```

## Run the tests

```bash
git clone https://github.com/SINARAMA/Equity-Research-Pipeline.git && cd Equity-Research-Pipeline/skill
export SEC_USER_AGENT="Your Name you@example.com"   # SEC asks every client to identify itself
for t in pipeline/test_*.py; do python3 "$t" | tail -1; done
```

<details>
<summary><b>Timeline</b> (August to December 2026)</summary>

| When | Versions | What happened |
|---|---|---|
| Mid August | v6 to v12 | The method written as a rulebook: owner earnings, up to four valuation methods, the price-blind lock |
| 17 to 25 Aug | v13 to v20 | Rules certified, then the first full backtest |
| 26 to 27 Aug | v21 to v33 | Review of the first five live analyses; the score cut from five factors to two |
| 29 to 30 Aug | v33 to v39 | Blind-pair tests failed four times, and the arithmetic moved from prose into code |
| 30 to 31 Aug | v44 to v64 | Pinned data sources, a consistency gate, and an audit that found 89 defects |
| 31 Aug to 9 Sep | v65 to v78 | Automated audit loop, each pass attacking the system from a new angle |
| 13 Dec | v78.1 | Tidied for publication; no change to the method |

The full story, with every release and the commit that shipped it, is in [docs/how-it-was-built.md](docs/how-it-was-built.md).
</details>

*A personal research project, not investment advice.*
