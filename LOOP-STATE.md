# LOOP STATE

    STATUS: RUNNING
    CURRENT VERSION: v63
    PASSES COMPLETED: 0
    CONSECUTIVE CLEAN PASSES: 0
    LENSES USED: (none)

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
