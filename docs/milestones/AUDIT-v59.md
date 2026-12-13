# CHECK-THE-SYSTEM PASS ON v59 — findings

**Run 2026-08-31 against the shipped package, not a working tree (rule 219).**
`stock-analysis-v59.skill`, 547,823 bytes, extracted and audited whole: 67 files, 11,809 lines
of code and specification.

---

## VERDICT

**v59 is not close to the no-change pass that gates the next acceptance run, and the reason is
worse than a long defect list: the gate that is supposed to prove it clean is itself defective
in four places, and three of v59's own four headline fixes do not work.**

The reproduction that matters:

> I deleted Kenneth French from `pipeline/sources.py` — the exact loss the owner caught by hand
> in v53, the loss C10 was written to catch and C11 was written to make automatic — rebuilt the
> package, and ran the full gate.
>
> **`CONSISTENCY GATE: PASS`. C13: PASS. C11: PASS. C9: "26 fields pinned across 8 providers;
> problems: none."**
>
> `sources.audit_composites()` inside that same package returns the correct two errors. Nothing
> ever calls it.

The suites still report `37/37 · 26/26 · 12/12 · 43/43 · 140/140 · 5/5 · 21/21 · 11/11`, and
they are all honest about what they cover. The gate is not.

**Confirmed defect count: 89 across the package.** 12 of them block; the rest are recorded so
nothing is lost. Every finding in Parts 1–3 was reproduced by me directly against the shipped
package; Parts 4–6 were produced by three independent full-surface reads with reproductions,
and I re-ran four of the most severe myself (marked ✔).

---

# PART 1 — THE GATE IS NOT HONEST

Eight defects. All reproduced.

### 1.1 · C10 NEVER RUNS. It is hard-wired to pass. **[BLOCKING]**

`pipeline/consistency.py:352-360`. C9 runs a subprocess that returns a JSON dict with the keys
`problems`, `n`, `providers`, `budget`. The next line reads:

```python
comp = a.get("comp") or []
say(f"  {'PASS' if not comp else 'FAIL'}  C10 registry reconciles against the RULEBOOK's ...")
```

There is no `"comp"` key in that dict and never was. `sources.audit_composites()` — the entire
content of C10 — is never called by the gate. C10 has printed PASS on every release since v53
without executing.

This is the same vacuous-pass shape as v43's C6, and C0 does not catch it because **C0 has no
floor for C10.**

*Fix: add `'comp': S.audit_composites()` to the subprocess payload; add `"C10 composites"` to
`FLOORS` with the composite count as its denominator.*

### 1.2 · C11 cannot see `pipeline/sources.py`. **[BLOCKING]**

`pipeline/regression.py:97-113`. `PATTERNS` (numbered rule, C-clause, callable, **data source**)
are matched against `_docs(root)`, which globs `**/*.md` only. `_all_text(root)` — the one
function that does read `.py` — is used *solely* to search for deletion-marker excuses, never to
extract tokens. `_funcs()` sees `def` statements and nothing else, so a `PROVIDERS` or `REGISTRY`
dict entry is invisible.

C11's own docstring names the fault it exists for: *"WHAT ACTUALLY BROKE was `pipeline/sources.py`
… and it is the fault C10 now catches."* C10 is 1.1. **Both mechanisms against the Kenneth-French
class of loss are inoperative, and the loss reproduces clean through the whole gate.**

*Fix: run `PATTERNS` over `_all_text()`; add a pattern for registry/provider dict keys
(`^\s*"([a-z_0-9]+)":` inside `PROVIDERS`/`REGISTRY`/`COMPOSITES`).*

### 1.3 · C12 fences one line of a document surface that is read in full. **[BLOCKING]**

`consistency.py:376-379` scans `SKILL.md` lines 1–12, keeping only lines that start with
`> **Version`. 45,361 characters. But **`SKILL.md` and `references/*.md` are Phase-0 mandated
reads in full** — that is stated in `consistency.py`'s own docstring — so the leak surface is
563,596 characters, not 45,361.

Scanning the actual Phase-0 surface for the pattern C12 itself uses:

| Ticker | Price-with-cents in a Phase-0 read | Location |
|---|---|---|
| **GWW** | `$1,306.30` — the live close on the certification run | `references/data-sources.md:472` |
| **PEG** | `$94.51` — the all-time high | `SKILL.md:463` |
| **POOL** | `$188.07`, `$148.48`, `$162.86` | `SKILL.md:1030`, `:913`, `:1012` |
| **TMUS** | `$181.57`, `$167.16` — locked bear levels | `SKILL.md:486` |
| **WDC** | `$151.44`, `$66.69` — EPV floor / IV | `references/valuation.md:86` |
| **MSFT** | `$10.57` | `references/evidence.md:24` |
| **ROL** | `$0.20–0.35` EPS base | `SKILL.md:620` |

43 price-shaped strings in total. v59 removed WM's close from the header and left the same
breach standing for seven other names — **including GWW, which has already been through a failed
acceptance pair, and POOL, which has been through one too.** Both are eligible to be re-run:
v55 states that "a name already used carries no penalty and may be re-run."

*Fix: (a) extend C12 over every runtime-read document; (b) distinguish a **market price** from a
fundamental (GWW's `$39.00–$41.50` is an EPS guide and is harmless; PEG's `$94.51` is not);
(c) publish the residue as `CONTAMINATED_NAMES`, a machine-readable manifest that
pre-registration must consult before a name is chosen for a pair. Historical worked examples are
load-bearing pedagogy and should not be deleted — they should be **declared**.*

### 1.4 · C8 claims byte-identity over 38 of 67 files. `release.sh` is not one of them.

`consistency.py:315`. The compared set is `docs + sources` = 12 markdown + 26 `.py` = 38. Not
compared: **`scripts/release.sh` (the build script itself)**, `CHANGELOG.md`, all four
`harvest/*.py`, all 11 fixture JSONs (the regression corpus C6 counts but never verifies), and
all 12 `pipeline/state/*.json`. The line printed is *"package matches the working tree
byte-for-byte"*, unqualified. C0's floor of 15 passes at 38, so the shortfall is invisible.

*Fix: walk every regular file in the package.*

### 1.5 · C7 fails OPEN on any package name its regex does not parse.

`consistency.py:307` — `ok = (hv and pv and hv == pv) or pv is None`. Verified:

```
stock-analysis-v59.skill        -> parsed v59    C7 = PASS
stock-analysis-v60-final.skill  -> parsed None   C7 = PASS
sa_v60.skill                    -> parsed None   C7 = PASS
stock-analysis-v60.zip          -> parsed None   C7 = PASS
```

*Fix: an unparseable package name is a FAIL, not a pass.*

### 1.6 · C13 is run against the WORKING TREE. That is rule 219's exact prohibition.

`scripts/release.sh:73` — `PYTHONPATH="$TREE/scripts" python3 "$TREE/pipeline/crossrules.py"`.
Every other check runs against the extracted package by construction; C13 imports `sources`,
`receptivity` and `valuation_model` from the developer's tree. C8 happens to have run first and
covers those files, so the two agree *today* — but this is the precise combination v43 shipped,
and `release.sh` exists to make it structurally impossible.

*Fix: extract once in `release.sh` and run C13 against the extracted root, or move C13 inside
`consistency.check()` where the extraction already exists.*

### 1.7 · `crossrules.open_decisions()` always returns `[]`.

`pipeline/crossrules.py:173-178`:

```python
def open_decisions():
    out = []
    check(verbose=False)      # return value discarded
    return out                # always empty
```

`check()` does not return `decisions` at all — only `problems`. The docstring says *"Reported on
every release; never silently carried."* The only report that exists is a `print` inside
`check()`. There is no programmatic way to ask whether an open decision is outstanding, which is
the one thing the function is named for.

*Fix: `check()` returns `(problems, decisions)`; `open_decisions()` returns the second element.*

### 1.8 · C0 has no floor for C7, C10, C11 or C13.

C0's stated contract is *"every check declares what it examined, and a check whose denominator is
zero FAILS."* Four checks declare nothing. One of them (C10) is defect 1.1 — C0 would have caught
it on the first run.

---

# PART 2 — THREE OF v59's OWN FOUR FIXES DO NOT WORK

v59's header claims four fixes. **Fix (1) is half-done, fix (2) is undone by a rule the release
did not update, fix (3) regressed the detector it rewrote, fix (4) holds.**

### 2.1 · Fix (1): the discount-rate stack still cannot be planned pre-lock. **[BLOCKING]**

The five *fields* moved to `pre_lock`. The two *series `beta_own` is computed from* did not:

```
beta_own               phase=pre_lock    provider=stockanalysis
price_history_10y      phase=post_lock   provider=stockanalysis
benchmark_history_10y  phase=post_lock   provider=stockanalysis

sources.plan(['beta_own'],              'pre_lock') -> OK
sources.plan(['price_history_10y'],     'pre_lock') -> RAISED sources.phase_violation
sources.plan(['benchmark_history_10y'], 'pre_lock') -> RAISED sources.phase_violation
```

`SKILL.md` 202a builds the own-beta by regressing the certified 10-year series against SPY, and
202c computes the >3× market-cap check from the same series **at Phase 0b on every route**. So
the field is reachable and its only input is not. A leg hits `phase_violation` on the series and
must choose between hand-sourcing (217b: forbidden) and stopping (217b: the default). **This is
the identical defect that cost leg B an hour on WM, fixed one layer up from where it lives.**

C13's `PRE_LOCK_BY_RULE` list (`crossrules.py:82-92`) does not contain either series, so C13
reports PASS. *C13 needs a dependency check, not a longer list: any field reachable in a phase
whose inputs are not reachable in that phase is a contradiction.*

### 2.2 · Fix (2): the mandate row was never updated, and `short_interest` now has two phases. **[BLOCKING]**

`receptivity.plan()` became route-conditioned. `SKILL.md:653` still mandates it as
`receptivity.plan(ticker, phase)` — no route argument — so a route-(a) leg following the mandate
literally gets the route-(c) plan and re-creates the pin violation the release says it closed.

Worse, the route-conditioning introduced a fresh contradiction of the same species:

```
receptivity.plan('GWW', 'pre_lock', route='a') -> ['revisions', 'short_interest']
receptivity.plan('GWW', 'pre_lock', route='c') -> ['revisions', 'short_interest']
sources.plan(['short_interest'], 'pre_lock')   -> RAISED sources.phase_violation
```

Two mandated calls assign the same field opposite phases. **C13's check 1 compares providers only
and never phases**, so it passes.

### 2.3 · Fix (3): `assert_clean` regressed the whitespace bug it was rewritten to fix. **[BLOCKING]**

`sources.py:498`. The v58 detector was `QUOTE_RE = \$\s*[\d,]+\.\d{2}`. v59's replacement is
`QUOTE_STRICT = \$\s?\d[\d,]*\.\d{2}\b(?!...)` — `\s*` became **`\s?`**, one character:

```
'Latest Price $1,306.30'      -> raised
'Latest Price $ 1,306.30'     -> raised
'Latest Price $  1,306.30'    -> PASSED   (two spaces)
'Latest Price $\xa0 1,306.30' -> PASSED   (nbsp + space — what FactSet emits)
```

`QUOTE_RE` still exists at line 390 and is now dead code; `assert_clean` no longer calls it.
`test_sources.py:190` still asserts the whitespace property **against the dead detector**, which
is why 140/140 passes.

And the strip/detect pair fails open together on a realistic pre-lock `price-summary` shell.
`strip_quote_banner`'s value-line continuation requires the value line to begin with a
non-letter; FactSet prefixes the currency code. Reproduced verbatim:

```
input:  Latest Price / USD  1,306.30 / Mkt Cap (M) / USD 63,410.2 / Target Price / 1,425.00
        / 52 Week High / 1,350.00 / Div Yield / 0.81 / Beta (5Y Monthly) / 1.06

after strip_quote_banner():   USD  1,306.30 · USD 63,410.2 · Target Price 1,425.00
                              · 52 Week High 1,350.00 · Div Yield 0.81
assert_clean(clean)        ->  PASSED
```

The market cap survives *because* the stripper removed `Mkt Cap (M)` — the only token
`DERIVED_PRICE` could have matched. This is the v49 "label-only strip left `33.16` behind"
defect, re-made in the function whose comment claims to have fixed it.

*Fix: `\s?` → `\s*`; make the continuation `(?:\n(?!\s*[A-Z][a-z]).*)?`; add `Target Price`,
`Price Target`, `Div(idend) Yield`, `52[- ]?W(ee)?k`, `Enterprise Value /` to `DERIVED_PRICE`;
delete `QUOTE_RE` and repoint `test_sources.py:190` at the live detector.*

### 2.4 · `page_masked()` is the allowlist v49 destroyed by counter-example, rebuilt.

```
page_masked('price-summary')      = True      page_masked('transcripts-events') = False
page_masked('guidance-history')   = True      page_masked('ownership')          = False
page_masked('cash-flow')          = True      page_masked('financials')         = False
```

`transcripts-events` is `pre_lock` and pinned to `factset_pw` on route (a) — a workstation page,
unmasked. `ownership` is in `SLUG_TRAPS` mapping to `ownership-summary`; `page_masked` never calls
`resolve_slug`. The docstring says *"Every workstation page qualifies (v49)"*; the implementation
is membership in `CERTIFIED_SLUGS`. **A wall check that fails open is worse than no check** —
that is v49's own sentence, about the function one layer down.

*Fix: resolve the slug first, and default to `True` for anything that is not a known
non-workstation host.*

---

# PART 3 — THE ACCEPTANCE INSTRUMENT CAN STILL MANUFACTURE AGREEMENT

### 3.1 · `acceptance._pinned` requires BOTH legs floored, so a hold-only floor reads as informative. **[BLOCKING]**

`pipeline/acceptance.py:48`:

```python
return bool(fp.get("hold")) and bool(fp.get("int"))
```

Verified:

| `floor_pinned` | `_pinned` | `informative` |
|---|---|---|
| `{hold: True, int: False}` | **False** | **True** |
| `{hold: False, int: True}` | **False** | **True** |
| `{hold: True, int: True}` | True | False |

The hold leg carries **60%** of E. Two legs whose `pw6` differ by 52.8pp — against
`RAW_LEG_TOL = 0.05` — both floor on hold, both report `informative`, and `compare()` returns
`PASS · headline basis · |ΔF1| = 0.00`. **That is the fifth manufactured convergence, in the
instrument written to detect the first four.** F7-floor's own wording is *"where **any** E leg
sits below its table's lowest band edge."*

*Fix: `and` → `or`. Add the mixed case to `test_acceptance.py` — it currently only ever builds
both-true or both-false.*

### 3.2 · `exit_targets()` solves against a second, different F1. ✔

`scripts/valuation_model.py:393`. `f1_at_price(price, values, hp_prices, probs)` takes **no
dividend argument**, while the scored chain's `f1_block` uses `(hp + divs − price)/price`. Every
delivered buy/T1/T2 price answers a different equation than the score. With `divs = 2.50`:
E 7.5929 vs 7.3786 — 0.15 of total score. `exit_targets` returns buy $108.08 where the run's own
chain scores 6.14, not 6.00.

---

# PART 4 — THE ENGINE

24 confirmed defects in `scripts/`. **All eight files are byte-identical to v58**, so none of
this is new — it has simply never been exercised. `constants.conformance_report()` 16/16 and
`f1_engine.selftest()` 12/12 both pass over all of it.

**Highest severity:**

1. **`f1_engine.py:310`** — `i.get("divs_window", 0.0)` silently drops the dividend from the
   60%-weight leg. Omitting the key vs `divs_window=2.50` on a $100 stock: F1 **6.4 → 6.1**, no
   raise. ✔ *(`divs_window` is a required input in the module's own schema.)*
2. **`public_px.py:67`** — `split_guard()` builds `flags` at `tol=0.25` while rule 216 mandates
   severance at `SEVERANCE_GAP = 0.10`. ✔ **Every spin-off and distribution in the 10–25% band —
   which is where most of them sit — returns a clean series.** WDC's SanDisk distribution printed
   −28.7%; a −15% one is invisible.
3. **Ten wall-clock reads** where the as-of date belongs — `edgar.py:198,224,247`,
   `macro.py:34,42`, `primitives.py:84`, `consensus.py:251,318`, `receptivity.py:205`,
   `envelope.py:61`. ✔ `macro.treasury_10y()` has no as-of parameter at all, so **every backtest's
   discount rate is built from today's 10-year.**
4. **`f1_engine.py:340`** — the mandatory rule-213 "weights at the 60/40 cap" sensitivity is
   silently the 50/50 row whenever the run carries no weight steps, which is the normal case.
5. **`valuation_model.py:328`** — `_interp()` maps NaN to 0.0, so an unmeasurable leg is scored as
   maximally unfavourable. Rule 209a(iii) and the function's own docstring prohibit exactly this
   ("zero is a penalty; the quantity is unmeasurable, which is a different thing"). F1 4.6 vs 7.5.
6. **`f1_engine.py:273`** — when `adequacy()` returns `n_m`, `run()` scores the bear the test just
   rejected and `rails.note` states "bear stands; no rebuild required". Reachable whenever the
   price sits below all three references — the cheap-stock case.
7. **`f1_engine.py:263`** — a caller-supplied `probs` bypasses `probabilities()` and is never
   checked to be a distribution. `{.25,.50,.20}` (sums 0.95) runs clean; F1 6.1 → 5.6.
8. **`valuation_model.py:316`** — `min(1.0, eps_cut/fsc)` has no lower floor: a bear case with EPS
   *growth* returns exit multiple 15.60 against a stated ceiling of 12.00 — a bear exit above the
   bull exit, no raise.
9. **`valuation_model.py:298`** — `beta_band()` cannot take the size/illiquidity premia, so the
   mandatory rule-128 sensitivity brackets a **different valuation** than the one locked: band
   centre 2.43 against the run's base 2.14, +13.5%.
10. **`valuation_model.py:251`** — the Cholesky's `max(1e-12, …)` guards fail open: a
    non-positive-definite correlation set (or `|ρ| > 1`) produces a clean-looking quantile table.
11. **`macro.py:36`** — `treasury_series()` zips two independently-scraped lists; one missing
    `BC_10YEAR` element silently misaligns every later date and truncates the tail.
12. **`edgar.py:258`** — the 10b5-1 flag is read once per *document* and stamped on every
    transaction in it. Planned-vs-discretionary is the scored distinction.
13. **`edgar.py:62`** — `submissions()` reads only `filings.recent` (EDGAR caps it at ~1000) and
    never the shards, so `form4s(since=…)` returns a truncated history presented as complete.
14. **`macro.py:17`** — still carries the pre-v37 C1 defect verbatim: hardcoded
    `/home/claude/_edgar` and an import-time `makedirs`, which `edgar.py:27-33` documents as found
    and fixed. `constants.py` has no `skip()` path for macro, so it surfaces mid-run as a raw
    `PermissionError`.
15. **`valuation_model.py:292` / `f1_engine.py:73`** — rates cross a units boundary with no guard:
    `macro` emits percent, `dcf()` requires decimal. `dcf(r=9.7)` returns 0.02/share against
    2.43/share at `r=0.097`, silently.

Plus nine more: `lattice()` double-counting an unnormalised override key; `drawdowns.rel_depth`
reporting absolute depth as relative when no benchmark; `group_lock()` accepting any `against`
string and moving the weight the wrong way on a typo; `f1_engine:326` dropping the mandatory
`c = 0` sensitivity row; `latest_results_8k()` returning the silent-`None` pair C14 removed from
its sibling; two silently-truncated windows in `drawdowns`; the whole fetch layer swallowing
failures and permanently caching error pages; `mc()` returning a basis string that contradicts
`valuation.md:146`; and `horizon_price()` defined but never called, so rule 73's net-buyback term
is dropped.

---

# PART 5 — THE PIPELINE

22 confirmed defects beyond Parts 1–3. `primitives.py`, `consensus.py`, `envelope.py`,
`acceptance.py`, `regression.py` and `interventions.py` are **byte-identical to v58**.

**Highest severity:**

1. **`primitives.py:179`** — two stitched generations that restate a period start by one day both
   survive into `series`; the 8-quarter `tail` then carries duplicate period ends, the TTM sums
   **three distinct quarters** and reports a full-value TTM. The contiguity gate passes on a 0-day
   gap because the variant test compares exact `(start, end)` keys only.
2. **`consensus.py:427`** — `cross = ann.get(akey) or ann[sorted(ann)[0]]` substitutes the
   **oldest** annual row when the right one is absent *or legitimately zero*. Demonstrated: four
   FY2026 quarters reconciled against **2017**, gap 2.08%, V1 passes. The module's own comment
   warns that WSO and COST payloads reach back to 2017.
3. **`primitives.py:399`** — `ebit_series` detects it resolved a **net** interest tag and then adds
   it as if gross. The sign is stamped into the label, never applied. Error = 2× net interest
   (10.5% on the demonstrated case). EBIT feeds the year-1 anchor and the terminal margin.
4. **`primitives.py:504`** — `next_fy_end` projects forward from the filer's *latest reported* year
   end, so an as-of backtest gets a fiscal year end years after the as-of date
   (`next_fy_end(facts, "2021-03-01") → 2025-12-31`). Rule 207b's straddle is unbuildable for any
   backtest date before the latest filing.
5. **`primitives.py:676`** — `per_share_or_raise` swallows the identity raise into `ident = None`
   and then dereferences it: an unnamed `TypeError` (no `.code`, so `interventions.Handler` logs
   it `unclassified`) on any filer with EPS facts but no diluted-share tag.
6. **`consensus.py:529`** — `bias_and_resolution` takes no as-of date (so a backtest pools
   quarters reported after it) **and** checks `MIN_SURPRISES = 6` against `rows` while computing on
   `errs`: six rows of which five have `estimatedEPS = 0` yields a bias asserted from one quarter.
7. **`interventions.py:131`** — limb (d) of the promotion gate never executes:
   `promotion_report` accepts `fixtures` and never reads it
   (`'fixtures' not in promotion_report.__code__.co_names`). A promotion is declared eligible while
   `replay_is_clean` on the same fixtures reports a PASS→FAIL regression.
8. **`interventions.py:121`** — `resolution or note` logs a resolver *failure message* as a
   resolution; with (7), a resolver outage promotes `"LLM call timed out"` into code-adjacent config.
9. **`envelope.py:40`** — a missing input returns `verdict="UNKNOWN"` instead of raising, and the
   truncated dict then crashes the module's own `format_line` with `KeyError: 'provenance'`.
   `assert_no_level` passes it. Meanwhile the close it needs is pinned post-lock, contradicting the
   docstring's "Both inputs are known at Phase 0 on every route."
10. **`consensus.py:220`** — `fy_containing` always returns a calendar month-end, so a 52/53-week
    filer can never match and the anchor is blocked for that whole class. `primitives.py:487`
    records 11 of 33 harvest names as non-calendar filers.
11. **`sources.py:541`** — `pin_for_route(field, "a")` returns a row with **no `phase`** and no
    cost, and `plan()` only ever calls `pin()` — so nothing on route (a) is phase-checked at all.
    The synthesised endpoint also truncates mid-token (`'SC 13D/G via \`edgar'`), and that string
    is what `failed()` prints.
12. **`receptivity.py:161`** — `read_short_interest` returns `days_to_cover=None` in an otherwise
    complete dict, where the sibling reader in `sources.py` documents the opposite contract.
13. **`regression.py:47`** — `PATTERNS["numbered rule"]` is uppercase-only with no `re.I`, so
    **rule `209b`** (which appears only as `**rule 209b**`) is not among the 47 numbers C11 can see
    and could be deleted in v60 with no problem reported. The excuse search is also substring-based
    with no word boundary, so deleting clause `C2` is excused today by a line containing `C20`.

---

# PART 6 — THE SPECIFICATION

29 contradictions where two passages instruct differently about the same object. These are what
split two honest legs. **Highest severity, with the side I would make canonical:**

| # | The disagreement | Canonical |
|---|---|---|
| 6.1 | Non-guider year-1 anchor: **TTM** (`SKILL.md:588`) vs **consensus summed from four quarterly estimates** (197c, `:602`). `data-sources.md:113` carries both in one bullet. 197c's own text says the gap "anchored a non-guider ~10% low". | **197c** |
| 6.2 | Guidance window: rule 197's capped window (8 guided periods quarterly / 4 annual, **first issuance only**) vs "last 8 guides / 8 quarters / eight paired retrievals" in six other places including the pre-delivery checklist. Rule 197 itself measures the three readings at **−8.481% / −5.740% / +9.712%**. | **197** |
| 6.3 | Route (c) trough denominator: `data-sources.md:376` still mandates the **realized-forward** construction rule 40c deleted. SKILL.md prices the split at **+0.6 to +0.9 of F1** on MUSA. | **40c (v39)** |
| 6.4 | `data-sources.md:371` routes beta, shares and the fiscal calendar through **`COMPANY_OVERVIEW` pre-lock** — the call rule 202 calls "the worst price-blind-wall hazard in the system" and rule 220 retired. | **202 / 220** |
| 6.5 | Anchor provenance: **four** stamps at `SKILL.md:588` (missing `COMPONENT-BRIDGED`, ~⅓ of the guiding universe) vs **five** at `:608`. C2's pattern is case-sensitive and matches only the correct site; its member list omits `TTM·BRIDGED` and cannot detect its loss. | **five** |
| 6.6 | Industry beta: **two** legs (`sources.COMPOSITES`, `valuation.md:362`) vs **three** (`valuation.md:335`, `data-sources.md:270`). Measured construction spread **0.60 of beta**. The third leg runs on `COMPANY_OVERVIEW`, which is post-lock — unreachable when the leg is built. | **two** |
| 6.7 | `guidance-history` "must not be opened before the lock line" (`data-sources.md:472`) citing `sources.PRICE_BEARING_PAGES`, **which no longer exists** — while `guidance_history` is pinned pre-lock. A leg following it has no guidance record when the year-1 anchor is built. | **pre-lock, masked** |
| 6.8 | Factor Q's weight: **30%** in `scoring.md:154`/`:9` and the engine, **20%** in `scoring.md:156`/`:160` and `requisition-manual.md:56`; `memo.md:298` and `evidence.md:7` still specify the **v5 (0.60E/0.20Q/0.10M/0.10S)** carry-forward block, printing two dissolved factors. | **30%, E/Q only** |
| 6.9 | Pre-delivery checklist verifies **two** central methods (`memo.md:339`); rule requires **four in two groups** (`valuation.md:202`). Every downstream object is built on a different denominator. | **four / two groups** |
| 6.10 | `scoring.md:102` still carries the **pre-209b** asymmetry table (flat 0 below 0.5×) against the engine's `T_ASYM` continuous through the origin. At ratio 0.30: table 0.0, engine 1.2 — **0.13 of score**. | **209b** |
| 6.11 | Drawdown benchmark: "Nasdaq-**listed** → QQQ ≥8%" in four places vs 218z row 15's "**in that index**". For a Nasdaq-listed non-NDX issuer the episode pool, the rule-210 analogue and the bear rail all move. | **218z (index membership)** |
| 6.12 | 202c's >3× trigger: market cap "**up** more than ~3×" (`valuation.md:332`) vs "**changed** by more than ~3×" (`:357`, SKILL.md). **This has already split a pair** — WDC, β 1.20 vs 1.45, Ke 107bp. | **changed, either direction** |
| 6.13 | Discrete tier tables share endpoints between tiers (`scoring.md:283`, `:291`). At ND/EBITDA exactly 3.0×, one leg caps Q at 8.0 and the other at 5.5 — **0.75 of score**. | **half-open `[lo, hi)`** |
| 6.14 | `memo.md:379` requires a post-lock 52-week-low diagnostic in the memo; `memo.md:381` (two rows down) forbids **all** price-path statistics. One of them fails its own checklist either way. | **owner's call** |
| 6.15 | Rule 218's judgment surface still lists "**primitives sourcing**" (`SKILL.md:416`), which 217b removed and struck at the other site. The MUSA pair's named dominant failure was both legs hand-rolling a sourcing layer. `tabletop.md:60` tests the stale list. | **217b** |
| 6.16 | All-time high is "**split-adjusted**" (`memo.md:55`) and raw-close everywhere else. Rule 203 records that `field='a'` "moved PEG's ATH from 94.51 to 89.43, dropping the episode count from three to two." | **raw close, severed per 216** |
| 6.17 | `valuation.md:274`'s worked example moves the group weighting to **70/30**, beyond rule 213's **hard cap of 60/40** (`constants.GROUP_W_CAP`). | **60/40** |
| 6.18 | `valuation.md:110` cites **rule 207b** for the WACC weight basis; 207b is about bridge metrics. The capital structure rule is **202b**. 211b exists because unpinned rate inputs left two floors 8.2% apart. | **202b** |
| 6.19 | `SKILL.md:1061` says `exit_targets()` holds "**the other three factors**"; the function takes one and **raises** on `others_contrib` — the v33 defect that "inflated every exit target by ~$14". | **Factor Q only** |
| 6.20 | `memo.md:242` requires "**three** 2-point observables (E, Q and **M**)"; there are two factors and two defined observables. M was dissolved in v33. | **two** |
| 6.21 | Carry-forward block is **fifteen** fields (`memo.md:286`), **sixteen** rows in the table beneath it, and **fourteen** in the checklist (`:423`). | **make one true** |
| 6.22 | Run-log path: `memo.md:424` hard-codes `Downloads/Claude/`; `SKILL.md:236` says the connected folder; `data-sources.md:196` says `~/Downloads` root — and rule 1c forbids hard-coded paths outright. Two legs fork the hypothesis register. | **connected folder** |
| 6.23 | `SKILL.md:277` calls F1 "the **50%**-weight factor"; `:327` and `:342` call it 70% (v33). | **70%** |
| 6.24 | `SKILL.md:732` describes "**the gate's nine checks**" (C0–C8); thirteen exist. **C12 names three different objects** across the corpus and **C13 names two** — the tabletop quiz already tags a question `(C13.)` meaning the older one. A clause that cannot be cited unambiguously cannot be regression-tested. | **renumber** |
| 6.25–6.29 | Rule 200's `c` on "the mechanism axis alone" vs 217c's mandate that skipping it RAISES (and 217c's word "halves" has no meaning against a discrete ±1-rung vote); four smaller collisions recorded in full in the working notes. | — |

**Verified sound and recorded so it is not re-checked:** every worked example that could be
recomputed reproduces — 209b's dead zone ($188.07 → $209.675 = 11.5% ✔), rule 197's POOL guide
record against tabletop Q34 (4-guide mean −8.45%, 8-guide mean +9.725%, σ 27.8pp ✔), the 0.85×
haircut identity (7.43 → 6.32 = 1.11 ✔), `epv_floor` 8000 → 30.0/share ✔, the FF VW/EW spread
1.129 − 0.528 = 0.601 ✔, the WM pair's worst delta 4.57pp ✔. All 60+ callables the prose names
exist and are importable, with one exception (6.7). The `Risk Class σ` apparent contradiction is
**not** one — both sites reconcile it explicitly.

---

# WHAT THIS MEANS FOR THE SEQUENCE

The owner's standard is a version materially identical to its predecessor. **v59 is 89 findings
away from that**, and this was one pass. The first pass on any instrument finds the most, so the
count should fall steeply — but not to zero in one step.

The ordering that matters:

1. **The gate first (Part 1), before anything else.** Every later pass is worth exactly what the
   gate is worth, and right now four of its checks do not do what they print. Fixing Part 1 is
   ~40 lines and it converts the next pass from an opinion into a measurement.
2. **Part 2 next**, because v59 shipped believing those four things were fixed.
3. **Part 3**, because it is the pass/fail instrument for the thing this project is trying to do.
4. **Parts 4–6 in severity order**, with the arithmetic defects (P4.1, P4.2, P4.5, P5.1, P5.2,
   P5.3) ahead of the spec contradictions — a wrong number is worse than an ambiguous sentence
   because it is silent.

**One thing is genuinely blocked and it is not mine to decide: `term_roic`.** It is worth +14.4%
of base on WM, it sits in a pinned construction, and the whole v40 pinning pass exists to stop
pinned constructions moving quietly. It is asked separately.
