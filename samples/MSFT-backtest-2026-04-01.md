# Microsoft Corporation (MSFT) — Stock Analysis Memo
### BACKTEST · as-of date T₀ = 1 April 2026 · latest reported period Q2 FY2026 (quarter ended 31 December 2025)

**Bottom line up front.** The dominant risk here is valuation and multiple, not solvency or demand: Microsoft is executing well and the capital it is deploying earns a positive but sharply lower return than the business it already owns. **Verdict: SELL / do not buy at $369.37** — the price sits above every scenario the analysis can defend.

**Investment Opportunity Score 4.2 / 10** · Risk Class **High** (binding test: plausible downside) · Buy price **$283.51** · Score expires **2026-04-29** (next earnings) · Primitives sourced **9/9** · Method spread **52.8%**

**Hindsight-wall status.** Every input, probability and scenario assumption in this memo is traceable to a document dated on or before 2026-04-01. Incidental post-T₀ exposure, disclosed in full: the FactSet statements page renders FY2026 full-year columns; the Transcripts pane opened the Q4 FY2026 call (29 July 2026) by default before the Q2 FY2026 call could be selected; a StreetAccount panel listed post-T₀ event prices (30 Apr '26, 03 Jun '26); and the price files were parsed at the receipt check *before* the lock line was written, so the T₀ close was seen pre-lock — a deviation from the staged-not-parsed rule. None of it entered any assumption. The anchoring audit below reports the test either way.

**Honest limitation.** The analyst's training knowledge post-dates T₀ and cannot be fully sterilised — the model may "know" what happened next. The mitigation is procedural, not cognitive: every input, probability move and scenario assumption above is document-traceable to a ≤ T₀ source retrieved in-session, and anything that could not be so traced did not enter the analysis.

---

## Section 1 — The investment thesis

### What is being bought

**The thesis the market is pricing** is that the AI build earns returns like the software franchise financing it — $625bn of contracted backlog, up 110% year over year, converting near the 43% operating margin cloud earns today, with capital intensity peaking in FY2026. At $369.37 the stock carries 19.7× our FY2027 earnings estimate, which is what that story is worth.

**The defensible thesis is narrower.** The order book is real and disclosed; the return on the capital deployed against it is not what the franchise earns. On management's own disclosures — $625bn of remaining performance obligation, **25% stated as recognisable within twelve months**, at the guided cloud margin and 19% tax — the build generates about **$54bn of incremental after-tax operating profit against $327bn of growth capital deployed FY2026–FY2029: a 16.7% marginal return.** That clears the 10.1% cost of capital, not the 28.7% the existing business earns, and nowhere near the ~46% terminal return the cash-flow methods must assume to reach today's price.

**The falsifiable chain:** (i) capital intensity peaks in FY2026 at 32% of revenue and falls below 20% by FY2030; (ii) operating margin holds at 45%+ while depreciation on a six-year fleet triples; (iii) the marginal return on AI capital converges up toward the franchise return, not the franchise return down toward it. Break one and the base falls below $243.

### What is already wrong, accepted knowingly at entry

- **(a) Owner earnings have gone nowhere for two years while revenue compounded 17%.** Owner earnings (cash from operations, less capital spending and stock compensation): $63.3bn FY2024, $59.6bn FY2025, $62.8bn trailing to December 2025 — flat while revenue rose from $245.1bn to $305.5bn, because property-and-equipment spending went from $44.5bn to $83.1bn. Cash generation is not broken; it is being consumed.
- **(b) Reported capital understates the commitment by a third.** Finance-lease right-of-use additions — capacity bought without a cash outflow — ran $3.1bn, $11.6bn, $20.5bn across FY2023–25 and **$15.5bn in the December half alone**. Total capital deployed is **$108.3bn trailing, 35.5% of revenue**; finance-lease liabilities $60.2bn against $40.3bn of bonds.
- **(c) Signed-but-not-commenced leases went from $92.7bn to $155.1bn in six months** — a 67% rise in a committed forward obligation against 16% revenue growth, disclosed in the lease note rather than in capex guidance, and forcing capacity online whether or not demand arrives on the same schedule.
- **(d) The backlog is concentrated, and management said so.** Amy Hood, 28 January 2026: the OpenAI contracts signed in Q2 represent "multiyear demand needs from them, which will result in some quarterly volatility in both bookings and RPO growth rates going forward."
- **(e) Cloud margin is guided down, and operating margin with it.** Microsoft Cloud gross margin guided to "roughly 65%, down year-over-year"; Q3 FY2026 operating margins guided "down slightly" on 15–17% revenue growth. Profitability is being traded for capacity on management's own numbers.
- **(f) Earnings quality slipped in the quarter the market noticed.** GAAP net income +60% against non-GAAP +23% — a $9.5bn non-cash OpenAI remeasurement in "Other, net."

### The strongest counter

A serious bull contests (a) and (b) on the same ground: **the capital is the asset.** Charging a whole growth programme to the current year while crediting none of the revenue it buys is not a measure of earning power. On maintenance intensity — the FY2021–FY2023 pre-AI average of 12.5% of revenue, which happens to equal trailing depreciation of $39.3bn — trailing owner earnings are **$107.4bn, not $62.8bn**: a 3.9% yield rather than 2.3%. Against (c), the uncommenced lease book is the clearest evidence demand exceeds supply — capacity roughly doubles in two years, dock-to-live times down ~50%. Against (e), the margin guide is mix, not pricing: Intelligent Cloud grew 29% with segment margin down only 0.3pp while company operating margin *rose* to 47.1%, and FY2026 operating margins were guided **up** slightly. Against (f), the OpenAI mark is excluded from every cash-flow input used here.

**Secondary risk, too soft for a breaker:** Microsoft licenses rather than owns its frontier-model input. Whoever holds pricing power at renewal of the OpenAI arrangement holds part of the moat — a bounded advantage, not an unbounded one.

### What breaks it

**Standing exit rule: any one breaker fired = full exit at the next open, regardless of price. There is no price stop-loss; a fall without a fundamental cause is a re-run, not a sale.**

| # | Type | Breaker | Threshold | Dated tripwire | Quantified consequence |
|---|---|---|---|---|---|
| 1 | Non-arrival | Capital intensity fails to peak | Q3 FY2026 total capital deployed (property-and-equipment additions **plus** finance-lease right-of-use additions) does not fall below Q2's $36.2bn | Q3 FY2026 release, ~29 Apr 2026 — management guided capex "to decrease on a sequential basis" | The base capital path (32%→28% of revenue in FY2027) is wrong at the first step; the base migrates toward the treadmill cell — **roughly −$30 on the locked base** |
| 2 | Escalation | Cloud margin erosion runs past the guide | Microsoft Cloud gross margin below 64% (guide "roughly 65%") **or** company operating margin below 45.5% | Q3 FY2026 release, ~29 Apr 2026 | Terminal operating margin moves from 45.0% toward the 42.0% bear anchor: **−$34 on the locked base**, and bear probability +5pp on the ledger |
| 3 | New rupture | Backlog concentration converts into credit or contract risk | Commercial RPO falls quarter over quarter, **or** any 8-K/10-Q disclosure of modification, deferral or impairment on the OpenAI arrangement | Q3 FY2026 10-Q, ~29 Apr 2026; 8-K stream continuously | The contracted-book test loses its numerator; the 16.7% marginal return is unsupported and Group B's weight rises from 60% toward 100% — **−$42 on the locked base** |


---

## Section 2 — Probability-weighted return & Investment Opportunity Score

**In brief.** **Three things made this number. First, the price sits above every scenario the analysis can defend: the probability-weighted intrinsic return is −34.6% and the six-month probability-weighted expected return is −6.3%, so Factor 1 — half the score — comes in at 1.6/10, and asymmetry is not meaningful because $369.37 is above the $293 bull value. Second, the business itself scores well: returns on capital have beaten the cost of capital by 25 to 71 percentage points in each of the last five years, the balance sheet is net cash against bonds, and the forward multiple sits at the 2nd percentile of its own five-year range — durability, recovery and sentiment carry 9.0, 7.4 and 8.0. Third, none of that is enough at 50% weight on expected return. A Monte Carlo of 6,000 paths on the owner-earnings discounted-cash-flow basis puts 93% of simulations below today's price (P10 $252, median $305, P90 $362); the median exceeds the locked base only because the simulation cannot represent the 60% weight on the accounting-return methods — a scope difference, not company information. The number most likely wrong is the base exit multiple of 17.4×: it is the framework's mandated one-third convergence, not evidence, and at full convergence the score falls to 3.4.**

### Probability ledger — from the mandated 25 / 50 / 25 prior

| Move | Size | Evidence | Source & date |
|---|---:|---|---|
| Base → Bull | +5pp | Commercial remaining performance obligation +110% to $625bn — a signed multi-year order book, not a forecast | Q2 FY26 release & 10-Q, 2026-01-28 |
| Base → Bull | +5pp | Microsoft 365 Copilot paid seats 15m, +160% YoY, with seat growth accelerating quarter over quarter | Q2 FY26 earnings call, 2026-01-28 |
| Base → Bear | +5pp | Microsoft Cloud gross margin guided to ~65%, **down** year-over-year, with the six-year depreciation drag stated as building "more gradually" | Q2 FY26 earnings call, 2026-01-28 |
| Base → Bear | +5pp | Leases signed but not yet commenced $155.1bn, against $92.7bn six months earlier | Q2 FY26 10-Q, 2026-01-28; FY25 10-K, 2025-07-30 |

**Result: bear 30% / base 40% / bull 30%. Total movement from the prior: 20pp.** *Symmetry sweep:* the same 28 January documents were read both ways. The classic omission — a leading indicator moving against the reported result — is present and ledgered: cloud gross margin guided down in the call that printed a 47.1% operating margin. The other way, commercial bookings were called "healthy growth in the core business on a growing expiry base" — directionally supportive but carrying no number in any ≤T₀ document, so dismissed with its reason rather than ledgered.

### Scenario table

| Scenario | Prob. | Locked intrinsic value | Intrinsic return vs $369.37 | Forward metric at horizon (FY27 EPS) | Exit multiple (source) | Expected price at horizon | Distributions | Horizon total return | Probability rationale |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| Bear | 30% | $188.23 | −49.0% | $17.57 **E** | **13.62×** — floor governs: 0.75 × the own 5-yr trough forward multiple of 18.2×, which sits above the ceiling of min(current 19.66×, warranted 12.92×) | $239.24 | $1.88 | −34.7% | Demand digestion (p 0.50, unevidenced for cloud — Azure was guided +37–38%) and/or the capex treadmill (p 0.60, partially evidenced by the cloud-margin guide and the uncommenced lease book) |
| Base | 40% | $242.73 | −34.3% | $18.79 **E** | **17.41×** — current 19.66× + ⅓ × (warranted 12.92× − 19.66×) | $327.16 | $1.88 | −10.9% | Capex intensity peaks in FY2026 and fades; margin holds at 45%; marginal AI return stays near the disclosed 16.7% |
| Bull | 30% | $293.00 | −20.7% | $19.66 **E** | **24.00×** — chosen well below the ceiling of 29.0× (the higher of the 5-yr 75th percentile and the warranted multiple); a partial re-rating toward, not to, the 5-yr 25th percentile | $471.79 | $1.88 | +28.2% | RPO conversion accelerates (p 0.60, evidenced) and/or silicon efficiency compresses capital intensity faster (p 0.50, partially evidenced: Maia 200, +30% TCO, +50% throughput) |
| **PW** | **100%** | **$241.46** | **−34.6%** | | **Warranted multiple 12.92×** | | | **−6.3%** | |

*Composite construction, in one sentence: each of bear and bull is a probability-weighted blend across every combination of its two independent drivers — for the bear, demand digestion and the capex treadmill; for the bull, faster backlog conversion and faster efficiency gains — rather than a single stacked corner priced at the full scenario probability.*

**Two earnings releases fall inside the scored horizon** (Q3 FY2026 ~29 April, Q4 FY2026 late July). The bear-to-bull horizon spread is deliberately wide because of it: the print, not the multiple, decides the six months.

**Where Factor 1's two legs disagree:** the six-month leg (−6.3%) is far less negative than the intrinsic leg (−34.6%) — a trade here might not lose much over six months while the investment is unsound at this price. The gap is entirely the exit-multiple bridge, which lets the base give back only a third of the valuation gap inside the window.

### Scorecard

| Decision factor | Weight | Score | Weighted contribution |
|---|---:|---:|---:|
| PW expected return / valuation asymmetry | 50% | 1.6 | 0.82 |
| Recovery & capital-trap risk | 10% | 7.4 | 0.74 |
| Realization probability + catalysts | 10% | 4.0 | 0.40 |
| Current operating momentum | 10% | 5.5 | 0.55 |
| Business durability & terminal-risk protection | 10% | 9.0 | 0.90 |
| Sentiment, expectations & retracement | 10% | 8.0 | 0.80 |
| Governance & insiders | — | *unscored* | — (information section) |
| **Overall** | **100%** | **4.2 / 10** | **4.21** |

**Score 4.2** · Primitives sourced **9/9** · Method spread **52.8%** (between the two group averages) · Risk Class **High** · Scored horizon **6 months**, qualitative overlay 12 months (a durable business at the maximum hold) · PW intrinsic return **−34.6%** · PW 6-month expected return **−6.3%** · Plausible bear downside **−49.0%** · 6-month recovery probability from trough **60%** · **Score expires 2026-04-29** (next earnings, dated from Microsoft's own filing cadence: Q3 reported 30 Apr 2025, 25 Apr 2024, 25 Apr 2023).

**Reads that failed, and the fallback used.** *Estimate History not retrieved* — Factor 4's revision read is `n/m` and carries no vote; the band was set by the three fundamental reads alone. *FactSet Ratios page not opened* — the five-year ROIC series was computed from the statements bundle instead. *The transcript pane does not yield to text extraction* — guidance was read by zoom in the document viewer. The score sits within 0.3 of the 4.0 band boundary, so the "unattractive" label does less work than the number suggests. Note also that SKILL.md's formula sets momentum at 10% while its factor table reads 12%; the formula governs, and at 12% the score would be 4.24.

### Three 2-point observables

- **Factor 1** — the base exit multiple. At the warranted 12.92× instead of the mandated 17.41×, the PW six-month return falls from −6.3% to −15.5% and the score to 3.4.
- **Factor 4** — Microsoft Cloud gross margin percentage in Q3 FY2026 (guided ~65%). A print at 66% or better falsifies the mix-shift decomposition that pulled the momentum band down a step.
- **Factor 6** — Azure growth inside the guided 37–38% constant currency. A print below 35% turns a washed-out multiple into a justified one.

---

## Section 3 — How the stock got here

| | At all-time high (2025-10-28) | Latest (2026-04-01) | Change |
|---|---:|---:|---:|
| Share price | $542.07 | $369.37 | −31.9% |
| Diluted shares | 7,463m | 7,460m | −0.04% |
| Market cap (computed: price × diluted shares) | $4,045bn | $2,756bn | −31.9% |
| Revenue (TTM) | $293.8bn | $305.5bn | +4.0% |
| EPS (TTM, GAAP diluted) | $14.06 | $15.99 | +13.7% |
| Trailing P/E as of that date | 38.6× | 23.1× | −40.1% |
| Sector: Invesco QQQ Trust (Nasdaq-100) | $632.92 | $584.31 | −7.7% |
| Broad: SPDR S&P 500 | $687.06 | $655.24 | −4.6% |

**The ascent was earnings and multiple together.** From $58.17 in August 2016 the stock compounded into a $4.0 trillion company; the last leg — roughly $354 in April 2025 to $542.07 in October — was the Azure-plus-AI re-rating, taking the trailing multiple to 38.6×.

**The top is datable.** The all-time closing high was made on **28 October 2025, the day before the Q1 FY2026 report**. The stock has not made a new high since; the descent began on the print itself, which is the signature of a market that heard the capital-spending number rather than the revenue number.

**The descent is a company story, not a sector story, and the arithmetic says so.** MSFT −31.9% against the Nasdaq-100 −7.7% and the S&P 500 −4.6% over the identical window: **−24.2 percentage points of company-specific underperformance** against its own sector index. The drawdown reached −34% at its 27 March 2026 trough and is still open at T₀ — so it is the current drawdown, not history, and it is excluded from the recovery base rate.

**Decomposed, the move is entirely multiple.** Trailing earnings per share *rose* 13.7% across the drawdown while the price fell 31.9%; the trailing multiple went 38.6× → 23.1×, a 40% de-rating. On the consistent forward metric used throughout this memo the current multiple is 19.7× FY2027 earnings — the **2nd percentile of its own five-year range**. No forecast broke: the business delivered and the multiple did not cooperate, which is precisely the failure mode this profile guards against.

**What that implies about what the market believes.** Between October and March the market stopped valuing Microsoft as a software franchise that owns datacentres and began valuing it as an infrastructure business that owns software — roughly the view this memo's accounting-return methods take. The question is only whether it has gone too far. At $369.37 it has not gone far enough. *Attribution caveat: peer fundamentals were not retrieved this run, so the company-versus-sector split rests on the index comparison above rather than a named peer basket.*

---

## Section 4 — Capital allocation & corporate items

- **Three-year cash: $342.3bn of operating cash flow (FY2023–FY2025) went 40% to property and equipment ($137.1bn), 19% to dividends ($65.7bn) and 17% to buybacks ($57.9bn)** — plus $35.3bn of finance-leased capacity that never touched the cash-flow statement. The mix has moved decisively toward capital and away from shareholders.
- **Per-share growth is not the buyback.** Diluted shares went 7,472m (FY2023) → 7,460m (Q2 FY2026): **−0.2% across two and a half years and $57.9bn of repurchases**, because the buyback is very nearly a mop for stock compensation. Net buyback yield ≈ 0.1%; the dividend does the returning, at $3.39 per share trailing (0.92%), raised ~9.6% with the September 2025 declaration.
- **Balance sheet resolved, not stretched:** $3.0bn of debt repaid in the December quarter; total bonds $40.3bn against $89.5bn of cash and short-term investments; the entire ≤24-month maturity wall is $9.25bn in FY2027. Finance-lease liabilities of $60.2bn now exceed the bond stack.
- **Two 8-Ks carrying Item 5.02 (departure or appointment of officers) were filed on 30 September and 8 December 2025**, the latter alongside Item 5.07 annual-meeting voting results. Their content was not read this run and nothing in this memo rests on it.
- **No activist campaign, and none is structurally plausible.** The full EDGAR ownership stream to T₀ contains nine Schedule 13G and 13G/A filings and **no 13D has ever been filed** — a single-class $2.8 trillion company with an index-dominated register is not a campaign target, so the absence of one is a structural fact, not evidence of shareholder satisfaction.

---

## Section 5 — Four-quarter trend

**In brief.** **Revenue is accelerating and cash is not. Growth ran +13.3%, +18.1%, +18.4%, +16.7%, accelerating in three of four quarters, with operating margin up year-on-year in all four — but owner earnings fell to $2.7bn in the December quarter on $29.9bn of capital spending in three months. The quality gate is stated explicitly: owner-earnings growth trailed revenue growth by 38 percentage points there, with an identified cause (capital-spend timing), so the gate is not triggered. The divergence that matters is mix — revenue accelerating into a lower-gross-margin line against a cloud gross margin guided down to ~65%. The number most likely wrong is that December owner-earnings figure, and most likely on the low side: one quarter's capital timing is not a run rate.**

| Metric | Q3 FY25 (Mar-25) | Q4 FY25 (Jun-25) | Q1 FY26 (Sep-25) | Q2 FY26 (Dec-25) |
|---|---:|---:|---:|---:|
| Revenue ($m) **A** | 70,066 | 76,441 | 77,673 | 81,273 |
| YoY revenue growth (reported / cc) | +13.3% | +18.1% | +18.4% | +16.7% / +15% |
| Net income ($m) **A** | 25,824 | 27,233 | 27,747 | 38,458 |
| Owner earnings ($m) — CFO less capex, SBC and finance-lease principal | 17,319 | 22,495 | 22,680 | 2,663 |
| YoY owner-earnings growth | −5.2% | +9.1% | +38.1% | −21.6% |
| Gross margin | 68.7% | 68.6% | 69.0% | 68.0% |
| Operating margin | 45.7% | 44.9% | 48.9% | 47.1% |
| Leading indicator: commercial RPO | n/m (not disclosed) | n/m (not disclosed) | n/m (not disclosed) | $625bn **A** |
| YoY change in leading indicator | — | — | — | **+110%** (implies ~$298bn a year earlier, derived) |

**Root cause of the divergence.** Revenue growth is being bought. Cost of revenue rose 22–23% against 15–17% revenue growth on the Q3 guide, and inside Intelligent Cloud cost of revenue grew 44% year-on-year in the December quarter against 29% revenue growth. The gross-margin line has held within a point because the software mix is still carrying it; on management's own guide it does not hold from here.

**The leading-indicator gate is not triggered — but the guide says it will be tested.** Commercial RPO is accelerating, not deteriorating, so no cap applies. The rule requires saying plainly where guidance implies the gate next quarter: management has guided cloud gross margin down and operating margin down slightly, so the margin read is expected to weaken in the very print that resolves this score.

---

## Section 6 — Valuation

**In brief.** **Microsoft is a mature software franchise that has, in eighteen months, taken on the capital intensity of a utility: 35.5% of revenue now goes into property, equipment and finance-leased capacity. Four central methods ran in two independent groups. The cash-flow group (owner-earnings discounted cash flow at the 10.40% cost of equity; free cash flow to the firm at the 10.13% weighted average cost of capital) values the cash the build eventually throws off and averages $306 a share. The accounting-return group (residual income; economic value added on invested capital) charges that capital base at the cost of capital every year and averages $200. That 52.8% disagreement reduces to one question: what does the AI capital earn? A test method neither group uses — the disclosed $625bn order book, 25% of it recognisable within twelve months, against $327bn of growth capital — puts the marginal return at 16.7%, near the accounting group's assumption and nowhere near the cash-flow group's implied 46%. Hence the 40/60 weighting, moving the base from $253 to $243. Zero-growth earning power is $162, so 33% of the base is growth not yet earned. The number most likely wrong is the base capital path: it is my estimate, not guidance, and if intensity does not fade the base is $30 lower.**

**Economic profile.** Mature profitable, three segments, single share class, US filer, investment grade, net cash against bonds, guides one quarter ahead by segment. Capital intensity is the defining recent change, and the reason the accounting-return group carries weight it would not carry for a pre-2024 Microsoft.

**Pre-registered assumptions** (written before any number was run): cost of equity 10.40%; WACC 10.13%; terminal growth 3.0% (capped at the 4.33% risk-free rate); terminal operating margin bear 42.0% / base 45.0% / bull 48.0%; terminal return on invested capital 18% base, 11–15% bear, 19–22% bull; the warranted multiple to be derived post-lock from the locked base. Nothing drifted.

> **Terminal margin 45.0% operating**, bridged to an owner-earnings margin of roughly 25% after depreciation, cash tax at 19% and maintenance capital — against **46.7% trailing** and management's longest-dated public target, the FY2026 guide of "operating margins up slightly," which computes to **~46.6%**. The base therefore assumes **none** of the guided expansion is held into perpetuity, and gives back 1.7 points from trailing. Bear **42.0%** — the floor is the 41.6% Microsoft actually printed in FY2021. Bull **48.0%**, which requires the named structural argument: Maia 200 silicon, a disclosed 30% total-cost-of-ownership improvement and a 50% throughput gain on Copilot workloads.

| Component | Value | Basis |
|---|---:|---|
| Risk-free rate | 4.33% | 10-year constant-maturity Treasury, treasury.gov daily series, 2026-04-01 |
| × Beta | 1.30 | **Fundamental bottom-up** — index weight far above 2%, so both regression legs drop out. Damodaran *Software (System & Application)*, vintage "as of January 2026", n = 309, cash-corrected unlevered 1.25, relevered at the published industry debt/equity of 5.58% |
| × Equity risk premium | 4.67% | Damodaran implied ERP, trailing-12-month with sustainable payout, **computed 2026-04-01**; his paired T-bond rate 4.32% |
| = Systematic risk premium | 6.07% | β × ERP |
| + Country risk premium | 0.0% | US 51.3% of revenue; the remainder is developed-market enterprise spend, and no emerging-market split is disclosed |
| + Size premium | 0.0% | Mega-cap |
| + Illiquidity premium | 0.0% | Among the most liquid equities in the world |
| **= Cost of equity** | **10.40%** | Owner-earnings DCF and residual income discount at this |
| After-tax cost of debt / weight | 2.8% / 3.6% | Bonds plus finance leases; trailing interest expense $2.8bn |
| **= WACC** | **10.13%** | FCFF and EVA discount at this |

### The four central methods, in two independent groups

| Method | Group | Bear | Base | Bull | Rate | Dominant input, flexed 10% |
|---|---|---:|---:|---:|---|---|
| Multi-stage owner-earnings DCF | A | 238.17 | 310.88 | 379.19 | Ke 10.40% | Terminal capital intensity: raising terminal capex from 14% to 15.4% of revenue lowers value ~7% |
| FCFF DCF, bridged to equity | A | 225.08 | 301.47 | 372.67 | WACC 10.13% | Same — terminal capital intensity |
| Residual income (persistence ω 0.88) | B | 164.43 | 204.17 | 243.10 | Ke 10.40% | Persistence: ω 0.88 → 0.92 raises value ~5% |
| EVA / excess return on invested capital | B | 154.19 | 196.69 | 232.32 | WACC 10.13% | Terminal ROIC: 16% → 17.6% raises value ~7% |
| **Group A average** — value driver: projected cash flows; terminal: perpetuity growth | | **231.62** | **306.17** | **375.93** | | |
| **Group B average** — value driver: accounting returns on book and invested capital; terminal: return fade / RI persistence | | **159.31** | **200.43** | **237.71** | | |
| **EPV — growth-free floor, gate-exempt** | — | | **161.90** | | Ke 10.40% | Normalised operating income |

*Arsenal admissibility: cohort valuation inadmissible (no disclosed retention curves); dividend discount inadmissible (payout is discretionary and buybacks dominate); net asset value, replacement cost and liquidation inapplicable (value is not in markable assets); the warranted-multiple method is the terminal-value formula rearranged and therefore not independent of the DCF, so it is used only as the horizon bridge, never as a locked method.*

**The groups are independent on three of four axes** — value driver, terminal mechanism, and dominant sensitivity (terminal capital intensity versus terminal return on capital). They share only the rate family.

**The growth-free floor.** Earnings power value takes trailing operating income of $142.6bn, adds back $5.0bn of growth research and development (15% of trailing R&D, **estimated** — no maintenance/growth split is disclosed) and $6.2bn of customer-acquisition sales and marketing (25%, **estimated**), taxes the $153.8bn at 19%, capitalises at the cost of equity and bridges net of bonds and finance leases: **$161.90 per share**. The two estimated lines total $11.2bn; strip them entirely and the floor is $155. **1 − ($161.90 ÷ $242.73) = 33.3% of the base value is not explained by zero-growth earning power** — the most honest one-line statement of what owning Microsoft here is.

### Reconciliation, the spread gate, and the test method

The spread between group averages is **52.8%**, above the 35% threshold, so a test method outside both groups was required. **The two groups disagree on exactly one thing: the return the AI capital earns.** Group A's terminal implies a 46.3% return on terminal invested capital of $572bn; Group B charges that capital at 10.13% every year and fades the terminal return to 13–18%.

The test method uses an evidence base neither group touches — **the disclosed order book**. Commercial remaining performance obligation of $625bn at 31 December 2025, of which the 10-Q states **25% is recognisable within twelve months**, gives $156bn of contracted revenue. At the guided Microsoft Cloud operating margin (≈65% gross less the disclosed 21.4% operating-expense ratio = 43%) and the guided 19% tax rate, that is **$54bn of incremental after-tax operating profit**. The growth capital behind it — total capital deployed FY2026–FY2029 including finance-lease additions, less maintenance at the pre-AI 12.5%-of-revenue intensity — is **$327bn**. **Marginal return on the AI build: 16.7%.**

Positive against a 10.13% cost of capital; roughly half what the existing business earns; a third of what Group A's terminal assumes. **The test moved the weighting from 50/50 to 40/60 in favour of Group B, changing the base from $253.30 to $242.73.**

> ## VALUATION LOCKED — bear **$188.23** · base **$242.73** · bull **$293.00**
>
> *The intrinsic valuation was completed and locked before current market valuation information was used.*

### Post-lock

**Computed market line.** Market capitalisation = $369.37 × 7,460m diluted = **$2,756bn**; enterprise value = $2,756bn + $40.3bn bonds + $60.2bn finance leases − $89.5bn cash and short-term investments = **$2,767bn**. On FY2027 diluted earnings per share of $18.79 (**E**) the current forward multiple is **19.66×** against a **warranted multiple of 12.92×**, and 19.66× sits at the **2nd percentile of its own five-year range** (trough 18.2×, median 26.2×, peak 35.4×). Both are true at once: the multiple is at a five-year low *and* above what the cash flows warrant, because the range itself spans the AI-capex boom. The percentile measures the reset, not absolute cheapness.

**Reverse DCF — the disputed variable.** At $369.37 the market is paying almost exactly for the **accelerated-conversion cell of the cash-flow group alone**: that path is worth $374.85 and implies FY2036 revenue near $899bn, roughly 2.9× today's, with **zero weight on the accounting-return methods**. Solving the locked blend for the rate that produces today's price gives a **market-implied cost of equity of 7.41%, an implied beta of 0.66**. The disputed variable is therefore neither growth nor margin: it is **whether the AI capital should be charged a cost of capital at all**. Group B says yes, every year; the market says the question can wait.

**Expected-return decomposition.** Owner-earnings yield 3.90% on the maintenance basis (2.28% on total capital) + expected growth ~8% − multiple change from 19.66× to the base exit 17.41× (−11.4%) + net buyback yield ~0.1%. Over six months that sums to **−5.4%**, against the −6.3% probability-weighted expected return — the two agree, so nothing in the DCF is claiming a return the components cannot produce.

**Beta and discount-rate disclosure.** Across the mandated ±0.15 band the base runs **$263.10 (β 1.15) → $242.73 (β 1.30) → $224.64 (β 1.45)** and the score **4.28 → 4.21 → 4.18** — a 0.10 range, far inside the ~0.4 threshold, so **the verdict does not depend on which end of the beta band is right.** For disclosure only, Microsoft's own regression betas through T₀ are **1.09 (5-year monthly vs the S&P 500, R² 0.50)** and 1.08 (3-year); the mega-cap override drops them because index weight far exceeds 2%. The gap between the fundamental 1.30 and the market-implied 0.66 is 0.64, well beyond the 0.3 threshold; that residual is handed to the reader, and the locked value does not move because of it. **At the market's own 7.41% the base is $369 and the score is 5.63 — still a HOLD, not a BUY.**

**Anchoring audit — reported either way.** The locked base sits **34.3% below** the market price, far outside the ±10% band that triggers a restatement. The audit is clean in the only direction it tests: nothing drifted toward a price already known.

### Scenario assumptions — audit table

| Input | Bear | Base | Bull |
|---|---|---|---|
| Year-1 (FY2026) revenue | $328.1bn **E** | $328.1bn **E** | $328.1bn **E** |
| Year-1 owner earnings (guidance bridge) | **$52bn** — H1 actual (rev $158.9bn, operating income $76.2bn) **A** + Q3 guide (rev $80.65–81.75bn, COGS $26.65–26.85bn, opex $17.8–17.9bn → operating income ~$36.6bn) **G** + Q4 **E**; less maintenance capital, stock compensation and finance-lease principal. **Tie-out:** the build implies an FY2026 operating margin of 46.6% against FY2025's 45.62%, matching management's "up slightly" guide; a second route from cash flow gives $51.8bn | same | same |
| Revenue growth path, FY2027 → FY2036 | +8% → +3.0% (digestion leg); base path on the treadmill leg — **CAGR 4.3%** | +14% → +4.0% — **CAGR 8.0%** | +19% → +5.0% — **CAGR 10.6%** |
| Operating margin path → terminal | 44.5% → **41.6–42.0%** (floor = FY2021 actual) | 45.5% → **45.0%** | 46.5% → **48.0%** (named structural argument) |
| Terminal growth g | 3.0% (≤ rf 4.33%) | 3.0% | 3.0% |
| Terminal ROIC / reinvestment = g ÷ ROIC | 11–15% / 20–27% | 18% / 16.7% | 19–22% / 13.6–15.8% |
| Capital path (property & equipment, % of revenue) | 24% → 14% (digestion) or 30% → 18% (treadmill) | 32% → 14% | 27% → 12% |
| Finance-lease additions | 30% of cash capex, fading to 25% | same | same |
| Tax convention | Normalised cash tax **19%**, from management's guided adjusted Q3 rate | same | same |
| Discount rate | Ke 10.40% / WACC 10.13% | same | same |
| Accounting group — starting return, fade, persistence | Book equity $390.9bn **A**; RI persistence ω 0.88; terminal ROIC fade to 12–13% | ω 0.88; fade to 16% | ω 0.88; fade to 17–18% |
| Forward metric at horizon | FY2027 EPS $17.57 **E** | FY2027 EPS $18.79 **E** | FY2027 EPS $19.66 **E** |
| Exit multiple | 13.62× (floor governs) | 17.41× (⅓ convergence) | 24.00× (below the 29.0× ceiling) |

---

## Section 7 — Insiders & governance

**In brief.** **Two insiders bought on the open market during the drawdown — breadth of two, stronger evidence than one buyer twice the size — while every other disposal resolves to vesting withholding, a scheduled award or a gift. Single-class governance, no 13D ever filed, no insider exit. Verdict: mildly encouraging, unscored.**

| Date | Insider | Role | Type | Shares | Price | Value | Post-holding | Plan |
|---|---|---|---|---:|---:|---:|---:|---|
| 2026-02-18 | John W. Stanton | Director | **Open-market purchase** | 5,000 | $397.35 | $1.99m | 83,905 | No 10b5-1 |
| 2025-04-23 (filed 2025-12-12) | Bradford L. Smith | Vice Chair & President | **Open-market purchase** | 3,842 | $377.47 | $1.45m | 455,439 | No 10b5-1 |
| Oct 2025 – Mar 2026 | Brad Smith | Vice Chair & President | Discretionary sales | 4 transactions | — | — | 455,439 retained | — |
| Oct 2025 – Mar 2026 | Amy Coleman, Amy Hood, Alice Jolla, Kathleen Hogan, Judson Althoff, Takeshi Numoto | Officers | Tax withholding on vesting (**mechanical**) | 15 transactions | — | — | — | Automatic |
| Oct 2025 – Mar 2026 | Satya Nadella, Kathleen Hogan, Judson Althoff | CEO / officers | Gift or trust transfer (**no economic disposal**) | 3 transactions | — | — | — | — |

**Reading it.** Thirty-eight Section 16 transactions in the six months to T₀; the large majority are share withholding on restricted-stock vesting or annual director awards, which carry no signal. The two purchases are the signal the evidence supports, and both were made into the decline. Nothing here constitutes an exit: Brad Smith sold four times and still holds 455,439 shares directly, and Satya Nadella's only reportable disposal was a gift.

**Governance.** Single class, one vote per share, no dual-class or founder control, no takeover-defence structure of note. The ownership stream to T₀ carries nine Schedule 13G and 13G/A filings and **no 13D ever** — with an index-dominated register at $2.8 trillion, an activist campaign is structurally implausible, so its absence is not evidence of shareholder satisfaction. Capital allocation is the one place a reader should press: 40% of three years' operating cash flow went into capital and the buyback did not reduce the share count. **Verdict: neutral-to-encouraging.**

---

## Section 8 — Adversarial pass & bottom line

**The case that the score is 1.0 too high (4.2 → 3.2).** The probability most flattered by the narrative is the bull at 30%: the bull composite of $293 still sits 21% *below* the market price, so it is not a bull at all — it is a less-bad base, and weighting it at 30% makes the intrinsic leg look survivable when the modelling says nothing survives. The assumption most sensitive to being wrong is the base capital path, which has property-and-equipment spending falling from 32.1% of revenue in FY2026 to 28% in FY2027 and 14% by FY2036; management has guided exactly one quarter of sequential decline against $155.1bn of leases signed and not yet commenced, a book that grew 67% in six months. And three of the load-bearing inputs — the $625bn order book, the 43% cloud operating margin and the "capex decreases sequentially" line — come from the company, with management itself warning that the backlog is concentrated in multi-year OpenAI contracts. Hold capital intensity at 28% of revenue through FY2031 and the base is $273 on the cash-flow methods and ~$197 on the accounting-return methods.

**The case that the score is 1.0 too low (4.2 → 5.2).** Microsoft's own regression beta is 1.09, not the 1.30 imposed by the mega-cap override, and the 60% weight on the accounting-return group rests on a test that charges four years of growth capital against a *single* year of contracted operating profit, when the assets have six- to twenty-year lives and the order book itself grew 110%. Average three years of contracted profit instead of one and the marginal return is far above 16.7%. The score also under-credits a genuinely washed-out setup: the forward multiple is at the 2nd percentile of five years, two insiders bought into the decline, and returns on capital have beaten the cost of capital by 25–71 points every year for five years.

**Resolution — both rebutted, and what is left standing.** The low case fails on arithmetic: rebuilt at the own-regression beta of 1.09 *and* a 50/50 group weighting — granting the bull both of its points at once — the base rises to $285.86 and the score to **4.31**, a move of 0.1, not 1.0. The high case has more force but does not reach a full point either: its strongest version costs 0.8. **What is left standing is the single largest number in this memo's favour: the base exit multiple of 17.41×, which is the framework's mandated one-third convergence toward the warranted multiple rather than an evidenced judgment.** At full convergence the six-month expected return is −15.5% and the score is 3.4. A reader who thinks six months is long enough to close a valuation gap this visible should read the score as 3.4, not 4.2. The score stands at **4.2**.

### Honest bottom line

- **SELL / do not buy at $369.37. Risk Class High** — the binding test is plausible downside of −49.0% to the locked bear value, not solvency (survivability class A on every test: net cash against bonds, 51× interest coverage, a $9.25bn maturity wall against $89.5bn of cash) and not volatility (3-year annualised σ 23.5%).
- **The load-bearing thesis link** is the return on the AI capital. On the company's own disclosed order book that return is 16.7% — real, but roughly half what the existing business earns and a third of what the price requires. Everything else about Microsoft is excellent and none of it is the question.
- **It becomes a BUY at $283.51**, the price at which the score reads 6.0 — a 23% decline from here, and 17% *above* the locked base intrinsic value of $242.73 (an artefact of the bear exit-multiple floor, stated rather than smoothed). At that price the probability-weighted six-month return is +22.1%.
- **What would have to be true at $283.51** for the buy to hold: Q3 FY2026 total capital deployed below $36.2bn, Microsoft Cloud gross margin at or above 64%, and commercial RPO still growing. If instead capital intensity holds and cloud margin breaks 64%, the buy price falls with the locked values and the entry is re-set, never averaged into.
- **Downside exit rule stands regardless of price:** any one of the three breakers fires and the position exits in full at the next open. There is no price stop-loss.

**Options escalation.** The October 2026 chain would sharpen this — at-the-money implied volatility plus the 25-delta put and call, and separately the first expiry after 29 April 2026 for the earnings straddle. It would test whether the $239–$472 horizon range is wide enough to be scenarios at all rather than an ordinary six-month move in a 23.5%-volatility stock, and it would replace this memo's judgment-set widening around the Q3 print with a number. It would move Factor 6, whose expectation-bar percentile currently rests on a five-year multiple history that spans the AI-capex boom and is therefore unrepresentative. Not required for the score as it stands.

---

## Section 9 — Sources

Primary, all dated on or before T₀ = 2026-04-01:

- [Microsoft 10-Q, quarter ended 31 December 2025, filed 2026-01-28](https://www.sec.gov/Archives/edgar/data/789019/000119312526027207/0001193125-26-027207-index.htm) — income statement, balance sheet, cash flows, leases (R71/R73/R74), debt (R64), segments (R82), RPO (R70), other income (R12)
- [Microsoft 8-K and Exhibit 99.1 earnings release, filed 2026-01-28](https://www.sec.gov/Archives/edgar/data/789019/000119312526027198/0001193125-26-027198-index.htm) — Q2 FY2026 results, Microsoft Cloud $51.5bn, commercial RPO $625bn (+110%)
- [Microsoft 10-K, fiscal year ended 30 June 2025, filed 2025-07-30](https://www.sec.gov/Archives/edgar/data/789019/000095017025100235/0000950170-25-100235-index.htm) — five-year statements, lease note (R87/R89), $92.7bn of leases not yet commenced
- [Form 4 — John W. Stanton, filed 2026-02-18](https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000789019&type=4&dateb=&owner=include&count=40) — open-market purchase, 5,000 shares at $397.35
- [US Treasury daily yield curve, April 2026](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value_month=202604) — 10-year constant maturity 4.33% on 2026-04-01
- [Damodaran, Betas by Sector (US), vintage "as of January 2026"](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/Betas.html) — Software (System & Application), n = 309
- [Damodaran, implied ERP by month](https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPbymonth.xlsx) — 4.67% computed 2026-04-01, paired T-bond 4.32%
- **FactSet workstation** (no public URL): *Microsoft Corp. (MSFT-US), Q2 2026 Earnings Call, 28-January-2026* — the Q3 FY2026 guide and the FY2026 margin commentary; Guidance History (three-year average revenue beat +2.7%); Price History daily 10-year for MSFT-US and QQQ-US, truncated at T₀; Financials as-reported bundle (all fiscal years + 25 quarters)

---

## Section 10 — Carry-forward block

| Field | Value |
|---|---|
| Analysis date / latest reported quarter | 2026-04-01 (backtest T₀) / Q2 FY2026, ended 2025-12-31, filed 2026-01-28 |
| Prior score / its date / delta | none — first analysis of this company |
| **Score expires** | **2026-04-29** (next earnings, dated from Microsoft's own filing cadence; earlier than T₀ + 45 days) |
| Locked intrinsic value — bear / base / bull | **$188.23 / $242.73 / $293.00** |
| Growth-free floor / share of base value it does not explain | $161.90 / **33.3%** |
| Probabilities — bear / base / bull | 30% / 40% / 30% (from the 25/50/25 prior; 20pp total movement) |
| PW intrinsic return / PW 6-month expected return | **−34.6% / −6.3%** |
| Warranted multiple / current forward multiple / base exit multiple | 12.92× / 19.66× / 17.41× — all on FY2027 diluted EPS of $18.79 (E) |
| Factor scores E / D / R / M / Q / S | 1.6 / 7.4 / 4.0 / 5.5 / 9.0 / 8.0 (governance & insiders: unscored) |
| **Investment Opportunity Score** | **4.2 / 10** |
| Primitives sourced / method spread | 9 of 9 / 52.8% |
| Discount rate / beta / score at each end of the beta range | Ke 10.40%, WACC 10.13% / β 1.30 fundamental bottom-up (Damodaran Software S&A, January 2026 vintage) / **4.28 at β 1.15, 4.18 at β 1.45** |
| Risk Class / verdict / buy price | **High** (binding: plausible downside −49.0%) / **SELL — do not buy** / **$283.51** |
| Exit plan (BUY only) | n/a — not a buy |
| Disputed variable | **The return on the AI capital**: 46% implied by the cash-flow group's terminal, 13–18% assumed by the accounting-return group, **16.7% computed from the disclosed order book** |

**Thesis chain.** Microsoft is worth $243 if capital intensity peaks in FY2026 and falls below 20% of revenue by FY2030, operating margin holds at 45% while depreciation on a six-year fleet triples, and the marginal return on AI capital converges up toward the franchise return rather than the franchise return converging down toward it; at $369.37 the market is paying for all three plus a discount rate of 7.4%.

**Thesis-breakers.**

1. **Capital intensity fails to peak** — Q3 FY2026 total capital deployed (property-and-equipment additions plus finance-lease right-of-use additions) does not fall below $36.2bn · tripwire ~29 April 2026.
2. **Cloud margin erosion runs past the guide** — Microsoft Cloud gross margin below 64%, or company operating margin below 45.5% · tripwire ~29 April 2026.
3. **Backlog concentration converts into credit or contract risk** — commercial RPO falls quarter over quarter, or any 8-K/10-Q disclosure of modification, deferral or impairment on the OpenAI arrangement · tripwire ~29 April 2026 and the 8-K stream continuously.

**Dated catalysts inside six months.** Q3 FY2026 results ~29 April 2026 (resolves all three breakers, and the score expires on it); Q4 FY2026 and the first FY2027 guide, late July 2026; Microsoft Build, May–June 2026.
