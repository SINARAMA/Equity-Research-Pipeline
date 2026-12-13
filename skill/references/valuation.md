# Valuation — Core

Read in full before selecting a method. Industry-specific methods live in `valuation-industry.md`; load that file **only** when the company's profile matches one of its sections.

1. The price-blind wall
2. Process
3. Core arsenal
4. Independence test and method count
5. Discount-rate build-up
6. Terminal-value discipline
7. Enterprise → equity bridge
8. Per-method traps and the EPV add-back audit
9. Post-lock market work

---

## 1. The Price-Blind Wall

**What the wall actually is.** Literal ignorance of the price is not achievable and never was: any analyst — human or model — carries a rough sense of where a large company trades, and professional data exports stamp the price on nearly every page. The wall is therefore a rule about **influence, not exposure**:

> **No assumption — growth, margin, capex intensity, discount rate, terminal value, probability — may be chosen, adjusted or "sanity-checked" because of the market price. Price knowledge is assumed; price influence is the violation.** The anchoring audit exists to test for exactly this.

Until valuation is locked, do NOT intentionally retrieve, calculate, use or reason from: current or peer trading multiples; analyst price targets; consensus fair values; market-implied growth; reverse-DCF outputs; or commentary calling the stock cheap or expensive. Prefer filings, official releases, investor presentations and guidance; avoid financial news and analyst reports until lock.

**Incidental exposure is expected and must be disclosed.** Companies print their own quarter-end price for SBC sensitivity; vendor exports (Snapshot headers, capital-structure tables, beta pages) are price-stamped throughout. Encountering these is not a breach — using them is. **The memo's valuation section must carry one line stating what price information was incidentally seen before lock and affirming that no assumption moved because of it.** A wall that is silently "held" is less credible than one whose unavoidable leaks are named — the disclosure is what lets the anchoring audit be read honestly.

**Phase-0 sequencing recovers real blindness cheaply.** The requisition list marks which files Phase 1 needs (fundamentals, beta) and which are post-lock only (price history, valuation charting, full snapshot, analyst estimates beyond guidance). Where the person supplies everything at once, read the Phase-1 set first and open the post-lock set after the lock line is written.

Historical OPERATING information is allowed and required. Historical SHARE PRICES stay behind the wall until lock.

A locked valuation may be rerun only if genuinely new FUNDAMENTAL information is later discovered. State what forced the rerun. Never rerun because the market disagrees.

**Anchoring audit.** After lock, if base intrinsic value lands within ±10% of market price, restate the assumptions and ask explicitly whether any drifted toward a price already known. **Report the audit result either way** — silence reads as omission rather than a clean result.

---

## 2. Process

**Step 1 — Classify.** Mature profitable; high-growth profitable; high-growth unprofitable; subscription/recurring; marketplace; consumer brand; retailer; cyclical/commodity; asset-heavy infrastructure; or one of the profiles in `valuation-industry.md`. Where material segments have different economics, classify separately.

**Step 2 — Build assumptions independently** from historical operating performance, guidance, industry economics, competitive position, unit economics and KPIs. Never choose assumptions because they produce a valuation that looks reasonable against a suspected price.

**Step 2b — Build the year-1 guidance bridge** per SKILL.md, as a table in the working state, BEFORE any margin path is drawn (delivered as one audit-table row, not as its own table).

**Step 3 — Pre-register.** Write down `r`, `g`, terminal margin, terminal ROIC and the warranted multiple before running numbers. State the terminal margin's anchor and the headline margin it bridges to. Later drift is visible and must be explained.

**Step 4 — Determine the required return** per §5.

**Step 5 — Determine long-run economics** per §6.

**Step 6 — Select methods** per §4.

**Step 7 — Run bear/base/bull** plus sensitivity on the dominant input. Never present formula output as precision.

**Step 8 — Reconcile** per the spread gate in §4.

**Step 9 — LOCK.** Finalise the price-blind bear/base/bull values and the intrinsic range. Mark: VALUATION LOCKED.

---

## 3. Core Arsenal

### Tier 1 — Price-blind. Eligible as a locked intrinsic method.

**1. Multi-stage owner-earnings DCF.** Owner earnings discounted at cost of equity. The workhorse for ordinary profitable operating companies.

**2. FCFF DCF.** Pre-financing cash flow at WACC, bridged to equity. Where capital structure is changing materially.

**3. FCFE DCF.** CFO − capex + net borrowing, at cost of equity. Where financing structure is part of the business model.

**4. Residual income / excess return.** Book value plus the present value of returns above cost of equity. Strong where book value is economically meaningful or cash flows are lumpy.

**5. Dividend discount model.** Only where payout is genuinely policy-driven and stable.

**6. Fundamentally warranted earnings or owner-earnings multiple.** Derived analytically: `P/E = payout × (1+g) ÷ (r − g)`, or `EV/EBIT = (1 − g/ROIC) × (1 − tax) ÷ (WACC − g)`. Tier 1 **only** when derived from `r`, `g` and ROIC. A multiple taken from peers is Tier 2 in disguise. **Note:** this is mathematically the terminal-value formula, so it is rarely independent of a DCF — see §4.

**7. Earnings Power Value (EPV).** Normalized sustainable EBIT after tax ÷ cost of capital, no growth assumed, bridged to equity.

> ### 211. The EPV earnings base — DEFINED (v33). It was silent, and silence cost 17% of the floor.
>
> Two runs of the same company on the same day produced structural floors of **$143.36 and $167.16**. The discount rates agreed to within 4 basis points; the entire gap was the earnings base — roughly **$18.8bn of normalized EBIT against $20.2bn**. Both were defensible because the rule did not exist. The floor is a reference in the bear adequacy test (rule 209), so the test is only as stable as this definition.
>
> *(P11.44, v69 — the heading read ~~silence cost 7% of the floor~~ and 211b's opening restated it. **The data is right and the label was wrong**: recomputed from the two figures in this paragraph, the FLOORS are **16.60% apart** ($167.16 ÷ $143.36) and the BASES are **7.45% apart** ($20.2bn ÷ $18.8bn). 7% is the gap in the earnings base, not in the floor. The two are consistent as physics — net debt in the equity bridge amplifies a base gap, and solving the bridge from these numbers gives net debt about $178/share against operating value about $322/share — so nothing measured moves and no published number changes. It mattered because this heading sits three paragraphs above 211b's "the floors still landed **8.2% apart**", so a reader comparing the two rules' evidence ranked the pre-211 defect as SMALLER than the pre-211b one when it was in fact twice as large. The 7%-of-the-floor label is **superseded**.)*
>
> | | Definition |
> |---|---|
> | **Metric** | **EBIT**, as reported, on the **trailing eight quarters** — not a forecast, not a guided figure, and not a single fiscal year |
> | **Window** | Trailing 8 quarters, summed, **then ANNUALIZED: normalized annual EBIT = the 8-quarter sum ÷ 2 — the perpetuity capitalizes an ANNUAL earnings rate (v35).** Where a fiscal-period change makes 8 clean quarters impossible, use the longest clean run ≥ 6, annualize × 4/n, and **say so**. *The ÷2 previously lived only in a worked example; on the WDC acceptance pair one leg capitalized the two-year sum as an annual flow — floors $151.44 vs $66.69, a 2.0× error in a bear-adequacy reference (entry #11)* |
> | **Tax** | The **marginal** rate used elsewhere in the model, not the effective rate — the effective rate embeds timing items an owner does not keep |
> | **Add-backs** | **A closed list. Nothing outside it, ever.** Each requires a dated source and one clause of justification |
>
> **The closed add-back list:**
>
> 1. **Restructuring and impairment charges** disclosed as such in the filings, where the same line has not appeared in **three or more** of the last eight quarters — a recurring "one-off" is an operating cost.
> 2. **Litigation settlements and regulatory fines** individually disclosed and non-recurring.
> 3. **Acquisition and integration costs** individually disclosed, where the acquisition is closed.
> 4. **Documented one-time costs of a named, dated, non-repeating event** — a plant fire, a cyber incident, a discrete contract termination.
>
> **Sign symmetry (v35):** each item on the closed list applies in mirror to individually disclosed one-time **GAINS** inside the window — a qualifying gain is **REMOVED**, with the same dated sourcing and the same ≥3-of-8 recurrence disqualifier. A charge-only reading flatters the floor by construction: the WDC pair split on a +$201M litigation gain that one leg, scanning for charges as the list reads, silently left in (entry #11).
>
> **Explicitly NOT added back:** stock-based compensation (it is a real cost, which is the premise of the whole owner-earnings framework); amortization of acquired intangibles (it is the cost of the growth the acquirer bought); anything management labels "adjusted" or "non-GAAP" without a filed line item behind it; and anything at all that is a forecast.
>
> **Print the bridge, always (v35 form):** `8Q reported EBIT (summed) → each add-back/removal with its date and amount → ÷ 2 = normalized ANNUAL EBIT → × (1 − marginal tax) → ÷ WACC → ± net cash / (net debt) → ÷ the CURRENT DILUTED share count — the same count as the equity bridge, never a period average`. Every line visible. **A floor a reader cannot reconstruct is not a floor.** **`scripts/valuation_model.epv_floor()` owns this arithmetic and the conformance gate calls it (rule 214)** — the ÷2 and the count basis are exactly the two steps that drifted when they lived in prose alone (a WDC leg's bridge also quietly used a FY-average count, ~1.5% of the floor).
>
> ### 211b. Pin the floor's RATE inputs too — the build-up is pinned at beta and loose downstream (v34)
>
> **Rule 211 closed the earnings base completely: the v33 acceptance pair produced trailing-8Q EBIT of 37,648 and normalized EBIT of $19,389m on *both* legs, identical add-back judgments, **a prior 7.45% gap IN THE EARNINGS BASE closed to zero** (P11.44, v69: this read ~~a prior 7% gap~~ with the object unnamed, beside a heading that attached the same 7% to the FLOOR, whose gap was 16.60%; the object is named here now and the figure is the base's).** The floors still landed **8.2% apart** — because β agreed to **0.02** and the WACC sat **27 basis points** apart, amplified by $87.6bn of net debt. Four inputs downstream of beta were never named:
>
> | Input | Pinned definition |
> |---|---|
> | **Cost of debt** | TTM interest expense ÷ average total debt, from the same statement bundle. A dated new-issue yield may substitute **only if named with its date** |
> | **Weight basis** | The modelled capital structure of **rule 202b** — relevered at the target D/E implied by the intrinsic case being built (book debt over the *modelled* equity value) — with 202b's own ex-post check against the locked equity value. Never market weights taken pre-lock. *(P6.18, corrected v61: this cell cited **rule 207b**, which is “the bridge METRIC is named, not just the window” and says nothing about capital structure; the citation is **superseded**. 202b is the capital-structure rule and was already named in this same cell for its ex-post limb. 211b exists because unpinned rate inputs left two floors **8.2% apart**.)* |
> | **Marginal tax** | **The single rate named in the year-1 bridge's cash-tax convention.** One rate per run, shared — not one rate for the DCF and another for the floor |
> | **Valuation-date compounding** | Stated explicitly. **Default: none** — the floor is a perpetuity at the valuation date, not compounded forward |
>
> **The DCF cells' TIME ORIGIN is pinned too, not just the floor's compounding (v37 / C11, entry #13).** 211b pinned the compounding convention for the EPV floor and said nothing about where the explicit forecast starts, so the POOL legs built two different models of the same company: one set year 1 = the guided fiscal year, valued at the prior year-end and rolled **forward** 242 days; the other set `rev0` = the guided year, ran years 1–10 from the *following* fiscal year, valued at that year-end and rolled **back** 123 days, folding the stub into `net_cash`. Both are internally coherent, both were named as improvisations, and they are not the same model. **The convention: `rev0` is the most recently COMPLETED fiscal year; year 1 is the guided year; the valuation date is the completed year's end; and the result is rolled to the analysis date at the cell's own discount rate, `roll_days` stated.** A partially elapsed guided year is handled inside year 1, never as a stub in `net_cash`. Any deviation prints the alternative's value.
>
> **A floor is a reference in the bear adequacy test (rule 209). Two floors 8% apart make that test 8% arbitrary.** Compare against reproduction value — the gap is franchise value, which makes the moat claim quantitative. **The single best cross-check against an optimistic DCF**, because it makes no growth forecast at all. Also produces the **structural floor**, whose consumers are named at §4's growth-free requirement: **rule 209's bear adequacy test and rule 213's closed defect list** *(P11.41, v69: read ~~the structural floor Factor Q's survivability ladder requires~~, **superseded** — that ladder takes no per-share value; see the correction at §4)*.

**8. Normalized mid-cycle earnings power.** Through-cycle margins and a stated mid-cycle price deck applied to current capacity. Distinct from EPV: it models a cycle rather than assuming the current state persists.

**9. Steady-state / growth-adjusted unit economics.** Strip growth spending to reveal the margin structure at zero growth, then value that. For high-growth unprofitable companies this should largely replace EV/Sales.

**10. Customer / cohort-based corporate valuation (CBCV).** Existing customer base (retention curves × contribution margin per cohort, discounted) plus the value of customers not yet acquired. For subscription, marketplaces, DTC, telecom. **The only method here that catches a company buying growth at a CAC that never pays back.** Requires disclosed or reliably estimable retention; without it, see the trap in §8.

**11. Fundamental EV/Sales or EV/Gross Profit.** Tier 1 only where the target multiple derives from a steady-state margin and cost of capital.

**12. Net asset value / asset-based.** Marked asset values less liabilities.

**13. Replacement cost / Tobin's Q.** Cost of rebuilding the productive asset base. Doubles as a cycle indicator.

**14. Liquidation / orderly break-up value.** Assets at realizable value less all liabilities and wind-down costs. **Required as the downside floor wherever solvency is a live question.**

**15. Sum-of-the-parts.** Tier 1 only if **every** segment is valued by a Tier 1 method. One peer-multiple segment makes the whole SOTP Tier 2.

**16. Scenario decision tree / light Monte Carlo.** Where value is genuinely path-dependent.

**17. Expected-return decomposition (mandatory as a post-lock cross-check line in every memo, and a function in `scripts/valuation_model.py`).** `Expected return ≈ starting owner-earnings yield + expected growth + expected multiple change + net buyback yield`. **Run as a universal post-lock cross-check on every memo** — its output maps directly onto what the score measures. If the DCF implies 22% annualized but yield + growth + realistic multiple change sums to 9%, one of them is wrong and the memo must say which.

Specialist methods — rNPV, real options, unit/capacity/resource valuation, embedded value, justified P/TBV, project NAV — are in `valuation-industry.md`.

### Tier 2 — Market-contaminated. Post-lock cross-check only.

Peer trading multiples; SOTP built on peer multiples; analyst consensus targets; precedent transactions; implied cap rates read from market pricing; reverse DCF.

> **A Tier 2 method may appear as a sanity check after lock. It may never set the locked intrinsic range.**
>
> **Monte Carlo post-lock diagnostic (mandatory where the script runs):** `mc()` draws each scenario driver continuously between the locked bear and bull rails (clipped — tails beyond the rails are not modeled), pairwise correlations stated, r drawn on the beta band; ~10,000 paths. **Basis = the LOCKED BLEND (v37 / C19).** Not "the most suitable locked method, normally the DCF", which is what this line said through v36: both POOL legs ran `mc()` on the FCFF cell alone — the highest of the four — and both reported a median 30% above the locked base, carrying none of the accounting-return group's weight or its pinned persistence decay. Where a single method is used for a stated reason, **a mismatch line naming the method and the direction is mandatory.** Output: **one quantile table + one line and NO chart (v37 / C15** — "one chart" contradicted the Required Tables rule's *plain markdown only* outright, and both POOL legs flagged it**)** — P(value < price), P10/median/P90, driver-sensitivity ranking, basis disclosed in the line. **Divergence from the discrete objects is never company information** — it is a consistency alarm, diagnosed in one memo sentence to (a) probabilities inconsistent with the stated distributions, (b) payoff nonlinearity (the Jensen gap), or (c) an input error; errors fixed at the inputs, judgments feed the next run. Locked values never move.

---

## 4. Independence Test and Method Count

Different names do not make two methods independent. Owner-earnings DCF and FCFF DCF off the same operating forecast are one method twice.

> **Two methods are independent only if they differ on at least TWO of:**
> 1. **Value driver** — projected cash flows / accounting returns / asset values / physical units / customer cohorts / optionality
> 2. **Rate source** — cost of equity / WACC / market cap rate / commodity price deck / no rate at all
> 3. **Terminal mechanism** — perpetuity growth / exit multiple / asset realization / finite life / none
> 4. **Sensitivity concentration** — which single input, moved 10%, moves the output most

### The suitability gate — applied before independence

A candidate central-estimate method is admissible only if **its dominant input is observable or disclosed for this company**: cohort valuation needs published retention, incremental-return methods need an identifiable investment base (capex against invested capital — not P&L spend requiring an invented schedule), NAV needs markable assets. A method failing this gate is **demoted to cross-check, never down-weighted** — a 40% weight on an unsuitable method is false triangulation. Where suitability leaves fewer than four admissible central methods, run every admissible one and state the shortfall in the evidence disclosure; in the limit, proceed on ONE central estimate plus the growth-free floor, stated plainly. The determination is made and pre-registered in Phase 1, before any method produces a number.

### The coherence rule

No conclusion may travel outside the machinery. If judgment says one method deserves the weight, that judgment becomes the weighting — and the score, scenarios, horizon prices and buy price all inherit it together. Adjusting the buy price in prose while the score rests on a blend the analyst no longer believes is a side-channel and is prohibited.

### The sensitivity-concentration override

> **Name explicitly, for each method, the single input that moves it most when flexed 10%. If the SAME input dominates both GROUPS, the groups FAIL independence** — regardless of how many other dimensions they differ on. (Within a group, a shared dominant input is expected — that is what makes it a group.)

The tell is a suspiciously narrow spread: two groups sharing their dominant input will agree, and that agreement will be mistaken for triangulation. Print both groups' dominant inputs.

> **DCF-family exemption, and the certified response when the test fires (v26).** The test has now fired on three consecutive runs — TMUS, BSX and NVO — always for the same reason, and the reason is structural rather than company-specific: **any two groups discounted at the same rate will share that rate as their dominant input.** A rule that fires on every case it is applied to is measuring the method family, not the analysis. So:
>
> 1. **Run the test on the rate-neutral residual, not on the raw flex.** Hold the discount rate fixed and flex every *other* input; the dominant inputs of the two groups on that basis are what the test judges. Where those differ, the groups are independent and the memo says so.
> 2. **Where the raw test fires only on the shared rate, that is reported as a disclosure, not a failure** — one sentence in the valuation **In brief** naming the shared input, plus the certified response below.
> 3. **Certified response, in all cases where a shared input dominates both groups:** restate the locked range as **explicitly conditional on that input**, and widen the input's disclosed band to reach every named alternative estimate. Print the score at each end of that band. This is what the beta-sensitivity rule (§5) already does for β; it generalises to whatever the shared input turns out to be.
>
> **A genuine failure — two groups sharing a dominant input that is NOT the discount rate — remains a failure and still requires a third method from outside both groups.**

### Contracted-backlog adjustment

A DCF that expenses growth capex immediately while phasing in the revenue it purchases through a generic growth fade **double-penalises spending backed by signed contracts**: the cost is treated as certain and immediate, the revenue it buys as uncertain and generic. Where the two sit on opposite sides of the same investment, the model must not be skeptical on one side and literal on the other.

> **Where growth capex is deployed against contractually committed revenue** — remaining performance obligations, take-or-pay volumes, signed PPAs, a delivered order book — **the explicit forecast may model that revenue's conversion directly, on the disclosed schedule, instead of through the generic fade.** Three disciplines: (1) state the contracted share of forecast revenue and its source; (2) source the conversion timing from disclosure, not assumption — where the company gives no RPO conversion schedule, say so and use a stated estimate marked **E**; (3) the *uncontracted* remainder stays on the default fade. This is not a growth-company exemption: a shipyard's five-year order book and a utility's approved rate-base additions qualify on identical logic. **A signed contract is better evidence than a growth assumption — and only the signed part gets the benefit.**

Backlog quality still gets scrutiny: note cancellation and re-scoping terms, customer concentration inside the backlog, and whether the backlog figure is audited or a non-GAAP company disclosure. A backlog used to justify capex conversion appears in the memo with those caveats attached.

### The growth-free requirement

> **Whenever the thesis depends on a margin inflection, a growth acceleration, a turnaround or any improvement not yet fully in reported results, the analysis must ALSO run a method that makes no growth or improvement forecast at all.**

Qualifying: EPV (default), liquidation value, replacement cost, NAV, unit/capacity valuation.

### Run every admissible method — the count is what disclosure supports

The old rule fixed the central-estimate count at two. **FOUR is the minimum — four central methods in two independent groups of two, per "How many methods, and what the gate compares" four lines below, which governs** — and it is not the target: **run every Tier 1 method that passes the suitability gate and the independence test — typically four to six, two or three to a group.** *(P11.40, v69 — this read ~~Two is the minimum, not the target … typically two to five~~ four lines above the paragraph that says "Minimum four central methods, in two independent groups of two". Both numbers were live and the downstream machinery has a different denominator under each: measured on one constructed set, four methods in two groups give group averages 120.0 and 102.0 — a **17.6% spread, gate row 1, "Proceed"** — and a locked base of **111.00**; two methods, one per group, give 130.0 and 100.0 — a **30.0% spread, gate row 2, "identify the single assumption responsible; weight explicitly"** — and a locked base of **115.00**. Same evidence, **3.60% of locked base value apart and a different mandated action**, which is precisely the magnitude rule 213 calls dispersion wearing rigour's clothes and prices at $11.76 a share on the POOL pair. The four-method site governs: it is the one `memo.md`'s valuation block was rewritten against in v61 under P6.9, and the only one the group-average machinery — average within a group, then weight the two group averages — can execute. The two-method minimum is **superseded**. The shortfall clause is unchanged and is the honest exit: where suitability leaves fewer than four admissible methods, run every admissible one, group what can be grouped, and state the shortfall in the evidence disclosure.)* Each method is printed with its bear/base/bull, its rate, its dominant sensitivity, and an explicit weight; weights sum to one and are reasoned, not equal-by-default. **No blank scenario cells:** per-method bear/bull values are audit surface — never summarize them away to the group level. **Sensitivity flexes are written in plain words** — the input, the flex applied to it, and the resulting change in value (e.g. "cutting r by 10%, 10.3% → 9.3%, lifts value +17%") — never as bare percentages a reader could mistake for input levels. Three disciplines: (1) suitability and coherence override the count — never run an unsuitable method to reach a bigger number, and never pad with near-duplicates that share a driver, since agreement among correlated methods is false confirmation; (2) **the dispersion of the full set is itself reported evidence** — four independent lenses all landing below the price is a stronger statement than any one of them, and the memo says so in the valuation In brief; (3) where disclosure supports only one suitable method, one plus the growth-free floor is the honest answer, stated.

### How many methods, and what the gate compares

**Minimum four central methods, in two independent groups of two.** The two *groups* must pass the independence test against each other (value driver / rate source / terminal mechanism / dominant sensitivity — at least two of four). *Within* a group, rearrangements of the same variables are allowed and expected — owner-earnings DCF + FCFF DCF form one group; residual income + EVA on invested capital form another. **Average the two methods within each group, then weight the two group averages by suitability, with the rationale stated.** The spread gate, the disagreement machinery and the sensitivity-concentration override all run **between the two group averages**, never within a group.

| Thesis type | Locked methods | Growth-free method | Spread gate run between |
|---|---|---|---|
| No inflection — value already in reported results | 4 central methods in 2 independent groups of 2 | Not required | The two group averages |
| **Thesis rests on an inflection** | **4 central methods in 2 independent groups of 2** | **Required, as a separate run** | **The two group averages only** |

**The growth-free floor is NOT one of the four** — it remains a separate, gate-exempt requirement. Where the suitability gate leaves fewer than four admissible central methods, run every admissible one, group what can be grouped, and state the shortfall in the evidence disclosure — a padded method that fails suitability is worse than an honest count.

**Arsenal admissibility screen (built in the analysis; delivered as ONE italic line naming what was screened out and why — reader preference, standing):** one row per Tier 1 method — admissible / inadmissible / cross-check only — with the one-line reason (suitability gate, independence, missing disclosure). It makes "run every admissible method" auditable per company.

> **The growth-free method is exempt from the spread gate.** Its role is to be a *floor*, not a competing central estimate. For any genuine growth company EPV will land far below a DCF by construction — that is the method working, not a disagreement to be adjudicated. Running the gate against it fires on a spread the framework manufactured itself, and penalises a correct result.
>
> The growth-free method's outputs are: the **structural floor**, consumed by **rule 209's bear adequacy test** (one of its three references) and by **rule 213's closed defect list** (the row "the group contradicts the floor" — that group's base violates the EPV floor), one leg of the **bear-value reconciliation**, and one number the memo must print — **the share of base value not explained by zero-growth earning power**, as `1 − (growth-free value ÷ base value)`. That single figure is the most honest one-line statement of what owning the stock actually is.
>
> *(P11.41, v69 — this sentence and its restatement in rule 211 routed the floor to ~~Factor Q's survivability ladder~~, a consumer that does not exist. `scoring.md` §4 defines that ladder as four tests plus one override, class = the worst tier any test assigns, `Q_final = min(computed Q, class cap)`, and its four tests are Leverage, Coverage, Maturity funding and Cash generation — **not one of them takes a per-share value**. Because the class is the WORST tier any test assigns, the mistake could only move Q DOWNWARD: a leg reading this line and assigning tier C on a base value below the floor moves the cap from 8.0 to 5.5, **2.5 points of Q and 0.75 of the Investment Opportunity Score**, against a leg reading the ladder's closed four and assigning nothing. That is the same unit `scoring.md` prices for P9.60, one mis-assigned test at 4.5 of Q. The floor's real consumers are rule 209's adequacy test, inside Factor E, and rule 213's defect list — both named above. The corpus reinforced the phantom at `scoring.md` §2's "the survivability floor", corrected in the same release, and contradicted it at that same section's close, "never a survivability or structural floor". The routing to the ladder is **superseded** at both sites.)*

### Depreciation must be modelled from the capital schedule where capital intensity is inflecting (v17)

A flat depreciation-to-revenue ratio is harmless for a steady business and badly wrong for one whose capital spending is tripling: it under-states the non-cash charge for years and then over-states it, and it decouples the forecast from the capital the model is already spending. **Where capital intensity moves by more than roughly half across the explicit forecast, derive depreciation mechanically instead:**

> **D&A in year t = the mean of total capital additions (cash capex + finance-lease right-of-use additions) over the preceding L years, plus separately-stated intangible amortisation** — where L is the disclosed or stated blended useful life.

Two things this buys. It ties depreciation to the same capital path the cash-flow line already deducts, so a capex assumption cannot be optimistic in one place and forgotten in another. And it is **checkable against the guidance bridge**: on the MSFT run, an L of 7 years against the company's stated six-year server life plus longer-lived shells produced an FY-1 figure of $38.6bn against a guidance-implied $39.5bn, a 2% miss, which validated both the life assumption and the capital path. Where the two disagree by more than ~10%, one of them is wrong and the memo says which.

### Assumed investment schedules in incremental-return methods

Any method that values returns on future invested capital (incremental-ROIC, EVA-style, project pipelines) consumes a **multi-year investment schedule** — and beyond the guided year, that schedule is the analyst's invention. Rules: (1) every unguided year of the schedule is marked **E** in the memo table, and the split between guided and assumed capital is stated as a percentage; (2) the method's sensitivity run flexes the *schedule*, not only the return assumption — halving and doubling the post-guidance capital deployment; (3) where such a method carries half or more of the central-estimate weight, the memo's In brief for the valuation section names the schedule as a candidate for the most-likely-wrong number. A fade of returns toward the cost of capital is likewise an assumption, not a law — state the fade rate and what evidence, if any, supports it.

### The disagreement gate

Spread = `(max − min) ÷ min` between **the two group-average** base values (per-method values are printed beside the averages); where a test method is added, also name which group it sides with and why.

| Spread | Required action |
|---|---|
| <20% | Proceed; state the midpoint reasoning |
| 20–35% | Identify the single assumption responsible; state which method better fits the economics; weight explicitly with a stated rationale |
| **>35%** | **Run an additional Tier 1 method, outside both groups, as a test of the disputed input** (below). Weight the two group averages explicitly; state the shift numerically |

Earlier versions capped a confidence level here. Confidence levels are gone; the raw spread is reported directly per SKILL.md, and the reader draws their own conclusion from a number rather than a letter.

> ### 213. Group weights are ANCHORED — the 25/50/25 discipline applied to the one large judgment still left free (v34)
>
> **This was the single largest dispersing input in the v33 acceptance test.** Two blind agents on the same company hit the same >107% spread, named the same disputed assumption, and then weighted the groups **40/60** and **55/45** — both defensible readings of "weight explicitly with a stated rationale." That judgment alone carried roughly **10–11 percentage points of a 14.3% base-IV gap**; at a common 50/50 the two bases land about **3.6%** apart. The v32 pair's valuations "agreed to 0.05%" because nothing then licensed asymmetric weights. Freedom here is not rigour, it is dispersion wearing rigour's clothes.
>
> **The rule:**
>
> 1. **Weights start at 50/50.** Always. This is the prior, exactly as 25/50/25 is the probability prior.
> 2. **Deviation moves in 5pp increments**, and **each increment cites one named structural defect** in the group being weighted down, drawn from the closed list below. No defect, no move.
>    - **ONE defect licenses exactly ONE 5pp increment (v37 / C17, entry #13).** A defect's *severity* never compels a second step — a floor breach of 20% and one of 2% are both worth one increment, and the size goes in the citation, not in the weighting. Two increments require two distinct defects from the list.
>    - **A defect is cited only against the group that exhibits it**, never against both. 
>    - *The POOL pair split 60/40 against 55/45 on exactly these two silences: one leg cited two defects and the other one, and the second leg noted that a reader could argue its floor breach justified the cap — "worth +0.2 of F1". The weighting judgment was worth $11.76 a share on one leg and $4.08 on the other, and at 50/50 the two legs' base values were 3.6% apart against 8.5% at their chosen weights. Rule 213 is the amplifier in every pair so far; it is now fully determined.*
> 3. **Hard cap 60/40 either way.** A group whose defects justify more than a 60/40 penalty is not a defective group, it is an inadmissible method — remove it and say so.
> 4. **The 50/50 base value prints beside the chosen weights, every time**, so the reader sees what the judgment cost.
>
> **The closed defect list — nothing outside it, and each requires the figure:**
>
> | Defect | Threshold |
> |---|---|
> | Terminal value is too much of the method | TV share **> 75%** of that group's value |
> | ~~The discount rate rests on a broken regression~~ | ~~β-blend **R² < 0.10**~~ **— ROW DELETED v40 / rule 202d: R² is a property of a REGRESSION and the β-blend is not one. A low R² licenses no increment.** |
> | The group contradicts the floor | that group's base **violates the EPV floor** |
> | Year-1 is not anchored to a measured record | year-1 **not** tied to guided cash figures with a measured 8-guide record |
>
> **The test method (below) still moves the weighting — but it moves it under this rule**, in 5pp increments against a named defect, not to an arbitrary landing point. A test method that identifies no listed defect moves nothing and says so.

### The test method is a test, not a vote

A test method chosen to "confirm which group is more credible" is majority voting, and a vote is only evidence if the voters are independent. A third method sharing a driver or dominant input with either of the first two will agree with it by construction and tell you nothing while feeling like corroboration. That is how sell-side triangulation gets built.

> **Name the single assumption on which the two method groups disagree. Select a Tier 1 test method whose *dominant sensitivity is that assumption* and whose evidence base is used by neither group.**
>
> **A test method sharing a dominant sensitivity input with either group is inadmissible.**
>
> The test method never sets the locked value by averaging. It moves the explicit weighting between the two groups, and **the shift is stated numerically** — "the test method moved the group weighting from 50/50 to 60/40 in favour of X, changing the base from A to B." *(P6.17, corrected v61: this example read **70/30**, beyond rule 213's **hard cap of 60/40 either way** — `constants.GROUP_W_CAP = (0.60, 0.40)`, which `f1_engine` reads directly. A leg copying the example produced a weighting the engine refuses; the 70/30 figure is **superseded**. 213 also moves the weighting in 5pp increments against a named defect, never to an arbitrary landing point.)*
>
> **Where no admissible test method can be sourced — because the evidence it needs is not disclosed — say so explicitly and name the missing disclosure.** That statement is more informative than a number, and it is the correct reason for a reader to act less aggressively.

#### The order-book test — the certified pattern where the dispute is the return on new capital (v17)

The most common >35% spread on a company mid-build is not about growth or margin: it is that the cash-flow group's terminal implies one return on newly deployed capital and the accounting-return group assumes another. Both are assumptions. **Where the company discloses a contracted order book and its recognition schedule, the marginal return can be computed rather than assumed, from an evidence base neither group touches:**

> **Marginal return on new capital = (contracted revenue recognisable in the next twelve months × the disclosed or guided segment operating margin × (1 − cash tax rate)) ÷ (total capital deployed over the build window, less maintenance capital at the pre-build intensity).**

Every input is a disclosure: remaining performance obligation and its twelve-month percentage from the revenue note; the margin from segment reporting or the company's own guide; capital from the cash-flow statement plus the lease note; maintenance intensity from the capital-to-sales ratio of the last pre-build years. It is independent on value driver (a signed order book, not a forecast), on terminal mechanism (a finite run-off, not a perpetuity), and on dominant sensitivity (the realised margin on contracted revenue). **Measured case → `evidence.md#order-book` (it moved the group weighting 50/50 → 40/60 and the base by $10.57 a share).**

> **Scope-matching is the trap, and it bites in the flattering-to-the-bear direction (v18).** The denominator is the capital deployed for **all** incremental output; the numerator must therefore be **all** the incremental revenue that capital serves — not only the contracted slice. Charging the entire growth programme against the order book alone silently assumes the fleet earns nothing outside its signed contracts, which is false for any business with consumption, renewal or spot revenue on the same assets.
>
> **State the contracted share explicitly** — contracted twelve-month revenue ÷ the relevant segment's annualised revenue — and either gross the numerator up to the full revenue base **or** charge only that share of the capital. Measured case → `evidence.md#scope-matching` (unmatched 16.6% vs scope-matched 22.0%; the unmatched number ran, worth >$20 a share).

Three disciplines. State the **counterparty concentration** inside the order book, because a book dominated by one customer is a different asset and the memo must say so. Mark the run-off schedule beyond the disclosed twelve-month figure **E**. And do not let the test become a third vote: it moves the weighting between the two groups, with the shift stated numerically, and never averages into the locked value.

---

## 5. Discount-Rate Build-Up

Never reverse-engineer `r` to hit a valuation. Show this table in every memo containing a forecast.

| Component | Value | Basis |
|---|---:|---|
| Risk-free rate | x.x% | 10-year government yield **in the currency of the cash flows**; country and date stated |
| × Beta | x.xx | Named provider, index and window (e.g. 5-yr monthly vs MSCI World). State the figure used where sources disagree materially |
| × Equity risk premium | x.x% | Named source and most recent published vintage |
| = Systematic risk premium | x.x% | β × ERP |
| + Country risk premium | x.x% | Revenue-weighted; 0 for pure developed-market revenue. **Field `country_risk_premium`** — pinned to Damodaran's `datafile/ctryprem.html` in `sources.REGISTRY` (P11.26, v69; the row is named by its field key so this printed table and `sources.KE_BUILD_UP` agree by string and not by inference) |
| + Size premium | x.x% | Micro <$300M market cap +2.0%; small $300M–$2B +1.0%; zero above $2B. Bucket assessed at Phase 0 as an entity-level profile fact, disclosed |
| + Illiquidity premium | x.x% | **Separate condition, any size, additive:** trailing-3-mo median daily dollar volume <$5M or free float <20% of shares outstanding → +3.0% |
| **= Cost of equity** | **x.x%** | |
| After-tax cost of debt / weight | x.x% / xx% | Only where WACC is the correct rate |
| **= Discount rate applied** | **x.x%** | State: cost of equity or WACC |

> **Every printed row of this table is served by a pinned field EXCEPT the illiquidity premium, and that exception is stated here rather than left to be discovered (P11.56, v69, OPEN).** Its two triggers — a trailing-three-month median daily dollar volume and a free float — are served by **no registry row at all**: the pinned ten-year series carries closes and no volume, and float appears only inside a route-(a) short-interest reading. The row fires a flat **+3.0%** on the cost of equity, which reprices every DCF cell and both exit ladders, so the gap is material and it is **REGISTERED, NOT RESOLVED** — choosing a volume feed and a float provider is a pin decision, and rule 220 makes a pin a release with a CHANGELOG line and a C1 entry, never a side effect of a neighbouring fix. `sources.KE_BUILD_UP` declares the row `KE_UNPINNED` with its reason, so C9 can see it. **A run that must print this row states which reading it applied and that neither input is pinned.**

### Idiosyncratic risk is modelled, never discounted

> **The discount rate carries systematic risk only.**

Earlier versions used a closed menu of additive company-specific premiums — single-product dependence, governance, litigation, concentration, key-person risk. That was wrong on two counts. It imported a *private-company* technique into listed-equity valuation, where an observable beta exists. And the risks it priced are idiosyncratic and therefore diversifiable, and diversifiable risk is not compensated. The menu also produced a rate with no audit trail: a build-up can land near a defensible CAPM figure by coincidence and nothing in the process would catch it when it does not.

Every risk the menu used to price now goes into **the cash flows or the scenario probabilities**, and the memo says which. Concretely:

| Risk | Where it goes now |
|---|---|
| Single-product or single-customer dependence | Bear-case revenue path; bear probability |
| Supplier or licensor dependence | Bear-case gross margin |
| Litigation, regulatory or appropriation exposure | Scenario probabilities; a dated thesis-breaker |
| Governance, dual-class, contested control | the memo's **unscored** governance section (no factor since v18) |
| Key-person risk | **Factor Q's moat and terminal-risk read**; a named secondary risk in the thesis paragraph |
| Going-concern or covenant risk | Bear cash flows; Factor Q survivability |

This is not softer than the menu. It is harder, because a risk routed into the cash flows has to be quantified, whereas +0.5% could be asserted.

*(P11.43, v69 — the key-person row read ~~Factor 5~~, a numbered factor that has not existed since v33 dissolved M and S; the score is `0.70E + 0.30Q` on two scored factors. **This table's entire purpose is that every risk removed from the discount rate lands somewhere**, and this one landed nowhere — the one row of it that named no reachable destination. Factor Q is where it lands: `scoring.md` §4 makes Q "the framework's single home for can this company be structurally hurt", and the row below it already routes going-concern risk to Q's survivability limb. The dissolved destination is **superseded**, here and at §6's perpetual-moat sentence, which cited the same absent factor.)*

**The beta is a 50/50 blend of the company's own regression and a published industry leg.** Peers no longer feed the discount rate in any way — they are retained only for the fundamental cross-check (`research.md` §1). Build both legs, then blend:

1. **Own leg.** The subject's own raw regression beta on the longest stable window (5-yr), with its R² printed. **A LOW R² IS NOT A DROPOUT TRIGGER — rule 202d names the four STRUCTURAL failures exhaustively and forbids adding a fit statistic to them.** The own leg **drops out** — industry leg only, reason stated — where the history cannot carry it: index weight above ~2% or market cap **CHANGED — up OR down — by more than ~3×** inside the window (see the fundamental-beta override below; *P6.12, corrected v61: this limb read “market cap **up** more than ~3×”, which is **superseded** — the override's own statement two subsections below and rule 202c both say **changed**, and the one-word difference already split an acceptance pair: β 1.20 against 1.45, Ke 107bp, WACC 100bp*), listing under ~3 years, a transformative merger or structural break inside the window, or a plainly broken regression.
2. **Industry leg.** The published unlevered beta for the company's **primary revenue segment** from a named, dated industry-beta source (Damodaran's most recent annual industry-beta table, or the equivalent from a connected terminal), computed across the full industry rather than a hand-picked peer set. Two or more industries with materially different betas → revenue-weight the segment betas. Relever to the company's own capital structure — βL = βU × (1 + (1 − t) × D/E), a no-op for net-cash names — stating the tax convention and the D/E basis used.
3. **β = 0.5 × own + 0.5 × industry leg.** Where the own leg drops out, β = the industry leg alone. Regression betas across all windows are printed as disclosure beside the blend.
3b. **TWO industry-beta sources, and the WEIGHTING BASIS of each is named (v27; cut from three, v61 / P6.6).** One industry table is a single point of failure on the input that most often decides the verdict — it was worth **4.3 points of Investment Opportunity Score** on NVO and 2.8 points of F1 on TMUS. Two sources, constructed differently — and this is exactly how `sources.COMPOSITES` composes `beta_industry`, from `["beta_industry", "beta_industry_ff"]`:

| Source | Construction | Route |
|---|---|---|
| **Damodaran** *Betas by Sector*, dated vintage | **Equal-weighted average of individual firm regressions** across the whole sector universe — 228 firms for US pharma, most of them small | `macro.damodaran_betas(regex)` |
| **Fama-French 49-industry portfolio** | **A regression on one portfolio**, published both **value-weighted and equal-weighted**, daily from 1926, from CRSP | `macro.ff_industry_beta(name, years, as_of)` — **`as_of` is REQUIRED and is the regression's ONLY upper bound (v67 / P10.23)** |
| ~~**Named peer set**~~ | ~~**Median and value-weighted mean of a handful of large listed comparables' provider betas**~~ | ~~`macro.peer_betas([...])` from Alpha Vantage `COMPANY_OVERVIEW`~~ **— ROW DELETED v61 / P6.6.** This section's own opening sentence, eight lines above, already says *“Peers no longer feed the discount rate in any way”*; the registry composes `beta_industry` from two legs; and the leg ran on `COMPANY_OVERVIEW`, which **rule 202 makes POST-LOCK** (*“Neither is made before the lock, for any reason, including the beta”*), so the third source was unreachable at the moment the industry composite is built. Peers are retained for the fundamental cross-check only (`research.md` §1) |

> **The weighting basis is not a detail — it is usually the largest single disagreement between sources.** Measured on US pharma, 2026-08-27, identical 5-year daily window: **value-weighted 0.528 (R² 0.303) against equal-weighted 1.129.** A 0.60 spread from construction alone. Damodaran's table sits near the equal-weighted end **by construction**, because it averages firm-level regressions across a universe whose count is dominated by small caps.
>
> **Therefore: for a large-cap subject, the value-weighted industry beta is the apposite estimate and the equal-weighted one is the disclosure.** For a small- or mid-cap subject the ordering reverses. **State which basis was used and why, every time.** Where the two sources disagree by more than ~0.3, the memo prints **both** with their construction and treats the range as the discount-rate judgment — never a silent average. *(P6.6, v61: read “the three sources … prints all of them”.)*
>
> **AND THE WINDOW'S UPPER BOUND IS `as_of`, NAMED HERE BECAUSE IT IS A RULE OBJECT AND NOT AN IMPLEMENTATION DETAIL (v67 / P10.23).** This row cited the call with its two leading arguments only, and the function's as-of control was named **nowhere in `SKILL.md` or `references/`**, so a leg following the rulebook literally could not anchor the regression: the window ended at the last date in whatever Kenneth French zip happened to be on the box, and a backtest regressed post-T₀ returns into the input that reprices every scenario. **Damodaran's leg is a dated TABLE and `backtesting.md` §1 re-anchors it as a vintage; this leg is a REGRESSION COMPUTED HERE, so it has no vintage to fall back on — its bound is T₀ and only the caller can state it.** Measured on a French cache carrying a beta break at T₀ 2023-06-30: the call as the rulebook used to name it ended 2026-06-30 and returned **1.278**, and the same call bounded at T₀ returned **0.601** — 0.68 of beta, against the 0.60 construction spread this section already calls the largest single disagreement between sources and prices at about **2 points of Investment Opportunity Score**. `macro.treasury_10y(as_of)` was given its required as-of in v61 (P4.3) *because* every backtest's discount rate is built from the 10-year of its own day; the second leg of the same discount rate simply was never looked at.
>
> ~~**Source 3 is rationed — see the quota rule in `data-sources.md` §8c.** … the peer leg is **1 call by default (the subject alone)**, escalating to at most 5 total …~~ **SUPERSEDED v61 / P6.6: source 3 is deleted, so no beta leg spends Alpha Vantage quota at all.** Sources 1 and 2 remain free public files. `data-sources.md` §8c's budget table is corrected at the same site; what still spends quota there is rule 200b's mandatory `EARNINGS_ESTIMATES` call and rule 202's **post-lock** `COMPANY_OVERVIEW` corroboration.
>
> **Alpha Vantage is reinstated for `COMPANY_OVERVIEW` only (v27) — and that call is POST-LOCK on every route (rules 202 and 220; v61 / P6.4).** v16 struck it because the *time-series* endpoints are premium-gated; `COMPANY_OVERVIEW` is not, and it returns `Beta` and `MarketCapitalization` per ticker in one small call. It is a per-company beta **corroboration** provider read after the lock, not a price source and **not a pre-lock beta leg** — the response carries `MarketCapitalization`, `PERatio` and `AnalystTargetPrice`, so a pre-lock read anchors the lock. On NVO it returned **0.349** against Capital IQ's **0.35** — the second-provider corroboration that the run recorded as its largest evidence gap, obtained in one call.

4. **Cross-provider averaging.** Where a second terminal is connected (see `data-sources.md` §10), take the own-regression and industry legs from both providers, average, and name both. One provider → use it alone and say so. A single-provider beta with a second terminal recorded as open is a PAUSE condition, not a fallback.

**The sensitivity band is ±0.15 around the blended beta** — the typical spread across published industry-beta sources for the same industry. Where two providers' industry legs differ by more than ±0.15, widen the band to cover the provider spread. **The band must also span any other named, sourced, defensible estimate of the subject's beta that falls outside it — in particular the company's own regression beta under the mega-cap override (v20). The spanning set is the estimates KNOWN AT LOCK (v36, tabletop-1): a post-lock corroboration figure (the rule-202 provider line) outside the band never widens it retroactively — it prints BESIDE the band with the gap stated.** A ±0.15 band that excludes a figure the memo itself prints as disclosure is not a plausible range; it is a range that has quietly ruled out the most obvious alternative. Widen it to reach that estimate and print the base value and implied score at that end too. **The locked beta does not move — only the disclosed range does.** *(Measured case → `evidence.md#beta-band`: a band of 1.15–1.45 excluding the own 5-yr monthly regression of 1.09 printed two lines below it — worth $57 a share.)* Short-window betas and adjusted variants are cross-checks: printed beside the blend, never band ends. **Where no published industry beta exists for the segment, do not substitute a degraded source: PAUSE and ask** (the no-degraded-fallback rule in `research.md`).

### Fundamental (bottom-up) beta for mega-caps

Where the company's weight in its benchmark index exceeds **~2%**, or its market cap has changed by more than **~3×** inside the regression window, the own-regression beta is deemed unrepresentative. Build the beta bottom-up instead: start from the published industry unlevered beta for the primary revenue segment (named and dated), revenue-weight across segments where they differ materially, and relever to the company's own capital structure. This **replaces both legs** of the standard blend; the regression betas across all windows are printed beside it as disclosure only. **Cross-check:** the market-implied beta from the reverse DCF is printed alongside post-lock, and where the fundamental and implied betas differ by more than 0.3, the memo states the residual as the discount-rate judgment handed to the reader — the locked value never moves because of the comparison. The band is ±0.15 around the fundamental beta, **widened to reach BOTH industry sources in 3b and the own regression** *(P6.6, v61: read “every one of the three industry sources”)* — a band that excludes a source the memo itself cites is not a band.

> **202c (v35) — the stack's PRECEDENCE ORDER, on every route.** The first pair to fire the override on one leg only (WDC, entry #11) split β 1.20 vs 1.45 — Ke 107bp, WACC 100bp — on nearly identical raw estimates (own 5-yr daily 1.66/1.646; FF49 Hardw VW 1.18 both; Damodaran C/P 1.32/1.35), because nothing ordered the override against 202a's own-leg mandate and §5.1's dropout clause. The order:
>
> 1. **The override's two triggers (index weight > ~2%; market cap changed > ~3× inside the window) are assessed at Phase 0b on EVERY route** as entity-level profile facts. On route (c) the cap check is computed in code from the certified series × shares and **prints the ratio only, never a level** — wall-conformant by construction (the missing route-(c) form is why one WDC leg never ran the check).
> 2. **A fired trigger → the fundamental bottom-up build governs, replacing both legs, on route (c) exactly as on route (a).** Rule 202a's own-leg mandate yields to it and the paper says so. §5.1's dropout limbs (structural break, short listing, broken regression) are subsumed: they drop the own leg; the override replaces the whole blend.
> 3. **No trigger → 202a's 50/50 blend**, unchanged.
> 4. **The industry composite — wherever it is used** (the override's build or the blend's industry leg) — **= the MEAN of the named sources' apposite-basis figures (VW for a large cap, per 3b), each relevered per 202b.** Never a silent lean toward one source: the WDC legs' 1.20-vs-1.25 residual was exactly an unwritten combination step. Where the sources disagree by more than ~0.3, 3b's print-all-and-treat-the-range-as-the-judgment rule governs instead.
>    - **"Each relevered per 202b" is UNSATISFIABLE for a Fama-French portfolio, and the treatment is now named (v37 / C9, entry #13).** French publishes a **levered** 49-industry portfolio beta and no industry D/E, so there is nothing to unlever it with. **Take the FF figure AS PUBLISHED; relever only the sources that publish an unlevered beta with a stated capital structure (Damodaran).** State that the composite mixes one relevered and one as-published figure. *The POOL legs split here — one unlevered the FF portfolio at Damodaran's D/E and relevered it (0.7200 → 0.6832, composite 0.8127), the other took it as published (composite 0.8336), citing the WDC precedent embedded in the engine's own selftest. Both flagged it. Worth 0.02 of beta on POOL; on a levered industry, far more.* `f1_engine.beta_blend`'s docstring carries the same sentence so the code and the prose cannot drift.
> 5. **Wherever the override fires, the disclosed band spans every printed own-regression figure** (both WDC legs already did this), and **a trigger fired by an UPWARD >3× move is recorded beside register row H4 as its mirror case** — on WDC the override *lowered* the discount rate against own regressions of 1.65–2.22, H4's known worst case pointed the other way.
>
> **The override's own failure mode, named (v27).** This rule fires precisely when a company is large, or when its market cap has swung — and a >3× swing with a benchmark-relative drawdown worse than −50% is the signature of a stock that **decoupled from the index**, which is the case where its own regression is most informative, not least. Hypothesis **H4** in the run-log register tracks it. Until it resolves, the mitigation is 3b: **two** industry sources with their weighting basis named *(P6.6, v61: read “three”)*, so the override cannot rest on one equal-weighted table. The two triggers are entity-level profile facts assessed at Phase 0 (index weight from the index provider's factsheet; the ~3× check from the regression panel already retrieved for beta), disclosed under the incidental-exposure line — they classify the company, they never anchor the valuation.

**Beta sourcing.** Name the provider, index and window for every regression figure and the source and vintage for the industry table; where estimates diverge materially, say so and state which was used. **A single stated, sourced beta with a visible audit trail is the point** — not precision about the true beta, which is unobservable.

### Beta sensitivity is mandatory, because the score is sensitive to it

The regression beta is an estimate twice over: defensible window/frequency choices alone span ~0.3 of beta for the same stock on the same day, and a single 5-yr monthly regression carries a 95% confidence interval wider than ±0.3. That range is not cosmetic.

> **Print the base intrinsic value at both ends of the ±0.15 band, and state the Investment Opportunity Score each implies.**
>
> **Discount-rate disclosure line (mandatory beside the band):** also print the base value and implied score at the **market-implied discount rate from the reverse DCF**, so the reader sees the CAPM world and the market's world side by side. The locked value never moves.
>
> **Industry-beta sourcing:** `beta_industry` and `erp` both pin to `damodaran` and are FETCHED LIVE from the Stern pages every run (`macro.damodaran_betas(regex)` · `macro.damodaran_erp()`); **where the fetch does not answer, `sources.failed('beta_industry')` / `sources.failed('erp')` raises and the run STOPS.** Where the fetch succeeds and only the industry ASSIGNMENT is ambiguous, print both candidate industries with their unlevered betas, choose by the GICS→Damodaran mapping, and disclose the choice as the discount-rate judgment. *(P9.59, corrected v67: this line read “keep Damodaran's `indname.xls`, `betas.xls` and `ctryprem.xls` in a connected folder and stage them for the subject's industry assignment (WebFetch cannot parse the .xls). **Where unavailable**, …” — a staged local copy standing in for a pinned live fetch on two fields that build the discount rate, which is the runtime failover rule 220 forbids, and **superseded** here. It carried a download date and **no maximum age** — unlike every other vintage rule in this file, three paragraphs below: "ERP from the most recent published vintage — monthly where the source publishes monthly" — so a two-year-old `betas.xls` satisfied it in full; and **route (c) cannot reach a connected folder at all**, so the same sentence silently gave the two routes different sources for a pinned field. **If a staged copy is wanted it is a PIN: a `damodaran_local` provider row in `sources.REGISTRY` with an explicit maximum age, changed in a release with a CHANGELOG line and a C1 entry — never a decision a run makes about itself while it is running.** `data-sources.md` §3 row 11 carried the same instruction and is corrected at that site.)*

Measured on a real case, a wide beta range moved the base value by roughly 60% and the overall score by more than a point — enough to carry a verdict from HOLD into BUY territory. The effect is amplified by the warranted-multiple bridge in SKILL.md, because the discount rate propagates into the six-month horizon price as well as into intrinsic value. Where the implied-score range spans more than ~0.4, **state in one sentence which end of it the verdict depends on.** This is disclosure, not hedging: the point estimate remains the locked value and the range sits beside it.

**ERP/rf pairing rule.** The ERP and the risk-free rate are taken from the **same provider's convention**, named and dated, never mixed: an implied ERP (e.g. Damodaran's) pairs with the **spot** government yield; a recommended ERP published against a **normalized** risk-free rate (e.g. Kroll's) pairs with that normalized rate. Mixing conventions double-counts or under-counts risk by construction.

**Input vintage.** Risk-free rate as of the analysis date. ERP from the most recent published vintage — monthly where the source publishes monthly, not the January annual edition carried through the year. State the date of each input beside it.

---

## 6. Terminal-Value Discipline

Terminal value usually drives 60–85% of a DCF. Constrain it.

- **State terminal value as a percentage of total value.** Above 75%, flag it and run a non-DCF cross-check.
- **Terminal growth `g` may not exceed the risk-free rate** used in the build-up. State the cap and the actual `g`.
- **Reinvestment must be consistent with growth:** `terminal reinvestment rate = g ÷ terminal ROIC`. Show the line.
- **Excess returns must fade.** Terminal ROIC above WACC claims a moat in perpetuity. Either fade ROIC toward WACC across the explicit forecast, or make the perpetual-moat argument in one named sentence tied to **Factor Q's moat read** *(P11.43, v69: read ~~tied to Factor 5~~, **superseded** — long-run competitive relevance is Factor Q, per `scoring.md` §4 and §7's routing map; the same dissolved factor was cited by §5's key-person row)*.

### Terminal margin — anchored to management's own longest-dated target

The terminal margin is the highest-leverage free parameter in an operating-company DCF, and it hides because it is expressed in units nobody sanity-checks.

> **Rule 1 — bridge it and print it.** State the terminal margin in the model's own units AND the headline margin it implies, bridged through SBC, maintenance capex, cash tax and real depreciation. Both appear in the memo.
>
> **Rule 2 — management's longest-dated public margin target is the CEILING for the base case.** A base case may not out-forecast the company's own best case. Exceeding it requires a named structural argument — a disclosed mix shift, a contracted price step-up, a peer already operating there on comparable economics — not optimism about execution.
>
> **Sourcing the ceiling (v35): the target document is a NAMED REQUISITION OBJECT on both routes.** Route (a) reads the investor-day / capital-markets-day materials in the terminal's transcript archive; **route (c) fetches the investor-day 8-K and its exhibits via `edgar.py` — the document lives in the filing stream and a transcript-only pull will miss it** (on the WDC pair one route read a ">40%" target the other never surfaced, and the two terminals anchored to different ceilings — entry #11). Where the search returns nothing, the line reads **"no long-dated target disclosed — ceiling n/a"**, printed, never silently unanchored. **State the target's unit basis (GAAP / non-GAAP) and bridge it to the model's unit** — the bridge constant printed once with its components and recomputed where SBC intensity changes (both WDC legs invented this constant independently; it is now required).
>
> **Rule 3 — the bear terminal margin may not fall below the level already demonstrated in reported results.** A bear case is "the improvement stalls," not "the improvement never happened." Where a company has printed a margin, that print is the bear floor unless a named mechanism reverses it.
>
> **Rule 4 — state where the base sits between the trailing actual and management's target. The FORM of that statement is set by the sign of `(target − trailing)` and is not a drafting choice (v64 / P8.68):**
>
> - **`target > trailing`, an expansion is guided → as a PERCENTAGE OF THE GAP CLOSED**, `n = (base − trailing) ÷ (target − trailing)`.
> - **`target < trailing`, rule 218(ii)'s giveback branch → in PERCENTAGE POINTS: “x.xpp of the y.ypp giveback to the target absorbed”**, `y.y = trailing − target`, `x.x = trailing − base`. The percentage form reads **`n/a (no expansion guided)`** here and is not printed.
> - **`target = trailing` → `n/a (no expansion guided)`.** There is no gap to take a fraction of.
>
> *(v64 / P8.68: Rule 4 said ~~as a percentage of the gap closed~~ with no branch, and `memo.md`'s mandatory terminal-margin line delivers it. That denominator is **≤ 0 across the whole giveback branch and exactly zero at its entry boundary**: base 10.0% / trailing 12.0% / target 10.5% printed “133% of the guided expansion assumed achieved and held” on a run modelling a contraction, and `target = trailing` was a ZeroDivisionError in a delivered sentence. Only the printed statistic is repaired here. **Whether the corridor should be able to order the base terminal margin below the bear at all is P8.67 — jointly unsatisfiable with Rules 2 and 3 in that shape, OWNER'S CALL, deliberately OPEN** — so a run that meets it reports it and does not re-derive the corridor.)*

---

## 7. Enterprise → Equity Bridge

| Item | Value | Note |
|---|---:|---|
| Enterprise value | | |
| − Gross debt | | Include finance leases |
| − Capitalized operating leases | | State the treatment chosen |
| − Underfunded pension / OPEB | | Net of tax |
| − Preferred equity | | At liquidation or market value; state which |
| − Non-controlling interests | | Economically defensible value, not book |
| − Contingent consideration / earnouts | | |
| − **Committed consideration on announced but unclosed acquisitions** | | Cash already contractually spoken for is not available cash |
| + Cash and equivalents | | Distinguish trapped or foreign cash |
| + Non-operating assets | | Equity stakes, excess real estate, NOLs at PV |
| **= Equity value** | | |
| ÷ Diluted shares | | Treasury-stock method on ITM options and warrants |
| **= Value per share** | | |

**Committed-cash rule.** Cash committed to an announced, unclosed acquisition is deducted here AND is not counted toward survivability in Factor Q. Report net cash both pre-close and pro-forma.

**Announced-but-unclosed financing rule — the symmetric case.** Proceeds from an announced but unclosed equity raise, ATM programme or debt issuance are **excluded** from net non-operating assets, and the corresponding new shares are excluded from the count, until closing is confirmed in a filing. Including planned cash at full value while the market already prices the dilution is inconsistent in the flattering direction. Report both states — as-is and pro-forma for the announced financing — and value on as-is. Where a tranche has verifiably closed (an 8-K, a completed underwriting), include that tranche only.

**Lease consistency rule.** State whether operating leases are capitalized as debt, and apply it consistently to the company, its peers and its historical multiples.

**Currency.** Model in the currency of the cash flows and discount at that currency's risk-free rate. Convert the final per-share value at spot, state the rate and its date, and state that spot FX is assumed flat. Applied identically across every name in a comparison.

---

## 8. Per-Method Traps and the EPV Add-Back Audit

- **DDM** breaks where payout is discretionary or the company buys back stock instead. Use FCFE and treat buybacks as distributions.
- **Residual income** is highly sensitive to book-value quality. Adjust for goodwill from overpriced acquisitions; state tangible vs reported.
- **SOTP** always states the holdco discount with its rationale and look-through tax on unrealized gains.
- **EV/Sales and EV/Gross Profit** are never a locked method unless the target multiple derives from a steady-state margin and cost of capital.
- **Warranted multiple** must be shown as a formula with named inputs — and is rarely independent of a DCF, since it is the terminal-value formula rearranged. Using it as the "third method" against a DCF is the classic inadmissible vote.
- **CBCV** requires honest retention curves. **Where the company discloses no cohort retention data, CBCV is inadmissible** — an assumed churn rate converts it into the DCF with extra steps and a false claim of independence. Say the disclosure is missing rather than manufacturing the curve.
- **Residual-income persistence ω is PINNED (v35): 0.85, unless a named argument moves it — the move and its evidence printed, and any per-scenario variation is itself the named argument, not a default.** ω appears in no rule before this line and `backtesting.md` lists it among the framework's free knobs; the WDC pair ran 0.75/0.85/0.90-by-scenario against 0.85-flat — 18% of the RI method from an unpinned constant (entry #11).
- **Residual income breaks on retained cash that the model does not invest (v17).** RI charges the cost of equity against opening book equity every year. If the payout path returns less than the company earns and the model gives the retained cash no return, book compounds while income does not, the equity charge inflates, and RI is crushed by a modelling artefact rather than by economics. On the MSFT run this alone produced a 76.6% group spread that fell to 52.8% once corrected. **Fix at the specification, never by tuning persistence: set payout = net income − net investment in operating capital (capital expenditure plus finance-lease additions, less depreciation), so book grows only by what is genuinely reinvested in the business.** The alternative — credit the retained balance with an interest yield — is permitted if stated, but it imports a second assumption to fix the first.
- **EPV** requires genuinely normalized EBIT. A peak-cycle year defeats the purpose. Normalize any expense line that swings with the share price — payroll taxes on SBC, social charges — since a falling stock creates a credit that flatters trailing operating income.

### EPV add-back audit — required whenever growth spend is added back

EPV's authority comes from making no growth forecast. That is forfeited if the analyst simply asserts how much spending would disappear at zero growth. Build the add-back as a table, one line per item:

| Add-back | Amount | Source | Disclosed or estimated? | Revenue base at risk if removed |
|---|---:|---|---|---|

1. **Source each line to a primary disclosure where one exists.** Companies frequently quantify their own growth investment.
2. **Label every unsourced line `estimated` and show the derivation.** State the total of estimated lines so a reader can strip them.
3. **The base-erosion test.** For each add-back, ask what happens to the revenue being capitalized if that spend stops. Spend that acquires *new* customers is removable at zero growth; spend that *retains existing* ones is not. Where a maintenance-level version would persist, add back only the difference.
4. **State the treatment of announced-but-unclosed acquisitions.** Either exclude both the committed cash and the target's earnings, or include both. Report the alternative treatment's value.

---

## 9. Post-Lock Market Work

Only after lock: current price with timestamp, market cap, enterprise value, current and historical multiples, peer valuations, analyst targets.

**Compute, never quote.**

> Market cap = current price × appropriate diluted share count
> Enterprise value = market cap + debt + preferred + other senior claims − cash

Cross-check computed market cap against a second independent source; a disagreement means the quoted figure is wrong until proven otherwise.

Then the ratio set that fits the profile. Use only ratios that inform the thesis; one line explains the choice.

- **Profitable / mature:** price/owner earnings, owner-earnings yield, GAAP and non-GAAP P/E, EV/EBITDA, EV/EBIT, ROIC, net debt/EBITDA.
- **Growing / thinly profitable:** EV/Sales, EV/Gross Profit, forward EV/EBITDA, FCF yield or burn, Rule of 40, dilution rate.
- **Development-stage:** EV per economic unit, cash runway, net cash as % of market cap, dilution.

**Where reported earnings are distorted, print the normalized multiple beside the reported one** and say which is load-bearing. A P/E flattered by non-recurring finance income or a temporarily low cash tax rate is not the multiple the investor is paying.

### The warranted multiple

Derive from the locked base value on the same forward metric used in the horizon bridge, and print it. It has two jobs: it sets the base exit multiple per SKILL.md, and it states the valuation gap in the market's own language.

### Reverse DCF is a diagnostic, never fair value

Run only after market valuation is revealed. What growth, margins, owner earnings, reinvestment, required return or terminal assumptions must be true to justify today's price? Compare with the locked ones and name **the disputed variable** — the single assumption where you and the market most disagree.

Never use reverse DCF to retroactively change intrinsic value.
