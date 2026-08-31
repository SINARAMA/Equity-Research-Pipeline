# LOOP STATE

    STATUS: RUNNING
    CURRENT VERSION: v64
    PASSES COMPLETED: 1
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
| 5 | v63 → v64 | 55 | 44 | **L1, arithmetic and units.** Five readers, disjoint groups, every formula recomputed against the rule that mandates it. The gate was the worst of it: C14's promise that deleting an OPEN row fails the build was a floor on a total count with thirteen rows of slack, so it could never bind. C11's two limbs read two different corpora. The canary tested one check while the gate had fifteen. And C11 then blocked this very build over `**98 tracked`, reading the register's own count as rule 98 — P7.7's negative discriminator going stale exactly as a hand-maintained list does. |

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

| Pass | Lens | Found | Fixed | Carried | CLEAN? | Version | Negative control |
|---|---|---|---|---|---|---|---|
| 5 | L1 · arithmetic and units | 55 | 44 | 19 | **NO** | v64 built, gate PASS | PASS — and strengthened: it now plants two independent losses (Kenneth French *and* a deleted OPEN row) and requires both limbs to fire by name (P8.47) |

Pass 5 is **NOT CLEAN**, on two of the three counts: it added twelve new OPEN rows, and the manifest
diff against v63 says CHANGED. The third holds — `scripts/release.sh v64 .` succeeded, on the second
attempt, the first having been aborted by C11's own defect (P8.55). A pass that finds
33 confirmed defects under a lens the corpus had never been read with is not supposed to be clean,
and the loop's own note is the right reading of it — *a pass that finds nothing may simply be a pass
that did not look.*

**Next pass takes L2 (failure modes and silent defaults).** Do not repeat L1.
