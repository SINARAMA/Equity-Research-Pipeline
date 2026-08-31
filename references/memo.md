# Memo Structure, Tables, Carry-Forward and Checklist

---

## 1. Core Writing Principles

**The relevance gate.** Assess everything; include ONLY what is material to the thesis and independently evidenced. Silence on an immaterial factor is correct.

**Make the thesis falsifiable.** State it as a claim with conditions attached so each can be checked and can fail.

**Name the TYPE of risk up front:** balance-sheet/solvency, valuation/multiple, execution/delivery, demand/competitive, or accounting-quality.

**No number without a cause.** Every trend, price move, concern and breaker is root-caused to company-specific, microeconomic, macroeconomic, or policy/regulatory — explained with mechanism, not just labelled.

**Quantify everything.** "€150m beat on €1.2bn revenue," never "strong" without a number.

**Derive, do not assert.** Every warranted multiple or fair value comes from a named formula whose inputs are argued. Expand every acronym on first use.

**Triangulate three sources per bear-case item where possible:** the company's own numbers, the market reaction, and a NAMED analyst or agency, with revision direction.

**Flag flattering mechanics:** one-time items, buybacks supporting EPS while operations decelerate, reported vs constant-currency figures, cash taxes below book taxes, share-price-linked cost lines, reduced disclosure cadence.

**Steelman the bull case.** A genuine counter-argument a smart bull would make.

**Say which numbers are judgment.** **Factor Q** — `scoring.md`, head matter: "Factor E is computed end to end. **Factor Q is a stated judgment**" — the terminal ROIC, any normalization, any un-guided forecast year. A reader who cannot tell computation from judgment cannot calibrate the memo. *(P11.13, v69: this row named five numbered factors, all of them dissolved in v33 when the score became **0.70E + 0.30Q**, and it therefore identified NO live object while omitting the only judged factor there is. Two legs split on it: one wrote nothing, because no factor of that name is printed anywhere in the memo, and one read through to intent and wrote the Q declaration. `research.md`'s bias checklist asks whether the memo says which factor scores were judgment rather than computation — this is the row that makes it say so, and it was pointing at nothing. The dissolved-factor enumeration is **superseded**.)*

**Prose earns its place.** Every sentence adds causation, consequence or judgment the table cannot carry. A sentence walking through numbers already visible above it is deleted, not rewritten.

---

## 2. Bear Case vs Thesis-Breakers

**The bear case is descriptive and present-tense.** Problems already visible. The investor buys these knowingly, so the question is magnitude and whether the price compensates. Each item: what is wrong, how big, why, and whether it is survivable at today's valuation. Three to six items.

**The bear case runs immediately before the bull case**, written to be read against it. Where they contest the same fact, say so explicitly. The disagreement is the analysis.

**Thesis-breakers are conditional and forward-looking.** They replace any separate signposts section. Three forms:

- **Escalation** — an existing bear-case item crosses a threshold and stops being tolerable.
- **Non-arrival** — an improvement the thesis depends on fails to show up on schedule. The most commonly missed category. Required whenever the thesis depends on anything improving.
- **New rupture** — a contract cancellation, regulatory reversal, entrant, covenant trip.

**Delivery note (reader preference, standing):** the registers in this section are analytical disciplines; they are DELIVERED as one merged investment-thesis section per §6.

**Cap breakers at THREE.** A fourth candidate lacking a hard threshold, a dated observable, or genuine independence gets folded into the thesis paragraph as a named secondary risk. If it cannot be written with a number and a date, it is a worry, not a breaker.

**Every breaker carries four elements:** the thesis link that fails, the THRESHOLD, a TRIPWIRE (a specific observable with a number and a date), and the consequence for value, quantified.

---

## 3. Price History and Attribution

A causal account, not a chart description. Researched after the valuation lock.

**Anchor on the ALL-TIME high, not the 52-week high.** Find the all-time closing high, its date and the drawdown, **on the RAW CLOSE.** *(P6.16, corrected v61: this line read “Split-adjusted.”, which is **superseded**. Rule 203 certifies the raw close as the field — `field='a'` (adjusted) **reproduced none** of the controls, understated every depth and moved one control name's all-time high, dropping its episode count from three to two.)* **A genuine forward split is handled by rule 216, not by adjusting:** `split_guard()` raises on the single-day gap, the action is dated against the `SPLITS` endpoint, and the series is **stamped and SEVERED at the ex-date, never “adjusted”** — every price-history object, the all-time high included, then runs on the post-event segment and the severance is stated. Never conflate a peak-to-now drawdown with a year-over-year change.

**Time since the high is diagnostic.** Under a year suggests cyclical or market-wide. Two to three years suggests a broken growth narrative or a rate-regime re-rating. Five years or more suggests structural impairment.

**For recent listings, check whether the high is real.** For IPOs, de-SPACs and spin-offs it often reflects float scarcity and lockup mechanics.

**Explain the ascent.** A peak built on earnings behaves differently from a peak built on multiple.

**Identify what marked the top** — usually one datable event. If it was a grind rather than an event, say that instead of inventing a catalyst.

**Explain the descent and separate its causes.** Company, sector, or market? Down 40% while the sector is down 38% is a sector story and must be labelled as one.

**Decompose the move into earnings and multiple.** Price is earnings × multiple. Flat earnings and a halved stock is a pure de-rating. Use EV and EBITDA where earnings are not meaningful.

**Ask whether the business recovered even if the stock did not.**

---

## 4. Required Tables

### Notation — mandatory wherever a table mixes reported and forecast figures

| Mark | Meaning |
|---|---|
| **A** | Actual — reported in a filing or release |
| **G** | Guided — the company's own published forecast |
| **E** | Estimate — the analyst's own, not the company's |

Mark the column header where a whole period shares one (`FY2026E`), and the individual cell where a row mixes them. A table placing a reported figure, a guided figure and the analyst's own forecast side by side with nothing distinguishing them hides the single thing a reader most needs to interrogate. **Where a load-bearing line is `E`, the In brief summary for that section says so.**


### Price history

| | At all-time high (date) | Latest | Change |
|---|---|---|---|
| Share price (raw close, severed per 216) | | | |
| Diluted shares | | | |
| Market cap (computed) | | | |
| Revenue (TTM) | | | |
| EPS or EBITDA (TTM) | | | |
| Multiple (P/E or EV/EBITDA, as of then) | | | |
| Sector index or named peer | | | |
| Broad index | | | |

*(v64 / P8.69: the all-time-high row read ~~Share price (split-adj)~~ — the basis rule 203 **measured and rejected**. `field='a'` (adjusted) reproduced NONE of the eight controls, understated every depth, moved a control name's all-time high by **−5.4%** — the very number this row prints — and dropped its episode count from three to two, which is one leg of rule 209's drawdown analogue and of the Risk Class σ test. §3's anchor line thirty-five lines above this table was corrected to the raw close in v61 / P6.16 and this row was not, so a single memo carried both bases and the delivered table carried the rejected one. A genuine split is handled by rule 216 — stamped, dated against the `SPLITS` endpoint and **SEVERED at the ex-date, never “adjusted”** — and every cell of this table runs on the post-event segment with the severance stated.)*

The last two rows are what make the attribution honest.

### Four-quarter trend

| Metric | Q-3 | Q-2 | Q-1 | Latest |
|---|---:|---:|---:|---:|
| Revenue | | | | |
| YoY revenue growth (reported / constant currency) | | | | |
| Net income | | | | |
| Owner earnings (total-capex basis) | | | | |
| Owner earnings (maintenance basis) — required where the two differ >25% | | | | |
| YoY owner-earnings growth | | | | |
| Total capital deployed (cash capex + finance-lease ROU additions), % of revenue | | | | |
| Gross margin | | | | |
| Operating margin | | | | |
| Leading demand indicator (bookings / backlog / net adds / retention) | | | | |
| YoY change in leading indicator | | | | |

**Mark derived-by-subtraction figures** and cross-check against annual totals. **Treat divergence between revenue growth, net-income growth and owner-earnings growth as an analytical finding.** Strong GAAP growth with weak owner-earnings growth is a quality warning until explained.

### Year-1 guidance bridge — built, not delivered (reader preference, standing)
Built in full in the working state for every forecast (format in SKILL.md) — it is the rule that keeps year 1 reconciled to company guidance rather than extrapolated from trailing margins, and the whole valuation inherits any error in it. The memo carries its result as ONE row of the scenario-assumptions audit table; no standalone bridge table.

### Terminal-margin anchor
One line, immediately after the pre-registered assumptions:

> Terminal [owner-earnings] margin **x.x%**, implying a headline [operating] margin of **y.y%** — versus **a.a%** trailing actual and management's longest-dated public target of **b.b%**, i.e. [**n%** of the guided expansion assumed achieved and held | **x.xpp of the y.ypp giveback to the target absorbed** | **n/a (no expansion guided)**]. Bear **c.c%** (floor: demonstrated in [period]). Bull **d.d%**.

**Which of the three closing clauses prints is decided by the target against the trailing actual, and nothing else (v64 / P8.68):**

| Where | The clause | Its arithmetic |
|---|---|---|
| **target > trailing** — an expansion is guided | **n% of the guided expansion assumed achieved and held** | `n = (base − trailing) ÷ (target − trailing)`, both terms positive |
| **target < trailing** — 218(ii)'s **giveback** branch | **x.xpp of the y.ypp giveback to the target absorbed** | `y.y = trailing − target`, `x.x = trailing − base`, stated in **percentage points, never as a percentage of a negative gap** |
| **target = trailing** | **n/a (no expansion guided)** | nothing is guided in either direction; there is no gap to take a fraction of |

**The percentage form is printed ONLY where `target > trailing`.** Where `target ≤ trailing` it reads `n/a (no expansion guided)` and the giveback clause carries the content.

*(v64 / P8.68: this line mandated ~~**n%** of the guided expansion assumed achieved and held~~ unconditionally, and `n` divides by `(target − trailing)` — which is **≤ 0 across the whole of 218(ii)'s giveback branch and EXACTLY ZERO at that branch's entry boundary.** Base 10.0%, trailing 12.0%, management target 10.5% printed **“133% of the guided expansion assumed achieved and held”** on a run modelling a CONTRACTION, where the guided “expansion” is −1.5pp: two negatives divided into a confident-looking positive, in a DELIVERED number and in the delivery checklist below. At `target = trailing` the same line was a `ZeroDivisionError` in the memo's most-scrutinised sentence. The corridor UPSTREAM of this line is not touched here — **whether 218(ii)'s giveback branch can order the base terminal margin below the bear is registered separately as **P8.67**, it is the OWNER'S CALL and it is deliberately OPEN** — this fix repairs only the undefined and sign-flipped denominator in the printed line. Where the giveback clause prints an absorbed `x.x` larger than the `y.y` it is absorbed from, that is P8.67 showing through in percentage points instead of being hidden inside a percentage, and it is reported, not resolved in a run.)*

### Computed market line — replaces the ratio table (reader preference, standing)

The full ratio set is still computed in the analysis (compute-never-quote; normalized printed beside reported where earnings are distorted; never a negative P/E; no intrinsic-value targets among the ratios). The delivered memo carries ONE line: market cap and EV with their arithmetic shown, the current forward multiple against the warranted multiple on the named metric and period, and the multiple's percentile in its own 5-year range. No ratio table — it restates what the price-history section already established.

### Discount-rate build-up, scenario table, scorecard
See `valuation.md` §5 and `scoring.md` §1. The valuation section also prints: one plain-language sentence on the composite construction (the lattice tables stay in the working state), ONE italic line standing in for the arsenal admissibility screen (what was screened out and why — the full screen stays in the working state), the **expected-return decomposition line** (yield + growth + multiple change + net buyback), the **discount-rate disclosure line** (base value and score at the market-implied r beside the beta band), and the **Monte Carlo diagnostic line** (P(value < price), P10/median/P90, sensitivity ranking; basis disclosed). **The basis is the LOCKED BLEND, not one method (v37 / C19, entry #13).** Both POOL legs ran `mc()` on the FCFF cell alone — the highest of the four — and both reported a median 30% above the locked base, carrying none of the accounting-return group's weight or its pinned persistence decay. One diagnosed it correctly as a basis mismatch and moved nothing; a batch nobody is reading would not. Where the simulation is run on a single method for a stated reason, **the mismatch line is mandatory and names the method and the direction**.

### Scenario assumptions (audit table) — required wherever a forecast exists, never cut

One column per scenario (bear / base / bull), one row per load-bearing input, values as actually chosen, A/G/E marked: year-1 revenue; **year-1 owner earnings** (the guidance bridge's result, with its derivation in one clause and its tie-out check); growth path start→end with the implied CAGR (per leg for composites); margin path and terminal margin; terminal g; terminal ROIC; capex; tax convention; the discount rate; the accounting-return group's starting return, fade and persistence inputs; the forward metric at horizon; the exit multiple. This is the memo's primary audit surface — the table the reader interrogates to challenge an assumption that looks ridiculous — and it is exempt from all length pressure.

### Capital allocation & corporate items (bullet block) — replaces the corporate-actions table and the ownership/campaigns section (reader preference, standing)
Required in every memo, ≤5 bullet lines, no table: cumulative operating cash flow over ~3 years and where it went (buybacks with % of CFO, acquisitions, capex, authorization remaining vs market cap); the net share-count change and whether per-share growth is the buyback; one line per closed or pending transaction; one line per leadership change; one line for resolved risks that matter (maturities, guidance changes). A live activist campaign earns one line; otherwise the 18-month ownership/campaign pass stays in the analysis only. The legacy transaction-table format is NOT delivered.

### Insider transactions
Format in `research.md` §4. Required wherever there is material activity by a named officer.

### Scorecard

| Decision factor | Weight | Score | Weighted contribution |
|---|---:|---:|---:|
| PW expected return / valuation asymmetry (incl. `c`, the growth paths, and the leading-indicator cap) | **70%** | x/10 | |
| **Business durability, terminal & structural risk** (moat + structural-bear gate + survivability ladder) | **30%** | x/10 | |
| **Overall** | **100%** | **x.x/10** | **x.xx** |

**Governance and insiders do NOT appear in the scorecard (owner-set, v18).** The factor is unscored, and an unscored row in a scoring table invites the reader to look for a number that does not exist. It is delivered as its own information section (§6) and nowhere else; a genuine insider exit or governance rupture escalates into the bear case and the probability ledger, where it moves cash flows.

Contributions must sum to the overall score. Immediately below, state: **Score** · Primitives sourced n/9 · Method spread x% (between the two group averages) · Risk Class · Scored horizon 6 months · PW intrinsic return · PW expected return (6m) · Plausible bear downside (= decline implied by the locked bear IV)  · Qualitative overlay · **Score expires:** [date]. **Reads that failed are named here with their RAISE CODE and what the field would have fed — never with a second provider's number** (e.g. "Ratios export not landed — series read on screen from the same FactSet page, a modality change and not a source change"; "`sources.provider_failed` — `beta_own` (`factset_pw` `price-summary`): the discount rate's own leg; the run stopped and nothing was substituted"). *(P9.55, corrected v67: this sentence's second worked example read “Capital Structure module empty — Capital IQ substituted”, and it is **superseded**. It institutionalised the failover in the MANDATORY scorecard footer, naming the literal act SKILL.md:652 lists in its never column — and Capital IQ is one of the two losses this whole register was built around. Where the raised concept is genuinely NON-load-bearing, 217b's exception limb (SKILL.md:656) governs and this line prints the raise code, the concept and what it would have fed; it never prints a figure sourced elsewhere.)*

> **The convergence fraction is disclosed beneath the scorecard, every run (v31):** `c = 1/6 | 1/3 | 1/2 (default 1/3) because [named dated forcing event, or its absence + discoverability]· recognition dependence xx% of base-case return from multiple change · score at c=1/6 / 1/3 / 1/2 = x.x / x.x / x.x`. **The sensitivity is mandatory** — `c` is a judgment that moves the horizon price directly, and a verdict that flips across that range is a verdict about `c`, which the memo says in one sentence.

> **The price path is NOT delivered (owner-set, v30, retained v31).** No move base rate, no trailing σ, no current-drawdown reading, and **no qualifying-episode table.** The episode machinery is still built in working state — the bear-value reconciliation needs its drawdown analogue and Risk Class needs the σ test — but it does not reach the page. **The owner reads the 10-year chart himself before the ticker arrives.** The price-history section (§6, "How the stock got here") is unaffected: it is causal attribution, not a price statistic.

> **Guidance reliability strip (v31):** `guidance error over the rule-197 window (n = k of the window): quarterly mean x.x% (dispersion x.x%) · annual mean x.x% (dispersion x.x%) · year-1 anchor adjusted by x.x% / guide disqualified because [reason]`. *(P6.2, corrected v61: the strip read `guidance error over last 8`. **Superseded:** rule 197's window is 8 guided periods for a quarterly guider and 4 for an annual guider, first issuance only, so the strip prints `n = k of the window` rather than an assumed 8.)* Report quarterly and annual separately — the divergence between them is often the finding.

> **First memo after the v33 re-weighting: print the score under BOTH weight versions** (v5: 0.60E + 0.20Q + 0.10M + 0.10S; **v6: 0.70E + 0.30Q**), naming both, per the score-ledger rule. A weight-version change is a **methodology delta, never a factor move**, and comparison mode may not rank a v5 score against a v6 score without restating one of them — **and for v33 "restating" means re-running, not adjusting**, because rule 207's metric-roll change alters the multiple bridge rather than the weights.

> **Three sensitivity prints are mandatory beneath the scorecard on every v33 run, not one:** the **beta band**, the **`c` sensitivity** at ⅙ / ⅓ / ½, and the **growth-path sensitivity** — the score at the bear and bull acceleration paths (rule 206). With Q the only factor outside the model, these three are the whole of the reader's ability to see where the number is soft. **Also print, whether or not it bound, the score at the market-implied bear** (rule 209). **v34: where the rule-206 cap binds, every one of these prints as a `capped (uncapped)` pair** — otherwise the whole disclosure block flattens to one number and the reader cannot see that the cap, not the evidence, is setting the score. **The bear growth path is the one sensitivity that escapes the cap; name it.** And print the **50/50 group-weight base value beside the chosen weights** (rule 213).

---

## 5. Section Summaries — "In brief"

Four sections open with a short summary block set **entirely in bold** — every sentence of it, opening with **In brief.** — as an ordinary paragraph, NOT a blockquote. Blockquotes render in many clients as greyed, lighter text, which makes the summary *less* prominent than the body: the opposite of its job. Full bold is the one treatment that reads as emphasis everywhere. Body text resumes in regular weight after the summary paragraph.

> **The test:** read only the In brief blocks, in order, and nothing else. Together they must form a **coherent continuous account** of what was done, why those methods fit this business, what the score rests on, and what is most likely to be wrong. If they do not read as one piece, they are section labels, not summaries. **The test is coherence, never length — no word range applies (v17), and an In brief is never shortened to fit one.**

**Why this exists, and what it licenses.** A memo that serves both a skim reader and a rigorous one in the same prose half-serves each. Splitting the registers fixes both: **because the summaries carry the plain-language burden, the sections beneath them may be fully technical. Do not simplify the body to compensate.**

Five rules:

1. **The summary carries reasoning; the section carries evidence.** Do not repeat a figure that appears in a table below — *except* the one or two that carry the meaning. Those belong in the summary and should be there.
2. **Enough technical content to locate a disagreement.** A reader must finish the summary knowing which number to go and interrogate. Name the load-bearing parameters with their values: the method, the discount rate, the terminal margin, the multiple. A summary with no numbers in it has failed.
3. **Gloss every technical term on first use in a summary**, in parentheses — "owner earnings (cash from operations, after capital spending and stock compensation)", "warranted multiple (the multiple our own valuation implies)". Gloss once, in the first summary that uses it.
4. **End each summary by naming the number in that section most likely to be wrong, and which way** — in context, as part of the reasoning, not as a detached footnote. This is the sentence that lets a reader disagree with the analysis rather than only accept or reject the score.
5. **Never let a summary contradict its section.** Where they diverge after revision, the section is right and the summary is stale.

| Section | Register | Must contain |
|---|---|---|
| **Valuation** | the densest of the four — this is where a reader locates a disagreement | The economic profile; which central-estimate methods (four, in two independent groups) and why they fit **this** business specifically; the weight each group received and why; the growth-free method and the share of value it does not explain; the discount rate with its main driver; the terminal margin against management's own target; what the disagreement between the two group averages means; the number most likely wrong |
| **Probability-weighted return & score** | plain words first, numbers second | The two or three factors that made the number, in plain words; both PW return measures; **the Monte Carlo result in plain words (share of simulations below today's price; P10/median/P90)** — this In brief is the reader's up-front home for it, never a line buried mid-valuation; where the score sits and what carries it; the number most likely wrong. **Placed at the front of the section**, before the ledger and tables |
| **Four-quarter trend** | short — direction and one divergence | Direction of travel; whether the quality of the movement is real; the one divergence that matters; the number most likely wrong |
| **Insiders & governance** | shortest — two or three sentences and a verdict | Usually two or three sentences and a verdict |

No other section carries one. "How the stock got here", the bear and bull cases, the thesis and the breakers are already plain English — a summary there is pure duplication.

---

## 6. Memo Structure

**Numbered sections with dividers (reader preference, standing).** Every top-level section is numbered sequentially behind a horizontal rule: `---` then `## Section N — Title`, so the reader can track position. The BLUF and score line sit above Section 1, unnumbered. Standing order — conclusions first: **1** The investment thesis (merged) · **2** Probability-weighted return & score · **3** How the stock got here · **4** Capital allocation & corporate items · **5** Four-quarter trend · **6** Valuation · **7** Insiders & governance · **8** Adversarial pass & bottom line (options escalation at its end) · **9** Sources · **10** Carry-forward block. (The section specs below are listed in legacy order; the standing order governs delivery.)

**Bullets over paragraphs (reader preference, standing).** Any passage that is a list of independent points — bear items, counter-arguments, post-lock diagnostics, both adversarial cases, the bottom line and its exit ladder, capital-allocation facts — is delivered as bullets with a bolded lead-in, not as a paragraph. Continuous prose is reserved for the four **In brief** blocks and genuinely causal narrative such as the price history. Bulleting never licenses dropping the number, the cause or the consequence a sentence would have carried.

**No prose budgets (owner-set 2026-08-25, v17).** The per-section word budgets and the 3,000-word bar are removed. Each section is written once, to the length its evidence requires, and is not revisited to shorten it; **no word count is run on the memo at any point in the run.** *(P11.17, v69 — the doctrine's scope clause: this sentence read ~~"no word count is run at any point in the run"~~ (**superseded**), unscoped, while `runlog-template.md` sets a ~350-word bar on the run-log ENTRY and that entry is appended at delivery, inside the run. One interval was therefore governed both by a bar and by a prohibition on measuring against a bar, and the pre-delivery row below that certifies no count was run could not be honestly ticked by a leg obeying the template. **The doctrine is NOT weakened** — v17 was written about this memo's prose and keeps every word of its force there; only its reach into a file it was never about is withdrawn, and the template now says the ~350 words never reaches the memo. The unscoped wording is **superseded**.)* The discipline that remains is redundancy, not length: do not write a sentence that restates a figure already in a table above it, and do not write a sentence whose only content is that a rule was followed. Every sentence that carries causation, consequence, judgment, a derivation or a mandated disclosure is written in full.

**Relative weight is still expected, and comes from the evidence rather than a budget.** The valuation and the merged investment thesis carry the most, because the reader interrogates them; the insider section is usually three sentences because the record is usually clean. A section that runs long because the company is genuinely complicated — six evidenced bear items, a spread gate above 35% requiring a test-method derivation, a capital structure with material finance leases — is correct at that length and ships at that length.

Prose with a bolded lead-in per point, tables for numbers. Evidence first, synthesis last.

**Bottom line up front** (TWO sentences, no more) — the dominant risk type and the verdict. The section summaries carry the explanation; this line exists only to orient. Three summary layers (BLUF, In brief blocks, carry-forward) is already the maximum a reader will tolerate, so this one stays short.

**How the stock got here** (REQUIRED) — price history table, then the ascent, the top, the descent, the company/sector/market split and the earnings-vs-multiple decomposition. Close with what the price history implies about what the market believes. Do not narrate the table.

**Capital allocation & corporate items** (REQUIRED) — the ≤5-line bullet block per §4. The filing-stream pass runs in full. **The 18-month ownership/campaign pass runs to the extent rule 175 allows** — in full below 50% vote control, and as the EDGAR 13D/13G/13F filing leg only at or above it, with the structure and the vote percentage stated as the reason (`research.md` §3). Only their delivery is compressed to these bullets (a live campaign earns its one line).

**Four-quarter trend** (REQUIRED) — opens with **In brief**, then the table, then root causes and divergences only.

**Valuation** (REQUIRED) — opens with **In brief**, then in this order: economic profile; pre-registered assumptions; discount-rate build-up; Method 1; Method 2; the growth-free method and the share of base value it does not explain; reconciliation and spread; **locked price-blind conclusion**; then the one computed market line (§4); then the warranted multiple and reverse-DCF diagnostic with the disputed variable named; then the anchoring-audit result. State explicitly: *"The intrinsic valuation was completed and locked before current market valuation information was used."*

> **The audit disclosures live in the body, never in the carry-forward block (owner-set 2026-08-25, v17).** The **reverse DCF and its named disputed variable**, the **beta band with the base value and implied score at each end**, the **market-implied discount rate printed beside it**, the **anchoring-audit result**, the **expected-return decomposition line** and the **Monte Carlo diagnostic line** are delivered as prose in the valuation section — in full, with their arithmetic shown. A v16-era proposal to move them to the carry-forward block "to save words" was rejected by the owner: these are the lines a reader uses to audit the number, and an audit trail relegated to an appendix is an audit trail nobody follows. The carry-forward block may *repeat* a locked figure as an interface; it may never be the only place a disclosure appears.

**Peer cross-check** — analysis only (`research.md` §1 unchanged: same-window peers, direction on the thesis metrics, who is gaining or losing share). The delivered memo carries at most one attribution clause inside the price-history section; no standalone section (reader preference, standing).

**Estimate-revision record** (reruns only) — where a prior analysis of this company exists:

| Item | Prior (date) | Now | Driver of the change |
|---|---:|---:|---|
| Locked base intrinsic value | | | |
| Locked bear / bull | | | |
| Year-1 owner earnings | | | |
| Terminal margin | | | |
| Discount rate / beta | | | |
| Investment Opportunity Score | | | |

One line per row naming the **fundamental** development that moved it. A revision with no named driver is drift, not analysis — and exposing drift is what the parameter-discipline rules exist for.

**Flattering mechanics** — no standalone section (reader preference, standing): buyback-supported EPS and the net share-count change live in the capital-allocation bullets; the cash-vs-book tax gap and the GAAP↔non-GAAP driver live in the valuation conventions; one-offs are stripped where they occur.

**Insiders & governance** (REQUIRED, *information only — unscored since 2026-08-25*) — opens with **In brief**, then per `research.md` §4, ending in a concerning / encouraging / neutral verdict; a genuine insider exit or governance rupture is escalated into the bear case and the probability ledger rather than scored here. Two or three sentences suffice where the record is clean.

**The investment thesis** (REQUIRED, ONE merged section — reader preference, standing) in four fixed movements: (1) *What is being bought* — the falsifiable chain, distinguishing the thesis the market is pricing from the defensible one; (2) *What is already wrong, accepted knowingly at entry* — the bear items as lettered, bolded, quantified bullets in severity order, present tense, with named corroboration and revision direction; (3) *The strongest counter* — the genuine bull argument with its own numbers, contesting the bear items **by letter**, plus any secondary risk too soft to earn a breaker; (4) *What breaks it* — the breakers as a compact TABLE (# · type escalation/non-arrival/new rupture · breaker · threshold · dated tripwire · quantified consequence), THREE or fewer, at least one non-arrival wherever the thesis depends on something improving, headed by the standing exit rule (any one fired = full exit at the next open). Every prior discipline — severity order, triangulation, present-tense bear, the breaker cap and its four elements — applies unchanged inside the merged section; only the packaging merged, because four separate registers re-litigated the same facts three times over.

**Probability-weighted return & Investment Opportunity Score** (REQUIRED) — opens with **In brief** (which carries the explanation of the two or three factors that most determined the result), then the probability ledger, the scenario table, then the scorecard with evidence disclosure, Risk Class, downside and expiry.

**TWO 2-point observables — one for E, one for Q.** *(P6.20, corrected v61: read “**Three** 2-point observables — … (E, Q and **M** each carry one)”. **M was dissolved in v33**, so that requirement is **superseded** and was unexecutable as written: `scoring.md` defines exactly two observables, one under Factor E and one under Factor Q.)* Earlier versions required one per factor and most were perfunctory.

**Adversarial pass** (REQUIRED, 3–5 sentences each direction) — the case that the score is **1.0 too high** AND the case that it is **1.0 too low**; revise toward whichever survives, or rebut both. Where rebutted, name what was left standing.

**Honest bottom line / decision** (1 paragraph) — a clear **BUY / HOLD / SELL**, the Risk Class, the load-bearing thesis link, and why the expected return, downside/recovery profile, score and valuation justify it. **On a BUY, print the exit plan:** entry (the buy price), **T1 = the score-5.0 price — sell half; T2 = the score-4.0 price — sell the rest** (each with its PW six-month return and asymmetry); the downside exit (a fired breaker or observed bear evidence exits in full regardless of price; no price stop-loss); targets valid to expiry, re-set only from new locked values. Where the verdict is HOLD or SELL, **state the price at which it would become a BUY** and what would have to be true there. For High/Speculative ideas distinguish a small position from a core holding.

**Comparison conclusion** (multi-stock only) — comparison scorecard, per-company risk class, PW returns, each name's convergence fraction and the evidence for it, largest score differences, the ranking, the single biggest reason it could be wrong, the portfolio-fit check, and the forced choice.

**Options escalation** (conditional, one short paragraph, immediately before Sources) — see below.

**Sources** — primary sources and named analysts as clickable hyperlinks.

**Carry-forward block** — the final appendix. No analytical prose follows it.

### Options escalation

Implied volatility and per-strike Greeks are **not** retrieved by default: they are market prices, so they sit behind the price-blind wall until lock, and reliable chains generally require a paid data source. Where options data would materially sharpen the analysis, say so at the end and make it actionable.

**Trigger where ANY of:**
(a) the scenario spread is doing heavy lifting in Factor 1 — the horizon-price range drives most of the expected return;
(b) an earnings release falls inside the scored horizon and the mandated spread widening was set by judgment rather than a number;
(c) `c`'s expectation-bar read is ambiguous, or rests on a multiple history that is unrepresentative.

State three things and nothing more: **the specific expiry and strikes needed**, what the data would test, and which factor it would move. Never imply the analysis is incomplete without it — the score stands on its own, and this is an offer to sharpen it.

> *Example:* "**Options escalation** — the Feb-2027 chain would sharpen this: at-the-money implied volatility plus the 25-delta put and call. It would test whether the $404–$772 scenario range is wide enough to be scenarios at all rather than an ordinary six-month move, and it would move `c`'s receptivity axis. Not required for the score as it stands."

**Where options data HAS been supplied**, apply it under the reported-never-scored discipline:

| Input | Treatment |
|---|---|
| σ-width of the bear-to-bull range | **Diagnostic only.** Where the whole range spans less than ~1σ, the scenarios are under-dispersed — say so and re-run or justify. Never scores |
| Put/call skew, term structure, N(d2) at the base strike | **Diagnostic only** |
| IV rank vs own history | May inform **`c`'s expectation bar** — a market input to a market judgment |
| Earnings-implied move (straddle) | May **size** the in-window spread widening the skill already requires, replacing a judgment with a number |

**Two hard limits.** Option-implied probabilities never enter the probability ledger — they are risk-neutral and carry a variance risk premium, so they overstate large moves and are a market price, not a forecast. And the σ-width check measures **width, not asymmetry**: a bull sitting further from spot than the bear is already captured and already penalised by Factor 1's asymmetry ratio, and charging it again here would double-count.

---

## 7. The Carry-Forward Block

An interface, not a summary: it exists so follow-up analysis and comparison mode read locked figures rather than re-deriving them. Fill from figures already computed. **It is never a destination for content cut from the body (owner-set, v17)** — every disclosure, derivation and caveat appears in its own section, and the block repeats only what is already stated above it.

Earlier versions ran to 47 rows, every one hand-copied from the body, with a warning not to recompute. That warning was an admission — transcription at that scale is where arithmetic errors enter work that was correct the first time, and the body sits directly above it. **Fifteen live fields** — the struck row below is ROW DELETED and is not one of them (P6.21, v61: the count in this line was already fifteen while the table carried sixteen rows; deleting the E/Q/M/S row per P6.8 makes it true, and the delivery checklist, which said **fourteen**, now says fifteen too):

| Field | Value |
|---|---|
| Analysis date / latest reported quarter | |
| Prior score / its date / delta | |
| **Score expires** | earlier of next earnings or +45 days |
| Locked intrinsic value — bear / base / bull (per share) | |
| Growth-free floor / share of base value it does not explain | |
| Probabilities — bear / base / bull | |
| PW intrinsic return / PW 6-month expected return | |
| Warranted multiple / current forward multiple / base exit multiple | |
| ~~Factor scores E / Q / M / S (weights v5)~~ | **ROW DELETED v61 / P6.8 — M and S were dissolved in v33 and the current weights are v6, `0.70E + 0.30Q`. A carry-forward row naming four factors invites a v31-era M/S contribution back into `exit_targets()`, which double-counts into a score that no longer has those factors and inflates every target. The two live factor scores are printed in the scorecard above this block, which is where the block's own rule says they belong — it repeats the body, it never becomes a destination for content.** |
| Convergence fraction `c` used, and score at c = ⅙/⅓/½ | |
| **Investment Opportunity Score** | |
| Primitives sourced / method spread | |
| Discount rate / beta (provider, window) / score at each end of the beta range | |
| Risk Class / BUY-HOLD-SELL / buy price if not a buy | |
| **Exit plan (BUY only)** — T1 (score 5.0, sell half) / T2 (score 4.0, sell rest) / downside exit | n/a where not a BUY |
| Disputed variable | |

Then three short lists:

- **Thesis chain** — the falsifiable conditions in one sentence.
- **Thesis-breakers** — the three or fewer, each with threshold and tripwire date.
- **Dated catalysts inside 6 months** — each with expected date; if no discrete catalyst, the continuing path; if neither, `none identified`.

Inapplicable fields get `n/a` with a two-word reason.

---

## 8. Pre-Delivery Checklist

Verification only. It confirms that rules were followed; it does not restate them. Where a line is unclear, the rule lives in the file named beside it.

> ### 8.0 The independent verification read — mandatory, before the checklist (v26)
>
> **Before running the checklist, hand the finished memo file and `state.md` to a fresh reader with no memory of writing either, and ask only for defects.** Not a re-read; a separate pass against the source of truth.
>
> **Evidence for the rule:** on the NVO run this pass found **eight substantive defects in a memo that had already been self-checked** — a cumulative sum off by 6m; an index return used for two different date windows; a relative drawdown computed arithmetically in a table where every other row used geometry; a "43-point spread" that was actually the ROIC; a capex-intensity row computed on reported sales in one column and adjusted sales in another; two method rows labelled with a dominant sensitivity that contradicted their own group row; a beta relevering attributed to the wrong unlevered figure; and **two insider transactions missing from a table that the prose beneath it then cited by name**. None was reachable by re-reading one's own draft.
>
> **The brief is five classes and nothing else** — the narrowness is what makes it work:
> 1. **Arithmetic** — recompute every stated calculation in code. Probability weights, percentage changes, ratios, weighted sums, currency conversions, multiples × the metric, percentages of revenue.
> 2. **Internal contradiction** — the same quantity or fact stated two ways in two places.
> 3. **Broken tables** — missing cells, mismatched column counts, leftover placeholders.
> 4. **Possibly unsourced** — assertions absent from `state.md` and not obviously computed. Surfaced, never assumed wrong.
> 5. **Stale cross-reference** — a pointer to a section that no longer contains what is claimed.
>
> **Triage the return honestly.** Some findings will be wrong — the NVO pass flagged a company-reported "+11% adjusted operating profit" as impossible, and the company's own release said 11%. **Check each against the primary source before changing anything, and record the rebutted ones in the run log**, because a verification pass that is never wrong is one that is not looking hard enough.

**Valuation**
- [ ] Intrinsic valuation completed before intentional price research; the memo says so
- [ ] Assumptions pre-registered; any drift explained as fundamental, not anchoring
- [ ] **Minimum FOUR central-estimate methods, in TWO independent groups of two** (`valuation.md`, “How many methods, and what the gate compares”); the two GROUPS pass the independence test against each other; dominant sensitivity named for each method and not identical within a group's pair. Where the suitability gate leaves fewer than four admissible, the shortfall is stated. *(P6.9, corrected v61: this row verified “Two independent central-estimate methods”, the pre-v-current count, which is **superseded** — the spread gate, the disagreement machinery and the sensitivity-concentration override all run between the two GROUP AVERAGES, so a two-method run gives every downstream object a different denominator from the one the rule specifies.)*
- [ ] Growth-free method run where the thesis rests on an inflection; **exempt from the spread gate**; share of base value it does not explain printed
- [ ] Spread computed between the two group averages only; gate action taken; where >35%, a test method outside both groups admissible (dominant sensitivity = the disputed input) or its absence explained
- [ ] Year-1 guidance bridge built in the working state and delivered as one audit-table row; deviations stated and reasoned
- [ ] Beta sensitivity printed: base value and implied score at both ends of the plausible range; verdict-dependent end named where the range exceeds ~0.4
- [ ] Market data sourced from **the ONE pinned provider for that field on that route** (rule 220 · `sources.pin_for_route(field, route)`), named and dated; **no second provider anywhere in the run, and any field whose provider did not answer carries its `sources.failed('<field>')` raise code instead of a substitute figure** *(P9.55, corrected v67: this row read “sourced from a connected institutional source where available, named and dated; web search only where neither exists”, which is **superseded** — the last instrument before delivery was VERIFYING the behaviour rule 220 forbids. A memo that NAMED its failover passed this row; a run that STOPPED never reached the checklist at all, so the instrument could only ever certify the wrong branch. `research.md`:59 and `data-sources.md` §3 are corrected at the same time.)*
- [ ] Peer cross-check done on fundamentals where a peer reported in the same window; bear-case items tested against the peer set
- [ ] Every forecast table marked A / G / E; load-bearing `E` lines flagged in the section summary
- [ ] Methods table prints bear/base/bull for EVERY central method (no blank scenario cells) with its rate; scenario-assumptions audit table present; sensitivity flexes in plain words (input, flex applied, resulting value change)
- [ ] Reader-preference trims applied (standing, 2026-08-25): no corporate-actions or ownership sections (capital-allocation bullet block instead), no ratio table (one computed market line), no lattice tables, no guidance-bridge table (one audit row), no admissibility table (one italic line), no standalone peer-cross-check or flattering-mechanics sections — the analysis behind every one still ran in full and fed the scores
- [ ] Reruns carry the estimate-revision record with a named fundamental driver per row
- [ ] Discount rate built from beta; provider, index and window named; **no additive company-specific premium**; idiosyncratic risks routed to cash flows or scenarios and the routing stated
- [ ] Cash-flow basis and discount rate match; output labelled enterprise or equity
- [ ] Terminal `g` ≤ risk-free; TV as % of value stated; reinvestment = g ÷ ROIC shown; excess returns fade or the moat is argued
- [ ] Terminal margin bridged and printed; base ≤ management's longest-dated target; bear ≥ demonstrated level; **the closing clause matched to the branch — % of gap closed only where `target > trailing`, the `x.xpp of the y.ypp giveback` clause where `target < trailing`, `n/a (no expansion guided)` where they are equal** *(v64 / P8.68: this row read “% of gap closed stated” with no branch, so it certified the one form that is undefined or sign-flipped over half its own domain)*
- [ ] Enterprise→equity bridge complete including leases, NCI, committed consideration; net cash pre- and post-close
- [ ] Announced-but-unclosed financing excluded from net non-operating assets and the share count; both states reported, valued as-is
- [ ] Contracted-backlog adjustment applied where invoked: contracted share stated and sourced, conversion timing sourced or marked E, uncontracted remainder on the default fade
- [ ] Investment schedules in incremental-return methods: unguided years marked E, guided/assumed split stated, sensitivity flexes the schedule
- [ ] Anchoring audit reported — triggered or not
- [ ] Incidental price exposure before lock disclosed in one line in the valuation section
- [ ] Analyst targets and ratings retrieved only after factor scoring; cited as the market's view, never as support
- [ ] Post-lock-tagged files opened only after the lock line was written
- [ ] EPV add-back audit built where growth spend was added back; estimated lines labelled; base-erosion test applied
- [ ] Warranted multiple derived and printed; reverse DCF post-lock only, with the disputed variable named

**Owner earnings**
- [ ] Owner earnings = CFO − capex − SBC, less lease principal under IFRS 16, or a stated substitute basis
- [ ] Maintenance vs total capex addressed
- [ ] SBC counted once — expensed or projected, never both
- [ ] Cash-vs-book tax divergence quantified; normalized rate used and stated
- [ ] Base normalized; four-quarter trend complete; derived figures marked and cross-checked

**Score**
- [ ] Probabilities start at 25/50/25 with a ledger entry per 5pp move; caps respected; total movement stated
- [ ] Symmetry sweep run; leading indicator in the ledger or explicitly dismissed
- [ ] Horizon prices from the warranted-multiple bridge; base = current + **`c`** × (warranted − current), **`c` named with its evidence and the score printed at c = ⅙/⅓/½ (v31 — never a fixed third)**; bear and bull within their ceilings; **current, warranted and every exit multiple on the same forward metric and period, stated once beside the bridge**
- [ ] Earnings inside the horizon window stated, with the spread widened
- [ ] Market backdrop stated and identical across compared names
- [ ] Anchor tables interpolated; **one decimal**; Factor 1 = 0.60/0.25/0.15; asymmetry computed on the locked bear value
- [ ] Bear downside triangulated against all three floors; **rule 209's bear ADEQUACY TEST passed** *(corrected v61 / P6.14: this row named the “validity reconciliation”, which rule 209 (v33) **replaces** — its own heading reads “replaces the reconciliation” — so the row was verifying a retired object)*; post-lock 52-week-low diagnostic reported — **⚠ UNRESOLVED 2026-08-31 (P6.14), OWNER'S CALL, do not decide it in a run:** this half of the row and the row five below, **“No price-path statistic anywhere in the delivered memo — no base rate, no σ, no drawdown reading, no episode table (v30)”** (same **Score** checklist, five rows down), **CONTRADICT — a leg cannot satisfy both**, because a 52-week low IS a price-path statistic. `scoring.md` §4's “Post-lock diagnostic” line and SKILL.md's v30 line (“no price statistic is delivered”) take the same two sides. State which reading was taken and why.
- [ ] **Convergence fraction `c` named with its evidence** — the dated forcing event, or its absence plus the discoverability read; **score printed at c = 1/6, 1/3 and 1/2**
- [ ] **Recognition dependence printed** (share of base-case return from multiple change) as a diagnostic, never scored
- [ ] **Guidance error measured over rule 197's capped window** — 8 guided periods for a quarterly guider, 4 for an annual guider, FIRST ISSUANCE ONLY, `n = k of the window` printed *(P6.2, v61: read “over the last 8 guides”, **superseded**)* — quarterly and annual separately, mean and dispersion; bias applied to the year-1 anchor, or the guide disqualified with the reason named
- [ ] **Survivability class on pro-forma cash**, and `Q_final = min(Q, class cap)` shown where the cap bound; structural-bear gate stated triggered or not
- [ ] **No price-path statistic anywhere in the delivered memo** — no base rate, no σ, no drawdown reading, no episode table (v30) — **⚠ UNRESOLVED 2026-08-31 (P6.14), OWNER'S CALL, do not decide it in a run:** this row and the row five above, **“Bear downside triangulated … post-lock 52-week-low diagnostic reported”**, **CONTRADICT — a leg cannot satisfy both**, because a 52-week low IS a price-path statistic. `scoring.md` §4's “Post-lock diagnostic” line requires the reading; SKILL.md's v30 line forbids it. State which reading was taken and why.
- [ ] Leading-indicator cap on E in **one of THREE states, printed** (rule 206): **applied** · **explicitly not triggered, naming the forward demand metric that was read** · **`n/m`, with the search named** (metrics looked for, documents searched, the finding that the issuer discloses none) *(P9.56, corrected v67: this row read “applied or explicitly not triggered”, two states, which is **superseded** — "measured and healthy" and "nothing to measure" satisfied it IDENTICALLY, so an issuer that discloses no forward demand metric left E uncapped and the unmeasurable leg scored maximally favourable, with the checklist certifying it. `n/m` does not cap E; it records that the cap could not be tested)*; acceleration and dispersion printed and reflected in the growth paths
- [ ] **Factor Q structural-bear gate stated triggered or not** (limbs: loss of competitive position · out-year consensus cut >20% → cap Q at 6.0), with the limb and evidence where it fired
- [ ] **Factors E and Q each carry one sentence naming their evidence** *(P6.20, corrected v61: read “Factors M, Q and S”; M and S were dissolved in v33 and the wording is **superseded**)*
- [ ] Weighted contributions printed and reconciling to two decimals
- [ ] Primitives sourced n/9 and method spread stated; hard gate respected
- [ ] **Two** 2-point observables given — one for E, one for Q *(P6.20, v61: read “Three”, **superseded** with M)*
- [ ] Prior score retrieved and delta explained where one exists
- [ ] Adversarial pass written in; what it left standing named

**Research**
- [ ] Filing stream searched separately, last reported quarter through today
- [ ] Ownership and campaign pass over 18 months; where structurally precluded, stated and explained
- [ ] Risks resolved since the prior release reported with dates
- [ ] Insider section present: 12-month minimum, company-level sweep (Section 16, or Article 19 6-K for an FPI), **one clause stating whether the by-named-executive pass was escalated and why** (v28), distinct buyers and sellers counted, plan status from primary filings, mechanical portion of exercise-and-sell quantified
- [ ] **Guidance error measured** (actual ÷ guided − 1 over **rule 197's capped window** — 8 guided periods quarterly, 4 annual, first issuance only; *P6.2, v61: read “the last 8 guides”, **superseded***), mean and dispersion, **quarterly and annual separately**; bias applied to the year-1 anchor or the guide disqualified with the reason named
- [ ] Every derived figure computed and cross-checked; market cap reconciles with price × shares
- [ ] No hedging phrases; any verification that killed a concern reported

**Craft**
- [ ] All-time high used, not 52-week; drawdown labelled distinctly from YoY change
- [ ] Descent attributed between company, sector and market; move decomposed into earnings vs multiple
- [ ] All required tables present, plain markdown, every cell filled
- [ ] No paragraph with four or more distinct figures; no figure restated from a table
- [ ] Investment thesis delivered as ONE merged section (chain → what is wrong → strongest counter → breaker table); the counter contests the bear items by letter
- [ ] Three breakers or fewer, each with threshold and dated tripwire; at least one non-arrival where the thesis depends on improvement
- [ ] Dominant risk type named in the first paragraph
- [ ] Verdict consistent with the evidence and Risk Class, not mechanically derived; buy price stated where not a BUY; exit plan (T1/T2, halves, downside exit) printed where a BUY
- [ ] **In brief** summaries on the four required sections, each an ordinary paragraph set entirely in bold (no blockquote); read alone they form a coherent continuous account; each names its most-likely-wrong number and glosses its jargon (no length target — v17)
- [ ] BLUF is two sentences; no summary contradicts or merely restates its section
- [ ] Options escalation stated where triggered, naming expiry, strikes and the factor it would move — or correctly absent
- [ ] Any supplied options data used reported-never-scored; no option-implied probability entered the ledger
- [ ] Every retrieved payload checked for placeholder/gated tells; nothing illustrative was parsed as data
- [ ] Scenario lattices computed and held in the working state (never printed); admissibility screen as one italic line, expected-return decomposition, discount-rate disclosure line and Monte Carlo line all present; spread computed between the two group averages
- [ ] **No length target applied to the MEMO and no trimming for length performed on it at any point (v17)** — each section written once to completeness; confirm **no word count was run on any memo section** and no section was revisited to shorten it *(P11.17, v69: this row read "no word count was run" without naming what it was run on, so a leg that counted its run-log entry against `runlog-template.md`'s ~350-word bar — inside the same run — could not tick it honestly. The row is scoped to the memo, which is what v17 governs; the log entry's bar is the log's own and is **not** certified here. **superseded**)*; memo delivered as ONE file plus a short chat summary (score line, verdict, buy price, expiry) — never pasted in full into chat
- [ ] Backtest runs only: as-of date stated in the header; hindsight-wall and honest-limitation lines present; every load-bearing source dated ≤ the as-of date
- [ ] Row counts on supplied spreadsheets verified against the extraction; no silently truncated series used
- [ ] Phase 0 requisition printed as a record, or its absence stated with the factors it weakened; topology block carries browser (name · platform · deviceId), folder bridge, verified download destination and the Alpha Vantage count
- [ ] Drawdown and recovery analogues computed from a stated series of ten years or more
- [ ] Carry-forward block last, **fifteen live fields** (the struck `Factor scores E / Q / M / S` row is ROW DELETED and is not counted), from figures already established *(P6.21, corrected v61: read “fourteen fields” against a prose count of fifteen and a table of sixteen rows — three different numbers for one block; **superseded**)*
- [ ] Run-log entry appended to **`stock-analysis-runlog.md` in THE CONNECTED FOLDER** — the canonical location (SKILL.md, “Run log”), with the root read from the session's folder list at Phase 0 and printed in the topology block *(P6.22, corrected v61: this row hard-coded `Downloads/Claude/stock-analysis-runlog.md`. **Superseded** twice over: **rule 1c forbids hard-coded paths outright**, and `data-sources.md` §8 says the verified download destination is `~/Downloads` (the root) — **not** `~/Downloads/Claude` and **not** the connected folder. The path named here existed in neither place; it conflated the export destination with the run log, which are different objects.)* — and committed in the delivery batch; on every fifth entry the skill retrospective delivered as a separate file (SKILL.md "Run log"). **The entry's HEADER FIELDS are verified too, and the as-of stamp by name: run date and `as-of T₀` are both present and both filled, beside route, scope, machine and browser (`runlog-template.md`, entry header)** *(v67 / P10.26: this row verified the entry's LOCATION and its commit batch and nothing whatever about its fields, while the template's header carried no T₀ field to verify — so a backtest entry and a live one read identically until the grading block was appended a session or more later, and the backtest as-of row above, which checks the MEMO header, had no counterpart for the only accumulating state this skill has.)*

---

## 9. Price-Blind Core Rule

The market price is the object being tested, not an input into intrinsic value. A valuation far above or below the current price is acceptable and is often the finding. Never move growth, margins, discount rates, terminal assumptions, warranted multiples or scenario probabilities toward the market merely because an independently derived result looks extreme.
