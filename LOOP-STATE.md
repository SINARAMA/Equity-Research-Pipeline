# LOOP STATE

    STATUS: RUNNING
    CURRENT VERSION: v63          <- v64 was NOT built; see "Why no package shipped" below
    PASSES COMPLETED: 1
    CONSECUTIVE CLEAN PASSES: 0
    LENSES USED: L1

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
| 5 | (this loop) | — | — | — |

## Still open at v63

| ID | Sev | What |
|---|---|---|
| P6.14 | serious | **OWNER'S CALL — do not decide.** One checklist row requires a post-lock 52-week-low diagnostic in the memo; the row two down forbids all price-path statistics. Both now carry a dated UNRESOLVED note naming the other. |
| P7.1 | serious | Rule 204 asks a run to state "which THREE factors did not run"; there are two scored factors and rule 200 drops only Q on route (c). |
| P7.2 | serious | `SKILL.md:792` is the last live reference to the bear-case validity reconciliation, which rule 209 says it replaces. |
| P7.3 | **blocking** | Two different "exhaustive" lists for one gate: `valuation.md` §5.1's five own-beta dropout limbs against 202d's four, and §5.1 still carries "a plainly broken regression" — the undefined phrase 202d was written to kill. |
| P7.4 | serious | The Alpha Vantage budget table's "hard ceiling 5" against rule 220's measured "3 calls per route-(c) F1 run". |
| P7.5 | serious | `sources.failed()` calls `pin()`, never `pin_for_route()`, so on route (a) it names the route-(c) provider to the operator. |
| P7.10 | **blocking** | **ARCHITECTURAL, owner's call.** `consensus.py` writes its vendor cache inside the package (2 files per company) and 10 files ship inside the skill under C8's byte check. State does not belong inside the artifact. |
| P7.6 | serious | `f1_engine.ntm_weights` raises a bare `ValueError` with no `.code`, so `interventions.Handler` cannot classify it. |

## Pass log

_(append one row per pass: number · lens · found · fixed · carried · CLEAN? · version built ·
negative control result)_

| Pass | Lens | Found | Fixed | Carried | CLEAN | Version built | Negative control |
|---|---|---|---|---|---|---|---|
| 5 | **L1 · arithmetic and units** | 35 | 24 | 19 open (11 new + 8 prior) | **NO** | **none — build blocked, see below** | **PASS** — the gate still caught the Kenneth French removal, before and after every change |

**Pass 5 — the lens worked, and the instrument stopped the pass.**

Five auditors over five disjoint file groups, each asked one question: *does every formula
recompute against its own docstring and against the rule that mandates it?* Thirty-three defects,
every one with an executed numeric reproduction. Two more surfaced during the fixing (P8.34, P8.35).
**Ten of the thirty-five are BLOCKING, and six sit in the two instruments the project trusts most:
the acceptance comparator that decides whether a pair ships, and the build path that gates it.**

Four passes of reading had not reached any of them, because none is a contradiction between two
passages or a missing raise — they are **arithmetic that runs, returns a plausible number, and is
wrong**. That is the class the rotation exists to reach.

Suites: **514 checks across eleven files**, up from 452. Ten of eleven pass. `f1_engine.selftest()`
12/12 and `constants.conformance_report()` 16/16, both after being strengthened.

### Why no package shipped

`scripts/release.sh` cannot complete in this environment, and the cause is registered as **P8.1
(BLOCKING, OPEN)**: `pipeline/test_identity.py` is a **live integration test against
`data.sec.gov`** sitting in the eleven-suite list that gates every release, `xbrl.companyfacts` has
no cache, and no companyfacts fixture has ever existed in git. This environment's network policy
denies `data.sec.gov` (403 on CONNECT), so the build aborts at suite 2/11.

The gate's verdict therefore depends on a third party's uptime and the operator's network policy,
and **no offline operator can build or verify the package at all** — against lens L8's own contract
that the chain runs "with no network and no terminal".

v64 closed the collateral half: the live block now runs LAST, reads a fixture where one exists, and
fails with a **classified, actionable** error instead of a bare urllib traceback. **0 checks ran
before; 16 run and pass now.** Nothing is skipped — with no fixture and no network the suite still
fails and the build still stops, which is correct: the evidence really is missing.

**What unblocks it is one networked run**, recording the seven `companyfacts` payloads into
`harvest/companyfacts/` (the failing check prints the exact command). **They may not be
synthesised**: the expected verdicts — FAST's 0.4955 ratio, POOL's 2009 share counts in thousands —
are facts about real filings, and a fabricated fixture would make the test tautological, which is
"a fix without a test" wearing a test's clothes.

`STATUS` is left **RUNNING**, not BLOCKED, deliberately: nothing here needs an owner decision to
proceed, and the next scheduled run — given SEC access — can build v64 from this tree and carry on.
Every fix below is committed, tested and pushed; only the packaging step is outstanding.

### Two things that need the owner, neither decided here

- **P8.21 (BLOCKING, OPEN) — section 5 reserves it.** `RAW_LEG_TOL` 0.05 was never made
  commensurable with `HEADLINE_TOL` 0.5: against the engine's own anchor tables **5pp of `pw6` buys
  up to 1.7 points of F1**, so switching to the raw basis *relaxes* the ship test by about 3×
  exactly where it is meant to tighten it — a pair publishing F1 1.2 against 2.9 returns
  `PASS (raw)`. The code matches `SKILL.md:732`; the defect is that the two tolerances were
  pre-registered independently and never reconciled. Two defensible resolutions are recorded in the
  register row. **Not touched.** (`P8.22`, in the same file, is a plain coding defect and was fixed.)
- **P7.10 and P6.14** carry over unchanged from v63, still the owner's.

### Still open at v63/v64 — 19 rows

Eight carried from before (P6.14, P7.1–P7.6, P7.10) and eleven new: P8.1, P8.9, P8.14, P8.16,
P8.17, P8.19, P8.20, P8.21, P8.27, P8.31, P8.34.

Three of the new ones are **PLAUSIBLE rather than confirmed, and two of them are unfinishable
without network** — which is P8.1 charging interest: P8.20 (does a real filer tag one split under
two context ends?) needs one `companyfacts` fetch, and P8.17 (does Damodaran print D/E and tax as
percentages?) needs one page read. Both auditors refused to assert a format they had not read.

Two more deserve a second look next pass:
- **P8.27** — row `P1.10` is marked FIXED against a test whose probe (`registry keys extracted by
  ast`) has nothing to do with the shrink limb it claims to repair. **C14 cannot tell a probe that
  exercises a fix from one that merely appears in the same file**, and seven other v60 rows share
  that probe. Whether each tests the row it is attached to has not been audited.
- **P8.19** — the derived-EBIT GROSS branch ships an uncertified subtotal bridge that
  `certify_annual_bridge` scores 40% wrong on the PPG shape, while the NET branch three lines below
  refuses on identical data. Registered, not fixed: no fixer owned `primitives.py` this pass.
