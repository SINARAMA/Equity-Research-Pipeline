# Research, Verification, Insiders and Governance

Contents: verification discipline · base rates · the filing stream · insiders and governance · query bank · divergence heuristics · bias checklist.

---

## 1. Verification Discipline

**Process rule (certified 47):** recompute every worked-example number before stating it — never restate a figure from memory.

**Reading price-reaction evidence (certified 9):** reaction evidence is read as the **full conversion cycle** — pre-print run-up, day-of reaction, post-print drift, and price-change-vs-estimate-change over the window — never day-of reactions alone. Four sell-on-beat days can sum to −11% while every other day sums to +37%; the cycle, not the headline day, is the evidence.

## Drawdown-episode machinery (stress context and the bear-value reconciliation; certified 21/23/25)

> **v30: this machinery produces no score AND is not delivered.** No recovery probability, no matched episode, no move base rate, no `F2 INCOMPLETE`. **The episode table is still BUILT in working state** — the bear-value reconciliation needs its drawdown analogue and Risk Class needs the σ test — **but it does not reach the delivered memo (owner-set).** The owner reads the 10-year chart himself before the ticker arrives. Everything below governs that working-state table.

**Qualification — one rule, a pure gate.** Drawdowns are measured **from the trailing 2-year high**: one underwater stretch = one episode; depth = the maximum drawdown within it. A window qualifies when either trigger fires: **(a) company leg** — the stock's drawdown ≥ max(20%, 0.75 × its trailing 3-yr annualized σ), σ as of the episode's peak; **(b) market leg, benchmark-matched** — **QQQ (Nasdaq-100) drawdown ≥8% ONLY WHERE THE ISSUER IS IN THAT INDEX**; for all others, including a Nasdaq-LISTED issuer that is not an index constituent, **SPY ≥5%** *(P6.11, corrected v61: this read “for Nasdaq-listed names”, which is **superseded** by 218z row 15 — “0.08 against QQQ only where the issuer is in that index” — and 218z governs on every route and every scope. Listing venue is not index membership; the episode pool, the rule-210 analogue and the bear rail all move with the benchmark chosen here)* — regardless of the stock's own move (outperformance through market stress qualifies and is valuable resilience evidence). Which leg fired carries no scoring or classification content. **(c) Segment gate:** the company's current dominant segment was ≥50% of revenue at the episode date. The printed episode table records date, absolute depth, benchmark-relative depth, cause, and recovery time; ≥10-yr price series.

**Classification — the cause axis matches; two others disclose (v28).**

**Cause axis — THE MATCHING AXIS.** Read from the contemporaneous filing and news stream (8-K/6-K, results announcements, press) at the episode date: **guidance reset / demand shock** · **multiple-only de-rating** (earnings held, the rating fell) · **exogenous or market-wide**. Deliberately the same three classes the bear-cause classifier applies to the modeled bear, so base rate and shading measure on one scale (`scoring.md` §4, Factor Q — the survivability ladder).

**Estimate axis — DISCLOSURE ONLY, where the series happens to reach (v28).** Class A = NTM consensus EPS cut ≥15% during the episode; Class B = cut <5% or rising; 5–15% → nearer class, stated. **Print it for any episode inside the estimate series' reach and omit it silently beyond — it never gates an episode's admission to the pool.** It remains the sharper measure where it exists, which is why it is kept; it stopped being a requirement because the terminal reaches five years and the episodes that matter are routinely older.

**Origin axis — preference, not requirement.** Compare the company's NTM cut to the median NTM cut of the **2–3 pre-committed peers** over the same window. Write `g` for the signed gap (company cut − peer-median cut; more negative = company worse) and `m` for the peer median. **The three limbs are read IN THIS ORDER and the first that fires takes the episode, so every pair of readings lands in exactly one:** **(i)** `g ≤ −10.0pp` → **company-specific**; **(ii)** otherwise, `m ≤ −5.0%` → **industry-wide**; **(iii)** otherwise — peers broadly flat — with the market leg fired → **market-regime**.

*(P11.16, v69 — the tie-break, stated once. This axis read ~~"company worse by ≥10pp → company-specific; within ±10pp of a peer median itself down ≥5% → industry-wide"~~ (**superseded**), and the two limbs OVERLAPPED at their shared edge: at `g` = exactly −10.0pp against `m` = −6.0% both fired and both classifications were admissible, so two legs reading the same episode table could class it two ways. The 10pp edge now belongs to the company-specific limb alone and the ±10pp band is strictly interior — which is `scoring.md` §4's half-open band convention read the same way, a shared endpoint going to the side holding the LARGER move. That convention scopes itself to "EVERY DISCRETE TIER TABLE IN THIS FILE" and so does not reach this one, which is why the rule is restated here rather than cited. **Nothing about the axis's status moves:** it is still preference and not requirement, and the **Usage** paragraph below still admits an origin-mismatched episode with the mismatch stated and the recovery read shaded — the cost of the overlap was a shading judgment on the recovery base rate, never a computed number. The overlapping form is **superseded**.)*

**Usage.** Recovery base rates draw on episodes matching the modeled bear on the **cause axis (v28 — guidance reset / demand shock · multiple-only de-rating · exogenous or market-wide, read from the contemporaneous filing and news stream)**; the origin axis is preferred — an origin-mismatched episode is usable with the mismatch stated and the recovery read shaded. **The estimate axis is retired as the matching requirement (v28): it needed a consensus series older than the terminal can reach, and it stopped three consecutive runs to reach an `F2 INCOMPLETE` it would have reached anyway.** **Pool eligibility:** an episode contributes a recovery-base-rate observation only through the **stock's own drawdown ≥ the company-leg bar**; market-leg windows below that bar are printed as context — resilience evidence that may shade p by stated judgment, never a base-rate observation. **Context-tier light classification:** context-tier windows take the cause axis from the contemporaneous filing record, and the origin axis defaults to market-regime unless the company's own cut reached ≥5%, in which case the full peer comparison runs. **No hard stop and no user co-selection (v28):** report `k of n` with the axis named; `n = 1` is a low-power base rate, and only `n = 0` carries `F2 INCOMPLETE`. Depth never feeds a score (severity is not scored — the episode table is recovery evidence and stress context); a macro-caused modeled bear matches macro episodes through the classifier naturally.

This section overrides convenience everywhere else. Most errors in this memo type are not analytical — they are unverified numbers copied from a convenient source, or references never chased to their origin.

**Derive what disclosure permits; never write `n/m` out of convenience.** **(217b, v42: that subtraction is performed by `primitives.quarterly(facts, concept, latest_period, as_of=…)`; the sentence describes what the module does and is NOT an instruction to do it by hand.)** Where interim filings disclose cash flow year-to-date, standalone quarters follow by subtraction. Marking a required row `n/m` where the primitives exist is a research failure that hides the very trend the table was built to expose. Mark derived cells and reconcile to the annual total.

**Compute derived figures; never quote them.** Market cap, enterprise value, net cash, per-share values, margins, growth rates, multiples, run rates and drawdowns are all DERIVED. Calculate each from its primitives and check the arithmetic. Market cap is price × diluted shares, not whatever an aggregator prints.

**Recompute every figure you restate, including your own.** A number carried by hand into a follow-up message, summary, comparison or rebuttal is re-derived at the point of restatement, not copied. Restatement is where arithmetic errors enter work that was correct the first time. This applies with particular force to anything of the form `A − B`.

**Cross-check every derived figure against a second independent route.** If price × shares disagrees with a quoted market cap, the quoted figure is wrong until proven otherwise. If two sources conflict on a primitive, go to the filing.

**Source hierarchy for MARKET data.** Fundamentals come from filings, always — nothing overrides that. For *market* data — prices, multiples, betas, consensus estimates, analyst actions, implied volatility — the order is:

1. **A connected institutional source** (FactSet, S&P Global) where one is available; EDGAR for filings, treasury.gov and the Damodaran pages for macro inputs — the certified routes in `data-sources.md` §9. Name it and give the retrieval date.
2. **A second independent source** to cross-check any load-bearing figure.
3. **Web search is not a third rung — it is NOT a route to any market figure. Where neither of the two above answers, the field's pin RAISES (`sources.failed('<field>')`), the raise code is reported and the run STOPS.** *(P9.53, corrected v67: this step read “**Web search**, only where neither is available — and say so”, which is **superseded** by line 59 of this same file, sixteen lines below, whose first prohibited example is a web-searched beta; `valuation.md`:353 cites that line as canonical and `pipeline/sources.py` implements it — one provider per field per route, and `failed()` raises “NO FALLBACK — re-run when the provider recovers, or change the pin in a release.” A leg reading down this file met the permission before the prohibition, so the same outage produced a RUN on one leg and a RAISE on the other, which is the vendor drift rule 220 exists to keep out of the acceptance test. Web search keeps exactly the ground the prohibition gives it — web-search-GRADE facts, where the web IS the primary source: filing dates, events, official rates, management's own words — and it never supplies a price, multiple, beta, consensus estimate, analyst action or implied volatility.)*

Where two sources disagree materially on a load-bearing market figure, state both and which was used. **Beta is the figure most prone to this and the one where it matters most** — see `valuation.md` §5.

**Peer cross-check on the fundamentals.** The price-history work separates company from sector on the *price*. Do the same on the *fundamentals*: name the two to three pre-committed peers (v28) and, for any that reported inside the same window, state whether they showed the same direction on the metrics the thesis depends on — growth, margin trend, the specific line the bear case attacks. **A trend visible across the whole peer set is not a company story.** A bear-case item every competitor also reported is a sector condition being mispriced as a company flaw, or the reverse; either reading changes what the item is worth. Also state who is gaining or losing share.

**Primary sources for the primitives, always.** Share counts, debt, cash, segment figures, KPIs and one-time items come from the earnings release, 10-Q, 10-K, 20-F or 8-K/6-K — never a summary site. Aggregators are acceptable only for market prices, historical price series, consensus estimates and analyst actions.

**Where a primary source and an aggregator disagree on a historical price, the primary source wins and the conflict is stated.** Companies disclose their own quarter-end share price for compensation-related sensitivity; those figures are authoritative and occasionally contradict third-party annual tables.

**Resolve every reference before using it.** Management language gesturing at a transaction — "the consolidation of our X project," "our previously announced agreement" — must be resolved to a named counterparty, consideration and status before it appears.

**Re-mark stale values.** Any dollar figure attached to a stock-based transaction is quoted as of a date and goes stale immediately. Distinguish **fixed-share** deals (set share count; dollar value floats; seller bears price risk) from **fixed-value** deals (set dollar amount; share count floats; acquirer's holders bear the risk).

**Distinguish per-share moves from valuation moves.** Pair every price move with the share-count change and market-cap change over the same window, and state whether the company got cash, an asset, or nothing for any dilution. Never call a stock "cheaper" on a price decline. A peak-to-now drawdown is not a year-over-year change.

**No degraded fallbacks — pause and ask.** Where a required input cannot be obtained from a reliable source, STOP mid-analysis, name the exact figure and the exact file or setting that would supply it, and wait for the person — never substitute a lower-grade source and press on. Reliable *derivations* remain legitimate (computing a missing line from the filing is primary data by another route); *source degradations* (web-searched betas, aggregator financials, estimated primitives) are not. Web search is reserved for web-search-grade facts — filing dates, events, official rates, management's words — where the web IS the primary source. A paused analysis that resumes complete beats a finished one carrying a number that could silently move the score.

**Verify, do not hedge.** Never write "worth verifying" or "according to some data providers." If a claim matters enough to include, verify it now. If it cannot be verified this session, cut it or state explicitly what is unverified and what would settle it.

**Verify completeness before trusting any extraction.** Text-extraction helpers silently cap large spreadsheets. A 2,530-row price history extracted to ~1,000 lines looks complete and produces a confident, wrong answer — a four-year window in place of ten, missing the last full drawdown cycle and with it the bear-value reconciliation's drawdown analogue and the Risk Class σ test. **No score is computed from this series (v30)** — but a truncated price history still corrupts the price-attribution narrative and the σ reading. **For any file where completeness matters, count the rows in the workbook directly and compare against the extraction; where they disagree materially, parse the workbook.** Related export hazards — duplicate downloads, mislabelled units, serial-vs-datetime dates, standardized-vs-as-reported drift, consensus rows that do not reconcile — are catalogued in `data-sources.md` §6.

**Treat placeholder and gated payloads as absent data — they do not error.** A data source may return a complete, well-formed response that is not real: a schema illustration, a premium-access notice carrying example values, a demo-key response. These parse cleanly and look exactly like data. Check every retrieved payload for the tells:

- identical values repeating across rows (every row priced at 100.10);
- impossible or placeholder dates (`2099-99-99`);
- suspiciously round strikes, prices or quantities;
- a symbol that is not the ticker requested (`XXYYZZ`);
- a `message`, `note` or `information` field mentioning subscription, premium, demo, sample or rate limit.

Where any appear, treat the payload as **absent**. Name the gated endpoint, fall back to a primary source, and never parse the response. **An analysis built on illustrative data is wrong in every number and invisible in the output** — nothing downstream will flag it, because the arithmetic will all reconcile.

**Verification can cut against you.** Frequently the primary source weakens or kills the concern you were about to raise — a sale turns out to be a scheduled plan, a "miss" turns out to be a redefined metric, a guidance record turns out to be far better than the headline count suggests. **Report that outcome with the same prominence the concern would have received.**

**Analyst-view quarantine.** Consensus price targets, buy/hold/sell ratings, and target-change headlines are retrieved **only after both factors are scored** — the same logic as the price wall, applied to judgment: reading "consensus $428, eight Buys" before scoring anchors every factor toward the Street even when no number is copied. What this does NOT quarantine: consensus *estimates* (revenue, EPS, EBITDA — needed pre-lock for the guidance bridge and surprise history), revision *breadth* (the year-1 anchor's bias term, v33), and the surprise record. Those are data about expectations. Targets and ratings are conclusions, and conclusions wait. Their one legitimate use — the expectations bar in `c`'s receptivity axis, and named analyst corroboration in the bear case — happens after scoring, and the memo cites them as the market's view, never as support for the analyst's own.

**Report risks that have RESOLVED.** A vote passed, a financing closed, a note repaid, a lawsuit dismissed — with its resolution date. Omitting a de-risking event overstates the risk profile exactly as badly as omitting a risk understates it. Check specifically between the last earnings release and today.

**Show the score arithmetic.** The scorecard prints each factor's weighted contribution and confirms they sum to the stated overall score.

### Primitives

Nine primitives drive the hard scoring gate: **revenue, CFO, capex, SBC, cash, total debt, diluted share count, latest guidance, share price.** Source each from a primary filing, and report the count as **Primitives sourced: n/9** per SKILL.md. Fewer than 7 → no numeric score.

Earlier versions required a nine-row provenance table restating figures already sourced in the body. The count carries the same information, and the sourcing discipline above carries the rest.

---

## 2. Base Rates — the outside view

State at least two before assigning probabilities:

**1. Management's guidance-hit rate over the rule-197 capped window — 8 guided periods for a QUARTERLY guider, 4 for an ANNUAL guider, FIRST ISSUANCE ONLY.** Each period's guidance appears in the prior period's release; each outcome in the current one; the window is that many paired retrievals. *(P6.2, corrected v61: this read “over the last 8 quarters … Eight quarters is eight paired retrievals”, which is **superseded**. On an annual guider it counts 8 re-issuances of two years' guides as 8 observations, and a Q3 reaffirmation with nine months banked is a near-certainty — pooling it drags the measured bias toward zero for arithmetic reasons that have nothing to do with the guider. The same record reads −8.481% / −5.740% / +9.712% under the three constructions this phrase allowed.)* **This is reconstructable, and "I could not reconstruct it" is not an acceptable answer** — though where one quarter genuinely cannot be retrieved in session, say which and report the rest.

Classify each release *initiated / raised / affirmed / lowered / withdrawn*. **An affirmation is not a revision.** Count each metric separately — a revenue cut alongside an EBITDA raise is two facts.

**Strip mechanical variance before reading the record.** Where a guided line contains an item driven by something outside operations — payroll taxes tied to the share price, FX translation, a one-time accrual reversal — compute the hit rate both ways and report both. A headline record of four beats in seven quarters that becomes six in seven once a share-price-linked cost is stripped is a materially different fact about management, and the stripped version is usually the one that answers the question being asked.

**Report the quarterly and annual hit rates separately, because they diverge and the divergence is the finding.** Where a company guides only one quarter ahead and issues no annual guidance, say so explicitly: a multi-year target with no interim commitment cannot be checked, and a strong quarterly record is weaker evidence for it than it appears.

**2. The outside view on this thesis type.** How often do inflections of this kind, in this industry, actually work? How often has this stock traded at the assumed bull exit multiple in the last five years, and for how long? Where management has set long-range targets before, state whether they were met and from what base.

---

## 3. The Filing Stream Is Not The Earnings Release

A quarterly release describes the quarter. It does not describe what has happened since, and it refers to transactions obliquely in management's own framing.

Search the **filing stream** as a separate pass: 8-K/6-K, DEF 14A and DEFM14A, S-4, 424B3, Form 4. Cover the start of the last reported quarter through today. Every transaction found gets named, quantified and dated.

### Ownership and campaign pass — 18 months minimum, gated on the vote count (v28)

Activist campaigns live in 13D/13G filings, investor letters, press coverage and proxy-nomination deadlines — almost never in the company's own filings, which is why they get missed.

> **Run the structural-futility test FIRST, from the share structure already established at Phase 0b (v28).** Does a single holder, a founding family, a foundation, or a declared concert party hold **≥50% of the votes**? The answer is already in hand before this pass opens — it is an entity-level fact classified in Phase 0b and confirmed by the capital-structure file.
>
> **≥50% of votes controlled → run the FILING leg only, and skip the search legs.** Pull the 13D/13G and material 13F record from EDGAR (one scripted call, primary source, always cheap) and report whatever it holds. **Do not run the press-campaign, investor-letter, proxy-nomination or settlement-history searches** — a campaign requiring a shareholder vote cannot succeed against a voting majority, and those searches are the expensive legs of this pass. State the structure and the vote percentage in one line as the reason, and move on.
>
> **Below 50% → the full pass runs unchanged**, all five legs. A contestable register is exactly where this pass earns its cost.
>
> **The reason for the gate is that the answer was already determined.** On NVO, Novo Holdings held **77.28% of the votes on 28.3% of the capital**; the campaign search was run in full and returned what the share structure guaranteed it would return. **The finding in that case is the structure, and the structure is free.** *(The filing leg is deliberately kept even under the gate: a 13D can be filed for reasons other than a board campaign, and an exit by a named holder stays informative whoever controls the votes.)*

Where the full pass runs, search for and report:

- 13D/13G filings and material 13F position changes by named holders;
- public letters, presentations and press campaigns, with dates and demands;
- proxy contests: nominations filed, deadlines passed, settlements, seats won;
- **exits** — a holder liquidating after a failed campaign is as informative as the campaign itself. **This leg survives the gate above (v28): it is visible in the 13D/13G/13F filing record, and an exit by a named holder stays informative whoever controls the votes;**
- the company's public response and any concessions.

**Where no campaign exists, say so and say why.** A dual-class or beneficiary-certificate structure giving founders a voting majority makes activism structurally futile; the absence of a campaign is then a fact about the share structure, not about shareholder satisfaction. That distinction belongs in the memo — **and under the gate above it is the whole of what belongs there.**

---

## 4. Insiders and Governance

The objective is not to count Form 4s. It is to determine whether informed insiders are **voluntarily increasing** economic exposure, and whether the governance structure protects minority holders.

### What is scored and what is not

Per `scoring.md` §6: **insider buying is the half the evidence supports but is NOT scored (v28); insider selling is reported factually and carries no score consequence** unless it constitutes an outright exit. The evidence base supports the asymmetry — selling is dominated by diversification, liquidity, tax and option-expiry mechanics, and has little predictive power; buying has modest predictive power.

This does not license thin research. Report the selling record properly; just do not penalize the score for it.

### Required lookback

At least **12 months**, extended to 18–24 where a pattern needs establishing. Minimum population: CEO or co-CEOs, CFO, founders, executive chair, other named executive officers where material, and directors whose activity is unusually large.

> **First, determine the filer type — a foreign private issuer files no Form 4s, and that is NOT an evidence gap (v26).** An FPI files a **20-F** annually and **6-K**s for everything else, and Section 16 does not apply to it. The skill previously treated this as a hole in the record and wrote "no transaction-level insider sweep is possible" into a delivered memo's headline disclosure line. **That was false.** A European issuer discloses every managerial transaction under **Article 19 of EU Market Abuse Regulation 596/2014** and furnishes each disclosure to the SEC on Form 6-K, at full transaction level: name, position or the closely-associated-person relationship, instrument and ISIN, nature of the transaction, price(s) and volume(s), aggregate, date, and venue. It is at least as informative as a Form 4 — the *nature* field is prose, so tax-cover and award-vesting transactions identify themselves without footnote inference.
>
> **Certified FPI sweep (NVO, 2026-08-27; 75 filings → 9 announcements → 36 transactions in ~40 s):** pull `submissions` JSON → filter `form == "6-K"` over the lookback window → fetch each `primaryDocument` to disk → strip tags → select on a title regex (`Trading in .* shares`, or the issuer's equivalent) → split each document on `1 Details of the person discharging managerial responsibilities` and read `Name … 2 Reason`, `Position/status … b) Initial`, `Nature of the transaction … c) Price`, `c) Price\(s\) and volume\(s\) … f) Place`. `scripts/edgar.py mar_article19()` implements it.
>
> **The same 6-K stream carries the governance record** — EGM and AGM convening notices and resolutions, board changes, and remuneration reports — which for a controlled issuer is usually more consequential than the transactions. Sweep it in the same pass.
>
> **Where the issuer is a US domestic filer**, the Section 16 route below applies unchanged.

**The sweep runs on EDGAR through `scripts/edgar.py form4s(cik, since, as_of)` (as_of REQUIRED, v61 / P4.3; the 10b5-1 flag is now read PER TRANSACTION, not per document — P4.12) (every Form 4 in the window: code, 10b5-1 flag, footnote adoption date, post-transaction holdings) and `form4_summary()` (distinct buyers and sellers); the classifier's causes are then read against the footnotes for every material line.** On the certified run the raw feed showed a 1.19M-share "sale" by a division CEO that the Form 4 code resolved to tax withholding, and a daily seller whose filings carried the 10b5-1 flag and adoption date — resolve first, write second. **Sweep the full population at COMPANY LEVEL — one pass (v28).** Section 16 for a domestic filer; the Article 19 6-K stream for an FPI. **Escalate to a by-named-executive search only where the company-level pass shows material discretionary activity by a named officer** — an open-market purchase by anyone, or a discretionary sale by the CEO, CFO, founder or executive chair — and say in one clause whether it was escalated or not.

> **v25 required both passes unconditionally; v28 makes the second conditional (owner-set 2026-08-27).** The stated reason for the pairing was that each half misses what the other finds — and that is true of the *tails*: a company-level sweep reaches divisional presidents an executive-name search never lists, and an executive-name search occasionally reaches a filing aggregate coverage skipped. **But the half that carries the evidence is the company-level one.** `scoring.md` §6 identifies exactly one thing as carrying evidential weight here — open-market buying by informed insiders — and a company-level `form4s()`/`mar_article19()` pass over the window returns every such filing by construction, because it is the complete filing population, not a search. **The second pass is therefore a redundancy check on a section that carries no score weight at all**, and it is the cheapest full pass in Phase 2 to make conditional. The escalation trigger keeps it for the only case where the tails matter: a named officer actually transacting.

**State how many distinct insiders transacted in each direction.**

### Resolve every transaction to its cause

- **Discretionary open-market purchase** — the scored signal.
- **Discretionary open-market sale** — reported with size, price, cadence and remaining exposure.
- **Rule 10b5-1 transaction** — give the plan adoption date, from a primary filing. **Never infer a plan from cadence or repeated block size.**
- **Tax withholding / shares surrendered on vesting** — mechanical, no signal.
- **Option exercise** — separate the exercise from any subsequent sale. **Where shares are sold to fund the strike or the tax on the spread, quantify that mechanical need before describing any residual as discretionary**, and state the option's expiry: an exercise-and-sell of options expiring within a year is substantially forced.
- **Gift, trust or estate transfer** — not selling unless economic exposure actually declines.
- **Award vesting / grant** — compensation mechanics, not a purchase.

### Required transaction table

Wherever there is material activity by a named officer:

| Date | Insider / role | Transaction | Shares | Price | 10b5-1? / adoption date | Remaining exposure (direct / derivative) | Cause |
|---|---|---|---:|---:|---|---|---|

Use contemporaneous holdings from the filing. Do not silently combine vested and unvested. Where broader exposure cannot be reconstructed, write `n/m (not reconstructable)` rather than estimate.

### Governance

Dual-class structures, beneficiary certificates, staggered boards, board independence and vacancies, related-party transactions, compensation aligned to per-share value, shareholder rights, and the capital-allocation record — buybacks sized against SBC dilution, debt repaid, M&A discipline.

### Final verdict

One headline verdict: **concerning / encouraging / neutral**, with severity in the prose. **Never** infer motive or possession of material nonpublic information from a sale. Where the whole record resolves to routine mechanics, say exactly that in two or three sentences and move on. **Report a clean record with the same prominence a concern would have received.**

---

## 5. Research Query Bank

Search each as a separate query. Prefer primary sources for numbers.

**Fundamentals — price-blind phase:**
- "[Company] latest earnings results" / "next earnings date"
- "[Company] revenue net income margin last four quarters"
- "[Company] Q[X] why revenue margin changed" — for each of the last four quarters
- "[Company] shares outstanding diluted share count"
- "[Company] cash flow from operations capex stock-based compensation"
- "[Company] maintenance capex depreciation replacement"
- "[Company] debt net leverage maturities credit rating"
- "[Company] guidance outlook next quarter raised cut"
- "[Company] guidance history met missed" — for the guidance-error record over **rule 197's capped window** *(P6.2, v61: read “the 8-quarter hit rate”, **superseded**)*
- "[Company] investor day long-term targets margin" — for the terminal-margin ceiling
- "[Company] CEO CFO management change"
- Peer growth, margins and operations — **not** peer trading valuations
- Risk-free rate for the cash-flow currency; ERP latest vintage; **beta with provider, index and window**

**After lock — price history and market:**
- "[Company] all time high stock price date"
- "[Company] stock surge rally [peak year]" — the ascent
- "[Company] stock decline [peak year] reason" — what marked the top
- "[Company] vs [sector ETF or peer] performance since [peak year]"
- "[Company] revenue earnings [peak year]" — fundamentals as they stood at the peak
- "[Company] PE ratio history" / "EV EBITDA historical"

**After SCORING — the analyst view (the third wall; §1's Analyst-view quarantine governs, and it is the discipline this block exists for):**
- "[Company] analyst price target raised lowered" — with revision **direction**
- "[Company] analyst rating upgrade downgrade" — the ratings distribution

*(P11.8, v69: the analyst-target search sat in the **After lock** block above, which is Phase 2 — three phases before both factors are scored. The **Analyst-view quarantine** states it plainly: consensus price targets, buy/hold/sell ratings and target-change headlines are retrieved **only after both factors are scored**, "the same logic as the price wall, applied to judgment", and `memo.md`'s pre-delivery checklist certifies exactly that. SKILL.md states it independently for the `COMPANY_OVERVIEW` payload's `AnalystTargetPrice`: **quarantined until after SCORING, not merely after the lock.** So one half of this file put the object on the wrong side of a wall the other half of this file builds. Measured on the shipped engine fixture, an anchored `c` one rung wide is 0.2 of Factor E, 0.14 of the published score and $3.46 of base horizon price — **28% of the pair's headline tolerance on one rung, and 0.28 of score across the axis's RANGE, a rung up against a rung down, which is the 56% of that tolerance P11.8 states** — arriving before any number is copied. The quarantine governs and the block is moved. **superseded**.)* *(v78 / P11.137: this read “— 56% of the pair's headline tolerance” attached to the ONE-RUNG figure, where 0.14 against a headline tolerance of 0.5 is 28%; the 56% is earned by the RANGE clause the prose had omitted, and P11.8 carries it. Re-measured on the same shipped fixture at `c` = 1/6, 1/3 and 1/2: F1 5.8, 6.0 and 6.2 on base horizon prices of 107.21, 110.67 and 114.13 against the fixture's $100 stock, so one rung is 0.2 of F1, 0.14 of `0.70E + 0.30Q` and 3.46 of horizon price, and the two extreme legs stand 0.4 of F1 apart. Neither acceptance tolerance moves here and neither is restated as a rule — what was wrong was one percentage's operand, and a motivating number that does not reproduce is what teaches a reader to stop checking the ones that decide a score.)*

> **What this block does NOT delay, and what it does not decide.** Consensus *estimates* (revenue, EPS, EBITDA — the guidance bridge and the surprise history), estimate-revision *breadth* as the year-1 anchor's bias term, and the surprise record are **data about expectations, not conclusions**, and stay where the quarantine leaves them: available pre-lock. The two objects moved here are the two the quarantine names — **targets and ratings**. Rule 205's third receptivity read, crowding and discoverability, draws on **analyst coverage BREADTH**, which is none of the quarantine's three named objects and is not moved by this correction; the **revision DIRECTION of targets** is a target-change headline and waits until after scoring, exactly as the quarantine says its "one legitimate use — the expectations bar in `c`'s receptivity axis" does. **WHAT THE TWO-OF-THREE VOTE DOES IF READ 3 IS THEREFORE UNRESOLVED BEFORE `c` IS SET IS NOT DECIDED HERE AND MAY NOT BE INFERRED FROM THIS CORRECTION** — 2-of-2, no move, or a rung held are all defensible, the corpus prices none of them, and it is reserved to the owner on register row P9.58. A leg that finds it cannot take read 3 without a quarantined object **states that in one line and reports it**; it does not invent the arithmetic.

**Filing stream:**
- "[Company] 8-K [current year]" / "merger acquisition agreement"
- "[Company] proxy statement special meeting shareholder vote"
- "[Company] 13D 13G activist stake"
- "[Company] Form 4 insider buying open market purchase"
- "[Company] [insider name] Form 4 [month/year]"

**Factor scan — assess every time:** company-specific (product cycle, launches, customer wins or losses, management changes, M&A, one-time items, guidance revisions); microeconomic (competition, pricing power, input costs, mix or channel shifts, supply constraints); macroeconomic (rates, FX, consumer spending, cycle, credit conditions); policy/regulatory/tariff.

---

## 6. Divergence Heuristics — where risk hides

- **A drawdown matching the sector is not a company story.** A drawdown diverging from the sector is entirely a company story. Check the sector before writing the narrative.
- Time since the all-time high is diagnostic: under a year suggests cycle or market; over three years without recovery suggests structural impairment.
- For recent listings the all-time high often reflects float scarcity and promotion rather than a business peak.
- If fundamentals recovered but the price did not, the story is a de-rating — ask what changed in the market's view of durability, not in the earnings.
- Equity rising while credit spreads widen means the credit market sees something equity holders are ignoring.
- A still-high average price target built from targets that are all being cut is bearish. Always give revision **direction**.
- Strip one-time items, FX, subsidies and non-GAAP adjustments before comparing reported to underlying.
- **Reported growth collapsing while constant-currency growth holds is an FX story, not a demand story** — and the market frequently de-rates on the reported line anyway. Say which one changed.
- EPS growth from a shrinking share count while revenue decelerates is engineered, not operational.
- Check whether offerings or convertibles are offsetting buybacks — always the NET share count change.
- **Cash taxes far below book taxes flatter cash flow and reverse.** Quantify the gap before capitalizing the cash-flow line.
- **A cost line that moves with the share price** — payroll taxes on SBC, social charges — makes a falling stock look like operating outperformance. Normalize it.
- A growth multiple on decelerating growth signals an expensive stock; a value multiple on durable growth signals a cheap one.
- Dropping a metric, changing its definition, or cutting disclosure frequency often precedes an unfavorable trend. Check whether prior periods were recast.
- Receivables or inventory growing materially faster than revenue is a quality flag.
- Revenue or backlog leaning on one customer, product or programme is fragile regardless of headline growth.
- A stock that falls on a beat disputes the composition of the beat, not its size.
- An improvement "two quarters away" for three consecutive quarters is a non-arrival breaker forming, not a delay.
- **Management tells** — defensiveness, reframing a metric that used to matter, cutting disclosure cadence, redefining a KPI without recasting priors, converting a demand metric into a policy variable. Label these as interpretation, not fact.

---

## 7. Bias Checklist — run before delivery

- Did name recognition or company prestige influence any factor score?
- Were bull and bear sources sought in equal number, or did search results skew one way?
- Was the same standard of evidence required of the bull case as of the bear case?
- Is any factor score justified by something the company said about itself, unverified by a third party?
- **Which factor scores were judgment rather than computation, and does the memo say so?**
- Would this score be materially different if the ticker were anonymized and only the financials shown?
- Did any assumption drift from what was pre-registered in Phase 1? If so, is the reason fundamental or is it anchoring?
- **Did the adversarial pass change anything, or was it rebutted in full?** A pass that never revises anything across successive memos is not functioning.
