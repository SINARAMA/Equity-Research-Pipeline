# LOOP STATE

    STATUS: RUNNING
    CURRENT VERSION: v64
    PASSES COMPLETED: 1          <- passes completed IN THIS LOOP; the loop opened at v63
    CONSECUTIVE CLEAN PASSES: 0
    LENSES USED: L1 (arithmetic and units)

Two consecutive CLEAN passes under **different** lenses ends the loop. One is not evidence — a
pass that finds nothing may simply be a pass that did not look. Hard stop at pass 8 regardless.

A pass is CLEAN when all three hold: it added **zero** new OPEN rows to `pipeline/defects.py`,
`scripts/release.sh` succeeded, and `scripts/manifest.sh` reports the new package MATERIALLY
IDENTICAL to its predecessor.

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

## Still open at v64 — 28 rows

Seven carried in (P6.14, P7.1–P7.5, P7.10) and twenty-one opened by pass 5: P8.1, P8.9, P8.14,
P8.17, P8.19, P8.20, P8.21, P8.27, P8.31, P8.34, P8.44, P8.45, P8.50, P8.51, P8.53, P8.54,
P8.56, P8.65, P8.67, P8.79, P8.80. **Five are BLOCKING: P7.3, P7.10, P8.1, P8.19, P8.21.**

| ID | Sev | What |
|---|---|---|
| P6.14 | serious | **OWNER'S CALL — do not decide.** One checklist row requires a post-lock 52-week-low diagnostic in the memo; the row two down forbids all price-path statistics. |
| P7.1 | serious | Rule 204 asks a run to state "which THREE factors did not run"; there are two scored factors and rule 200 drops only Q on route (c). |
| P7.2 | serious | `SKILL.md:792` is the last live reference to the bear-case validity reconciliation, which rule 209 says it replaces. |
| P7.3 | **blocking** | Two different "exhaustive" lists for one gate: `valuation.md` §5.1's five own-beta dropout limbs against 202d's four. |
| P7.4 | serious | The Alpha Vantage budget table's "hard ceiling 5" against rule 220's measured "3 calls per route-(c) F1 run". |
| P7.5 | serious | `sources.failed()` calls `pin()`, never `pin_for_route()`, so on route (a) it names the route-(c) provider. |
| P7.10 | **blocking** | **ARCHITECTURAL, owner's call.** `consensus.py` writes its vendor cache inside the package and 10 files ship inside the skill under C8's byte check. |
| P8.1 | **blocking** | `test_identity` still depends on live `data.sec.gov` for seven filers. **Neither leg closed it** — see below. |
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

**P8.1 is the one thing neither leg fixed, and the merge did not fix it either.** The first leg
made the live-filer block a function, called last, fixture-first: the 16 offline checks that a
denied CONNECT used to destroy now run and report, and with no fixture and no network the suite
still FAILS and the build still stops. The second leg made it SKIP instead — a third `N skipped`
column, every skip printed and named, none counted as a pass — so an off-network operator can
build. **The merge kept the first.** A release that cannot execute its integration evidence has
not verified it, which is C0's argument one level up; and the second leg's summary line would
have broken `release.sh`'s own receipt, because P8.2 anchored `suite_count` to a whole-line
`N passed, M failed` and `, K skipped` does not match it. The second leg's design, measurement
and test block are recorded on row P8.1, which stays **OPEN**.

**What actually closes P8.1 is neither design**: one networked run recording the seven
`companyfacts` payloads into `harvest/companyfacts/`, which `test_identity` already prefers over
the network and whose exact command the failing check prints. **They may not be synthesised** —
the expected verdicts (FAST's 0.4955 ratio, POOL's 2009 share counts in thousands) are facts
about real filings, and a fabricated fixture would make the test tautological.

Suites: **675 checks across eleven files**, up from 452 at v63. All eleven pass.
`f1_engine.selftest()` and `constants.conformance_report()` both pass after being strengthened.

Pass 5 is **NOT CLEAN**: it added twenty-one new OPEN rows and the manifest against v63 says
CHANGED. `scripts/release.sh v64 .` succeeded and the negative control fails the gate on the
tampered package, which are the other two conditions. A pass that finds 77 confirmed defects
under a lens the corpus had never been read with is not supposed to be clean.

**Next pass takes L2 (failure modes and silent defaults). Do not repeat L1.**
