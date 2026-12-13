# DEFECT REGISTER — stock-analysis

**Generated 2026-08-31 from `pipeline/defects.py` inside `stock-analysis-v61.skill`.**
This file is a READ-OUT. The register itself is code that ships in the package, C11 protects
it from silent deletion, and **C14** fails the build if a row marked FIXED does not name a test
that exists and contains its probe string, or if a row marked OPEN is deleted.

**94 tracked · 87 FIXED · 7 OPEN.**  By severity: BLOCKING 39 · RECORDED 7 · SERIOUS 48

---

## STILL OPEN

| ID | Sev | Where | What | Note |
|---|---|---|---|---|
| **P6.14** | SERIOUS | `references/memo.md:379 vs :384` | one checklist row requires a post-lock 52-week-low diagnostic in the memo and the row two down forbids ALL price-path statistics; one of them fails its own checklist either way | OWNER'S CALL — v61 marked BOTH rows with a dated UNRESOLVED note naming the other, so a leg cannot follow one without seeing the other; the validity-reconciliation half IS fixed (rule 209's adequacy test replaces it). The 52-week-in-the-memo question itself is not mine to decide. |
| **P7.1** | SERIOUS | `SKILL.md:323, :476` | rule 204 asks a run to state 'which THREE factors did not run and why'; there are TWO scored factors and rule 200 drops only Q on route (c). One factor does not run, not three — the same dissolved-factor arithmetic as P6.20, at two sites nobody had listed |  |
| **P7.2** | SERIOUS | `SKILL.md:792` | 'the bear-case VALIDITY RECONCILIATION's operating-scenario test applies cell by cell' — the last live reference to the object rule 209 (SKILL.md:1003) says it REPLACES. Left standing because it names an operating-scenario test whose home in 209 is not stated |  |
| **P7.3** | BLOCKING | `references/valuation.md:332 vs SKILL.md:430` | TWO different EXHAUSTIVE lists for one gate: valuation.md §5.1 lists five own-beta dropout limbs including 'a plainly broken regression'; 202d says structural means exactly four named things and calls that list exhaustive — and 'a plainly broken regression' is the undefined phrase 202d was written to kill |  |
| **P7.4** | SERIOUS | `references/data-sources.md:284-291 vs SKILL.md:696` | the Alpha Vantage budget table's 'Hard ceiling, any single run | 5' against rule 220's measured 'a route-(c) F1 run costs 3 Alpha Vantage calls, down from 5' — two numbers describing the same run |  |
| **P7.5** | SERIOUS | `pipeline/sources.py` | sources.failed() calls pin(), never pin_for_route(), so on route (a) it names the route-(c) provider and endpoint to the operator (failed('guidance_history') says 'bigdata' on an attended run). failed() has no route parameter |  |
| **P7.6** | SERIOUS | `scripts/f1_engine.py:82` | ntm_weights raises a plain ValueError with no .code, so interventions.Handler cannot classify it; next_fy_end's new calendar.next_fy_gap guard catches the common path before it but the bare raise remains |  |

---

## CLOSED

### P1 — The gate  (12 closed)

| ID | In | Where | What | Proved by |
|---|---|---|---|---|
| P1.1 | v60 | `pipeline/consistency.py` | C10 never ran: the C9 subprocess payload had no 'comp' key and the reader did a.get('comp') or [] — PASS printed without executing, v53..v59 | `pipeline/test_regression.py` |
| P1.2 | v60 | `pipeline/regression.py` | C11 tokenised .md only, so a provider dropped from sources.py — the file its own docstring names — was invisible | `pipeline/test_regression.py` |
| P1.3 | v60 | `pipeline/consistency.py` | C12 fenced the version header (45k chars) of a Phase-0 surface read in full (563k chars); seven names carried prior-run levels | `pipeline/test_crossrules.py` |
| P1.4 | v60 | `pipeline/consistency.py` | C8 compared 38 of 67 files while printing 'byte-for-byte', omitting scripts/release.sh itself | `pipeline/test_regression.py` |
| P1.5 | v60 | `pipeline/consistency.py` | C7 failed OPEN on any package name its regex could not parse | `pipeline/test_regression.py` |
| P1.6 | v60 | `scripts/release.sh` | C13 ran against the WORKING TREE — rule 219's exact prohibition, the combination v43 shipped | `pipeline/test_crossrules.py` |
| P1.7 | v60 | `pipeline/crossrules.py` | open_decisions() built out=[], called check() and discarded the result — it always returned [] | `pipeline/test_crossrules.py` |
| P1.8 | v60 | `pipeline/consistency.py` | C0 had no floor for C7, C10 or C13 — which is why C10's empty denominator was invisible for seven releases | `pipeline/test_regression.py` |
| P1.9 | v60 | `pipeline/consistency.py` | C12's own header regex carried the same \s? hole as assert_clean: a price with two spaces printed 'security prices: none' | `pipeline/test_sources.py` |
| P1.10 | v60 | `pipeline/regression.py` | the shrink check had no excuse mechanism, so a principled reduction could only ship by ignoring the gate | `pipeline/test_regression.py` |
| P1.11 | v60 | `pipeline/regression.py` | C11 could not see a MODULE REFERENCE vanish — it could not see its own module leave the rulebook | `pipeline/test_regression.py` |
| P1.12 | v60 | `SKILL.md` | sources.read_labelled and read_short_interest_page are on C5's mandate list and were named nowhere in the rulebook | `pipeline/test_sources.py` |

### P2 — v59's own four fixes  (4 closed)

| ID | In | Where | What | Proved by |
|---|---|---|---|---|
| P2.1 | v60 | `pipeline/sources.py` | the discount-rate stack was half-fixed: the five FIELDS moved pre-lock, the two SERIES beta_own is computed from did not | `pipeline/test_sources.py` |
| P2.2 | v60 | `SKILL.md + pipeline/receptivity.py` | the 217b mandate row still said plan(ticker, phase); short_interest was emitted pre-lock while pinned post-lock | `pipeline/test_sources.py` |
| P2.3 | v60 | `pipeline/sources.py` | assert_clean regressed \s* to \s?; QUOTE_RE left dead with the whitespace test still pointing at it; strip/detect failed open together | `pipeline/test_sources.py` |
| P2.4 | v60 | `pipeline/sources.py` | page_masked was the allowlist v49 destroyed by counter-example, rebuilt one function later | `pipeline/test_sources.py` |

### P3 — The acceptance instrument  (3 closed)

| ID | In | Where | What | Proved by |
|---|---|---|---|---|
| P3.1 | v60 | `pipeline/acceptance.py` | _pinned required BOTH E legs floored, so two legs 52.8pp apart on pw6 returned PASS on a headline of 0.00 | `pipeline/test_acceptance.py` |
| P3.2 | v60 | `scripts/valuation_model.py` | exit_targets solved against f1_at_price, a second F1 with no dividend term — every exit price answered a different equation | `pipeline/test_acceptance.py` |
| P3.3 | v60 | `scripts/valuation_model.py` | 218z row 18 pinned term_roic to zero, so the terminal assumed growth is free forever (+14.4% of base on WM) | `pipeline/test_crossrules.py` |

### P4 — scripts/ — the engine and data layer  (25 closed)

| ID | In | Where | What | Proved by |
|---|---|---|---|---|
| P4.1 | v61 | `scripts/f1_engine.py:310` | i.get('divs_window', 0.0) silently drops the dividend from the 60%-weight hold leg; omitting the key moves F1 6.4 -> 6.1 with no raise | `pipeline/test_engine.py` |
| P4.2 | v61 | `scripts/public_px.py:67` | split_guard builds flags at tol=0.25 while rule 216 severs at SEVERANCE_GAP=0.10, so every distribution in the 10-25% band returns a clean series | `pipeline/test_datalayer.py` |
| P4.3 | v61 | `scripts/macro.py:34,42 edgar.py:198,224,247 primitives.py:84 consensus.py:251,318 receptivity.py:205 envelope.py:61` | ten wall-clock reads where the as-of date belongs; treasury_10y has no as_of parameter at all, so every backtest's discount rate is built from today's 10-year | `pipeline/test_datalayer.py` |
| P4.4 | v61 | `scripts/f1_engine.py:340` | the mandatory rule-213 'weights at the 60/40 cap' sensitivity is silently the 50/50 row whenever the run carries no weight steps, which is the normal case | `pipeline/test_engine.py` |
| P4.5 | v61 | `scripts/valuation_model.py:328` | _interp maps NaN to 0.0, scoring an unmeasurable leg as maximally unfavourable — rule 209a(iii) and the function's own docstring prohibit exactly this (F1 4.6 vs 7.5) | `pipeline/test_engine.py` |
| P4.6 | v61 | `scripts/f1_engine.py:273,289` | when adequacy() returns n_m, run() scores the bear the test just rejected and rails.note states 'bear stands; no rebuild required' | `pipeline/test_engine.py` |
| P4.7 | v61 | `scripts/f1_engine.py:263` | a caller-supplied probs dict bypasses probabilities() and is never checked to be a distribution; {.25,.50,.20} runs clean, F1 6.1 -> 5.6 | `pipeline/test_engine.py` |
| P4.8 | v61 | `scripts/valuation_model.py:316` | min(1.0, eps_cut/fsc) has no lower floor: a bear case with EPS growth returns exit multiple 15.60 against a stated ceiling of 12.00 — above the bull exit | `pipeline/test_engine.py` |
| P4.9 | v61 | `scripts/valuation_model.py:298` | beta_band cannot take the size/illiquidity premia, so the mandatory rule-128 sensitivity brackets a different valuation than the one locked (centre 2.43 vs base 2.14) | `pipeline/test_engine.py` |
| P4.10 | v61 | `scripts/valuation_model.py:251` | the Cholesky's max(1e-12, ...) guards fail open: a non-positive-definite correlation set, or |rho|>1, produces a clean-looking quantile table | `pipeline/test_engine.py` |
| P4.11 | v61 | `scripts/macro.py:36` | treasury_series zips two independently scraped lists; one missing BC_10YEAR element misaligns every later date and truncates the tail, and treasury_10y returns s[-1] | `pipeline/test_datalayer.py` |
| P4.12 | v61 | `scripts/edgar.py:258` | the 10b5-1 flag is searched once per DOCUMENT and stamped on every transaction in it; planned-vs-discretionary is the scored distinction | `pipeline/test_datalayer.py` |
| P4.13 | v61 | `scripts/edgar.py:62` | submissions() reads only filings.recent (EDGAR caps ~1000) and never the shards, so form4s(since=) returns a truncated history presented as complete | `pipeline/test_datalayer.py` |
| P4.14 | v61 | `scripts/macro.py:17` | still carries the pre-v37 C1 defect verbatim: hardcoded /home/claude/_edgar and an import-time makedirs, which edgar.py:27-33 documents as found and fixed | `pipeline/test_datalayer.py` |
| P4.15 | v61 | `scripts/valuation_model.py:292 + f1_engine.py:73` | rates cross a units boundary with no guard: macro emits percent, dcf requires decimal; dcf(r=9.7) returns 0.02/share against 2.43 at r=0.097 | `pipeline/test_engine.py` |
| P4.16 | v61 | `scripts/valuation_model.py:205` | lattice() normalises values keys through norm() but not overrides, so a non-sorted override key is double-counted in Z and the composite is silently understated | `pipeline/test_engine.py` |
| P4.17 | v61 | `scripts/drawdowns.py:63` | rel_depth reports the ABSOLUTE depth as the relative one when the benchmark move is unavailable, indistinguishable from 'the benchmark was flat' | `pipeline/test_datalayer.py` |
| P4.18 | v61 | `scripts/f1_engine.py:113` | group_lock never validates s['against']; any value but the exact string 'G2' moves the weight the other way, and the closed-list defect check still passes | `pipeline/test_engine.py` |
| P4.19 | v61 | `scripts/f1_engine.py:326` | i.get('recognition_share', 0) silently drops the mandatory c = 0 sensitivity row when the key is absent; C20 made the sibling raise for exactly this reason | `pipeline/test_engine.py` |
| P4.20 | v61 | `scripts/edgar.py:166` | latest_results_8k returns the silent-None pair that C14 removed from its sibling exhibit_text — and it is the function that locates the year-1 guidance anchor | `pipeline/test_datalayer.py` |
| P4.21 | v61 | `scripts/drawdowns.py:79,91` | two windows are silently truncated and reported under their full label; reaction_cycles fires on the MOST RECENT print, which is the one that matters | `pipeline/test_datalayer.py` |
| P4.22 | v61 | `scripts/macro.py:19,50 + edgar.py:43,206,232,290` | the fetch layer swallows failures: curl check=False, permanent caching of whatever came back, except Exception: continue, and all-None parse results served for the rest of the run | `pipeline/test_datalayer.py` |
| P4.23 | v61 | `scripts/valuation_model.py:275` | mc() returns basis='DCF (drivers parameterize it directly)' while valuation.md:146 pins the basis to the LOCKED BLEND, and the docstring claims v40 fixed the line | `pipeline/test_engine.py` |
| P4.24 | v61 | `scripts/valuation_model.py:318 + f1_engine.py:279` | horizon_price() is called from nowhere; run() inlines ntm_horizon[k]*ex[k], dropping the net-buyback-yield term SKILL.md:833 names for rule 73 | `pipeline/test_engine.py` |
| P4.25 | v61 | `scripts/drawdowns.py:30 + edgar.py:256` | the row-count receipt is an assert (stripped under python -O) where public_px raises; and a missed owner-name regex collapses every insider to '?', making distinct_buyers read 1 | `pipeline/test_datalayer.py` |

### P5 — pipeline/ — primitives, consensus, sourcing  (14 closed)

| ID | In | Where | What | Proved by |
|---|---|---|---|---|
| P5.1 | v61 | `pipeline/primitives.py:179,315` | two stitched generations restating a period start by one day both survive into series; the 8-quarter tail carries duplicate ends and the TTM sums THREE distinct quarters at full value | `pipeline/test_identity.py` |
| P5.2 | v61 | `pipeline/consensus.py:427` | cross = ann.get(akey) or ann[sorted(ann)[0]] substitutes the OLDEST annual row when the right one is absent or legitimately zero; FY2026 reconciled against 2017, V1 passes | `pipeline/test_consensus.py` |
| P5.3 | v61 | `pipeline/primitives.py:399` | ebit_series detects it resolved a NET interest tag and then adds it as gross; the sign is stamped into the label, never applied. Error = 2x net interest, and EBIT feeds the year-1 anchor | `pipeline/test_identity.py` |
| P5.4 | v61 | `pipeline/primitives.py:504` | next_fy_end projects forward from the filer's LATEST REPORTED year end, so an as-of backtest gets a fiscal year end years after the as-of date; rule 207b's straddle is unbuildable | `pipeline/test_identity.py` |
| P5.5 | v61 | `pipeline/primitives.py:676` | per_share_or_raise swallows the identity raise into ident=None then dereferences it: an unnamed TypeError with no .code, which interventions.Handler logs as unclassified | `pipeline/test_identity.py` |
| P5.6 | v61 | `pipeline/consensus.py:529` | bias_and_resolution takes no as_of (a backtest pools quarters reported after it) and checks MIN_SURPRISES against rows while computing on errs — a bias asserted from one quarter | `pipeline/test_consensus.py` |
| P5.7 | v61 | `pipeline/interventions.py:131` | limb (d) of the promotion gate never executes: promotion_report accepts fixtures and never reads it, so a promotion is eligible while replay_is_clean reports a PASS->FAIL regression | `pipeline/test_interventions.py` |
| P5.8 | v61 | `pipeline/interventions.py:121` | resolution or note logs a resolver FAILURE MESSAGE as a resolution; with P5.7 a resolver outage promotes 'LLM call timed out' into code-adjacent config | `pipeline/test_interventions.py` |
| P5.9 | v61 | `pipeline/envelope.py:40,64` | a missing input returns verdict='UNKNOWN' instead of raising, and the truncated dict then crashes the module's own format_line with KeyError: 'provenance'; assert_no_level passes it | `pipeline/test_envelope.py` |
| P5.10 | v61 | `pipeline/consensus.py:220` | fy_containing always returns a calendar month-end, so quarters_of_fy can never match a 52/53-week filer and the anchor is blocked for that whole class (11 of 33 harvest names) | `pipeline/test_consensus.py` |
| P5.11 | v61 | `pipeline/sources.py:541` | pin_for_route(field,'a') returns a row with no phase and no cost, and plan() only ever calls pin(), so nothing on route (a) is phase-checked; the endpoint is also truncated mid-token | `pipeline/test_sources.py` |
| P5.12 | v61 | `pipeline/receptivity.py:161` | read_short_interest returns days_to_cover=None in an otherwise complete dict, where the sibling reader in sources.py documents the opposite contract | `pipeline/test_sources.py` |
| P5.13 | v61 | `pipeline/consensus.py:447` | normalize_estimate_history documents split_events as [(effective_date, factor)] but primitives.split_events returns the split fact's CONTEXT END, not its ex-date — latent, no caller yet | `pipeline/test_consensus.py` |
| P5.14 | v61 | `pipeline/primitives.py:262,961` | annual_tag_discontinued RETURNS a SourcingRaise rather than raising it, and implied_pe_sanity returns None for a loss-maker; both latent, no caller in the package | `pipeline/test_identity.py` |

### P6 — The specification  (28 closed)

| ID | In | Where | What | Proved by |
|---|---|---|---|---|
| P6.1 | v61 | `SKILL.md:588 vs :602` | non-guider year-1 anchor is TTM in one sentence and 197c's summed quarterly CONSENSUS in the next rule; data-sources.md:113 carries both. 197c says the gap anchored a non-guider ~10% low | `SKILL.md` |
| P6.2 | v61 | `SKILL.md:578 vs six sites` | the guidance window is rule 197's capped window (8 guided periods quarterly / 4 annual, FIRST ISSUANCE ONLY) and 'the last 8 guides' elsewhere; measured at -8.481% / -5.740% / +9.712% | `SKILL.md` |
| P6.3 | v61 | `references/data-sources.md:376` | still mandates the REALIZED-FORWARD trough denominator that rule 40c (v39) deleted as a hindsight object; SKILL.md prices the split at +0.6 to +0.9 of F1 on MUSA | `references/data-sources.md` |
| P6.4 | v61 | `references/data-sources.md:371` | routes beta, shares and the fiscal calendar through COMPANY_OVERVIEW PRE-LOCK — the call rule 202 names 'the worst price-blind-wall hazard in the system' and rule 220 retired | `references/data-sources.md` |
| P6.5 | v61 | `SKILL.md:588 vs :608` | anchor provenance is four stamps in one place (COMPONENT-BRIDGED missing, ~1/3 of the guiding universe) and five in the other; C2's pattern is case-sensitive and its member list omits TTM-BRIDGED | `SKILL.md` |
| P6.6 | v61 | `references/valuation.md:335 vs sources.COMPOSITES` | the industry beta leg is TWO sources or THREE depending on the passage; measured construction spread 0.60 of beta, and the third leg runs on a post-lock call | `references/valuation.md` |
| P6.7 | v61 | `references/data-sources.md:472` | cites sources.PRICE_BEARING_PAGES, which no longer exists, and defers guidance-history to post-lock while the field is pinned pre-lock — a leg following it has NO guidance record at the anchor | `references/data-sources.md` |
| P6.8 | v61 | `references/scoring.md:154 vs :156` | Factor Q's weight is 30% in the heading and 20% in the prose beneath it; memo.md:298 and evidence.md:7 still specify the v5 (0.60E/0.20Q/0.10M/0.10S) carry-forward block | `references/scoring.md` |
| P6.9 | v61 | `references/memo.md:339 vs valuation.md:202` | the pre-delivery checklist verifies TWO central methods; the rule requires FOUR in two independent groups. Every downstream object is built on a different denominator | `references/memo.md` |
| P6.10 | v61 | `references/scoring.md:102` | carries the PRE-209b asymmetry table (flat 0 below 0.5x) against the engine's T_ASYM continuous through the origin; at ratio 0.30 the table gives 0.0 and the engine 1.2 | `references/scoring.md` |
| P6.11 | v61 | `SKILL.md:374 vs research.md:17` | drawdown benchmark is 'Nasdaq-LISTED -> QQQ >=8%' in four places and 218z row 15's 'in that INDEX'; the episode pool, the rule-210 analogue and the bear rail all move with it | `references/research.md` |
| P6.12 | v61 | `references/valuation.md:332 vs :357` | 202c's >3x trigger is market cap 'UP more than ~3x' in one place and 'CHANGED by more than ~3x' in two others; this has already split a pair (WDC, beta 1.20 vs 1.45, Ke 107bp) | `references/valuation.md` |
| P6.13 | v61 | `references/scoring.md:283,291` | the discrete tier tables share their endpoints between two tiers; at ND/EBITDA exactly 3.0x one leg caps Q at 8.0 and the other at 5.5 — 0.75 of score | `references/scoring.md` |
| P6.15 | v61 | `SKILL.md:416` | rule 218's judgment surface still lists 'primitives sourcing', which 217b removed and struck at the other site; the MUSA pair's named dominant failure was both legs hand-rolling a sourcing layer | `SKILL.md` |
| P6.16 | v61 | `references/memo.md:55` | the all-time high is 'split-adjusted' here and raw-close everywhere else; rule 203 records that field='a' moved PEG's ATH and dropped the episode count from three to two | `references/memo.md` |
| P6.17 | v61 | `references/valuation.md:274` | the worked example moves the group weighting to 70/30, beyond rule 213's hard cap of 60/40 (constants.GROUP_W_CAP); a leg copying it produces a weighting the engine refuses | `references/valuation.md` |
| P6.18 | v61 | `references/valuation.md:110` | 211b's weight basis cites rule 207b, which is about bridge metrics; the modelled capital structure is rule 202b. 211b exists because unpinned rate inputs left two floors 8.2% apart | `references/valuation.md` |
| P6.19 | v61 | `SKILL.md:1061` | says exit_targets() holds 'the other three factors'; the function takes one and RAISES on others_contrib — the v33 defect that inflated every exit target by ~$14 | `SKILL.md` |
| P6.20 | v61 | `references/memo.md:242,390` | requires 'three 2-point observables (E, Q and M)'; there are two factors and two defined observables, and M was dissolved in v33. Unexecutable as written | `references/memo.md` |
| P6.21 | v61 | `references/memo.md:286 vs :423` | the carry-forward block is fifteen fields in the prose, sixteen rows in the table beneath it, and fourteen in the checklist that verifies it | `references/memo.md` |
| P6.22 | v61 | `references/memo.md:424` | hard-codes the run-log path to Downloads/Claude/ against SKILL.md:236's connected folder and data-sources.md:196's ~/Downloads root — and rule 1c forbids hard-coded paths outright | `references/memo.md` |
| P6.23 | v61 | `SKILL.md:277` | calls F1 'the 50%-weight factor' where :327 and :342 call it 70% (v33) | `SKILL.md` |
| P6.24 | v61 | `SKILL.md:8 + tabletop.md:79` | C12 names three different objects across the corpus and C13 names two; the tabletop quiz already tags a question (C13.) meaning the older one. A clause that cannot be cited cannot be regression-tested | `SKILL.md` |
| P6.25 | v61 | `SKILL.md:346 vs :657` | rule 200 runs `c` on 'the mechanism axis alone', 217c mandates the full axis and RAISES if it is skipped, and 217c's word 'halves' has no meaning against a discrete +/-1-rung 2-of-3 vote | `SKILL.md` |
| P6.26 | v61 | `references/backtesting.md:71` | 'the three Tier-1 observables' — the same dissolved-factor arithmetic as P6.20 | `references/backtesting.md` |
| P6.27 | v61 | `references/tabletop.md:60` | Q30 asks blind readers to name 'what four judgments remain', testing the stale 218 list P6.15 describes | `references/tabletop.md` |
| P6.28 | v61 | `references/valuation.md:330 vs :335` | 'Peers no longer feed the discount rate in any way' stands beside a three-source list whose third source is a named peer set — the prose half of P6.6 | `references/valuation.md` |
| P6.29 | v61 | `references/scoring.md:325` | the comparison tie-break rungs are compound 'and' tests that do not resolve a split; where A has the higher c and B the stronger class, rung 2 is satisfied by neither | `references/scoring.md` |

### P7 — Found during the v61 fix pass  (1 closed)

| ID | In | Where | What | Proved by |
|---|---|---|---|---|
| P7.7 | v61 | `pipeline/regression.py` | C11's `numbered rule` pattern could not tell a rule citation from a BOLDED QUANTITY: it blocked the v61 release by reporting rules '38' and '52' as lost, when what had gone was the v60 header's '**38 of 67 files**' and '**52.8pp**'. A gate that cries wolf is a gate people bypass | `pipeline/test_regression.py` |
