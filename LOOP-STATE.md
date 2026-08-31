# LOOP STATE

    STATUS: RUNNING
    CURRENT VERSION: v70
    PASSES COMPLETED: see the table below — THIS COUNTER IS STALE AND IS NOT BEING GUESSED AT.
                 It has read 3 since the loop opened at v63 while the table below runs to pass 5
                 and pipeline/defects.py carries part headers for pass 6 (L2), pass 7 (L3) and
                 pass 8 (L4). Three bookkeeping surfaces, three different answers. FOUND during
                 pass 9 and DELIBERATELY NOT REPAIRED: the owner fixed pass 9's scope to the
                 package/tree divergence and nothing else, and picking a number here would be
                 inventing one. It wants its own row in pipeline/defects.py and did not get one
                 for the same reason. Recorded here so it cannot be lost.
    CONSECUTIVE CLEAN PASSES: 0
    LENSES USED: L1 (arithmetic and units) · L2 (failure modes and silent defaults) ·
                 L3 (determinism and the as-of wall) · L4 (cross-rule contradiction) —
                 L4 read off pipeline/defects.py PART 11, not off this line, which had not
                 recorded it. Pass 9 used NO lens: its scope was fixed by the owner.

Two consecutive CLEAN passes under **different** lenses ends the loop. One is not evidence — a
pass that finds nothing may simply be a pass that did not look. Hard stop at pass 12 regardless.

The cap was 8, which is the number of lenses in `references/lenses.md`, so a loop that spends a
pass on anything else — a re-run, a blocked pass, a pass whose fixing outgrew its session — could
reach the cap with lenses never used. 12 gives all eight room to run at least once. **The cap is
not the stop condition and raising it does not weaken one:** two consecutive CLEAN passes under
different lenses remains the terminator and still ends the loop the moment it happens.

A pass is CLEAN when all **four** hold: it added **zero** new OPEN rows to `pipeline/defects.py`,
`scripts/release.sh` succeeded, `scripts/manifest.sh` reports the new package MATERIALLY
IDENTICAL to its predecessor, and **`scripts/shipcheck.sh` passes** — the committed `.skill`
re-derives from the tree at HEAD.

The fourth condition arrived in v69 (P11.74). It was three, and all three could hold on a pass
whose work never reached the artifact: v68 shipped a package carrying 299 register rows and zero
P11 rows while the tree carried 373, 27 of 90 entries differing in content. The definition here
and the one in `.claude/skills/audit-loop/SKILL.md` §7 are one statement — change both or
neither.

---

## Where the loop starts

**v63.** 98 defects tracked, 90 FIXED (each naming a test that carries its probe), **8 OPEN**.
Suites: 452 checks across eleven files.

The three passes so far, for calibration — each found defects the previous could not see, which is
why the lens must rotate:

| Pass | Version | Found | Fixed | Note |
|---|---|---|---|---|
| 1 | v59 → v60 | 89 | 15 | The gate itself was defective in eight places. C10 had been hard-wired to pass for seven releases; C11 could not see `pipeline/sources.py`, the file its own docstring names as what broke. Three of v59's four headline fixes did not work. |
| 2 | v60 → v61 | 6 new | 68 | Fixed the engine, the pipeline and 28 of 29 specification contradictions. Six new defects surfaced *during* the fixing. |
| 3 | v61 → v62 | 1 | 1 | Packaged the loop. The first thing the packaging found was **P7.8 in `release.sh` itself**: a relative outdir wrote the package into a temp dir that was then deleted, `zip` returned 0 so the guard never fired, and the build printed "built" with an empty size. Latent since v44; no reading pass found it, because every previous build used the default outdir. It appeared the moment the layout changed. |
| 4 | v62 → v63 | 3 | 2 | Measuring an architecture question found three defects no reading pass had: `primitives.py` — a RUNTIME module — fell back to `/home/claude/v37/scripts`, a path inside a cloud session reclaimed months ago (P7.9); all four harvest tools had the same (P7.11); and `consensus.py` writes its vendor cache INSIDE the package, two files per company, ten shipped (P7.10, left OPEN — architectural). |
| 5 | v63 → v64 | 79 | 59 | **L1, arithmetic and units — and the first pass run TWICE, twin-blind.** Two legs on the same corpus, neither seeing the other; 15 defects found by both, 47 by one only, and this release is their union. The gate was the worst of it: C14's promise that deleting an OPEN row fails the build was a floor on a total count with thirteen rows of slack, so it could never bind. C11's two limbs read two different corpora. C12's two limbs read two different decimals. The canary tested one check while the gate had fifteen. The build's suite receipt was prose-matching, not parsing, and `fail()` deleted a package it had not created. |

## Still open at v64

19 rows. Two BLOCKING, both carried and both reserved to the owner. Twelve of the nineteen were
opened by this pass and are recorded rather than repaired — five of them deliberately, because
deciding them is section 5's business and not a pass's.

| ID | Sev | What |
|---|---|---|
| P7.10 | **blocking** | the consensus cache is WRITTEN INSIDE THE PACKAGE at run time (2 files per company) and 10 files for 5 tickers SHIP inside the skill, byte-verified by |
| P7.3 | **blocking** | TWO different EXHAUSTIVE lists for one gate: valuation |
| P6.14 | serious | one checklist row requires a post-lock 52-week-low diagnostic in the memo and the row two down forbids ALL price-path statistics; one of them fails it |
| P7.1 | serious | rule 204 asks a run to state 'which THREE factors did not run and why'; there are TWO scored factors and rule 200 drops only Q on route (c) |
| P7.2 | serious | 'the bear-case VALIDITY RECONCILIATION's operating-scenario test applies cell by cell' — the last live reference to the object rule 209 (SKILL |
| P7.4 | serious | the Alpha Vantage budget table's 'Hard ceiling, any single run | 5' against rule 220's measured 'a route-(c) F1 run costs 3 Alpha Vantage calls, down  |
| P7.5 | serious | sources |
| P8.65 | serious | the bias resolution floor took HALF A TICK IN TOTAL for a statistic built by differencing two independently rounded fields, where rule V5 states half  |
| P8.67 | serious | 218(ii)'s giveback corridor combined with the v40 min(midpoint, ceiling) cap puts the BASE terminal margin BELOW the BEAR terminal margin whenever a d |
| P8.56 | serious | companyfacts() did a bare urlopen with no cache and no coded raise, so an unreachable data |
| P8.50 | serious | bear_exit_multiple's LIVE DOCSTRING still states the unclamped rule 'position = ceiling - (ceiling-floor) * min(1, cut/full_scale)' that v61/P4 |
| P8.34 | serious | run() still reads i |
| P8.20 | recorded | split_events deduplicates FILINGS, not split EVENTS — its key is the XBRL context end — so one split disclosed under two contexts emits two rows and p |
| P8.44 | recorded | beta_band(band=0 |
| P8.45 | recorded | tv_share = pv_tv/(pv+pv_tv) excludes net_cash, so on Inputs(net_cash=500) the two readings are 0 |
| P8.14 | recorded | resolve() concatenates EVERY unit bucket of a tag into one point list, so for a dual-currency IFRS filer (NVO files DKK; companyfacts can carry a USD  |
| P8.51 | recorded | P8 |
| P8.53 | recorded | P8 |
| P8.54 | recorded | next_fy_end's docstring says f1_engine |

**Reserved to the owner, not decided here:** P6.14 (the 52-week diagnostic), P7.3, P7.10,
P8.65 (V4's half-a-tick-total against V5's half-a-tick-per-field — and note its motivating
JBHT flip turned out to be P8.18's own bug, so the row's evidence was corrected in place),
P8.67 (the giveback corridor can put base below bear), P8.44 (which of valuation.md:353 and
:376 governs the beta band), P8.45 (rule 213's TV-share denominator).

**Unresolvable in this environment:** P8.20 and P8.14 both need one live `data.sec.gov`
payload, and the network policy here refuses that host. Each row names the exact fetch that
would settle it.

## Pass log

_(append one row per pass: number · lens · found · fixed · carried · CLEAN? · version built ·
negative control result)_

## Still open at v66 — 27 rows

Seven carried in (P6.14, P7.1–P7.5, P7.10) and twenty opened by pass 5: P8.9, P8.14,
P8.17, P8.19, P8.20, P8.21, P8.27, P8.31, P8.34, P8.44, P8.45, P8.50, P8.51, P8.53, P8.54,
P8.56, P8.65, P8.67, P8.79, P8.80. **Four are BLOCKING: P7.3, P7.10, P8.19, P8.21.** P8.1 CLOSED in v65 — the gate runs offline.

| ID | Sev | What |
|---|---|---|
| P6.14 | serious | **OWNER'S CALL — do not decide.** One checklist row requires a post-lock 52-week-low diagnostic in the memo; the row two down forbids all price-path statistics. |
| P7.1 | serious | Rule 204 asks a run to state "which THREE factors did not run"; there are two scored factors and rule 200 drops only Q on route (c). |
| P7.2 | serious | `SKILL.md:792` is the last live reference to the bear-case validity reconciliation, which rule 209 says it replaces. |
| P7.3 | **blocking** | Two different "exhaustive" lists for one gate: `valuation.md` §5.1's five own-beta dropout limbs against 202d's four. |
| P7.4 | serious | The Alpha Vantage budget table's "hard ceiling 5" against rule 220's measured "3 calls per route-(c) F1 run". |
| P7.5 | serious | `sources.failed()` calls `pin()`, never `pin_for_route()`, so on route (a) it names the route-(c) provider. |
| P7.10 | **blocking** | **ARCHITECTURAL, owner's call.** `consensus.py` writes its vendor cache inside the package and 10 files ship inside the skill under C8's byte check. |
| P8.19 | **blocking** | The derived-EBIT GROSS branch ships an uncertified subtotal bridge that `certify_annual_bridge` scores 40% wrong on the PPG shape, while the NET branch three lines below refuses on identical data. |
| P8.21 | **blocking** | **OWNER'S CALL.** `RAW_LEG_TOL` 0.05 was never made commensurable with `HEADLINE_TOL` 0.5, so switching to the raw basis *relaxes* the ship test about 3× exactly where it should tighten it. Two defensible resolutions are in the register row. Not touched. |
| P8.67 | serious | **OWNER'S CALL.** 218(ii)'s giveback corridor can put the BASE terminal margin below the BEAR one. |

The other seventeen are RECORDED or SERIOUS rows with their evidence in `pipeline/defects.py`.
Three cannot be finished in this environment for the reason each names.

## Pass log

_(append one row per pass: number · lens · found · fixed · carried · CLEAN? · version built ·
negative control result)_

| Pass | Lens | Found | Fixed | Carried | CLEAN | Version built | Negative control |
|---|---|---|---|---|---|---|---|
| 5 | **L1 · arithmetic and units** | 79 | 59 | 28 open (21 new + 7 prior) | **NO** | **v64** | **PASS** — and strengthened: the canary now plants two independent losses (Kenneth French *and* a deleted OPEN row) and requires both limbs to fire by name (P8.47) |

**Pass 5 was run TWICE, and this is the union of the two legs.**

The pass ran on two branches at once, on the same corpus, under the same lens, with neither leg
seeing the other's work — the same twin-blind shape this project uses for acceptance, applied to
the audit for the first time. One leg is what `main` carried; the other is PR #2, merged here.
The result is the most useful calibration the loop has produced so far:

* **79 distinct defects.** 35 found by the first leg, 55 by the second, and **two found by
  BUILDING THE MERGE** — defects no single leg could have had. **P8.81**: the two legs' own
  fixes met and put both of C14's prior-row limbs to sleep on every real build, so the gate
  printed `PASS [2 limb(s) SKIPPED, NOT VERIFIED]` on the release that shipped the limb.
  **P8.82**: C11 then excused a function that really had been deleted, `valuation_model.total()`,
  on a sentence about Alpha Vantage call budgets that merely contained the word "total" — 96
  segments of the corpus contain it and exactly one carried a marker. The deletion was right
  and the excuse was a coincidence, which is the worse half.
* **15 found by BOTH, independently.** P8.1, P8.3, P8.6, P8.10, P8.11, P8.14, P8.16, P8.18,
  P8.20, P8.24, P8.25, P8.30, P8.32, P8.33, P8.34. Two independent reproductions of one defect
  is the first evidence the loop has that a lens finds *the corpus's* defects and not *a
  reader's*. Both measurements are kept on one row — none was deleted as a duplicate.
* **47 found by ONE leg only** — 20 by the first, 27 by the second. That fraction, 61% of the
  haul reachable by one reader and not the other, is the argument for running a lens twice, and
  it is the number to beat next pass.
* **59 of the 79 are closed with a test that fails before and passes after.** 20 are carried.

**The renumbering, because a register nobody can reconstruct is a register that lies.** Both legs
numbered a fresh `P8` namespace from 1, so fifteen ids named one defect on one side and a
different defect on the other. The trunk's P8.1–P8.35 keep their ids; the fifteen duplicates
merged onto them; the twenty-three colliding second-leg rows moved to P8.56–P8.78; seventeen
whose ids were free kept them. The full mapping is in `pipeline/defects.py`'s PART 8 header.

**Where the two legs' FIXES disagreed, the merge chose in code and registered the losing side.**
Four places. `drawdowns.episodes` — both closed the depth and recovery defects identically and
the qualification gate differently; the merged gate is research.md:17's two triggers where sigma
is measurable and the floor limb alone where it is not, which is the union of both. The
consensus tick — one leg took the field's FINEST print, the other the MODE, each with a real
counter-example against the other; the mode with the cross-field `min` on top answers both and
both legs' test blocks pass against it. `receptivity._drift` — a named `None` against a coded
raise; the named `None` shipped because a raise takes BREADTH down with it, and the other
argument is **P8.79**. `ddm(g_term)` — the shared growth guard shipped, and whether the DDM path
should additionally refuse a negative terminal growth is **P8.80**.

**P8.1 is CLOSED in v65, and by neither leg's design.** Both legs argued about what to do when
the seven `companyfacts` payloads are MISSING — one failed loudly and still blocked the build,
the other skipped and unblocked it by not running the evidence. Neither made them present.
Measured with every outbound socket, DNS lookup and `urlopen` blocked: **v63 emitted 0 checks,
v64 emitted 23 with 1 failure and 0 of the 26 live-filer checks, v65 emits 56 with 0 failures
and all 26 live-filer checks, exit 0.** `harvest/companyfacts/` carries the seven payloads
trimmed to the five concepts `primitives` reaches, 22.1 MB down to 329 KB, every value verbatim
and the full-vs-trimmed equivalence proven rather than argued. The network path is
`harvest/refresh_companyfacts.py` and nothing else. *(v64's account of this said "16 run and
pass now"; it does not reproduce and is superseded on the row.)*

Suites: **691 checks across eleven files**, up from 452 at v63. All eleven pass — and all
eleven pass with the NETWORK BLOCKED, which no release before v65 could do.
`f1_engine.selftest()` and `constants.conformance_report()` both pass after being strengthened.

Pass 5 is **NOT CLEAN**: it added twenty-one new OPEN rows and the manifest against v63 says
CHANGED. `scripts/release.sh v64 .` succeeded and the negative control fails the gate on the
tampered package, which are the other two conditions. A pass that finds 77 confirmed defects
under a lens the corpus had never been read with is not supposed to be clean.

**Next pass takes L2 (failure modes and silent defaults). Do not repeat L1.**

<!-- automerge gate verification: a harmless change that must MERGE. -->

<!-- automerge gate verification (good tree): must MERGE. -->

---

## Pass 6 — L2 · failure modes and silent defaults

| Pass | Lens | Found | Fixed | Carried | CLEAN | Version built | Negative control |
|---|---|---|---|---|---|---|---|
| 6 | **L2 · failure modes and silent defaults** | 77 (62 by the audit + 15 by the fix) | 66 | 11 new open + 27 prior = 38 | **NO** | **v67** | **PASS** — both planted losses named, before the pass and again against the shipped v67 |

**The question this lens asks:** where does a MISSING input produce a NUMBER, or a check produce a
PASS, instead of a RAISE? Five auditors over disjoint file groups, every finding reproduced by
execution before it was written down; six fixers over disjoint file sets, every fix carrying a test
run in both directions.

**The haul divides three ways, and the middle one is the reason to run this lens.**

1. **Absent-key defaults** — the smallest group. `run()` read both `probs` and `moves` with `.get`,
   so a run stating no probabilities at all got a fabricated 25/50/25 prior: F1 4.8 against 6.0, pw6
   crossing zero. P4.7's `assert_distribution` guard was satisfied, because a fabricated prior IS a
   distribution.

2. **Checks whose denominator can go to zero unnoticed** — the family, and it reached everywhere.
   `store()` cached an Alpha Vantage rate-limit note as a company's verified earnings record, because
   an empty failure list IS the clean verdict; V7 then certified "constructions agree to 0.00%" on
   exactly those payloads. `per_share_identity` returned clean after checking ZERO periods, releasing
   the ORLY 15:1 break it exists to catch. V1 did not run at all on an absent annual row. The C20
   selftest control passed on any ValueError out of fourteen nested calls. An empty fixture replay
   reported CLEAN. A raise naming no `klass` defaulted to the class that PERMITS promotion.

3. **Three shipped TESTS that asserted the defective behaviour** — the pass's real finding, and a
   failure mode nothing in the register's first eight parts describes. `test_datalayer:496` asserted
   `all(company_leg or market_leg)` and passed only BECAUSE an unmeasurable benchmark read False. The
   P4.2 split fixture declared a 2:1 against a -15% gap and passed only because the factor was never
   checked. `test_receptivity` passed a revisions dict as its percentile leg and passed only because
   the combiner tested truthiness. **A test written from the code's behaviour rather than from the
   rule cannot fail on that behaviour.**

**The gate.** Deleting the whole `REGISTRY['beta_industry']` pin from the shipped package passed C11
clean — the Kenneth-French and Capital-IQ loss class C10 and C11 exist for — because the
deletion-marker excuse asked whether a marker sat NEAR a mention of a token, not whether it NAMED it.
Residual on the real corpus: registry keys 13/88 → 0/88, C-clauses 5/22 → 0/22, rules 19/56 → 7/56.
C1 and C3 excused a whole LINE, and a line here is a 2,900-character paragraph: **12.9% of the
rulebook by character was un-gated**, and this project's authoring style puts a correction note
inside every corrected paragraph, so the un-gated passages were exactly the ones most likely to be
edited next. Now 5.7%. C2 could not see either TTM stamp leave its enumeration — P6.5 was marked
FIXED on a prose probe and its code half never shipped.

**Doctrine 220 had no C1 regression entry at all**, four releases after it shipped, so the
requisition catalogue could name a second provider for six pinned fields and the pre-delivery
checklist could CERTIFY the failover — with Capital IQ, one of the two losses this register was built
around, as its worked example. Four C1 entries now stand behind that, and the one asserting they
fire on v66 is itself a test.

**Two builds were blocked by the same family, one release apart.** P9.76 and P9.77 are the fourth and
fifth turns of P7.7/P8.55/P8.84: this rulebook cites small integers as rule numbers AND bolds small
integers as quantities, so every discriminator between them is a heuristic. This time a byte count
(`**22,134,730`) and a percentage (`**22.0%**`) in two different files vouched for each other. Five
turns say the family will not be closed by patching the regex; the structural answer is for the
version header to stop carrying bolded measurements, which is a decision, not a repair.

**Reserved to the owner under section 5, registered with the cost measured and NOT decided:**
P9.61 (218z row 14, the maintenance-capex pin — D&A unconditionally against a conditional ladder,
two bases 71% apart on one name), P9.62 (rule 40c's absent-episode default, 60% apart on the bear
rail, and valuation.md:407's unanchored terminal margin on an attended run), and the vote arithmetic
in P9.58 — what rule 200's two-of-three vote does with fewer than three resolved reads — which also
blocks P9.68. P9.69 and P9.71 are left OPEN deliberately: P9.69's code is corrected but no test can
reach the state, and P9.71 is a threshold this pass's own fix introduced (`REPORTED_BY_DAYS = 100`)
and wants ratifying rather than assuming.

Pass 6 is **NOT CLEAN**: it added eleven new OPEN rows and the manifest against v66 says CHANGED.
`scripts/release.sh v67 .` succeeded and the negative control fails the gate on the tampered package,
which are the other two conditions. Suites: **898 checks across eleven files**, up from 691, all
green with the network blocked.

**Next pass takes L3 (determinism and the as-of wall). Do not repeat L1 or L2.**

---

## Pass 7 — L3 · determinism and the as-of wall

| Pass | Lens | Found | Fixed | Carried | CLEAN | Version built | Negative control |
|---|---|---|---|---|---|---|---|
| 7 | **L3 · determinism and the as-of wall** | 43 (27 by the audit + 16 by the fix) | 27 | 16 new open + 38 prior = 54 | **NO** | **v68** | **PASS** — both planted losses named, before the pass and again against the shipped v68 |

**The question this lens asks:** this skill supports as-of backtesting, so any wall-clock read
inside a primitive lets a backtest see its own future — and the harder half, for every function
that TAKES an as-of, does it actually FILTER on it, or does it accept the argument and ignore it?
Five auditors over disjoint file groups (registered by the prior run); seven fixers over disjoint
file sets, every fix carrying a test run in both directions.

**The haul divides three ways, and the first one is the reason the lens rotation exists.**

1. **The asymmetry between siblings** — the largest family, and every member of it survived a pass
   that had already fixed its neighbour. v61's P4.3 removed ten wall-clock reads and enumerated the
   sites it knew; it never asked, at any site, whether the function NEXT TO IT had the same
   parameter. `treasury_10y` got a required as-of; **`ff_industry_beta`, the second discount-rate
   leg, took none** — 0.344 of beta against the rulebook's own 0.03 materiality threshold, and **no
   suite in the corpus had ever called it.** Three EDGAR functions fence their window; **`sched13`,
   the sole pinned source for activism, had no upper bound at all.** Two of `primitives`' thirteen
   data functions took a date; **the eleven that did not included the whole per-share chain**, so
   FAST FY2022 EPS came back 0.945 against the day's filed 1.89 and ORLY's 2021 trailing P/E read
   357 against 23.8 — the ORLY 15× error this module exists to eliminate, reached from the far side.

2. **A date accepted and half-applied.** `truncate_series` filtered only the lower half of its own
   split, so the Phase-0 envelope close was today's close while `envelope_test` stamped the as-of
   date beside it — an in-envelope name de-certified out of the acceptance ladder, its provenance
   asserting a date the number did not come from. **`current_fiscal_year` was given the date in v61
   and the defect it was given the date for survived**: the anchor was bit-identical at 12.1431
   across every as-of while the bias was not, so the two halves of 197c answered different years.

3. **Order dependence — the same defect with no clock in it.** A tie in `adequacy()` went to
   whichever reference was typed first in a dict literal: 0.5 of F1, 22% of the bear rail.
   `fy_end_month` took its mode by iterating a **set**, so the tie broke on the small-int hash
   layout and disabled V3 for one vintage in four on the real ROL cache. Which 8-K exhibit became
   the year-1 guidance anchor was decided by list position, and the two index routes disagreed.
   **Where the corpus states no rule for breaking a tie, all of these now RAISE.** Inventing a
   precedence would be deciding what the rulebook does not say, which is section 5's business.

**The build.** The manifest is the fingerprint this loop's own stop condition is computed from, and
its `sort` carried no `LC_ALL=C`: one UNCHANGED package read as 14 changed files under a different
collation — a false "not clean" verdict on the condition the loop exists to reach. And the build
was not reproducible, so the printed sha256 was a build-time stamp rather than a content identity.
**Two builds of one tree are now one package: v68 was built twice and re-derived `02421c03d7f7db05`
both times.**

**What the FIX pass found, which is the argument for the register over a report.** Sixteen more,
none dropped. The durable one: **the as-of clause this pass wrote scanned the markdown corpus and
stopped at the file extension**, while four live call forms sat in `sources.REGISTRY` — which rule
220 makes the one place a field's call is stated, and which a leg reads to make the call.
Extending the clause to the registry found two more the moment it ran. Four signatures moved in one
pass and the check written to catch exactly that had a hole the shape of the file the pins live in.

**The gate cannot see this class at all, and that is registered rather than fixed.** C4 proves a
module reference is still written down, C11 proves a token was not deleted, C5 proves a name still
imports — **none of them asks whether the call AS WRITTEN is a call the code accepts.** Four
mandate rows went stale inside one hour of this pass with C5 passing throughout at its floor of 39.
The suite asks now, over 92 call forms with 37 date-bearing, plus a bind check on all eleven of
217b's mandate rows. The GATE still does not (P10.41, P10.42): widening a gate check's denominator
is a change C0 must be told about in the same breath, and that is a decision, not a repair.

**Reserved to the owner under section 5, registered with the cost measured and NOT decided:**
P10.22 (the Damodaran archive route — a backtest either reads a live vintage into a T0 discount
rate, a hindsight breach propagating into every cell and both exit ladders, or sources an archive
rule 220 and P9.59's own note declare inadmissible; **two competent legs split and neither branch
is compliant**), P10.27 (whether 0.70E + 0.30Q consumes the printed one-decimal factors or the
unrounded ones — 0.035 of score, which flips the published first decimal at a band boundary),
P10.31 (an as-of inside the payload's annual coverage but before the vendor snapshot still reads an
August-2026 consensus into a January analysis; the payload carries no vintage), and P10.40
(`backtesting.md` and the mandated call name two different constructions for one percentile object;
the wall is fixed, the basis is not).

Pass 7 is **NOT CLEAN**: it added sixteen new OPEN rows and the manifest against v67 says CHANGED
(68 differing lines). `scripts/release.sh v68 .` succeeded and the negative control fails the gate
on the tampered package, which are the other two conditions. Suites: **1,044 checks across eleven
files**, up from 898, all green with the network blocked.

**Next pass takes L4 (cross-rule contradiction, spec against spec). Do not repeat L1, L2 or L3.**
One more pass may still end the loop on two consecutive CLEAN passes; the hard stop is pass 12.

---

## Pass 9 · v68 → v69 · NO LENS — scope fixed by the owner

**Found 1 · fixed 1 · carried 0.** One class, registered before it was fixed and closed in the
same pass. Negative control run FIRST and it bit: C10 caught Kenneth French removed from the
registry and C14 caught OPEN row P6.14 deleted, both against `stock-analysis-v69.skill`.

**P11.74 — the committed package is not required to re-derive from the tree at HEAD.** C8 proves
the package under test is byte-identical to the tree it was built from, and it proves that for
*whatever package it is handed*: a package built from an older tree passes C8 against that older
tree, a rebuild of today's tree passes C8 against today's tree, and the two are different
packages. Nothing compared the artifact **committed to the repo** against a rebuild from HEAD.

Measured on main at `8dfcc06`: committed `stock-analysis-v68.skill` `02421c03d7f7db05e` against a
rebuild of `a1c7ae06bfa917af`, **27 of 90 entries differing in content with an identical entry
set** — no file added, none removed, so nothing inside the package named the drift. The register
was the measurable half: **299 rows and zero P11 rows shipped, against 373 on the tree.** The
whole of pass 8 — 72 rows — plus P11.73 was on the tree and in no artifact anyone could install.

Closed by `scripts/shipcheck.sh`, which rebuilds the newest committed `.skill` from the tree at
HEAD through release.sh's **own extracted** `build_package` (re-typing it is the drift that
produced P8.6, P8.55 and P9.13, and a build path it cannot extract is a refusal, never a fallback
to a local copy), into an absolute `mktemp -d` (P7.8), and compares entry by entry, naming every
differing file. Fails-before/passes-after: `test_regression` **184/194** with `shipcheck.sh`
stashed, **194/194** with it in place; `shipcheck.sh` itself printed **28 differences** against
the v68 package and **PASS** against v69, same hash `8fa3a010146b4377` on both sides.

A second negative control specific to this fix: the tree was left one commit ahead of the
committed package and `shipcheck.sh` failed, naming `scripts/constants.py` and nothing else. The
plant was reverted.

**The CLEAN definition grew a fourth condition** — `scripts/shipcheck.sh` passes — in
`.claude/skills/audit-loop/SKILL.md` §7 and here. It was three, and all three could hold on a
pass whose work never shipped.

**Not touched, deliberately.** P11.73's `public_px.py` as-of fix was **not** ported from
`claude/stoic-sagan-1fqv2u`; P11.73 stays OPEN. Nothing on the section-5 owner-reserved list was
decided. The lens was not rotated, because the owner fixed the scope.

Pass 9 is **NOT CLEAN**, on one condition of four: the manifest against v68 says CHANGED. It
added zero net new OPEN rows (127 before, 127 after), `release.sh v69 .` succeeded, and
`shipcheck.sh` passes. The CHANGED verdict conflates two things and is worth reading carefully —
this pass's own changes (`shipcheck.sh`, its ten checks, the register row) **and pass 8's entire
never-shipped backlog**, which is the defect being fixed. From v69 forward the predecessor
package is tree-true, so that conflation cannot recur. Suites: **1,354 checks across eleven
files**, up from 1,344, all green.

**Next pass takes L5. Do not repeat L1, L2, L3 or L4** — and pass 9 used no lens, so it consumed
none of them.

---

## Pass 10 · v69 → v70 · NO LENS — maintenance, scope fixed by the owner

**Found 2 · fixed 1 · carried 1.** Negative control run FIRST and it bit, against
`stock-analysis-v69.skill`.

**P11.75 (BLOCKING, FIXED v70) — the shipcheck was enforced by procedure, not by a gate.** v69
added `scripts/shipcheck.sh` and named it a fourth CLEAN condition in §7 of the audit-loop skill
and in this file — two prose surfaces a reader must follow, executed by nothing. P8.6's class,
raised by the pass that built the check against its own fix. **The merge is the enforcement point
now:** the workflow runs shipcheck against the branch's own tree, in a worktree at the pushed
SHA, *before* the merge decision; a branch whose committed `.skill` is not what its tree builds
does not reach `main`, and a branch carrying no shipcheck is refused rather than checked with
`main`'s copy. The merged tree is re-checked *after* the push, where a stale landing turns the
run red by name — blocking there would wedge every concurrent merge, because a `--no-ff` merge of
two legs yields a tree neither leg's package re-derives from. What triggers the workflow is
unchanged. The `release.sh` limb is the weak one and is labelled as such at the site: it catches
only the P7.8 family.

**P11.74's residue, settled.** The v69 report printed 91 entries from the rebuild and 82 from the
comparison and reconciled neither. Benign — **82 regular files + 9 directory entries = 91** — but
nine regular files dropped by a filter print the same two numbers. shipcheck now computes both,
asserts `files + dirs == entries`, cross-checks `is_dir()` against the trailing-slash spelling,
and aborts on either disagreement.

Fails-before/passes-after, one stash per file: `test_regression` **204/207** with
`scripts/shipcheck.sh` at its v69 original, **204/207** with `scripts/release.sh` at its v69
original, **202/207** with `.github/workflows/automerge.yml` at its v69 original, **207/207**
with all three in place.

**P11.76 (SERIOUS) is OPEN and is about this file.** `PASSES COMPLETED` reads 3 and `LENSES USED`
omits L4, while the table above runs to pass 5 and `defects.py` carries part headers for passes
6, 7 and 8. Both fields are operands of the loop's terminator, so a wrong one ends or extends the
audit — P1.8's class in the loop's own bookkeeping. **Deliberately not reconciled:** settling the
true pass number means deciding whether the twin-blind legs of pass 5 count as one pass or two,
which is the owner's call, not a repair.

Pass 10 is **NOT CLEAN**: it added one new OPEN row (P11.76) and the manifest against v69 says
CHANGED. `release.sh v70 .` succeeded and `shipcheck.sh` passes, which are the other two of the
four conditions. Suites: **1,367 checks across eleven files**, up from 1,354, all green.

**Next pass still takes L5** — pass 10 consumed no lens either.
