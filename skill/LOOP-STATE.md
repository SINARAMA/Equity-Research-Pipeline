# LOOP STATE

**THE PASS LOCK — one line, at column 0, and column 0 is load-bearing.** `scripts/passlock.sh`
reads it with `grep -m1 '^IN FLIGHT:'`, so every statement of the grammar in this file is indented
and can never be read as a claim. §0 of `.claude/skills/audit-loop/SKILL.md` runs before anything
else in a pass and STOPS on another leg's claim under 6 hours old; a claim older than 6 hours is
broken, and the break is reported. It is released by §7's **explicit release step at the close of
the pass**, never as a side effect of the trailer commit: a pass that lands more than once keeps
this line SET across every landing, advancing it to the version still to come, and releases only
when it is finished. Releasing at the first landing would write `IN FLIGHT: none` to `main` while
the pass still held the next number, and §6 derives that number from `main` — which is P11.77
re-opened by the rule written to close it. **P11.77 · P11.82.**

IN FLIGHT: none

    the grammar, indented so it is documentation and not a claim:
      IN FLIGHT: <branch> | version <vNN> | claimed <UTC ISO8601> | lens <Ln>
      IN FLIGHT: none

    STATUS: RUNNING
    CURRENT VERSION: v78
    PASSES COMPLETED: 17 — the row count of the pass table below, which is now the one
                 authoritative table. It read 3 from v63 until pass 11 reconciled it (P11.76);
                 three surfaces carried three answers and none of them was 11.
                 **DECIDED BY THE OWNER IN v72, AND THE PENDING MARKER IS GONE:** pass 5 ran
                 twin-blind, two legs over one corpus with neither seeing the other, and it
                 counts as **ONE pass**. THE REASON IS WHAT A PASS CONSUMES AND WHAT IT
                 PRODUCES: **one lens consumed** (L1, arithmetic and units — both legs read the
                 same corpus under it, and the loop's terminator is spent lenses, not spent
                 sessions) and **one release attempted**. Two legs over one lens is one pass
                 that was run twice for agreement, which is what twin-blind IS; counting it as
                 two would spend a lens the audit never spent and would make every later pass
                 number in this file and in `pipeline/defects.py`'s PART headers one low. So
                 the loop has completed **11** through pass 11, in the numbering both surfaces
                 were already written in, and no renumbering is owed anywhere. This field is the
                 pass table's row count and reads **17**, pass 17 being the latest.
    CONSECUTIVE CLEAN PASSES: 0
    LENSES USED: L1 (arithmetic and units, pass 5)
                 L2 (failure modes and silent defaults, pass 6)
                 L3 (determinism and the as-of wall, pass 7)
                 L4 (cross-rule contradiction, pass 8)
                 L5 (prose against code, pass 14)
                 L6 (the gate auditing itself, pass 15)
                 L7 (adversarial replay of the last pass, pass 16)
                 L8 (live fire, pass 17)
                 — one lens per line, and each on ONE line, because the check that reads this
                 field matches the lens against the pass that consumed it and a wrap between
                 them is a match that silently stops binding.
                 Passes 9–13 consumed NO lens: the owner fixed each one's scope.
                 Five passes of fifteen spending no lens is why the cap moved to 40 in v72 — the
                 cap counts passes and the terminator counts lenses.
                 **THE ROTATION IS SPENT. Unused: none — L8 was the last, and pass 17 consumed
                 it.** Eight lenses over seventeen passes. The terminator is unchanged and is
                 now the only thing that can end the loop: two consecutive CLEAN passes under
                 different lenses. **The next pass starts the rotation over at L1**, and the
                 useful question it inherits is whether a second turn of a lens finds what the
                 first could not — pass 5's twin-blind measured 61% of one lens's haul as
                 reachable by one reader and not the other, which is the argument that a
                 second turn is not a re-read. L8 itself is the strongest evidence for the
                 rotation the loop has: it returned **35** confirmed defects from a corpus
                 sixteen reading passes had already been over, because it was the first lens
                 that RAN the code rather than read it.

Two consecutive CLEAN passes under **different** lenses ends the loop. One is not evidence — a
pass that finds nothing may simply be a pass that did not look. Hard stop at pass 40 regardless.

The cap was 8, which is the number of lenses in `references/lenses.md`, so a loop that spends a
pass on anything else — a re-run, a blocked pass, a pass whose fixing outgrew its session — could
reach the cap with lenses never used. 12 gave all eight room to run at least once, and **the
owner raised it to 40 in v72** for the same reason one step further out: passes 9, 10, 11 and 12
each consumed no lens because the owner fixed their scope, so four of the twelve could never
have advanced the terminator, and a cap that binds before the eight lenses are spent stops the
audit on arithmetic rather than on correctness. **The cap is not the stop condition and raising
it does not weaken one:** two consecutive CLEAN passes under different lenses remains the
terminator and still ends the loop the moment it happens, whether that is at pass 13 or pass 39.
**A backstop is all the cap has ever been, and 40 is a backstop rather than a schedule.**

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

Each pass has found defects the previous could not see, which is why the lens must rotate. **The
pass table is in `## Pass log` below and it is the only one** — this section carried a second,
five-row table of its own under the sentence "The three passes so far", which is where the stale
`PASSES COMPLETED: 3` came from. Its rows are now rows of the pass table and its notes are kept
verbatim beneath it, so nothing it said has been dropped.

**v65 and v66 were releases, not passes,** and have no row: v65 closed P8.1 by recording the
`companyfacts` evidence so the gate runs offline, v66 made the gate run in CI. The pass table's
"version built" column records what each pass shipped, not every release.

## Still open at v78 — computed from `pipeline/defects.py`, never asserted

**447 tracked · 311 FIXED, each naming a test that carries its probe · 136 OPEN · 17 of those
BLOCKING.** Pass 17 registered **35** rows (P11.114–P11.148) and closed **30** of them in the same
release, including four of its five BLOCKING ones, so the open count rises by **5** — P11.124,
P11.144, P11.145, P11.147 and P11.148, every one carried deliberately and every one named below
with its next step.

**The BLOCKING count rises 16 → 17 and NOT because a new one is carried:** all four BLOCKING rows
this pass registered are closed. It rises because **P8.20 moved from SERIOUS to BLOCKING on its
own written settling condition**, which pass 17 met from fixtures that had shipped in v65 — see
the row and the pass 17 section below. That is the one severity change in this release and the
claim was left verbatim.

*(The numbers here are v78's and are recomputed by the snippet below, never read off this
paragraph.)*

This section replaces two stale snapshots — "Still open at v64" (19 rows) and "Still open at v66 —
27 rows" — which disagreed with each other and with the register, and an empty duplicate
`## Pass log` heading that sat between them. Every one of the 44 ids those two sections
named was checked against `pipeline/defects.py` before they were removed and **all 44 are carried
there**; the register is the surface C11 and C14 defend, and a hand-maintained copy of it in this
file is a second answer waiting to go stale, which is what it did.

Recompute it rather than reading this paragraph:

```bash
python3 -c "
import sys; sys.path.insert(0,'pipeline'); import defects as X
from collections import Counter
op=[d for d in X.DEFECTS if d['status']=='OPEN']
print(len(X.DEFECTS),'tracked',dict(Counter(d['status'] for d in X.DEFECTS)))
print('open by severity:',dict(Counter(d['severity'] for d in op)))
print('BLOCKING open:',[d['id'] for d in op if d['severity']=='BLOCKING'])"
```

**The 17 BLOCKING open at v78:** P7.3 · P7.10 · P8.19 · **P8.20** · P8.21 · P10.22 · P11.1 ·
P11.18 · P11.19 · P11.20 · P11.32 · P11.39 · P11.40 · P11.47 · P11.48 · P11.49 · P11.73.
**P8.20 is the one that is new to this list and it is not a new defect** — it was carried SERIOUS
for eight releases on the ground that settling it needed one live payload this environment
refuses, and pass 17 settled it from the shipped fixtures instead. **P11.79 is gone from this
list**, closed in v74. **Ten of the sixteen are pass 8's**, which registered 72 rows on `main` and landed none of its
fixes there — see the pass 8 section below, and P11.77. **P11.79 is the one to read first:** it is
a live data-correctness escape on the risk-free rate, it is not fixed, and pass 13 inherits it
with the reproduction already measured.

**Reserved to the owner, not decided here:** P6.14 (the 52-week diagnostic), P7.3, P7.10,
P8.65 (V4's half-a-tick-total against V5's half-a-tick-per-field — and note its motivating
JBHT flip turned out to be P8.18's own bug, so the row's evidence was corrected in place),
P8.67 (the giveback corridor can put base below bear), P8.44 (which of valuation.md:353 and
:376 governs the beta band), P8.45 (rule 213's TV-share denominator).

**Unresolvable in this environment:** ~~P8.20 and P8.14~~ **P8.14** needs one live `data.sec.gov`
payload, and the network policy here refuses that host. The row names the exact fetch that
would settle it.

**P8.20 WAS ON THAT LIST AND SHOULD NOT HAVE BEEN, and this is the entry worth reading.** It was
listed here as needing one live payload, and its own row named the fetch: count the split rows one
filer returns per split, and if more than one, it is BLOCKING. **The fixtures that answer it
shipped in v65** — committed by P8.1, a sibling row of the same pass, four releases after this row
was written — and nothing re-asked the question when the evidence arrived. Pass 17 drove the
reader over all seven shipped filers and got the answer in one command: ODFL returns eight rows
for three real splits, the 2020 three-for-two tagged under four context ends. **A blocked row is
a claim about the environment, and an environment changes.** The standing lesson is that this list
needs re-testing against the shipped corpus each pass, not only when a row is touched.

Each pass's own section below carries the rows it reserved to the owner with the cost measured:
pass 6 reserved P9.61, P9.62 and the vote arithmetic in P9.58; pass 7 reserved P10.22, P10.27,
P10.31 and P10.40. Those lists stand where they were written.

## Pass log

_(append one row per pass: number · lens · found · fixed · carried · CLEAN? · version built ·
negative control result)_

**Fifteen rows, one per pass, and `PASSES COMPLETED` above is this count.** Passes 1–4 predate the
lens rotation, the CLEAN definition and the negative control, so those columns read `—` rather than
a value invented for them; their notes are kept verbatim below the table.

| Pass | Lens | Found | Fixed | Carried | CLEAN | Version built | Negative control |
|---|---|---|---|---|---|---|---|
| 1 | — (pre-rotation) | 89 | 15 | 74 | — | **v60** | — (the canary did not exist until v60) |
| 2 | — (pre-rotation) | 6 new | 68 | not recorded | — | **v61** | — |
| 3 | — (pre-rotation) | 1 | 1 | 0 | — | **v62** | — |
| 4 | — (pre-rotation) | 3 | 2 | 1 (P7.10, architectural) | — | **v63** | — |
| 5 | **L1 · arithmetic and units** | 79 | 59 | 28 open (21 new + 7 prior) | **NO** | **v64** | **PASS** — and strengthened: the canary now plants two independent losses (Kenneth French *and* a deleted OPEN row) and requires both limbs to fire by name (P8.47) |
| 6 | **L2 · failure modes and silent defaults** | 77 (62 by the audit + 15 by the fix) | 66 | 11 new open + 27 prior = 38 | **NO** | **v67** | **PASS** — both planted losses named, before the pass and again against the shipped v67 |
| 7 | **L3 · determinism and the as-of wall** | 43 (27 by the audit + 16 by the fix) | 27 | 16 new open + 38 prior = 54 | **NO** | **v68** | **PASS** — both planted losses named, before the pass and again against the shipped v68 |
| 8 | **L4 · cross-rule contradiction** | 72 registered on `main` (PART 11–11g) | **0 on `main`** | **72, all still OPEN** | **NO** | **v69 on `claude/stoic-sagan-cwfaen` — NEVER MERGED** | not recorded on `main` |
| 9 | — (no lens; owner-scoped) | 1 | 1 | 0 | **NO** (manifest CHANGED) | **v69** | **PASS** |
| 10 | — (no lens; owner-scoped) | 2 | 1 | 1 (P11.76) | **NO** (manifest CHANGED) | **v70** | **PASS** |
| 11 | — (no lens; owner-scoped) | 2 | 2 | 0 | **NO** (manifest CHANGED) | **v71** | **PASS** |
| 12 | — (no lens; owner-scoped) | 4 | 2 (P11.81 in v72, P11.80 in v73) | 2 (P11.79 BLOCKING and P11.82, both reserved to pass 13) | **NO** (2 net new OPEN; manifest CHANGED) | **v72**, then **v73** | **PASS** — both planted losses named, against `stock-analysis-v71.skill` |
| 13 | — (no lens; owner-scoped) | 1 (P11.83) | 2 (P11.79 and P11.83, both in v74) | 0 new; open count fell 130 → 129 | **NO** (manifest CHANGED) | **v74** | **PASS** — both planted losses named, against `stock-analysis-v73.skill` |
| 14 | **L5 · prose against code** | 2 (P11.84 owner-directed, P11.85 by the lens) | 2 (P11.85 by the lens, P11.82 on the owner's decision) | 1 (P11.84, remedy shape stated, reserved) | **NO** (1 net new OPEN; manifest CHANGED) | **v75** | **PASS** — both planted losses named, against `stock-analysis-v74.skill` |
| 15 | **L6 · the gate auditing itself** | 2 (P11.86, P11.87) | 2 (both in v76) | 0 new; C8's converse carried inside P11.86's note | **NO** (manifest CHANGED) | **v76** | **PASS** — both planted losses named, against `stock-analysis-v75.skill` |
| 16 | **L7 · adversarial replay of the last pass** | **26** (P11.88–P11.113) | **24**, all in v77 | 2 (P11.105, P11.113) | **NO** (2 net new OPEN; manifest CHANGED) | **v77** | **PASS** — both planted losses named, against `stock-analysis-v76.skill` |
| 17 | **L8 · live fire** | **35** (P11.114–P11.148; 30 by the audit, 5 by the fixing) | **30**, all in v78 | 5 (P11.124, P11.144, P11.145, P11.147, P11.148) | **NO** (5 net new OPEN; manifest CHANGED) | **v78** | **PASS** — both planted losses named, against `stock-analysis-v77.skill` |

**What passes 1–4 found, verbatim from the calibration table this replaced:**

1. The gate itself was defective in eight places. C10 had been hard-wired to pass for seven releases; C11 could not see `pipeline/sources.py`, the file its own docstring names as what broke. Three of v59's four headline fixes did not work.
2. Fixed the engine, the pipeline and 28 of 29 specification contradictions. Six new defects surfaced *during* the fixing.
3. Packaged the loop. The first thing the packaging found was **P7.8 in `release.sh` itself**: a relative outdir wrote the package into a temp dir that was then deleted, `zip` returned 0 so the guard never fired, and the build printed "built" with an empty size. Latent since v44; no reading pass found it, because every previous build used the default outdir. It appeared the moment the layout changed.
4. Measuring an architecture question found three defects no reading pass had: `primitives.py` — a RUNTIME module — fell back to `/home/claude/v37/scripts`, a path inside a cloud session reclaimed months ago (P7.9); all four harvest tools had the same (P7.11); and `consensus.py` writes its vendor cache INSIDE the package, two files per company, ten shipped (P7.10, left OPEN — architectural).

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

---

## Pass 6 — L2 · failure modes and silent defaults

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
*(Pass 7's own words, kept as the record. The owner raised the cap to **40** in v72 — the header
of this file carries the live value, and this line is history.)*

---

## Pass 8 · L4 · cross-rule contradiction — THE PASS WITH NO SECTION, RECONSTRUCTED FROM THE RECORD

**This section did not exist.** Pass 7 ended "Next pass takes L4" and the file went straight to
pass 9; `pipeline/defects.py` meanwhile carries seven PART headers for it. That gap is half of why
three bookkeeping surfaces gave three different pass counts (P11.76). Written here from the
register and the commit history on `main` only — **no narrative is reconstructed, because none
survives on `main` to reconstruct.**

**Found 72 · fixed 0 on `main` · carried 72.** `PART 11` through `PART 11g` of the register are
pass 8's: P11.1–P11.72, registered across `7909461`, `421adb5`, `95400b3`, `e1eb97e`, `b43ad98`,
`c4a1537`, `a23bab2`, `54217ec`, `65f0f7b` and `d34025f`, and reaching `main` through the two
`automerge: claude/stoic-sagan-cwfaen into main` merges `4d282cc` and `f11dd12`. **All 72 are
still OPEN.** Recompute it: group the register rows by their PART header and count the statuses.

**Its fixes never landed, and this is P11.77's evidence.** The leg closed the pass as v69 on
`claude/stoic-sagan-cwfaen` at `8a676f8f`, which is not an ancestor of `main`; that commit's own
`SKILL.md` header claims forty-five of its rows closed with a test. Meanwhile the landing leg
closed a *different* v69 (pass 9). Both committed a file named `stock-analysis-v69.skill`:
cwfaen's hashes `966e3d3b465634f0` with 291 register rows, `main`'s hashes `8fa3a010146b4377`
with 294. **Two packages, one version number.** The collision did no damage only because cwfaen's
gate failed and its branch never reached the automerge decision — had it passed, one leg's whole
pass would have been fast-forwarded away with nothing on the tree to name the loss.

**L4 is consumed either way.** The lens was run and its 72 findings are on `main`; what is missing
is the fixing, not the reading. The rotation does not repeat it.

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

---

## Pass 11 · v70 → v71 · NO LENS — maintenance, scope fixed by the owner

**Found 2 · fixed 2 · carried 0.** Negative control run FIRST and it bit, against
`stock-analysis-v70.skill`: C10 caught Kenneth French removed from the registry and C14 caught
OPEN row P6.14 deleted. Scope was the concurrency lock and this file's reconciliation; nothing was
audited, nothing was ported.

**§0 could not run against `origin/main`, and that is the honest record of this pass's start.**
`main` predates the block, so `scripts/passlock.sh claim` REFUSES there by design rather than
reading an absent lock as a free one. The manual equivalent was performed — `origin/main`'s
`LOOP-STATE.md` was fetched and read, and it carried no `IN FLIGHT` line — and the lock was then
taken on this branch. **No stale lock was broken.** From v71 forward `main` carries the block and
§0 runs for real.

**P11.77 (BLOCKING, FIXED v71) — two legs could claim the same version number.** Every pass
derived its version from `origin/main` at pass start and nothing re-checked it. C7 compares the
package name to the header, so both legs pass. C8 proves package↔tree identity for whatever
package it is handed, so both pass. C11 diffs against the predecessor *beside* the package, which
for each leg is its own tree's. And `shipcheck.sh` compares the committed package to a rebuild from
HEAD, which **agree** after a bad fast-forward, because the surviving pair is consistent and the
losing leg's rows are gone with nothing on the tree to name the loss. **It already happened:**
`claude/stoic-sagan-cwfaen` at `8a676f8f` committed a `stock-analysis-v69.skill` hashing
`966e3d3b465634f0` with 291 register rows against the landing leg's `8fa3a010146b4377` with 294 —
and pass 8's 72 rows are on `main` with all 72 still OPEN, because the leg that fixed them never
merged. Three limbs: the column-zero `IN FLIGHT` claim above, released with the pass-closed
trailer; §0's stop rule ahead of the negative control; and the version re-derived from
`origin/main` immediately before `release.sh` and again immediately before this commit.

**Proven end to end against a real remote ref**, on a separate branch, never against `main`: a
planted fresh claim gave `PASSLOCK: STOP — pass not run — lock held by
claude/other-leg-holding-the-lock since 2026-09-01T06:00:01Z (0.00h ago…)` at exit 0, and exit 3
under `--require-free`; the same claim stamped seven hours back gave `PASSLOCK: PROCEED — stale
lock broken … 7.00h ago, past the 6h threshold`; and the real `origin/main` gave
`PASSLOCK: REFUSED … carries no line beginning 'IN FLIGHT:'`. The plant was reverted in content;
the branch's ref could not be deleted, because this environment answers a delete-ref push with
HTTP 403.

**P11.78 (BLOCKING, FIXED v71) — outside the stated scope, and repaired because the pass could not
close without it.** `_month_file_covers`' escape — *fetched after the month closed, so it cannot
grow again* — was applied to the file `_download` had just written, which `os.replace` stamps with
*now*. So at the post-re-fetch site v66/P9.9 added for exactly that payload, the limb fired for
every as-of whose month had closed and a re-fetch that came back **still short** was served instead
of raising. **v70's tree passed `test_datalayer` 243/243 on 2026-08-31 and the same tree failed
241/243 on 2026-09-01, with no commit between them** — `main` stopped building on a calendar
rollover, and `release.sh` aborts on a failing suite, so no version could be built on any branch
through the only sanctioned path. Registered before it was fixed. One parameter at one call site;
the first call keeps both limbs, because there the mtime is another run's.

**P11.76's values half is closed and its reserved half is not, so the row stays OPEN.** What each
field was and what it is now:

| field | was | is |
|---|---|---|
| `IN FLIGHT` | *absent* | one column-zero line; `none` at rest |
| `CURRENT VERSION` | `v70` | `v71` |
| `PASSES COMPLETED` | prose standing in for the `3` it had read since v63 | `11`, the pass table's row count; the twin-blind question was marked **pending owner decision** here and the owner settled it in v72 — **one pass** |
| `LENSES USED` | L1–L4, but L4 only inside a note saying this line had not recorded it | one lens per line with the pass that consumed it; L5–L8 named unused |
| pass table | one row (pass 5), plus a second five-row table elsewhere and one-row tables inside the pass 6 and 7 sections | one table, eleven rows, one per pass |
| pass 8 | **no section at all** | reconstructed from the register and `main`'s history |
| "Still open at v64" / "at v66" | two stale snapshots, 19 and 27 rows, disagreeing with each other and the register | one section computed from the register; all 44 ids they named verified present first |
| empty duplicate `## Pass log` | present, between the two snapshots | removed |
| `<!-- automerge gate verification -->` | two leftover comments | removed |

**Not decided by pass 11, and it was the owner's:** whether pass 5's twin-blind legs are ONE pass
or TWO. One gives 11 completed and the table's numbering, which is what this file and
`defects.py`'s PART headers were written in. Two gives 12, makes every later pass number one low,
and would have put the loop at its own hard stop with §7's "set `STATUS: DONE` at pass 12
regardless" already binding. **DECIDED IN v72: ONE pass** — one lens consumed, one release
attempted — **and the cap that reading would have collided with is itself raised to 40.** Both
rulings are the owner's and are recorded in this file's header; pass 12 carried them out and
decided nothing.

Pass 11 is **NOT CLEAN**, on one condition of four: the manifest against v70 says CHANGED — nine
lines over five paths, `pipeline/defects.py`, `pipeline/test_datalayer.py`,
`pipeline/test_regression.py`, `scripts/macro.py` and the new `scripts/passlock.sh`, which is this
pass's work and nothing else. It added **zero net new OPEN rows** (128 before, 128 after; both new
rows close FIXED), `release.sh v71 .` succeeded at sha256 `dc07f330734a922a`, and `shipcheck.sh`
passes — 83 files + 9 directories = 92 entries, identical on both sides. Suites: **1,404 checks
across eleven files**, up from 1,367, all green.

**Next pass still takes L5** — pass 11 consumed no lens either.

---

## Pass 12 · v71 → v72 (→ v73) · NO LENS — maintenance, scope fixed by the owner

**The last maintenance pass.** Pass 13 takes **L5** and resumes auditing the skill itself. Scope:
record two decisions that are the owner's, determine whether P11.78 was scoped too narrowly, and
close the hole where the merge gate gates itself.

**Negative control run FIRST, before anything was audited or edited**, against
`stock-analysis-v71.skill`: **PASS** — C10 named Kenneth French removed from the registry and C14
named OPEN row P6.14 deleted. Both planted losses caught by name.

### The two owner decisions — carried out, not taken

**Pass 5's twin-blind pair is ONE pass. `PASSES COMPLETED` stays 11 through pass 11.** The reason
is what a pass *consumes* and what it *produces*: one lens consumed (L1, arithmetic and units —
both legs read the same corpus under it) and one release attempted. Two legs over one lens is one
pass run twice for agreement, which is what twin-blind is. Counting it as two would spend a lens
the audit never spent and make every later pass number in this file and in `pipeline/defects.py`'s
PART headers one low. The pending marker is removed; nothing renumbers.

**The pass cap is raised 12 → 40.** The terminator is unchanged and is not the cap: two
consecutive CLEAN passes under different lenses. **Every location changed, and there is no check
anywhere that reads the cap** — it is prose on two surfaces only:

| where | what it said | what it says |
|---|---|---|
| `.claude/skills/audit-loop/SKILL.md` §7 | "Set `STATUS: DONE` also at pass 12 regardless… The cap is 12" | 40, with the reason stated: the cap counts passes, the terminator counts lenses |
| `LOOP-STATE.md` header, terminator paragraph | "Hard stop at pass 12 regardless." | "Hard stop at pass 40 regardless." |
| `LOOP-STATE.md` header, "the cap was 8" paragraph | "12 gives all eight room to run at least once" | the v72 raise and its reason |
| `LOOP-STATE.md` header, `PASSES COMPLETED` | the twin-blind question, marked pending, naming the pass-12 stop | the owner's ruling, no marker |
| `LOOP-STATE.md` pass 7 section | "the hard stop is pass 12" | kept as pass 7's own words, annotated: raised to 40 in v72, header carries the live value |
| `LOOP-STATE.md` pass 11 section | "Not decided, and it is the owner's" | decided in v72, both rulings recorded |
| `LOOP-STATE.md` reconciliation table | `PASSES COMPLETED` "marked pending owner decision" | settled in v72 — one pass |
| `pipeline/defects.py` P11.76 `note` | the reserved half, stated as open | the owner's ruling appended |

`pipeline/defects.py`'s P11.76 **claim** still reads "a hard stop at pass 12" and is left
**verbatim**: it records the state the defect was found in, and a register that edits its own
findings to match today cannot be read backwards. Nothing else in the corpus expresses the cap —
no suite, no C-check, no script.

### P11.79 — P11.78 was scoped too narrowly, and this is the finding of the pass

Registered **BLOCKING, OPEN, and deliberately not fixed.** The full reproduction, the call chain
and the reason the one-parameter fix does not apply are in the register row and in `CHANGELOG.md`
§v72. In one line: `_download`'s write **persists**, so the mtime P11.78 disarmed at the
post-re-fetch site is read by the *next* run at the *first* site, where the limb is still armed
and where a short payload is served with **no re-fetch and no raise at all** — and the raise's own
remediation text, *re-run after it does*, is what triggers it.

### P11.80 — the merge gate was run from the branch it was gating

Registered **BLOCKING, OPEN, before any fix**, in the owner's own words. Closed by splitting
`.github/workflows/automerge.yml` into a `on: push` trigger that does nothing and an
`on: workflow_run` handler that GitHub always runs from the **default branch**. **Fail-closed:**
`workflow_run` fires on runs of the named workflow, so a branch that deletes or renames its
trigger creates no run, wakes no handler and merges nothing.

**The release that installs the handler cannot be merged by it, and this pass measured that rather
than predicting it.** Pushing the split produced exactly one run — `33481317415`, the trigger,
firing alone — and `main` did not move, because `main` still carried the old push-triggered gate
and nothing was listening for a `workflow_run`. A change to CI cannot take effect until it is on
`main`, and the only automated route onto `main` is the workflow the change replaces. v72
therefore also carries `.github/workflows/automerge-bootstrap.yml`, v71's `automerge.yml` verbatim
under a new name, on `claude/**` only, **for one landing**. While it is on `main` the hole is
still live, so **P11.80 is OPEN in v72 and flips to FIXED in v73 — the release that deletes the
bootstrap.** The proof is not weakened by it: the proof branches are `proof/**`, which the
bootstrap does not match. **No version number is reused:** rebuilding v72 twice with different
contents is P11.77's failure mode taken sequentially, and §7 refuses it.

### P11.81 — found by running §7, not by reading it

The manifest step returned `MATERIALLY IDENTICAL` and the number was wrong: three of the five
scripts shipped mode `100644`, so the prescribed invocation exited 126 and `>` created both
manifests **empty**. Registered BLOCKING before the fix, closed in v72 in two limbs — the mode
bits, and recipes that go through `bash` and **REFUSE an empty manifest**. Full account in
`CHANGELOG.md` §v72.

### The proof — three branches, and the tampering one is the decisive one

All three are `proof/**`, which `automerge-bootstrap.yml` did not match, so nothing but the
trigger and `main`'s handler could act on them and every verdict below is provably the handler's.
They were pushed one at a time, each waited on before the next, so they never raced the shared
`automerge-to-main` concurrency group.

| | branch | run | conclusion | `main` |
|---|---|---|---|---|
| **a** | `proof/gate-tamper` @ `620b6ad` | [33482017319](https://github.com/SINARAMA/Stock-analysis/actions/runs/33482017319) | **failure**, at step 6 | `212ca137d167` → **unchanged** |
| **b** | `proof/gate-good` @ `eab0d7e` | [33482264177](https://github.com/SINARAMA/Stock-analysis/actions/runs/33482264177) | **success** | `212ca137d167` → `eab0d7eab07e` |
| **c** | `proof/gate-notrigger` | **no run was created at all** | — | `eab0d7eab07e` → **unchanged** |

**(a)** deleted the entire shipcheck step from **its own** copy of the workflow — 56 lines, banner
and all — *and* left its committed `.skill` one commit stale. Under the pre-v72 design that branch
merges with no shipcheck. Instead: step 5, the trailer read, **passed**; step 6,
**`shipcheck — does the branch's committed .skill re-derive from its own tree?`**, **failed**,
naming `stock-analysis/CHANGELOG.md` as the one differing entry; step 7, the merge, was
**skipped**. That branch's own copy of the handler was never consulted at any point.

**(c) is the fail-closed claim, demonstrated rather than asserted.** It deletes
`automerge-trigger.yml` and carries the trailer on a tree that would otherwise merge and gate
clean. **Zero workflow runs were created for that push** — a push workflow is created from the
pushed ref, that ref has none matching `proof/**`, so no trigger run exists, so no `workflow_run`
fires, so no handler runs. The only power a branch has over its own trigger is to refuse **itself**
a merge.

**The three proof branches still exist on the remote and need deleting by hand.** `git push origin
--delete` on each of them printed **`Everything up-to-date`** and the ref survived — the delete was
swallowed, not refused. That is the same environment limitation pass 11 recorded as an HTTP 403
(`claude/passlock-proof-3smwua` is also still there), **and it does not present the same way**:
pass 11 got an error and this pass got a success message with nothing done. Read the ref list, not
the exit status — `git ls-remote --heads origin` is the only answer that means anything here,
which is P11.81's lesson arriving in the cleanup step. None of them can merge anything now:
(a) is refused by shipcheck on every re-run, (b) is already an ancestor of `main`, and (c) fires
nothing.

### Close

Pass 12 is **NOT CLEAN**, on two conditions of four: **+2 net new OPEN rows** (128 → 130) and the
manifest says **CHANGED** in both releases. v72 against v71: three paths — `SKILL.md`,
`pipeline/defects.py`, `pipeline/test_regression.py`. `release.sh v72 .` succeeded at sha256
`46c6a5036984cfe0`. v73 against v72: the same three paths. `release.sh v73 .` succeeded at sha256
`4e814482c2a496cb` and `shipcheck.sh` passes on both — 83 files + 9 directories = 92 entries,
identical on both sides. Suites: **1,420 checks across eleven files**,
up from 1,404, all green.

**Carried to pass 13, and neither is a loose end:** **P11.79** (BLOCKING) — the live mtime escape
on the risk-free rate, with the reproduction already measured so pass 13 does not have to derive
it again — and **P11.82** (SERIOUS, reserved to the owner) — the lock's release rule assumes one
landing per pass.

**Next pass takes L5** — pass 12 consumed no lens either, and it is the last that will not.

---

## Pass 13 · v73 → v74 · NO LENS — scoped by the owner to closing P11.79

**Negative control run FIRST**, against `stock-analysis-v73.skill`: **PASS** — C10 named Kenneth
French removed from the registry, C14 named OPEN row P6.14 deleted. Both planted losses caught by
name.

**The principle is the owner's and was not reopened.** A filesystem mtime is not evidence about a
file's contents; any repair leaving mtime in the completeness decision is rejected; completeness
is decided from what the file contains or from an explicit recorded verdict about what the source
published; and where a spurious raise and a silently wrong rate conflict, the raise wins — a raise
is REPORTED (217b) and a wrong risk-free rate is not.

### The three routes

| route | decides from | month-end holiday | needs | how it fails |
|---|---|---|---|---|
| (a) sidecar | an explicit recorded verdict | irrelevant | no calendar, no fetch | stales, is deleted, or disagrees with the file beside it |
| (b) in-process memo | **mtime**, outside what it covers | irrelevant | no calendar, no fetch | **never reaches the defect** — runs 2 and 3 are separate processes |
| (c) preserved pre-fetch mtime | **mtime**, by construction | irrelevant | no calendar, no fetch | silently, on any path that is not `_download` |

(b) and (c) are rejected by §1 outright. **(a) survives the principle and then collapses to its
zero state**: the verdict it would record is a function of the payload, the file already contains
it, and a cached verdict can disagree with the file it describes while a derived one cannot. So
the repair is the first basis the principle names and the implementation is a **deletion** — the
limb and its parameter are gone.

**It was never protecting anything.** Measured over the 252 months from 2015 to 2035 against the
federal-holiday calendar with the observed-day rule, the largest month-end-to-last-publishing-day
gap is **3 days** (May 2021, 2027, 2032 — Memorial Day on the 31st) against `_UST_LAG_DAYS` of
**4**. One day of margin, and no complete closed-month file in that span fails the coverage limb.

### What was found on the way, and registered

**P11.83 (SERIOUS, FIXED v74).** The `test_datalayer` assertion that appeared to protect the mtime
limb never executed it — its fixture clears the deadline, so the coverage limb answers first.
Proved by replacing `os.path.getmtime` with a function that raises. The limb had **zero coverage
in either direction**, and pass 12 deferred a BLOCKING fix for a whole pass on the strength of
that message. The row was registered **before** the assertion was touched.

**A second instance of the same class, inside this pass's own tooling.** The source-inspection
helper written for P11.79's checks stripped `#` lines and `"""` delimiters but left the docstring
*prose* in — and `macro.py`'s docstring explains the deleted limb at length — so the check
asserting "no mtime in the executable body" failed on its own apparatus, reading the explanation
as the deed. It now parses with `ast` and drops the docstring node. Recorded in P11.83's note
rather than fixed silently.

### Step 7 · was any pass ever declared CLEAN on the vacuous manifest verdict?

**No.** Computed from the pass table, which is the one authoritative surface: passes 1–4 predate
the CLEAN definition and read `—`; passes 5–12 all read **NO**; `CONSECUTIVE CLEAN PASSES` is
**0**. Passes 9, 10 and 11 each recorded `manifest CHANGED` **with a path count** — nine lines over
five paths for pass 11 — which can only come from real output, so those three ran it for real. The
vacuous `MATERIALLY IDENTICAL` was produced exactly **once**, by pass 12, and pass 12 caught it in
the same session and registered it as P11.81. **No release has ever claimed a MATERIALLY IDENTICAL
verdict as a result**: the five occurrences in `CHANGELOG.md` and the one here are definitional or
are P11.81's own account of the defect. The hazard existed from `manifest.sh`'s first commit
(mode `100644` at `ad64ed9`) until v72, and nothing was ever concluded on it.

### Close

Pass 13 is **NOT CLEAN**, on one condition of four: the manifest against v73 says **CHANGED** —
five paths, `SKILL.md`, `pipeline/defects.py`, `pipeline/test_datalayer.py`,
`pipeline/test_regression.py` and `scripts/macro.py`, which is this pass's work and nothing else,
and this time both manifests were 82 lines and 4,386 bytes rather than 0 (P11.81). It added **zero
net new OPEN rows** and the open count **fell**, 130 → 129 — the first pass in the record to end
with fewer open rows than it began with. `release.sh v74 .` succeeded at sha256
`abc4465a05371253` and `shipcheck.sh` passes — 83 files + 9 directories = 92 entries, identical on
both sides. Suites: **1,427 checks across eleven files**, up from 1,420, all green.

**Carried to pass 14:** **P11.82** (SERIOUS, reserved to the owner) — the lock's release rule
assumes one landing per pass. **Pass 14 takes L5**, and it is the first pass since 8 to consume a
lens.

---

## Pass 14 · v74 → v75 · LENS L5 — prose against code

**The first lens consumed since pass 8.** Passes 9–13 were each scoped by the owner and spent none,
which is why the cap moved to 40 in v72.

**Negative control run FIRST**, against `stock-analysis-v74.skill`: **PASS** — C10 named Kenneth
French removed from the registry, C14 named OPEN row P6.14 deleted.

### What the lens asked, and what each sweep returned

L5 is *for every callable the rulebook names, read the function*. Six sweeps, five clean — and the
clean ones are what make the sixth a finding rather than an impression:

| sweep | checked | live findings |
|---|---|---|
| prose names a callable or attribute the code does not define | 71 refs | **0** — the one hit, `sources.PRICE_BEARING_PAGES`, sits inside a P6.7 note already marking both halves *superseded* |
| prose cites a raise code the code never emits | 43 tokens | **0** — all resolve through each module's `Raise(code)` helper, which prefixes `RAISE` |
| documented call vs real signature | 122 calls | **0** — every flag was the prose convention `func()` meaning *the function*, not a call spec |
| the 217b mandate table's own calls | 19 calls | **0** — every one resolves, every argument list compatible |
| docstring claims a raise the body lacks | 54 functions | **0** — every flag was a claim about a helper or a caller, not about itself |
| **C5-mandated calls named nowhere in the rulebook** | 39 mandated | **10 — P11.85** |

### Found / fixed / carried

**Found 2 · fixed 2 · carried 1.** P11.85 found by the lens and closed in this release; P11.84
registered on the owner's instruction and carried OPEN with its remedy shape stated; P11.82 closed
on the owner's decision. The two counts differ because one of the closures was not one of the
finds.

**Carried, with the next step named so pass 15 does not re-derive it:** **P11.84** — draft the
pinned override table, the memo sentence and the tests; **populate no row**, because the table is a
pinned construction under §5 and the first row should be written from a real incident rather than
invented ahead of one.

### Close

Pass 14 is **NOT CLEAN**, on two conditions of four: **+1 net new OPEN row** (P11.84, registered by
instruction) and the manifest against v74 says **CHANGED** — three paths, `SKILL.md`,
`pipeline/defects.py` and `pipeline/test_regression.py`, which is this pass's work and nothing
else, with both manifests 82 lines and 4,386 bytes rather than 0 (P11.81). `release.sh v75 .`
succeeded at sha256 `f2be10091a863027` and `shipcheck.sh` passes — 83 files + 9 directories = 92
entries, identical on both sides. Suites: **1,431 checks across eleven files**, up from 1,427, all
green.

**THE LOCK IS RELEASED HERE, AS A STEP** — the first pass to close under the rule it just recorded.
This pass landed once, so the distinction cost nothing; it exists for the pass that does not.

**Next pass takes L6 · the gate auditing itself.**

---

## Pass 15 · v75 → v76 · LENS L6 — the gate auditing itself

**Negative control run FIRST**, against `stock-analysis-v75.skill`: **PASS** — C10 named Kenneth
French removed from the registry, C14 named OPEN row P6.14 deleted.

### What was examined, and the count

**17 check identities** — C0, C1, C2, C3, C3b, C4, C5, C6, C7, C8, C9, C10, C11, C12, C12b, C13,
C14. **12 constructed packages**, because the lens says the only real test of a gate is a package
it *should* fail. **951 `ok(...)` assertions** across the eleven suites, classified by the shape of
their predicate rather than read one by one.

| sweep | examined | findings |
|---|---|---|
| C0's floors against the denominators actually written | 20 floors / 20 keys | **0** — exact correspondence, no orphan either way |
| mutation: one planted defect per check | 7 packages | **1** — C6 did not bite on a deleted fixture, which opened P11.86 |
| deletion: one shipped file removed, by kind | 4 packages | **3 gate PASSES** |
| C11 against a mutated predecessor | 1 package | **`0 gone` on all seven classes** |
| every `ok(...)` predicate shape | 951 | **2** — P11.87 |

**A methodological correction worth recording:** the first mutation harness named its packages
`mut-<check>.skill`, and **C7 failed on every run for the filename**, masking every other verdict —
the harness was measuring its own naming, not the gate. Re-run with parseable names. C7 failing
closed on an unparseable name is correct behaviour (P1.5's fix, v60) and was the thing that caught
my error.

### Found / fixed / carried

**Found 2 · fixed 2 · carried 1 (inside P11.86's note).**

**Carried, with the next step named:** **C8's converse** — it does not enumerate the tree's
shippable set and report a file present there and absent from the package. Closing it needs the
shipped roots **derived from** `scripts/release.sh`'s `build_package` rather than re-typed. C11's
new limb closes the release-over-release loss; C8's converse would close the within-one-build case.

### Close

Pass 15 is **NOT CLEAN**, on one condition of four: the manifest against v75 says **CHANGED** —
six paths, `SKILL.md`, `pipeline/defects.py`, `pipeline/regression.py`, `pipeline/test_crossrules.py`,
`pipeline/test_regression.py` and `pipeline/test_sources.py`, which is this pass's work and nothing
else, with both manifests 82 lines and 4,386 bytes rather than 0 (P11.81). It added **zero net new
OPEN rows** — both findings were registered and closed in the same release. `release.sh v76 .`
succeeded at sha256 `b83417fb87d9ba02` and `shipcheck.sh` passes — 83 files + 9 directories = 92
entries, identical on both sides. Suites: **1,440 checks across eleven files**, up from ~~1,427 at
v74~~ **1,431 at v75** and down two from the assertions P11.87 folded away, all green.
*(**Corrected in v77, P11.103.** The line reached back past its own predecessor: 1,440 reproduces,
and so does 1,431 on the v75 tree at `ef1509e`, which pass 14's close two sections above already
states. Stated against v74 the published delta reads **+13** where the release-over-release delta
is **+9** — one quantity, two surfaces, two answers, which is P11.76's shape in the file whose
fields are operands of the loop's own terminator. The standing repair is a check that a close's
"up from N" equals the previous close's stated total.)*

**Next pass takes L7 · adversarial replay of the last pass.** It has an obvious target: this pass
changed `pipeline/regression.py`, which is C11 itself.

---

## Pass 16 · v76 → v77 · LENS L7 — adversarial replay of the last pass

**Negative control run FIRST**, against `stock-analysis-v76.skill`: **PASS** — C10 named Kenneth
French removed from the registry, C14 named OPEN row P6.14 deleted. Both planted losses caught by
name.

**The lens says the most likely defect in the package is the one introduced by the last fix, and
it was right twice.** Pass 15's diff was 501 lines over nine files. Five auditors over disjoint
groups; two fixers over disjoint file sets; **26 confirmed defects, every one reproduced by
execution before it was written down.**

### What each group returned

| group | attacked | findings |
|---|---|---|
| `pipeline/regression.py` — C11 itself | the new `_inventory`, the inventory limb, the new floor | **2** (P11.88, P11.89) |
| `consistency.py`, `crossrules.py`, `release.sh`, `shipcheck.sh`, `constants.py` | how they CONSUME the changed C11 | **1** (P11.91) — and C0's correspondence was verified INTACT, 20 floors / 20 keys and 8 / 8, no orphans |
| the suites pass 15 changed | **mutation**, not reading: 7 mutants of the new limb | **4 survivors** (P11.106–P11.108, P11.111) + 4 more |
| `.github/workflows/` | the new 141-line job that DELETES REMOTE REFS | **6** (P11.92–P11.97) |
| `SKILL.md`, `CHANGELOG.md`, `defects.py`, this file | every number pass 15 published, recomputed | **7** (P11.98–P11.104, P11.109) |

**The two BLOCKING rows are the lens working exactly as written.** **P11.88** — v76's
file-inventory limb handed `_excused` a raw path where all seven siblings hand it a naming regex,
so ordinary prose excused a real deletion while C11 printed `DECLARED FILE REMOVAL`; **5 of 83
paths in the shipped v76 were already excused, `SKILL.md` among them**, and it is P8.82 verbatim
one layer down, reintroduced by the fix that closed P11.86. **Found independently by two auditors
over disjoint file groups** — the second measurement of that kind this loop has (the first was
pass 5's twin-blind 15). **P11.92** — the new cleanup job deletes a branch that received an
unmerged push while it ran and reports it as merged; the v74 handler already carries that guard.

**Three times this pass, the sentence describing a defect re-created it.** The correcting sentence
for P11.91 first contained the words *a rule 951*, which is the citation form `_RULE_CITED`
matches. The v77 header first named `valuation_model.total()` in call form, which C13 requires to
resolve in the package — and it has been deleted since v49; **the gate caught that one, at build
time, and the build aborted.** And P11.112 is the shipped form of the same thing: the fixture
proving a declared deletion lands was itself a live declaration, making the Kenneth-French pin
1 of 146 registry keys excusable.

### Found / fixed / carried

**Found 26 · fixed 24 · carried 2.** Both carried rows are OPEN rows the loop's own computation
returns, which is P11.100's fix and not an accident:

* **P11.105** — C8's converse, the within-one-build case. Closing it needs the shipped roots
  *derived from* `release.sh`'s own `build_package` rather than re-typed, which is the drift that
  produced P8.6, P8.55 and P9.13. **This is the row pass 15 carried inside a FIXED row's note**,
  where the 889 characters could be deleted with the entire gate green.
* **P11.113** — P9.39's residual ratchet is pinned to the v66 corpus and the function class now
  measures **14 of 223 against a standing bound of 13**, with 13 of the 14 caused by the phrase
  *no longer* in ordinary English. Re-pointing the bound and narrowing the marker are both changes
  C0 must be told about in the same breath, so the decision is **stated rather than taken**.

**Nothing on the section-5 owner-reserved list was decided.**

### Close

Pass 16 is **NOT CLEAN**, on two conditions of four: **+2 net new OPEN rows** (129 → 131) and the
manifest against v76 says **CHANGED** — five paths, `SKILL.md`, `pipeline/defects.py`,
`pipeline/regression.py`, `pipeline/test_crossrules.py` and `pipeline/test_regression.py`, which
is this pass's work and nothing else, with both manifests 82 lines and 4,386 bytes rather than 0
(P11.81). `release.sh v77 .` succeeded at sha256 `e1ccb5c405689061`, reproducible, and
`shipcheck.sh` passes — 83 files + 9 directories = 92 entries, identical on both sides. Suites:
**1,478 checks across eleven files**, up from 1,440 at v76, all green — 93 + 123 + 117 + 251 +
48 + 27 + 120 + 43 + 85 + 310 + 261, summed rather than asserted, which is P11.103's own
lesson applied to the line that records it. (The first draft of this line read 1,481.)

**THE LOCK IS RELEASED HERE, AS A STEP.** This pass landed once.

**Next pass takes L8 · live fire — the last unused lens.** It is the one that ends the rotation:
after it, every lens in `references/lenses.md` has been spent, and the terminator becomes two
consecutive CLEAN passes under different lenses with the rotation starting over.

---

## Pass 17 · v77 → v78 · LENS L8 — live fire

**Negative control run FIRST**, before anything was audited or edited, against
`stock-analysis-v77.skill`: **PASS** — C10 named Kenneth French removed from the registry, C14
named OPEN row P6.14 deleted. Both planted losses caught by name.

**The lens says stop reading and EXECUTE**, and it is the last lens of the rotation. Five auditors
over disjoint file groups, no network, shipped fixtures only; six fixers over disjoint file sets.
**35 confirmed defects, every one reproduced by running the shipped code before it was written
down — from a corpus sixteen reading passes had already been over.**

### The denominators, because a clean sweep is only a result if you know what was swept

| group | driven | findings |
|---|---|---|
| `f1_engine.py` + `valuation_model.py` | 34 callables, ~20,100 engine runs, every chain twice and byte-compared | **6** |
| the rest of `scripts/` | ~54 callables, plus 16 shell-script invocations | **5** |
| `primitives.py` + `consensus.py` | **25 of 25** and **19 of 19**, 258 outputs hashed across four hash seeds | **8** |
| the rest of `pipeline/` | **49 of 49**, all eleven suites, C0–C14 on the shipped package, **17 mutations applied and all 17 caught** | **6** |
| `SKILL.md` + `references/` | **23 of 25 worked examples reproduced**, 9 prescribed procedures run, **41 mandated call forms executed as written** | **5** |

**The recurring shape is a callable no suite has ever driven.** Five in the primitives and
consensus modules alone; two more — the R-file readers pinned for discrete quarterly cash flow and
for the IFRS capex fallback — are named by **zero** assertions across all eleven suites and carried
**zero** register rows, and both returned an empty list on a payload that landed clean and matched
nothing. That is the class L8 exists to reach and no reading pass can: a function nobody calls has
no behaviour until somebody calls it.

### The four BLOCKING rows, all four closed

**P11.138 — the price-blind wall fails open when C12b's watched-name list loses an entry.** One
contaminating line in a Phase-0 mandated read fails the build with the name declared and passes
with one entry taken out, the line still standing. C0 cannot report the vacuity because the
denominator the limb declares is the **character count of what it opened**, not the names it
watches — P8.60's shape at the one check never extended. C11 cannot see it either, and **not for
P11.69's reason**: the list is built by a call, and the registry-key walker reads only literal
containers, so naming it in the tracked dicts would not have reached it. Closed by declaring the
denominator that already existed and **by nothing else** — what C12b checks is unchanged, because
widening a gate check's scope is reserved on P10.41 and P10.42.

**P11.120 — the treasury coverage gate did not run on a cold cache.** Identical bytes, identical
as-of, opposite verdicts, decided by whether the box happened to hold a cache: run 1 served a
risk-free print 24 days stale, runs 2 and 3 raised. The default cache root is a temp directory, so
**in a fresh container every run is run 1**. Closed by taking the verdict from the bytes served,
with no mtime anywhere — the owner's P11.79 principle honoured in form as well as in spirit.

**P11.121 — the sole pinned source for activism keyed latest-per-filer on the transmitting
agent.** Two holders sharing an EDGAR filing agent collapsed and one was deleted with no raise; on
the measured window the one deleted was **the activist**. The repo's own fixtures prove the
premise: 5 of 11 accession prefixes differ from the filing entity.

**P11.114 — the rule-209 adequacy test guarded its three references and not the bear.** A NaN bear
falls through to the shallowest-replacement arm and takes the most favourable reference: F1 7.1
against a locked 6.0. It is P4.5's guard landing on the favourable side, where nothing watched.

### P8.20 settled from evidence that had been in the repo for four releases

The row wrote its own settling condition and was carried SERIOUS as unverifiable, because
`data.sec.gov` is refused here and, it said, no split fixture ships anywhere. **The fixtures that
answer it shipped in v65**, committed by a sibling row of the same pass. Driving the reader over
all seven shipped filers: **ODFL returns 8 rows for 3 real splits**, its 2020 three-for-two tagged
under four context ends, the cumulative product 34.171875 against a true 6.75. Severity moved to
BLOCKING, **claim left verbatim**. Nothing re-asked the question when the evidence arrived — and
this file was still listing the row as unresolvable in this environment. **A blocked row is a
claim about the environment, and an environment changes.**

### Found BY the fixing — five rows, none dropped

**P11.144** (the integrity check derives every field's tick from the finest print in the whole
payload; registered rather than absorbed into P11.127, because closing it changes P8.18's tick
model), **P11.145** (the pinned filing-source module defines no coded raise class at all, so ~30
raise sites reach the Handler as unclassified — including the two this pass added, named so the
count is honest rather than flattering), **P11.146** (an alignment fixture passing *because of*
P11.120 — the third instance in this register of a shipped test asserting the defective behaviour
rather than the rule), **P11.147** and **P11.148**.

### Carried, with the next step named so pass 18 does not re-derive it

**P11.124** is the one that matters, and it is **reserved to the owner with the cost measured
rather than estimated**. The strict repair was implemented and works; it breaks **21 assertions
across seven certified reproductions**, and two are unconstructible under it — P11.51's short leg
asserts that a 1.9-year load admits an episode, and under the repair a 1.9-year load can detect
none; P10.18's sawtooth is 313 days and its whole claim is 18 blind exclusions, which become 0.
Rewriting seven certified reproductions to carry two years of lead-in is a change to the **corpus**,
not to a defect. The attempt was reverted in full and the module is byte-identical to its v77
state, verified by comparison against the v77 commit. **The question is: may an episode ever be
published off a load that does not span the trailing-high window, and must every drawdowns fixture
therefore carry two years of lead-in?** The other four are **P11.144**, **P11.145**, **P11.147**
and **P11.148**.

**Nothing on the section-5 owner-reserved list was decided.**

### Close

Pass 17 is **NOT CLEAN**, on two conditions of four: **+5 net new OPEN rows** (131 → 136) and the
manifest against v77 says **CHANGED** — 24 paths, which is this pass's work and nothing else, with
both manifests 82 lines and 4,386 bytes rather than 0 (P11.81). `release.sh v78 .` succeeded at
sha256 `a8233f159791109c`, reproducible, and `shipcheck.sh` passes — 83 files + 9 directories = 92
entries, identical on both sides. Suites: **1,646 checks across eleven files**, up from 1,478 at
v77, all green with the network blocked — 93 + 143 + 130 + 271 + 54 + 27 + 141 + 43 + 97 + 350 +
297, summed rather than asserted, which is P11.103's lesson applied to the line that records it.
C0's correspondence is **21 floors against 21 declared denominator keys**, up from 20 and 20, and
it is now **derived from the module's own source inside the suite** rather than checked by hand.

**THE LOCK IS RELEASED HERE, AS A STEP.** This pass landed once.

**THE ROTATION IS SPENT — L8 was the last lens.** Pass 18 starts it over at **L1 · arithmetic and
units**, first run in pass 5. The terminator is unchanged and is now the only thing that can end
the loop: two consecutive CLEAN passes under different lenses.
