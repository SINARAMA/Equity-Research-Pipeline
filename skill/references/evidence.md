# Evidence — the measured cases behind the rules
**NEVER RUNTIME READING (v36).** This file holds the measured cases, version histories and worked failures that justify rules — moved here so a run reads rules, not stories. It is read during version work (retrospectives, rule changes, acceptance post-mortems) and cited by anchor from the rule it supports. Nothing in this file is normative; where a sentence here seems to add a requirement, the rule's own file governs.


## <a name="weights-history"></a>The weight-version history (v3 → v4 → v5 → v6)

> **SUPERSEDED — kept as the ledger record of the v4 step. Current weights are v6: `0.70E + 0.30Q`, TWO scored factors (v33) — `W_E = 0.70` / `W_Q = 0.30` in `scripts/constants.py`.** *(P6.8, corrected v61: this line read “Current weights are v5 (0.60E + 0.20Q + 0.10M + 0.10S, v31)”, which is **superseded** — M and S were dissolved in v33. This file is never a runtime read, but it is cited by anchor from the rules it supports and a stale weight vector here is a stale weight vector.)* *Re-weighted 2026-08-27, owner-set (v4): D and R merged into one 20%-weight factor, R — Move Realization.* The two were measuring halves of one thing, and the recovery half was measuring the wrong thing: it scored the probability of a **full** recovery of a drawdown, while this profile buys near the bottom and sells into a **~10% bounce**. The old F2 hit its 2.5 cap on two of three scored runs, and the exit machinery (T1/T2, which sell on a partial move) had contradicted it since v3. **The merged factor absorbs both weights rather than freeing one**, because it now measures the thing this profile actually optimises for — getting the move — which is second in importance only to the valuation itself. **The score ledger logs this as a methodology delta, never a factor move, and the first memo after the change prints the score under both weight versions.** *(Re-weighted 2026-08-21: with severity removed from D, drawdown depth is carried only by E's probability-weighted legs and asymmetry denominator — the weight followed the content, E 33→40, D 20→13. **Re-weighted 2026-08-25, owner-set (v3): E 50%, D/R/M/Q/S 10% each, Factor 7 dropped from scoring entirely.** Consequence to state plainly in any memo after the change: at E = 50% the score is deliberately price- and probability-sensitive — the buy price, T1 and T2 all tighten and the full exit ladder prices again. The score ledger logs a weight version as a methodology delta, never a factor move; the first memo after a change prints the score under both versions.)*


## <a name="leased-capacity"></a>Leased capacity — the MSFT measured case (v17)

On the MSFT run, right-of-use assets obtained in exchange for finance-lease liabilities ran $3.1bn → $11.6bn → $20.5bn across three fiscal years and $15.5bn in a single half, against $49.3bn of cash capex in that half; capital intensity read 27% of revenue on the cash-flow statement and **35.5% on the truth**.

## <a name="maintenance-basis"></a>Maintenance vs total capex — the MSFT measured case (v20)

*(On the MSFT run the two bases were $62.8bn and $107.4bn — a 71% gap — and the bear case, the trend table and the momentum read all ran on the lower one alone.)*

## <a name="length-rule"></a>The v16 word-count bar — the measured loss (v17)

The v16 bar produced a measured loss: on the MSFT run three trim-and-recount cycles cost roughly a quarter of the wall-clock between lock and delivery, removed mechanism sentences and fiscal-year labels the reader wanted, and still landed 82% over the bar. A rule violated on every run of a hard case disciplines nothing and pushes toward cutting the wrong things.

## <a name="order-book"></a>The order-book test — the MSFT measured case (v17/v18)

**On the MSFT run it returned 16.7% against a 28.7% company return and a 46% figure implied by the cash-flow group's terminal — and moved the group weighting 50/50 → 40/60, changing the base by $10.57 a share.**

## <a name="scope-matching"></a>Scope-matching — the MSFT measured case (v18)

On the MSFT run the contracted share was **76%** ($156bn of a $206bn annualised Microsoft Cloud run-rate); the unmatched computation returned **16.6%** and the scope-matched one **22.0%**, a difference large enough to move the group weighting and, with it, the locked base by more than $20 a share. The unmatched version was the number that ran.

## <a name="beta-band"></a>The beta band that excluded its own disclosure — MSFT (v20)

*(Diagnosed on the MSFT run: the band ran 1.15–1.45 around a fundamental beta of 1.30 while the own 5-year monthly regression, printed two lines below, was 1.09 — outside the band, and worth $57 a share on the base.)*
