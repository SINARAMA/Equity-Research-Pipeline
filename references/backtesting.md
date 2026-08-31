# Backtesting — As-Of Analysis Without Hindsight

Invoked when the user supplies an as-of date: *"imagine today is 2025-06-01 — analyze GOOGL."* Call that date **T₀**. The entire skill then runs with **today = T₀**: same phases, same rules, same memo — every window, convention, vintage and expiry re-anchored. The purpose is calibration: score the skill's judgment against what a real analyst could have known, then (optionally, afterwards) against what actually happened.

## 1. Re-anchoring — every "today" becomes T₀

| Machinery | As-of reading |
|---|---|
| Price history & post-lock price | Daily series truncated at T₀'s close; the "current price" = the last close ≤ T₀ |
| Trailing 2-yr high, episode gate, 3-yr σ | Computed through T₀ only |
| Forward-multiple percentile (F6) | Own 5-yr range ending T₀ — **and the route is the mandated one: `receptivity.read_multiple_percentile(payload, current, as_of)` with `as_of = T₀`**, which truncates the vendor's 5Y weekly payload at T₀ and selects the level compared against it BY DATE, never by position. The reading is a **labelled PRICE percentile**; the honest conversion is the price series ÷ the consensus history and the free feed carries no EPS series, so rule 217c's standing choice applies here exactly as it does on a live run — supply a matching trailing-EPS series or **name the substitution**. **What is fixed here is the WALL, and this row does not pretend otherwise: the window and the level compared against it are both bounded at T₀, and the basis stays a labelled price percentile until an EPS series has a route into the reader — the reader has no argument to receive one today, so “÷ the consensus history” names a construction the corpus still cannot execute, live or as-of. The label is what the reader is owed in the meantime; closing the gap is a change to the call, not to this row.** Where fewer than 200 closes remain at or before T₀ the reader raises `receptivity.thin_series`: **the window a backtest can stand on is shorter than the one that was fetched, and a short window is REPORTED, never quietly extended past T₀.** *(v67 / P10.25: this row named a construction and no call, while 217b made the only admissible route a reader that took no as-of at all and compared the last bar of a live payload — one wall-clock route a backtest MUST use and one T₀ route it COULD NOT. Measured on 260 weekly closes flat to T₀ at bar 150 then re-rating: unbounded 99.6th, “hostile”; bounded at T₀ 57.7th, “neutral” — one of the three votes rule 205 moves `c` a rung on, flipped on the same window, and `c` moves the base exit multiple directly.)* |
| Short interest and days-to-cover | `receptivity.read_short_interest(payload, adv_shares, as_of)` with `as_of = T₀`: the plan requests `{'limit': 24}` semi-monthly periods counted back from NOW, so the payload reaches past T₀ and **the reader is the only thing that can stop it** — the settlement taken is the latest one **at or before T₀**. Where the exchange's published history cannot be reconstructed to T₀ at all, §3's **unavailable-as-of** treatment governs (v67 / P10.25) |
| Estimates & revisions | Read from **dated history series** (estimate history, guidance history, surprise history) at their T₀ snapshot — these exports are genuine point-in-time data. The mandated reader is `receptivity.read_revisions(estimates_payload, as_of)`, whose `as_of` **selects the fiscal-year row and therefore selects the reading**: it has raised `receptivity.as_of_required` since v61 rather than defaulting to the wall clock, which on one measured payload picked the wrong fiscal year and the opposite sign of breadth |
| Guidance | Only guidance issued on or before T₀; the "latest call" is the last call held ≤ T₀ |
| Filings & fundamentals | Only filings **filed** ≤ T₀ (filing date, not period end — a February-filed 10-K exists in March, not in January). **The route that implements it is named here, and it is 217b's own:** `primitives.latest_reported_period(facts, as_of)` for the filer's latest reported period, and `as_of = T₀` on `primitives.quarterly(facts, concept, latest_period, as_of=…)` and `primitives.stitched_or_raise(facts, concept, latest_period, as_of=…)`, which cut the walk on `filed` and take each period's value **as filed on or before T₀** rather than the latest restatement. `latest_period` is the PERIOD-END bound and is a different wall — it cannot express this row. *(v67 / P10.21: this line stated the correct basis for six releases and no rule in the corpus routed it to any mechanism, while the only admissible calls carried a period-end bound alone and the helper that reads the filed date was named nowhere in the rulebook at all.)* |
| Phase-0 envelope test (rule 3b) | `envelope.envelope_test(shares, close, as_of)` with `as_of = T₀`: `dei:EntityCommonStockSharesOutstanding` as filed ≤ T₀ × the close of the last bar ≤ T₀ — the trailing bar `sources.truncate_series(dates, values, at=…)` holds aside, with `at = T₀`, **not the tip of a series fetched to today**. *(v67 / P10.24: this table had no row for the envelope test or for the share count, so the gate that decides whether a name is inside the certified ≥$10bn universe at T₀ was the one Phase-0 object with no as-of reading anywhere — and rule 3b's own record is a pair run on a name below the floor that had been above it four sessions earlier, so the verdict is four sessions wide and the date it is read on is load-bearing.)* |
| Transcripts | Only calls held ≤ T₀ |
| Discount-rate inputs | rf = the 10-yr yield on T₀ — `macro.treasury_10y(as_of)`, whose `as_of` is required (the daily Treasury series has full history); ERP, industry-beta table and CRP at the provider's **vintage nearest before T₀** (Damodaran archives); each input dated |
| Industry beta — the Fama-French **regression** leg | `macro.ff_industry_beta(name, years, as_of)` with `as_of = T₀`. **The row above re-anchors the industry-beta TABLE by vintage; this leg is not a table and has no vintage to fall back on** — it is a regression computed here from the Kenneth French daily series, so its window bound is an argument the caller states or it ends at the last date in whatever zip is cached on the box. *(v67 / P10.23: this table re-anchored the Damodaran table and never the French regression, so the second of the two legs `sources.COMPOSITES` composes `beta_industry` from had no row here at all — 1.278 unbounded against 0.601 at T₀ on a cache with a break at T₀, in the input that reprices every scenario.)* |
| Insiders | Form 4 feed filtered to filings ≤ T₀ |
| Score expiry | T₀ + the standard rule (earlier of next earnings *as known at T₀* or +45 days) |
| Six-month horizon | T₀ + 6 months — which may lie in the analyst's past; that changes nothing inside the memo |

## 2. The hindsight wall

Mirrors the price-blind wall, and binds even harder:

> **No fact, number, event, narrative or price from after T₀ may be retrieved, cited, or used — in any input, any probability, any scenario, any sentence.** Every load-bearing judgment carries a **dated ≤ T₀ source retrieved in-session**. Web reads are restricted to documents dated ≤ T₀ (date-restricted queries; check the dateline before reading). A post-T₀ page opened by accident is closed, disclosed in one incidental-exposure line, and not used.

Probabilities are where hindsight leaks silently. The evidence-ledger discipline is the enforcement: every probability move cites one dated document, and in backtest mode **the citation's date is part of the audit** — a ledger row citing anything after T₀ is a wall breach, exactly as a locked value citing a market price would be.

**The honest-limitation line (mandatory in every backtest memo):** the analyst's training knowledge post-dates T₀ and cannot be fully sterilized — the model may "know" what happened next. The mitigation is procedural, not cognitive: every input, probability move and scenario assumption is document-traceable to ≤ T₀ sources, and anything that cannot be so traced does not enter the analysis. State this in one line above the evidence disclosure.

## 3. Per-source as-of playbook

**Point-in-time-safe (use freely, truncated at T₀):** price history exports; estimate/guidance/surprise **history** exports (dated series — read the T₀ column, not the latest); filings with filing date ≤ T₀ (EDGAR full-text search accepts date ranges); transcripts of calls ≤ T₀; the daily Treasury series; Form 4 feeds (dated); Damodaran archived vintages.

**Current-state pages are unusable** — today's capital structure, today's short interest, today's multiples, today's ownership panel, today's snapshot all describe the present, not T₀. Reroute: capital structure → the last 10-Q/10-K balance sheet filed ≤ T₀ plus its debt note; multiples history → compute from the price series ÷ the consensus history; ownership → 13F/13D/13G filings dated ≤ T₀; short interest → the exchange's published history where retrievable, else mark unavailable; key developments → the dated feed filtered ≤ T₀, else the 8-K stream ≤ T₀.

> **OPEN, REGISTERED, AND NOT DECIDED HERE — four of those reroutes have no route to be declared on (P11.30, v69).** `capital_structure`, `public_ownership`, `short_interest` and `key_developments` are handled by `sources.REGISTRY` and its route-(a) overrides, not by this paragraph: `public_ownership` and `short_interest` are pinned per route, and `capital_structure` and `key_developments` raise `sources.unpinned_field`. Measured, `sources.pin_for_route('public_ownership', 'backtest')` raises `sources.bad_route` — the function accepts routes `a`, `b` and `c` only, **so there is no backtest route for an override to live on**, while `sources.py`'s own discipline states that “a route override is declared BEFORE the run starts, is the same for every run on that route, and is written here rather than decided”. The reroutes above therefore stand as the RECORDED POSITION of this section and not as an instruction a run may execute for itself. **This is the same gap register row P10.22 records for the Damodaran archived vintages at §1's discount-rate row, at four further fields; it is RESERVED TO THE OWNER and is written down here so that P10.22's decision covers all five sites rather than leaving four behind.** Until it is taken, a backtest that needs one of these four fields **reports the position and picks no provider** — swapping one undeclared route for another is not a fix, and this row will not guess which one the registry should carry.

### Terminals render post-T₀ data by default — plan for it (v17)

An institutional terminal has no as-of mode. On the MSFT run every one of the following surfaced post-T₀ material before it could be avoided; **anticipate each, slice at parse time, and disclose — do not treat any of them as a run-ending breach:**

| Where | What leaks | The routine |
|---|---|---|
| Statements pages and exports | Completed post-T₀ fiscal years and quarters sit in the same sheet as the pre-T₀ history | Parse the workbook with a **column filter that drops any period ending after T₀ before anything prints**. Never eyeball the sheet |
| Transcripts pane | Opens the **newest** call by default, which in backtest mode is post-T₀ | Do not read the default document. Select the last call held ≤ T₀ by the certified double-click route, then close the viewer tab |
| Related-content / StreetAccount panels beside a document | Event rows carrying **post-T₀ dates and prices** | Read the document body only; the panel is never a source |
| Guidance and surprise history | Actual and price-impact columns for post-T₀ periods sit beside the guided ranges | Read the guided range and the ≤ T₀ actual columns; the post-T₀ actual column is the answer sheet — cover it |
| Every workstation header | A live price banner and the *current* next-earnings date | Neither is the T₀ price nor the T₀-known next-earnings date. Derive the latter from the issuer's own ≤ T₀ filing cadence |

**The disclosure is specific, not generic.** The memo's hindsight-wall line names each leak that actually occurred, with what was seen — "the statements page renders FY2026 full-year columns"; "the pane opened the Q4 FY2026 call before the Q2 call could be selected" — and affirms that no assumption moved. A wall whose unavoidable leaks are named is more credible than one silently claimed.

### The price-file receipt check must not read prices (v17)

The receipt check on a price export and the staged-not-parsed rule for post-lock files collide: verifying the export landed intact surfaces the last close, which is the one number the lock is meant to be blind to. **Resolution: on any post-lock-tagged price file the receipt check verifies the row count and the first and last DATE only — it never reads the price column, and the series is not loaded into working state until the lock line is written.** Where a run has already read a price during a receipt check, that is a disclosed deviation and not a re-run trigger: state it in the incidental-exposure line, since the wall is a rule about influence, not exposure.

**Restatement caveat.** Some terminals serve only latest-restated figures for old periods. Prefer the as-filed original (EDGAR); where only restated data is retrievable for a pre-T₀ period, say so in one line — it is a known, disclosed impurity, not a wall breach.

**Unavailable-as-of inputs.** Where a required input cannot be reconstructed as of T₀ (no dated series, no filing route), it is named **unavailable-as-of** in the evidence disclosure with the reroute attempted; the primitives count reflects it and the 7-of-9 gate governs as always. No degraded fallbacks: a current-state number is never dressed up as a T₀ number.

## 4. What does not change

Everything else. The price-blind lock order, the guidance bridge, the method groups and gates, the composite lattices, the probability prior and ledger, the factor rubrics, the episode machinery (episodes must **end** by T₀ — an episode still underwater at T₀ is the *current* drawdown, not history), the memo structure, the score. A backtest memo is a normal memo with T₀ in the header and the two extra lines (hindsight wall status; honest limitation).

## 5. Post-delivery evaluation — optional second stage, never inside the memo

Only after the memo is delivered, and only if the user asks, run the reveal:

> **Decompose the realised return before scoring the call — market, sector, then company (v18).** The horizon prices were built under the framework's standing **flat-market, flat-sector-multiple** assumption. Comparing a flat-market forecast against a raw realised return therefore tests the market call the framework explicitly refuses to make, and it misleads in **both** directions — flattering the call in a falling market and condemning it in a rising one. **Always report three numbers: the raw return from T₀, the benchmark's return over the identical window, and the company-specific residual.** The residual is what the scenario table is accountable for.
>
> *Worked example — MSFT, T₀ 2026-04-01, measured at 4.8 of 6 months:* raw **+31.9%**, Nasdaq-100 **+20.9%**, company-specific residual **+9.1%**. The raw figure sits above the modelled bull horizon (+28.2%); the residual sits between base (−10.9%) and bull (+28.2%). **The scenario set bracketed the company outcome and missed the market.** Also report **path, not just endpoint**: MSFT underperformed its own sector by 6.6 points for four of those months and traded below the T₀ price as late as 25 June; **63% of the entire move arrived in two sessions** on an earnings print that post-dated T₀. A call graded only on the endpoint learns the wrong lesson from a path like that.

| Compare | Against |
|---|---|
| PW 6-month expected return | The realized 6-month return from T₀, **decomposed into market, sector and company-specific components** |
| Scenario table (bear/base/bull horizon prices) | The realized path — which cell did reality land nearest? |
| The **two** Tier-1 observables — one for E, one for Q *(P6.26, corrected v61: read “The three Tier-1 observables”; the third was **M**, dissolved in v33, and the wording is **superseded**)* | Did each fire by expiry, and in which direction? |
| Thesis-breakers | Which tripwires actually tripped, and when |
| Recovery machinery (if a drawdown occurred) | Time-to-trough and whether it regained within 6 months |

Record the comparison in the score ledger as calibration evidence for future runs. **Never edit the delivered memo with hindsight** — the memo is the artifact being scored, and rewriting it destroys the experiment. Repeated backtests accumulate into a calibration record: how often did realized outcomes land inside the modeled range, and which factor's judgments ran hot or cold.

### The calibration protocol — how a programme of backtests earns the right to change a rule (v19)

**Systematic backtesting across many names and sectors is the correct activity, and it is not curve-fitting.** Testing a framework against out-of-sample history is how it becomes falsifiable; refusing to learn from outcomes would be the worse error. What follows is not a brake on that programme — it is the design that makes its conclusions mean something.

**What the curve actually is.** The framework carries roughly fifty tunable quantities: **two factor weights**, the band edges of the anchor tables, the 25/50/25 prior, the exit-multiple convergence fraction `c`, the 0.75× trough floor, the ±0.15 beta band, the residual-income persistence, the terminal-margin rules. Twenty observations against fifty knobs fits anything and learns nothing. **The binding constraint is parameters against observations, not sample size in isolation** — and it is why the protocol below spends most of its effort on which knobs are allowed to move at all.

*(v64 / P8.70: this list opened with ~~four factor weights~~ four releases after v33 dissolved M and S. There are **two** — `Score = 0.70E + 0.30Q`, SKILL.md's scorecard block and `scoring.md` §1, carried as `W_E` / `W_Q` in `scripts/constants.py`, whose rule-214 gate asserts they sum to 1 with no third term, so the two declared weights carry ONE degree of freedom between them. The same dissolved-factor arithmetic was corrected in v61 at `memo.md`'s two-observable rows (P6.20) and at this file's own Tier-1 observables line (P6.26), and it is still OPEN at rule 204's "which THREE factors did not run" (P7.1) — none of those rows listed this site; a stale factor count inside the calibration protocol is how a dissolved factor gets a weight fitted back onto it. **The count of knobs is checked, not assumed: removing two from “roughly fifty” leaves roughly forty-eight, which is still “roughly fifty”, so the conclusion — twenty observations against fifty knobs — stands unchanged and is deliberately left as written.** The **≥ 12 pre-registered entries** bar below is an evidence threshold for moving ONE weight; nothing in this corpus derives it from how many weights exist, so it is not adjusted either.)*

**Four failure modes specific to this design, each with its guard:**

| Failure mode | Why it bites here | Guard |
|---|---|---|
| **Verdict-selected sample** | Grading only the names that disappointed means every correction loosens the framework toward buying. A programme built from misses has a direction baked in before it starts | **Balance the sample by VERDICT, not by outcome.** Deliberately include names scored BUY that then did badly, and names scored SELL that then did badly. A tranche without both is not gradeable |
| **Date- or name-shopping** | Choosing T₀ after seeing the chart, or picking famous movers, samples the tails | **Pre-register the names and the as-of dates before running any of them**, and tag every pattern-log line `pre-registered` or `chosen after seeing the chart`. Only pre-registered entries count toward a threshold |
| **Regime concentration** | Twenty names in one macro regime, all loading on the same driver, is closer to n = 3 than n = 20 in effective sample | **Tag every entry with its regime and dominant driver; a threshold count requires entries from at least two regimes** |
| **Grading the wrong claim** | The score is a risk-adjusted opportunity measure for a capped long-only book, not a return forecast. Grading it purely on realised return fits it toward return-chasing and away from the downside protection it exists to provide | **Grade the four claims separately** (below). "Did it make money" is one of them and the noisiest |

**The four claims, graded separately.** (1) *Bracketing* — did the company-specific outcome land inside bear-to-bull? (2) *Calibration* — across entries, do outcomes land in each cell at roughly the stated frequency? (3) *Machinery* — did breakers, observables and the exit ladder fire on schedule and in the right direction? (4) *Verdict* — was the risk-adjusted call right, benchmarked against holding the index. A framework can fail (4) on a name while passing (1) and (3), and that is a materially different diagnosis from failing all four.

**The single-path problem, stated so it is not forgotten.** Each name yields one realised path; the distribution the scenarios modelled is never observed. A 30%-probability bull that happens does not validate 30% — it is consistent with almost any probability. **Probabilities are therefore only gradeable in aggregate, across many entries, by frequency — never on one name.**

### The hypothesis register — how an open question becomes a tested one (v20)

A miss produces two kinds of residue. Errors demonstrable at T₀ ship immediately. **Everything else — the suspicions about *why* a defensible valuation still sat far from the price — used to be written down as prose and forgotten.** Prose in a changelog is not a research programme. Open questions are therefore carried in a **standing register**, held in the run log beside the entries, and **every backtest scores every open hypothesis in it.**

Each entry in the register carries five fields:

| Field | What it holds |
|---|---|
| **Claim** | The proposed systematic bias, stated so it can be wrong |
| **Predicted direction** | Which way the score is biased if the claim is true — a hypothesis that predicts nothing is not one |
| **Single-entry observable** | The specific comparison that scores this hypothesis on ONE backtest. Must be computable from figures the run already produces |
| **Count** | `confirming / refuting / not applicable`, updated at every grading |
| **Threshold to act** | The evidence bar from the table below, and what would ship when it is met |

**Scoring is per-entry and mechanical, not narrative.** At grading, each open hypothesis is marked confirming, refuting, or not-applicable against its observable, and the mark is recorded whether or not it is convenient. **A hypothesis that reaches its refuting threshold is closed and struck from the register** — killing a hypothesis is as valuable as confirming one, and a register that only grows is a wish list.

**Hypotheses are tested in parallel; the owner never has to choose one.** Each entry scores all of them at once, because the observables are independent and are computed from figures the run already produces. The cost of carrying a hypothesis is a few lines at grading time, so the register is not rationed.

**Where a hypothesis can be answered analytically, answer it and close it — do not spend entries on it.** A claim that is wrong on its own logic, or already addressed by a shipped fix, is resolved in the register with its reasoning and never reaches a count.

### Evidence thresholds — what may change, on what

| Change | Evidence required |
|---|---|
| Arithmetic, scope or unit error; an internally asymmetric rule; a process step that tested a proxy instead of the input it named; a retrieval route | **One entry.** These are demonstrable at T₀ and ship immediately — they would be errors whichever way the outcome went |
| A method's specification (a modelling trap, a mis-specified terminal, a missing disclosure line) | **One entry**, provided the flaw is shown to be wrong on its own logic and not merely unflattering to the realised outcome |
| An anchor-table band edge, the scenario prior, an exit-multiple convention | **A counted pattern: ≥ 8 pre-registered entries with the same directional error in ≥ 6 of them, spanning ≥ 2 regimes**, stated with the count |
| **A factor weight** | **≥ 12 pre-registered entries**, the same directional error, and a demonstration that the mis-scoring is not already explained by a computed input. Weights are preferences, not findings — an outcome-fitted weight is no longer a statement of the owner's risk appetite |
| **Adding or removing a factor** | Owner decision, informed by a counted pattern — never inferred from outcomes alone |

**Before proposing any of the last three, decompose the score.** If the judgment factors read correctly and the failure sat in a computed input, the fix belongs in the input. A framework whose judgment factors are right does not need another judgment factor — and that diagnosis is available from the scorecard on every single entry.

### What a single backtest may and may not change (v18)

**n = 1 is a diagnostic, never a validation.** One outcome cannot confirm or refute a framework, and the temptation after a miss — add a factor, raise a weight, loosen the discount rate — is the purest form of fitting to a known answer. The skill's defence is a **two-key rule**:

> **A backtest outcome may motivate the search for an error. It may never, by itself, justify a change.** A change ships only where the flaw is **independently demonstrable at T₀** — an arithmetic or scope error, a rule that is internally asymmetric, a process step that tested a proxy instead of the thing it named — and is **stated in a form that would have been correct had the outcome gone the other way.**

**Explicitly out of bounds on the evidence of one backtest:** adding a factor, changing any factor weight, widening the discount-rate band because the rate "felt high," relaxing the price-blind or hindsight walls, or moving a locked value toward a realised price.

**Diagnose where the error actually lives before proposing anything.** Decompose the delivered score into its contributions and ask which ones were wrong. On the MSFT run the qualitative factors were right — durability 9.0, sentiment 8.0, recovery 7.4, **together contributing 2.44 of 4.21 UNDER THE v3 FIVE-FACTOR WEIGHT VECTOR THIS RUN WAS SCORED ON** (E 50%, five judgment factors at 10% each — the ledger record is `evidence.md` [the weight-version history](evidence.md#weights-history)) — and correctly identifying a high-quality business at the 2nd percentile of its own multiple range with insiders buying. The entire failure sat in **Factor 1, which is computed, not judged** — meaning the fix belonged in the valuation inputs and nowhere else. **A framework whose judgment factors read correctly does not need another judgment factor.** *(P11.29, corrected v69: the arithmetic was carried with NO weight version, and 2.44 reproduces under v3 and under no live vector: 0.10 × (9.0 + 8.0 + 7.4) = 2.44 exactly. Under **the live v6 vector, `0.70E + 0.30Q`**, sentiment and recovery carry no weight at all — M and S were dissolved in v33 — and the same three readings contribute 0.30 × 9.0 = 2.70 on an implied E of (4.21 − 2.44) ÷ 0.50 = 3.54, so the same run scores 0.70 × 3.54 + 0.30 × 9.0 = **5.178**, which CROSSES A BAND: out of `scoring.md`'s **4.0–5.0 Unattractive** and into **5.0–6.0 Roughly balanced / HOLD territory**. The passage is **stamped rather than restated**, because it is the evidence for the sentence it ends on and the diagnosis does not depend on the vector — the judgment factors read correctly on any weighting and the failure was in a computed input. What is **superseded** is reading these digits as live: a stale weight vector inside the CALIBRATION PROTOCOL is how a dissolved factor gets a weight fitted back onto it, which is the argument P8.70 makes one section above at this same file's knob count.)*

**Report the residual honestly when the corrections do not close the gap.** Stack every defensible correction and re-score; where the corrected score still does not reach the verdict the outcome implies, say so plainly rather than continuing to hunt for adjustments. On MSFT the scope-matched order-book test, the own-regression beta and the most generous defensible group weighting together moved 4.21 → 5.41 — still not a BUY. **Both figures are v3-vector scores, stamped with the paragraph above (P11.29, v69): they are the record of that run, not a calculation a live `0.70E + 0.30Q` run reproduces.** **The unexplained remainder is the honest finding, and it belongs in the calibration record as an open question for the next entries to resolve, not as a rule change.**
