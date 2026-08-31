# THE LENS ROTATION

One lens per pass, in order, never the same lens twice running. A lens is a *question the code has
not yet been asked*. The v59 audit found 89 defects because three readers looked at the same files
with three different questions; a fourth reader asking the first question again would have found
nothing and proved nothing.

Mark each lens used in `LOOP-STATE.md` as you consume it.

---

## L1 · ARITHMETIC AND UNITS

Every formula, recomputed by hand against its own docstring and against the rule that mandates it.

Wrong sign · wrong annualisation (÷2 vs ÷4 vs ×4) · a rate compounded that should be simple · a
discount at the wrong period offset (mid-year vs end-year) · a terminal formula inconsistent with
the explicit-period cash-flow definition · tax applied twice or not at all · **percent where a
decimal is expected** · millions vs thousands vs absolute · a value asserted to more decimals than
its inputs justify · a ratio whose denominator can be zero or negative.

*Found by this lens historically: `dcf(r=9.7)` returning $0.019/share against $2.43 at `r=0.097`;
a bear exit multiple of 15.60 against a stated ceiling of 12.00; `ebit_series` adding a NET
interest tag as if it were gross, wrong by 2× net interest.*

## L2 · FAILURE MODES AND SILENT DEFAULTS

Where does a missing input produce a *number* instead of a *raise*?

Every `.get(k, default)` · every `or 0` · every `if x else 0.0` · every bare `except` and
`except: pass` · every function returning `None` where the caller treats it as a value · every
guard that substitutes a value making the result look computable · every `assert` (stripped under
`python -O`) doing work a `raise` should do.

For each: can the caller distinguish "genuinely zero" from "could not compute"? If not, it is a
defect regardless of how unlikely the path.

*Found by this lens historically: `i.get("divs_window", 0.0)` dropping the dividend from the
60%-weight leg; `_interp` mapping NaN to 0.0 and scoring an unmeasurable leg as maximally
unfavourable; a whole fetch layer caching 403 pages and serving them for the rest of the run.*

## L3 · DETERMINISM AND THE AS-OF WALL

This skill supports as-of backtesting. Any wall-clock read inside a primitive lets a backtest see
its own future.

`grep -rn "date.today()\|datetime.now()\|datetime.today()" scripts/ pipeline/` — every hit is a
defect unless it is at a declared entry point that *states* the date it read. Also: dict-iteration
order dependence · float equality · unseeded randomness · a window whose bound is "now" ·
a cache keyed without the as-of date.

Then the harder half: for every function that takes `as_of`, does it actually *filter* on it, or
does it accept the argument and ignore it? `bias_and_resolution` took no as-of at all while its
sibling `year1_anchor` filtered correctly — the asymmetry was the tell.

## L4 · CROSS-RULE CONTRADICTION (spec against spec)

Build a table of every numeric threshold, weight, window, tolerance, cap and phase in `SKILL.md`
and `references/`, with its location. Then look for collisions.

A threshold stated 0.5 here and 0.05 there · a window 8 quarters here and 12 there · a phase
assigned pre-lock here and post-lock there · a field sourced from provider X here and Y there ·
a list called "exhaustive" in two places with different members · a tie-break that does not cover
equality · a band whose endpoint belongs to neither branch.

**Recompute every worked example.** A worked example that does not reproduce is worse than none,
because a leg will trust it.

*Found by this lens historically: the non-guider anchor being TTM in one sentence and consensus in
the next rule; survivability tiers sharing endpoints, worth 0.75 of score at ND/EBITDA = 3.0×.*

## L5 · PROSE AGAINST CODE

For every callable the rulebook names, read the function. Does it do what the prose says?

Does the signature match the documented call? Does a documented return value still exist? Does the
prose name a module, constant or attribute that was deleted? Does a docstring claim a fix the code
does not contain? Is a mandated call named nowhere in the rulebook, or named nowhere in the code?

*Found by this lens historically: `data-sources.md` citing `sources.PRICE_BEARING_PAGES`, which
v49 had destroyed; `SKILL.md` documenting `exit_targets()` as holding "the other three factors"
when the function raises on the argument; `mc()` returning a basis string contradicting
`valuation.md:146`; `sources.read_labelled` mandated by C5 and named nowhere in prose.*

## L6 · THE GATE AUDITING ITSELF

Turn each gate check on itself. For every check C0–C14:

- What is its denominator, and is it declared to C0? A check with no floor cannot report vacuity.
- Construct a package it *should* fail and confirm it does. This is the only real test of a gate.
- Does it fail OPEN anywhere — an unparsed input, a missing key, an empty set with no orphans?
- Does it examine the shipped **package** or a working tree? Rule 219.
- Is any of its logic dead — a value read from a key nothing writes, a function never called?

*Found by this lens historically: C10 hard-wired to pass for seven releases because the reader did
`a.get("comp") or []` against a payload with no `comp` key; C8 comparing 38 of 67 files while
printing "byte-for-byte"; C7 failing open on an unparseable package name; C12's own regex carrying
the identical `\s?` bug it was written to catch.*

## L7 · ADVERSARIAL REPLAY OF THE LAST PASS

Take the previous pass's diff and attack only that. **The most likely defect in the package is the
one introduced by the last fix.**

For every changed function: does the fix handle the boundary it was written for, and the one
adjacent to it? Did a regex fix reintroduce the bug it replaced? Did a new required argument break
a caller in a file the fixer did not own? Does a new raise fire on a legitimate input? Did a
comment quoting the old defect get matched by a checker that reads source as code?

*Found by this lens historically: three of v59's four headline fixes did not work — `assert_clean`
regressed `\s*` to `\s?` while its test still pointed at the dead detector; the discount-rate stack
moved the five fields and left the two series they are computed from behind; the mandate row was
never updated. And v60's C12 fix let its author write a live close into the v60 header.*

## L8 · LIVE FIRE

Stop reading. **Execute.**

Run the whole chain end to end on the shipped fixtures — `harvest/out/*.json` and
`pipeline/state/consensus_cache/` — with no network and no terminal:

```bash
PYTHONPATH=scripts:pipeline python3 -c "..."   # primitives -> consensus -> engine -> valuation
```

Drive `primitives.quarterly`, `consensus.year1_anchor`, `valuation_model.dcf`, `f1_engine.run`
and `exit_targets` on real cached payloads. Assert the chain produces a number without raising,
and that the number reproduces on a second call.

Then run each module's own receipts: `constants.conformance_report()`, `f1_engine.selftest()`.

**This is the lens that shrinks the class of defects only a real run can find.** A static reader
cannot see a return-shape mismatch between two modules that never met, an import that only fires
on a branch, or a fixture whose schema drifted from the parser. The 49-minute WM leg spent 7 calls
crashing on `primitives` return shapes — every one of those was reachable here, for free.
