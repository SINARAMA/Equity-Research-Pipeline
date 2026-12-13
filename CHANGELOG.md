# v17 — 2026-08-25 — The owner-delivery build (ADBE session; owner-set preferences)


## v78.1 — 2026-12-13 · Packaging layout only

The released packages moved from the repository root into `releases/`, so the top of the repository shows the
project rather than seventeen zip files. The four places that look for them now look there:
`scripts/shipcheck.sh` and `scripts/negative_control.sh` (newest package), `scripts/passlock.sh`
(versions already shipped on main) and `pipeline/test_regression.py` (the v63 and v66 fixtures).
Build with `scripts/release.sh vNN releases`. Nothing in the rulebook, the engine, the scoring or the
defect register changed, and all eleven suites pass unchanged.

## v78 — 2026-09-09 · Stop reading. Execute.

**Pass 17, lens L8 — live fire, the last unused lens of the rotation.** The lens says stop reading
and execute: drive the whole chain end to end on the shipped fixtures with no network, drive every
public callable at least once, call twice and compare. Five auditors over disjoint file groups
returned **35 confirmed defects**, every one reproduced by running the shipped code before it was
written down, from a corpus sixteen reading passes had already been over.

**Negative control run FIRST**, against `stock-analysis-v77.skill`: **PASS** -- C10 named Kenneth
French removed from the registry, C14 named OPEN row P6.14 deleted. Both planted losses caught by
name.

### What the lens found that reading could not

The recurring shape is **a callable no suite has ever driven**. The auditors reported the
denominator as well as the haul: 25 of 25 callables in one module, 19 of 19 in another, 49 of 49
in a third, 41 mandated call forms executed as written, 23 of 25 worked examples reproduced from
the calls that publish them. Five callables in the primitives and consensus modules have zero
direct coverage in any shipped suite; two more, pinned for discrete quarterly cash flow and for
the IFRS capex fallback, are named by zero assertions across all eleven suites and carried zero
register rows.

### The four BLOCKING rows

**P11.138 -- the price-blind wall fails open when C12b's watched-name list loses an entry.**
Measured by construction: one contaminating line appended to a Phase-0 mandated read fails the
build with the name declared, and with the identical line still standing and one entry taken out
of the list the whole consistency gate reports zero failures. C0 cannot report the vacuity,
because the denominator the limb declares is the character count of what it opened rather than
the number of names it watches -- P8.60's shape at the one check that was never extended. C11
cannot see it either, and not for P11.69's reason: the list is built by a call, and the
registry-key walker reads only literal containers. Closed by declaring the denominator that
already existed. What C12b checks is unchanged: widening a gate check's scope is a decision C0
must be told about in the same breath, and it is reserved on P10.41 and P10.42.

**P11.120 -- the treasury coverage gate did not run on a cold cache.** The verdict was computed
only where a cached payload already existed, so the first run in any fresh session fetched and
served a short month with no coverage test at all. Identical bytes, identical as-of, opposite
verdicts: run one returned a risk-free print 24 days stale, runs two and three raised. The
default cache root is a temp directory, so in a fresh container every run is run one. Closed by
taking the verdict from the bytes served, after the fetch -- with no mtime anywhere, which is the
owner's P11.79 principle.

**P11.121 -- the sole pinned source for activism keyed latest-per-filer on the transmitting
agent.** Two 13D/G holders sharing an EDGAR filing agent collapsed and one was deleted with no
raise and no receipt; on the measured window the one deleted was the activist. The repo's own
shipped evidence proves the premise: 5 of 11 accession prefixes in the harvest fixtures differ
from the filing entity, and one agent prefix is shared by three subjects in that small set alone.

**P11.114 -- the rule-209 adequacy test guarded its three references and not the bear.** A NaN
bear compares False against all three comparisons and falls through to the shallowest-replacement
arm, taking the most favourable reference: F1 7.1 against a locked 6.0. It is P4.5's guard landing
on the favourable side.

### P8.20 is settled, from evidence that shipped four releases ago

The row wrote its own settling condition -- count the split rows one filer returns per split, and
if more than one, this is BLOCKING -- and was carried as unverifiable because the SEC host is
refused here and, it said, no split fixture ships anywhere. The v65 companyfacts fixtures contain
both filers the row names. ODFL returns 8 rows for 3 real splits, its 2020 three-for-two tagged
under four context ends; the cumulative product applied to the oldest fact is 34.171875 against a
true 6.75. Severity moved to BLOCKING, claim left verbatim. **Nothing re-asked the question when
the evidence arrived**, and `LOOP-STATE.md` still listed the row as unresolvable in this
environment.

### Found by the fixing

Three rows no audit could have reached, because each appeared only once a fix was standing:
**P11.144** (the integrity check derives every field's tick from the finest print in the whole
payload, which is wrong for a genuinely mixed-precision record -- registered rather than absorbed,
because closing it changes P8.18's tick model), **P11.145** (the pinned filing-source module
defines no coded raise class at all, so about thirty raise sites reach the Handler as
unclassified), and **P11.146** (an alignment fixture that was passing *because of* P11.120 -- the
third instance in this register of a shipped test asserting the defective behaviour rather than
the rule). Two more came out of the fixers' own reports and are registered rather than dropped:
**P11.147** and **P11.148**.

### Carried, each with its next step named

**P11.124** -- the strict repair was implemented and measured, not estimated: it breaks 21
assertions across seven certified reproductions, and two of them are unconstructible under it (a
1.9-year load can detect no episode at all; a 313-day sawtooth loses all 18 of its blind
exclusions). Rewriting seven certified reproductions to carry two years of lead-in is a change to
the corpus, not to a defect. The attempt was reverted in full and the module is byte-identical to
its v77 state. **P11.144**, **P11.145**, **P11.147**, **P11.148** as above.

### Close

Found 35 (30 by the audit, 5 by the fixing) · fixed 30 · carried 5. Suites: **1,646 checks across
eleven files**, up from 1,478 at v77, all green with the network blocked -- 93 + 143 + 130 + 271 +
54 + 27 + 141 + 43 + 97 + 350 + 297, summed rather than asserted. C0's correspondence is 21 floors
against 21 declared denominator keys, up from 20 and 20, and it is now derived from the module's
own source inside the suite rather than checked by hand.

## v77 — 2026-09-02 · The last fix is the most likely defect, and it was — twice

**Pass 16, lens L7 — adversarial replay of the last pass.** The lens says to take the previous
pass's diff and attack only that. Pass 15's diff was 501 lines over nine files. It returned
**26 confirmed defects**, every one reproduced by execution before it was written down, and the
two that matter most are the two the lens predicts by name: a fix that reintroduced the bug it
was one layer above, and a test written from the fix's behaviour rather than from the rule.

**Negative control run FIRST**, against `stock-analysis-v76.skill`: **PASS** — C10 named Kenneth
French removed from the registry, C14 named OPEN row P6.14 deleted. Both planted losses caught by
name.

### P11.88 (BLOCKING, FIXED v77) — the limb that closed P11.86 reintroduced P8.82

v76 gave C11 a file-inventory limb, and it handed `_excused` a **raw path** where all seven
sibling classes hand it a `NAMERS`-built naming regex. `_excused`'s own docstring states the
contract — *`naming` is a regex that matches the token only in a form that names it* — and
`"shipped file"` was the only class with no `NAMERS` entry at all. So any ordinary sentence
mentioning a path within 120 characters of a deletion-marker word excused that file's real
deletion, and C11 printed an affirmative `DECLARED FILE REMOVAL` receipt for a removal nobody
declared.

That is **P8.82 verbatim, one layer down**: C11 excusing a real deletion — the second F1
implementation, gone since v49 — on a sentence about Alpha Vantage call budgets that merely
contained the word *total*. *(Naming that callable in call form would re-animate it for C13,
which requires every call form the corpus writes to resolve in the package. The gate caught this
line being written, which is the second time in this release that the sentence describing a
defect re-created it — see P11.91's note on the words "a rule 951".)* Reproduced by construction on P11.86's own named victim, with one ordinary
sentence appended to `references/research.md`: `DECLARED FILE REMOVAL 1:
harvest/companyfacts/CIK0000018230.json`, `0 gone` on all seven token classes, `PROBLEMS: []`,
and `release.sh` printing *PASS nothing vanished without an explicit deletion marker* at exit 0.

**Measured on the shipped corpus with no construction at all**, which is what makes it BLOCKING
rather than theoretical: **5 of the 83 paths in `stock-analysis-v76.skill` were already excused**
— `SKILL.md`, the rulebook itself, by `references/scoring.md`'s sentence *"SUPERSEDED v33 by the
adequacy test, SKILL.md rule 209."* — and the exposed surface **grows with the register**, which
grows every release: 4 of 81 at v66, 5 of 83 at v75 and v76. **Two independent reproductions, by
two auditors over disjoint file groups who did not see each other's work.**

Closed by giving the class a `NAMERS` entry like every sibling: the path `re.escape`d inside a
**backticked code span**. The form was verified against the corpus rather than assumed — every
deletion marker in v76 was grepped and the 18 path-shaped tokens inside the window pulled out,
and **not one is a declaration about a file**; they are register rows quoting a path in *single*
quotes, which is why single quotes are not admitted. Backticks name rather than mention precisely
because they are rare: 133 of 1,573 path occurrences. **Residual: 5 of 83 → 0 of 83 on v76, 4 of
81 → 0 of 81 on v66.** `re.escape` alone fixes nothing — the bare escaped path is still 5 of 83 —
so the naming form is the whole repair and the escaping is P11.89. The excuse is **narrowed, not
closed**: the same deletion declared as a backticked path beside a marker still ships.

### P11.92 (BLOCKING, FIXED v77) — the cleanup job could delete unlanded work and call it merged

v76's new `branch-cleanup.yml` took its merged-only snapshot at the top of the job and deleted by
name with **no old-value check**, so a branch receiving an unmerged push while the job ran was
deleted and reported as merged. The v74 handler already carries exactly this guard, with the
comment *"Another push may have landed on this branch while the gate ran; that work is NOT merged
and deleting it would destroy the only copy."* Reproduced by lifting the step's `run:` body out
of the YAML and executing it against a real bare `origin` with `git` shimmed: `deleted=1`, the
unlanded WIP commit **destroyed**, receipt `merged into main`. A branch pointing exactly *at*
`main` — a freshly created in-flight branch — was deleted too.

And its deletion "verification" read an unreadable `ls-remote` as *gone* rather than *could not
ask* (**P11.93**): with a 403 on the delete and an unreachable host on the read, `deleted=3
skipped=2 failed=0`, exit 0, step summary *3 deleted*, **all six refs still standing**. A read
that failed is a **third outcome**, not the clean one — P11.81's lesson one notch finer.

Both fixed, with the whole group measured **287/298 against the stashed original → 298/298**.
Also closed: **P11.94**, the job now refuses unless it is running as the default branch's own
copy, because `workflow_dispatch` runs the workflow file **as it exists at the dispatched ref** —
which made this the only workflow holding `contents: write` whose body a `claude/**` branch could
rewrite, the property v72/P11.80 was written to remove; **P11.95**, a dry run reported
`deleted=N`; **P11.96**, the default-branch refusal was unreachable dead code whose condition
`[ A ] || [ B ] && [ A ]` reduces to `A`, and `main` was printed in no receipt at all.

### Four mutants survived pass 15's own fixtures

The lens was applied to the tests by **mutation**, not by reading: seven mutations of the new C11
limb, **three killed and four survived**. Each survivor is a row. **P11.106** — the assertion
whose message says the limb counted the *previous* release asserted `>= 60`, which both 83 and 82
satisfy, so `counts = (len(ninv), …)` survived; and that operand is C11's **vacuity floor**, so
P9.41 was reintroducible with the suite green. **P11.107** — the must-fire fixture used one victim
in one root, so filtering `pipeline/state/` out of the previous inventory survived and made
P11.86's second named payload invisible again. **P11.108** — the excuse branch was asserted
nowhere, so `unexplained = list(gone_files)` survived, under which any *intended* removal blocks
the build forever (P1.10). **P11.111** — a floor receipt named seven classes where `FLOORS` holds
eight, and three of its seven typed figures were wrong.

### P11.91 (SERIOUS, FIXED v77) — the sixth turn of the P7.7 family, caught at its own build

Pass 15 wrote its own measurement into the shipped header as `Of **951** suite assertions` —
exactly the form `_RULE_HEADING` reads as a rule **definition**, so the number cited *itself* and
rule 951, which has never existed, entered the corpus. The next release to touch that sentence
loses the token and C11 aborts on it; and removing the number *without* a deletion marker is
itself the loss, so the trap contains its own defusal. Closed at the source, with the removal
declared on the same line. The detector added for it was **measured for noise across all thirteen
shipped packages v64–v76 before it was asserted**: every one returns the empty set except v76,
which returns exactly `['951']`. **285/286 against v76's `SKILL.md`, 286/286 after.**

*Caught while fixing it, and worth saying plainly:* the first draft of the correcting sentence
contained the words *a rule 951* — the citation form `_RULE_CITED` matches — so the sentence
explaining that 951 is not a rule was re-minting it as one.

### P11.112 (SERIOUS, FIXED v77) — the fixture proving a declared deletion lands was one

The P9.39 block wrote the qualified Kenneth-French pin, backticked, eight characters from
`is DELETED`, as **one source literal** — and this suite ships **inside** the package, where
`_all_text` reads every `.py`. So the fixture was a live declaration in the shipped corpus:
`REGISTRY.beta_industry` measured **1 of 146 registry keys excusable** at v75 and v76, on that
line and nothing else. The canary would still have fired, because it deletes the row from
`pipeline/sources.py` where C10 sees it too; what was compromised is **C11's independent limb**,
one of the two checks that exist because of this exact provider. The string is assembled now.

### Seven of pass 15's published numbers did not reproduce

Corrected on every surface, with the **claims left verbatim** — a register that edits its own
findings to match today cannot be read backwards. The load-bearing one is **P11.98**: P11.86 says
a shipped file can vanish and *every check passes*, and then narrows the class to the data
payloads, stating that the re-measurement *narrows the class rather than widening it*. Swept all
83 files one at a time against the v75 gate: **37 of 83 already failed**, through C4, C14 and
C3b — and the invisible 46 contains the **entire build-and-gate toolchain**:
`scripts/f1_engine.py`, the module doctrine 217 says every published number must reproduce
through, and `scripts/release.sh`, the only sanctioned build path. **The class is wider, not
narrower.** Also **P11.99** — the one failing deletion is attributed to C1's and C3's document
floors, which *pass* at 11 against a floor of 5; the real failures are C3b and C14, and C14's
`os.path.exists` is already a per-file existence check on a shipped path. **P11.101**, 33 of 83
and not 40, with C6 counting 11 of them. **P11.102**, the `ok(True)` denominator is 963 and not
956, nine stand-downs and three helper branches and not eleven and one — the row whose subject is
the honesty of a published denominator published a wrong one, and disagreed with itself inside one
field. **P11.103**, **P11.104**, **P11.109**.

### P11.100 (SERIOUS, FIXED v77) — a carry that is only prose is a carry that is lost

Pass 15 carried C8's converse inside the **note of a row marked FIXED**, where the loop's own
authoritative computation cannot see it. Measured: 129 OPEN rows and none of them the carry; then
the 889 characters of carried text were deleted from the register and the package rebuilt, and
**the whole gate stayed green** — C14 PASS, CONSISTENCY GATE PASS, C11 zero problems — where
deleting an OPEN row fails C14 by construction. C8's converse is **P11.105** now, an OPEN row the
loop can see, and a FIXED row claiming a carry must name the OPEN row that carries it.

### Carried, and both are visible to the loop

**P11.105** — C8's converse, the within-one-build case: closing it needs the shipped roots
*derived from* `release.sh`'s own `build_package` rather than re-typed, which is the drift that
produced P8.6, P8.55 and P9.13. **P11.113** — P9.39's residual ratchet is pinned to the v66
corpus and the function class now measures **14 of 223 against a standing bound of 13**, with 13
of the 14 caused by the phrase *no longer* in ordinary English. Re-pointing the bound or narrowing
the marker are both changes C0 must be told about in the same breath, so the decision is stated
rather than taken.

**Weights unchanged: 0.70E + 0.30Q.**


## v76 — 2026-09-01 · A shipped file could vanish and every check passed

**Pass 15, lens L6 — the gate auditing itself.**

### P11.86 (SERIOUS, FIXED v76) — nothing compared the package's file inventory

L6 says the only real test of a gate is to construct a package it *should* fail. Three files were
deleted from `stock-analysis-v75.skill`, one at a time, each re-zipped and run through
`pipeline/consistency.py`:

```
harvest/companyfacts/CIK0000018230.json             -> CONSISTENCY GATE: PASS
pipeline/state/consensus_cache/COST.EARNINGS.json   -> CONSISTENCY GATE: PASS
harvest/probe.py                                    -> CONSISTENCY GATE: PASS
references/backtesting.md                           -> FAIL  (C1/C3 document floors, by accident)
```

**Every limb that looks like it should have caught this did not.**

* **C8** prints *package matches the working tree byte-for-byte* and reported `82 files compared;
  drift: 0` against a baseline of 83. It iterates the files it finds **in the package** and
  compares each to the tree, so a file the package does not contain is never iterated — **a
  deletion is invisible to it by construction.** That is P1.4's class (*"C8 compared 38 of 67
  files while printing byte-for-byte"*), fixed in v60 for the files it examines and never extended
  to the files it does not.
* **C6** is the check actually named *packaging completeness*. It counts 30 source modules and 11
  regression fixtures; the deleted payload is in neither count, so it printed PASS unchanged.
* **C0** cannot report the vacuity: its C8 floor is **60 against a real 83**, so twenty-three files
  can leave before the floor binds — P8.57's slack-floor shape.
* **C11**, the release-over-release loss check built for exactly this class, reported **`0 gone`**
  on all seven token classes, because it tokenises text and symbols and had no notion of a path.
* **`shipcheck.sh`** compares the committed package to a **rebuild from the same tree**, so a file
  that fell out of the tree is absent on both sides and the two agree.

**Re-measured to the right resolution, because the first measurement was coarser than the truth.**
A `.py` deletion **is** caught — C11's python-function limb names 16 vanished symbols. What is
invisible to every limb is a **data file**, which carries no symbol at all; both JSON deletions
reported `0 gone`. Those are the shipped payloads the suites, the negative control and L8's
live-fire read, and they are the majority of the untracked set. The two statements describe
different layers and are both true: the **gate** saw nothing in all three cases, and **C11** saw
nothing in the two data cases.

**This is the Capital IQ and Kenneth French loss — the loss this project was built around, and the
reason C10 and C11 exist — one layer down, at the level of files rather than rulebook tokens.**

**The fix.** `pipeline/regression.py` gains `_inventory(root)`, the set of package-relative paths
excluding `__pycache__`, and `compare()` diffs the previous release's inventory against the new
one. A path present in the predecessor and absent from this release is a **loss**, reported through
the same deletion-marker excuse every other class uses, so an intended removal is *declared* and an
accidental one is a problem. The limb declares its denominator to C11's own `FLOORS` at 60, so it
cannot report vacuously — C0's rule, applied inside C11.

**It is placed above the floor loop, and the first cut was not.** That loop indexes
`counts[label]` deliberately, never `.get`, on the stated principle that *a missing limb is a
defect* — so a limb added after it raised `KeyError` on every call. The code did exactly what its
own comment says it does, and the ordering is now load-bearing.

**It fires, and it is quiet when it should be:** a package built as v75 minus either JSON payload
is a reported loss where every existing class printed `0 gone`; against the real v74 predecessor it
reports 83 files, 0 gone, and says nothing. **Fails-before/passes-after:** `test_regression`
**264/268** with `regression.py` at its v75 original, all four new checks failing; **268/268** with
the limb in. *(**Corrected in v77, P11.109.** That pair was taken at a mid-pass tree and published
as the release's. Re-measured against the tree that actually shipped: **270/274** with
`regression.py` at its v75 original and **274/274** with the limb in. The delta — four failing
checks, and which four — reproduces exactly; the denominator does not, because the six executed
assertions of the branch-cleanup block landed in the same commit and after the receipt was taken.
The fails-before/passes-after pair is this project's currency of proof, so a receipt that does not
reproduce from the shipped tree is the claim-without-a-repair the register exists to refuse.)*

**Carried, with the next step named.** **C8's converse is still missing** — it does not enumerate
the tree's shippable set and report a file present there and absent from the package. That is a
different failure (an incomplete *build*, not a loss *between releases*), and closing it needs the
shipped roots **derived from** `scripts/release.sh`'s own `build_package` rather than re-typed,
which is the discipline the automerge suite-list already follows and the reason it is not done here
in passing.

### P11.87 (RECORDED, FIXED v76) — two assertions that could not fail

Every `ok(...)` call in the eleven suites was classified by the **shape** of its predicate: **951
total**, 13 of the literal form `ok(True, ...)`. Eleven are legitimate — eight are stand-downs
whose own text says so, three are the success branch of a helper whose `if`/`else` did the real
work above. **Two assert nothing at all:** `test_sources.py:389`, restating in prose what the two
assertions above it had proved, and `test_crossrules.py:68`, an argument for the design rather than
a test of it. Each added one to the PASS count on every release while examining nothing — **C0's
own doctrine, violated at the assertion level, where C0 does not reach.** Both folded into the
assertions they decorated, so nothing said is lost and the count is honest. Re-measured after: 12
of 956 remain, every one a genuine stand-down or helper branch.

### One-click branch cleanup

`.github/workflows/branch-cleanup.yml`, `workflow_dispatch` only — no push trigger, no schedule.
It deletes a remote branch only where `git merge-base --is-ancestor <tip> origin/main` succeeds, so
the ref holds no commit `main` does not; only `claude/**` and `proof/**`, the prefixes the automerge
trigger itself accepts, with the default branch refused by name as well; **dry run unless `confirm`
is typed as the literal word `DELETE`**; every branch printed, deleted **or skipped, with the
reason**; and each deletion **verified by re-reading the ref**, never inferred from an exit code —
P11.81's lesson, one layer over.

**Simulated against the real remote at v75: 8 of 16 candidates merged, 8 carrying unmerged
commits** — among them `claude/stoic-sagan-cwfaen`, which P11.77's row names as holding pass 8's
fixes that never landed. The merged-only guard is not theoretical protection here.
*(**Corrected in v77, P11.104.** Re-measured with the job's own predicate,
`git merge-base --is-ancestor <tip> origin/main` at `ef1509e`: the candidate set of **16**
reproduces and the split does not — it is **5 merged and 11 carrying unmerged commits**, not 8 and
8. `main` is linear between `ef1509e` and `c5363fc` and the job shipped dry-run only, so nothing
consumed a merged branch in between and this is not drift. The error is in the safe direction — the
job would have deleted five, not eight — and it is corrected anyway, because it is the number a
reader would use to sanity-check a real run of a tool that destroys refs, and because v77's P11.92
has since measured that this job can delete a branch that is **not** merged. A live-remote
measurement has no artefact and no test can re-derive it, so the standing repair is to paste the
job's own dry-run output rather than restate it.)*

### What L6 examined

**17 check identities** (C0–C14 including C3b and C12b), **12 constructed packages**, and **951
suite assertions** classified by predicate shape. Two findings.

**Suites: 1,440 checks across eleven files, all green.** Register: 386 tracked · 257 FIXED · 129
OPEN · 16 BLOCKING.

## v75 — 2026-09-01 · What the code mandates, the rulebook must name

**Pass 14, lens L5 — prose against code.** The first lens consumed since pass 8; passes 9–13 were
each scoped by the owner and spent none.

### P11.85 (SERIOUS, FIXED v75) — ten of C5's thirty-nine mandated calls were named nowhere

Rule 217b's mandate is that where the sourcing layer can produce a quantity **it produces it, and
no other route to that quantity is admissible**. C5 enforces that every mandated function is
importable **from the package**. **C5 asks about importability and has never asked about mention.**
So a call can sit on the mandate list, ship in every release, pass C5 every time, and be nameable
by nobody — because the document a leg actually reads never says it exists.

Measured at v74 against the standard the corpus itself uses — the call carried inside a backticked
code span, either qualified as `module.func` or as a call `func(` — across `SKILL.md` and all
eleven `references/` files, **ten were absent in every form**:

```
sources.is_search_sourced   sources.rejected          sources.price_bearing
sources.resolve_slug        sources.assert_right_report
sources.beta_providers      sources.composite_legs    sources.audit_composites
acceptance.informative      crossrules.check
```

**The near misses are the tell.** *informative* appears eleven times in `SKILL.md` and every one is
the English adjective — *"Where both headlines are informative"* — never the call. *crossrules*
appears twice and both are the filename `crossrules.py`, never `crossrules.check(...)`. A grep for
the token finds them; a leg looking for the **call** does not.

**What each guards says what it cost.** `price_bearing` decides which pages carry the shell's live
quote, which is what the price-blind wall applies to. `assert_right_report` and `is_search_sourced`
are both halves of doctrine 221 — the search SELECTS, the document VERIFIES. `composite_legs` and
`audit_composites` are C10's reconciliation of the registry against the rulebook's own composition,
which is the Kenneth-French loss class. `beta_providers` states what the beta construction actually
has. `rejected` records why a candidate connector was dropped and raises where it was never
assessed. `informative` decides **which tolerance adjudicates an acceptance pair**. `check` is
C13's entry point. A leg following the rulebook literally would do that work by hand — the one
route 217b names as inadmissible.

**This is P1.12 at five times the size, eleven releases later, and the corpus said so itself.**
217b's last row still reads *"NAMED HERE FOR THE FIRST TIME (v60). Both are on C5's mandate list
and both are load-bearing, and until now the ONLY place either was named was C5's list itself."*
That was written for two calls in v60. Ten more were in that state the whole time.

**Closed in two halves, and the second is the point.** Eight new rows in the 217b mandate table, in
its own quantity/call/never shape, each naming what the call must never be replaced by — because a
mandate with no named alternative is a preference. Then the structural half:
`pipeline/test_regression.py` now asserts that **every** C5-mandated call is carried in a backticked
code span in `SKILL.md` or `references/`. **Backticked spans only, never raw text** — the whole
defect is that a bare token can be an English word or a filename while the call is absent, so a
prose match would pass on exactly the two cases the check exists to catch. Same form-versus-mention
discipline as the whole-line automerge trailer and the column-zero `IN FLIGHT` anchor. A second
limb requires the mandate list to still hold at least 39 entries, so the check cannot be satisfied
by shortening the thing it measures — C0's rule, applied to a suite assertion.

**Fails-before/passes-after:** `test_regression` **262/263** with `SKILL.md` at its v74 original,
the naming check failing and listing all ten in its detail line; **263/263** with the rows in.

### P11.82 (SERIOUS, FIXED v75) — the owner's decision on the pass lock

**The lock is released by an explicit release step in the pass-close procedure, never as a side
effect of the trailer commit. A pass that lands more than once keeps `IN FLIGHT` set across every
landing and releases only at close.** The claim is a statement about the **pass**, not about a
commit.

The old rule — *released in the same commit that carries the trailer* — is sound only while a pass
closes once. Pass 12 could not: P11.80's fix was a `workflow_run` handler, and `workflow_run` fires
only for handlers already on the default branch, so the proof runs that were its passes-after
evidence could not exist until the fix had landed. Obeying the old rule literally would have
written `IN FLIGHT: none` to `main` while the pass still held v73 — and §6 derives the next version
from `main`'s `.skill` files, so a second leg starting in that window computes the same `vNN`.
**That is P11.77, re-opened by the rule written to close it.**

**Four locations changed, and they are the only four in the corpus:** `.claude/skills/audit-loop/
SKILL.md` §0 (the release sentence in the lock's own definition) and §7 (the release step itself);
`LOOP-STATE.md`'s preamble; and `pipeline/test_regression.py`, whose P11.77 assertion **encoded the
old coupling** — it required `IN FLIGHT: none` and `Automerge: pass-closed` to co-occur in §7, so
the corpus was asserting the very thing this decision removes. It is retargeted, not deleted: it
now requires the old coupling to be **absent by name** and §7 to carry the multi-landing rule.

**And the first cut of that replacement was itself vacuous, which is recorded rather than quietly
fixed.** It asked whether the word *explicit* appeared anywhere in §7 — and it did, in P11.81's
unrelated comment *"`bash` EXPLICITLY"* — so the check passed against the very text it was written
to reject: 259/260 against the v74 original, one failure where two were owed. It now asserts the
old coupling's **absence by name**, which cannot pass against the old text by construction.
Fails-before/passes-after with that fixed: **259/261** → **261/261**.

### P11.84 (SERIOUS, OPEN) — registered, and deliberately not remedied

v74 decides treasury month-file completeness from the file's contents alone, so a month the source
**genuinely never published through** raises on every run, with no escape. That raise is correct
and it is also permanent: `treasury_10y(as_of)` cannot return, so the risk-free rate cannot be
built, so no DCF and neither exit ladder can be produced for any `as_of` inside that month. **The
name is not analysable as of that date.** The trade is deliberate — a raise is reported (217b) and
a wrong risk-free rate is not — and this row names its price rather than undoing it.

**The remedy must be an explicit owner-recorded override keyed to a named month and a named
reason**: a pinned table (a construction under 218z, so it moves only with the owner's answer)
carrying the `YYYYMM`, the last print the source actually published, the reason, and the date and
author of the entry. A run whose month matches serves the short file **and states in the memo that
it did so and why, citing the row**.

**What is forbidden, and the row says so in terms:** any rule of the form *if the file is short and
a re-fetch returns the same short payload, conclude the source has nothing more and serve it.*
**That is the mtime mistake in a new costume.** The mtime limb inferred a fact about the SOURCE
from a fact about the local ARTEFACT; an inferred-outage rule infers a fact about the SOURCE from a
fact about the FETCH — and it is satisfied by every case the raise exists to catch: an intermediary
cache serving a stale copy (which the raise's own text already names), a proxy returning a
truncated body, a partial write, an incident on the wire rather than at the publisher. **The
override must be testimony, not inference.**

### What L5 swept and found clean

Five mechanical sweeps produced nothing live, and the negative results are the evidence that the
one finding is the finding: prose naming a callable or attribute the code does not define (the one
hit, `sources.PRICE_BEARING_PAGES`, is inside a P6.7 note that already marks both halves
**superseded**); raise codes the prose tells a leg to expect (all resolve — they are emitted through
each module's `Raise(code)` helper, which prefixes `RAISE`); documented call signatures against real
ones, 122 checked; the 217b mandate table's own nineteen calls, every one resolving with a
compatible argument list; and docstrings claiming a raise the body lacks, 54 checked, every flag a
claim about a helper or a caller rather than about itself.

**Suites: 1,431 checks across eleven files, all green.** Register: 384 tracked · 255 FIXED · 129
OPEN · 16 BLOCKING.

## v74 — 2026-09-01 · A filesystem mtime is not evidence about a file's contents

**Pass 13, scoped by the owner: close P11.79.** No lens; pass 14 takes L5.

**The principle is the owner's and was not reopened here.** A filesystem mtime is not evidence
about a file's contents. Any repair leaving mtime in the completeness decision is rejected.
Completeness is decided from what the file *contains*, or from an explicit recorded verdict about
what the source published — never from when the file was written. Where the two conflict, prefer a
spurious raise over a silently wrong rate: **a raise is reported (217b) and a wrong risk-free rate
is not.**

### P11.79 (BLOCKING, FIXED v74) — the three routes, and why the repair is a deletion

| route | decides completeness from | month-end federal holiday | needs | how it fails |
|---|---|---|---|---|
| **(a) sidecar** — record what the last fetch returned | an explicit recorded verdict | irrelevant; the verdict is about the payload | no calendar, no extra fetch | goes stale, is deleted, or disagrees with the file beside it; adds a file, a format and a trust question |
| **(b) in-process memo** — this run may not read its own write | mtime, for anything the memo does not cover | irrelevant; never reaches the case | no calendar, no extra fetch | **does not reach the defect at all** — the reproduction's runs 2 and 3 are separate processes |
| **(c) preserve the pre-fetch mtime** across `os.replace()` | mtime, by construction | irrelevant; never reaches the case | no calendar, no extra fetch | silently, on every path that does not go through `_download` — a restore, a copy, a container image, a `git checkout` |

**(b) and (c) are rejected by the principle outright**, and (b) does not even reach the defect.
**(a) is the only survivor — and measuring it collapses it to its zero state.** Ask what verdict a
sidecar would record and the answer is *whether the payload reached the coverage deadline*, which
is a function of the payload. The file already contains it. Re-deriving it from the bytes on every
call is strictly better than caching it beside them, because a cached verdict can disagree with
the file it describes and a derived one cannot. So the repair is the **first** basis the principle
names — decide from what the file contains — and the implementation is a **deletion**:
`_month_file_covers` loses `mtime_is_evidence` and its `os.path.getmtime` limb, and
`treasury_series` passes no flag at either call site.

**The limb was never protecting anything.** It is reached *only after* the coverage limb has
failed — only for a file whose last print is before `min(as_of, month end)` less
`_UST_LAG_DAYS` — and for a closed month a complete file never is. Measured over the **252 months
from 2015 to 2035**, against the federal-holiday calendar with the observed-day rule:

```
largest gap between a month end and the last publishing day
   3 days   2032-05-31 (Mon)  ->  2032-05-28 (Fri)     Memorial Day
   3 days   2027-05-31 (Mon)  ->  2027-05-28 (Fri)     Memorial Day
   3 days   2021-05-31 (Mon)  ->  2021-05-28 (Fri)     Memorial Day
   2 days   2035-09-30 (Sun)  ->  2035-09-28 (Fri)
allowance _UST_LAG_DAYS = 4        margin = 1 day
```

So the "complete backtest month" the limb was said to protect was already being served by the
coverage limb, on its contents. The limb only ever fired on a file that was **genuinely short** —
the one case where serving it is wrong. **A month the source truly never published through now
raises on every run instead of being served.** That is the direction the principle requires.

**The reproduction, before and after.** Cache stopping 2026-08-04, stamped mid-month; the feed
returns the same short body; `as_of` 2026-08-28, deadline 2026-08-24.

```
BEFORE                                                          AFTER
run 1: RAISED macro.treasury_cache_stale     fetches=1 (+1)     run 1: RAISED   fetches=1 (+1)
run 2: RETURNED ('2026-08-04', 4.21)         fetches=1 (+0)     run 2: RAISED   fetches=2 (+1)
run 3: RETURNED ('2026-08-04', 4.21)         fetches=1 (+0)     run 3: RAISED   fetches=3 (+1)
```

**The raise's own remediation text was the trigger** — *"Either treasury.gov has not published
through that date yet (re-run after it does)"* — and the re-run was the run that read the file the
raise left behind as final. Nothing that was served has stopped being served: a **complete**
August file stamped **mid-month**, with the network refused entirely, returns
`('2026-08-27', 4.99)` on all three runs with `fetches=0` — the state the deleted limb could never
have rescued, served on contents alone.

### P11.83 (SERIOUS, FIXED v74) — the assertion that credited a limb it never executed

`pipeline/test_datalayer.py`'s third P8.72 check planted the **complete** August fixture, stamped
it 2026-09-02 under the comment *"fetched AFTER the month closed"*, failed every fetch, and read
*"a month file fetched after its month CLOSED is still served from cache — it cannot grow again"*.
**The mtime was never read.** The fixture's last print is 2026-08-27 against a deadline of
2026-08-24, so `_month_file_covers` returned `None` from the **coverage** limb two lines earlier.
Proved by replacing `os.path.getmtime` with a function that raises: that fixture passes untouched,
the short fixture reaches the limb and raises.

So the mtime limb had **no test in the corpus at all, in either direction**, while the one
assertion that appeared to cover it was passing for a different reason — P1.1's class (C10
printing PASS for seven releases on an empty denominator) arriving in a suite assertion. **The
cost is measured:** pass 12 read that message, believed the limb was protected by a green test,
recorded that belief in P11.79's note as one of three reasons the repair was not the small one,
and a BLOCKING defect on the risk-free rate was deferred a whole pass on it. That note is now
corrected in place.

The one assertion is three. It keeps its 2026-09-02 stamp deliberately, so the mtime's
irrelevance is **asserted** rather than merely arranged: a complete file is served *because its
last print clears the deadline*; the **same bytes stamped mid-month** are served identically with
the network refused; and — the statement the old message was making and never tested — **a short
file is never served, however recently it was written.** Against the v73 tree that third check
returns `('2026-08-04', 4.21)`.

### The handler deletes the branch it merged

The session that opens these branches cannot: its `git push origin --delete` goes through a
sandbox proxy that answers *Everything up-to-date* and leaves the ref standing. Twenty-one dead
branches had accumulated by v73. The delete sits **inside the successful-push arm** and is
unreachable from every error path — a branch that was refused is the only copy of work that has
not landed. It refuses a ref that **moved during the gate**, accepts only `claude/**` and
`proof/**`, and **verifies the deletion by re-reading the ref** instead of trusting an exit code,
which is P11.81's lesson one layer over.

### Evidence

Fails-before/passes-after, one file at a time. `test_datalayer`: **245/251** with
`scripts/macro.py` at its v73 original, **246/248** with `pipeline/test_datalayer.py` at its v73
original — the two failures being v71's own assertions, which encoded the decision this pass
reverses — and **251/251** with both. `test_regression`: **255/259** with
`.github/workflows/automerge.yml` at its v73 original, **259/259** with the deletion step in.

**P11.78 is annotated with the reversal and P11.79 with what P11.78 got wrong**, so neither row
can be read alone and reach the old conclusion. P11.78's fix is not deleted: its probe still names
its test, whose assertion now sweeps five mtimes spanning mid-month, month end, the day after and
four months later, and requires the same verdict at every one.

**Suites: 1,427 checks across eleven files, all green.** Register: 382 tracked · 253 FIXED · 129
OPEN · 16 BLOCKING.

## v73 — 2026-09-01 · The old merge path is out, and the handler refused a tampered branch

**Pass 12's second landing.** v72 added the `workflow_run` handler; v73 deletes the push-triggered
gate that v72 had to keep beside it. **The fix is not in until the old path is out**, which is why
P11.80 closes here.

**Why v72 could not close it.** `workflow_run` fires only for handlers **already present on the
default branch**, so the release that installs the handler cannot be merged by it. Measured, not
predicted: pushing the split produced exactly one run — the trigger, firing alone — and `main` did
not move, because `main` still carried the old push-triggered gate and nothing was listening. v72
therefore carried `.github/workflows/automerge-bootstrap.yml`, v71's `automerge.yml` verbatim
under a new name, on `claude/**` only, for one landing. While it sat on `main`, a `claude/**`
branch still carried its own editable copy of a merge gate — the hole, live. v73 removes it, and
`pipeline/test_regression.py` now asserts its absence so it cannot come back quietly.

**Passes-after evidence: two CI runs against `main`'s handler.** Both proof branches are
`proof/**`, which the bootstrap did not match, so nothing but the trigger and the handler could
act on them and the verdicts are provably the handler's.

| | branch | run | conclusion | `main` |
|---|---|---|---|---|
| **a** | `proof/gate-tamper` @ `620b6ad` | [33482017319](https://github.com/SINARAMA/Stock-analysis/actions/runs/33482017319) | **failure** at step 6 | `212ca137d167` → **unchanged** |
| **b** | `proof/gate-good` @ `eab0d7e` | [33482264177](https://github.com/SINARAMA/Stock-analysis/actions/runs/33482264177) | **success** | `212ca137d167` → `eab0d7eab07e` |

`proof/gate-tamper` deleted the entire shipcheck step from **its own** copy of the workflow — 56
lines, banner and all — *and* left its committed `.skill` one commit stale. Under the pre-v72
design that branch merges with no shipcheck at all. Instead: step 5, the trailer read, **passed**;
step 6, **`shipcheck — does the branch's committed .skill re-derive from its own tree?`**,
**failed**, naming `stock-analysis/CHANGELOG.md` as the one differing entry; step 7, the merge,
was **skipped**. That branch's own copy of the handler was never consulted.

**Fail-closed, demonstrated rather than asserted.** `proof/gate-notrigger` deletes
`automerge-trigger.yml` and carries the trailer, on a tree that would otherwise merge and gate
clean. **Zero workflow runs were created for that push.** A push workflow is created from the
pushed ref; that ref has none matching `proof/**`, so no trigger run exists, so no `workflow_run`
fires, so no handler runs. `main` stayed at `eab0d7eab07e`. **The only power a branch has over its
own trigger is to refuse *itself* a merge — there is no edit to a branch that causes more to be
merged than the gate allows.**

**The standing limit is unchanged and is worth naming.** `.github/` is not packaged, so C8, C11
and C14 still cannot see these files, and the assertions in `pipeline/test_regression.py` that
read them still stand down when the suite runs from an extracted package. What v72 and v73 changed
is not that the file is watched — it is that **the file is no longer read from the branch being
judged.**

**Still open and carried to pass 13:** **P11.79** (BLOCKING) — the live mtime escape at
`treasury_series`' first `_month_file_covers` call site, reproduction measured and recorded — and
**P11.82** (SERIOUS, reserved) — the lock's release rule assumes one landing per pass. Pass 13
takes **L5**.

**Suites: 1,420 checks across eleven files, all green.** Register: 381 tracked · 251 FIXED · 130
OPEN · 17 BLOCKING.

## v72 — 2026-09-01 · The merge gate was run from the branch it was gating

**Pass 12, maintenance — the last maintenance pass. Scope fixed by the owner:** record two
decisions that are his, determine whether P11.78 was scoped too narrowly, and close the hole where
the merge gate gates itself. No lens; pass 13 takes L5 and resumes auditing the skill.

**P11.79 (BLOCKING, OPEN) — P11.78 was scoped as a build fix and the same escape is live one call
site up, where it is silent instead of loud.** `_month_file_covers`' second limb reads *fetched
after the month closed, so it cannot grow again*, which is evidence only about a file some
EARLIER run wrote. v71 established that `_download`'s `os.replace()` stamps the file with *now*
and disarmed the limb at `treasury_series`' post-re-fetch `still` site. **But the write
persists.** The mtime it left is read by the NEXT run at the FIRST site — the cache gate before
`_download` — where the limb is still armed, and there a short payload is not merely served
without a re-test: it is served **with no re-fetch and no raise at all**.

Reproduced in this clone on 2026-09-01, curl stubbed to return the same short body, cache
`ust_202608.xml` stopping 2026-08-04 stamped 2026-08-05:

```
run 1: RAISED MacroRaise code=macro.treasury_cache_stale   fetches=1  mtime=2026-09-01
run 2: RETURNED ('2026-08-04', 4.21)                       fetches=1  mtime=2026-09-01
run 3: RETURNED ('2026-08-04', 4.21)                       fetches=1  mtime=2026-09-01
```

**The raise's own remediation text is the trigger.** It says *"Either treasury.gov has not
published through that date yet (re-run after it does)"* — and the re-run is the run that reads
the file the raise left behind as final and serves it silently. So v71 did not eliminate the
escape; it moved it from run 1 to run 2 and took the raise off it.

**It is the live analysis path, not the harness.** `_month_file_covers` ← `treasury_series` (both
sites, unconditionally once the cache exists) ← `treasury_10y(as_of)` at `macro.py:351`, and again
at `:353` for the prior-month fallback ← the `risk_free` field pinned in `pipeline/sources.py:275`
to provider `treasury`, phase `pre_lock` ← `data-sources.md` row 14, *CORE (auto-fetched, no user
action)* ← `valuation.md` §5's Ke build-up ← `f1_engine.py:195`
`ke = rf + beta*erp + crp + size + illiq` ← every DCF and both exit ladders. **An incomplete month
of macro data can reach a valuation**, on every run after the first, with no raise for
`interventions.Handler` to route and nothing in the memo to say a stale print date was used —
the up-to-79bp of risk-free rate that P8.72 and P9.9 both price.

**Registered and NOT fixed, deliberately.** The owner's instruction was to fix it here only if the
repair is the same one-parameter change already made at the other site. It is not, on three
counts: passing `mtime_is_evidence=False` at the first site would leave the flag with no caller
passing `True`, making the limb unreachable and the parameter a deletion wearing a parameter's
clothes; it would contradict a green assertion in `pipeline/test_datalayer.py` that plants a
COMPLETE August file stamped 2026-09-02 with every fetch failing and requires the cached answer;
and it would reverse a decision recorded in P11.78's own note — *narrowing it everywhere would
re-fetch a complete backtest month forever, which is the limb's whole purpose*. The real repair is
a different shape: the mtime is being asked to carry provenance it does not have. The row names
three candidate routes and says none of them is one parameter.

**P11.80 (BLOCKING, FIXED v73) — `automerge.yml` gated itself.** For `push` events GitHub runs the
workflow file **from the pushed ref**, so a branch that edited or deleted the `shipcheck` step in
its own copy merged without it. The guard could be removed by the thing it guards. Nothing else
watched the file: it is not packaged, so C8, C11 and C14 never see it, and the suite checks
asserting its content skip when run from an extracted package. Same class as P11.75, one level up.

**Closed with `workflow_run`, which runs the workflow file from the DEFAULT BRANCH.** The file is
split in two:

* `.github/workflows/automerge-trigger.yml` — `on: push` to `claude/**` and `proof/**`. It does
  as little as it is possible to do, because everything it does is attacker-controlled. It has
  `permissions: {}`, runs nothing from the repository, and does not check the tree out.
* `.github/workflows/automerge.yml` — `on: workflow_run` of that trigger, `types: [completed]`.
  It performs **all** verification itself and **does not trust the triggering run's conclusion**:
  it checks out `main`, fetches `github.event.workflow_run.head_sha`, verifies the
  `Automerge: pass-closed` trailer with the existing whole-line `grep -qxF` (now read off the
  commit with `git log` rather than out of the event payload, so the message never enters a shell
  or an environment variable), runs `shipcheck.sh` against that branch tree as its own **named
  step**, and only then merges. The `automerge-to-main` concurrency group and the post-merge
  verification limb on `main` are unchanged.

**It is fail-closed.** `workflow_run` fires on RUNS of the named workflow. A branch that deletes
`automerge-trigger.yml` creates no such run, so the handler is never woken and nothing is merged;
a branch that renames it is the same case, because `workflows:` matches on the workflow's `name:`
as resolved on the default branch. The only power a branch has over its own trigger is to refuse
itself a merge.

**The release that installs the handler cannot be merged by it, and this was measured rather than
predicted.** `workflow_run` fires only for handlers already present on the default branch. The
moment the branch stopped carrying a push-triggered gate it also stopped being able to merge
itself: pushing the split produced exactly one run — `33481317415`, the trigger, firing alone —
and `main` did not move, because `main` still carried the old push-triggered gate and nothing was
listening for a `workflow_run`. **A change to CI cannot take effect until it is on `main`, and the
only automated route onto `main` is the workflow the change replaces.**

So v72 also carries `.github/workflows/automerge-bootstrap.yml` — v71's `automerge.yml` verbatim
under a new name, triggering on `claude/**` only, **for exactly one landing**. While that file is
on `main` the hole is still live: a `claude/**` branch still carries its own copy of a merge gate
and can still edit it. **P11.80 is therefore OPEN in v72 and flips to FIXED in v73, which is the
release that deletes the bootstrap** — the fix is not in until the old path is out. The tampering
proof is not weakened by it: the proof branches are `proof/**`, which the bootstrap does not match
and which only the trigger and the handler can act on, so the refusal they produce is provably the
handler's. **No version number is reused** — §7 refuses that, and rebuilding v72 twice with
different contents is P11.77's own failure mode taken sequentially.

**Two owner decisions recorded, and neither taken here.**

* **Pass 5's twin-blind pair counts as ONE pass, so `PASSES COMPLETED` is 11.** One lens consumed
  (L1) and one release attempted. Two legs over one lens is one pass run twice for agreement,
  which is what twin-blind is; counting it as two would spend a lens the audit never spent and
  make every later pass number in `LOOP-STATE.md` and in `pipeline/defects.py`'s PART headers one
  low. The pending marker is removed and nothing renumbers.
* **The pass cap is raised from 12 to 40.** The terminator is unchanged and is not the cap: two
  consecutive CLEAN passes under different lenses. The cap is counted in passes while the
  terminator is counted in lenses, so every pass that spends no lens walks the cap toward its stop
  without moving the terminator — four of the first twelve were exactly that, so 12 could have
  ended the audit with four of the eight lenses never run.

**P11.81 (BLOCKING, FIXED v72) — the third of the four CLEAN conditions returned the CLEAN
verdict when its script did not run at all.** Found by running §7 rather than by reading it: this
pass ran its own manifest step, got `MATERIALLY IDENTICAL`, and the number was wrong.

`manifest.sh`, `negative_control.sh` and `release.sh` ship mode `100644` in git while
`passlock.sh` and `shipcheck.sh` ship `100755`. So the invocation form every prose surface
prescribes — `scripts/manifest.sh …` — exits **126 Permission denied**. §7's recipe redirects
with `>`, which redirects **stdout only**, so the diagnostic goes to the terminal and *both
manifests are created empty*; `diff` of two empty files succeeds; the recipe prints
**MATERIALLY IDENTICAL**. Measured on the v72 build:

```
prescribed form : new.man 0 bytes, prev.man 0 bytes  ->  MATERIALLY IDENTICAL
actually run    : 82 lines each                      ->  CHANGED
                  SKILL.md · pipeline/defects.py · pipeline/test_regression.py
```

That is P1.1's class exactly — C10 printed PASS for seven releases because its denominator was
empty and nobody asked whether it had run — arriving in **the owner's own stop condition**, whose
whole purpose is to say *we fixed nothing in this version; it is the same as the previous one*. A
pass could be declared CLEAN on a comparison that examined zero files. The negative control fails
the same way and is worse for it: §1's criterion is *the gate MUST FAIL*, so a 126 that planted
nothing, deleted nothing and printed nothing reads, to any caller testing only for non-zero, as
the control biting. **CI was never affected** — `.github/workflows/automerge.yml` already invokes
all three as `bash scripts/…`, which is why eleven releases of green said nothing about this.

**Fixed in two limbs, because a mode bit is not a repair on its own** — it does not survive every
checkout, copy or archive, and the CLEAN verdict may not depend on one. The three scripts go
`100644 → 100755`; and §§1, 6 and 7 invoke every script through `bash`, §7's manifest step
**REFUSES an empty manifest** instead of diffing two of them and agreeing, and §1 gains the
reading rule for the negative control: the verdict is the line *PASS — the gate caught BOTH
planted losses*, never the exit code alone.

**Suites: 1,419 checks across eleven files, up from 1,404, all green.** Fails-before/passes-after
on P11.80: `test_regression` **240/247** with both workflow files at their v71 state, **246/247**
with the handler split in and the trigger still absent — the fail-closed assertion firing by name
— and **250/250** with both in place. On P11.81, one limb at a time: **250/254** with the modes
back at `100644` and §7's recipe at its original, **251/254** with the modes fixed and the recipe
still original, **254/254** with both.

**P11.82 (SERIOUS, OPEN, reserved to the owner) — the lock's release rule assumes one landing
per pass.** §0 releases the `IN FLIGHT` claim in the same commit that carries the trailer, which
is sound while a pass closes once. P11.80's fix is a `workflow_run` handler, and `workflow_run`
fires only for handlers already on the default branch, so its proof runs cannot exist until it has
landed and its row cannot be flipped until a second landing. Obeying §0 literally would put
`IN FLIGHT: none` on `main` while this pass still holds v73 — and `passlock.sh version` derives the
next free version from `main`'s `.skill` files, so a second leg starting in that window computes
the same `vNN`. **That is P11.77, re-opened by the rule written to close it.** What this pass did:
the v72 commit carries the trailer *and* an advanced claim (`version v73`), because a truthful
claim is the safer failure and a claim left standing by a dead session is broken after six hours
by §0's own threshold; the v73 commit carries `IN FLIGHT: none`. **The repair is a rule change and
therefore the owner's** — either §0 releases on the pass's *last* trailer commit and says how a
reader knows which that is, or a pass may land only once and this class of fix must be split
across two passes. Both are defensible and the corpus gives no measured cost to break the tie,
which is §5's own test for a decision a pass may not take.

**The manifest verdict for v72 is CHANGED**, over `SKILL.md`, `pipeline/defects.py` and
`pipeline/test_regression.py` — this pass's work and nothing else. **Register: 381 tracked · 250
FIXED · 131 OPEN · 18 BLOCKING.**

## v71 — 2026-09-01 · Two legs could claim the same version number

**Pass 11, maintenance. Scope fixed by the owner:** the concurrency lock and the LOOP-STATE
reconciliation. No lens, no new-defect audit, nothing ported from another branch.

**P11.77 (BLOCKING) — two legs can claim the same version number, and nothing in the gate can
see it.** Every pass derived its version from `origin/main` at pass start and nothing re-checked
it, so two legs starting before either merged both built the same `vNN` from different trees; the
second merge either conflicts or fast-forwards over the first. C7 compares the package name to the
header, so both legs pass — each is internally consistent. C8 proves package↔tree identity for
whatever package it is handed, so both pass. C11 diffs against the highest-versioned predecessor
*beside* the package, which for each leg is its own tree's predecessor and never the other leg's.
And `shipcheck.sh` compares the committed package to a rebuild from HEAD, which **agree** after a
bad fast-forward, because the surviving pair is consistent and the losing leg's rows are simply
gone with nothing on the tree to name the loss — P11.74's failure mode reached from the other side.

**It already happened.** On the v69 pass `claude/stoic-sagan-cwfaen` at `8a676f8f` committed a
`stock-analysis-v69.skill` hashing `966e3d3b465634f0` and carrying 291 register rows, while the
landing leg's v69 hashed `8fa3a010146b4377` and carried 294. Two packages, one version number,
harmless only because that leg's gate failed and its branch never reached the automerge decision.
Its 72 pass-8 rows are on `main` and **all 72 are still OPEN**, because the leg that fixed them
never merged. The workflow's `concurrency` group serialises the two *runs*; it does not stop the
two legs choosing the same number hours earlier, which is where the collision is made.

**The lock is three limbs, and none of them is prose a reader must remember.**

1. **`LOOP-STATE.md` carries one machine-readable claim, at column zero** —
   `IN FLIGHT: <branch> | version <vNN> | claimed <UTC ISO8601> | lens <Ln>`, or exactly
   `IN FLIGHT: none`. Column zero is load-bearing: every statement of the grammar in that file is
   indented, so documentation can never be read as a claim — the automerge trailer's whole-line
   lesson, one file over. It is released by setting it back to `none` in the same commit that
   carries the `Automerge: pass-closed` trailer, so a closed pass cannot land still holding it.
2. **The audit loop gains a §0 stop rule, ahead of the negative control.** It fetches
   `origin/main`, reads its `LOOP-STATE.md`, and STOPS on another branch's claim under six hours
   old — registering nothing, fixing nothing, building nothing, and reporting `pass not run — lock
   held by <branch> since <T>`. An older claim is broken and the break is named in the report.
3. **The version is re-derived from `origin/main` twice more,** because limb 1 cannot prevent the
   collision on its own: a leg cannot write its claim to `main` until it merges, so between two
   pass starts the block reads `none` for both. §6 recomputes the next version immediately before
   `release.sh`; §7 re-verifies immediately before the closing commit, where a number another leg
   has taken is a refusal to force and a rebuild at the next free one against the merged tree —
   never an overwrite.

**`scripts/passlock.sh` makes the decision, and §0 runs it rather than describing it** — P11.75's
finding applied to the rule written to answer it. A held lock exits zero deliberately, because a
pass that did not run is not a failed build; the verdict is on stdout and `--require-free` gives
the same answer as an exit code, for a caller that can only test one. **What is never permitted is
reading a lock it could not read as a lock that is free:** an absent, missing or malformed claim
REFUSES with exit 2 (doctrine 220).

**Proven end to end against a real remote ref, not by reading the script.** A separate branch
carried a planted claim: a fresh one printed `PASSLOCK: STOP — pass not run — lock held by …` at
exit 0 and exit 3 under `--require-free`; the same claim stamped seven hours back printed
`PASSLOCK: PROCEED — stale lock broken … 7.00h ago, past the 6h threshold`; and the real
`origin/main`, which predates the block, was REFUSED rather than read as unlocked. The plant was
reverted. Fails-before/passes-after, one stash per file: `test_regression` **219/220** with
`scripts/passlock.sh` absent as it was at v70, **233/239** with `.claude/skills/audit-loop/`
`SKILL.md` at its v70 original, **233/238** with `LOOP-STATE.md` at its v70 original, and
**239/239** with all three in place.

**P11.76's values half is reconciled; its reserved half is not, and the row stays OPEN.**
`PASSES COMPLETED` read 3 against a table of five rows and register PART headers for three more
passes; `LENSES USED` recorded L4 only inside a note saying it had not; two stale still-open
snapshots disagreed with each other and with the register, with an empty duplicate `## Pass log`
heading between them; two leftover automerge-verification comments remained; and **pass 8 had no
section at all.** There is one pass table now, eleven rows, one per pass, and the counter is that
count, asserted at run time rather than as a literal. Every id the removed snapshots named was
verified present in `pipeline/defects.py` first. **What is left to the owner:** whether pass 5's
twin-blind legs count as one pass or two. One gives eleven completed; two gives twelve, makes
every later pass number one low, and would put the loop at its own hard stop. Both readings are
stated and the field is marked pending.

**P11.78 (BLOCKING) — a clock bomb in the build, found by running it, and outside this pass's
stated scope.** `_month_file_covers`' second limb reads *fetched after the month closed, so it
cannot grow again* — evidence only when an earlier run set the mtime. `_download` writes a `.part`
and `os.replace()`s it in, stamping the file with *now*, so at `treasury_series`' post-re-fetch
`still` site — added by v66/P9.9 for exactly that payload — the limb fired for every as-of whose
month had closed, and a re-fetch that came back **still short** was served instead of raising.
**It had already gone off:** v70's tree passed `test_datalayer` **243/243** on 2026-08-31 and the
*same tree* failed **241/243** on 2026-09-01, both P9.9 rows, with no commit between them. `main`
stopped building on a calendar rollover, and `release.sh` aborts on a failing suite, so no version
could be built on any branch through the only sanctioned path. The runtime cost is the one P9.9
prices: `treasury_10y('2026-08-28')` back to `('2026-08-04', 4.21)`, a print 24 days before as-of,
up to 79bp of risk-free rate into Ke and every DCF — and the raise's own text names the case the
escape swallowed, *"the feed is being served from an intermediary cache"*.

**The fix is one parameter at one call site.** `_month_file_covers` gains `mtime_is_evidence=True`
and `treasury_series` passes `False` at the `still` site only. The first call keeps both limbs:
there the mtime is another run's and does prove the cached file cannot grow again, and narrowing it
everywhere would re-fetch a complete backtest month forever, which is what the limb exists for. No
served value changes; the only behavioural difference is that a short payload now raises where it
was returned, which is the direction 220 requires. Both new checks pin the fixture's mtimes
explicitly, so they say the same thing on any date — the defect being that the old ones did not.
Fails-before/passes-after: `test_datalayer` **244/248** with `scripts/macro.py` at its v70
original, **248/248** with the fix.

**Weights unchanged: 0.70E + 0.30Q.** Register: 377 tracked · 249 FIXED, each naming a test that
carries its probe · 128 OPEN, sixteen of them BLOCKING — the same open counts the pass began with,
both of its new rows closing in the same release.


## v70 — 2026-08-31 · A guard fitted to some of the entry points

**Pass 10, maintenance. Scope fixed by the owner:** make shipcheck structural rather than
remembered, and settle its coverage. No lens, no new-defect audit, nothing ported.

**P11.75 (BLOCKING) — shipcheck was enforced by procedure, not by a gate.** v69 added
`scripts/shipcheck.sh` and named it a fourth CLEAN condition in `.claude/skills/audit-loop/`
`SKILL.md` §7 and `LOOP-STATE.md` — two prose files a reader must follow, executed by nothing.
Neither `release.sh` nor `.github/workflows/automerge.yml` ran it, so a pass that skipped the
step re-created the P11.74 divergence and the merge was not blocked. Same class as P8.6, and
the principle it missed is `release.sh`'s own header: *the discipline is structural rather than
remembered*. Raised by the pass that built the check, against its own fix.

**The merge is the enforcement point.** The workflow now runs shipcheck against the branch's own
tree, in a worktree at the pushed SHA, **before the merge decision** — a branch whose committed
`.skill` is not what its tree builds does not reach `main`, and a branch carrying no shipcheck is
refused rather than checked with `main`'s copy (running a different tree's checker answers a
question about that checker). It judges the *branch* tree and not the merged one deliberately: a
`--no-ff` merge of two legs yields a tree that neither leg's package re-derives from, which is a
true statement about the merged tree and not a fault of either branch, so blocking there would
wedge every concurrent merge. **The merged tree is re-checked after the push**, where a stale
landing turns the run red by name instead of passing in silence. What *triggers* the workflow is
unchanged: pushes to `claude/**`, gated on the whole-line `Automerge: pass-closed` trailer.

**The `release.sh` limb is the weak one, and says so at the site.** The package was built from
this tree seconds earlier, so re-deriving it proves almost nothing about drift; what it catches
is the package not being where the script says it is — the P7.8 family, which is exactly what
P7.8 was. `$PKG` is passed explicitly rather than letting shipcheck glob for the newest package,
because with a non-repo outdir the newest `.skill` beside the tree is a different file.

**Coverage settled by arithmetic (P11.74's residue).** The v69 report printed 91 entries from
the rebuild and 82 from the comparison and reconciled neither. Benign — 82 regular files plus 9
directory entries is exactly 91 — but nine regular files dropped by a filter would print the
same two numbers. shipcheck now computes both counts, asserts `files + dirs == entries`,
cross-checks the archive's own `is_dir()` against the trailing-slash spelling, and aborts on
either disagreement.

**P11.76 (SERIOUS) stays OPEN, deliberately.** `LOOP-STATE.md`'s `PASSES COMPLETED` reads 3 and
its `LENSES USED` line omits L4, while its own table runs to pass 5 and `defects.py` carries part
headers for passes 6, 7 and 8 — three surfaces, three answers, and both fields are operands of
the loop's terminator. Not BLOCKING: no published number moves and no gate reads the file, which
is not even packaged. Not RECORDED: a wrong value ends or extends the audit. The values are **not
reconciled here** — settling the true pass number means deciding whether the twin-blind legs of
pass 5 count as one pass or two, which is the owner's call and not a repair.

Suites 1,367 across eleven files, up from 1,354. **375 tracked · 247 FIXED · 128 OPEN
(16 BLOCKING).**

## v69 — 2026-08-31 · The package that did not contain the pass

**Pass 9. Scope fixed by the owner to one class** — the artifact committed to the repo against
the tree that is supposed to produce it. No lens rotation, and nothing ported from another leg.

**The defect.** C8 proves the package under test is byte-identical to the tree it was built
from, and it proves that for *whatever package it is handed*. A package built from an older tree
passes C8 against that older tree; a rebuild of today's tree passes C8 against today's tree; and
the two are different packages. Nothing compared the artifact **committed to the repo** against
a rebuild from HEAD.

Measured on main at `8dfcc06`, before the fix: committed `stock-analysis-v68.skill`
`02421c03d7f7db05e` against a rebuild of `a1c7ae06bfa917af` — **27 of 90 entries differing in
content with an identical entry set.** No file added, none removed, so nothing inside the package
named the drift. The register is the measurable half: the shipped package carried **299 rows and
zero P11 rows** against the tree's **373**. The whole of pass 8 — 72 rows — plus P11.73 lived on
the tree and in no artifact anyone could install.

**The fix.** `scripts/shipcheck.sh` takes the newest committed `stock-analysis-v*.skill`,
rebuilds that version from the tree at HEAD, and compares the two entry by entry, exiting
non-zero and naming every differing file. Three things it deliberately does not do: it does not
re-type the build (`build_package` and `zip_epoch` are extracted from `release.sh` by its own
markers — the drift that produced P8.6, P8.55 and P9.13 — and a build path it cannot extract is
a refusal, never a fallback to a local copy); it does not use a relative outdir (P7.8); and it
never touches the package it is checking (P8.35, one script over). A missing or empty rebuild is
a loud failure, because `zip` can return 0 on a package containing nothing.

**The CLEAN definition grew a fourth condition.** It was three — zero new OPEN rows,
`release.sh` succeeded, manifest MATERIALLY IDENTICAL — and all three could hold on a pass whose
work never shipped. `scripts/shipcheck.sh` passing is now the fourth, in
`.claude/skills/audit-loop/SKILL.md` §7 and in `LOOP-STATE.md`, which are one statement.

**Not touched, deliberately:** P11.73's `public_px.py` as-of fix was **not** ported from
`claude/stoic-sagan-1fqv2u`; P11.73 stays OPEN. Nothing on the owner-reserved list was decided.

Suites 1,354 across eleven files, up from 1,344. **373 tracked · 246 FIXED · 127 OPEN
(16 BLOCKING).**

## v68 — 2026-08-31 · A function that takes the date and does not filter on it

**Pass 7, lens L3 — determinism and the as-of wall.** This skill supports as-of backtesting, so
any wall-clock read inside a primitive lets a backtest see its own future. The lens asks the
harder half of that: for every function that TAKES an as-of, does it actually filter on it, or
does it accept the argument and ignore it? **27 confirmed defects, every one reproduced by
execution before it was written down, 8 BLOCKING. 25 are closed with a test that fails against
the stashed original and passes against the fix; 2 are reserved to the owner and were not
decided. The fix pass then found 16 more.**

**The asymmetry between siblings is the tell, and it was everywhere.** P4.3 removed ten wall-clock
reads in v61 and enumerated the sites it knew. What it did not do was ask, at each site, whether
the FUNCTION NEXT TO IT had the same parameter:

* `treasury_10y` got a required as-of because "every backtest's discount rate is built from
  today's 10-year". The **second** discount-rate leg, `ff_industry_beta`, took none at all — its
  window ran to the last date in whatever Kenneth French zip was on the box. 0.344 of beta against
  the rulebook's own 0.03 materiality threshold, in the input that reprices every scenario. **No
  suite in the corpus had ever called it**; it appeared only as a literal string in a prose check.
* `form4s`, `mar_article19` and `mar_governance` all run their window through `_window()`.
  `sched13` — the sole pinned source for activism — filtered on `date >= since` and nothing else,
  no upper bound at all, so it was not even *capable* of being fenced at T0. At T0 2026-04-01 it
  returned an 11.4% activist stake that did not exist until eleven weeks later.
* Two of `primitives`' thirteen data functions took an as-of. The eleven that did not included the
  whole per-share chain — the path rule 40c divides a split-adjusted price by. FAST FY2022 EPS came
  back **0.945 where the filings of the day say 1.89**, exactly half; ORLY is the 15× version, a
  2021 trailing P/E of 357 against 23.8. That is the ORLY error this module's own header says it
  exists to eliminate, arrived at from the other side.
* One of the three readers rule 200's `c` axis is built from took an as-of. Its sibling read
  "today's level" positionally as `px[-1]`: percentile **0.0 where the truth is 99.6**, the bottom
  of the range read as the top.

**Second family: a date accepted and half-applied.** `truncate_series` TOOK the as-of and filtered
only the lower half of the split — the held-aside "trailing partial month" ran 822 bars past it, so
the Phase-0 envelope close was today's close while `envelope_test` stamped the as-of date beside
it. An in-envelope name was de-certified and dropped out of the acceptance ladder, with the
provenance field asserting a date the number did not come from. `current_fiscal_year` was given the
date in v61 and **the defect it was given the date for survived**: the anchor was bit-identical at
12.1431 across every as-of while the bias was not, so the two halves of 197c answered different
fiscal years.

**Third: order dependence, which is the same defect without a clock.** `adequacy()` resolved WHICH
rule-209 reference bound with `max()` over a dict literal, so a tie went to whichever key was typed
first — 0.5 of F1 and 22% of the bear rail. `fy_end_month` decided its mode by iterating a **set**,
so a tie broke on CPython's small-int hash layout; on the real ROL cache that disabled V3 for one
vintage in four and let a Q1 EPS of 0.24 stand as a complete fiscal year. `lattice` let the last
conditional written win. Which 8-K exhibit became the year-1 guidance anchor was decided by list
position, and the two index routes disagreed. **Where the corpus states no rule for breaking a tie,
every one of these now RAISES rather than inventing a precedence** — a silent choice is
inadmissible and an invented rule is section 5's business, not a pass's.

**The build.** The manifest is the fingerprint the loop's own stop condition is computed from, and
its `sort` carried no `LC_ALL=C`: one unchanged package read as **14 changed files** under a
different collation, a false "not clean" verdict on the condition the loop exists to reach. And the
build was not reproducible — `cp -rL` reset every mtime and `zip` stored it, so two builds of a
byte-identical tree gave two packages and the printed sha256 was a build-time stamp, not a content
identity. Mtimes are pinned to an epoch derived from the version, entry order is sorted, the extra
field is dropped and TZ is pinned. **Two builds of one tree are now one package, byte for byte.**

**What the fix pass found, which is the argument for the register.** Sixteen more, none dropped:
`lattice` accepts *mutual* conditioning that no joint distribution satisfies; `edgar.py` is the
module with the most raise sites and the only one with no coded raise class, so `Handler` cannot
route any of them; `sched13` truncates its reporting persons silently in the sole source for
activism. And the durable one — **the as-of clause written this pass scanned `.md` and stopped at
the file extension**, while four live call forms sat in `sources.REGISTRY`, which rule 220 makes
the one place a field's call is stated. Extending the clause to the registry found two more the
moment it ran. Four signatures moved in one pass and the check written to catch exactly that had a
hole the shape of the file the pins live in.

**The gate still cannot see this class.** C4 proves a module reference is written down, C11 proves
a token was not deleted, C5 proves a name still imports — and none of them asks whether the call as
written is a call the code accepts. Four mandate rows went stale inside one hour of this pass with
C5 passing throughout, at its floor of 39. The suite now asks, over 92 call forms with 37
date-bearing; the gate still does not, and that is registered rather than fixed because widening a
gate check's denominator is a change C0 must be told about in the same breath.

**Reserved to the owner under section 5, registered with the cost measured and NOT decided:**
P10.22 (the Damodaran archive route — a backtest either fetches today's ERP into a T0 discount
rate or sources an archive rule 220 declares inadmissible; **neither branch is compliant**),
P10.27 (whether 0.70E + 0.30Q consumes the printed one-decimal factors or the unrounded ones),
P10.31 (an as-of inside the payload's coverage but before the vendor snapshot still reads an
August-2026 consensus into a January analysis), and P10.40 (backtesting.md and the mandated call
name two different constructions for one object; the wall is fixed, the basis is not).

**Weights unchanged: 0.70E + 0.30Q.** **Suites: 1,044 checks across eleven files, all green with
the network blocked, up from 898 at v67.**

## v67 — 2026-08-31 · A check that could not run is not a check that passed

**Pass 6, lens L2 — failure modes and silent defaults.** Five auditors over disjoint file groups,
one question: where does a MISSING input produce a NUMBER, or a check produce a PASS, instead of a
RAISE? **62 confirmed defects, every one reproduced by execution before it was written down, 10
BLOCKING. 60 are closed with a test that fails against the stashed original and passes against the
fix; 2 are reserved to the owner and were not decided.**

The haul divides three ways, and the middle one is what this lens is for.

**1. Absent-key defaults.** `run()` read BOTH `probs` and `moves` with `.get`, so an inputs dict
stating no probabilities at all reached `probabilities([])` and got back a full 25/50/25 prior.
P4.7's `assert_distribution` guard was satisfied, because a fabricated prior IS a distribution.
Measured on the shipped fixture: F1 4.8 with the run's own ledger, 6.0 without it, and pw6 crossing
zero from -1.88% to +7.83%. Nothing in the output said the ledger had never been supplied.

**2. Checks whose denominator can go to zero unnoticed.** This is the family, and it reaches
everywhere:

* `store()` cached an Alpha Vantage rate-limit note as a company's verified earnings record, because
  V5 iterates `quarterlyEarnings` and an absent array yields an empty failure list — and an empty
  failure list IS the clean verdict. SKILL.md:622 says `store()` refuses any record that fails that
  identity; it was refusing nothing at all for ESTIMATES.
* V7 then certified "constructions agree to 0.00%" on exactly those payloads: an unusable surprise
  record became "no quarter has reported", so the hybrid equalled the est-only sum BY CONSTRUCTION.
  `earnings=None` correctly records "not run"; a GARBAGE payload got a positive certification.
* `per_share_identity` returned CLEAN after checking ZERO periods — an empty period intersection
  leaves the loop unentered — so on real ORLY facts with the EPS starts shifted one day, the 15:1
  convention break the check exists to catch was RELEASED.
* V1's annual cross-check simply did not run on an absent or `"None"`-printed annual row, while the
  sibling function raised on the identical input: P5.2's fix was applied to one and never carried to
  the one `year1_anchor` calls.
* `f1_engine.selftest()`'s C20 control set its predicate from a bare `except ValueError` over
  fourteen nested `run()` calls, so it printed PASS on any inputs that raised for any other reason.
* `constants.conformance_report()` had no floor on the selftest denominator, so `0 == 0` printed
  PASS while naming all six controls; and a bad `SEC_CACHE` took a SKIP route that never sets
  `ok = False`, silently removing the two rows that verify the v32 silent-`[]` guarantee.
* An empty fixture replay reported CLEAN, because `not regressions and not value_moves` over a
  zero-length loop is True. P5.7 blocked `fixtures=None`; it did not block `({}, {})`.
* A raise naming no `klass` defaulted to STRUCTURAL — the value that PERMITS promotion — against
  this module's own doctrine that STRUCTURAL vs JUDGMENT is decided at the raise site.

**3. Three tests that defended the defect they watched.** This is the pass's real finding, and it is
a failure mode nothing in the register's first eight parts describes.

* `test_datalayer.py:496` asserted `all(company_leg or market_leg)` on `episodes()` called with no
  benchmark. It passed only BECAUSE an unmeasurable benchmark scored `market_leg=False` — "could not
  measure" recorded as "did not fire" — which is the defect.
* The P4.2 split-guard fixture declared a 2:1 split against a -15% price gap, a move a 2:1 cannot
  produce. It passed only because the declared factor was never checked against the observed
  magnitude, which is the defect.
* `test_receptivity.py` bound the percentile reading, then rebound that name to a revisions row, and
  passed it as the percentile leg. The assertion that rule 200 awards full weight passed because the
  combiner tested truthiness and never shape, which is the defect.

A test written from the code's behaviour rather than from the rule cannot fail on that behaviour.

**The gate.** Deleting the whole `REGISTRY['beta_industry']` pin from the shipped package passed C11
clean — the Kenneth-French and Capital-IQ loss class C10 and C11 exist for. The deletion-marker
excuse asked whether a marker sat within 200-300 characters of A MENTION of a token, not whether it
NAMED it, and the registry limb searched the bare key. P8.82 fixed that shape on the function limb
alone and asserted the others were safe. Residual on the real shipped corpus, before to after:
numbered rules 19/56 to 7/56, C-clauses 5/22 to 0/22, registry keys 13/88 to 0/88, functions 18/213
to 12/213. `compare()` also went from about four minutes to 1.3 seconds.

C1 and C3 excused a whole LINE, and a line in this corpus is a paragraph — 2,900 characters at
SKILL.md:588. 89 lines, 73,419 characters, **12.9% of the rulebook by character**, inside which
neither check could fire; and this project's authoring style puts a correction note inside every
corrected paragraph, so the un-gated passages were exactly the ones most likely to be edited next.
Re-inserting the banned P8.66 phrasing there left C1 PASSING. Now a 200-character range, and 5.7% —
200 measured against the five supersession excuses the corpus actually relies on, all of which
survive it.

C2 could not see EITHER TTM stamp leave its enumeration: four members where P6.5's canonical list is
five, and a bare substring test, so `TTM` was satisfied by `TTM·BRIDGED`. P6.5 is marked FIXED with a
SKILL.md probe, so C14 attested the prose half and the code half never shipped — P8.75's standard,
a FIXED row with a live counter-example.

**The specification, and doctrine 220.** `CONTRADICTIONS` had **no entry for rule 220 at all**, four
releases after the doctrine shipped, so nothing in the gate could see the prose contradict it — C9
audits the registry and reads no prose; C13 checks a pinned field's phase and provider and never asks
whether prose names another. `references/data-sources.md` named a SECOND PROVIDER for six pinned
fields, in the file a run reads first and in full at Phase 0, and forbade itself 87 lines later.
`research.md` licensed web-searched betas at :43 and named them as its first prohibited example at
:59. And `memo.md` was worse than either, because it is an INSTRUMENT: the pre-delivery checklist
CERTIFIED a degraded source and the mandatory scorecard footer mandated printing the second provider
used, with "Capital IQ substituted" as its worked example. A memo that NAMES its failover passed the
checklist; one that STOPPED never reached the checklist at all, so the instrument could only ever
certify the wrong branch. Rule 197 carried two live opposite dispositions seven lines apart, the
losing one giving an anchor about twice the guide, and the clause that superseded it in v40 was
never marked — the only passage of its kind in this corpus corrected without a strike. Four C1
entries now stand behind these.

**Two unmeasurable-equals-healthy defaults get a third state:** the leading-indicator cap on E could
not fire on an issuer disclosing no forward demand metric, so the unmeasurable leg scored MAXIMALLY
FAVOURABLE — the mirror of P4.5 — and survivability's ladder distinguished "inapplicable by
construction" from "failing" but not from "unmeasurable", silently lifting the cap on Q.

**Reserved to the owner and NOT decided** (section 5): the 218z maintenance-capex pin, where D&A as
an unconditional proxy and a conditional four-step ladder are both live and the two bases differ by
71% on one name; rule 40c's absent-episode default together with valuation.md's unanchored terminal
margin, both deliberate and priced; and what rule 200's two-of-three vote does with fewer than three
resolved reads, which also blocks one data-sources row. Each is registered with its cost measured,
so the owner decides against numbers rather than against an argument.

**Also registered, not carried in prose:** fifteen further rows opened during the fix itself,
including a threshold this pass's own fix introduced (`REPORTED_BY_DAYS = 100`, derived from the
SEC's filing deadlines, recorded so it cannot become a pinned construction nobody chose), the fourth
turn of the P7.7/P8.55/P8.84 register-count-versus-rule-number family, and three caller-side halves
in `harvest/` that no fixer owned.

Suites: **898 checks across eleven files**, up from 691, all green with the network blocked.
**256 tracked · 218 FIXED each naming a test that carries its probe · 38 OPEN (4 BLOCKING).**
Weights unchanged: 0.70E + 0.30Q.


## v66 — 2026-08-31 · The gate runs on a machine that is not this one

**P8.83, found by putting the gate in CI.** C5 runs each of its 39 mandated imports in a
subprocess with an explicit minimal `sys.path`, so the PACKAGE is provably what answered —
v43's C5 imported the developer's working copy and passed. The filter that kept the
interpreter's own modules on that path was `p.startswith('/usr') or 'site-packages' in p`: **a
machine-specific absolute path standing in for "the standard library".**

Any interpreter not rooted at `/usr` loses the whole pure-Python stdlib while the C builtins
stay, so the failure reads as a missing `datetime` rather than as a broken path. Measured on a
GitHub runner with `actions/setup-python`, where the stdlib is under `/opt/hostedtoolcache`:

```
C5  FAIL  39 mandated calls; problems: ["primitives: ModuleNotFoundError: No module named 'datetime'",
                                        "consensus:  ModuleNotFoundError: No module named 'calendar'",
                                        "regression: ModuleNotFoundError: No module named 'ast'"]
```

Every other check in the gate passed. **A correct package was rejected by the gate's own
portability** — and pyenv, conda, Homebrew, a venv in `$HOME` and Windows all break it the same
way. Same species as P7.9's `/home/claude/v37/scripts` and P4.14, except this one is inside the
GATE, which is the instrument five of the six failed acceptance pairs failed on.

The interpreter is asked where its own modules live now, through `sysconfig.get_paths()`, plus
anything on `sys.path` rooted under those (lib-dynload and the stdlib zip are on `sys.path` but
are not named by `get_paths()`). The package's own `pipeline/` and `scripts/` still come first,
and that half — that a mandated import resolves inside the extracted package and never the
working tree — is asserted separately.

## v65 — 2026-08-31 · The gate runs offline: P8.1 closed by recording the evidence

`pipeline/test_identity.py` opened with seven live `data.sec.gov` fetches. `xbrl.companyfacts`
has no cache and no fixture had ever existed in git, and `scripts/release.sh` runs that suite —
so the gate's verdict depended on a third party's uptime and **no offline operator could build
or verify the package at all**, against lens L8's contract that the chain runs "with no network
and no terminal".

**The three-point measurement**, with every outbound socket, DNS lookup and `urlopen` blocked
and no fixtures present:

| | checks emitted | failed | live-filer checks run | exit |
|---|---:|---:|---:|---:|
| v63 | 0 — died at the first `urlopen` | — | 0 | 1 |
| v64 | 23 | 1 | 0 | 1 (build blocked) |
| v65 | 56 | 0 | 26 | 0 |

v64's two legs argued about what to do when the payloads are MISSING — one failed loudly, one
skipped. **Neither made them present.** `harvest/companyfacts/` now carries all seven, trimmed
to the five concepts `primitives` actually reaches (derived from its own constants, never
re-typed) with superseded restatements dropped — the readers keep the latest `filed` per
(start, end) and `split_events` the earliest per (end, factor), so only the winning point can
affect an answer. **22,134,730 bytes of raw documents to 329,398 — 1.49%** — every value
verbatim, and full-vs-trimmed equivalence proven over `per_share_or_raise`,
`per_share_identity` at both windows, `split_events` and `per_share` for all seven filers.

Each fixture records its source URL and fetch date. The network path lives in
`harvest/refresh_companyfacts.py` and nowhere else, behind an explicit
`STOCK_ANALYSIS_REFRESH_FIXTURES` opt-in — the P4.22 lesson, that a fetch layer quietly serving
whatever it last got is the defect. A missing or incomplete fixture **fails**; it never skips.
A new coverage check derives the concept set from `primitives` and fails if a fixture predates a
tag added there, which is P8.6's hand-written list and P8.55's hand-maintained unit words one
layer down.

**Correction.** v64's own account said "0 checks ran before; 16 run and pass now". The 16 does
not reproduce: v64 offline emits 23 checks of which 22 pass. Superseded on row P8.1.

**691 checks across eleven suites, all green with the network blocked.**

## v64 — 2026-08-31 · The arithmetic pass, run twice: 79 defects under one lens, 59 closed

Pass 5 of the audit loop. Lens **L1 — arithmetic and units**: every formula recomputed by hand
against its own docstring and against the rule that mandates it. Five readers over disjoint file
groups, in parallel, none of them re-reading with the lens that found the last release's defects.
Negative control run first, before anything was audited: the gate still bit.

### The pass was run TWICE, twin-blind, and this release is the union

Two legs read the same corpus under the same lens without seeing each other's work — one on
`main`, one on the branch that became PR #2 — and the merge (2026-08-31) is what shipped.
The calibration is the most useful thing the loop has produced:

* **78 distinct defects.** 35 from the first leg, 55 from the second, and **P8.81 found by
  BUILDING THE MERGE** — P8.35's hidden staging dir and P8.57's beside-the-package discovery
  met, and both of C14's prior-row limbs reported SKIP on every real build. The gate printed
  `PASS [2 limb(s) SKIPPED, NOT VERIFIED]` on the release that shipped the limb; 0 prior rows
  and 0 prior OPEN rows compared, against 98 and 8 once the predecessor is handed over.
* **15 found by BOTH, independently** — P8.1, P8.3, P8.6, P8.10, P8.11, P8.14, P8.16, P8.18,
  P8.20, P8.24, P8.25, P8.30, P8.32, P8.33, P8.34. Where the two measured the same defect
  differently, **both measurements are kept on the one row.** Nothing was deleted as a duplicate.
* **47 found by ONE leg only** — 20 by the first, 27 by the second. 61% of the haul was
  reachable by one careful reader and not the other. That is the argument for the twin-blind
  shape, and it is the number the next pass has to beat.
* **59 of the 79 closed**, each naming a test that fails before and passes after.

**The renumbering.** Both legs numbered a fresh `P8` namespace from 1, so fifteen ids named one
defect on one side and a different defect on the other. The trunk's P8.1–P8.35 keep their ids
(CHANGELOG, the v63 header and the shipped tests already name them); the fifteen duplicates
merged onto them; the twenty-three colliding second-leg rows moved to **P8.56–P8.78**; the
seventeen whose ids were free kept them. The mapping is written into `pipeline/defects.py`'s
PART 8 header, because a renumbering nobody can reconstruct is how a register starts lying.

**Where the two legs' FIXES disagreed, the merge chose in code and registered the losing side.**
Four places, and only four. `drawdowns.episodes` — identical fixes for depth and recovery, a
different qualification gate; the merged gate is research.md:17's two triggers where sigma is
measurable and the floor limb alone where it is not, which is the union of both arguments and
prints `n/a (σ unmeasurable)` rather than `company` for a bar nobody measured. The consensus tick
(**P8.18**) — one leg took the field's FINEST print, the other the MODE, each with a real
counter-example against the other; the mode with the cross-field `min` on top answers both, and
both legs' test blocks pass against it. `receptivity._drift` (**P8.24**) — a named `None` with a
stated basis against a coded raise; the named `None` shipped because a raise takes BREADTH down
with it and breadth is the reading rule 200 asks for, and the other argument is registered as
**P8.79**. `ddm(g_term)` (**P8.6**) — the shared growth guard shipped because it is the one bound
by a test, and whether a Gordon DDM should additionally refuse a negative terminal growth is
registered as **P8.80**.

**P8.1 is the one thing neither leg fixed.** The first leg made the live-filer block a function,
called last, fixture-first, so the 16 offline checks a denied CONNECT used to destroy now run —
and with no fixture and no network the suite still FAILS and the build still stops. The second
made it SKIP instead, with a third `N skipped` column, every skip printed and named and none
counted as a pass, so an off-network operator can build. **The merge kept the first**: a release
that cannot execute its integration evidence has not verified it, which is C0's argument one
level up — and the second leg's summary line would in any case have broken `release.sh`'s own
receipt, since P8.2 anchored `suite_count` to a whole-line `N passed, M failed`. The second
leg's design, measurement and test block are recorded on row P8.1, which stays **OPEN**. What
closes it is neither design: one networked run recording the seven `companyfacts` payloads into
`harvest/companyfacts/`, which `test_identity` already prefers over the network.

### Deleted in v64

`valuation_model.total()` — the nested scorer inside the old `exit_targets` — **is DELETED**.
P8.28 replaced that scan with a re-run of `f1_engine.run()` at each candidate price, so the
solve path now has ONE F1 implementation rather than a second one that had to be kept in step
with it. That is the other half of P3.2's lesson and `total()` was the object it was about.

**And C11 did not catch it going.** The function-deletion limb matched its excuse on the SHORT
NAME as a bare substring, so `total` was excused by a sentence in `data-sources.md` about Alpha
Vantage call budgets — *"escalating to at most 5 total …~~ **SUPERSEDED v61 / P6.6**"* — a
coincidence, 96 segments of the corpus away from anything to do with this function. The
deletion was legitimate; the excuse was not, and `run`, `check`, `plan` and `report` were all
names the limb could not have defended either. **P8.82**: a marker must now NAME the function —
the qualified `valuation_model.total`, a call `total(`, or a code span — and this paragraph is
the marker that lets this release through.

Everything below this heading is the first leg's account of the pass, unchanged. The second
leg's findings are in `pipeline/defects.py` under the ids the mapping above assigns them.

**The instrument was the worst of it, again.** Five of the six failed acceptance pairs failed on the
instrument rather than the analysis, and this pass says why that keeps happening.

**P8.57 — BLOCKING.** C14's promise, written in `defects.py`'s own docstring and in `CLAUDE.md`, is
that *a defect marked OPEN must still be listed; deleting an inconvenient row fails the build.*
It was enforced by a **floor on a total count** — 85 against a register of 98. Thirteen rows of
slack when only eight OPEN rows existed, so the guard could never bind. Deleting all eight, both
BLOCKING ones included, left 90 rows and the gate returned **PASS**. C14 now compares the previous
release's register **id set**, whatever the status: a row may become FIXED or SUPERSEDED, it may not
disappear (P8.48 extended that to every row, not only the OPEN ones).

**P8.59 — BLOCKING.** C11's token-loss limb ran over `_all_text()`, which has no CHANGELOG exclusion,
while the shrink limb beside it ran over `_docs()`, which does. Two halves of one check on two
different corpora — so a rule deleted from the LIVE rulebook was invisible whenever that release's
own changelog line still named it, which is what every real deletion does. The v60 move to
`_all_text` (to make C11 see `sources.py`, P1.2) silently pulled the 310kB changelog back in.

**P8.25 / P8.49 — the price-blind wall had two resolutions.** C12's header limb accepted a
one-decimal currency amount; C12b's 555,505-character **runtime** limb hard-required cents, so
`USD 1,306.3` failed the small check and passed the one that matters. `sources.QUOTE_STRICT` had the
identical hole, so `assert_clean` passed `$180.5` through the wall at run time. One shared amount
pattern now, byte-identical across both halves, and the equality is asserted. Measured rather than
argued: zero additional matches over the real package's runtime corpus.

**P8.47 — the canary had one eye.** `negative_control.sh` tested C10 while the gate has fifteen
checks. It now plants two independent losses — Kenneth French *and* a deleted OPEN row, with the id
read out of the predecessor's own register so it cannot go stale — and requires both limbs to fire
by name.

### The engine and the model

**P8.78 (BLOCKING).** `solve_reverse_rate` bisected a **single DCF cell** where rule 209 says in
terms *"The rule: solve on the blend."* — 245.7bp on the rate on a measured fixture. Worse, no
function in the package computed the mandated construction, so a leg had to hand-derive it, which
217(ii)/(iii) forbid. It now bisects the blend, returns `r_star`, `r_star_single_dcf` and `delta_r`,
and **raises** when the blend is absent: the fallback was the defect.

**P8.3 (BLOCKING).** `exit_targets` solved against an F1 with no rule-206 cap, so on a capped run it
published a buy price at which the run's own chain scores 1.20 below the target. It bites exactly on
the HOLD/SELL memos. The structural check — `f1_at_price == f1_block['f1']` over an 800-point sweep,
both cap states — closes P3.2 at the same time.

**P8.6 (BLOCKING).** The decimal-rate guard was fitted to three entry points **by a hand-written
list** and missed four, `epv_floor` among them — the constructor rule 211 names as owning the bridge,
returning a floor 100x too small on a percent. The replacement test enumerates 28 (function,
parameter) pairs by signature: a rate-taking callable with no coverage entry now fails the check.

**P8.37, P8.38, P8.39, P8.40, P8.41, P8.42, P8.43** — an EPV capitalising an enterprise stream at the
cost of equity, 39.6% from its own sibling constructor; rule 209's both-rails branch applying the cap
and never the rebuild while stamping `rebuilt: True` over it, 0.2 of F1 downward on the 60%-weight
leg; a `Scenario` without `term_opm` returning a terminal value of exactly zero, silently, +234.8%;
a 366-day straddle refused where the answer is degenerate and defined; a beta band rounded inside a
named estimate it was required to span; a lattice that could not state `p(m | not c)` and fixed it by
fiat; and a missing 75th-percentile turning a legitimate bull choice into a false raise.
**P7.6 closed on the same line as P8.40** — that raise now carries a `.code`.

### The data layer

**P8.11 (BLOCKING).** `episodes()` closed an episode when the price matched the **rolling** two-year
high rather than the episode's **own** peak, so a drawdown that merely stopped falling for two years
was stamped COMPLETED with a recovery time — handing rule 210's analogue precisely the open,
circular object the rule exists to exclude. The analogue moves 36.75 to 57.33 on the fixture.

**P8.72.** The treasury monthly file grows through the month and the cache was reused regardless, so
`treasury_10y` returned a print 24 days before its own as-of date — up to 78bp of risk-free rate
into Ke and every DCF. It raises now rather than serving a stale rate.

Plus P8.10 (a depth not measured from its own printed peak), P8.73 (an unmeasurable σ scored as the
most lenient bar — the P4.17 class one line above the P4.17 fix), P8.74, P8.75 (`peer_betas` still
shipping as the third industry-beta source four prose sites had struck), P8.16, P8.76, P8.77.

### The specification

**P8.66 (BLOCKING).** Rule 209's Backstop still named the **deepest** reference below price, which
209a(ii) supersedes eighteen lines down with the **shallowest** — and the engine has always
implemented the shallowest. Read literally the rule is worth 25.0% of the bear intrinsic rail and
0.32 of the Investment Opportunity Score. **The v34 change never wrote the C1 regression entry the
extension protocol mandates**, which is why it survived four releases; this release writes eight.

Plus P8.30 (a bear-exit term with no lower clamp, permitting a multiple above its own stated
ceiling), P8.68 (a delivered percentage whose denominator is ≤ 0 across a whole branch and zero at
its boundary), P8.69 (the price-history table still on the basis rule 203 measured and rejected),
and P8.33–P8.71, four stated numbers that do not reproduce.

### P8.18, and a correction of our own

**P8.65 was registered on the claim that JBHT flips between the two rounding models.** It does not.
That flip was **P8.18's own bug** — `min(ticks)` reading JBHT's `'1.9'` print as one decimal. At the
corrected granularity JBHT is assertable under either model, so the owner's call stands on the rule
conflict alone and no name in the shipped cache is currently known to turn on it. The row now says
so, in place. A register that carries a dead number is the thing this project audits itself to stop.

### Left OPEN, and named

P8.67 (218(ii)'s giveback corridor can put the base terminal margin **below** the bear — the owner's
call, and P8.68 was fixed narrowly so as not to pre-empt it), P8.65, P8.44 and P8.45 (reproduced as
behaviour, not confirmed as rule breaches, with what would settle each written into the row), P8.20
and P8.14 (unresolvable without SEC access this environment does not have), and P7.10's architecture
question, untouched.

**Weights unchanged: 0.70E + 0.30Q. `HEADLINE_TOL` still 0.5, `RAW_LEG_TOL` still 0.05** — P8.58 moved
the *comparison*, which adjudicated an unrounded binary float against the value it printed, not the
threshold.

### P8.55 — and C11 cried wolf on this very build

The v64 release aborted at C11 with `LOST: numbered rule '98' vanished with no deletion marker`.
**There is no rule 98.** It was the v63 header's own register count — `**98 tracked · 90 FIXED
... · 8 OPEN**`. P7.7 had taught this extractor that a bolded number followed by a unit is a
quantity, but the discriminator was **negative** — a hand-maintained list of unit words — and a
list goes stale the first time a release narrates a quantity in a word nobody enumerated. It did,
one release later. Adding `tracked` to the list would only have deferred it a third time.

The discriminator is positive now: a token survives only if the corpus cites it somewhere the way
the corpus cites rules — `rule 202d`, `per 217b`, `§5.1`, or a rule-definition heading. A first
draft required a bare `**NNN**` heading and **dropped 222, 200c, 203a, 206b, 217c and 218z** —
real rules, which C11 would then have let vanish in silence. That is a worse defect than the one
being fixed, and both heading forms are in the pattern because of it.

The limit is stated rather than hidden: `**25** (max)` in a table cell and `HTTP **429**` are
still kept, because they wear the same bare form a rule heading wears. Over-watching costs one
false alarm; under-watching costs a silent loss, which is the whole reason the module exists.

P7.7's own fixture was widened from a sentence to a two-line corpus, declared at the site: the
discriminator is corpus-scoped now, so its fixture has to be a corpus.

**153 tracked · 134 FIXED, each naming a test that carries its probe · 19 OPEN (2 BLOCKING).**


## v63 — 2026-08-31 · Three defects found while measuring an architecture question

The owner asked whether starting a new skill from scratch would beat continuing to edit this one,
and gave three reasons: the package is too large, it stores JSON per company, and size is what
causes the mistakes. Measuring those claims found three defects no reading pass had reached.

**P7.9 — BLOCKING, fixed.** `pipeline/primitives.py:40`, a RUNTIME module, fell back to
`sys.path.insert(0, "/home/claude/v37/scripts")` when it could not find `scripts/` — an absolute
path inside a cloud session reclaimed months ago. On any machine but that one it resolves to
nothing and `import xbrl, edgar` fails with a bare `ImportError` naming a directory the operator
has never seen. `pipeline/test_identity.py:24` carried the same line. Both now resolve relative to
the package, and the fallback RAISES with the path it looked in and how to override it. This is
the P4.14 class — `macro.py`'s `/home/claude/_edgar` — one layer deeper, in the module every
valuation is built on.

The new sweep that enforces it first flagged the defect register's own DESCRIPTION of the string,
which is exactly the mistake C13 made against its own comment in v60: **a checker that cannot tell
an instruction from a description of one is not a checker.** It scans live modules only.

**P7.11 — fixed.** All four `harvest/` tools hard-coded that same session's paths for `scripts/`,
`pipeline/` and the fixture output directory. They could not run anywhere but the machine that
wrote them.

**P7.10 — OPEN, and it is the owner's point.** `consensus.py:63,185` writes its vendor cache to
`pipeline/state/consensus_cache/` — inside the package — two files per company, and ten files for
five tickers ship inside the skill, byte-verified by C8. A skill that accumulates vendor payloads
for every company it has ever analysed grows without bound, and carries one account's cached data
to whoever installs it. **State does not belong inside the artifact.** Left OPEN deliberately: the
fix is a design decision (cache directory outside the package, the shipped payloads renamed as
test fixtures, C6/C8 stopped from counting a cache as corpus), not a repair to make unilaterally.

### On the size claim, measured

The runtime read surface is **548 KB across 12 files** — `SKILL.md` plus `references/`. Everything
else in the 1.9 MB package is code, tests, fixtures or history and is never read during a run. Of
`SKILL.md`'s 218 KB, about **27 KB is rule headings and tables** and about **165 KB is rationale**.

`harvest/out/*.json` are a fixture corpus from 33 names, read only by `harvest/taxonomy.py`, never
at run time. They are not per-company configuration. **No code path in `pipeline/` or `scripts/`
branches on a ticker** — the 251 ticker mentions in the rulebook are worked examples, and 53 of
them sit on a line that also carries a rule.

**98 tracked · 90 FIXED · 8 OPEN.**


## v62 — 2026-08-31 · The audit loop is packaged, and the build script itself had a defect

v61 closed 68 of the 74 carried defects. v62 adds the machinery that lets the loop run unattended
against a GitHub repository, one pass per run, with its state committed to the repo.

**The first thing that machinery found was in `scripts/release.sh` — P7.8.** `OUT` was used
verbatim, but the zip step runs inside `cd "$STAGE"`, so a **relative** outdir — `release.sh v62 .`,
the natural form once the working tree IS the repository — wrote the package to
`$STAGE/./stock-analysis-v62.skill`, which the `EXIT` trap then deleted. **`zip` returned 0**, so
`|| fail "zip failed"` never fired; the build printed `built` with an empty size and only the gate
noticed, by crashing on a missing file. Three changes: `OUT` resolves through `cd … && pwd` so it
is always absolute, `[ -s "$PKG" ]` asserts the package exists before anything claims it was built,
and `fail()` moves above its first use (the new outdir guard calls it during argument parsing,
where it did not yet exist).

That defect had been latent since v44 and no pass found it, because every previous build used the
default outdir. **It appeared the moment the layout changed.** That is the argument for lens 8:
some defects are only reachable by running the thing in the shape it will actually be run in.

### `scripts/negative_control.sh` — does the gate still bite?

Re-commits the exact loss the owner caught by hand in v53 — Kenneth French deleted from the
provider registry, which passed the **entire v59 gate clean** — and requires the gate to FAIL. If
it ever passes, the audit stops and fixing the gate becomes the whole pass. A gate is only worth
what it catches, and nothing else in the build checked that it catches anything. Verified in both
directions: it fails on the tampered package and passes on an otherwise-identical clean copy, so it
measures the deletion rather than the procedure.

### `scripts/manifest.sh` — the stop condition, made arithmetic

sha256 per file, excluding `SKILL.md`'s version-header line and `CHANGELOG.md`, which change on
every release by construction. Two packages with the same manifest are MATERIALLY IDENTICAL. That
turns the owner's standard — *"we have to keep running until we say, okay, we fixed nothing in this
version, it's the same as the previous version"* — from a judgment into a diff.

### The register

**95 tracked · 88 FIXED, each naming a test that carries its probe · 7 OPEN.** The seven open rows
are unchanged from v61: P6.14 is the owner's call, P7.1–P7.6 were found during the v61 pass.


## v61 — 2026-08-31 · The register becomes code, and 68 of the 74 carried defects close

v60 fixed the INSTRUMENT — the gate, the three of v59's four fixes that did not work, the
acceptance test that could still manufacture agreement. **v61 fixes what the instrument was
built to find.** Five agents worked disjoint file sets in isolated copies and were merged back.

### `pipeline/defects.py` — the defect register, enforced by C14

74 findings were carried out of the v59 audit in a markdown report. That is the exact shape of
every loss this project has already suffered — Capital IQ, Kenneth French, and the two module
references that fell out of the rulebook when the v59 header was relocated. **A finding that
lives only in prose is a finding waiting to be dropped.**

So the register is code, it ships inside the package, C11 protects it from silent deletion, and
**C14** enforces two things prose cannot:

* a row marked **FIXED must NAME A TEST**, that test must exist in the package, and it must
  contain the probe string. *A fix without a test is a claim, not a repair* — and this project
  has already shipped "v58 fixed everything" when v58 had only added C12.
* a row marked **OPEN may not be deleted**. Deleting an inconvenient finding fails the build.

**94 defects tracked · 87 FIXED, each naming a test that carries its probe · 7 OPEN.**
68 closed in this release.

### The engine — 25 closed

The dividend silently dropped from the 60%-weight hold leg (`i.get("divs_window", 0.0)`, F1
6.4 → 6.1). `split_guard` flagging at 25% while rule 216 severs at 10%, so **every spin-off and
distribution in the 10–25% band returned a clean series** — the band most of them sit in.
**Ten wall-clock reads** putting the future into every backtest, `treasury_10y` having no as-of
parameter at all (measured: 79bp of risk-free rate on one backtest date). The mandatory rule-213
"weights at the 60/40 cap" sensitivity being a **byte-identical copy of the 50/50 row** whenever
the run carried no weight steps, which is the normal case. `_interp` mapping NaN to 0.0, scoring
an unmeasurable leg as maximally unfavourable against 209a(iii)'s explicit prohibition (F1 4.6
vs 7.5). `adequacy`'s `n_m` branch scoring the bear the test had just rejected, under a
`rails.note` reading "bear stands; no rebuild required". A bear exit multiple of 15.60 against a
stated ceiling of 12.00 — above the bull's. `beta_band` bracketing a valuation +44.9% off the
run's own base. Percent and decimal rates crossing a units boundary unguarded (`dcf(r=9.7)`
returning $0.019/share against $2.43 at `r=0.097`). A Cholesky accepting `|ρ| > 1`.
`horizon_price()` deleted after determining the buyback term is already inside `ntm_horizon`.

### The pipeline — 14 closed

Duplicate period ends surviving into the 8-quarter tail, so a **TTM summed three quarters** at
full value and the contiguity gate passed on a 0-day gap. The annual cross-check borrowing the
**oldest** row — FY2026 reconciled against **2017**, gap 2.08%, V1 PASS. `ebit_series` detecting
a NET interest tag, stamping the sign into the label and then adding it as gross (2× net
interest, and EBIT feeds the year-1 anchor); resolved by **certifying the sign on the issuer's
own overlap and refusing where it cannot be certified**, because swapping one unverified
convention for another is not a fix. `next_fy_end` projecting from the latest filing rather than
the as-of date. A bias asserted from **one** quarter. The promotion gate's limb (d) accepting a
`fixtures` argument it never read, and a resolver's failure message logged as its resolution.
Rule 200's `c` axis and the envelope test both refusing a wall clock.

### The specification — 28 of 29 closed

The non-guider year-1 anchor (TTM vs 197c). The guidance window (rule 197's capped window vs
"the last 8 guides" in ten places). `data-sources.md` still mandating the realized-forward
denominator rule 40c deleted, and still routing beta, shares and the fiscal calendar through
`COMPANY_OVERVIEW` **pre-lock** — the call rule 202 names the worst price-blind-wall hazard in
the system. Factor Q at 30% and 20% in one file, with the carry-forward block still printing two
dissolved factors. The pre-209b asymmetry table. The survivability tiers **sharing their
endpoints between bands** (0.75 of score at ND/EBITDA = 3.0×). The dead
`sources.PRICE_BEARING_PAGES` reference that deferred the guidance page past the anchor it feeds.

### Still open — 7, all named

* **P6.14** (serious) — one checklist row requires a post-lock 52-week-low diagnostic in the memo and the row two down forbids ALL price-path statistics; one of them fails it
* **P7.1** (serious) — rule 204 asks a run to state 'which THREE factors did not run and why'; there are TWO scored factors and rule 200 drops only Q on route (c). One facto
* **P7.2** (serious) — 'the bear-case VALIDITY RECONCILIATION's operating-scenario test applies cell by cell' — the last live reference to the object rule 209 (SKILL.md:1003
* **P7.3** (blocking) — TWO different EXHAUSTIVE lists for one gate: valuation.md §5.1 lists five own-beta dropout limbs including 'a plainly broken regression'; 202d says st
* **P7.4** (serious) — the Alpha Vantage budget table's 'Hard ceiling, any single run | 5' against rule 220's measured 'a route-(c) F1 run costs 3 Alpha Vantage calls, down 
* **P7.5** (serious) — sources.failed() calls pin(), never pin_for_route(), so on route (a) it names the route-(c) provider and endpoint to the operator (failed('guidance_hi
* **P7.6** (serious) — ntm_weights raises a plain ValueError with no .code, so interventions.Handler cannot classify it; next_fy_end's new calendar.next_fy_gap guard catches

**P6.14 is the owner's call** and is not mine to decide; both contradicting rows now carry a
dated UNRESOLVED note naming the other, so a leg cannot follow one without seeing the other.
**P7.1–P7.6 were found DURING this pass** by the agents doing the work, and **P7.7 was found by
the gate blocking this very release**: C11 reported rules '38' and '52' as lost when what had
gone was the v60 header's "**38 of 67 files**" and "**52.8pp**". A gate that cries wolf on every
release whose narration bolds a figure is a gate people learn to bypass, so the rule extractor
now drops a token whose every occurrence sits in a quantity context — verified to lose no real
rule across v60 → v61.

### Suites

`52 · 41 · 23 · 43 · 175 · 9 · 25 · 16 · 14 · 40 · 20` — **452 checks across eleven files**, up
from 327 across eight. Every new check was written against a defect this pass reproduced, and
each was verified to FAIL against the stashed original and PASS against the fix.

**This version is not materially identical to v60, so no acceptance pair is run.**


## v60 — 2026-08-31 · The gate was not honest, and three of v59's own four fixes did not work

**A check-the-system pass over the shipped v59 package — the owner's step 1, run before any
further acceptance pair — returned 89 confirmed defects across 67 files and 11,809 lines.**

**The reproduction that set the priority.** I deleted Kenneth French from `pipeline/sources.py`:
the `PROVIDERS` entry, the `beta_industry_ff` pin and the Tuck domain. That is the exact loss the
owner caught by hand in v53 — the loss **C10 was written to catch** and **C11 was written to make
automatic**. I rebuilt the package and ran the whole gate. `CONSISTENCY GATE: PASS`. C13 PASS.
C11 PASS. C9: *"26 fields pinned across 8 providers; problems: none."* `audit_composites()`
inside that same package returned the correct two errors. **Nothing ever called it.**

### The gate

- **C10 never ran.** The C9 subprocess returned `{problems, n, providers, budget}` and the reader
  did `comp = a.get("comp") or []`. There is no `comp` key and never was, so C10 printed PASS on
  every release from v53 to v59 **without executing**. Same vacuous-pass shape as v43's C6.
  Fixed: the payload carries `comp` and `ncomp`, and the read is `a["comp"]` — a `KeyError`,
  never a silent `[]`.
- **C11 tokenised `.md` files only.** `PATTERNS` ran against `_docs()`; `_all_text()` — the one
  function that reads `.py` — was used solely to search for deletion-marker excuses. A provider
  or a pin is a **dict key**, which is neither a `def` nor a markdown token, so nothing saw it
  leave. Fixed: `PATTERNS` run over `_all_text()`, plus `_registry_keys()`, an `ast` extractor
  over `PROVIDERS`, `REGISTRY`, `COMPOSITES`, the route overrides and the slug tables — **87
  keys**. Token counts rose 47→190 (rules), 37→43 (callables), 7→13 (data sources). The
  Kenneth-French drop now fails the build by name. The rule regex also gained `re.I`, without
  which `**rule 209b**` was invisible, and the excuse search gained word boundaries, without
  which deleting `C2` was excused by a line containing `C20`.
- **C12 fenced one line of a surface read in full.** See rule 223. Now scans the whole runtime
  corpus, publishes `contaminated_names()`, and **fails the build on an undeclared name**.
- **C8 compared 38 of 67 files** while printing "byte-for-byte", omitting `scripts/release.sh`
  itself, `CHANGELOG.md`, every harvest module and all 11 regression fixtures — the corpus C6
  counts but never verified. Now walks every regular file; floor raised 15 → 60.
- **C7 failed open.** `ok = (hv and pv and hv == pv) or pv is None` passed
  `stock-analysis-v60-final.skill`, `sa_v60.skill` and any `.zip`. Now fails closed.
- **C0 had no floor for C7, C10 or C13** — which is precisely why C10's empty denominator was
  invisible for seven releases. Floors added; C5's raised to 39 for `truncate_series`.
- **C13 ran against the working tree.** Rule 219's exact prohibition, and the combination v43
  shipped. `release.sh` now extracts the built package and runs C13 against that.
- **`crossrules.open_decisions()` always returned `[]`** — it built `out = []`, called
  `check(verbose=False)`, discarded the result and returned `out`, while its docstring said
  "reported on every release; never silently carried." `check()` now returns
  `(problems, decisions)`.

### v59's own four fixes

1. **The discount-rate stack was half-fixed.** The five *fields* moved to pre-lock; the two
   *series `beta_own` is computed from* did not, so `plan(pre_lock)` still raised on the inputs
   to the field it had just unblocked — the same defect one layer down, and the one that cost
   leg B an hour on WM. But a 10-year daily close series **is** the price: its last bar is
   today's quote, so it could not simply be re-phased. **`sources.truncate_series()`** applies
   v59's own page-masking doctrine to a series: the pre-lock read stops at the **prior
   month-end** and the trailing partial month is held aside until the lock line. Rule 202a's
   beta is a five-year *monthly* regression and 202c's >3× check is month-scale, so nothing is
   lost and the wall holds by construction. **C13 now checks DEPENDENCIES, not a list** — which
   is what makes the next one of these catchable too.
2. **The mandate row was never updated.** `SKILL.md:653` still said
   `receptivity.plan(ticker, phase)`, so a route-(a) leg following the mandate literally got the
   route-(c) plan. And `short_interest` was emitted **pre-lock** by `receptivity.plan()` while
   pinned **post-lock** by rule 220 — two mandated calls assigning one field opposite phases,
   which C13 passed because it compared providers and never phases. Short interest is a
   positioning quantity, not a price-derived one — v59's own distinction — so it is now pinned
   pre-lock and its page masked. C13 compares phases on both routes and both phases.
3. **`assert_clean` regressed the bug it was rewritten to fix.** `\s*` became **`\s?`**, so a
   quote with two spaces after the `$`, or the non-breaking space FactSet actually emits, sailed
   through. `QUOTE_RE` was left defined but unreferenced and **`test_sources.py` went on
   asserting the whitespace property against the dead detector** — which is why 140/140 passed
   over a live hole. Worse, the strip/detect pair failed open *together*: `strip_quote_banner`
   removed the label `Mkt Cap (M)`, the only token `DERIVED_PRICE` could have matched, and left
   the figure standing, because its value-line continuation required the value to begin with a
   **non-letter** and FactSet prefixes the currency code. The lookahead form of the fix was then
   itself defeated by `re.I` on the same compile, caught by the fixture on the first run.
   Fixed: `\s*`; a positive, case-independent value continuation; the target price, dividend
   yield, 52-week extremes, enterprise value and bare currency-coded amounts added to both the
   stripper and the detector; `QUOTE_RE` deleted; the test repointed at the live function.
4. **The single-read protocols hold.** No change.

Also: **`page_masked()` was the allowlist v49 destroyed by counter-example, rebuilt one function
later.** `page_masked('transcripts-events')` returned `False` on a pre-lock workstation page and
`page_masked('ownership')` returned `False` although `SLUG_TRAPS` maps it. It now resolves the
alias and **defaults to masked**, with the exemption written down as `UNMASKED_HOSTS`.

### The acceptance instrument

`acceptance._pinned` required **both** E legs floored (`and`). The hold leg carries **60% of E**.
Two legs whose `pw6` differ by **52.8pp** — against `RAW_LEG_TOL = 0.05` — both floor on hold,
both report `informative`, and `compare()` returns **PASS · headline basis · |ΔF1| = 0.00**.
That is the fifth manufactured convergence, inside the instrument built to catch the first four.
F7-floor's own wording is *"where **any** E leg sits below its table's lowest band edge."*
`and` → `or`, and the mixed case — which the suite had never constructed — is now tested.

`valuation_model.exit_targets()` solved against `f1_at_price()`, a **second F1 implementation
with no dividend term**, so every delivered buy/T1/T2 price answered a different equation than
the score it is named for. With `divs = 2.50`: E 7.3786 against 7.5929, and a buy price at which
the run's own chain scores 6.14, not 6.00. `divs` is threaded through both.

### 218z row 18 — ANSWERED

The owner repinned `term_roic` on 2026-08-31: **to the discount rate `r`**, i.e. ROIC = WACC in
perpetuity, no excess returns forever. The pin's intent (do not charge capex twice, it is already
in the owner-earnings cell) was right and the value `zero` was wrong for this engine, because the
terminal does not use that cell — it capitalises pre-capex NOPAT and charges reinvestment only
through `g ÷ term_roic`, so at zero the terminal assumed **growth is free forever**. Leg B
measured it at **+14.4% of base on WM**. `r` was chosen over the company's own terminal ROIC
because it introduces **no free parameter**: a per-name terminal ROIC is one more place two legs
can diverge. `dcf()` now raises when `term_roic ≤ g`. C13 no longer reports an open decision; it
enforces the pin.

### Suites

`37/37 · 26/26 · 12/12 · 43/43 · 161/161 · 7/7 · 25/25 · 16/16` — 327 checks, up from 295, with
every new check written against a defect this pass reproduced.

### Carried, not yet worked (recorded in AUDIT-v59-2026-08-31.md so nothing is lost)

**24 confirmed defects in `scripts/`** (all eight files byte-identical to v58): the silent
`divs_window` default; `split_guard()` flagging at 0.25 while rule 216 severs at
`SEVERANCE_GAP = 0.10`, so every distribution in the 10–25% band returns a clean series; ten
wall-clock reads that leak the future into an as-of backtest, including a `treasury_10y()` with
no as-of parameter at all; the rule-213 cap sensitivity silently being the 50/50 row; `_interp()`
mapping NaN to 0.0 against 209a(iii)'s explicit prohibition; `adequacy()`'s `n_m` branch scoring
the bear it just rejected; and nine more.
**22 in `pipeline/`** beyond those fixed here: duplicate period ends surviving into the
8-quarter tail so a TTM sums three quarters; `consensus`'s annual cross-check falling back to the
**oldest** row (FY2026 reconciled against 2017); `ebit_series` labelling a net interest tag and
then adding it as gross; `next_fy_end` projecting from the latest filing rather than the as-of
date; `interventions`' promotion gate accepting a `fixtures` argument it never reads.
**29 specification contradictions**, of which the ones that would split a pair fastest are the
non-guider year-1 anchor (TTM vs 197c consensus), the guidance window (rule 197's capped window
vs "the last 8 guides" in six places, measured at −8.481% / −5.740% / +9.712%), `data-sources.md`
still mandating the realized-forward denominator rule 40c deleted and still routing beta and
shares through `COMPANY_OVERVIEW` **pre-lock**, Factor Q at 30% and 20% in the same file, and the
survivability tiers sharing their endpoints between bands (0.75 of score at ND/EBITDA = 3.0×).

**This version is not materially identical to v59, so no acceptance pair is run.** Next pass
takes the engine arithmetic first — a wrong number is worse than an ambiguous sentence, because
it is silent.


## v59 — 2026-08-31 · The four defects the WM pair cost two hours to find (moved here from the Phase-0 header, v60)

**DECLARED SHRINK OF THE LIVE RULEBOOK, v60: 563,596 -> 526,569 chars (6.6%).** Every one of
those characters is this paragraph. The v59 version header was **43,008 characters of release
narration sitting on line 8 of `SKILL.md`, which is a PHASE-0 MANDATED READ IN FULL** — so every
run of every name paid for it, and leg A's own post-mortem put the spec read at 9 minutes of a
49-minute leg. Rule 223 (v60) says run narration that needs figures belongs in `CHANGELOG.md`,
which is not a Phase-0 read. This is that move. **Nothing is deleted; it is relocated**, and C11
reported the move as a loss until it was written down here — which is the gate working.

It is also how `sources.read_labelled` was found to be a **mandated call the specification never
named**: the only place it appeared in prose was inside this header. It now has a row in 217b's
mandate table, beside `sources.read_short_interest_page`.

The v59 header, verbatim:

> **Version v59 — 2026-08-31 · THE FOUR DEFECTS THE WM PAIR COST TWO HOURS TO FIND ARE FIXED, AND C13 MAKES THAT CLASS CATCHABLE WITHOUT A RUN.** *The owner's point stands: these were catchable by reading the spec against itself, and a run should not have been needed.* **THE ROOT CAUSE OF TWO OF THE FOUR WAS ONE CONFLATION OF MINE — I tagged a FIELD post-lock because the PAGE it is read from carries a price.** Those are different things. A field is post-lock when the **quantity** is price-derived (`current_close`, `multiple_percentile`); a field is pre-lock when it is not, even if its page prints a quote — beta is not a price. That page needs **masking**, not deferral. The damage: **the entire discount-rate stack was phase-blocked**, so `plan(pre_lock)` raised on `beta_own`, `beta_industry`, `beta_industry_ff`, `erp` and `risk_free` **while the rulebook builds the discount rate at Phase 1 to discount the DCF that produces the lock.** `page_masked()` now carries what `phase` was wrongly carrying. **FIXED: (1)** the discount-rate stack plans pre-lock; **(2)** `receptivity.plan()` is **route-conditioned** — 217b mandates it and rule 220 pins route (a) to FactSet, and until now the mandated call returned a plan that **violated the pin**; **(3)** `assert_clean` is no longer a `$`-detector — it catches the **five-year monthly P/E series, the 52-week range, the dividend yield, market cap and EV multiples** that leg A found sailing past it on PRE-LOCK pages, and **stops false-positiving on `$26.275 billion`** in prose; **(4)** both dual-phase pages carry a **declared single-read protocol**, worth ~4 calls and ~3 minutes a run. **C13 EXECUTES THE SPECIFICATION AGAINST ITSELF** — mandated plans against pins, rulebook phases against registry phases, dual-phase pages, page-masking, and pinned constructions against the engine's actual arithmetic. **Replayed against v57 it finds EIGHT contradictions in milliseconds, including both defects the legs spent an hour each working around.** **One OPEN DECISION is reported and deliberately not auto-corrected: 218z row 18 pins `term_roic` to ZERO in a post-capex cell, but `dcf()`'s terminal capitalises PRE-CAPEX NOPAT and charges reinvestment only through `g / term_roic` — so at zero the terminal assumes growth is free. The pin's INTENT is right and its VALUE is wrong for this engine; leg B measured it at +14.4% of base.** Changing a pinned construction is TIER-1 and the v40 pinning pass exists to stop those moving quietly, **so C13 reports it and blocks nothing** — a gate that fails the build for a decision already handed to the owner teaches people to bypass the gate. `test_crossrules` **14/14**. **Version v58 — 2026-08-30 · THE WM ROUTE-(a) PAIR FAILED, AND THE BREACH WAS IN THE RULEBOOK, NOT IN EITHER LEG.** **I wrote WM's live close into the v57 VERSION HEADER while documenting the WM verification, and then ran a PRICE-BLIND pair on WM.** The version header is line 8 of this file and is a **PHASE-0 MANDATED READ**, so **BOTH LEGS SAW THE PRICE BEFORE LOCKING.** **Leg B caught it. The gate did not.** That is a rulebook-level breach of the price-blind wall and it is strictly worse than a leg leaking, because it contaminates **every run of that name** and no leg-side discipline can prevent it. **The pair FAILS on pre-registered criterion 6, and the fault is mine, not the analysts'.** *The raw legs had otherwise agreed: `pw6` −15.38% against −19.95%, `pwiv` −38.28% against −40.40%, worst delta **4.6pp against a 5pp bar** — a PASS on criterion 1 that criterion 6 voids.* **NEW GATE CHECK C12: the version header may contain NO SECURITY PRICE.** A price is a currency amount **with cents**; a round magnitude ($10bn, $50/month) is a threshold and is permitted. **Run narration that needs figures belongs in CHANGELOG.md, which is NOT a Phase-0 read.** C12 was verified against the v57 package before the scrub and caught **all seven** leaked prices. **Version v57 — 2026-08-30 · END-TO-END VERIFIED ON A SECOND NAME, AND IT FOUND TWO BUGS THE FIRST NAME COULD NOT.** **Every certified slug re-run against WM, not the GWW the route was certified on.** All seven returned structured text; the **slug-trap guard FIRED on live output** (asked for `/ownership/`, FactSet served Snapshot, `assert_right_report` raised and named `ownership-summary`); and the **price-blind wall ran end to end on the live WM cash-flow page** — raw text raises, `strip_quote_banner` removes one block, `assert_clean` then passes, the quote is gone and the fundamentals survive. **THE TWO BUGS, BOTH INVISIBLE ON GWW:** WM renders **`SHORT INTEREST` in UPPERCASE where GWW rendered `Short Interest`** — a case-sensitive reader silently reports *"unavailable"* on every uppercase page; and WM puts the **value on the NEXT line** (`SHORT INTEREST\n3.1 DAYS / 1.5% FLOAT`) where GWW had it on the same line (`Short Interest   3.0 Days/2.13% of Float`) — a rest-of-line reader captures the label and drops the number. *That is the third time this session a FactSet label/value split has bitten; `strip_quote_banner` had the same bug.* **`sources.read_labelled()` and `read_short_interest_page()` handle both, are pinned by BOTH LIVE STRINGS as fixtures, and RAISE on a label with no parsable number — because a parser failure and a name genuinely without short interest must not look alike.** **WM also exercises branches GWW did not:** it **guides FCF and EBITDA but NOT EPS**, so only a SALES accuracy line exists and every `Guid` column on surprise-history is blank — which is what rule 197d's `COMPONENT-BRIDGED` branch is for; and its **raw beta is NEGATIVE** (−0.79 at 90d, −0.37 at 52w) with R² of 0.01–0.20, which is a live test of 202d's rule that a low R² is not a dropout trigger. `test_sources` **140/140**. **Version v56 — 2026-08-30 · RULE 222, THE FLOOR PATHOLOGY FIXED.** **`_interp` returns the table's lowest value for every x at or below its lowest edge, so a price-warranted return of −10.1% and one of −90% both score exactly 0.** Any name priced far enough above its own modelled bull pins both legs and a twin pair returns **0.0 = 0.0 whatever the analysts believed** — the fourth manufactured convergence in five pairs. **I nearly re-fitted the tables and that would have been wrong: a name 40% above its own bull IS a zero, and re-fitting a correct scale to rescue a test is the tail wagging the dog.** **The test was reading the wrong number, and the right one was already there** — rule F7-floor has always mandated printing the raw PW figures, and `f1_block` already returns `pw6`, `pwiv_ret` and `floor_pinned`. The comparison never looked at them. **`acceptance.compare()` uses the headline when it is informative and the RAW LEGS when it is pinned**, labelling the verdict `PASS (raw)` / `FAIL (raw)` so it can never read as headline agreement, and **RAISING on a leg with no raw figures rather than guessing.** *Two legs both at 0.0 whose raw legs differ by 36pp — ΔF1 = 0.00, invisible to the old criterion — now FAIL. v33's 6.0=6.0 cap pathology falls to the same rule.* **NO PUBLISHED NUMBER CHANGES.** `test_acceptance` **21/21**, bound to the live engine. **Version v55 — 2026-08-30 · THE NAME UNIVERSE IS NOT A CONSTRAINT.** **There is no limited pool of test names and no such thing as a "spent" name.** The universe is every US-listed company at or above the $10bn certified floor. Earlier run-log entries speak of names being "spent" and of a short remaining ladder; **that framing is WRONG and is retired.** A name already used carries no penalty and may be re-run. **Name availability is NEVER the bottleneck, must never be cited as a reason to defer a test, and must not appear in any status line.** Also clarified: **`F7` is a FINDINGS-REGISTER id, not a factor.** The factors are E and Q (0.70E + 0.30Q); `F1` and `F2` are the scored factors. **F7-floor is finding #7 — "the FLOOR manufactures agreement exactly as the cap does" (v35)** — and calling it "the F7 floor" alongside factor names was confusing shorthand on my part. **Version v54 — 2026-08-30 · THE FULL-HISTORY AUDIT, AND C11.** **The owner asked what ELSE had been lost across fifty releases. I diffed v29 through v53 mechanically rather than re-reading and hoping. THE RULEBOOK NEVER LOST ANYTHING:** numbered rules lost **NONE** (v53 carries 45) · C-clauses **NONE** (21) · backticked callables **NONE** · external data sources **NONE** · python functions **TWO**, both the `drawdowns` move-base-rate machinery, **removed DELIBERATELY in v30 with the reasoning still carried at the deletion site in v53** — which is the discipline working exactly as intended. **The factor structure has been frozen since v33: 0.70E + 0.30Q, with R/M/S mention counts unchanged since v34.** The live rulebook grew monotonically, 344k → 550k characters; it has never shrunk. **Kenneth French, Capital IQ, Damodaran and `ff_industry_beta` are all still in the live text — 3, 28, 36 and 5 occurrences.** **SO THE FAULT WAS NARROWER THAN IT LOOKED, AND WORTH NAMING PRECISELY: `pipeline/sources.py`, which I created in v45, is a NEW DERIVED ARTIFACT THAT FAILED TO MIRROR A RULEBOOK THAT WAS ITSELF INTACT.** Not fifty versions of erosion — one module built without reconciling against the source of truth, which is what C10 now catches. **But the audit should not have needed asking for. C11 (`pipeline/regression.py`) makes it automatic:** every release is diffed against its predecessor, and **any disappearance fails the build unless the new package carries an explicit deletion marker naming it** — the same discipline C1 applies to changed rules, and the `drawdowns` case is its model. **The fixture VERIFIES C11 FIRES** on a silently removed function, rule and data source, and verifies the same removal passes when explained. *Two defects found in my own new code by that fixture: `open(path,"w")` truncating before the nested `read()`, and — materially — **the rule pattern could not see a rule written `**202d**` with the number inside the bold markers, so such a rule could have been deleted without C11 ever noticing.*** `test_regression` **7/7**. **Version v53 — 2026-08-30 · KENNETH FRENCH RESTORED.** **The owner asked what happened to Damodaran and "a French source". He was right again: `macro.ff_industry_beta()` — the Kenneth French 49-industry portfolios from Tuck/Dartmouth, value- and equal-weighted, daily from 1926 — is a NAMED ROW in `valuation.md` §5's industry-leg table, has a pinned relevering treatment (v37/C9) and a pinned VW/EW basis boundary (218z row 12). **v45 pinned `beta_industry` to Damodaran alone and never recorded French at all.** **THE INDUSTRY LEG IS A COMPOSITE OF TWO PUBLIC SOURCES**, combined by a rule that is itself pinned: **French publishes a LEVERED portfolio beta and no industry D/E, so "relever each per 202b" is UNSATISFIABLE for it — take the FF figure AS PUBLISHED and relever only Damodaran, then state that the composite mixes one relevered and one as-published figure.** *(The POOL legs split exactly here: 0.8127 against 0.8336.)* **THAT IS THE SECOND BETA RULE THIS REGISTRY SILENTLY NARROWED IN THREE RELEASES** — `beta_own` dropped Capital IQ in v50, `beta_industry` dropped French in v45 — **and both had ONE cause: the registry was built from the SOURCING LAYER's point of view and validated only against ITSELF.** `audit()` checks that every pin is well-formed; **it never checked that the pins add up to what the RULEBOOK says the field is made of.** A field whose rule names two sources and whose registry names one is not a malformed pin — it is a well-formed pin **of the wrong thing**, and no self-consistency check can see it. **New gate check C10 reconciles the registry against `sources.COMPOSITES`, the rulebook's own composition of each field, and it is verified to FIRE when a leg is removed.** `test_sources` **131/131**. **Version v52 — 2026-08-30 · CORRECTION: CAPITAL IQ IS NOT REDUNDANT.** **The owner challenged my claim that FactSet makes Capital IQ unnecessary. He was right and I was wrong.** `valuation.md` §5.4 is explicit: *"Where a second terminal is connected, take the own-regression and industry legs from BOTH providers, average, and name both. One provider → use it alone and SAY SO."* And the sensitivity band *"widens to cover the provider spread"* where two providers differ by more than ±0.15. **So Capital IQ is a STRUCTURAL INPUT to the beta, not a duplicate feed: it supplies the second leg of the average, and the DISAGREEMENT BETWEEN THE TWO IS WHAT SIZES THE BAND.** With FactSet alone the ±0.15 band is an **assumption** rather than a measured spread — and that band is what the memo prints as the plausible range around the discount rate, which feeds every valuation in the run. **v50 pinned `beta_own` to `factset_pw` and recorded none of this, which quietly took §5.4's degraded branch without the "say so" it requires.** `sources.beta_providers()` now returns the state explicitly — `SINGLE PROVIDER · degraded=True · band ASSUMED` against `CROSS-PROVIDER AVERAGE · degraded=False · band MEASURED` — so a run prints which one it is. A **C1 regression entry** now blocks "Capital IQ is redundant" from ever returning as live instruction. **Single-provider remains PERMITTED — §5.4 sanctions it — but it is a declared degradation, not a clean win.** **Version v51 — 2026-08-30 · ROUTE (a) REACHES ZERO THIRD-PARTY PROVIDERS, AND A SILENT SLUG TRAP IS CLOSED.** **Short interest — the last metered field — is on `ownership-summary`: `Short Interest  3.0 Days/2.13% of Float`. AND IT CROSS-CHECKS: FactSet's 3.0 days against Polygon's 3.03 days-to-cover for settlement 2026-08-14, measured independently.** Route (a) is now **FactSet 12 fields · EDGAR 9 · Damodaran 2 · stockanalysis 2 · Treasury 1 — and nothing metered, nothing quota-limited, nothing paid.** **THE TRAP, and it is the dangerous kind: a WRONG SLUG DOES NOT 404.** `ownership` and `short-interest` both **redirect silently to `snapshot` and render it fully** — a valid page, for the wrong report, at the URL you asked for. *I hit it twice before reading the nav tree.* A run trusting the URL would have scraped the snapshot and labelled it ownership. **`sources.assert_right_report(page_title, slug)` RAISES on it, because the page TITLE is the only honest signal**, and `resolve_slug()` maps the plausible-but-wrong names onto the real ones. **The nav tree is not guessable and is now recorded:** Prices → Price Summary · Price History · Global Quotes · **Corporate Actions** · Seasonality Analysis · Return Analysis; Ownership → **Company Summary (`ownership-summary`)** · Ownership Activity · Holder Type Analysis · Debt Summary; Activism → Management & Board · **Corporate Governance Profile** · **Corporate Activism** · Meeting Detail. **Seven slugs certified.** `test_sources` **112/112**. **Version v50 — 2026-08-30 · ROUTE (a) IS OFF EVERY METERED AND QUOTA-LIMITED PROVIDER.** **`estimate-history` was the decisive slug: it carries `Num Up` / `Num Down` monthly for FIVE YEARS — the estimate-revision breadth we take from Alpha Vantage as a single trailing-30-day count — plus `Std Dev` (rule 206's dispersion metric) and `P/E (x)` monthly, which is the REAL five-year multiple percentile where route (c) must substitute a PRICE percentile and label the substitution.** With it, **ALPHA VANTAGE AND BIGDATA ARE BOTH GONE FROM ROUTE (a).** Nine fields move to FactSet, and three move to **EDGAR** — `activism` (`edgar.sched13`, already written), `governance_comp` (DEF 14A — *Bigdata's own DEF 14A hits linked back to sec.gov anyway, so this removes a middleman, not a source*) and `splits`. **Route (a) now reads: FactSet 11 fields · EDGAR 9 · Damodaran 2 · stockanalysis 2 · Treasury 1 · and ONE metered field, `short_interest` on Polygon's free tier — which has no daily cap. Zero paid, zero daily quota.** **BUT ROUTE (c) IS UNCHANGED, AND MUST BE.** Route (c) is **UNATTENDED BY DEFINITION** — no terminal, no machine awake — so **FactSet cannot serve it at any price.** The twin route-(c) acceptance pair, the `stock-screen` overnight batch, and every scheduled run depend on the public stack. **Dropping the free vendors would not simplify the system; it would delete route (c).** *Measured: ~17–26 seconds per slug, two tool calls each, against roughly 30 minutes a name on the screenshot-driven route — and the throughput ceiling moves from Alpha Vantage's 25/day to wall-clock.* `test_sources` **100/100**. **Version v49 — 2026-08-30 · FIVE SLUGS CERTIFIED, AND v48's WALL RULE WAS WRONG IN THE DANGEROUS DIRECTION.** **v48 shipped `PRICE_BEARING_PAGES` as an ALLOWLIST of slugs that carry a quote. The certification run destroyed it by counter-example: `cash-flow` — a pure fundamentals page with no conceivable price content — renders `W.W. Grainger, Inc. (GWW) <quote>` in its header. So does `segments`. So does every page tested.** The quote banner is **GLOBAL TO THE WORKSTATION SHELL**, not a per-page property, so **the allowlist would have returned False for `cash-flow`, `segments` and `capital-structure`, and a run would have opened them before the lock believing the wall held. A wall check that fails OPEN is worse than no check: it converts a leak into a certified non-leak.** The rule inverts — **every workstation page carries the quote** — and the fix is not to avoid the pages (route (a) could then read no fundamentals pre-lock at all) but to **STRIP THE BANNER IN CODE**: `sources.strip_quote_banner()` removes it and its post-lock siblings, and `sources.assert_clean()` **RAISES** if a quote survives into pre-lock text — the same shape as `envelope.assert_no_level`. **FIVE SLUGS CERTIFIED ON GWW, one call each, structured text:** `guidance-history` (dated guide table, 10 metrics per date, plus FactSet's own 3-year accuracy line) · `surprise-history` (**21 fiscal years** of Actual vs Mean with Surp %, estimate counts and guide range) · `segments` (10 years by business, with the FY21 restatement break visible) · `price-summary` (**beta RAW / ADJUSTED / UNLEVERED across 90d / 52w / 3y / 5y with R² and σ — the entire discount-rate input in one call — plus the dividend ex-date enumeration**) · `cash-flow` (as-reported, 25 periods). *GWW's 52-week R² is **0.08**, below the threshold rule 202d deleted — live vindication of that deletion, since dropping the beta on that basis would have been wrong.* **THREE DEFECTS IN MY OWN WALL CODE, ALL CAUGHT BY ITS FIXTURES:** the detector used `\$[\d,]` and **returned False on `price-summary`, the most price-saturated page in the terminal**, because the page renders the quote **with a space**; the stripper matched the label line only, so `PE\n33.16` lost the word and **kept the number**, leaving an unlabelled figure that reads as fundamentals; and **`\b` after an alternative ending in `)` never matches** — `)` and `\n` are both non-word — so **`Shares Out (M)` and `Mkt Cap (M)` sailed through untouched** while only `PE` was ever stripped. `test_sources` **91/91**. **Version v48 — 2026-08-30 · THE PLAYWRIGHT FACTSET ROUTE IS CERTIFIED, AND A PRIOR CONCLUSION OF MINE IS FALSIFIED.** **`data-sources.md` said Playwright "cannot drive FactSet or Capital IQ". That was right about the mechanism and WRONG about the consequence.** Playwright does not inherit Chrome's session and never will — but **its profile PERSISTS, so the owner signs in ONCE and the session carries across runs.** The 2026-08-29 test stopped at the sign-in page and inferred a dead end from it, which is the difference between *"no cookies today"* and *"cannot be used"*. The passage is struck, superseded in place, and carries a C1 regression entry so it cannot return as live instruction. **THE ROUTE, certified on GWW:** navigate to `my.apps.factset.com/workstation/navigator/company-security/<slug>/<TICKER>-US`, then read the report with `browser_evaluate` walking `iframe.contentDocument.body.innerText`. **The workstation's iframes are SAME-ORIGIN, so a report comes back as structured text in ONE call — no screenshots, no coordinate tables, no canvas exports.** *That is why the Claude-in-Chrome route cost ~30 minutes a name: it was reading pixels where the DOM was readable all along.* **Guidance History is the proof and it is STRICTLY BETTER than the transcript-derived build route (c) must use** — a dated table of ten metrics per guide date with Guid(Low), Guid(High), Mean, **Mean Surp %**, Actual, **Actual Surp %** and **Price Impact %**, actuals filled in for closed periods, plus **FactSet's own precomputed `EPS Guidance (3Yr Avg.) Beat By +0.4%` and `SALES Guidance (3Yr Avg.) Missed By −0.0%`** — rule 207b's measured guidance error, already computed. **`surprise_history_vendor`, the last field with NO route anywhere, now has one on attended runs.** **ROUTE-CONDITIONED PINS (`sources.pin_for_route`) — and they are NOT the failover rule 220 forbids.** A failover picks a provider because the first FAILED, at runtime, invisibly; a route override is declared before the run, is identical for every run on that route, and is written in code. *The test that separates them: could two runs of the same name on the same route disagree about the provider? Under a failover yes; under a route override never.* **⚠ THE GUIDANCE-HISTORY PAGE PRINTS THE LIVE QUOTE IN ITS HEADER** (on the certification run) — it is on `sources.PRICE_BEARING_PAGES` and must not be opened before the lock line. **Found only because the certification run read the whole frame; a run scraping just the table would have carried the leak silently.** **Two defects in my own new code, both caught by its fixtures:** `audit()` iterated `REGISTRY` only, so `factset_pw` sat in the override table **unregistered while the audit reported PASS** — the same vacuity family as v43's C5; and `price_bearing()` read the LAST path segment, which is the ticker, so **the wall would have been open on every full URL a run actually navigates.** `test_sources` **70/70**. **Version v47 — 2026-08-30 · FOUR CANDIDATES ASSESSED AND REJECTED, RECORDED IN CODE.** **Stock Lake, Clear Street, StockTwits and Wisesheets close none of the seven gaps**, and `sources.REJECTED` now records why in code so a later session cannot re-litigate them. **The bar is CLOSES A NAMED GAP, not "interesting".** Two of the four are worse than useless: **Stock Lake's paid tier is `get_stock_research` — "AI analysis with stance views" — and a pre-formed stance is the exact thing the price-blind wall exists to keep out**; **StockTwits' retail sentiment is PRICE-CORRELATED, so it is a post-lock contaminant**, and rule 200's `c` axis takes estimate revisions, short interest and the multiple percentile, all three closed in v44. **Clear Street needs a prime-brokerage account and its statements we already take as-filed from EDGAR. Wisesheets is a spreadsheet ADD-IN with no API or MCP server** — good value for the owner's own manual work at $60/yr, simply not reachable from here. **And the new Twelve Data MCP connector was tested and is REDUNDANT:** reached by two routes now, it is the **same account** — 800/day, and `/eps_revisions` and `/institutional_holders` both still 403 on `ultra`. Recorded so it is not re-tested. **Version v46 — 2026-08-30 · RULE 221, AND SIX OF THE SEVEN GAPS CLOSE.** **Bigdata.com gives route (c) a route to `guidance_history`, `transcript`, `segment_history`, `public_ownership`, `governance_comp` and `activism` — every field that was terminal-only except `surprise_history_vendor`.** *Yesterday's assessment said no vendor sells a structured guidance-vs-actual record under $50, and that is still true — Bigdata does not sell it structured either. It returns the CALL, verbatim and dated, and the record is built from that: GWW's FY2025 a guide issued, revised, and landed against actual — −1.9% against the original midpoint, +0.3% against the revised.* **The catch is that it closes them through a RELEVANCE-RANKED SEARCH, and a search ranking is not reproducible** — two legs searching the same thing can get different chunks, which would make an acceptance pair measure search variance instead of the skill. **Rule 221 splits the seam along this project's own doctrine: the SEARCH SELECTS, the DOCUMENT VERIFIES.** Its DEF 14A hits link to `sec.gov/Archives` and every chunk carries a stable `document_id` that re-fetches verbatim, so a run searches once, records every id in its own `inputs.json`, and cites `document_id` + chunk for every number — **and may never re-run a search to justify a number after the fact.** `sources.cite()` **refuses a hit with no document id, because an uncitable search result is not evidence.** **Bigdata is METERED, which no other provider here is** — measured at ~26 units per full workup, a per-run cost rather than a monthly cap. `test_sources` **42/42**. **Version v45 — 2026-08-30 · RULE 220, THE PINNED PROVIDER REGISTRY.** **Three free data plans are now connected, and the danger they create is not quota — it is run-to-run identity.** A field that comes from one vendor on Monday and another on Tuesday because the first was rate-limited makes two runs of the same name incomparable, and **the acceptance test would then be measuring vendor drift instead of the skill.** `pipeline/sources.py` pins **every sourced field to exactly one provider, in code**; `sources.failed()` **RAISES and never returns an alternative**; an unpinned field raises rather than defaulting; **gate check C9** audits the registry every release. **The free tiers were probed, not assumed** — *I assumed once this session that Twelve Data's revision endpoints were free and was wrong.* **Twelve Data's free tier serves NOTHING we need: `/statistics`, `/profile`, `/splits`, `/dividends`, `/earnings`, `/income_statement`, `/eps_revisions` and `/eps_trend` all 403.** Polygon's daily bars stop at a **two-year rolling window** — a request from 2016 returned its oldest bar at exactly today minus two years — so it cannot carry the ten-year drawdown history; it serves **short interest, the only free source for it**, and the current close, verified against two independent feeds on GWW **to the cent**. **So there is no three-way spread to be had, and the real headroom is the opposite of spreading: moving fields OFF vendors onto EDGAR and the public feeds, which have no quota at all and are as-filed.** **`COMPANY_OVERVIEW` is retired from the pre-lock path** — it carried shares, the fiscal calendar and beta, and it is **the worst price-blind-wall hazard in the system**, which is why rule 202 has to say *"print six fields, never the payload"* about a PRE-LOCK call that smuggles price, market cap, PE and the analyst target. **Shares now come from `dei:EntityCommonStockSharesOutstanding`, where `envelope.py` has always read them — the two were already disagreeing about where shares come from** — and the fiscal calendar from companyfacts as filed, which is the defect family that cost a +2.89% anchor error in v38.1. **The beta move is labelled a CHOICE, not a relocation**, with the vendor beta printed beside ours for one release. **A route-(c) F1 run now costs 3 Alpha Vantage calls against 5 — eight names a day instead of five.** `test_sources` **24/24**. **Version v44 — 2026-08-30 · RULE 219, AND THE GATE'S OWN DEFECT.** **v43 shipped a consistency gate that was not looking at the thing being shipped, and it passed.** It resolved the release root to the directory containing its own source file. The consequences were three, and they were one mistake wearing three hats: **C5 imported the 217b-mandated functions from the developer's working copy** — Python puts a script's own directory on `sys.path[0]`, so C5 would have reported PASS against a package containing zero modules; **C6 globbed a `pipeline/` directory that did not exist under that root, found an empty set, and reported PASS**, because an empty set has no orphans, silently checking eight `scripts/` modules and none of the eight `pipeline/` ones; and **C4, looking in the same wrong place, reported seven modules "missing" that were in the package all along.** *Two of seven checks passed vacuously and the third raised a false alarm, and the printed verdict gave no hint that any denominator was zero.* **Rule 219 is the fix and it is 217's shape: the gate now extracts the packaged `.skill` to a temp directory and checks THAT** — the artifact under test and the artifact shipped are the same bytes by construction. **C0, the vacuity guard, is new and is the check that would have caught this**: every check declares what it examined against a floor, and a check whose denominator falls below its floor FAILS. **C5 now imports in a subprocess with an explicit minimal `sys.path` and asserts the import resolved inside the package.** **C8 is new**: every packaged file must match the working tree byte-for-byte, so a stale zip cannot pass by describing itself. **`scripts/release.sh` is now the only sanctioned way to build a package — it runs the suites, builds, gates the built artifact, and DELETES it if the gate fails**, so a failed gate leaves nothing to ship. The working tree is also unified: `pipeline/` now sits inside it rather than beside it, which is what let the root be wrong in two directions at once. **Re-run against v43's package with the corrected gate, the DOCUMENT layer was clean all along** — C1 across seven changed rules, C2, C3 over twelve documents, C4 fourteen named modules all present, C6 sixteen source modules and eleven fixtures. **v43's substantive answer was right; its proof was not.** **Version v43 — 2026-08-30 · THE CONSISTENCY GATE.** **Tabletop pair #4's ten findings were eight instances of ONE process defect: a rule changed in `SKILL.md` and the passages in `references/` that said the opposite were left standing** — two of them in files mandated to be read IN FULL at Phase 0, so they were instructing every run that reached them against a rule written the same day. **A process defect cannot be fixed by resolving to be careful, so v43 makes it a GATE.** `pipeline/consistency.py` runs on every release and fails it: **C1** each changed rule names the phrasings that must no longer appear as live instruction, and struck-through or explicitly-superseded text is excused — the discipline is that the correction is VISIBLE at the old location, not that the old words are gone; **C2** enumerations that must be complete wherever they appear (the five provenance stamps — 197c carried a three-item list through four releases); **C3** explicit deletions must not appear as live text; **C4** every module the rulebook names exists; **C5** every function 217b mandates is importable; **C6** every source module and the whole regression corpus is packaged; **C7** the header version matches the package. **On its first run the gate found two real problems and one false positive in itself** — an unpackaged module (its own) and a mis-excused deletion announcement — which is the right first result for a gate. **When a release changes a rule, the C1 entry naming the old phrasing is written in the same pass; that entry is the release's own regression test.** **Version v42 — 2026-08-30 · TABLETOP PAIR #4, and the stale-reference problem it exposed.** Two blind readers, twelve questions on everything v39–v41 changed, with the implementation **physically removed** from their trees rather than merely forbidden. **They agreed on nine of twelve core constructions — the pinning pass held.** They split or flagged on the rest, and **the pattern is the finding: eight of the ten defects are STALE TEXT IN OTHER FILES contradicting a new rule in SKILL.md.** I had been editing the rulebook and leaving `references/` behind. Fixed: **`valuation.md`'s defect table still printed the `R² < 0.10` row** 202d deleted, and §5's dropout limb was still un-thresholded; **three separate passages still MANDATED the hand YTD subtraction 217b forbids** — SKILL.md's owner-earnings section and `research.md`, both read in full at Phase 0; **rule 40's exit-multiple table still made the full-scale cut inherit the floor's provenance**, the linkage 40c deleted, and 40c's own text was scoped *"in any F1-only scope"* so a full attended run still pointed at the stale clause; **"the same episode rule 210 selects" and "open or completed" cannot both hold** where the deepest episode is open — 40c now says plainly it takes the open one; **197c still enumerated three provenance stamps** where there are five. And four genuine silences closed: **"value-weighted" never said weighted by WHAT** (the methods' own valuations — and both legs landed 0.5pp under a hard 75% threshold); **218z's scope beyond the SCREEN profile was undeclared** (it governs everywhere); **197d never said how multiple component bias channels combine** (one per component, never stacked) or what 207b's bridge metric is on a branch with no guided headline (the bridged headline, conversion printed); and **217b's "stops OR states the exception" gave no test for which limb** (stops by default; the exception is for non-load-bearing concepts only). **The seasonality corroboration now prints unconditionally** — one printed only when it agrees is not a corroboration. **Packaging: the full 44-name regression corpus now ships**, where v41 carried two fixture files of twelve. **Version v41 — 2026-08-30 · THE SOURCING MANDATE.** **Rule 217b, and it closes the gap that made two of this project's own metrics measure different code paths.** `pipeline/` has shipped inside the skill since v38.1 — a tested deterministic sourcing layer at 20/34 zero-raise on the corpus — and **no rule told a run to call any of it.** `pipeline/primitives.py` appeared nowhere in this file or in `references/`; `consensus.py` appeared once as the words "Data layer"; `envelope.py` was named only in a version header; `interventions.py` not at all. **Rule 217's own mandate listed "sourcing the primitives" under *what stays judgment*.** The MUSA legs are the proof: one touched `primitives` in passing, the other never imported it, and both hand-rolled a sourcing layer sitting in their own working directory. **Phase 2 (arithmetic into code) held through three consecutive acceptance pairs BECAUSE rule 217 mandates the engine. Phase 3 built the equivalent for sourcing and nothing made anyone call it.** 217b is 217's shape applied to that layer: seven named calls, no admissible alternative route to any quantity the layer can produce, and **a raise the run reports rather than hand-sources around** — the clause that stops the corpus metric and the acceptance test drifting apart again. §3b now names `envelope.py` and its `assert_no_level` gate limb instead of saying "computed in code". **Version v40 — 2026-08-30 · THE PINNING PASS.** **No new test was run. This release spends the MUSA pair's evidence instead of another name.** The two legs returned 22 chosen parameters and 33 silences and conflicts between them; v39 closed twelve; **v40 decides every survivor.** Five TIER-1 decisions, each of which moved F1 by more than the acceptance tolerance: **202d** a low R-squared is NOT a broken regression and rule 213's `R² < 0.10` row is DELETED — it was a threshold on an object with no such statistic, and the two clauses pointed at opposite consequences for the same number (worth F1 4.8 against 1.7); **206b** the dispersion metric matches the anchor's level and the leg is ONE sigma (the candidates spanned 8.4% to 174.3%; worth 4.8 against 3.5); **197d** a fourth anchor branch, `COMPONENT-BRIDGED`, for the issuer that guides components while expressly declining a headline — **roughly a third of the guiding universe fits none of the other three branches** and both legs hit it independently; **213 row 1** the group terminal-value share is the value-weighted mean (three admissible readings straddled the 75% threshold); **197/197c** the TTM fallback is not normalised and the two branches' unmeasurable-bias treatments are now symmetric. Then **218z pins the remaining eighteen constructions** — the ROIC definition, the ROE denominator, the forecast horizon, the terminal-ceiling denominator, the seasonality window, the tax ladder, leases, the CAGR window, the beta return convention, band eligibility, the large-cap boundary, the industry mapping, maintenance capex, the drawdown bar, net interest, the multiple's units, and `term_roic` in a post-capex cell — **each with the alternative priced, each labelled a CHOICE rather than a closed gap.** Plus: the giveback midpoint is capped at management's ceiling; `valuation.md` §6's fade-or-moat is satisfied by naming the moat or setting the terminal return to the WACC; rule 209's bear re-run is stated as the no-op it became under 218. **Code: the Phase-0 ENVELOPE test now exists** (`pipeline/envelope.py`, 12/12) — PASS / FAIL / NEAR_BOUNDARY, returning no level, so it runs before the lock on every route and the MUSA situation cannot recur; **`annual.tag_discontinued`** splits the third over-coarse code; **`certify_annual_bridge`** refuses a subtotal bridge that cannot reproduce its own overlapping years — *PPG's looked obviously right and was 26.4% wrong across fourteen of them*; `mc()`'s docstring and `data-sources.md` §5 both stopped contradicting rules that had already been fixed in prose. **Version v39 — 2026-08-30.** **Acceptance record: v33 FAILED · v34 FAILED · v36 FAILED · v38.2 FAILED (entry #18, MUSA twin route-(c) pair — F1 4.8 against 2.5, 18 of 26 pre-registered tolerances breached).** **This failure is a different species from the first three and that is the news: nothing was manufactured.** v33 failed on a cap-flattened equality, v34 on a floor-flattened one, v36 on a boundary-flattened one — three convergences hiding disagreement. **v38.2's legs disagreed out loud.** The arithmetic layer held for the third consecutive pair (rule 217: every published number on both legs reproduced exactly from that leg's own `inputs.json`), the fact layer was **exact on both legs across every primitive** — shares, price, TTM revenue, EBIT, cash flow, capex, debt, book equity, the dividend enumeration, the drawdown analogue — and **every one of the 18 breaches sits in the judgment surface.** What v39 fixes, one line each: **218(iii-c-2)** the Group-2 CAPITAL PATH is pinned flat — the pair's dominant divergence, 89% on Group 2, and *neither leg's gap register named it*; **218(iii-c-3)** Group-2 bear/bull take the 206 dispersion, because read literally the three cells were identical; **197** the TTM fallback replaces the FORECASTER ONLY, guided bridge lines stay guided, new stamp `TTM·BRIDGED`; **197** the guide record is enumerated from first-issuance releases and absence must be evidenced; **40c** the full-scale cut takes rule 210's episode, with no linkage to the trough; **40c** route (c)'s forward multiple uses the denominator KNOWN at each observation date, because a realized-forward denominator manufactured a trough that never traded; **200b** the consensus call is MANDATORY on route (c); **200c** rule 208's ledger is an E-side object that Q's non-execution cannot empty; **218(i-b)** year-1 revenue must reconcile to filed year-to-date actuals; **202c-basis** the >3× trigger is computed on the reported share count — one unnamed word was carrying 3.1 points of score; **213** defect row 4 attaches only to a group that consumes the anchor; **§3b** the envelope test runs at Phase 0 in code as PASS/FAIL. **And one ENGINE fix: rule 209's BOTH RAILS was half-implemented** — `run()` replaced the bear intrinsic rail and never the bear horizon rail, silently scoring one rebuilt and one not, with the horizon rail feeding 60% of E. **Both legs found it independently and neither could act on it.** It now applies the analogue cap where the binding reference is a value object and RAISES where it is a price object. **Weights unchanged: 0.70E + 0.30Q.** **What v38.2 added — all six findings of tabletop pair #3, the first blind construction test run against v38's new rules:** the **per-share accounting identity now has rule text** (window 10y, tolerance 5%, in-window blocks / outside records) where v38 shipped it as a single clause in a version header, on which two blind readers reached OPPOSITE run-stopping decisions; **the 197c surprise window is stated as 8 quarters** — *the code was using 12 while its own comment claimed it matched rule C3's cap of 8, and both blind readers read 8 out of the rulebook; the correction moves JBHT's measured bias from −0.18% (unassertable) to +5.63% (assertable), a 5.8% swing in the year-1 anchor*; **V1 inside 10% no longer licenses skipping V7**; **the consensus EPS crosses the same year-1 bridge as a guided anchor**; and **the nearly-closed fiscal year is symmetric across guiders and non-guiders with TTM as the named fallback** — that clause previously cross-referenced a rule-197 treatment that did not exist. **What v38.1 added:** the **fiscal-calendar fix (V6)** — 197c keyed quarters to fiscal years by calendar year, which mis-summed the year-1 anchor by +2.89% on an August filer *and passed the annual cross-check anyway*; **V7**, the check that the two admissible year-1 constructions agree (73% apart on GOOGL, a GAAP-vs-adjusted basis conflict verified against the filings); **V5**, cache-write integrity; the `annual.ytd_stub` / `annual.quarter_missing` code split; and — the packaging defect — **`pipeline/` and `harvest/` now SHIP INSIDE THE SKILL.** v38 documented four mandatory verifications and packaged none of the code that runs them. All paths are resolved from the package's own location, so it runs wherever it is unzipped. `pipeline/test_consensus.py` **33/33**, `pipeline/test_identity.py` **26/26**, corpus **18/30 zero-raise**. **What v38 adds:** **rule 197c** — the non-guider anchor, consensus replacing guidance as the forecaster with rule 197's shape unchanged, four mandatory verifications pinned by live defects (`pipeline/test_consensus.py`, 11/11), and the certified envelope restated as the owner's real universe: **US-GAAP, >=$10bn, guiders AND non-guiders** — this closes 9 of the 16 remaining judgment escalations; **C21** — `SKILL.md`'s non-guider fallback still said *"latest reported quarter annualized"*, contradicting C3 and the seasonality prohibition two bullets above it, and WSO is a non-guider that fires the seasonality test (1.37/0.59/0.64/1.39), where annualising overstated the anchor **~39%**; **the per-share ACCOUNTING IDENTITY** (`EPS x diluted shares == net income`) replaces the blanket split escalation — three facts about the SAME period, so a real earnings change cannot masquerade as a split, which is exactly what the deleted ratio instrument could not do; it releases ODFL, confirms FAST, and flags AOS's real 2015 2:1 while ignoring the 2009 collapse the ratio instrument false-positived on; **the promotion gate's value blindness is closed** — fixture replay now compares resolved VALUES, not just PASS/RAISE, which is what the LMT capex case needed. Everything below is v37 and unchanged.

## v54 — 2026-08-30 · The full-history audit, and C11 so it never needs asking for again

**The owner asked what else had been lost across fifty releases.** I diffed v29 through v53 mechanically rather than re-reading and hoping.

### The rulebook never lost anything

| checked across v29 → v53 | lost |
|---|---|
| numbered rules | **none** (v53 carries 45) |
| C-clauses | **none** (21) |
| backticked callables | **none** |
| external data sources / domains | **none** |
| python functions | **two** — both the `drawdowns` move-base-rate machinery |

The two functions were removed **deliberately in v30**, and the paragraph explaining why — sigma-floored it collapsed to a constant 73% for every name above ~40% sigma; un-floored it was a pure volatility readout; at effective n≈7 its 95% CI was ±37pp against 10–15pp anchor bands — **is still sitting at the deletion site in v53.** That is the discipline working exactly as intended.

**The factor structure has been frozen since v33**: `0.70E + 0.30Q`, with R/M/S mention counts unchanged since v34. The live rulebook grew monotonically, **344k → 550k characters. It has never shrunk.** Kenneth French, Capital IQ, Damodaran and `ff_industry_beta` are all still in the live text — 3, 28, 36 and 5 occurrences.

### So the fault was narrower than it looked, and it is worth naming precisely

**`pipeline/sources.py`, which I created in v45, is a new derived artifact that failed to mirror a rulebook that was itself intact.** Not fifty versions of erosion — one module built without reconciling against the source of truth. That is what C10 catches.

### C11 — the release-over-release loss detector

The audit should not have needed asking for. `pipeline/regression.py` runs on every build: the new package is diffed against its predecessor, and **any disappearance fails the build unless the new package carries an explicit deletion marker naming it** — the same discipline C1 applies to changed rules, with the `drawdowns` case as its model.

**The fixture verifies C11 fires** on a silently removed function, a silently deleted rule and a silently dropped data source, and verifies the same removals pass when explained at the site.

*Two defects in my own new code, both caught by that fixture:*

1. `open(path, "w")` truncates before the nested `read()` runs — the fixture passed for the wrong reason on its first run, with every token "vanishing" because the file was empty.
2. **Materially:** the rule pattern could not see a rule written `**202d**` — number inside the bold markers — so **such a rule could have been deleted without C11 ever noticing.** The trailing character class now includes `*`, and the visible rule count went from 43 to 46.

`test_regression` **7/7**.


## v53 — 2026-08-30 · Kenneth French restored, and the reason I dropped him is now a gate check

**The owner asked what happened to Damodaran "and a French source". He was right again.**

`macro.ff_industry_beta()` — the **Kenneth French 49-industry portfolios** (Tuck/Dartmouth, value- and equal-weighted, daily from 1926, built from CRSP) — is a named row in `valuation.md` §5's industry-leg table, has a pinned relevering treatment (v37/C9), and a pinned VW/EW basis boundary (218z row 12). **v45 pinned `beta_industry` to Damodaran alone and never recorded French at all.**

**The industry leg is a composite of two public sources**, combined by a rule that is itself pinned:

> French publishes a **levered** portfolio beta and **no industry D/E**, so *"relever each per 202b"* is **unsatisfiable** for it. Take the FF figure **as published**; relever only Damodaran, which publishes an unlevered beta with a stated capital structure — then state that the composite mixes one relevered and one as-published figure.

*The POOL legs split exactly here — 0.8127 against 0.8336.*

### The pattern, which is the real finding

**This is the second beta rule the registry silently narrowed in three releases** — `beta_own` dropped Capital IQ (v50), `beta_industry` dropped Kenneth French (v45). **Both had one cause:**

> The registry was built from the **sourcing layer's** point of view and validated only **against itself**. `audit()` checks that every pin is well-formed. It never checked that the pins **add up to what the rulebook says the field is made of**.

A field whose rule names two sources and whose registry names one is **not a malformed pin — it is a well-formed pin of the wrong thing**, and no self-consistency check can see it. That is the same blindness as v43's C5 and v48's allowlist, in a third costume.

**New gate check C10** reconciles the registry against `sources.COMPOSITES` — the rulebook's own composition of each field — and the fixture **verifies it fires when a leg is removed**, rather than trusting that it would.

`test_sources` **131/131**.


## v52 — 2026-08-30 · Correction: Capital IQ is not redundant

**The owner challenged my claim that FactSet makes Capital IQ unnecessary. He was right and I was wrong.**

`valuation.md` §5.4:

> *"Cross-provider averaging. Where a second terminal is connected, take the own-regression and industry legs from **both** providers, average, and name both. One provider → use it alone **and say so**."*

And the sensitivity band *"widens to cover the provider spread"* where two providers' industry legs differ by more than ±0.15.

**So Capital IQ is a structural input to the beta, not a duplicate feed.** It supplies the second leg of the average, and **the disagreement between the two providers is what sizes the band.** With FactSet alone, ±0.15 is an *assumption* rather than a measured spread — and that band is what the memo prints as the plausible range around the discount rate, which feeds every valuation in the run.

**v50 pinned `beta_own` to `factset_pw` and recorded none of this**, quietly taking §5.4's degraded branch without the "say so" the rule requires. That is precisely the defect class the consistency gate exists for, and C1 missed it because I never wrote the entry.

Fixed:

- `sources.beta_providers(second_terminal_connected)` returns the honest state — `SINGLE PROVIDER · degraded=True · band ASSUMED` versus `CROSS-PROVIDER AVERAGE · degraded=False · band MEASURED`
- the `beta_own` pin now records that it is single-provider by default
- a **C1 regression entry** blocks "Capital IQ is redundant" / "CapIQ buys you nothing" from returning as live instruction

**Single-provider remains permitted — §5.4 sanctions it explicitly — but it is a declared degradation that must be stated in the memo, not a clean win.**


## v51 — 2026-08-30 · Route (a) reaches zero third-party providers

**Short interest — the last metered field — is on `ownership-summary`:**

> `Short Interest   3.0 Days / 2.13% of Float`

**And it cross-checks.** FactSet says 3.0 days; Polygon returned `days_to_cover: 3.03` for settlement 2026-08-14, measured independently an hour earlier. Two vendors, one number.

| route (a) | fields |
|---|---|
| `factset_pw` | 12 |
| `edgar` | 9 |
| `damodaran` · `stockanalysis` · `treasury` | 5 |
| **metered / quota-limited / paid** | **none** |

### The silent slug trap, and it is the dangerous kind

**A wrong slug does not 404.** `ownership` and `short-interest` both **redirect silently to `snapshot` and render it fully** — a valid page, for the wrong report, at the URL you asked for. *I hit it twice before thinking to read the nav tree.*

A run that trusted the URL would have scraped the snapshot and labelled it ownership, and nothing in the response would have said otherwise. **`sources.assert_right_report(page_title, slug)` raises on it, because the page title is the only honest signal**; `resolve_slug()` maps the plausible-but-wrong names onto the real ones.

**The nav tree is not guessable, so it is now recorded:**

- **Prices** → Price Summary · Price History · Global Quotes · **Corporate Actions** · Seasonality Analysis · Return Analysis
- **Ownership** → **Company Summary (`ownership-summary`)** · Ownership Activity · Holder Type Analysis · Debt Summary
- **Activism, Management, and Governance** → Management & Board · **Corporate Governance Profile** · **Corporate Activism** · Meeting Detail

Seven slugs certified. `test_sources` **112/112**.

*One open item, deliberately not taken: `price_history_10y` and `benchmark_history_10y` still sit on stockanalysis.com, and FactSet has a `Price History` report. Moving them would remove the last unofficial feed — but the drawdown engine is CERTIFIED against stockanalysis `field='c'`, which reproduced the FactSet exports exactly on TMUS and PEG. That is a re-certification, not a swap, and it is not worth doing casually.*


## v50 — 2026-08-30 · Route (a) is off every metered and quota-limited provider

**`estimate-history` was the decisive slug.** It carries:

- **`Num Up` / `Num Down` monthly, five years deep** — the estimate-revision breadth we take from Alpha Vantage as a single trailing-30-day count
- **`Std Dev`** — rule 206's dispersion metric
- **`P/E (x)` monthly** — the *real* five-year multiple percentile, where route (c) must substitute a price percentile and label the substitution

With it, **Alpha Vantage and Bigdata are both gone from route (a).** Nine fields move to FactSet; three move to **EDGAR** — `activism` (via `edgar.sched13`, already written), `governance_comp` (DEF 14A — *Bigdata's own DEF 14A hits linked back to sec.gov anyway, so this removes a middleman, not a source*), and `splits`.

| route (a) | fields |
|---|---|
| `factset_pw` | 11 |
| `edgar` | 9 |
| `damodaran` · `stockanalysis` · `treasury` | 5 |
| **metered** | **1 — `short_interest` on Polygon's free tier, which has no daily cap** |

**Zero paid. Zero daily quota.**

### Route (c) is unchanged, and must be

**Route (c) is unattended by definition** — no terminal, no machine awake, public sources only. **FactSet cannot serve it at any price.** The twin route-(c) acceptance pair, the `stock-screen` overnight batch, and every scheduled run depend on the public stack.

**Dropping the free vendors would not simplify the system. It would delete route (c).**

That the two routes now differ on nine fields is the point of `pin_for_route`, and it is not the failover rule 220 forbids: the provider is decided by the route before the run starts, never by a runtime failure.

### Measured

~17–26 seconds per slug, two tool calls each, against roughly 30 minutes a name on the screenshot-driven route. **The throughput ceiling on route (a) moves from Alpha Vantage's 25/day to wall-clock.**

`test_sources` **100/100**.


## v49 — 2026-08-30 · Five slugs certified, and v48's wall rule was wrong in the dangerous direction

**v48 shipped `PRICE_BEARING_PAGES` as an allowlist. The certification run destroyed it by counter-example.**

`cash-flow` — a pure fundamentals page with no conceivable price content — renders `W.W. Grainger, Inc. (GWW) $ 1,306.30` in its header. So does `segments`. So does every page tested. **The quote banner is global to the workstation shell, not a per-page property.**

**The allowlist would have returned False for `cash-flow`, `segments` and `capital-structure`, and a run would have opened them before the lock believing the wall held.** A wall check that fails *open* is worse than no check at all: it converts a leak into a certified non-leak.

So the rule inverts. **Every workstation page carries the quote**, and the fix is not to avoid the pages — route (a) could then read no fundamentals before the lock at all — but to **strip the banner in code**:

- `sources.strip_quote_banner(text)` removes the banner and its post-lock siblings
- `sources.assert_clean(text)` **raises** if a quote survives into pre-lock text — the same shape as `envelope.assert_no_level`

### Five slugs certified on GWW — one call each, structured text

| slug | what one call returns |
|---|---|
| `guidance-history` | dated guide table, 10 metrics per date, **plus FactSet's own 3-year accuracy line** |
| `surprise-history` | **21 fiscal years** of Actual vs Mean with Surp %, estimate counts, guide range |
| `segments` | 10 years by business, % of total and growth, **with the FY21 restatement break visible** |
| `price-summary` | **beta RAW / ADJUSTED / UNLEVERED × 90d / 52w / 3y / 5y with R² and σ — the entire discount-rate input in one call — plus the dividend ex-date enumeration** |
| `cash-flow` | as-reported, 25 periods — and the counter-example that broke the allowlist |

*GWW's 52-week R² is **0.08**, below the threshold rule 202d deleted. Live vindication of that deletion: dropping the beta on that basis would have been wrong.*

### Three defects in my own wall code, all caught by its fixtures

1. **The detector used `\$[\d,]` and returned `False` on `price-summary`** — the most price-saturated page in the terminal — because the page renders `$ 1,306.30` **with a space**. A false negative in a wall check is the failure mode that matters, and it was one missing character.
2. **The stripper matched the label line only.** The workstation renders `PE\n33.16`, so it removed the word and **kept the number** — leaving an unlabelled figure that reads as fundamentals, which is worse than not stripping at all.
3. **`\b` after an alternative ending in `)` never matches.** `)` and `\n` are both non-word, so there is no boundary. **`Shares Out (M)` and `Mkt Cap (M)` sailed through untouched** while only `PE` — ending in a word character — was ever stripped.

*Two v48 test assertions ("segments carries no quote", "cash-flow carries no quote") are inverted rather than deleted, so the old belief stays visible where it was wrong.*

`test_sources` **91/91**.


## v48 — 2026-08-30 · The Playwright FactSet route is certified, and I falsified my own prior conclusion

**`data-sources.md` said Playwright "cannot drive FactSet or Capital IQ". Right about the mechanism, wrong about the consequence.**

Playwright does not inherit Chrome's session and never will. **But its profile persists, so the owner signs in ONCE and the session carries across runs.** The 2026-08-29 test navigated to FactSet, landed on the sign-in page, and inferred a dead end — which is the difference between *"no cookies today"* and *"cannot be used"*. The passage is struck and superseded in place, with a C1 regression entry so it cannot come back as live instruction.

### The route, certified on GWW

1. `browser_navigate` → `my.apps.factset.com/workstation/navigator/company-security/<slug>/<TICKER>-US`
2. `browser_evaluate` walking `iframe.contentDocument.body.innerText`

**The workstation's iframes are same-origin, so a whole report comes back as structured text in ONE call — no screenshots, no coordinate tables, no canvas exports.** *That is why the Claude-in-Chrome route cost roughly 30 minutes a name: it was reading pixels where the DOM was readable all along.*

**Guidance History is the proof, and it is strictly better than the transcript-derived build route (c) must use:**

- a dated table — Date Issued · Period · Item · Guid(Low) · Guid(High) · Mean · **Mean Surp %** · Actual · **Actual Surp %** · **Price Impact %**
- ten metrics per guide date: Sales, EPS, EPS non-GAAP, Gross Income, Gross Margin, Operating Income, CFO, Capex, Constant-Currency Revenue Growth, Share Repurchase
- actuals filled in for closed periods (FY Dec '25 Sales guide 17,800–18,000 against actual 17,942.0)
- **FactSet's own precomputed accuracy: `EPS Guidance (3Yr Avg.) Beat By +0.4%`, `SALES Guidance (3Yr Avg.) Missed By −0.0%`** — rule 207b's measured guidance error, already computed

**`surprise_history_vendor` — the last field with no route anywhere — now has one on attended runs.**

### Route-conditioned pins, and why they are not the failover rule 220 forbids

`sources.pin_for_route(field, route)`. Route (a) is attended and FactSet is reachable; route (c) is unattended and public-only. The same field legitimately has a different best source per route.

**A failover picks a provider because the first one FAILED — at runtime, invisibly. A route override is declared before the run starts, is identical for every run on that route, and is written in code.** *The test that separates them: could two runs of the same name on the same route disagree about the provider? Under a failover, yes. Under a route override, never.*

### ⚠ A price leak found on the certification run

**The guidance-history page prints the live quote in its own header** — `$1,306.30` beside `Next Rpt Date` — so it is a **pre-lock contaminant** and now sits on `sources.PRICE_BEARING_PAGES`. **It was found only because the certification run read the whole frame; a run scraping just the guidance table would have carried the leak silently.**

### Two defects in my own new code, both caught by its own fixtures

- **`audit()` iterated `REGISTRY` only**, so `factset_pw` sat in the override table **unregistered while the audit reported PASS**. Same vacuity family as v43's C5: a check that does not look at a thing cannot fail on it. `audit()` now covers the overrides.
- **`price_bearing()` read the LAST path segment** — which in `.../<slug>/<TICKER>-US` is the ticker. **The wall would have been open on every full URL a run actually navigates.** It now checks every segment.

`test_sources` **70/70**.


## v47 — 2026-08-30 · Four candidates assessed and rejected, recorded in code

**Stock Lake, Clear Street, StockTwits and Wisesheets close none of the seven gaps.** `sources.REJECTED` now records each with its reason, and `sources.rejected(name)` raises for a candidate never assessed — so "we already looked at that" is a fact in the codebase rather than a memory. **The bar is CLOSES A NAMED GAP, not "interesting".**

| candidate | what it is | why not |
|---|---|---|
| **Stock Lake** | free 200/day; price, history, news, screener, movers, earnings calendar | Closes nothing. History duplicates a feed we already have at ten years. **Its Pro tier is `get_stock_research` — "AI analysis with stance views" — and a pre-formed stance is the exact thing the price-blind wall exists to keep out.** The paid half is not merely useless here, it is contaminating. *Its batch-25 and screener could serve the separate `stock-screen` skill's candidate selection; they have no place in a valuation.* |
| **Clear Street** | prime brokerage: balances, positions, instrument statements | Closes nothing, and needs a Clear Street brokerage account. The statements it carries we take **as-filed from EDGAR**, which is strictly better. Installed but disabled in this chat. |
| **StockTwits** | retail message-board sentiment | Closes nothing and **is not named by any rule.** Rule 200's `c` axis takes estimate revisions, short interest and the multiple percentile — **all three closed in v44.** Retail sentiment is **price-correlated, so it is a post-lock contaminant**, and at a six-month fundamental horizon it is noise. Adding it would also create an unpinned field, which rule 220 forbids. |
| **Wisesheets** | Excel / Google Sheets **add-in**, $60/yr, 30y financials + estimates | **Not an API.** No MCP server, no endpoint to call — it runs inside the owner's spreadsheet. **Genuinely good value for the owner's own manual work**; simply not reachable from this skill. |

### The Twelve Data MCP connector is redundant, and that is now recorded

A Twelve Data **MCP connector** appeared alongside the Composio toolkit, and OAuth might plausibly have carried a different entitlement. **It does not.** Tested directly: `get_api_usage` returns the same **800/day** free plan, and `/eps_revisions` and `/institutional_holders` both still return *"available exclusively with ultra or enterprise plans."* **Same account, two routes.** The provider note now says so, so nobody re-tests it.

*This is the second time this session that checking beat assuming — the first was discovering the revision counts were already in our own cache.*

`test_sources` **57/57**.


## v46 — 2026-08-30 · Rule 221, and six of the seven gaps close

**Bigdata.com gives route (c) a route to `guidance_history`, `transcript`, `segment_history`, `public_ownership`, `governance_comp` and `activism`** — every field that was terminal-only except `surprise_history_vendor`.

Yesterday's assessment concluded that **no vendor sells a structured guidance-vs-actual record under $50/month, and that is still true.** Bigdata does not sell it structured either. **It returns the call, verbatim and dated, and the record is built from that:**

| GWW FY2025 | | |
|---|---|---|
| guide issued | **$39.00–$41.50** | Q4-24 call, 2025-01-31 |
| guide revised | **$39.00–$39.75** | Q3-25 call, 2025-10-31 |
| actual | **$39.48** | Q4-25 call, 2026-02-03 |
| **measured error** | **−1.9% vs the original midpoint · +0.3% vs the revised** | the number rule 197/207b needs |

Route (c) had no route to that at all before this release.

Also verified live on GWW: **revenue segmentation** — five fiscal years, product *and* geographic (FY25 US $14.441bn, Japan $2.173bn, Canada $683m; High-Touch $13.993bn, Endless Assortment $3.625bn); **fund trends** — 53 periods plus a top-20 holder table; **DEF 14A** — and its hits link to `sec.gov/Archives`, so the citation is the as-filed proxy rather than a restatement.

### Rule 221 — the search seam

**It closes those gaps through a RELEVANCE-RANKED SEARCH, and a search ranking is not reproducible.** A structured endpoint returns the same row tomorrow; a search does not. **If two acceptance legs each search "GWW guidance" and get different chunks, the pair is measuring search variance rather than the skill** — the same failure as a silent provider failover, arriving through a different door.

**What makes the seam safe is that the content behind a hit is a fixed primary document.** Every chunk carries a stable `document_id` that `bigdata_fetch_document` re-fetches verbatim, and the filings hits resolve to sec.gov. So the seam splits along this project's own doctrine:

> **The search SELECTS. The document VERIFIES.**

A run searches **once**, records every `document_id` it relied on in its own `inputs.json`, and cites `document_id` + chunk for every number taken from that content. **A run may never re-run a search to justify a number after the fact** — it cites the document it actually read, or it has no citation.

- `sources.cite()` builds the citation and **refuses a hit with no document id, because an uncitable search result is not evidence.**
- `sources.audit_citations(inputs)` is the gate limb: it catches a search-sourced field carrying no citation, *and* a citation attached to a structured pin — the latter would imply a search that never happened.
- `sources.is_search_sourced()` marks which pins are ranked rather than fixed.

### Cost model — the first metered provider

**Bigdata is pay-as-you-go, which no other provider in the registry is.** Measured directly: balance went 2500 → 2473.624 across entity resolution + one guidance search + a three-section tearsheet, so **~26 units per full workup.** That is a per-run cost, not a monthly cap, and it belongs in the run's evidence line rather than in the refresh scheduler.

*Its analyst estimates are sourced from `fmp` and its transcripts from Quartr — worth recording, because it means Bigdata is an index over other vendors' content plus EDGAR, not an independent measurement.*

`test_sources` **42/42**. Gate: **PASS**, ten checks, 26 pinned fields across 8 providers.


## v45 — 2026-08-30 · Rule 220, the pinned provider registry

**Three free data plans are connected. The danger they create is not quota — it is run-to-run identity.**

If a field comes from Alpha Vantage on Monday and Polygon on Tuesday because the first was rate-limited, two runs of the same name are no longer comparable, and **the acceptance test — whose whole premise is that two legs on the same day should agree — would be measuring vendor drift instead of the skill.** A silent failover is the most dangerous thing this setup can do, and dangerous in the way hardest to see: it produces plausible numbers.

`pipeline/sources.py` (**24/24**) pins **every sourced field to exactly one provider, in code.** `sources.failed(field)` **raises and never returns an alternative.** An unpinned field raises rather than defaulting. Changing a pin is a release with a CHANGELOG line, never a runtime decision. **Gate check C9** audits the registry every release and prints the run's Alpha Vantage cost.

### What the free tiers actually serve — probed, not assumed

*I assumed once this session that Twelve Data's revision endpoints were free, and was wrong. Every row below is a live call made today.*

| provider | cap | serves |
|---|---|---|
| **EDGAR** | none | as-filed XBRL — fundamentals, shares, fiscal calendar, Form 4, 8-K |
| **stockanalysis.com** | none | **ten years of daily closes — no free API serves this** |
| **Alpha Vantage** | **25/day** | **the binding constraint.** `EARNINGS`, `EARNINGS_ESTIMATES`, `SPLITS` |
| **Polygon** | 5/min | short interest (only free source) · current close · daily bars **2 years only** |
| **`composio_search`** | none, no auth | weekly price series to MAX |
| **Twelve Data** | 800/day | **nothing we need** — `/statistics`, `/profile`, `/splits`, `/dividends`, `/earnings`, `/income_statement`, `/eps_revisions`, `/eps_trend` **all 403 on the free tier** |

Polygon's window was measured rather than read off a pricing page: a request from `2016-01-01` returned its oldest bar at **exactly today minus two years**. And `POLYGON_GET_STOCKS_CUSTOM_BARS` returns `401 API Key was not provided` through this integration while `POLYGON_GET_AGGREGATES` works — recorded in the registry so nobody re-discovers it.

### The finding is the opposite of "spread the load"

**There is no three-way spread available.** Twelve Data serves nothing; Polygon's two-year window cannot carry the ten-year drawdown history. **The headroom is in moving fields OFF vendors entirely, onto EDGAR and the public feeds — which have no quota at all and are as-filed rather than vendor-derived.**

**`COMPANY_OVERVIEW` is retired from the pre-lock path, and that is the centrepiece.** It carried three fields — shares, fiscal calendar, beta — and it is **the worst price-blind-wall hazard in the system**: rule 202 has to say *"print six fields, never the payload"* precisely because the response smuggles price, market cap, PE and the analyst target into a **pre-lock** call.

- **Shares** → `dei:EntityCommonStockSharesOutstanding`. **`envelope.py` has always read them there, so two parts of the system were already disagreeing about where shares come from.**
- **Fiscal calendar** → companyfacts, as filed. *The fiscal-calendar defect family that cost a +2.89% anchor error in v38.1 came from inferring the calendar rather than reading it.*
- **Beta** → our own regression on the 10-year series. **This one is a CHOICE, not a relocation** — a regression we run is not a vendor's 5-year monthly beta — so it is labelled one, and the vendor beta prints beside ours for one release before the delta is spent.

**Current close** moves off `GLOBAL_QUOTE` to Polygon, verified against two independent feeds on GWW: Polygon **$1,306.30** = `COMPOSIO_SEARCH_FINANCE` **$1,306.30** = the acceptance pair's close, to the cent.

**Result: a route-(c) F1 run costs 3 Alpha Vantage calls against 5 — eight names a day instead of five.** `EARNINGS_CALENDAR` is one bulk call amortised across the whole market, and `estimate_revisions` costs nothing extra because rule 200b already makes that call.

*The test caught five pins whose stated reason was "same" or "unchanged". Those are not reviewable reasons; they were written out properly rather than the check being loosened.*


## v44 — 2026-08-30 · The gate had the defect it was built to catch

**v43 shipped a consistency gate that was not looking at the thing being shipped, and it printed PASS.**

It resolved the release root to the directory containing its own source file. One wrong root, three wrong answers:

| | what v43 printed | what was actually true |
|---|---|---|
| **C5** | `PASS 9 mandated calls` | it imported them from **the developer's working copy** — Python puts a script's own directory on `sys.path[0]`. **It would have passed against a package containing zero modules.** |
| **C6** | `PASS 8 source modules; orphaned: none` | it globbed a `pipeline/` directory that did not exist under that root, got an empty set, and passed because **an empty set has no orphans**. Eight `scripts/` modules checked; **none of the eight `pipeline/` ones.** |
| **C4** | `FAIL 7 modules missing` | all seven were **in the package**. A false alarm from the same wrong root. |

**Two of seven checks passed vacuously and the printed verdict gave no hint that any denominator was zero.** A gate that cannot distinguish *"I checked and found nothing wrong"* from *"I checked nothing"* is not a gate.

### Rule 219 — the release gate, which is rule 217's shape applied to the rulebook

217: a published number reproduces from **that run's own `inputs.json`**. 217b: a primitive comes from **the shipped layer**. **219: a release is verified against THAT RELEASE'S OWN PACKAGE**, extracted to a temp directory. The artifact under test and the artifact shipped are the same bytes by construction.

- **C0, the vacuity guard** — every check declares what it examined against a floor; a check below its floor **FAILS**. This is the check that catches the gate itself.
- **C5** now imports in a subprocess with an explicit minimal `sys.path` and **asserts the import resolved inside the package**.
- **C8** — every packaged file matches the working tree byte-for-byte, so a stale zip cannot pass by describing itself.
- **`scripts/release.sh` is the only sanctioned way to build.** It runs the four suites, builds, gates the built artifact, and **deletes it if the gate fails**. A failed gate leaves nothing to ship. *It proved itself twice during this release: once on a `grep -oE '^\>'` where `\>` is GNU ERE's word-boundary anchor and never matched the header, and once on rule 219's own documentation table, which quoted the deleted `R²` token as an example and tripped C3. Both aborted the build. The second was reworded rather than excused — widening the excusal list to accommodate my own prose is how C3 would have died.*
- The working tree is unified: `pipeline/` now sits **inside** it rather than beside it, which is what let the root be wrong in two directions at once.

**Re-run against v43's package with the corrected gate, the document layer was clean all along** — C1 across seven changed rules, C2, C3 over twelve documents, C4 fifteen named modules all present, C6 eighteen source modules and eleven fixtures. **v43's substantive answer was right; its proof was not.**

### Rule 217c — the `c` half-score was a concession to absence, not a licence

Rule 200 halves route (c)'s receptivity axis because three inputs had no admissible public source. **They now have one, and `pipeline/receptivity.py` (26/26) makes the calls mandatory.**

| struck input | source | status |
|---|---|---|
| estimate revisions | **`EARNINGS_ESTIMATES` — already mandatory under 200b** | **no new key, no new call** — verified against five cached payloads |
| short interest, days-to-cover | `POLYGON_GET_SHORT_INTEREST` via Composio | **live** — verified against GWW, 24 semi-monthly periods with days-to-cover |
| five-year multiple percentile | `COMPOSIO_SEARCH_FINANCE` | **live, no authentication** — verified against GWW, 261 weekly closes |

**STRUCK INPUT #1 WAS ALREADY CLOSED AND NOBODY NOTICED.** `EARNINGS_ESTIMATES` carries `eps_estimate_revision_up_trailing_30_days`, `..._down_...` and `eps_estimate_average_30_days_ago`. **Rule 200b has made that call mandatory on route (c) since v39 and `consensus.py` has cached the payload since v38**, so the revision counts have been sitting in the consensus cache of every route-(c) run this project has done, while rule 200 halved `c` for want of a source. *The lesson is not "read the vendor docs". It is that an input declared unavailable was never re-tested against a data layer that had since been built. A struck input needs an expiry date, not a permanent entry.* Twelve Data was connected and probed: **`/eps_revisions` and `/eps_trend` both `403` below its `ultra` plan**, so it is recorded as the richer paid alternative and not the default. The connection is live and costs nothing to keep.

**And the row is selected by date, never by position.** The vendor returns its two `fiscal year` rows in **descending** date order, so position 0 is **next** year: reading it as current gives GOOGL breadth **+0.47** where the current-year row says **+1.00** (47 up, 0 down). *Select-then-verify in one line — identify the row by a property of the row, not by where it sits in a list.* Zero revisions is a real reading rather than a missing one, but only above a coverage floor; below three analysts it raises. The instrument discriminates on the cached names: JBHT **+1.00**, GOOGL **+1.00**, COST **0.00**, ROL **−0.78**, WSO **−1.00**.

**Every route-(c) run this project has produced carried the half-score, so no acceptance pair has yet scored `c` at full weight.**

Two design points the module enforces rather than remembers. **The price-blind wall is in the plan:** `COMPOSIO_SEARCH_FINANCE` returns a price, so `plan(ticker, phase="pre_lock")` does not emit that call at all — *`envelope.py` met the same problem and solved it by returning no level; here the level is the answer, so the gate is the phase instead.* And **the reading is labelled for what it is:** the free feed carries a price series, not a multiple series, and the two coincide only if earnings were flat, so `read_multiple_percentile` returns `basis = "PRICE percentile"` and the run must supply an EPS series or name the substitution. *An unlabelled price percentile presented as a multiple percentile is "asserting below your resolution" — the error that has already cost this project three fixes.*

**The division of labour is the point.** A pipeline module cannot call an MCP tool, and that is the correct seam, not a limitation: the runner **fetches** (one named call, arguments fixed by the module's own table) and the module **decides** (percentile, breadth, days-to-cover, the `c` contribution). Nothing about the reading is left to the caller's discretion — which is what 217b requires and what the MUSA legs did not do.

*Two of my own calibration errors this release, both caught by the fixtures: a `>=3 prior periods` guard that conflated "compute a delta" with "establish a trend" and returned `None` on the two-period case, and a test asserting a 4-dp published value against unrounded `5/9` at `1e-9`. The second was a test defect, not a code defect, and is recorded as such.*


## v39 — 2026-08-30 · v38.2 FAILED its acceptance test on MUSA — and failed differently

**F1 = 4.8 against F1 = 2.5. Eighteen of twenty-six pre-registered tolerances breached. The verdict is FAIL and it is not close.**

**The species changed.** v33 failed on a cap-flattened equality, v34 on a floor-flattened one, v36 on a boundary-flattened one — three manufactured convergences, each hiding a disagreement underneath a matching headline. **This pair manufactured nothing. The legs disagreed out loud, at the top of the page.** By the §7 override that is a better failure than the three before it: the score stopped lying about the inputs.

**Two layers held completely.** Rule 217 for the third consecutive pair — every published number on both legs reproduced *exactly* when `f1_engine.run()` was re-run on that leg's own `inputs.json`. And the **fact layer was exact on both legs on every primitive the orchestrator re-derived from EDGAR**: diluted shares 18.494m, close $503.19, TTM revenue $21,479.0m, TTM EBIT $921.4m, TTM CFO $985.3m, TTM capex $443.8m, SBC $27.8m, finance-lease principal $13.0m, debt $2,186.1m, cash $175.4m, book equity $782.7m/$646.1m, the dividend enumeration ($1.30, with the Q3-26 ex-date out by six days), the drawdown analogue $399.77, the rule-206 dispersion 35.771%. Price, shares, dividends, beta (0.63 both), WACC (8.6bp apart), `c`, `own_trough` and `pct75` all landed inside tolerance. **Every one of the eighteen breaches is judgment surface.**

**THE DOMINANT DIVERGENCE WAS ONE NEITHER LEG NAMED.** Group 2 came back 89% apart — $586.34 against $310.45 — on starting returns only 10% apart. The whole gap is the **capital path**: one leg compounded book equity by `capex − D&A` per `valuation.md` §8, the other held book flat and never cited the clause. Worth **±2.7 to −3.7 of F1**, more than every other fork combined. Both legs' gap registers (15 items and 18 items) list the Group-2 *scenario* silence and the ROE *denominator* silence. **Neither lists the capital path.** A silence that neither of two careful readers can see is the most dangerous kind there is — and it was reachable only through the third channel, which is why that channel is not optional.

**And the §8-conformant answer is the economically incoherent one.** Holding ROE flat at 86% while book compounds ~30%/yr makes net income compound ~4.6× in ten years — while the *same run's* Group 1 sits in 218(ii)'s mean-reverting giveback corridor, against management's own 2026–2030 plan (8-K 2026-03-02) putting FY2030 EBIT **below** the trailing twelve months. §8's payout specification is a **fade-model** fix; 218(iii-c) forbids the fade; the profile silently combined them. **v39 pins the capital base FLAT on this profile** and says why.

### The other eleven fixes

| | |
|---|---|
| **197** | The TTM fallback replaces **the forecaster only** — every guided bridge line stays guided, capex above all; new stamp **`TTM·BRIDGED`**. The legs split $419.3m against $500.7m, 19.4%, *both stamped `TTM`*. And 197 defines `TTM` as "no guided metric exists", so an anchor with guided capex inside it was never a `TTM` anchor at all |
| **197** | "The guide record" is enumerated from **first-issuance releases**; absence must be **evidenced by naming accessions**. One leg checked five mid-year 8-Ks, correctly found no mid-year outlook, and concluded `n = 0` — while **seven consecutive February releases FY2020–FY2026** each carry the identical construction. Its whole branch analysis rested on that |
| **40c** | The full-scale cut takes **rule 210's episode**; the trough episode and the cut episode are unrelated objects. One leg inferred a linkage that was never in the rule, took the 0.10 floor, and used a qualifying episode *on the same page* for the analogue. **+0.8 of F1** |
| **40c** | Route (c)'s forward multiple uses **the denominator known at each observation date**. A realized-forward denominator is hindsight: on MUSA it manufactured a trough of 5.77–6.01× against a 15.4× median, dated September 2021 and divided by the FY2022 fuel-margin record — **a bear horizon price of $62–100 on a $503 stock**. Both legs flagged it; both correctly refused to override it |
| **200b** | The consensus call is **mandatory on route (c)**. One leg ran the whole analysis at `Alpha Vantage: 0/25` and recorded a scoring row as non-scoreable *because it had no consensus source*, while reading the rule that says route (c) now carries one |
| **200c** | Rule 208's ledger is an **E-side object**; Q's non-execution never empties it. One leg refused a bear→base move because "a cleared maturity wall is a Factor-Q object" — **rule 208's own worked example is a cleared maturity wall**, and the evidence checked out in the filings. **1.5 points of F1** |
| **218(i-b)** | Year-1 revenue must **reconcile to filed year-to-date actuals**. One leg's year-1 implied **H2 down 15.4%** against actual, on a path it described as 3% volume growth with flat prices, while $11.6bn of H1 revenue was already on file. Accounts for essentially the whole 8.1% Group-1 gap |
| **218(iii-c-3)** | Group-2 bear/bull take the 206 dispersion — read literally the three cells were **identical**. Both legs spotted it and both invented the same repair |
| **202c-basis** | The >3× trigger is computed on the **reported share count**. 2.987× (no fire) against 4.274× (fires) — **F1 4.8 against 1.7. One unnamed word was carrying 3.1 points of score** |
| **213** | Defect row 4 attaches only to a group that **consumes** the anchor. *Recorded, not fixed: 213's list mixes group-level tests with run-level ones and will keep producing unattributable defects until it is separated* |
| **§3b** | The envelope test runs **at Phase 0, in code, as PASS/FAIL, never as a level** |

### The engine fix — rule 209's BOTH RAILS was half-implemented

`run()` replaced the bear **intrinsic** rail on an adequacy failure and never the bear **horizon** rail, silently scoring one rebuilt and one not — and the holding-period leg the horizon rail feeds is **60% of E, the larger channel**. **Both legs found this independently and neither could act on it.** It now applies the analogue cap where the binding reference is a value object, and **RAISES** where it is a price object rather than scoring a half-rebuild. Leg A's own inputs now raise on it; leg B's cap correctly does not bind.

### The envelope, and what this pair can and cannot certify

MUSA's market capitalisation is **$9.31bn — below the stated ≥$10bn envelope** — and it was **$10.50bn four sessions earlier**. Only one leg disclosed it. The structural problem is worse than the number: **market capitalisation is a post-lock quantity on route (c), so a run cannot check its own envelope before committing to it.** **This pair's evidence is out-of-envelope and cannot certify or de-certify anything for the universe the skill claims.** The clean-name ladder selected a name that crossed out of the envelope during the week of its own test, and nothing in the ladder or the corpus probe checks market cap.

### What is still not accounted for

Repairing the four attributable defects converges the legs from 4.8/2.5 to **6.0/5.2** — on one admissible Group-2 capital path. On the other, the same repairs give **3.2/2.5**. **The pair agrees to ~0.7 of F1 either way, and the rulebook does not choose the level, which sits anywhere between 2.5 and 6.0.** That is not a dispersion problem; it is a specification problem, and v39's 218(iii-c-2) is the choice being made rather than a gap being closed. Two further items no rule can fix: one leg's guide-record error was a research failure with the right documents one accession away, and the other ran without a consensus source its own rulebook told it to use.

**Standing order on a FAIL: diff the inputs, write the fixes, spend nothing further. CASY is NOT spent. The next pair runs on v39, and only after the envelope test exists.**
## v38.2 — 2026-08-30 · tabletop pair #3, the first blind construction test against v38's new rules

**Two blind analysts, the rulebook alone, no company and no data, eleven construction questions. They split on three, agreed-without-a-rule on one, and independently flagged two gaps neither could answer. Minutes, and no name spent.** All six are fixed below. *Prior tabletop pairs found 6 defects inside 20 hand-drafted reviewed fixes — 30%. This one found 6 inside 11 questions.*

**T1 · THE PER-SHARE ACCOUNTING IDENTITY HAD NO RULE TEXT.** v38 shipped it as a single clause in a version header — no window, no tolerance, no disposition, nothing in the body of `SKILL.md` and nothing in `references/`. Asked whether an identity failure 11 years back blocks the run, **the two readers gave OPPOSITE answers**: one bounded it to 10 years by analogy with every other historical window and released; the other blocked on the strength of the header's own AOS-2015 example. Both marked LOW confidence and both wrote RULEBOOK SILENT. The code has had `IDENTITY_WINDOW_YEARS = 10` and `IDENTITY_TOL = 0.05` since v38 — **the prose simply never said what the code does.** Now stated: tolerance 5%, lookback 10 years, **in-window blocks / outside records**, untestable periods counted out rather than passed, and a tagged corporate action neither excuses nor causes a failure (a 2:1 restates all three facts together, so its signature is a ratio near 2.0 or 0.5 — a failure at 1.09 blocks on its own terms).

**T2 · THE 197c SURPRISE WINDOW: THE CODE SAID 12, THE RULEBOOK SAID 8, AND THE CODE'S COMMENT CLAIMED THEY MATCHED.** `BIAS_WINDOW = 12  # matching rule 197's capped guide lookback`. Rule C3 caps the window at **8 quarterly / 4 annual**, for a stated reason — *so it cannot pool regimes* — and 197c says "same capped window". **Both blind readers independently read 8 out of the rulebook.** Corrected to 8, and it is not cosmetic: **on JBHT the measured surprise bias moves from −0.18% (inside its resolution floor, not asserted) to +5.63% (asserted) — a 5.8% swing in the year-1 anchor**, because 2024's three consecutive misses were being pooled with the 2025-26 beat run, which is exactly the regime pooling C3's cap exists to prevent. Note the resolution floor does **not** improve with a longer window — it is tick/scale, not a standard error — so a wider window buys nothing and costs regime purity. Pinned as **V8**.

**T3 · A V1 GAP INSIDE 10% WAS BEING READ AS LICENCE TO SKIP V7.** On a 6% annual-vs-quarterly gap one reader stopped at V1 and passed; the other propagated — the annual field tracks the `actual+est` construction to 0.18–0.80%, so a 6% V1 gap implies roughly a 6% construction gap, which is outside V7's 5% gate — and raised. **Two readers, one rulebook, opposite dispositions on the same number.** Now stated: both are evaluated on every name, always, and V7's gate is the tighter one.

**T4 · THE CONSENSUS ANCHOR IS AN EPS OBJECT AND THE BRIDGE CONSUMES OWNER EARNINGS.** Both readers flagged this independently and neither could answer it: 197c specified the forecaster and never specified the conversion, so the rule described how to obtain a number and not what to do with it. Now: **it crosses the SAME bridge the guided anchor uses, line for line, with any deviation printed.** A separate bridge for non-guiders would reintroduce the silent structural difference 197c was written to remove.

**T5 · THE NEARLY-CLOSED YEAR CROSS-REFERENCED A RULE THAT DOES NOT EXIST.** v38.1 said the clause "must be resolved the same way rule 197 treats a nearly-closed year for GUIDERS" — **and rule 197 contains no nearly-closed treatment at all**, so it pointed at nothing. The readers split accordingly: one fell back to TTM, the other refused to anchor; on the guider branch neither could cite anything. Now symmetric: **the 90-day floor applies to guiders and non-guiders alike, and where it fires the anchor falls back to TTM with provenance stamped `TTM`** — rule 197's own named fallback in every other case where the forecaster is unusable. **The run degrades, stated; it does not stop.**

**T6 · AGREEMENT REACHED ON NO RULE.** On a tagged 2:1 with the identity failing at 1.09, both readers blocked — and both cited the version header, both marked LOW confidence, and both wrote *"a second reader could equally say the opposite."* **A convergent answer resting on no rule is not a passing answer**; it is the input-level form of the same failure the §7 override catches at the score level. Closed by T1's rule text.

**Also in this release — the regression and shape evidence behind the v38.1 fix.** The full 34-name corpus was re-probed under the fixed code: **16/16 previously-clean names still clean, zero regressions, 20/34 zero-raise** (JBHT, PG, TMUS and WSO newly clean). A separate **shape-targeted batch of 10 non-December filers** — several on 52/53-week calendars whose fiscal year end moves between calendar months, including ADBE — produced **zero fiscal-calendar raises**, which is the evidence that V6's modal-month rule generalises rather than merely fitting COST.

**State:** `pipeline/test_consensus.py` **37/37** (V8 added), `pipeline/test_identity.py` **26/26**, corpus **20/34 zero-raise**.

## v38.1 — 2026-08-30 · the fiscal-calendar fix, from the 197c consensus backfill

**A routine 8-call cache backfill exposed four defects, three of which could ship a wrong number under a passing check.** The trigger was simply feeding 197c four names it had never actually held the data for. Every name that had ever exercised the non-guider path end to end was a **December filer with a compact, forward-only estimate payload**. WSO, COST, GOOGL and JBHT are not, and three assumptions broke at once.

**THE FISCAL YEAR WAS ASSUMED TO BE THE CALENDAR YEAR.** Every quarter-to-year grouping in `pipeline/consensus.py` keyed on `date[:4]`. Correct for a December filer, wrong for everyone else, and silent. On COST (FY ends 31 August) the year-1 anchor summed **FY27-Q1 with FY26-Q2/Q3/Q4** — `['2026-02-28','2026-05-31','2026-08-31','2026-11-30'] → 20.8981` against the correct `['2025-11-30',…,'2026-08-31'] → 20.3104`, a **+2.89% error**. **It survived because the wrong set passes the annual cross-check** at 1.47% against the vendor's 20.5905, well inside the 10% tolerance — a verified stamp on a wrong number, the same species as the three failed acceptance tests. The same assumption blinded V3: COST's newest annual row (2026-05-31 = 14.36) is a three-quarter YTD partial that V3 could not see, because one of its three quarters falls in calendar 2025. **New: `fy_end_month()` takes the MODE across the filer's annual rows** — the mode, not the newest row, precisely because the newest row is the one most likely to be the stub — **`fy_containing()` maps any date to the fiscal year that contains it, and the four selected quarters are verified to span 240–300 days** so a missing quarter raises instead of quietly shortening the year.

**ONE CODE, TWO ROOT CAUSES — the first of the three over-coarse codes on the carry list, closed.** With the calendar fix in, V3 also fired on COST FY2020/2017/2016. Those are fiscal year ends, not stubs: **the vendor is missing a quarter in each and reported the short sum as the full year** (FY2020 → 6.92 against a true ~9.02). Split into `annual.ytd_stub` (period ends before the FY end) and `annual.quarter_missing` (period IS the FY end, but a quarter is absent from the record). Only the second says anything about the record the bias term is measured on, and 197c now raises on it.

**V7 — THE YEAR-1 ANCHOR HAS TWO DEFENSIBLE CONSTRUCTIONS AND THEY CAN DISAGREE BY 73%.** By anchoring time some of year 1 has reported and the vendor does not backfill a reported quarter's estimate row with the actual, leaving `est-only` (one basis, stale) and `actual+est` (current, mixed basis):

| | est-only | actual+est | gap | vendor annual |
|---|---|---|---|---|
| GOOGL | 11.9080 | 20.5669 | **72.7%** | 20.6043 |
| COST | 20.3104 | 20.9248 | 3.0% | 20.5905 |
| JBHT | 7.6174 | 7.8399 | 2.9% | 7.8250 |
| WSO | 12.1431 | 11.9414 | 1.7% | 12.1872 |
| ROL | 1.1974 | 1.1807 | 1.4% | 1.1713 |

Four names: immaterial. GOOGL: **1.7×**. The cause is **verified, not inferred** — Alpha Vantage's GOOGL `reportedEPS` equals `us-gaap:EarningsPerShareDiluted` from the filings digit for digit (2.81 / 2.31 / 2.87 / 5.11 / 9.11 for 2025-03-31…2026-06-30) while `estimatedEPS` is adjusted consensus, so the +102% and +216% "surprises" are GAAP-only gains. V7 raises above 5% — **not because either construction is wrong, but because the data does not choose, and an arbitrary choice is manufactured convergence by another route.**

**AND V7 CORRECTS V1's DIAGNOSIS.** V1 fires on GOOGL too and blames the annual field. But the annual field tracks `actual+est` to **0.18% on GOOGL, 0.19% on JBHT, 0.80% on ROL** — it is rebuilt from actuals plus forward estimates, so it is the est-only sum that is stale. **V1 was reading the right disagreement off the wrong pair of numbers.** V7 now runs first. *v38's handoff predicted "GOOGL will RAISE on V1 — that is the verification working." Half right: GOOGL should raise, but not for the reason V1 gave.*

**THE ANCHOR COULD BE BUILT FROM 2017.** `anchor_from_quarters(fy_label=None)` took `sorted(qs)[:4]` — the four **oldest** rows in the payload. Invisible on ROL's forward-only cache; WSO, COST, GOOGL and JBHT all reach back to 2017. With more than four quarters and no selector it now **refuses rather than guesses**.

**V5 — CACHE-WRITE INTEGRITY.** Every payload in this backfill crossed from an MCP response into the cache by hand, so the boundary needed a guard that does not trust the transcriber. The feed prints four facts per quarter and two are derivable from the other two; `store()` refuses any EARNINGS payload failing that identity. **Tolerance derived from each row's printed decimals at half a tick per field, not a full one** — the fixture caught the full-tick version waving through a tamper exactly the size of the coarsest field's last digit, which is lesson 3 (*never assert below your resolution*) biting a third time. **0 failures across 188 real vendor rows; a one-digit tamper in either derived field is caught.**

**THE PACKAGING DEFECT.** v38 shipped a rulebook describing four mandatory verifications and **none of the code that runs them** — `pipeline/` and `harvest/` existed only as loose files beside the skill. They now ship inside it, and **every hardcoded `/home/claude/...` path in `primitives.py`, `interventions.py` and `probe6.py` is resolved from the package's own location** with an env override, so the package runs wherever it is unzipped. *This is v37's C1 one layer up: `edgar.py` hardcoded `/home/claude/_edgar` and the conformance gate printed `*** FAIL — STOP THE RUN ***` for a filesystem permission on the owner's own VM.*

**NEW RULE, OPEN — the nearly-closed fiscal year.** Year 1 is the first fiscal year ending on or after the analysis date; **where fewer than 90 days remain in it, 197c raises `consensus.fy_nearly_closed` rather than anchoring.** Rolling forward is not available (the vendor publishes ~2 quarters ahead) and the annual-field growth ratio needs both years corroborated by their own quarters. **~25% of any universe sits inside 90 days of its fiscal year end at any moment. This must be resolved the same way rule 197 treats a nearly-closed year for GUIDERS**, or the two branches diverge on names that differ only in whether the company guides.

**State:** `pipeline/test_consensus.py` **33/33** (was 11/11 — 22 new assertions, every finding above pinned), `pipeline/test_identity.py` **26/26** unchanged, corpus **18/30 zero-raise** (was 16/30; WSO and JBHT now clean). **Two calibrations stated as thin:** V7's 5% tolerance (n=5) and the 90-day floor (half the horizon, principled not measured); both are returned on every run so they can be re-fitted from logs.

## v37 — 2026-08-30 · entry #13's C1–C20, from the POOL twin route-(c) pair

**v36 FAILED its acceptance test (run-log entry #13, `v36-acceptance-POOL-2026-08-30.md`) and it failed for a NEW reason.** v33 failed because the rule-206 cap flattened two runs disagreeing 14.3% on base value; v34 failed because the anchor-table floor flattened two runs disagreeing 77.7% on the EPV. Both were arithmetic-specified-in-prose. **Every one of those is now gone**: on the POOL pair the EPV floors agreed to 0.94%, the 206 dispersion estimator to three decimals, the drawdown analogue to the cent, ω was a constant instead of a habit, and — the thing rule 217 exists for — **every published number on both legs reproduced exactly when the orchestrator re-ran `f1_engine.run()` on that leg's own `inputs.json`.** The failure moved up a layer, which is what v36 was built to do.

**What split was the judgment surface rule 218 claimed to have reduced to four judgments. The honest count on POOL was twelve.** Locked bases 8.5% apart, bulls 15.7%, group weights 60/40 against 55/45, corridor midpoints not exact, year-1 anchors 3.0% apart — over a headline of F1 3.0 vs 3.1.

**C2 — the headline, and a third species of manufactured convergence.** `T_ASYM`'s lowest band edge was 0.5 and the branch test was `bear < price < bull`, so every locked bull in `(price, price + 0.5×(price−bear)]` scored **0 at a 15% weight** while a bull one cent *below* price went `n/m` and recovered `E ÷ 0.85`. **F1 was discontinuous and non-monotone in the locked bull: $188.16 → 3.0, $187.20 → 3.5.** The dead zone on POOL was $188.07–$209.67, 11.5% of price wide; the two legs landed on opposite sides of it and the artefact cancelled most of a real base-value gap. One leg found it in-run, twice, and refused to exploit it. **New rule 209b**: `n/m` is reserved for `price ≤ bear`; above the bull the asymmetry is DEFINED and scored near zero on a `T_ASYM` continuous through the origin. **Two new gate limbs** — a 12-point monotonicity sweep and a boundary-continuity test that catches a revert of the branch condition rather than the table. **Engine control re-pinned:** WDC's asymmetry status moves `n/m` → defined-above-bull; **every published WDC number is unchanged** (both PW legs sit on their table floors, so E = 0 either way). Re-scored under 209b the POOL pair reads **3.0 vs 2.7** against the published 3.0 vs 3.1 — the verdict does not change, the headline stops hiding the disagreement.

**C3 — rule 197's "the last 8 guides" was three measurements.** 4 distinct annual guides (mean −8.481%) · 8 quarterly re-issuances spanning 2 fiscal years (−5.740%) · **the literal reading, 8 distinct annual guides back to FY2018, which neither leg computed: +9.712%, 27.8pp dispersion, five positive against three negative — no stable sign**, which fires the rule's own disqualification clause, whose fallback ("latest quarter annualised") gives $20.68 against a $10.81 guide on an issuer that books a third of its year in Q2. Now: **one observation per guided period at first issuance; window capped at 8 quarterly / 4 annual so it cannot pool regimes; vintage matched or the mismatch stated; the disqualification fallback is TTM, and every quarter-annualised construction is prohibited for a seasonal issuer** (any quarter above 1.5× or below 0.5× of an even share), with the seasonality test printed.

**C4/C5/C6/C7 — rule 218 gains four pins.** **Terminal `g` and terminal ROIC** were unpinned and were the largest disperser in the pair (3.0%/14.0% vs 2.5%/15.0%, ~12% of terminal value, most of a 10.9% Group-1 gap) — now `g` = min(10-yr nominal revenue CAGR, rf − 200bp) and ROIC = the trailing 5-yr mean capped at the window's high, each with a one-step ladder. **The Group-2 return path** was unnamed — one leg faded ROE explicitly *and* applied ω, the other applied ω alone, which was the whole 13.0% Group-2 gap pointing the opposite way — now the trailing TTM return, no explicit fade, ω once. **"Trailing-year demonstrated margin"** did not say fiscal year or TTM (10.969% vs 10.757%, and **neither leg flagged it**) — now TTM, with the fiscal-year figure printed beside it. **218(ii)'s giveback parenthetical was still wrong after tabletop-1's T4** — POOL reached the giveback branch through *no ceiling disclosed*, where the trailing actual is the corridor FLOOR, so the parenthetical would have set bull = bear; both legs flagged it and both repaired it identically. Now `bear = min(endpoints)`, `bull = max(endpoints)`, parenthetical deleted. **The four-judgment claim is re-labelled as a claim under test, not a fact.**

**C8/C13/C14/C20/C1 — five silent failures and an environment trap.** **C8** `sensitivities['market_implied_bear']` passed the MIB through `bear_iv_override`, which `run()` applies only when adequacy FAILS — so on every name whose bear stands the mandatory "score at the market-implied bear, whether or not it bound" print silently returned the base row. Both legs found it and both printed the number twice. Now substituted unconditionally. **C13** `xbrl.coverage()` reported `resolved 10/10` while returning POOL's `cash` tag whose last fact is 2019-09-30; one leg caught it and re-sourced, the other printed the same span and did not. Concepts staler than `STALE_DAYS` (400) against the filer's own latest reported period are now counted OUT of `resolved` and listed. **C14** `edgar.exhibit_text` returned `None` on a non-match — indistinguishable from "no text" — and a widened pattern silently yields `R1.htm` cover XBRL; it now raises and names the files it saw, and `xer` joins the default pattern (POOL's release naming). **C20** `sensitivities()` emitted beta-band rows only if `band_locked_cells` happened to be present, and one leg produced its band outside the engine, which under 217(ii) is engine-owned; it now raises. **C1** `edgar.py` hardcoded `/home/claude/_edgar` and `makedirs`'d it at import, so on any host where that path is unwritable the gate printed `*** FAIL — STOP THE RUN ***` for a filesystem permission — found on the owner's own workspace VM, pre-dispatch. The cache defaults to the system temp dir, and the gate gains a **SKIP** status so an environment failure is legible instead of fatal.

**C9/C10/C11/C12/C15/C16/C17/C18/C19 — nine constructions named.** **C9** "each relevered per 202b" is unsatisfiable for a Fama-French portfolio (levered, no published D/E) — take FF as published, relever only sources that publish an unlevered beta. **C10** the reverse-DCF rate is solved on the **locked blend**, with the single-DCF r\* printed as a diagnostic and the Δr stated (the legs' MIBs were 9.7% apart). **C11** the DCF's time origin is pinned the way 211b pinned the floor's compounding — `rev0` = the last completed fiscal year, year 1 = the guided year, valued at that year-end and rolled to the analysis date, no stub in `net_cash`. **C12** §11's unattended EDGAR user-agent carried no contact address and `www.sec.gov` answers a UA without one with **HTTP 403**; `data.sec.gov` accepts it, which is why four route-(c) runs never noticed. One leg spent **21 Firecrawl credits against a 3–4 budget** routing around it. The convention now carries the address and **Phase 0 preflights one `www.sec.gov` path**. **C15** "the Monte Carlo diagnostic, one chart + one line" contradicted the Required Tables rule's *no charts* outright; both legs flagged it. Chart deleted. **C16** the dividend window's boundary test is the **ex-date** and the count is **enumerated** — the legs split $2.60 against $1.30 and the enumerating leg was right (POOL's Q1 record date is mid-MARCH, so one dividend falls inside the window, not two). **C17** rule 213: one defect licenses exactly one 5pp increment, severity never compels a second, and a defect is cited only against the group that exhibits it. **C18** 40c's qualifying episode may be **open**, unlike rule 210's analogue, and the reason is stated. **C19** `mc()`'s basis is the locked blend; a single-method run prints a mandatory mismatch line naming the method and the direction.

**And one thing recorded but NOT changed:** `T_HOLD` and `T_INT` carry the same step shape at their bottom edges (`(−0.10, 0), (−0.10+1e-9, 2)`). That is the F7-floor pathology, and it is **disclosed** rather than fixed — the floor prints raw PW figures beside the floored subscore. Re-calibrating the two return tables is a larger decision than this release; it is named here so the next reader does not think it was missed.

**Standing order unchanged and one addition made permanent: the orchestrator's THIRD-OPINION PASS.** A twin pair measures dispersion, not correctness — two legs are two draws from one model on one text, so their errors are correlated and invisible to a diff. Tabletop-1 converged 32/32 and still yielded four defects, one reachable only that way; the POOL pair yielded four more through the same channel, including the one that decided the verdict. The orchestrator now verifies each leg's `inputs.json` against primary sources, re-runs the engine on each leg's own inputs, grades both against its own reading, and reads both papers in full.

**Tabletop pair #2 — run on the v37 draft before packaging, 2026-08-30: 44 of 46 answers converged; SIX defects found and fixed.** One true divergence (**T9** — quiz Q31's "the three-step test order" collided with rule 209b's new pre-score check, and the two agents answered the two different three-step objects; an instrument defect, and the question is rewritten). Five convergent flags, invisible to the diff by construction: **T5** the C3 vintage clause was **dead text** — the same-position subset is definitionally empty for an annual guider whose first issuances all fall in one month, because the observation-unit clause excludes the re-issuances the subset needs; re-issuances are now admissible as vintage evidence though still excluded from the bias record. **T6** the C3 seasonality trigger **did not fire on the case that produced it** — both agents computed POOL's Q2 at 1.36× of an even share against a 1.5× threshold; the test now runs on the **guided metric** rather than revenue (POOL's quarterly EBIT reads 1.88× / 0.32×) at 1.4×/0.6×. **T7** cadence-E's precondition read "only the first in-window declaration exists yet", so on a name where **none** has been declared the clause did not apply and a strict reading carried zero — which is POOL, whose last declaration went ex before the window opened; it now covers every undeclared in-window dividend. **T8** rule 40's bull row, where the cap computes below the base exit: `exit_multiples()` **raises**, and one agent inferred `bull = hold-current` from the WDC precedent while the other inferred `bull ≥ base` — the engine's refusal is now stated in the prose so a leg does not discover it by exception. **T10** — *and this one is the reason the instrument exists*: **C19's `mc()` basis and C15's chart deletion landed in `memo.md` and `SKILL.md` and NOT in `valuation.md`**, which still read "the most suitable locked method… normally the DCF" and "one chart + one line". That is the `mc()` / cadence-E defect class **committed inside the release that was written to fix it**, caught by the third-opinion channel one round after C19 was drafted. Both agents ran the tree's own engine to settle numeric questions, which is rule 217 working as designed.

**Protocol change carried into `references/tabletop.md`: RE-ASK EVERY QUESTION BEHIND A WORDING FIX.** Tabletop-1's T4 rewrote 218(ii)'s giveback clause and the question that produced it was never re-asked; the new wording was still wrong for a case neither agent had raised, and it cost a live pair to find (C7). A fix written in response to a quiz answer is not verified until the same question is answered again against the changed text. The quiz is now 46 questions — Q33–Q46 are one per POOL-pair defect.

**Conformance gate: 16 checks (12 engine controls).** POOL is spent; the ladder is **MUSA → CASY**, SPOT last.

Delivery-layer rebuild driven by the skill's owner reading a live memo (ADBE, 2026-08-24) and marking what earned its place. Built ON TOP of v16's operations build — the run log, the run-log template and the three connector-free scripts (`drawdowns.py`, `edgar.py`, `macro.py`) are kept unchanged. **No analytical requirement is relaxed below:** every pass, table and check still runs in full and still feeds the scores; the changes govern what reaches the reader, plus one owner-set weight change. Preferences carry the tag *(reader preference, standing)* so later edits do not silently reverse them.

**85. Weights v3, owner-set** (SKILL.md, scoring.md §1–§8, memo.md scorecard, scripts): **Score = 0.50E + 0.10D + 0.10R + 0.10M + 0.10Q + 0.10S**; Factor 7 (governance & insider buying) removed from scoring entirely and delivered as an unscored information section, with a genuine insider exit or governance rupture escalated into the bear case and the ledger, where it moves cash flows instead of a decorative weight. Rationale, owner's: insider buying is the thinnest-evidence factor in the framework (selling has essentially none), too thin to move a decision at any defensible weight. An intermediate step the same day (E 35, D–S 12 each, I 5) is recorded because the ledger logs weight versions as methodology deltas. Consequence stated in the memo: at E = 50% the score is deliberately price- and probability-sensitive — buy price, T1 and T2 all tighten and the full exit ladder prices again (under the flat weights no price reached 4.0, leaving T2 dangling on breakers alone). `exit_targets()` defaults follow.

**86. Audit surface is never summarized away** (valuation.md §4, memo.md §4, checklist): the methods table prints bear/base/bull for **every** central method with its rate — no blank scenario cells — and a new **scenario-assumptions audit table** (per-scenario inputs: year-1 revenue and owner earnings, growth paths with CAGRs, margin paths, terminal margin/g/ROIC, capex, tax, the accounting-return group's return/fade/persistence, forward metric, exit multiple; A/G/E marked) is mandatory and exempt from all length pressure. Sensitivity flexes are written in plain words — input, flex applied, resulting change in value — never as bare percentages a reader can mistake for input levels. Bought with a real failure: the ADBE methods table shipped with bear/bull blank at method level and a "Discount rate (+17%)" column the owner correctly read as unintelligible.

**87. Delivery trims** (memo.md §4/§6, SKILL.md required tables): corporate-actions table and the ownership/campaigns section replaced by a ≤5-line **capital-allocation bullet block** (cumulative CFO and where it went — buybacks as % of CFO, acquisitions, capex, authorization vs market cap; net share-count change; one line per transaction and per leadership change); ratio table replaced by **one computed market line**; the lattice tables, the year-1 guidance-bridge table (now one audit-table row), the arsenal admissibility screen (now one italic line), the standalone peer cross-check and the flattering-mechanics section all move to the working state. Rationale in the owner's words: sections that restate what earlier sections established are space taken from what matters. The guidance bridge itself is untouched as an analytical rule — v15's CHANGELOG calls it "the highest-value rule in the document" and it remains so; only its seven-line derivation stops being printed.

**88. Structure: numbered sections, conclusions first, thesis merged** (memo.md §2/§6): every section is `## Section N — Title` behind a `---` divider so the reader can track position; the standing order runs **thesis → score → evidence chapters**; and the bear case, bull case, investment thesis and thesis-breakers merge into ONE section in four movements (chain → what is already wrong → the strongest counter, contesting the bear items **by letter** → breakers as a compact table). The four registers were re-litigating the same facts three times over; merging made the disagreement explicit instead of repetitive.

**89. Bullets over paragraphs** (SKILL.md, memo.md §6, checklist): any passage that is a list of independent points — bear items, counters, post-lock diagnostics, both adversarial cases, the bottom line and its exit ladder, capital-allocation facts — is delivered as bullets with a bolded lead-in. Continuous prose is reserved for the four **In brief** blocks and genuinely causal narrative such as the price history. Bulleting never licenses dropping the number, the cause or the consequence.

**90. Monte Carlo surfaces up front** (memo.md §5): the score section's **In brief** must carry the MC result in plain words — share of simulations below today's price, P10/median/P90. It was previously one line buried mid-valuation, and the owner could not find it.

# v16 — 2026-08-25 — The operations build (from run-log entry #1, RKT)

Built from the first agentic run under v15 (RKT, 2026-08-25): pull 22 min vs 15, lock 31 vs 30, delivery 91 vs 50. Every change below removes a measured cause of the overrun; no valuation or scoring rule moved.

**85. No API connector** (SKILL.md Phase 0, data-sources.md §1/§3/§9, research.md §1): Alpha Vantage struck from the topology — its free tier gated every full price series and rate-limited the sixth call; each input now has a certified primary-source route and a script: risk-free from the treasury.gov daily feed, ERP and industry betas from the Damodaran pages (`macro.py`), transcript from FactSet Transcripts & Slides (`transcripts-events`), insiders and 13D/13G from EDGAR (`edgar.py`), benchmark and peer prices from FactSet exports (`drawdowns.py`). Capital IQ classic transcripts are recorded as NOT a route (JS pop-ups).
**86. Certified routes only; one failure reroutes** (SKILL.md hygiene rule 10): a gate, rate limit, bounced entity switch or tooltip-opening selector reroutes at once; scripts are used as written, never re-derived in the shell.
**87. Task-status enforcement** (SKILL.md task rule): the closing `TaskUpdate` ships in the same tool batch as the finishing call; post-lock is three tasks; >15 min in progress → status line. Evidence: one post-lock task sat "in progress" for an hour on the RKT run.
**88. Receipt cadence and export mechanics** (data-sources.md §8): one folder listing at ~25 s (second at ~50 s) replaces three 10-s waits; certified coordinate table for the statements bundle and the price export at 1460×812; entity-switch verification by zoomed header before any export; DOM-text reads (Guidance, Surprise, Estimate History, Segments, Ratios, Transcripts) never exported.
**89. Capital IQ mechanics** (data-sources.md §10): search by coordinate click, companyId from the URL, sub-pages by URL, never page-text the profile (~9k tokens of index membership), Multiples via form_input + Go by coordinate + zoom.
**90. All Estimates is post-lock** (data-sources.md §3 row 5): the page header carries the consensus rating and target — the analyst-view quarantine applies.
**91. Skeleton-first memo** (SKILL.md hygiene rule 11): headings and budgets first, sections filled across several calls with a count after each; evidence: the single-pass RKT draft ran 45% over the bar.
**92. Run log** (SKILL.md new section, references/runlog-template.md): `Downloads/Claude/stock-analysis-runlog.md` read at Phase 0, appended at delivery, **retrospective every fifth entry** delivered as a proposed `.skill` revision.
**93. `exit_targets()` fixed** (scripts/valuation_model.py): the score-vs-price curve is non-monotone at the bear boundary; the bisection returned a spurious $0.24 buy price on the RKT run — replaced by a downward scan returning the highest price at which the score reaches each target, `None` where none does.
**94. Scripts added** (scripts/): `edgar.py` (submissions, R-files, exhibits, Form 4 classification with the 10b5-1 flag and adoption date, 13D/13G, peer results 8-K), `drawdowns.py` (trailing-2-yr-high episodes with the σ bar, benchmark-relative depth, recovery days, return windows, reaction cycles), `macro.py` (treasury 10-yr, Damodaran ERP and betas). All certified on the RKT data.

# v15 — 2026-08-21 — The audit-session build (register 34; rules certified 2026-08-21)

Built from register 34 (123 rules CERTIFIED). Uncertified rules ship as v14 text unchanged; 215 (FactSet connector) parked.

**71. Weights re-set** (SKILL.md, scoring.md §1–§3, memo.md scorecard): **Score = 0.40E + 0.13D** + 0.14R + 0.12M + 0.10Q + 0.08S + 0.03I — with severity removed from D, depth is carried only by E's PW legs and asymmetry denominator, so the weight followed the content; the p<25% cap's bite scales with the weight; the score ledger logs a weight-version change as a methodology delta, never a factor move. [54, 221, 66]
**72. Directional probability caps struck** (SKILL.md hard constraints): bull ≤40% and bear ≥15%/≥25% removed — extreme probabilities are caught by the evidence-per-step ledger, the symmetry sweep and the bidirectional adversarial pass; the multiplicative burden (conjunction logic), never-set-from-price, thesis-intact ≠ full-bull and continuation>repair retained. [72 amended]
**73. Phase 0 asks nothing** (SKILL.md Phase 0, data-sources.md §1/§7): fixed terminals — FactSet workstation primary + Capital IQ classic second, signed-in Chrome; topology printed in three lines (terminal device, bridge device + folders, `Downloads/Claude` connected); requisition printed as a record and the run proceeds; the only Phase-0 stop is a connection failure, named in one line; manual attach = one-time fallback with a +20-min pull allowance. [214, 222]
**74. Route-aware wall clock** (SKILL.md): the 15/30/50 marks assume the connected-folder route; fallback adds +20 min to the pull mark; delivery also reports files-in-hand → lock. [220b/c]
**75. Per-section memo budgets** (memo.md §6): first draft written to a per-section table summing to the 3,000-word bar; a section over budget is cut before the next is written — never a compression pass at the end. [220a]
**76. Alpha Vantage hard scope** (data-sources.md §3/§9): pre-lock TREASURY_YIELD, EARNINGS_CALL_TRANSCRIPT, INSIDER_TRANSACTIONS only; post-lock GLOBAL_QUOTE / TIME_SERIES_DAILY_ADJUSTED as second price source and the benchmark series; statements/overview/estimates/EARNINGS never; the 6–8-call budget counts retries. [216]
**77. Discrete-quarter cash flow via EDGAR** (data-sources.md §3 row 1, §8): the All-Statements CF is YTD (Q1 only discrete) — quarters derived by YTD subtraction from the R-file renders, tied to the annual; no second export, no vendor statements. [217, 194 amended]
**78. Benchmark series in the price pull** (data-sources.md §3): the 10-yr daily file carries the matched benchmark (QQQ Nasdaq / SPY otherwise), opened together with the stock's — the episode table's benchmark-relative column is computed, never approximated. [218]
**79. Terminal mechanics** (data-sources.md §8/§10): keyboard-first dropdowns; re-screenshot after any width change; ≥40 s (or receipt-poll confirmation) before navigating after an export — the 8–15 s wait is for page loads; Capital IQ routes only from left-menu hrefs, never composed; javascript_tool blocked and postbacks fail on classic — never retried. [219, 166/191/195/196 amended]
**80. Damodaran web-first** (data-sources.md §3 row 11, §9): industry betas from Betas.html (January vintage), implied ERP from the home page's monthly update — trailing 12-month adjusted-payout variant, dated, paired with the spot 10-yr — ctryprem.html for the country leg; folder xls only as a disclosed fallback. [197 amended]
**81. F4 rebuilt with the combination rule** (scoring.md §5): four reads scored on second differences (counting convention: the quarter before the table supplies the first comparison; <3 valid comparisons = n/m, no vote); band = majority of the three fundamental reads; a dissenting revision read or a mix/acquired/lapped decomposition moves it one step, never two, named in the evidence sentence; gates stated triggered-or-not with figures; decomposition written before placement; boundary lines — the ledger cites scenario drivers never direction, and revisions are scored once (direction F4 / mechanism F3 / unscored decomposition step F6). [78–83, 70, 97]
**82. F5 rebuilt** (scoring.md §6): ROIC = NOPAT after SBC ÷ invested capital incl. goodwill and acquired intangibles, five annual spreads printed vs WACC, one-offs normalised, tangible-capital ROIC as disclosure; basis line (measure research-based, 10/5/0 cut-offs calibration — Jan-2026 cross-section: aggregate spread ≈ +2pp, 9–10 ≈ top decile); moats must explain the measured spread, one terminal-risk pathway with first evidence; reconciliation convention — the numeric band governs, the moat read places within it, never moves it. [84, 85, 86]
**83. Exit plan on every BUY** (SKILL.md, memo.md §6/§7, scripts): two targets from the buy-price machinery — T1 = the score-5.0 price (sell half), T2 = the score-4.0 price (sell the rest), each with PW 6-mo return and asymmetry; downside exit in full on a fired breaker or observed bear evidence, no price stop-loss; gap and expiry clauses; re-entry only on a fresh ≥6.0; carry-forward gains an Exit-plan field (fifteen fields); `exit_targets()` added to the script. [223 design A]
**84. Standing principle added** (SKILL.md governing principles): *science- and research-based methods only unless otherwise stated* — practitioner syntheses and judgment labeled as such; new rules state their basis. [224]

# v14 — 2026-08-21 — The redesign build (register 23; rules certified 2026-08-18/21)

Built from register 23 (102 rules CERTIFIED). Uncertified rules ship as v13 text unchanged.

**63. F2 redesigned — severity removed** (scoring.md §3, SKILL.md, memo.md): F2 = **60% recovery + 40% time-to-decisive-evidence**, renamed **"Recovery & capital trap"**; the severity band table struck — depth enters only through F1's probability-weighted legs and the Risk Class label (plausible-downside input = the decline implied by the locked bear IV, conforming 63); the p<25% → F2 ≤ 2.5 cap and the survivability ladder unchanged (both non-severity-based); the episode machinery (qualification, classification, pool eligibility, <2 stop, classifier) intact and re-scoped to recovery base rates; "no reward for having fallen" retained. [13, 15, 19, 190 amended; 63, 12, 23 conformed]
**64. Composite scenario lattices** (SKILL.md new section, memo.md): bear and bull are probability-weighted composites over the 2ⁿ−1 combinations of ≤3 independent legs (linked knock-ons fold into their parent leg); decision-tree weighting — leg probabilities per rule 72, independence default, real dependencies as named conditional probabilities, judgment may re-weight any cell with a stated reason; lattice printed (cell, weight, value); one composite IV and one composite horizon price feed everything downstream; regime probabilities untouched. [211]
**65. Multiplicative burden re-parameterized** (SKILL.md): constant 0.75 → **0.6, leg-by-leg** — each unevidenced independent requirement ≤0.6, scenario ≤ the product of its legs, evidenced legs at their own justified probabilities. [72 amended]
**66. Minimum four central methods in two independent groups of two** (valuation.md §4, memo.md): independence tested between groups; within-group rearrangements expected; average within group, weight the group averages by stated suitability; spread gate, disagreement machinery and sensitivity-concentration override run between the group averages; the growth-free floor stays outside the four; arsenal admissibility screen printed. [207, 204]
**67. Monte Carlo post-lock diagnostic** (valuation.md Tier-2, memo.md, scripts): `mc()` draws drivers between the locked rails (clipped), correlations stated, r on the beta band; one chart + one line (P(value<price), P10/median/P90, sensitivity ranking); basis = the most suitable locked method, disclosed; divergence = consistency alarm (probabilities / Jensen gap / input error), never company information; locked values never move. [212]
**68. Backtesting mode** (NEW references/backtesting.md; SKILL.md): as-of analysis at a user-supplied T₀ — every window, vintage and expiry re-anchored; **hindsight wall** (no post-T₀ fact anywhere; ledger citations date-audited); per-source as-of playbook (dated series safe, current-state pages rerouted to ≤T₀ filings); restatement caveat; mandatory honest-limitation line; optional post-delivery evaluation stage that never edits the delivered memo. [213]
**69. Method library** (NEW scripts/valuation_model.py): generic, no ticker constants — DCF (basis switch), residual income, EPV with add-back audit, DDM, lattice(), mc(), expected-return decomposition, discount-rate build-up + beta band, bear-exit-multiple and horizon-price helpers; each run fills a per-company inputs block and calls only methods passing the gates. [203]
**70. Expected-return decomposition mandatory; discount-rate disclosure line** (valuation.md): the decomposition is a required post-lock line; beside the beta band, base value and score are also printed at the market-implied r from the reverse DCF. [205, 206]
**71. Maintenance-capex disclosure route mandatory** (SKILL.md): both owner-earnings bases wherever any evidenced route exists; route named; maintenance basis in ratio table / survivability / EPV floor / F3-F4 reads — never the locked DCF. [208]
**72. Operations: Capital IQ classic, terminal split, export discipline** (data-sources.md): §10 rewritten for classic (`capitaliq.com/CIQDotNet`, HTML reads, route table, per-company id discovery — no ticker IDs in the skill; Pro never attempted); terminal split by data shape (four FactSet bulk files + two screen reads; CapIQ HTML for single tables; Alpha Vantage for transcript/Treasury/Form 4); per-export receipt poll (10 s × ≤3, cap 90 s, no navigation before landing); bundled `Download All Statements` as the statements requisition (standardized demoted to conditional); viewport guard; expected empties incl. FactSet capital-structure → CapIQ reroute; Damodaran .xls staged from a connected folder; required-set rows 10–11 conformed to certified 126/188 (peers feed the fundamental cross-check, never the rate). [191–197]
**73. Delivery & pacing** (SKILL.md, memo.md): memo prose ≤3,000 words; file-first delivery (one file + ≤250-word chat summary); wall-clock budget stated at Phase 0 and reported at delivery; same-session reuse of reference reads; failed reads named in the evidence disclosure. [198, 199, 201, 202]

# v13 — 2026-08-17 — The certified-audit build (register rules implemented)

Built from the certified rules register (stock-analysis-handoff-and-rules-register_19.md, 81 rules CERTIFIED). Uncertified rules ship as v12 text unchanged, per certified rule 53.

**54. F2 rebuilt end to end** (scoring.md §3): F2 = 45% severity + 30% recovery + 25% time-to-decisive-evidence; severity anchor bands with knots at 0/10/…/70%; recovery = 10 × p(regained within ~6 months of trough | bear), p = matched-episode base rate → bear-cause classifier shading (−5/−10/−15pp) → p<25% → F2 ≤2.5 cap; decisive-evidence trap reading the thesis-breaker tripwires; survivability ladder v3 (worst-of-four tests on maintenance-FCF basis, IG floor, financials scope note, covenant override, caps A/B/C/D = none/8.0/5.5/3.0); 52-week-low diagnostic reported never scored; "no reward for having fallen" operative. [register 13, 15, 16, 17, 19, 20, 25, 27, 29, 190; 26 & 28(d) merged in]
**55. Episode machinery** (research.md): trailing-2-yr-high drawdown convention; dual-trigger qualification — company leg max(20%, 0.75σ), market leg benchmark-matched QQQ ≥8% (Nasdaq names) / SPY ≥5%; ≥50% dominant-segment gate; two-axis classification (estimate + origin via peer-median NTM cuts); estimate-axis-required matching; pool eligibility; context-tier light classification; co-selection hard stop. [21, 23, 25, 46]
**56. Bear-side bridge completed** (SKILL.md): bear exit ceiling min(current, warranted); floor 0.75 × own 5-yr trough with peer-tier fallback and hard stop; position-in-range formula on the EPS cut vs the full-scale cut (10–50% brackets); segment test stated at the bridge. [40–46]
**57. Discount-rate block rebuilt** (valuation.md §5): beta = 0.5 own regression + 0.5 published industry leg (peers out of the rate entirely; IQR gate, ±1 SE band and <3-peer PAUSE retired); band ±0.15 widened only for provider spread; fundamental bottom-up beta for mega-caps (index weight >~2% or mcap >3× in-window) with the post-lock implied-beta cross-check at 0.3; ERP/rf same-provider pairing rule; size buckets micro <$300M +2.0 / small $300M–$2B +1.0 / zero above, with illiquidity +3.0 as a separate ADV/float condition; vintage discipline extended to the industry table. [124–130, 188; conforming 175/177]
**58. F1 & score construction locked** (scoring.md §§1–2, SKILL.md): three-leg F1 formula and the three anchor tables confirmed; asymmetry out-of-range codified (n/m → re-examine → price>bull = 0, price≤bear = re-run bear then 10; never scored silently); three-position within-band convention; interpretation bands, 7-of-9 primitives gate, expiry, ledger, comparison mode confirmed. [8, 32, 54–66, 69]
**59. Adversarial pass bidirectional at 1.0** (SKILL.md, memo.md): argue 1.0 too high AND 1.0 too low; revise toward whichever survives; name what stands. [67; 50 merged]
**60. Risk class renamed and defined** (SKILL.md, scoring.md §10): Low / Medium / High / Speculative; worst-of-three tests (survivability class, trailing 3-yr σ at 25/40/60, plausible downside at 20/40/60) + Speculative override on no positive TTM owner earnings or <2 yrs listed; never caps the score. [63]
**61. Observables two-tier** (memo.md context): exactly three 2-point observables as the falsification commitment; unscored watch list beneath; promotion only by displacement. [68]
**62. Operations & data-sourcing** (data-sources.md, SKILL.md): per-export receipt checks; bundled statements export; set-periods-once itinerary; spinner-poll waits; cached coordinates + route table (CapIQ recon placeholder); beta sweep re-scoped to own-regression rows; terminal inventory at Phase 0; retrieval mandate (Required+Conditional by default, relevance-bound); default additional pulls; price-blind wall restated over the expansion; task list from the requisition with phase-gating and printed open tasks; two-stage delivery; long-step announcements; phase-scoped full reference reads. [9 (research), 169–187]
**63. Standing principles** (SKILL.md): simplicity preferred; independent and critical thinking encouraged. [189]
**64. Recovery/severity separation stated in the profile** (SKILL.md): ~6 months from trough; total exposure ≈ time-to-trough + 6 months. [190; 12-month reference updated everywhere]


# stock-analysis — v8 changelog

Ten amendments. Four are **reversals of invented machinery** that failed a review against textbook practice; three are **simplifications** removing instruction volume without removing reliability; three are **recalibrations** to a stated investor profile.

The v5.1 goal was run-to-run convergence. The v6 goal is different: **stop the framework producing numbers that look derived when they are judgments, and stop it penalising correct results.**

## A. Reversals — invented machinery removed

| # | Change | File(s) | Why v5.1 was wrong |
|---|---|---|---|
| 1 | **Company-specific premium menu deleted. Discount rate now built from beta** (rf + β × ERP + revenue-weighted CRP), with size premium retained only for small/micro caps where beta is unreliable. Every risk the menu priced is routed into the cash flows or scenario probabilities, and the routing table is printed | valuation.md §5, SKILL.md | The additive build-up is a *private-company* technique imported into listed-equity valuation where an observable beta exists — and the risks it priced (single-product dependence, governance, litigation, concentration) are idiosyncratic, therefore diversifiable, therefore uncompensated. Damodaran argues explicitly against it. The menu also produced a rate with no audit trail: it can land near a defensible CAPM figure by coincidence, and nothing in v5.1 would catch it when it did not |
| 2 | **Insider severity table deleted. Factor 7 cut 5% → 3%, restructured as governance-led with buying scored and selling reported only** | scoring.md §8, research.md §4 | Lakonishok & Lee; Jeng, Metrick & Zeckhauser: insider *buying* has modest predictive power, insider *selling* has essentially none — it is dominated by diversification, liquidity, tax and option-expiry mechanics. v5.1's table escalated on the size and breadth of disposals. It was not a made-up number so much as a made-up *direction* |
| 3 | **Confidence levels deleted.** Replaced by two direct disclosures — `Primitives sourced: n/9` and `Method spread: x%` — plus a fixed 0.5-point near-tie threshold | SKILL.md, scoring.md §10, memo.md | One letter collapsed two unrelated things: how complete the evidence is, and how much the analyst's own methods disagree. Those call for different responses, and the letter then *capped* results. Reporting the two inputs is strictly more information and removes a lever the analyst can rationalise. The expiry rule already handles a score produced days before a print — proximity to earnings never belonged in confidence |
| 4 | **Sub-formulas for Factors 3–7 deleted.** Replaced by anchor descriptions plus one mandatory sentence naming the evidence. **One decimal throughout** (was two) | scoring.md §§4–8, SKILL.md | `R = 0.35 × catalyst timing + 0.30 × evidence visible + 0.20 × steps + 0.15 × recognition` is unconstrained by anything external. In practice the analyst formed a view of ~6 and chose four numbers reproducing 6.05. The formula decorated the judgment rather than disciplining it, and presented a stated preference as a measured value |

## B. Structural — the growth-free method and the third method

| # | Change | File(s) | Failure it prevents |
|---|---|---|---|
| 5 | **The growth-free method is exempt from the spread gate.** Where a thesis rests on an inflection, run 2 independent central estimates *plus* the growth-free method; the gate runs between the two central estimates only. The growth-free method's outputs are the Factor 2 structural floor, one leg of the bear reconciliation, and a printed **share of base value not explained by zero-growth earning power** | valuation.md §4, memo.md | v5.1 mandated a growth-free method, then ran a spread gate against it. For any real growth company EPV lands far below a DCF *by construction* — so the gate fired on a spread the framework manufactured itself, declared "valuation not established," and capped confidence. It treated a correct result as a failure. Observed: a 122% spread on a company where EPV was doing exactly its designated job |
| 6 | **Third method required above 35% spread (was 35–60%, with >60% having no third-method requirement at all), and reframed as a *test of the disputed input*, not a tiebreaker.** Its dominant sensitivity must BE the disputed assumption, and its evidence base must be used by neither of the first two. A third method sharing a dominant input with either is inadmissible. It never averages — it moves the weighting, and the shift is stated numerically. Where no admissible third method can be sourced, the missing disclosure is named | valuation.md §4 | The >60% branch withdrew the third method precisely where disagreement was most informative. And "confirm which of the first two is more credible" is majority voting — a vote is only evidence if the voters are independent. A warranted multiple run against a DCF is the terminal-value formula rearranged; it will "confirm" the DCF by construction while feeling like triangulation. That is how sell-side triangulation gets built |

## C. Recalibration to the stated investor profile

| # | Change | File(s) | Rationale |
|---|---|---|---|
| 7 | **Horizon exit multiple re-anchored.** Base = current forward multiple **+ ⅓ × (warranted multiple − current)**, where the warranted multiple derives from the locked base value. Bear ≤ min(current, warranted). Bull ≤ max(own 5-yr 75th percentile, warranted). Earnings falling inside the horizon must be stated and the spread widened | SKILL.md | v5.1's base default held today's multiple flat, which mechanically rewards any company whose earnings are growing — **including one the memo has just called 30% overvalued**. Observed: a base horizon price of $605 against a base intrinsic value of $351, and roughly 18% of the total score resting on that identity. The fix keeps a genuine six-month forecast as the heaviest input, but stops it being blind to the valuation work preceding it |
| 8 | **Recovery adjustment narrowed from −3.5/+2.5 to ±1.5**, with the probability now anchored to two checkable things: how the stock recovered from its two worst prior drawdowns, and whether the impairment is cyclical or structural. The <25% hard cap at 2.5/10 is retained | scoring.md §3c | A seven-point swing on an unobservable probability was the largest free lever in the framework, and its calibration was reverse-engineered — the adjustment was chosen to hit a target factor gap, then the gap cited as justification. ±1.5 preserves the ranking effect and removes the lever. The cap survives because it exists to make permanent impairment unmissable, not to fine-tune a ranking |
| 9 | **Weights revised: 0.33E / 0.20D / 0.14R / 0.12M / 0.10Q / 0.08S / 0.03I** (was 0.30/0.20/0.15/0.10/0.10/0.10/0.05). Negative bands of every anchor table compressed | SKILL.md, scoring.md | Fitted to a stated profile: six-month scored horizon with a 12-month maximum hold and roll-out on better opportunities (E and R heavy, capital-trap duration framed as opportunity cost); positions capped at 10% and diversified (D meaningful, not dominant); **a stated dominant failure mode of "the business delivers and the multiple does not cooperate"** — which is what Factor 6 measures, so S kept real weight rather than the token 3% first proposed; mild quality-compounder lean (Q held at 10%); long-only (below 4.0 the only message is "do not buy," so resolution there is wasted). **The file now states plainly that these weights are preferences, not findings** |

## D. Simplification — instruction volume cut roughly a third

| # | Change | File(s) | Why |
|---|---|---|---|
| 10 | **Carry-forward block cut 47 rows → 12.** **Data-provenance table deleted**, replaced by the `n/9` count. **`valuation.md` split**, with a `valuation-industry.md` annex loaded only when the profile matches. **2-point observables cut 7 → 3.** **Valuation ratio table cut from four reference columns to one.** **"Eleven required analytical components" deleted** as a third restatement. **Three bear-validity gates collapsed to one reconciliation with three questions.** **Checklist converted to pure verification** — it no longer re-explains rules | all | The carry-forward block warned against recomputation while creating the largest possible transcription surface — and transcription is where arithmetic errors enter work that was correct the first time. The provenance table restated figures already sourced in the body and its only load-bearing function was the hard gate, which is one line. Reading all 22 methods every run spent attention on vessel NAV before analysing a subscription business. **Most importantly: several rules previously appeared in four places, so changing one required finding four — the exact maintenance risk this release was going to trigger. Each rule now lives in exactly one place** |

## v6.1 — three additions

| # | Change | File(s) | Why |
|---|---|---|---|
| 11 | **"In brief" section summaries** on Valuation, the score, the four-quarter trend and insiders. Bolded and visually marked; jargon glossed on first use; load-bearing figures included; **each ends by naming the number most likely to be wrong and which way**. Read alone and in order they must form a coherent 400–600 word account. BLUF cut to two sentences | memo.md §5, SKILL.md | A memo serving a skim reader and a rigorous reader in the same prose half-serves each. Splitting the registers means the reader can form a judgment **apart from the score** — and it licenses the body to become *more* technical, not less, since the summaries carry the plain-language burden. The most-likely-wrong line is the one that makes disagreement possible rather than only acceptance or rejection |
| 12 | **Options escalation** — conditional one-paragraph flag at the end of the memo naming the exact expiry and strikes needed, what they would test, and which factor they would move. Where data is supplied: σ-width, skew, term structure and N(d2) are **reported, never scored**; only IV rank (Factor 6) and the earnings-implied move (spread sizing) may touch a number; option-implied probabilities never enter the ledger | memo.md §6, SKILL.md | Implied volatility is the only external check on whether a scenario spread is sensibly dispersed, but it is a market price carrying a variance risk premium — giving it scoring power would import market pricing into a framework designed to resist it. On-demand escalation keeps the check available without adding a section that cannot be populated. **The σ-check measures width, not asymmetry**: a distant bull is already penalised by Factor 1's asymmetry ratio, and charging it twice was caught before it shipped |
| 13 | **Placeholder and gated payloads are treated as absent data.** Named tells: repeated identical values, impossible dates, round numbers, wrong ticker, or a message field mentioning premium/demo/sample/rate limit | research.md §1 | A premium options endpoint returned a complete, well-formed chain of entirely fabricated data — strikes of $20, marks of $100.10, expiration `2099-99-99` — with the warning buried in a `message` field. It did not error and it parsed cleanly. **An analysis built on illustrative data reconciles perfectly and is wrong in every number** |

## v7 — four adoptions, two self-inflicted fixes, one measurement

Reviewed against Anthropic's equity-research, earnings-reviewer and market-researcher plugin skills. Those are sell-side *deliverable* skills — their output is a 30-page initiation DOCX or an Excel comps sheet. Most of what they do well this skill already does in stronger form. Four things were worth taking; the review also surfaced two gaps introduced by the v6 cuts.

| # | Change | File(s) | Why |
|---|---|---|---|
| 14 | **A / G / E notation** — every table mixing reported, guided and analyst-forecast figures marks which is which; load-bearing `E` lines flagged in the section summary | memo.md §4 | Adopted from the initiation quality checklist. In the v6 test memo an analyst estimate of Q4 operating income sat beside guided and reported figures with nothing distinguishing it. Three characters fix the single thing a reader most needs to interrogate |
| 15 | **Peer cross-check on fundamentals** — named peers reporting in the same window, tested on the metrics the thesis depends on | research.md §1, memo.md §6 | Adopted from earnings-analysis best practice. The skill already separated company from sector on the *price*; it had no equivalent on the *fundamentals*. A bear-case item every competitor also reported is a sector condition being mispriced as a company flaw. **This also repairs fix #17** |
| 16 | **Source hierarchy for market data** — connected institutional source first, second source for cross-check, web search last and stated | research.md §1 | Adapted from comps-analysis. v6 created a live problem: it demands a beta with a named provider, index and window while leaving web search as the only route |
| 17 | **Estimate-revision record on reruns** — prior vs now for the locked values, year-1 owner earnings, terminal margin, discount rate and score, each with a named fundamental driver | memo.md §6 | Adopted from model-update's "old → new with reasons." The skill tracked the *score* delta but not the *valuation* delta. A revision with no named driver is drift |
| 18 | **FIX: competitor comparison restored.** v6 cut the "eleven analytical components" list as a third restatement — but competitor comparison was **not** restated anywhere else and effectively vanished, surviving as one word in the execution list | memo.md, research.md | Self-inflicted in v6. Folded into #15 rather than restored as a separate section |
| 19 | **FIX: prior-score delta field returned to the carry-forward** (now fourteen fields) | memo.md §7 | Self-inflicted in v6. SKILL.md required stating a delta and the checklist verified it, but the slimmed carry-forward had nowhere to store it — so a rerun reported the delta in prose and the *next* rerun could not read it back |
| 20 | **Beta sensitivity disclosure is mandatory** — base value and implied score at both ends of the plausible beta range; where the range exceeds ~0.4 of beta, name which end the verdict depends on | valuation.md §5, SKILL.md, memo.md checklist + carry-forward | **Not requested — added because it was measured.** On the v6 test case a beta range of 0.70–1.40 moved base value ~60% and the overall score by **1.2 points**, carrying the verdict from HOLD toward BUY. Two v6 changes interact badly: replacing the premium menu made the discount rate *less determinate*, while the warranted-multiple bridge made the score *more sensitive* to it, since `r` now propagates into the six-month horizon price as well as intrinsic value. Swapping an auditable-but-wrong menu for an unauditable point estimate would be no improvement; the fix is to disclose the range |

### Considered and rejected

The initiation quality checklist opens with *"DO NOT DELIVER IF fewer than 30 pages / 25 charts / 10,000 words."* Length as a proxy for quality is the direct opposite of this skill's "brevity is a quality bar." Also rejected: price targets as `NTM EPS × target multiple` (replaced by the warranted-multiple bridge in v6), "update the price target if estimates move >5%" (mechanical target-chasing), whisper numbers (unverifiable), peer multiples as a valuation basis (Tier 2 here), and the Excel formatting standards (wrong output format).

Noted as independent confirmation: the earnings-preview skill arrives separately at *"options-implied move tells you what the market expects — compare to your scenarios"*, which is the v6.1 design.

## v8 — Phase 0 requisition, and two data-integrity rules bought with real errors

| # | Change | File(s) | Why |
|---|---|---|---|
| 21 | **Phase 0 — Data requisition, then STOP.** On receiving a company, classify the economic profile from fundamentals only, then output a tailored list naming each report with its exact settings, what it feeds, and the fallback if unavailable — grouped Required / Conditional / Skip, closing with a primitives-ledger preview. **Do not begin Phase 1 until the person responds** | new `references/data-sources.md`, SKILL.md | The person holds a professional terminal; the skill was discovering what it needed one file at a time across a dozen round trips. Front-loading it also protects the price-blind lock: a half-run analysis that gets revised is worse than one clean run, because assumptions pre-registered against thin data anchor the rerun and the lock cannot honestly be re-taken once market data has been seen |
| 22 | **Required Ten + profile-driven conditionals.** Ten reports produce a complete scored memo for any company. Conditionals are triggered by *profile*, not sector label — leverage pulls in the debt ladder, multi-class control pulls in governance and capital structure, a live campaign pulls in activism. **Empty reports are findings**: a company that does not guide returns an empty guidance record, and that IS the answer to its guidance credibility | data-sources.md §§3–5 | Written for all company types, not mega-cap technology. The generic set degrades gracefully; the industry annex governs where the business demands a different method |
| 23 | **Standing settings block** — Values not FDS codes, GAAP not non-GAAP, standardized *and* as-reported, 25 quarters, **10-year price history**, 5-year charting | data-sources.md §2 | Removes a recurring negotiation. Two are load-bearing: FDS codes arrive outside the add-in as formula strings and must be treated as absent data; and the standardized cash flow folds SBC into "Other Funds", so **owner earnings is uncomputable without the as-reported version** |
| 24 | **Completeness verification.** For any file where completeness matters, count workbook rows directly and compare against the text extraction; where they disagree materially, parse the workbook. Related export hazards catalogued: duplicate downloads differing only in price stamp, mislabelled units, serial-vs-datetime dates, standardized/as-reported drift, and **consensus rows that do not reconcile with each other** because estimate lines are compiled from different broker subsets | research.md §1, data-sources.md §6 | **Bought with a live error.** A 2,530-row price history was extracted to ~1,000 lines with no warning. The truncated file gave a four-year window that began *after* the prior peak, reporting a −29.1% drawdown where the true episode was −44.6% — and losing the 26-month recovery that is the single most informative fact for Factor 2's recovery probability. The extraction parsed cleanly and the arithmetic reconciled |
| 25 | **Drawdown and recovery analogues require a stated series of ten years or more.** Report peak date, trough date, depth, days to trough and **months to full recovery** for each of the two worst episodes; where the worst took far longer than the median, say so | scoring.md §3a, §3b | Directly caused by #24. A shorter window can begin after a prior peak and silently understate the very drawdown it appears to measure. The all-time *high* is narrative — but the multi-year *series* is scored, through Factor 2's severity triangulation and the ±1.5 recovery adjustment, worth roughly ±0.3 to ±0.5 points of overall score |

## v8.1 — three honesty amendments from the first full FactSet-fed run

| # | Change | File(s) | Why |
|---|---|---|---|
| 26 | **The wall redefined as influence, not exposure** — price knowledge is assumed; choosing any assumption because of the price is the violation. **Incidental-exposure disclosure is mandatory**: one line in the valuation section naming what price information was seen before lock | valuation.md §1, memo.md | Vendor exports are price-stamped on nearly every page, so literal blindness was already fiction — and a wall silently "held" is less credible than one whose leaks are named. The Google run disclosed the breach voluntarily; now it is required |
| 27 | **Analyst-view quarantine** — targets, ratings and target-change headlines retrieved only *after* the seven factors are scored. Estimates, revision breadth and the surprise record stay pre-lock: they are data about expectations, whereas targets are conclusions | research.md §1, memo.md | The method rules already barred consensus from setting values, but nothing governed the anchoring of *judgment* — reading "consensus $428, eight Buys" before scoring tilts every factor toward the Street without a single number being copied |
| 28 | **Phase 0 lines tagged PHASE 1 / POST-LOCK**, with post-lock files opened only after the lock line is written even when everything arrives at once | data-sources.md | Sequencing recovers real blindness cheaply: beta is needed early, but price history, charting and the snapshot genuinely are not |

## v8.2 — one methodological fix and four amendments from a self-audit of the first FactSet-fed run

| # | Change | File(s) | Why |
|---|---|---|---|
| 29 | **Contracted-backlog adjustment.** Where growth capex is deployed against contractually committed revenue (RPO, take-or-pay, signed PPAs, order books), the explicit forecast may model that revenue's conversion on the disclosed schedule instead of the generic fade — contracted share stated and sourced, timing sourced or marked E, uncontracted remainder on the default path | valuation.md §4 | Expensing capex immediately while fading in the revenue it purchases double-penalises spending backed by signed contracts: certain-and-immediate on the cost side, uncertain-and-generic on the revenue side of the same investment. Surfaced by the Google run ($514bn RPO against $200bn guided capex); applies identically to a shipyard's order book or a utility's approved rate base |
| 30 | **Same-metric enforcement in the horizon bridge.** Current, warranted and every scenario exit multiple on the same forward metric AND period, stated once beside the bridge | SKILL.md, memo.md | **Caught in self-audit.** The Google run computed the "current" multiple on FY27 EBITDA and applied exits to FY28 EBITDA, inflating the base horizon price ~8–10% and Factor 1 by ~0.3 — in the exact calculation the v7 redesign existed to discipline |
| 31 | **Announced-but-unclosed financing excluded** from net non-operating assets and the share count until closing is confirmed in a filing; both states reported, valued as-is. Symmetric with the committed-consideration rule | valuation.md §7, memo.md | **Caught in self-audit.** The Google run included a planned $80bn raise at full cash value — counting uncertain future cash while the market already prices the dilution, inconsistent in the flattering direction |
| 32 | **Assumed investment schedules marked E and flexed.** Incremental-return methods must state the guided/assumed split of their capital schedule, mark unguided years E, and run sensitivity on the schedule itself; where the method carries ≥50% of the central weight, the In brief names the schedule as a most-likely-wrong candidate | valuation.md §4 | **Caught in self-audit.** Method 2 carried 60% of the Google central estimate on a ten-year invented capex path with only year one guided — an unlabelled assumption doing more work than any labelled one |
| 33 | **In brief blocks rendered as blockquotes**, not plain paragraphs with a bold word | memo.md §5 | Person's observation: the summaries rendered *less* prominent than body text — the opposite of their job. The spec said only "labelled in bold"; the formatting gap was the spec's fault |

Net effect on the Google result, both corrections applied against the backlog rule: score ~5.0 before the backlog adjustment, ~5.3–5.5 after; verdict HOLD unchanged; buy price rises from ~$200 toward $210–230. The two changes push in opposite directions — some evidence neither is tuned toward a desired answer.

## v8.3 — requisition usability, from the first Phase 0 exercised by its actual user

| # | Change | File(s) | Why |
|---|---|---|---|
| 34 | **Required set is n files, not ten.** The count is whatever the company needs; ten is the generic baseline, and the section no longer implies a quota | data-sources.md §3 | The round number was cosmetic and read as a cap |
| 35 | **Factors named by what they measure, never by index** — "downside & recovery", not "Factor 2" — throughout the requisition and its output format | data-sources.md §§3–4, §7 | A person deciding whether to fetch a file should not need the scoring rubric open to decode the reason |
| 36 | **Exact-settings rule**: every line states frequency, window, currency and period explicitly; **any setting left unstated is the requisition's fault, not the person's** | data-sources.md §3 | Bought with a live miss: "Price History, max range" produced a weekly series because daily was never specified — troughs dated to the nearest week, intra-week extremes understated |
| 37 | **Conditional section rewritten as a decision table** — trigger · report + settings · one-to-two lines on what it could change — and the SKIP list dropped from the output | data-sources.md §4, §7 | The person reads the trigger column and decides; the skip list was information they explicitly did not need |
| 38 | **Currency declaration for non-USD reporters**: expected currency stated per file in the requisition, one verified figure per file on receipt, and a mandatory reconciliation line in the memo's provenance | data-sources.md §2 | A EUR-reporting, USD-listed company arrived with mixed-currency files; the cross-check caught it, but detection-by-backstop leaves the person wondering whether it was noticed. Declaration is the plan; the cross-check remains the backstop |
| 39 | **Adopt the person's report names** once corrected — the catalogue serves their menu | data-sources.md §1 | Three FactSet reports were requested under names that don't exist on the person's screen ("guidance vs actual" → "Guidance History") |

## v8.4 — one formatting reversal

| # | Change | File | Why |
|---|---|---|---|
| 40 | **In brief blocks set entirely in bold as ordinary paragraphs — the v8.2 blockquote treatment reversed** | memo.md §5 | The person reported blockquotes rendering *greyer and weaker* than body text in their client — the exact failure the blockquote was chosen to fix. Full bold is the only treatment that reads as emphasis in every renderer. Two formatting attempts on the same element; the lesson recorded is to ask how the person's client renders before choosing a mechanism |

## v8.5 — suitability, coherence, universal peer beta, no degraded fallbacks

| # | Change | File(s) | Why |
|---|---|---|---|
| 41 | **Suitability gate**: a central-estimate method is admissible only if its dominant input is observable/disclosed for this company; failures are demoted to cross-check, never down-weighted; where no second suitable method exists, one central estimate plus the floor, stated | valuation.md §4 | **Caught by the person**: Spotify's incremental-return method carried 40% on a wholly invented investment schedule — independence had overridden suitability |
| 42 | **Coherence rule**: judgments flow through the score, never around it; adjusting the buy price in prose while the score rests on a disbelieved blend is prohibited | valuation.md §4 | **Caught by the person**: the Spotify memo patched the method problem in the buy price while leaving the 4.4 score on the blend — a side-channel, since the report is read once, on the spot |
| 43 | **Bottom-up peer beta is the universal default** for every company (5–8 named peers, unlevered, averaged, relevered; own regression beta printed as cross-check with R²); band = peer dispersion | valuation.md §5 | Person pushed the R² threshold from 0.3 to 0.5; the literature's actual position (Damodaran; Koller/Goedhart/Wessels) is no threshold at all — the portfolio estimator is simply the better instrument (~±0.12 vs ~±0.3 standard error) |
| 44 | **No degraded fallbacks — pause and ask.** Missing reliable inputs stop the analysis mid-flight with an exact request to the person; reliable derivations stay; web search reserved for web-search-grade facts | research.md §1, data-sources.md | Person's design, replacing the fallback ladder: they sit at the terminal, so degrading gracefully is strictly worse than asking. A paused-then-complete analysis beats a finished one carrying a silent low-grade number |
| 45 | **Peer Price Summaries + Comps promoted into the Required set**, peers named per company at Phase 0 (~7 extra small files) | data-sources.md §3 | The universal beta default needs peer betas and D/E in Phase 1, before the discount rate is set |

## v9 — as many methods as the company's disclosure honestly supports

| # | Change | File | Why |
|---|---|---|---|
| 46 | **Run every admissible central-estimate method (2–5), not exactly two.** Each passes the suitability gate, names its dominant sensitivity, carries an explicit reasoned weight; the dispersion of the full set is reported as evidence; spread = (max−min)/min across all; padding with correlated near-duplicates prohibited | valuation.md §4 | Person's design: convergence of several truly independent lenses below (or above) the price is itself information the two-method cap threw away — and "exactly two" was another cosmetic round number, same disease as "the required ten." Suitability and coherence remain supreme |

## v9.1 — Phase 0 in agentic (Cowork / browser) mode

| # | Change | File | Why |
|---|---|---|---|
| 47 | **Agentic-mode requisition**: with a connected browser tool on the person's signed-in data terminal, the Phase 0 list becomes Claude's own retrieval plan — same list shown first, standing settings applied at each export dialog, every file passing the same receipt verification, pause-and-ask for logins, ambiguous dialogs, non-exportable items, or double verification failures; navigation confined to the terminal's own pages; first runs supervised, corrected sequences become the standing plan | data-sources.md §1 | Person's workflow: Cowork + Claude in Chrome on their FactSet tab removes the manual download round-trip. The verification rules matter more here, not less — no human saw the export screen — and the license question of automated retrieval on a university entitlement is noted as the person's call |

## v10 — the FactSet web playbook, API budget discipline, and a second terminal

| # | Change | File | Why |
|---|---|---|---|
| 48 | **FactSet Web Workstation playbook added** (§8): URL routing by confirmed report slugs replaces both search boxes; per-module setup order (currency → frequency → periods) before any export; the three export-dialog shapes; the bundled all-statements export preferred over per-statement downloads; canvas-grid rule (text extraction returns chrome, not data — zoom-read small blocks, export anything wide); renderer timing (wait 8–15s post-navigation); Downloads mapped by mtime and staged in one batch; Guidance History lag → transcript is primary for the latest guide; As-Reported fallback via EDGAR `FilingSummary.xml` → `R##.htm`; exposure itinerary discipline | data-sources.md §8 | Bought with the first MSFT run's clock: minutes lost to an appending search bar, an unfocusable entity box, a People-module mis-click, statements exported one at a time (person's correction: the bundled export exists), and a EUR currency default caught mid-run. The playbook converts a ~25-minute exploratory pull into a ~5-minute routed one |
| 49 | **API complement budget and rate-limit reroute** (§9): Alpha Vantage-class connections spend ≤6–8 calls per analysis on the three things worth a call (transcript, treasury yields, insider feed); never on anything the terminal exports; at the ~25/day cap or a gated endpoint, reroute to the terminal / EDGAR / official rate sources — the reroutes are reliable derivations, so no-degraded-fallbacks is satisfied; gated-payload tells run on every response | data-sources.md §9 | Person's requirement after the free-tier cap became a live constraint: the fallback order must be written down so a mid-analysis rate limit produces a reroute, not a wait or a silent downgrade |
| 50 | **Second terminal protocol — S&P Capital IQ Pro** (§10): one terminal primary per analysis; CapIQ's marginal value ranked — second beta/consensus panel (the cross-check `valuation.md` §5 already demands), credit and maturity detail, precedent transactions for the takeout floor, private-round marks for listed companies' private stakes, Key Developments for the filing-stream pass; disagreement rule: state both, prefer the one closer to the filing | data-sources.md §10 | Person is adding a CapIQ tab alongside FactSet; without a protocol the second terminal invites duplicate exports and cherry-picking — with one it upgrades the exact figures the framework flags as provider-sensitive |

## v11 — beta centering and band discipline

| # | Change | File | Why |
|---|---|---|---|
| 51 | **Beta band = ±1 standard error of the peer unlevered mean (relevered), and cross-checks never set band ends.** Short-window betas, adjusted variants and single-provider prints are printed beside the blend but excluded from the band | valuation.md §5 | Bought with the MSFT run: the analyst let the company's own 52-week (0.97) and 3-year (1.00) regressions set the low end, producing a 0.90–1.30 band — ~50% wider than the peer estimator's actual precision (±0.13) — and with it a $283–400 value band. Mixing band-setting with cross-checking double-counts uncertainty sources. Corrected, the band was 1.03–1.30 and, notably, the *friendly* end ($400 at β 0.90) is what disappeared — the person's push for a tighter band produced a less flattering range, some evidence the correction is not tuned |
| 52 | **The rate centers on a 50/50 blend of the peer prior and the company's own 5-yr raw regression beta** (R² printed; own leg drops out on unusable history — listing <3 yrs, transformative merger, structural break); where two terminals are connected, the blend is computed per provider and averaged, both named. Band width unchanged, recentered on the blend | valuation.md §5, data-sources.md §10 | Person's design, and it has a pedigree: fixed-weight Vasicek (1973)-style shrinkage of the noisy own-regression toward a peer prior. The v8.5 rule ("own beta never sets the rate") over-corrected — pure peer averaging hands the sector's average risk to a company that may persistently be its most stable or most aggressive member. 50/50 is stated preference, not a fitted weight; on MSFT the blend moved the center 1.16 vs 1.15 (own ≈ peers — the rule is inert where legs agree and earns its keep where they diverge) |

## v12 — the peer set: comparability beats count

| # | Change | File | Why |
|---|---|---|---|
| 53 | **Peer set cut from 5–8 to the 4–6 most comparable, ranked at Phase 0 on named business criteria BEFORE any beta is retrieved; mechanical outlier gate (βᵤ more than 1.5 × IQR from the peer median → excluded, named, one line on the divergence); judgment never overrides the gate in either direction; pause threshold moves to fewer than 3 survivors** | valuation.md §5, data-sources.md §3 | Person's design: three questionable names in a seven-peer set inflate the dispersion being averaged faster than √n cancels it — a tight comparable set beats a padded one. Two integrity guardrails added because curation is where cherry-picking lives: the list is committed price-blind and beta-blind at Phase 0, and exclusion is by rule, not eye. On MSFT the curated set (GOOGL, AMZN, ORCL, CRM; AAPL/META/IBM cut as consumer-hardware/ads/legacy-services mismatches) tightened the band to 1.07–1.30 (0.23 wide, from 0.27) and moved the center UP (1.16 → 1.18, base value $318 → ~$311) — the person's tightening again produced the less flattering number, evidence the rule is not tuned toward a desired answer |

## What was deliberately kept

The price-blind wall. The owner-earnings definition and mandatory quarterly derivation. **The year-1 guidance bridge — the highest-value rule in the document.** Terminal-margin anchoring to management's own longest-dated target. The 25/50/25 prior, the probability ledger and the symmetry sweep. The `0.75^n` multiplicative burden. The adversarial pass — now also required to name what it left standing, because a rebuttal that quietly preserves the largest number in the memo is worth flagging. The verification discipline, including the rule that verification cutting *against* the analyst is reported with equal prominence.

## Honest statement of what this score is

Added to SKILL.md as a standing preamble: the valuation half of this skill is textbook and has external authority. **The seven-factor score does not.** There is no professional standard for compressing a valuation into a 0–10 number; rating and quant models earn their weights by being fitted to outcomes, and this one cannot be. It is an explicit, auditable statement of one investor's preferences. Where a factor score is judgment, the memo now says so.

---

# v17 — 2026-08-25 (owner-set after run #2, MSFT backtest)

Two runs in the log: RKT (entry #1) and the MSFT backtest to T₀ = 2026-04-01 (entry #2). The owner reviewed entry #2 and set the length rules directly; the rest are corrections bought with live time on run #2.

## Owner-set

**95. The word bar is removed. There is no length target and trimming for length is prohibited.** SKILL.md's ~3,000-word target, memo.md §6's per-section budgets, the 400–600-word In-brief pool and every checklist line enforcing them are gone. *Evidence:* on the MSFT run three trim-and-recount cycles (thesis 948→788→741→735, valuation 1,216→1,123, In-brief pool 634→600) consumed roughly a quarter of the wall-clock between lock and delivery, removed mechanism sentences and fiscal-year labels a reader wanted, and still delivered 5,477 prose words against a 3,000 bar. A rule violated on every run of a hard case disciplines nothing and pressures the wrong cuts. What replaces it is a **redundancy standard applied while drafting**: never write a sentence that restates a table; never shorten one that carries causation, consequence, judgment, a derivation or a disclosure.

**96. Memo composition is section-at-a-time with no word count.** Rule 11 keeps the ban on writing the memo in one call — that ban was earning its keep — and drops the counting and cutting machinery bolted to it.

**97. The wall-clock marks are diagnostic and never met by shortening the memo.** A delivery over its mark is reported with its cause and delivered in full. Time pressure is absorbed by retrieval routing, never by the deliverable and never by dropping an analytical step.

**98. The audit disclosures are pinned to the memo body.** The reverse DCF and its disputed variable, the beta band with the base value and implied score at each end, the market-implied discount rate, the anchoring-audit result, the expected-return decomposition and the Monte Carlo line are delivered as prose in the valuation section. A v16-era proposal to move them into the carry-forward block "to save words" was **rejected by the owner**: these are the lines a reader uses to audit the score, and an audit trail in an appendix is one nobody follows. The carry-forward block may repeat a locked figure; it is never the only place a disclosure appears.

**99. Momentum weight fixed at 10%** in the SKILL.md factor table, which still read 12% against the scoring formula and the 2026-08-25 re-weighting note. Nothing turns on it (4.21 vs 4.24 on the MSFT run) but the file now agrees with itself.

## Retrieval corrections (run #2)

**100. FactSet transcripts — certified route.** `get_page_text` on the Transcripts & Slides pane returns navigation chrome only and does not error; this closes run #1's open item. `find` cannot see the results table at all — the rows are virtualised, so the accessibility tree is empty and `find` returns a confident false negative. Single-click merely highlights a row and leaves the default document in the pane, which in backtest mode is the newest and therefore post-T₀ call. **Double-click** the row: the document opens in a second `viewer-fusion` tab where the body is DOM text, reads by screenshot and zoom at ~1532×802, and is closed with `tabs_close_mcp`. The CFO's forward guide sits about four ten-tick scroll batches down.

**101. Entity switches bounce once — expected, not a failure.** Run #1 attributed the bounce to a pending download; run #2 saw it in both directions with nothing pending. Re-navigate immediately, then zoom-verify the entity header before reading or exporting. A second bounce is a real failure.

**102. `edgar.form4s` needs ≤6-month windows for large Section 16 populations.** A 12-month MSFT call timed out at 120 s; two 6-month halves returned in ~40 s each.

**103. Post-lock price files: the receipt check reads dates, never prices.** Verifying row count *and the price column* surfaces the last close before the lock line — a self-inflicted wall leak, and in backtest mode it leaks the one number at stake. The receipt now verifies row count and the first/last date only.

## Backtest hardening (run #2)

**104. Terminals render post-T₀ data by default — anticipate it, slice at parse time, disclose specifically.** `backtesting.md` §3 gains a table of the five observed leaks (statements pages carrying completed post-T₀ years; the transcripts pane opening the newest call; related-content panels listing post-T₀ event prices; guidance/surprise history showing post-T₀ actual columns; the live price banner and current next-earnings date in every header) with the routine for each. Parse with a column filter that drops post-T₀ periods **before anything prints**. The hindsight-wall line names each leak that actually occurred rather than claiming a clean run.

## Analytical (run #2)

**105. Finance and capital leases are capital expenditure by another name, under any accounting standard.** The IFRS-16-only lease rule generalises: deduct finance/capital-lease principal in owner earnings whatever the standard, and report three mandatory lines wherever leases are material — total capital deployed (cash capex + finance-lease ROU additions) as a share of revenue, finance-lease principal repaid, and **lease commitments signed but not yet commenced**. The third is the one nobody quotes: a committed forward obligation absent from all capital-expenditure guidance. On MSFT it ran $92.7bn → $155.1bn in six months against 16% revenue growth, and capital intensity read 27% of revenue on the cash-flow statement against 35.5% on the truth. Total capital deployed joins the four-quarter trend table.

**106. The order-book test — the certified test method where the dispute is the return on new capital.** Where two method groups disagree about what newly deployed capital earns, and the company discloses a contracted order book with a recognition schedule, the marginal return is computable rather than assumable: twelve-month contracted revenue × disclosed segment margin × (1 − cash tax) ÷ growth capital deployed over the build window. Independent on driver, terminal mechanism and dominant sensitivity. On MSFT it returned 16.7% against a 28.7% company return and the 46% implied by the cash-flow group's terminal, moving the weighting 50/50 → 40/60. Requires the counterparty-concentration statement and an **E** mark on the schedule beyond the disclosed twelve months.

**107. Model depreciation from the capital schedule where capital intensity is inflecting.** A flat D&A-to-revenue ratio decouples the forecast from the capital the model is already spending. Use the mean of total capital additions over the preceding L years plus separately-stated intangible amortisation, and check it against the guidance bridge — on MSFT, L = 7 gave $38.6bn against a guidance-implied $39.5bn, validating both the life assumption and the capital path.

**108. Residual income breaks on retained cash the model never invests.** RI charges cost of equity on opening book; if the payout path returns less than the company earns and the retained balance earns nothing, book compounds while income does not and RI collapses on an artefact. On MSFT this alone produced a 76.6% group spread that fell to 52.8% once corrected. Fix at the specification — payout = net income − net investment in operating capital — never by tuning persistence.

## Still open after run #2

- Estimate History was not retrieved on either run; the fiscal-period combobox defeated run #1 and run #2 skipped the module. Factor 4's revision read has been `n/m` twice. Settle on run #3.
- Peer fundamentals not pulled on run #2, so company-vs-sector attribution was index-relative only.
- Whether a "boom" tail belongs in rate-cyclical bull lattices (carried from entry #1).
- Whether the repeat-run reference-reading fast path should widen beyond the same-session rule.

---

# v18 — 2026-08-25 (post-delivery calibration of the MSFT backtest)

The MSFT backtest was graded against the realised path. **Two-key rule applied throughout: the outcome motivated the search, and only flaws independently demonstrable at T₀ were allowed to ship.** No factor was added, no weight moved, no wall loosened.

**109. Governance and insiders removed from the scorecard table (owner-set).** The factor has been unscored since 2026-08-25; leaving an "unscored" row in a scoring table invites the reader to hunt for a number that does not exist. It is delivered as its own information section and nowhere else. The momentum row in the scorecard template is also corrected to 10%.

**110. The out-of-range rule is now symmetric — price above bull forces a bull re-run.** Through v17, a price below the bear triggered a mandatory bear re-run while a price above the bull merely set asymmetry to zero. That is a **systematic bias against expensive-looking quality compounders**, and it is visible in the rulebook with no outcome knowledge whatsoever. The bull re-run is a specified procedure: name the capped lattice leg, state the most aggressive defensible terminal margin and return on capital, re-run at the most generous defensible group weighting, and name concretely what the market may know that the analysis does not — each with a dated source or an explicit "none found." Both values print; the locked value moves only on new fundamental information. *Diagnosed where the market sat 26% above the modelled bull and the rules required nothing.*

**111. The order-book test must scope-match, and its error runs bearish.** The denominator is capital deployed for **all** incremental output, so the numerator must be all the revenue that capital serves — not only the contracted slice. State the contracted share explicitly and either gross the numerator up or charge only that share of capital. On MSFT the contracted share was 76% ($156bn of a $206bn annualised cloud run-rate); unmatched the test returned **16.6%**, scope-matched **22.0%** — enough to move the group weighting and the locked base by more than $20 a share. The unmatched version is what ran.

**112. The adversarial pass must re-run the input it names, never a proxy.** Where a case names an input, that exact input is recomputed and the resulting score printed; a rebuttal is valid only against the number the re-run produces. On MSFT the low case correctly named the test method's construction and was then "rebutted" by re-running beta and the group weighting instead — a correlated proxy. The named objection was right and was never answered. The pass now prints: input named, value before, value after, score before, score after.

**113. Post-delivery evaluation decomposes the realised return into market, sector and company before grading the call.** Horizon prices are built under the standing flat-market assumption, so grading against a raw realised return tests a market call the framework refuses to make — and misleads in both directions. *MSFT at 4.8 of 6 months: raw +31.9%, Nasdaq-100 +20.9%, **company-specific residual +9.1%**. The raw figure sits above the modelled bull horizon; the residual sits between base and bull — the scenario set bracketed the company and missed the market.* Path is reported alongside the endpoint: MSFT trailed its own sector by 6.6 points for four of those months, traded below the T₀ price as late as 25 June, and delivered **63% of the entire move in two sessions** on a post-T₀ earnings print.

**114. What a single backtest may and may not change.** n = 1 is a diagnostic, never a validation. Adding a factor, moving a weight, widening the discount-rate band because the rate "felt high," relaxing either wall, or nudging a locked value toward a realised price are all explicitly out of bounds on the evidence of one run. Diagnose which contribution was actually wrong first: on MSFT the judgment factors were **right** — durability 9.0, sentiment 8.0, recovery 7.4, contributing 2.44 of 4.21 and correctly reading a high-quality business at the 2nd percentile of its own multiple range with two insiders buying. The whole failure sat in Factor 1, which is **computed**. A framework whose judgment factors read correctly does not need another judgment factor.

**115. Report the residual when corrections do not close the gap.** Stacking every defensible correction on MSFT — scope-matched order-book test, own-regression beta, most generous defensible group weighting — moved the score 4.21 → 5.41. Still not a BUY. The unexplained remainder is the honest finding and belongs in the calibration record as an open question for later entries, not as a rule change.

## Calibration record — entry 1

| | |
|---|---|
| Name / T₀ | MSFT / 2026-04-01 |
| Delivered score / verdict | 4.2 · SELL — do not buy · buy price $283.51 |
| Locked bear / base / bull | $188.23 / $242.73 / $293.00 |
| Modelled horizon (bear/base/bull) | −34.7% / −10.9% / +28.2% |
| Realised, 4.8 of 6 months | raw **+31.9%** · benchmark **+20.9%** · **company residual +9.1%** |
| Cell reality landed nearest | between base and bull on the residual; above bull on the raw |
| Errors demonstrable at T₀ | order-book scope mismatch (rule 111); adversarial proxy rebuttal (rule 112); asymmetric out-of-range rule (rule 110) |
| Score after all defensible corrections | 5.41 — still HOLD |
| Open question for later entries | why a defensible valuation range still sat ~25% below a market price that the company's own subsequent results validated |

---

# v19 — 2026-08-25 (backtest grading and the calibration protocol)

Owner direction: every backtest is to be graded against what actually happened, including whether the score would have made or cost money, and the programme is to run across many names and sectors to find real flaws. v19 builds the machinery for that and the design that keeps its conclusions meaningful.

**116. Backtest runs carry a mandatory grading block.** Appended at grading time, never at delivery, and the delivered memo is never edited. Seven parts: outcome decomposed into market / sector / company-specific; **the whole path rather than the six-month mark alone** — maximum drawdown and gain with dates, the best exit available, and the share of the move delivered in the largest one-to-three-session window; **the money question answered in the direction the verdict ran** (what a SELL/HOLD forwent; whether a BUY worked at the entry and whether T1/T2 captured the move or exited early), always benchmarked against holding the index; whether breakers, observables, score expiry and the downside exit rule fired on schedule and in the right direction; a verdict grade (*correct · wrong, error identified · wrong, no error identified · right for the wrong reason*); the two-key separation; and one pattern-log line.

**117. The calibration protocol — systematic backtesting is endorsed, and designed.** Testing across many names and sectors is the correct activity and is **not** curve-fitting; the previous framing under-stated that. What is fitted is not "a curve" in the abstract but roughly **fifty tunable quantities** — six weights, seven anchor tables' band edges, the 25/50/25 prior, the ⅓ convergence, the 0.75× floor, the ±0.15 band, the RI persistence — so the binding constraint is **parameters against observations**, not sample size alone.

**118. Four named failure modes, each with a guard.** *Verdict-selected sample* → balance by **verdict, not outcome**; a tranche without BUY-that-failed and SELL-that-failed entries is not gradeable, because a programme built only from misses loosens the framework toward buying by construction. *Date- and name-shopping* → **pre-register names and as-of dates**; only pre-registered entries count toward a threshold. *Regime concentration* → tag the regime; twenty names on one macro driver is closer to n = 3, so thresholds require ≥ 2 regimes. *Grading the wrong claim* → the score is a risk-adjusted opportunity measure for a capped long-only book, not a return forecast, so grading purely on realised return fits it toward return-chasing and away from the downside protection it exists to provide.

**119. Four claims graded separately** — bracketing, probability calibration, machinery, verdict. A framework can fail the verdict on a name while passing bracketing and machinery, and that is a different diagnosis. **The single-path problem is stated explicitly:** one realised path never reveals the modelled distribution, so probabilities are gradeable only in aggregate by frequency, never on one name.

**120. Evidence thresholds by change type.** Arithmetic, scope, unit and asymmetric-rule errors, proxy-rebuttal process bugs and retrieval routes ship on **one entry** — they would be errors whichever way the outcome went. A method's specification ships on one entry provided it is wrong on its own logic. **An anchor band edge, the prior or an exit convention requires ≥ 8 pre-registered entries with the same directional error in ≥ 6, spanning ≥ 2 regimes. A factor weight requires ≥ 12**, plus a demonstration that the mis-scoring is not already explained by a computed input. Adding or removing a factor stays an owner decision. Every threshold claim states its count.

**121. Decompose the score before proposing any parameter change.** Where the judgment factors read correctly and the failure sat in a computed input, the fix belongs in the input — a diagnosis available from the scorecard on every entry, and the reason the MSFT miss produced no new factor.

---

# v20 — 2026-08-25 (the hypothesis register, and two valuation-input fixes)

v18 shipped three errors demonstrable at T₀ and recorded three suspicions about *why* a defensible valuation still sat far from the price. The suspicions were written as prose in a changelog and a run-log line — which is not a research programme, and they would have been forgotten. v20 converts them into a counted register, and resolves two of the three now.

**122. The hypothesis register.** Open questions about systematic bias are carried as registered claims in the run log — claim, **predicted direction**, a **single-entry observable** computable from figures the run already produces, a running count, and an action threshold. **Every backtest scores every open hypothesis**, mechanically, marking confirming / refuting / not-applicable with the deciding figure, whether or not the mark flatters the run. Hypotheses are scored **in parallel**, so no one of them is ever chosen over another. **A hypothesis reaching its refuting threshold is closed and struck** — a register that only grows is a wish list. **A hypothesis answerable analytically is resolved without spending entries on it.**

**123. H2 resolved in part — the beta band must span the own-regression beta.** The mega-cap override correctly drops a contaminated regression from the *build*, but the ±0.15 sensitivity band around the resulting fundamental beta can exclude the very figure the memo prints two lines below as disclosure. That is wrong on its own logic: a band that rules out a named, sourced, defensible estimate is not a plausible range. **The band now widens to reach any such estimate, with the base value and implied score printed at that end.** The locked beta does not move; only the disclosed range does. *(MSFT: band 1.15–1.45 around a fundamental 1.30, while the own 5-year monthly regression was 1.09 — outside the band and worth $57 a share on the base.)* The remaining half of H2 — whether the override sets the *level* too high for the highest-quality mega-caps, because a 309-constituent industry table is not risk-comparable to its largest, most diversified, net-cash member — stays open at the 8-entry threshold.

**124. H1 addressed in part — both owner-earnings bases carry downstream.** Where the total-capex and maintenance bases differ by more than ~25%, the maintenance basis now appears **beside** the conservative one in the four-quarter trend table, the Factor 3 and Factor 4 reads, and any bear item built on the trend, each naming its basis. A company mid-build prints its lowest owner earnings in the year it invests most; anchoring the narrative on that trough while the maintenance figure sits in a ratio line states a fact and implies a falsehood. *(MSFT: $62.8bn against $107.4bn, a 71% gap, with the bear case, the trend table and the momentum read all running on the lower figure alone.)* **No locked value changes** — the DCF already models the capital path year by year. What changes is what the reader is told the business earns. The remaining half of H1 — whether the accounting-return group systematically over-penalises a build phase by charging capital at WACC from year one while returns arrive later — stays open, partly offset already by the v18 scope-matching fix.

**125. H3 closed — refuted analytically, no entries spent.** The claim was that a six-month horizon penalises theses whose evidence arrives in a single print. It does not: **the score-expiry rule is exactly that mechanism, and on MSFT it worked.** Expiry fell on 2026-04-29, three months before the 29 July print that delivered 63% of the move, so a live reader was forced into a re-run long before the decisive event. A score is a snapshot with a stated shelf life, not a six-month commitment. Struck from the register; retained here as the reasoning.

## Hypothesis register — opening state

| # | Claim | Predicted direction | Single-entry observable | Count | Threshold |
|---|---|---|---|---|---|
| **H1** | The accounting-return group over-penalises build-phase companies by charging capital at WACC from year one while the returns arrive later | Score biased **down** for companies whose capex/revenue is ≥1.5× their 3-year pre-build average | Group B base ÷ Group A base, against the company's capex-intensity ratio. Confirming where the group gap widens with intensity | 1 confirming (MSFT: intensity 2.8×, Group B 65% of Group A) | 8 pre-registered entries, ≥6 same sign, ≥2 regimes |
| **H2** | The mega-cap beta override sets the discount-rate *level* too high for the highest-quality mega-caps, because the industry table's constituents are not risk-comparable to its largest, net-cash member | Score biased **down** for index constituents above ~2% weight | Fundamental beta minus own-regression beta. Confirming where the fundamental leg is higher **and** the realised drawdown is milder than the beta implies | 1 confirming (MSFT: 1.30 vs 1.09; realised max drawdown from T₀ −4.5%) | 8 pre-registered entries, ≥6 same sign, ≥2 regimes |
| ~~H3~~ | ~~Six-month horizon penalises single-print theses~~ | — | — | **CLOSED — refuted analytically (rule 125)** | — |

---

# v21 — 2026-08-26 (multi-machine state: Drive becomes canonical)

The owner works from two computers — a Mac and a Windows desktop — each with its own connected folder. v20 and earlier put the run log at a machine-local path, which meant two divergent copies and, worse, a **silently corrupted hypothesis register**: the counts that gate every future rule change would have been split across machines with nothing to detect it.

**126. Google Drive is the canonical home of the run log.** Folder `stock-analysis`, file `stock-analysis-runlog.md`. Reached through a connector rather than the device bridge, so it reads identically from any machine **and when no machine is connected at all** — which is not hypothetical: the bridge was down when this rule was written. Ids are recorded as hints; a failed id falls back to `search_files` on the title rather than a guess.

**127. Read and write routes are specified, because the obvious ones are wrong.** Read with **`download_file_content`** (base64, decode to text) — **`read_file_content` does not support `text/markdown`**. Write with `create_file` at `contentMimeType: text/markdown` and **`disableConversionToGoogleType: true`**; without that flag Drive converts the file to a Google Doc and destroys every table in it. Round-trip verified byte-exact, UTF-8 intact, 2026-08-26.

**128. Phase 0 reconciles, and reports divergence rather than resolving it.** Read canonical, compare against any folder mirror, and where they differ **stop and state which is newer and what differs**. Never silently pick one; never merge without saying so. Where Drive is unreachable, fall back to the mirror and stamp the entry `canonical not reached — mirror used` so the next run knows to reconcile. At delivery, **Drive is written first and confirmed**, then the mirror; a run whose Drive write failed is not finished and says so.

**129. Every entry states the machine it was written from.** Two machines writing one log is fine; two machines writing it invisibly is not.

**130. No hard-coded paths.** The connected folder mounts at a different path on each OS, so the skill refers to "the connected folder" and reads the actual roots from the session's folder list at Phase 0. *(v20 still carried `/Users/<you>/Downloads/Claude`, which does not exist on Windows.)*

**131. What syncs, what must be set up per machine, and what does not matter.** *Account-scoped, automatic:* the saved skill itself. *Canonical in Drive:* the run log and hypothesis register. *Per machine, cannot sync:* the FactSet and Capital IQ browser sessions, the Chrome extension connection, the terminal export folder. *Irrelevant:* the vendor `.xlsx` exports — per-run scratch, regenerated every run, landing on whichever machine did the pull. **A session binds to the machine it started on**, so continuing a conversation from the other computer brings the chat but not that computer's files.

---

# v22 — 2026-08-26 (single machine: the folder is canonical again)

The owner retired the Windows desktop from this workflow and now develops and runs the skill from the Mac alone. v21's multi-machine machinery existed solely to stop two computers producing two divergent run logs; with one computer it is cost without benefit, so it is removed rather than left in place "just in case."

**132. The connected folder is canonical again (owner-set).** The run log lives where the work happens. **The Phase-0 reconciliation step is deleted** — reconciling one copy against itself is pure overhead on every run.

**133. Drive is demoted to a write-only backup**, `stock-analysis/stock-analysis-runlog-BACKUP.md`, overwritten at delivery and **never read as state**: not at Phase 0, not for reconciliation, never treated as current. It exists for machine loss and bridge outages — the bridge dropped twice during the v17–v21 session — and recovery from it is a deliberate act, stated in the run and flagged for the next one. The `disableConversionToGoogleType` requirement is retained: without it Drive converts the file to a Google Doc and destroys every table.

**134. One safety check survives the reversal.** Where the run log is *absent* from the folder at Phase 0, check the backup before creating a fresh one — an empty log where a populated one should exist is a signal, not a clean slate.

**135. The reversal is documented as deliberate, with the restore path.** Rules 126–131 retain the full Drive-canonical design and its verified read/write routes. **Do not re-add the machinery on inference; restore it only if a second machine actually returns.** Left undocumented, a future run would have read the two-machine reasoning in the changelog and helpfully rebuilt what was just removed.

**136. Retained from v21 because they cost nothing and prevent real failures:** paths are never hard-coded (roots are read from the session's folder list — a rename or remount would otherwise break the run), and every entry stamps the machine it was written from (one machine today; the stamp makes any future divergence visible on sight).

---

# v23 — 2026-08-26 (Phase-0 scratch sweep)

**137. Every run sweeps the previous run's vendor exports before pulling new ones (owner-set).** Not housekeeping — a correctness control. Exports arrive as `download (N).xlsx` / `PriceHistory (N).xlsx` and are mapped to reports **by modification time**, so a folder still holding the last run's files is a live mis-mapping hazard: a stale bundle from a different company parses cleanly and yields a confident, wrong valuation. Sweeping first makes that failure impossible rather than unlikely. Swept by **explicit pattern** — never a wildcard — with `stock-analysis-runlog.md`, every `*.skill` and every delivered memo protected, and anything matching no pattern left alone as the owner's.

**138. The delete route is stated honestly, including what cannot be automated.** `device_bash` cannot delete (`rm` → *Operation not permitted*), so the sweep moves files into `_to_delete/`, which always works and needs nothing from the owner. One `device_request_delete_permission` call per session upgrades that to real deletion if granted. **The grant is per-session and requires a human click — it can never be automatic.** The run never blocks on it, never asks twice, and **never reports the folder as "cleaned" when files were only moved.**

---

# v25 — 2026-08-26 (two branches: who pulls the files, and how much of the score is wanted)

Built on **v23**. v24 (batch mode) is not in this line and is not carried forward — the owner judged the added concurrency machinery not worth its failure surface for a saving that was mostly overlap, not retrieval. Nothing analytical moves in v25 either: no valuation, scoring, memo, evidence or backtesting rule is touched. Every change governs routing, scoping and what the user is handed.

**148. Phase 0 asks ONE question — and this reverses rule 73 deliberately.** Rule 73 ("Phase 0 asks nothing") was correct while the only route was agentic retrieval: asking which terminal to use, or whether the databases were ready, was ceremony because the answer never varied. Two things now vary and neither is inferable from a ticker: **route** (the agent pulls, or the owner supplies the exports) and **scope** (full seven-factor run, or F1 only). Both are offered in one exchange, then the run proceeds without further questions. **A request that already answers one part is asked only about the other** — "here are the RKT exports" is route (b), "just the F1 read" is scope (b) — because a question whose answer is on the screen is exactly the ceremony rule 73 removed. *Documented as deliberate so a future version does not restore rule 73 on inference; the precedent is rule 135.*

**149. The manual route is promoted from fallback to first-class, and is now the FASTER one.** v23 treated manual attachment as a one-time post-failure fallback (rule 73/0c), disclosed in the evidence line as degradation and budgeted a **+20-minute penalty**. Inverted. Evidence, from the owner's own runs: the agentic pull stalls at points where a human clicks without thinking — the download dialog, the export confirmation, a report already loaded — and each stall costs more than the click saves; the human also gets faster with repetition and the agent does not. **Route (b) now carries a ≤5-minute pull budget** (a conformance check, not a retrieval), **no fallback allowance and no evidence-disclosure penalty**, and the clock starts when the last file is in hand, never at the request — counting the owner's terminal time as the run's overrun would create pressure to requisition less than the analysis needs. The +20-minute allowance survives only for a *forced* manual attach after a route-(a) failure, where the route was not chosen. Route (a) stays the default absent a preference, because it needs nothing from the owner.

**150. Every required-set row carries its factor and its scope** (data-sources.md §3). The Feeds column is now `**F1 F2 F4 F5** · CORE — …`: which factor's calculation depends on that file, and whether it is CORE (needed for F1) or FULL (full run only). This is the column that turns §3 from a checklist into something filterable, and it is what makes a scoped requisition possible without reading the whole catalogue. The §7 output format carries the scope line in **both** routes.

**151. `references/requisition-manual.md` — the human handout.** New file, printed at Phase 0 on route (b), **filtered to scope**. §3 stays the sole authority for every *setting*; the manual never restates a value and adds only what §3 does not carry: the URL slug, the click path, and — per row — **the setting that fails silently when wrong**. Written for the person at the terminal, not the agent: "double-click the row, single-click only highlights it"; "daily, not weekly — the default is often weekly and it is the single most common silent error"; "the Financials export returns IS+BS+CF in one workbook, do not export three." Carries the two scope presets (F1-only: rows 1, 3, 4, 8, 13 plus 9; full: the profile's Required set) and states that rows 11 and 14 are fetched from public pages and never requested.

**152. Supplied files get a mandatory conformance check** (data-sources.md §6, SKILL.md 0c). A file the agent exported was to spec by construction; a file a human exported was not, and every failure mode is silent — weekly for daily, FDS formula strings for Values, a currency inherited from the previous session, short periods, standardized for as-reported, the wrong share class. **Checked against the §3 row before any number is used, reported as file · expected · found · OK/mismatch**, with a mismatch named and that one file re-requested. **The run never adapts silently to a file it did not ask for** — adapting is how a four-year price window becomes a ten-year conclusion. Balanced by an anti-nagging rule: nothing is re-requested that can be derived from a file in hand or from a certified public route (§9); that route is taken and named in one line.

**153. F1-only is hard-fenced — the integrity rule of this build.** An F1-only run produces a **Factor 1 subscore on 0–10**; the Investment Opportunity Score is also on 0–10, which is precisely why the distinction is enforced rather than trusted. Printed as **`F1 = x.x`** with *not an Investment Opportunity Score* on the same line, every time. **Never entered in the score ledger as a score**, never ranked against a full score (two F1 reads may be ranked against each other, labelled as such). **No BUY/HOLD/SELL** — the verdict vocabulary is triage: RUN FULL / WATCH / PASS FOR NOW. **No exit plan, no buy price, no T1/T2** — `exit_targets()` holds the other six factors at the run's values and there are none, so a target would be fabricated precision of exactly the kind this skill exists to prevent. **No Risk Class** — its three tests draw on F2 and F5. Rationale is the skill's own governing principle: a score is comparable only if its parameters were set the same way, and an F1-only run sets six of seven not at all. **A subset excluding F1 is refused with a reason rather than delivered** — at 10% weight each, F2–F6 without the valuation answer no question worth an export.

**154. Scope reduces breadth, never rigour — and gets its own output shape.** Everything F1 is built from runs at full standard: the year-1 guidance bridge, pre-registered assumptions, four methods across two independent groups, the growth-free requirement, the spread gate, the LOCK and the price-blind wall. Three internal checks survive because they catch F1's own failure modes — the bear-value reconciliation, the symmetric out-of-range treatment including the full bull re-run, and the anchoring audit — plus an adversarial pass scoped to F1. Score expiry still applies, so the Snapshot's earnings date stays CORE. **The deliverable is short-form, not a trimmed memo**: a full memo with six empty sections invites the reader to hunt for numbers that are not there, which is the reasoning that removed the unscored governance row from the scorecard in v18. The omission — which six factors did not run — is stated once at the top, and the verdict closes with one sentence naming what a full run would most likely change.


---

# v26 — 2026-08-27 · the five-entry retrospective (entries #1–#5: RKT, MSFT, BSX, TMUS, NVO)

Every rule below carries the run-log evidence that produced it. Nothing here is a preference.

**155. The skill no longer assumes a US domestic filer — `data-sources.md` §8b is new.** A foreign private issuer files a 20-F and 6-Ks, tags XBRL under `ifrs-full`, reports in its own currency, and files no Section 16 Form 4s. v25 handled none of it. **Evidence: on the NVO run the memo's headline failed-reads line said "no transaction-level insider sweep is possible — Novo is a foreign private issuer and files no Form 4s," and that sentence was false** — nine Article 19 announcements covering 36 transactions were sitting in the 6-K stream and took four calls to retrieve. §8b now carries the five things that change (annual filing, taxonomy, insider record, currency, terminal identifiers), each with its failure mode.

**156. The Article 19 sweep is certified, and "no insider record exists" may not be written without running it** (`research.md` §4). EU issuers disclose every managerial transaction under MAR 596/2014 at full transaction level — name, position or closely-associated relationship, instrument, **nature in prose**, price(s), volume(s), aggregate, date, venue. The prose `nature` field is *better* than a Form 4 code: tax-cover, award-vesting and gift transactions identify themselves without footnote inference. **Evidence: the NVO sweep distinguished a CFO who sold 100% of an LTI award without a tax-cover label from two colleagues who sold 28.6% and 50.0% of the same award with one — a distinction the issuer drew, not the analyst.** `scripts/edgar.py mar_article19()` and `mar_governance()` implement the sweep and the parallel governance pass.

**157. An independent verification read is mandatory before the pre-delivery checklist** (`memo.md` §8.0). The finished memo and `state.md` go to a fresh reader with no memory of writing either, briefed on five defect classes and nothing else: arithmetic recomputed in code, internal contradiction, broken tables, possibly-unsourced assertions, stale cross-references. **Evidence: on NVO it found eight substantive defects in a memo that had already been self-checked — including an index return used for two different date windows, a relative drawdown computed arithmetically in a table where every other row used geometry, and two insider transactions missing from a table that the prose beneath it then cited by name.** None was reachable by re-reading one's own draft. **Rebutted findings are recorded in the run log**, because a verification pass that is never wrong is not looking hard enough — the NVO pass flagged a company-reported "+11% adjusted operating profit" as impossible and the company's own release said 11%.

**158. Horizon dividends come from the issuer's ex-date calendar, never a run-rate** (SKILL.md, warranted-multiple bridge). Only dividends whose **ex-date falls inside the scored window** enter the horizon total return; the dates are read from the results announcement and printed. Where none falls inside, the column is zero and the memo says the horizon price is cum-dividend, so a reader does not read the zero as an omission. **Evidence: NVO's 2026 interim went ex on 14 August and paid on 18 August — nine days before a horizon opening 27 August — and the final 2026 dividend pays in March 2027, after it closes. The first draft carried half an assumed annual run-rate and overstated every scenario by 2.5 points of return.** Semi-annual and interim/final payers are where this bites.

**159. The sensitivity-concentration test gets a DCF-family exemption and, for the first time, a certified response** (`valuation.md` §4). The test is now run on the **rate-neutral residual** — the discount rate held fixed, every other input flexed — and a raw firing on the shared rate alone is a **disclosure, not a failure**. The certified response in every shared-input case: restate the locked range as explicitly conditional on that input and widen its disclosed band to reach every named alternative, printing the score at each end. **Evidence: the test fired on TMUS, BSX and NVO — three consecutive runs, always on the discount rate, because any two groups discounted at the same rate share that rate as their dominant input. A rule that fires on every case it is applied to is measuring the method family, not the analysis.** A genuine failure — a shared dominant input that is not the rate — still demands a third method from outside both groups.

**160. The F2 hard stop names its three options in the question itself** (`scoring.md`): co-select a peer's episodes; own episodes only, marked INCOMPLETE; or exclude a named confound and proceed on the remainder, even at n = 1. A Class-A *proxy* — episodes whose cause is known without a retrievable estimate series — is a labelled variant of the first, never a classification. **Evidence: the stop fired on BSX, TMUS and NVO, and on each run the option set had to be invented at the point of asking, which made the three choices non-comparable.** Raised as a candidate change in entries #3 and #4; fixed here.

**161. Factor 4's weight is 10% everywhere.** `scoring.md` headed the factor at 12% in two places while the formula and the 2026-08-25 re-weighting said 10%. **Evidence: raised as candidate change (1) in entry #2, again in entry #4, and worked around a third time in entry #5.** A documented inconsistency that survives three runs is a defect in the maintenance loop, not in the rule.

**162. `data-sources.md` §8 no longer claims downloads land in the connected folder.** They land where Chrome is configured to save — on the owner's machine, `~/Downloads` (the root). Phase 0 requests access to that path, snapshots it plus `~/Downloads/Claude` plus the connected folder before the first export, and prints `download destination = <verified path>`. **Evidence: entry #3 lost the entire statements-bundle and price-history route to this and recorded it as a failed export; entry #4 found `PriceHistory.xlsx` sitting in a folder the session could not see and settled the question.**

**163. Every recorded coordinate carries its viewport.** `(x,y) @ WxH`, always, and the first click at any new viewport is re-verified by zoom. **Evidence: entry #4's Capital IQ coordinates were captured at 1460×812; replayed at 1512×791 the search-box click at (337,48) opened the Coverage menu — a silent mis-fire, because a menu opening looks like a page responding.** Correct values at 1512×791: search (348,51), Multiples Go (773,215).

**164. `scripts/edgar.py` and `scripts/macro.py` — four documented defects fixed.** `submissions()` returns a **list**, not a dict (cost a call on two runs). `latest_results_8k()` returns a **tuple** `(acc, exhibit_or_None)`, not a bare accession (cost a call). `damodaran_betas()` returned `vintage: None` on **four consecutive runs** — the page renders "Date of Analysis : Data used is as of January 2026" across tag boundaries, so the tag-anchored regex could never match; it now strips tags first and returns `January 2026`. And `mar_article19()` / `mar_governance()` are new.

**165. Hypothesis register: H1 takes its first refuting observation and H4 opens.** H1 (the accounting-return group over-penalises build-phase companies) now stands at **1 confirming / 1 refuting** — MSFT's Group B ran at 65% of Group A, NVO's at **149%**, at a *higher* capex intensity. **The two observations have opposite signs at the same trigger, so the count means nothing until the mechanism is settled;** the untested working explanation is that the sign depends on whether the DCF leg carries a terminal impairment the accounting leg's depreciation schedule does not. **H4 is new and opens at 1 confirming:** *the representativeness rule that disqualifies an own-regression beta on a >3× market-cap swing fires hardest exactly where the own regression is most informative — a stock that decoupled from the index.* Evidence: NVO's own regression measures β 0.35 against an industry 1.024, the rule discarded the measurement, and **the discarded number was worth 4.3 points of score.** Threshold 6 entries · ≥5 same sign.

> **What this retrospective deliberately did NOT change.** The adversarial pass has now failed to revise the score on four consecutive full runs (MSFT, BSX, TMUS, NVO), which looks like a rule that does not work. It was left alone, because entry #5 showed the non-revision can itself be the finding: on NVO the "too high" case moved the score 3.03 → 3.03 because Factor 1 was already floored, which is a fact about the scale, not a soft pass. **A fifth non-revision on a case where the score is NOT floored would be the evidence that the pass needs teeth — that is the pre-registered trigger, and it is recorded here so the next retrospective does not have to rediscover it.**

---

# v27 — 2026-08-27 · closing the industry-beta open item

**166. Three industry-beta sources are required, and the weighting basis of each is named** (`valuation.md` §5.3b, `data-sources.md` §8c). Damodaran (equal-weighted average of firm regressions), Fama-French 49-industry portfolios (value- **and** equal-weighted, computed in-session with an R²), and a named peer set (median / equal- / value-weighted). **Evidence: one industry table was a single point of failure on the input that decided both of the last two verdicts — worth 4.3 points of score on NVO and 2.8 points of F1 on TMUS, and in both cases flagged as the run's largest open weakness rather than fixed.**

**167. The weighting basis is the finding, not a footnote.** Identical industry, identical 5-year daily window, 2026-08-27: **value-weighted 0.528 (R² 0.303, n=1,255) against equal-weighted 1.129.** A 0.60 spread from construction alone. **For a large-cap subject the value-weighted estimate is the apposite one and the equal-weighted one is the disclosure; for a small- or mid-cap the ordering reverses.** This explains the NVO gap completely without either source being wrong: Damodaran's 0.98 is an equal-weighted average over 228 US drug firms whose *count* is dominated by small caps, and Novo is the fourth-largest of them. **On NVO the choice of basis is the difference between base value DKK 211.04 (score 3.0, SELL) and DKK 316.85 (score ≈5.1) — the verdict itself.**

**168. Alpha Vantage is reinstated for `COMPANY_OVERVIEW` only.** v16 struck the connector because every *time-series* endpoint was premium-gated and cost three retries on one run. `COMPANY_OVERVIEW` is not gated, returns `Beta` and `MarketCapitalization` in one small call, and is a per-company beta provider — never a price source, and the v16 strike stands for everything else. **Evidence: it returned 0.349 for NVO against Capital IQ's 0.35, supplying in one call the second-provider corroboration that the NVO memo recorded as its largest evidence gap.**

**169. H1 is re-specified — the variable is balance-sheet coverage, not capex intensity.** As written, H1 predicted the accounting-return group under-values build-phase companies; MSFT confirmed (Group B = 65% of Group A) and NVO refuted at a *higher* capex intensity (149%). Opposite signs at the same trigger means the trigger is wrong. **The mechanism visible in NVO's own output: residual income starts from a book equity that already carries the DKK 55bn-a-year build at cost — book capital is 40.8% of Group A's value — so the accounting lens begins high and the cash-flow lens, which expenses the build as spent, begins low. MSFT is the mirror image: asset-light, economics almost entirely off the balance sheet, so the accounting base cannot reach the value the DCF finds.** Re-specified claim: *the accounting-return group is biased UP where book capital is a large share of intrinsic value and DOWN where it is small.* New single-entry observable: **(Group B ÷ Group A) against (invested capital ÷ Group A equity value)** — predicted positively related. Both existing observations are re-scored against it and both **confirm** (NVO 40.8% → 1.49; MSFT asset-light → 0.65), so the count opens at **2 confirming** and the old capex-intensity trigger is struck. **This resolves an open item analytically instead of spending six more entries on a mis-specified variable** — the same disposal H3 got.

> **What v27 did NOT change.** The locked NVO valuation stands as delivered. A new source is new evidence, and the framework's response to new evidence is a **re-run with an estimate-revision record**, never an edit to a delivered memo — the anchoring rules exist precisely to stop a verdict being adjusted after the fact. NVO's score expires **2026-10-11**; the re-run belongs before that date, and its revision record will name the beta basis as the driver.

**170. The Alpha Vantage peer leg gets a HARD quota budget (v27.1).** The free tier is **25 requests per day across the whole account**, and rule 166 shipped with no cap — `data-sources.md` §8c said "1 call per peer" and stopped there. Now: **1 call per run by default** (the subject's own beta, which is the high-value one — it corroborates the second terminal); **0 more where sources 1 and 2 agree within ~0.3**; up to 4 more only where they disagree; **hard ceiling 5 per run**; every response cached to `/home/claude/<ticker>/av_<SYMBOL>.json` so a re-run costs zero; and the topology block prints `Alpha Vantage: n/25 used this run`. **Evidence: building rule 166 consumed 14 of the 25 in one afternoon — one SPY series, ten pharma peers, three telecom — which is exactly the failure mode a cap prevents, committed while writing the rule that lacked one.** The TMUS check is the proof the default is right: Damodaran's relevered Wireless beta and the Fama-French value-weighted `Telcm` beta both came to **0.584**, so the three peer calls spent there bought nothing the first two sources had not already settled.

---

# v28 — 2026-08-27 — Phase 0 asks nothing again, and four cuts bought with the run log

**Owner-set, from a time-cost review of v27.1 against entries #1–#5.** Two kinds of change: three standing answers that retire the Phase-0 questions, and four removals chosen because the log shows they cost minutes and returned nothing. **No analytical requirement is relaxed:** every pass, table, method and factor still runs; what changes is who is asked, and how much retrieval is spent reaching an answer the evidence had already fixed.

**171. Rule 73 is RESTORED — Phase 0 asks nothing (owner-set 2026-08-27).** Route is fixed to **(a) agentic**, scope to **full**, terminal browser to **macOS**. **This is the explicit owner instruction rule 148 required before restoring rule 73 — not an inference, and not a run deciding for itself that a question looks like ceremony.** The two branches survive and are entered only where the user's own request names one ("here are the exports for RKT" · "just the F1 read on SOFI"); they are never offered, never proposed as a cheaper option, and never chosen by inference. **The full v25 branch machinery is preserved in rules 148–154** — 148 (the one question), 149 (the manual route promoted), 150 (the scope column), 151 (the requisition manual), 152 (the conformance check), 153 (the F1-only hard fence), 154 (scope reduces breadth, not rigour) — **and in `references/requisition-manual.md`** — restore from there if either dimension ever varies again. *Evidence: v25 reversed rule 73 because route and scope genuinely varied; across five entries the owner answered "agentic" and "full" every time the request did not already say so, and entry #5 records the question correctly not being asked at all.*

**172. The terminal browser is the macOS one, selected by PLATFORM (owner-set 2026-08-27).** `list_connected_browsers` → drive the entry whose `osPlatform` is `macOS`; the Windows browser is never driven by this skill. **Select on the platform field — never the display name (user-editable, defaults to connection order) and never the deviceId (changes on extension reinstall)** — hard-coding either is the defect rule 1c prevents for folder paths. One macOS entry → silent selection; **zero → a connection failure, never a fallback to Windows**; two or more → the one browser question that is not ceremony. **Stated honestly in the rule: the Chrome tool layer may prompt for browser choice anyway whenever more than one is connected, and that is above this skill — answer it with the macOS entry, and never report a run as question-free when the tool layer has asked.** *Evidence: two extensions are connected to this account (macOS `6b25328e…`, Windows `a55621d6…`, observed 2026-08-27); before this rule the choice was unspecified and the display names were the connection-order defaults "Browser 1" / "Browser 2".*

**173. The F2 episode estimate axis is retired as the matching requirement, and its hard stop is deleted** (`scoring.md` §3, `research.md` drawdown machinery). Matching now runs on a **cause axis** read from the contemporaneous filing and news stream — guidance reset / demand shock · multiple-only de-rating · exogenous or market-wide — **deliberately the same three classes the bear-cause classifier applies to the modeled bear, so step 1's base rate and step 2's shading measure on one scale for the first time.** The estimate axis is kept as **disclosure wherever the series reaches** and gates nothing. `F2 INCOMPLETE` is demoted to **n = 0** only; **n = 1 is a low-power base rate, not an incompletion**; the run never waits and never enumerates candidates as a question. *Evidence: the stop fired on **three consecutive full runs — BSX, TMUS, NVO** — each time costing a blocking question and a wait, and each time ending `F2 INCOMPLETE` regardless, because the axis needs a consensus series older than the five years FactSet Estimate History reaches. `F2 INCOMPLETE` is the single most repeated qualification in the log. The owner has twice hand-chosen a cause-based classification at the point of asking (NVO's "Class-A proxy", BSX's own-episode branch), which is what this rule makes the default.*

**174. The insider sweep runs once, at company level; the by-named-executive pass becomes conditional** (`research.md` §4). Escalate only where the company-level pass shows material discretionary activity by a named officer — any open-market purchase, or a discretionary sale by CEO, CFO, founder or executive chair — and say in one clause whether it escalated. *Evidence: the one thing `scoring.md` §8 identifies as carrying evidential weight here is open-market buying by informed insiders, and a company-level `form4s()`/`mar_article19()` pass returns every such filing **by construction** — it is the complete filing population, not a search, so the second pass cannot add a purchase the first missed. It can only add tail coverage of divisional officers. The second pass is therefore a redundancy check on the one section that carries **no score weight at all** (0% since v18; 620–2,107 words across the three delivered full memos).*

**175. The 18-month ownership and campaign pass is gated on the vote count** (`research.md` §3, SKILL.md step 16). Structural-futility test first, from the share structure already established at Phase 0b: **≥50% of votes held by one holder, family, foundation or declared concert party → the EDGAR 13D/13G/13F filing leg only**, with the structure and the vote percentage stated as the reason; the press-campaign, investor-letter, proxy-nomination and settlement-history searches — the expensive legs — are skipped. Below 50% the full pass runs unchanged. **The filing leg is deliberately kept under the gate: a 13D can be filed for reasons other than a board campaign, and an exit by a named holder stays informative whoever controls the votes.** *Evidence: on NVO, Novo Holdings held 77.28% of votes on 28.3% of capital; the full campaign search ran and returned exactly what the share structure guaranteed. The finding in that case is the structure, and the structure was already in hand.*

**176. The pre-committed peer set is cut from 4–6 names to 2–3** (`data-sources.md` row 10, `research.md` origin axis, `requisition-manual.md` row 10). v12's principle is unchanged and now binds harder: **comparability beats count — pick the closest 2–3, name why each matches, never pad to a number.** *Evidence: the peer set feeds neither the discount rate (struck v16) nor, since rule 173, a required episode axis; by standing reader preference the delivered memo carries at most one attribution clause from the fundamental cross-check and no standalone peer section.*

**177. The wall-clock marks are NOT re-based for the v28 cuts.** Rules 173–176 are expected to take real minutes out of the lock→delivery window, and the marks stay where v25 set them **so the next entries measure that saving instead of burying it in a budget that moved to meet it.** Re-base only after three entries have run under v28, and cite them. *Evidence: delivery ran over its mark on five of seven recorded runs (91, 78, 118, 66, ~71 against 50/50/50/45/35); a budget adjusted at the same moment as the work it measures would have made that unfalsifiable.*

**Deliberately NOT changed.** **No factor was removed.** Removing any one 10%-weight factor and redistributing moves the score by 0.06–0.42 points across the three scored full runs (smallest: R, mean 0.06) — against 2.1 points for the beta weighting basis on NVO alone (rule 167) and 2.05 across the TMUS beta band. **The factors are not where the time is and not where the accuracy is; the discount rate is both.** The three-source beta stack (rules 166–170) is therefore untouched and remains the best minutes-per-point in the skill: two cached free public files plus, by default, one rationed Alpha Vantage call. The adversarial pass, the independent verification read, the length rule and the 25/50/25 prior are also unchanged, for the reasons the entries-1–5 retrospective §3 records.

**Open, raised by rule 172 and not resolved here.** A **Windows Chrome extension is connected to this account**. v22 made the connected folder the canonical run log on the stated ground that "the owner develops and runs this skill from one machine only," and it says explicitly that if a second machine ever returns, the Drive-canonical design in rules 126–131 should be restored — *then, not before*. A connected second browser is evidence, not proof, that a second machine is in use. **The run log's machine stamp (rule 1b) is what makes any divergence visible on sight; read it at the next Phase 0 before assuming one copy.** Do not restore the Drive design on this evidence alone — ask the owner.

**178. Four pre-existing defects fixed, found by the v28 verification read rather than by a run.** *(All four predate v28 and are recorded separately so they are not mistaken for v28 damage.)* **(a)** SKILL.md carried **two items numbered "2."** in the run-log section giving contradictory delivery instructions — "the folder copy is canonical" (v22, owner-set) against "write canonical first… to **Drive first**" (a v21 leftover that v22 explicitly reversed). The Drive-first item is deleted; **the connected folder is canonical and Drive is a delivery-time backup never read as state**, exactly as v22 set it. **(b)** SKILL.md item "4. 4b." — a numbering artifact, now "4.". **(c)** `scoring.md` §8 carried the subheading **"Insider buying is scored"** inside a section titled *Reported, UNSCORED* and two paragraphs below "this factor no longer carries weight in the score" — a pre-v18 leftover, corrected. **(d)** `memo.md`'s campaign-pass line still said the 18-month pass "still runs in full", contradicting rule 175 in the same build. *Evidence: (a) and (c) are precisely the Group A pattern the entries-1–5 retrospective named — a defect recorded and then worked around instead of fixed — and (a) is the more serious of the two, because a run following the second "2." would write its state to Drive and report a folder write it never made. None was found by writing the edit; all four came out of an independent verification read of the edited files, which is the same finding rule 157 bought with the NVO memo.*


---

# v29 — 2026-08-27 — one factor, one question: Move Realization

**Owner-set, from the owner's own account of how he actually trades.** One structural change and its consequences. **Score = 0.50E + 0.20R + 0.10M + 0.10Q + 0.10S** (weights v4).

**179. Factors D and R merge into R — Move Realization, at 20%** (`scoring.md` §3, SKILL.md, `memo.md` scorecard, `valuation_model.py`). One factor asking one question: **how likely is a +10% move inside six months, what would push it there, how long does it take, and does the balance sheet allow it.** *Evidence, three strands: **(i)** the old F2 scored the probability of a **full** recovery of the drawdown, and the owner does not wait for one — he buys near the bottom and sells into a ~10% bounce, so the measure was aimed at a bar he never reaches. **(ii)** It was pinned by that bar: **F2 hit its 2.5 cap on two of three scored runs** (NVO p<25%; TMUS p=20% on a base rate of 0 of 1, whose single episode the log records as "recovered 280 days, outside the 6-month test" — 280 days to full recovery almost certainly crossed +10% within weeks). A factor at its cap on two of three runs is a near-constant penalty, not a discriminator. **(iii)** The exit machinery had contradicted it since v3: T1 and T2 sell on a partial move while F2 scored a full one.* **The merge also deletes a double-count**: F2's time-to-decisive-evidence leg (40% of it) was defined as "the earliest dated tripwire in the thesis-breaker set" — the same object F3 scored as its catalyst.

**180. The base rate is computed, not matched — `drawdowns.py move_profile()`.** P(the stock touches +10% at any point within six months) over **every rolling window** of the daily series, scored on windows **conditioned on the stock sitting ≥20% below its trailing 2-year high** (the entry condition this profile buys in), with the unconditional rate printed beside it always. **This dissolves the episode-matching problem instead of patching it** — v27.1's hard stop fired on three consecutive runs and v28's cause-axis fix made matching cheaper but not always possible, because sometimes no comparable episode exists. *Evidence: "how often does this stock go up 10% in six months" requires no matched episode, no co-selection and no user wait; it is read off a file already exported. **Validation (corrected — see rule 185):** against the closed-form driftless barrier probability `2(1−Φ(ln(1+m)/σ√T))`, **12 seeds at each of four volatility levels**, empirical means **36.3 / 57.7 / 71.2 / 79.4%** against theory **36.9 / 59.0 / 73.6 / 82.2%** at σ = 15 / 25 / 40 / 60%. **A single path proves nothing here — the per-seed range at σ=15% alone is 24–52%** — which is why the claim rests on seed means; the small persistent shortfall at high σ is the expected discrete-daily-monitoring effect (the closed form assumes continuous observation).*

**181. `effective_n` is the reported sample size; the raw window count may not be quoted as one.** Rolling windows overlap almost completely. **A 10-year daily series yields ~2,600 overlapping windows but only ~21 independent six-month blocks — ~11 once conditioned on the drawdown state.** Where the conditioned `effective_n` falls below 5, score the unconditional rate and say so. *Evidence: quoting 2,600 as a sample size would be precisely the fabricated precision this skill exists to prevent — the same defect as a caveated guess at a trough multiple. It is still an order of magnitude better than the one or two matched episodes it replaces, and that is the honest claim.*

**182. σ sets placement within the band, and caps R at 6.0 where +10% is below ~0.35σ.** The scored bar is fixed at +10% because that is the owner's actual sell trigger and therefore what actually happens to his money; the σ multiple is printed beside it and governs position inside the band. *Evidence: a fixed bar rewards volatility. On a driftless walk, P(touch +10% within six months) runs **37% at 15% annual σ and 82% at 60%** — a 45-point spread bought entirely by shaking harder in **both** directions. Without the cap a speculative name would score a top mark on this factor for being violent, in a long-only book, and Risk Class alone is too weak a counterweight when the factor carries 20%.*

**183. The survivability ladder survives the merge unchanged, now capping R and still feeding Risk Class.** `R_final = min(R, class cap)`. *Rationale: a company that can be forced into a dilutive raise or a fire sale while wounded cannot reliably deliver the move, whatever its base rate or catalyst. The ladder carries no weight of its own — exactly as before — and its A/B/C/D class remains one of the three Risk Class tests, so nothing that depended on it lost its input.*

**184. Capital-trap duration is re-specified as median days-to-move, printed and never separately scored.** `median_days_to_hit` from the conditioned base rate, beside the earliest dated tripwire. *Rationale: the profile's stated concern was always opportunity cost — "capital-trap duration is an opportunity cost, not just a loss risk" — and the honest measure of it is how long the money is committed before the **exit the owner takes** becomes available, not how long a full recovery takes. It is not a subscore because that was the double-count with the catalyst read; where it runs long against the six-month horizon it moves the catalyst read down and the memo says so.*

**Migration.** `exit_targets()` changed signature: `wD/f2` → `wR/r_move`, and `others_contrib` is now `0.10 * (M + Q + S)` alone. **Passing a v3-era `others_contrib` double-counts R and inflates every target** — the docstring says so at the call site. The first v29 memo **prints the score under both weight versions**, and comparison mode **may not rank a v3 score against a v4 score** without restating one. A weight-version change is a methodology delta, never a factor move.

**Deliberately NOT changed.** E stays at 50%. M, Q and S stay at 10% each. The 25/50/25 probability prior, the four-method lock, the price-blind wall, the three-source beta stack, the adversarial pass and the independent verification read are all untouched. **The episode table is still built and still printed** — it is stress context and the bear-value reconciliation's drawdown analogue, both of which survive the retirement of the recovery *score*.


**185. Two bugs in `move_base_rate()`/`move_profile()`, found by the v29 verification read before the first run — and the validation claim they invalidated, corrected.** *(Recorded in full because rule 157 exists on the premise that this pass finds what self-checking cannot, and this is the first time it has caught a defect in the skill's own code rather than in a memo.)*

**(a) Truncated end-of-series windows were counted as misses.** Every window starting within the horizon of the last date was scored as a failure to reach +10% even though its horizon was unobserved — the final window got one forward trading day. **The bias is downward, and it is worst exactly where this factor is scored:** a series ending in a drawdown has *every* conditioned window truncated. Measured: **−2.5pp mean and −6.2pp worst-case on the conditioned branch, and it flipped a band in 2 of 10 seeds** (69.3% → the 55–70% band = 5–6, against a correct 74.2% → the 70–80% band = 7–8) — **0.4 points of final score at 20% weight, from an artifact.** Fixed: the loop breaks once the full horizon no longer fits.

**(b) The `nan` guard did not guard.** `_sigma3()` returns `float('nan')` on a series with ≤60 returns, and **`bool(nan)` is `True`**, so `if s3` passed and `horizon_sigma` and `sigma_multiple` both came back `nan`. **Consequence: the σ cap in rule 182 tests `nan < 0.35`, which is `False` — the cap silently never fired for a short-history name, which is precisely the speculative population it exists to catch** (the Risk Class override contemplates <2 years of trading history). The memo would have printed `+10% = nanσ`. Fixed with an explicit `math.isfinite` check; `trailing_3y_sigma` and `horizon_sigma` now return `None` rather than `nan`, and a `None` σ means the cap cannot be evaluated and **must be reported as such, never treated as "not triggered."**

**(c) The validation sentence in rule 180 overstated its evidence** — it quoted a single path per volatility level, whose scatter (24–52% at σ=15%) is far wider than the effect being demonstrated, and three of its four figures sat *above* theory when both known biases push down. Replaced with 12-seed means. *The general lesson, worth more than the fix: a validation run on one seed is the same defect class as a base rate on one episode, which is the very thing this build set out to remove.*


**186. σ raises the BAR; it no longer caps the score (owner-set 2026-08-27, v29.1).** **Scored bar = `max(+10%, 0.35 × horizon σ)`** (`drawdowns.py scored_bar()`), replacing rule 182's "cap R at 6.0 where +10% sits below ~0.35σ". *Owner's reasoning, adopted: the cap penalised a volatile name for being volatile — it clipped the score however good the catalyst or however wide the valuation gap. Raising the bar instead asks what a meaningful move is FOR THAT NAME and scores the probability of it: ~10.4% at 40% annual σ, ~16% at 60%, ~28% at 100%, and a flat +10% for anything below ~40% σ, where the floor never binds.* The problem being solved is unchanged and still real — on a driftless walk P(touch +10%/6m) runs 37% at 15% σ against 82% at 60%, a 45-point spread bought purely by shaking harder in both directions.

**Two consequences, both adopted with it.** **(a) σ now acts exactly once, through the bar, and rule 182's within-band σ placement is DELETED** — with a σ-floored bar, placing on the σ multiple as well counts the same input twice, which is the defect the anti-double-counting map exists to prevent. Placement in R's band reverts to the general three-position convention; `sigma_multiple` is printed as disclosure and moves nothing. **(b) P(+10%) is printed on every run regardless of the scored bar**, because +10% remains the owner's actual sell trigger and its odds are information even when they are not the scored number.

**Where σ is unavailable**, the bar falls back to +10% and `move_profile()` returns `sigma_floor_evaluable: False`. **The memo must say the floor could not be evaluated — never that it did not bind.** A series too short for a 3-year σ is exactly the short-history speculative name the floor exists for, and rule 185(b) is the standing evidence that a silently-unevaluated σ test reads as a passed one.


**187. The bear-cause classifier's structural limbs move to Factor Q as a gate (owner-set 2026-08-27, v29.2).** The classifier retired with the old F2 in rule 179. Two of its three limbs are durability questions and are restored there: **(i) does the modeled bear rest on a loss of competitive position? (iii) does it imply an out-year (yr-3+) consensus cut >20%?** Either → **cap Q at 6.0**, limb and evidence named, **stated triggered or not on every run**. *The third limb — a multiple-only re-base while earnings hold — is deliberately NOT moved: it says the business is fine and the rating fell, which is Factor S's property and is already scored there. Splitting the classifier by what each limb actually measures is better than relocating it whole.* **Evidence: NVO scored Q = 9.0, its highest factor by a wide margin, on a thesis whose bear case was a dated patent cliff — the same cliff the run log records as the reason EPV was ruled inadmissible ("assumes an exclusivity that ends in 2032 lasts forever"). The durability factor and the valuation section made opposite claims about the same company in the same memo and nothing caught it.** The ROIC−WACC spread cannot catch it by construction: the spread is backward-looking and a structural bear is the forward-looking claim that contradicts it.

**188. The drawdown-conditioning threshold is computed, not fixed (owner-set 2026-08-27, v29.2).** `entry_threshold()` = **`min(today's drawdown, the depth exceeded by the worst 35% of the stock's own history)`** — condition on where the owner is actually buying, floored so the sample never collapses. *Owner's objection, adopted: **the flat 20% of v29/v29.1 was the same defect as the flat +10% bar.** A 20% drawdown is a ~2σ event for a 15%-σ name (almost no windows qualify, `effective_n` collapses) and routine for a 60%-σ name (nearly all qualify, so the conditioning does nothing). **It was also inconsistent with this skill's own episode-qualification rule, which has scaled its drawdown bar at `max(20%, 0.75 × σ)` since v16** — the right idiom was already in the file and the new code ignored it.* The computed threshold needs no σ estimate, works on a short series, and matches **Factor S's existing own-percentile idiom**. **Reported every run:** `dd_now`, the floor, the threshold, and which set it; where the stock sits at or near its highs the threshold is zero and **the memo must say the conditioning is inactive** rather than print a "conditioned" rate that is silently the unconditional one. **Honest limit, stated rather than engineered away: conditioning costs about two-thirds of an already-small sample — ~21 independent six-month blocks unconditional, ~7 conditioned — and below `effective_n` 5 the unconditional rate is scored, with the conditioned one printed as context and the choice named.**


---

# v30 — 2026-08-27 — the score measures what the chart cannot show

**Owner-set.** One deletion, one restoration, and an organising principle that follows from both.

**189. The move base-rate engine is DELETED — `move_base_rate`, `move_profile`, `scored_bar`, `entry_threshold`, `drawdown_series` (v29–v29.2, removed v30).** *Three independent reasons, any one sufficient:*

> **(i) σ-floored, it measured nothing.** With the bar at `max(+10%, 0.35σ)` — rule 186's own fix — P(touch bar) collapses to a **constant `2(1−Φ(0.35)) = 73%` for every name above ~40% σ, by construction.** Un-floored it was a pure volatility readout: 37% at 15% σ against 82% at 60%, driftless. **It could be unbiased or informative, never both** — and rule 186, a correct fix on its own terms, is what removed the only variation it had.
> **(ii) The sample could not place a stock in a band.** At conditioned `effective_n ≈ 7` the 95% CI on a proportion is **±37pp**, against anchor bands 10–15pp wide — the interval is two to three times the band width. **This is the identical objection that retired F2's n=1–2 episode base rate in rule 179; n≈7 was a difference of degree, not kind.** It should have been computed before the engine shipped, not after the owner pushed back.
> **(iii) It duplicated the owner's own work, worse.** Every name reaching this skill has already passed his 10-year chart screen and his technical read. He can see *why* a stock fell and whether the structure repeats; a rolling-window count cannot, and scoring it double-counts his screen.

**190. Factor R is re-specified as Realization: Catalyst & Mechanism, and the four things stripped from the original F3 are restored.** R keeps its 20% weight and its survivability cap; what it loses is the computed leg, and what it regains is the structure that made F3 able to discriminate: **(a)** its own **0–10 anchor table**; **(b)** the **four assessment questions**, including *"could value stay ignored despite full execution?"* — **the value-trap question, which nothing else in this framework asks**, now backed by a gate (**no forcing event named → R ≤ 6.0**); **(c)** the **execution-steps count**; **(d)** the **four cumulative repair-thesis conditions**. *Reasoning: original F3 had the lowest dispersion of any factor (5.0 / 4.5 / 5.5 across three runs). The fix for that is to restore the structure that was stripped from it, not to prop it up with a price statistic. Labelled honestly as judgment — n=3 supports two readings (the question is uninformative, or it was vague and low-weighted so it got scored lazily), and this build bets on the second. **Reviewable after three v30 runs.***

**191. No price-path statistic is delivered, and the episode table is no longer printed (owner-set).** No base rate, no trailing σ, no current-drawdown reading, **no qualifying-episode table.** The episode machinery is **still built in working state** — the bear-value reconciliation needs its drawdown analogue and Risk Class needs the σ test — but it does not reach the page. *Reasoning: the owner reads the 10-year chart before the ticker arrives; printing a worse version of his own work back to him is noise.* **The price-history attribution section (§6, "How the stock got here") is unaffected** — it is causal narrative about *why* the price moved, which is precisely what a chart does not supply.

**192. Standing principle, written into the investor profile: the score measures what the chart cannot show.** Filings, transcripts, estimates, the balance sheet. **The price path is the owner's input, not the skill's output.** *This is the general form of the lesson rules 179 and 189 each learned the hard way, and it is the test to apply before adding any future factor or leg: if the owner can read it off a chart in thirty seconds, the score should not be computing it.*

**Migration.** `drawdowns.py` keeps `load_factset_px`, `episodes`, `episode_table`, `return_windows`, `reaction_cycles`, `ath`, `_sigma3` — all unchanged and all still required. Row 12 (Price History) remains required for a full run but **feeds no score directly.** `exit_targets()` is unchanged: weights v4 (`0.50E + 0.20R + 0.10M + 0.10Q + 0.10S`) still hold, so no re-weighting delta applies between v29.2 and v30 — only R's *construction* changed, which the score ledger records as a factor-definition change and which means **a v29-era R subscore is not comparable to a v30 one.**


---

# v31 — 2026-08-27 — the realization factor dissolves into the assumption it was describing

**Owner-set.** **Score = 0.60E + 0.20Q + 0.10M + 0.10S — four scored factors.**

**193. Factor R is DISSOLVED, and the reason is that its core measure was circular with E.** Recognition dependence — the share of the base-case horizon return coming from the multiple re-rating rather than the metric growing — resolves to `⅓(Xw/X₀ − 1) ÷ [⅓(Xw/X₀ − 1) + g]`. **Both inputs, the valuation gap and the forecast growth, are already E's own.** It was not evidence; it was a re-arrangement of E's numbers, and scoring it at 20% double-counted E with extra steps. *Owner's question that produced this — "isn't it better if we use this in F1?" — was right in instinct and the algebra confirmed it more harshly than either of us had put it.*

**194. The catalyst judgment moves to the CONVERGENCE FRACTION `c` in the horizon-price bridge — the slot where recognition mechanically operates.** The base exit multiple was `X₀ + ⅓(Xw − X₀)`, and **that ⅓ was a blanket assumption that a third of the valuation gap closes in six months whether or not anything makes it close.** Now: **c = ½** with a dated forcing event inside the window that changes reported numbers, the mechanism already partly visible; **c = ⅓** default; **c = ⅙** with no forcing event, or poor discoverability (thin or falling coverage, low institutional ownership, small float, a control block that removes any forcing mechanism); **c = 0** with no credible mechanism at all, multiple held flat and said so. *The judgment is unchanged from the old Factor R — it now moves the horizon price in the units the valuation is built from, and it is MORE visible than a factor score, not less: "⅓ cut to ⅙, no dated catalyst and 80% of the base case rides on re-rating" says more than "R = 4.5."* **The skill already permitted this** — "a different fraction requires a named re-rating catalyst with a date" — and nobody had walked through the door.

**195. Convergence sensitivity is mandatory and delivered in the body: the score at c = ⅙, ⅓ and ½.** *`c` is now load-bearing, and it is a judgment. This is the same discipline beta already carries, for the same reason: where a verdict flips across the plausible range of one judgment, that is a verdict about the judgment, and the reader is entitled to see it.* **Recognition dependence is printed as a diagnostic and an input to choosing `c` — never scored** (rule 193).

**196. Factor Q rises to 20% and becomes the single home for structural harm.** It now carries the economic-spread and moat read (unchanged), the **structural-bear gate** (v29.2) and the **survivability ladder relocated from the retired R**. *Owner's reasoning, adopted: Q is "durability and terminal-risk protection", its 9–10 anchor already read "fortress finances" and its moat inventory already listed "balance sheet" — the formal ladder belongs with them rather than in a second place. Consolidating means one factor answers "can this company be structurally hurt" instead of two.* Risk Class still reads the survivability class directly, unchanged. `Q_final = min(Q, class cap)`.

**197. The guidance hit-count cap is replaced by a MEASUREMENT.** For each of the last 8 guides compute `actual ÷ guided midpoint − 1`; report **mean error (bias)** and **dispersion**, **quarterly and annual separately**. The **bias adjusts the year-1 anchor** (a management that guides 6% low is highly informative — you add 6%); the **dispersion widens year-1's bear and bull legs**; and where the errors have no stable sign or fewer than 4 guides exist, **the guided figure is not used as the anchor at all** — year 1 is built from the latest reported quarter annualised, with the disqualifying record named. *Owner's objection, adopted: a poor record should not mean "shade the guide", which was vague. But discarding throws away information — a consistently biased guider is an edge, not a problem. **Evidence: the BSX run recorded 16 of 16 quarterly metric-hits against two annual cuts. A hit-count reads that as a perfect record and applies no adjustment; the divergence between the two horizons was the entire finding.*** The old cap had no home once R dissolved, which forced the question.

**Migration.** `exit_targets()` is weights v5: `wE=0.60, wQ=0.20`, `q_score` replaces `r_move`, and **`others_contrib` is now `0.10 × (M + S)` alone — passing a v29-era value double-counts Q and inflates every target.** The convergence fraction lives upstream inside `hp_prices`, so the mandatory sensitivity is produced by running `exit_targets()` once per `c`. **The first v31 memo prints the score under both weight versions** (v4: 0.50E + 0.20R + 0.10M + 0.10Q + 0.10S; v5: 0.60E + 0.20Q + 0.10M + 0.10S), and comparison mode may not rank across versions without restating.

**Deliberately NOT changed.** The 25/50/25 prior, the four-method lock and its spread gate, the price-blind wall, the three-source beta stack, the adversarial pass, the independent verification read, and the length rule.

---

# v32 — 2026-08-27 · Route (c), public sources only

**One addition, fenced.** A third retrieval route that uses no browser, no terminal session and no machine of the owner's awake, so a list of names can be triaged unattended. **Rules 198–204.** Nothing in routes (a) or (b) changes; "analyze BSX" behaves exactly as it did in v31.

**The fence is the design.** Route (c) is entered on the literal sentinel `SCREEN-F1 <TICKER> route=c`, emitted by the `stock-screen` orchestrator and by nothing a person would type. **Rule 199 is the load-bearing one: the fence is on the sentinel, never on availability.** A route-(a) Phase-0 connection failure still stops the run and never falls through to public sources — otherwise a dead FactSet session silently converts a run the owner believed was terminal-fed into a screen, and the route stamp is the only thing that would ever have told him.

**Route (c) is F1-only by construction, not by choice (rule 200).** M needs the Estimate History revision series, S needs short interest and the five-year multiple percentile; neither has a public equivalent. Q's ladder is partly reachable and still does not run, because a factor built from a different evidence base is not the same factor. **Rule 201: a route-(c) F1 ranks only against another route-(c) F1** — parameter discipline applied one level up.

**Certified, not asserted.** Every route was executed in-session on 2026-08-27, and two blind agents ran a full F1 on BSX and TMUS through it.

- **Price history is the headline.** `public_px.load_public_px(sym, 10, 'c')` reproduced **every dated figure** in the delivered TMUS and PEG route-(a) memos — all-time highs, depths, benchmark moves, relative depths and recovery days, exactly. **`field='a'` reproduced none of them**, which settles a question that had been assumed on both routes: **FactSet Price History's `Price` column is the RAW CLOSE, unadjusted for dividends.** A split inside the window invalidates it, so `split_guard()` is mandatory and raises rather than warns.
- **XBRL is deeper than the terminal, not shallower** — every owner-earnings primitive back to FY2009 against FactSet's 25 periods.
- **The beta stack gained sources.** Four independent estimates where route (a) had one on BSX, because Capital IQ was down that day.

**Rule 202 was wrong when first written, and the certification is what caught it.** The draft said `COMPANY_OVERVIEW` is fetched to disk and script-printed. **Two agents, blind to each other, independently reported the same defect and took the same deviation:** the connector is an MCP tool, its payload — market cap, PE, analyst target — lands in the transcript before any script can touch it, and no API key exists to curl with. *As written, the rule guaranteed the wall breach it existed to prevent.* Replaced: **both AV calls are post-lock; the own-beta leg is an in-session regression on the certified feed**, which prints its own R², standard error and window sensitivity — strictly more rigorous than the provider field, and free. **202a** names the window (5-yr daily, monthly printed beside it — worth 1.9 points of F1 on BSX). **202b** gives the pre-lock relevering procedure, which was circular and undefined.

**Two script defects the certification surfaced, both silent, both fixed.**

1. **`edgar.filing_files()` returned a listing with no documents in it and `exhibit_text()` returned an empty string rather than raising.** On BSX's two newest 8-Ks — the Q2'26 earnings release and the cyber 8-K — `index.json` carries only index and wrapper entries, so the failure *does not look empty*. **This silently drops the current-year guidance, which is the year-1 anchor of the whole valuation.** Entry #4 logged this as a candidate change and it was never applied. Now: wrapper-only listings are treated as empty, `-index.htm` is parsed for documents in the accession's own directory, and an empty result **raises**.
2. **`valuation_model.dcf()`'s signature invites a debt double-count** — `net_cash` belongs only to an enterprise stream at WACC; passing net debt while discounting an equity stream at the cost of equity charges it twice. Caught mid-run on TMUS, worth **$81.90/share**. Docstring warning added; the rule was always in SKILL.md's rate-matching table.

**Deliberately NOT changed.** The 25/50/25 prior, the four-method lock and its spread gate, the price-blind wall, the adversarial pass, the independent verification read, the length rule, and every scoring weight. **Route (c) changes where the data comes from and nothing about what is done with it.**

**Yahoo Finance is not a certified source and the reason is recorded so it is not re-proposed:** HTTP 429 from the container *and* the device VM, cookie-seeded or not, on every attempt — both egress through datacenter address space. It works from the owner's own browser and is a route-(a) convenience only. Stooq returns HTTP 200 carrying a JavaScript bot-challenge page — a silent failure of exactly the canvas-read kind.


---

# v33 — 2026-08-29 · Two factors, and four rules the certification pair proved were ambiguous

**Score = 0.70E + 0.30Q.** Factors M and S are dissolved. Rules 205–212; register rows H5–H7 opened. **v33 scores are not comparable to v31 or v32 — see Migration in SKILL.md.**

**S went because it did not discriminate, which is a better reason than the one we started with.** Across six delivered memos it scored 8.0, 8.0, 8.0, 8.5, 6.8, 6.0 — **four identical, an entire spread of 0.25 points of a 10-point score.** *(corrected v64 / P8.32: **three** identical, not four. The list is the correct object and the count was the error — mean 45.3 ÷ 6 = 7.55, × 0.10 = 0.755, "roughly +0.76", and the stated 0.60–0.85 contribution range needs the single 8.5. A four-8.0 list gives 0.747 and a maximum of 0.80, contradicting this same sentence. The historical wording is left standing because this is a release record; the correction is here because this was the last surviving copy of the wrong count.)* It was a constant of roughly +0.76 added to every name. The overlap with E was real (r = +0.72, both driven by the same current multiple) but weaker as an argument, and it is stated as the weaker one: S's expectation bar compares the multiple to its own five-year range while E compares it to the warranted multiple — related, not arithmetically identical the way retired R's measure was. **Deleting S and M and renormalising left the ranking of all six delivered names unchanged.** Its three reads move intact to `c`'s receptivity axis (205).

**M went for the opposite-looking reason and the same underlying one.** M correlated **−0.58** with E, which reads as independence and is not: a business decelerating is *what makes a stock cheap*, so M read the operating trend directly while E read its consequence through the price. One fact, entering twice with opposite signs, netting out according to the weights rather than the evidence. **On BSX the same observation — growth falling 22.8% → 7.5% — was charged three times:** the bear growth path, the probability ledger, and M = 2.0. Acceleration → the growth paths, where it was already implicit and is now printed; dispersion → the year-1 anchor's leg width; revisions → the anchor's bias term; **leading-indicator divergence → a cap on E at 6.0** (206), the one component carrying information E lacked, because it is what falsifies the guidance that E is anchored on.

**Four ambiguities the route-(c) certification pair exposed, all closed.**

- **207 · Same-metric.** "The same forward metric and the same forward period" admitted two readings, and **two blind agents took opposite ones.** Worth 5.3% of the current multiple on TMUS ($40,347m vs $38,311m of denominator), which propagated to the warranted multiple and every exit. **NTM measured from each date now governs**, and the metric roll prints as its own line in the decomposition so the growth contribution is never silent. The frozen reading made BSX's six-month base return 100% multiple-driven by construction — an artifact of the convention, not a fact.
- **208 · Ledger.** A move may not cite the document that sets the base case — a +5pp bull move on *"the FY2027 targets were raised"*, in a run whose base case was *"management delivers the FY2027 targets"*, is one sentence counted twice. And where two dated documents bear on the same variable, **the more recent governs**: a July print supersedes a February capital-markets release on demand.
- **209 · Bear adequacy.** The old rule tested the bear against the current price, which is a cliff on an arbitrary boundary — price + $2 forced a re-run then scored asymmetry 10; price − $2 scored 10 on a $2 denominator. **The pathology was never "bear above price", it was "bear too close to price."** The test now never mentions price: the bear stands only if it is at or below the shallowest of three references (structural floor, drawdown analogue, market-implied bear), and on failure is replaced by that shallowest — the most optimistic — reference. **It binds on BOTH rails**, because the holding-period leg is 70.6% of E when asymmetry is `n/m` and fixing only the intrinsic value leaves the larger channel broken. The market-implied bear is a reference and a mandatory sensitivity, **never the default** — the reverse-DCF rate is a residual that absorbs every model error, so running the bear at it by default would compound mistakes rather than correct them. Never blended: a weighted mix has no principled weight and averages away a disagreement this framework otherwise states.
- **210 · Drawdown analogue.** Applying a historical drawdown percentage to *today's price* stacks a fresh fall on one that already happened — on TMUS it implied **−54.8%** from the two-year high off a −32% analogue. **The base is the trailing two-year high**, which is already what `drawdowns.py` qualifies every episode against; the old base made the analogue the only object in the machinery anchored differently from the episodes it derives from. Where the current drawdown already exceeds the worst completed episode, the analogue does not bind — **and saying so is the finding.**

**211 · The EPV earnings base is defined.** Two runs produced structural floors 7% apart ($143.36 vs $167.16) on identical discount rates; the whole gap was an undefined earnings base. Now: reported EBIT, trailing 8 quarters, marginal tax, and a **closed** four-item add-back list, each requiring a dated source. SBC and acquired-intangible amortization are explicitly never added back. The full bridge prints. This matters because the floor is a reference in 209 — the test is only as stable as its references.

**Deliberately NOT changed.** The 25/50/25 prior, the four-method lock and its spread gate, the price-blind wall, the adversarial pass, the independent verification read, the length rule, route (c) and its sentinel fence.

**The acceptance test, and it is not optional.** Under v31/v32 the same company on the same day scored **F1 7.4 and 8.8** across two data routes, from rules that permitted both readings. **Re-run TMUS under v33 from both routes; if the F1s do not converge, the rules are still under-specified and v33 is not finished.**


---

# v34 — 2026-08-29 · The answer to v33's failed acceptance test, plus three connectors evaluated by test

**v33 failed.** The TMUS pair printed **F1 = 6.0 on both legs and the equality was manufactured** — the rule-206 cap bound on both and clamped 6.4 and 7.0 onto one headline while base IV sat 14.3% apart, bull 15.0%, and the two bridges ran in **incommensurable metric systems**. The override clause written into the test before it ran — *a converged score built on disagreeing inputs is a FAIL* — fired against a rule written hours earlier. **The test worked exactly as designed, on its author.**

**What v33 did close, verified by the pair:** NTM windows identical from each date; probability sets **identical** at 30/45/25, both legs independently exercising 208(a) to bar a management-document bull move; drawdown analogue $185.52 vs $185.56 with both stating the rule-210 finding; beta 0.46 vs 0.48; year-1 anchor 1.2% apart; **and the EPV earnings base exactly converged — trailing-8Q EBIT 37,648, identical add-back judgments under the closed list, normalized EBIT $19,389m on both legs, a 7% gap closed to zero.** The four rules v33 closed were the right four. They were not all of them.

**F1 → rule 213 · Group weights anchored.** The largest dispersing input. Two blind agents hit the same >107% spread, named the same disputed assumption, and weighted 40/60 and 55/45 — both defensible under "weight explicitly with a stated rationale." That carried **~10–11pp of the 14.3% base gap**; at a common 50/50 the bases land ~3.6% apart. Now: **start 50/50, move in 5pp increments each citing one defect from a closed list** (TV share >75%, β-blend R² <0.10, group base violating the EPV floor, year-1 not tied to a measured 8-guide record), **hard cap 60/40, and the 50/50 base prints beside the chosen weights.** The 25/50/25 design pattern applied to the last large free judgment.

**F2 → 207b · The bridge metric system is named.** 207 pinned the window and left the unit free; one leg bridged EV/NTM-EBITDA, the other P/NTM-owner-earnings, and every downstream object inherited a different unit. The metric is now **the guided headline metric at the level it lives** — enterprise → EV bridge, per-share → equity bridge — inherited by every multiple, trough and percentile, with conversion factors printed on any cross-system object, and the pro-rata straddle named for cash-guiding issuers.

**F3 → 209a · Three seams, found independently by both legs.** The rule-202 pattern repeating. **(i)** The test was one-sided — an arbitrarily deep bear passed. Now two-sided: `deepest ≤ bear ≤ shallowest`, symmetric replacement path. **(ii)** The backstop could replace a **passing** bear (worth ≈1.0 of uncapped E), and its target was misnamed: it reads the **shallowest** reference below price, matching the rule's own replace-with-the-most-optimistic philosophy. **(iii)** The `n/m` arithmetic was unnamed — redistribution vs zero-leg differ by **1.05 of uncapped E**, measured. Pro-rata 0.706/0.294 mandated, zero-leg prohibited.

**F4 → 205 · A scheduled print is a forcing event only where it RESOLVES the thesis variable.** Both readings were defensible against the rung's own example text; every six-month window contains prints, so the permissive reading makes ⅓ unreachable. Worth one rung of `c`.

**F5 → 211b · The floor's rate inputs pinned.** 211 closed the earnings base to *zero* difference and the floors still landed 8.2% apart — β agreed to 0.02 while WACC sat **27bp** apart on $87.6bn of net debt. Cost of debt, weight basis, one shared marginal tax rate, and the valuation-date compounding convention are now defined. **The build-up was pinned at beta and loose everywhere downstream.**

**F6 → 206 · Dispersion defined exclusively** as the stdev of residuals from the OLS trend of YoY growth over 8 quarters — the legs measured 2.35pp and ±1.3pp on the same quarters. The four M-band calibration points are recomputed under it before any cut-point is asserted.

**F7 · Cap-bound sensitivities print `capped (uncapped)`.** When the cap bound, every mandatory sensitivity printed 6.0 and the disclosure machinery went dark — while the cap alone produced the headline convergence. **Both legs invented this fix independently.** The bear growth path is named as the one sensitivity that escapes.

**F8 · H6 unconfounded from H7.** `old E` is now the uncapped E with the anchor's widening and bias terms removed, cap excluded. Under the corrected spec the first entry reads Δ≈0 on both legs — claim supported, count not incremented.

**Connectors — each evaluated by test, results in `data-sources.md` §12.**

- **Firecrawl · CERTIFIED, and it closes the last open route.** `firecrawl_search` → `firecrawl_scrape(parsers:["pdf"])` returned the **full LSEG StreetEvents edited transcript** for TMUS Q2'26 from a free issuer-hosted URL in two calls and zero screenshots. **Row 13 was the only uncertified route left after entry #7 and it is a CORE F1 file.** This is now **primary on both routes** — it supersedes the FactSet pane, which returns nav chrome to page-text and does not error. The route is **tiered** (issuer LSEG PDF / third-party edited / none) and the provenance line names the tier: TMUS returned tier 1, BSX tier 2. Firecrawl is also the certified fallback fetcher — Yahoo returns 429 to both the container and the device VM and 200 through its proxy — and `firecrawl_monitor_create` gives thesis-breaker tripwires a firing mechanism for the first time.
- **Composio · BROKERED, not connected.** It reaches exactly the struck list — EPS revisions, FINRA short interest, institutional holders. **Nothing is connected**, so the topology is unchanged and route (c) keeps the mechanism-axis-only stamp. `BENZINGA_GET_CONSENSUS_RATINGS` stays inadmissible pre-scoring: a connector does not change what a number is.
- **Playwright · TESTED AND REJECTED.** `browser_navigate('https://my.apps.factset.com')` landed on `auth.factset.com`, title "Sign in". **Fresh context, no cookies, cannot drive the terminals** — which was the only reason to want it. Logging in inside it is worse than the gap: entry #1 records a FactSet session disconnected by a second login. For public JS-rendered pages Firecrawl is strictly better because it needs no machine.

**Weights unchanged: 0.70E + 0.30Q.** **v34 has not passed an acceptance test.** Re-run the TMUS pair; only on a PASS spend the reserved clean name (**CHE**, pre-registered 2026-08-29T20:01:15Z).

# v35 — 2026-08-30 · The answer to v34's failed acceptance test (WDC pair, entry #11)

**v34 failed — differently, and better.** The WDC pair (the first genuinely clean-name test: two data-availability mentions in the tree, no analytical content, legs blind to the design) printed **F1 = 0.0 on both legs and the equality was manufactured by the anchor-table FLOOR** — the mirror of v33's cap. Four of eight pre-registered input tolerances failed: EPV floors **$151.44 vs $66.69 (77.7%)**, beta **1.20 vs 1.45**, locked bears 18.4% apart, the adequacy test binding on one leg only. **Every v34 fix held** — weights identical 55/45 with the same defect cited and the 50/50 base printed; one metric system; identical n/m redistribution; c = ⅓ both for the same stated reason; the 8Q EPV base identical to the dollar across two data routes; 211b's pins matched; acceleration identical to the decimal. The pair exposed the layer beneath the fixes, plus one v33 drafting defect and one pre-v34 seam TMUS never touched. Full comparison, convergence-vs-coverage split and drafted fixes: `v34-acceptance-WDC-2026-08-29.md`.

**C1 → 211 · The annualization is stated, counted, and gated.** "Trailing 8 quarters, summed" never said ÷2 — the step lived in the TMUS worked example, which acceptance legs are told not to copy; one leg capitalized the two-year sum as an annual flow (**2.0× of a bear-adequacy reference**). Now: the Window row states the ÷2 (× 4/n for a ≥6 clean run), the bridge print names the ÷2 and the **current-diluted count** (a leg's bridge quietly used a FY-average, ~1.5%), and **`epv_floor()` owns the arithmetic under a conformance-gate check** — the rule-214 class, extended to a step that had lived in an example.

**C2 → 211 · Sign symmetry.** The closed list was charge-only; a +$201M litigation gain stayed in one leg's window. Each item now applies in mirror to disclosed one-time gains, same sourcing, same ≥3-of-8 disqualifier.

**C3 → 202c · The beta stack has a precedence order, on every route.** The >3× cap trigger objectively fired; one leg ran the override, the other blended 202a, both flagged the unordered conflict — β 0.25 apart on raw estimates that agreed almost exactly. Now: triggers assessed at Phase 0b on every route (route (c): a code-computed **ratio-only** check, wall-safe); fired → bottom-up replaces both legs everywhere, 202a yields; the **industry composite = the mean of the named apposite-basis (VW) sources, relevered** — the unwritten combination step was the last 0.05; the band spans every printed own regression; an upward->3× firing is recorded beside H4 as its mirror case.

**C4 → 208(c) · The guide record has one channel.** The measured record enters through the year-1 bias term and 213's defect row 4 — never a ledger move (the pair read 208(a) both ways: 0 moves vs −5pp on five guide-beats the anchor had already consumed).

**C5 → 206 · One word: population (ddof 0).** The legs split 18.7 vs 17.5pp — exactly √(7/8) — on identical residuals. The four M-band recomputations adopt it; WDC's point (accel −20.1pp · dispersion 17.5pp) is recorded, not banded.

**C6 → F7-floor · The floor manufactures agreement exactly as the cap does.** Below the lowest band edges every sensitivity printed 0.0 and two disagreeing runs produced one headline. Raw-PW pairs now print beside floored subscores — both legs invented this independently, as both TMUS legs invented `capped (uncapped)`.

**C7 → 40c · The trough/percentile/cut objects are route-scoped constructions** — observation-percentile (NM-excluded) on route (a); the realized-forward ladder the WDC route-(c) leg invented, adopted verbatim, on route (c); scoped-run full-scale cut = the bracket bound, named. **C18:** the bull exit is never below the base exit — the cap inverts on overvalued names and the named-argument escape now governs explicitly.

**C8 → 216 · Corporate actions sever the price series, on BOTH routes.** No rule covered a spin in the raw-close series: split_guard raised at −28.7% on route (c) (which severed), route (a) has no guard and qualified an episode straddling the distribution — analogues $376 vs $454. Severance at any >10% gap (`SEVERANCE_GAP`); pre-event borrowing only through the ≥50%-segment test, measured on the **latest reported quarter** at the episode date (the legs also split quarter-vs-fiscal-year).

**C9/C10 → 197-q, 207b · The quarterly-only guider is constructed, not improvised.** One bias channel (the headline metric's own error at the guided quarter; components tie-out only — the legs split EPS-level vs revenue-channel, ~5% of the anchor), a named default glide for the unguided quarters, and the straddle weights by **calendar days** (day- vs month-weighting was 2.3% of the denominator).

**C11 → scoring.md · The v18 "asymmetry = 0" leftover is deleted** — it contradicted 209a(iii) and the gated code by exactly 0.85×; both legs flagged it independently, the third consecutive pair to find a live prose/code contradiction.

**C12 → the gate grows to 13 checks** — `epv_floor` annualization, signed add-backs, and `dcf()`'s rev0/growth[0] behaviour (the `Scenario.rev0` docstring said year-1 while the code treated it as year-0; the route-(c) leg caught it; docstring corrected). **And the scoped-run spec now actually names the Monte Carlo diagnostic** — the v34 changelog claimed this and the spec text was never edited.

**C13–C17, one line each:** §12a gains a **tier-2p** rung (gated/partial third-party), **pre-lock chrome hygiene** with the exposure-inventory audit form, a 2-query search cap (a tier chase spent 11 credits against a 3–4 budget) and a per-run credit line (the monthly counter is unfillable in-session — both legs); the marks table gains a **(c)·F1-only row** (≤15/≤25/≤40, seeded from entries #9/#11) and an isolated-leg note; the terminal-margin **ceiling document is a named requisition object on both routes** with its unit basis bridged (one route read a ">40%" target the other never surfaced); scoped-run defaults are written down (bracket-bound full-scale cut, guidance-only revision term, segment-share-unverifiable → episode excluded, research.md not read and stamped); ω pinned at 0.85-unless-argued (0.75/0.85/0.90-by-scenario vs 0.85-flat was 18% of the RI method); the sweep defines "stray .csv" as vendor residue; context rule 5 blesses the POST-LOCK QUARANTINE store; the c-sensitivity adds **c = 0** where recognition exceeds ⅔; rule 205's print clause is direction-neutral; the FactSet transcripts pane's in-pane UI correction lands in §8; unattended route-(c) runs get a named UA convention.

**Deferred, deliberately — the report's design questions, owner's call, not patched:** EPV-at-cycle-peak (whether 209's reference set should print mid-cycle EP beside the floor); 209a replacement selecting a reference above the locked base on extreme names (n/m-with-flag vs re-examine); whether Group 2 may share Group 1's year-1 anchor when independence is claimed on the value driver; serial-monetization mechanics. **The largest freedom left open by design is the scenario lattice** (leg probabilities, terminal points within their corridors) — entry #11 measured it at 6.7–18.4% of locked values *with* an offsetting rate error now removed; if the next pair misses on lattice freedom alone, the named next fix is 213's midpoint-prior pattern applied to the terminal points.

**Weights unchanged: 0.70E + 0.30Q.** **v35 has NOT passed an acceptance test.** Run the pair on the next clean name — **SPOT** (owner-set ladder: SPOT → POOL → MUSA → CASY; SPOT is also rule 215's first live `ifrs-full` test), preferring names priced near their modeled range (entry #11's test-power note). TMUS and WDC are spent — both now print their answers in this rulebook.

# v36 — 2026-08-30 · The deterministic layer moves into code, and the test becomes cheaper than the failure

**No company scored (entry #12). Motivation, from the failure census:** across entries #9 and #11, every measured divergence was the same species — an arithmetic step or combination rule specified in prose and re-derived per run by a language model (the ÷2 in a worked example; a beta stack with no precedence; an unnamed ddof; an unnamed bias channel). None was an analytical disagreement. The rulebook's own maxim — *you cannot fix this by instructing the model to be more careful* — had been applied only to constants. v36 applies it to the pipeline, and changes the test so ambiguity is found for the price of a quiz instead of a spent clean name.

**Rule 217 · `scripts/f1_engine.py` — the deterministic layer, in code, certified.** A run's judgment produces `inputs.json` (method cells — themselves from `valuation_model` functions — weight-step citations, ledger moves, NTM metrics, exit inputs, the three 209 references, flags); **everything downstream is read from `run()`**: the 202c beta blend and band, rates, the 213 weighting with locked and 50/50 values, day-count straddle and 197-q glide, warranted multiple, all three exits with the C18 ordering clause, horizon prices, the 209/209a adequacy outcome, both PW legs, subscores, F1 with n/m redistribution and cap/floor handling, the reverse-DCF rate, and the whole sensitivity suite (c-ladder incl. the conditional c = 0, MIB, 50/50 and cap-end weights, band re-locks). Hand-deriving an engine-owned quantity is a defect whether or not the number matches. **The conformance gate now runs 14 checks, including the engine's 10 embedded controls — the WDC pair's published chain (entry #11), spent-name numbers as controls exactly as rule 203 uses TMUS and PEG.** Two legs' `inputs.json` files diff directly, so an acceptance comparison collapses to a file diff plus the judgment narrative.

**Rule 218 · The SCREEN determinism profile.** A batch exists to rank names identically; freedom that improves one read disperses the list. Under the sentinel: point scenarios from named constructions (no lattices), terminal corridors with midpoint defaults (expansion: midpoint[trailing actual, C15 ceiling]; giveback: midpoint[10-yr mean full-year margin, trailing actual]; 1pp cited steps, cap ±3pp, midpoint printed), ω fixed at 0.85, probabilities = prior + ledger only. Four judgments remain: primitives sourcing, ledger moves, corridor-step citations, the `c` mechanism read. Deliberately crude — RUN FULL is the answer for anything the crudeness hides; rule 201's fence already isolates these scores.

**The acceptance test is redesigned (standing order, Migration section).** (1) **Tabletop pair** (`references/tabletop.md`, 32 construction questions): two blind agents answer from the rulebook alone; any divergent answer is a rulebook defect fixed before a live pair is spent — the last three rounds' findings were almost all quiz-catchable. (2) **Twin route-(c) pair on a BORING clean name** (same data world → divergence is pure rule ambiguity; ladder re-ordered for certification: **POOL → MUSA → CASY, with SPOT moved to the end as the IFRS extension test**). (3) **One (a)/(c) pair** — now testing exactly one thing: the route seam. On a PASS, v36 ships **inside its certified envelope**; hard shapes (IFRS, corporate actions in-window) wait for extension pairs. On a FAIL, diff the `inputs.json` files.

**Rule/rationale split, begun conservatively.** Seven measured-case blocks moved to `references/evidence.md` (never runtime reading), the version-narrative header compacted to an index, and a **runtime reading map** added so no leg re-derives the reading list (F1-only runs read neither `research.md` nor `evidence.md`; the map changes no rule). Deliberately conservative: deeper extraction risks orphaning cross-references, so it proceeds only behind passing tabletop pairs. The larger runtime saving comes from the engine itself — the WDC legs spent their verification harnesses (74 and 62 hand checks) proving arithmetic the gate now proves once.

**Honest lines.** v36 is exactly as untested as v34 was when it shipped. The engine owns the downstream chain; method cells still come from `valuation_model` calls made by the leg, and the full attended run keeps its lattice freedom (218 removes it for screens only). The first tabletop pair runs before anything else — including before this version's own twin pair.

**Weights unchanged: 0.70E + 0.30Q.**

**Tabletop pair #1 — run 2026-08-30, on this version's draft tree, before packaging.** Two blind agents, 32 construction questions, rulebook only. **Result: 32/32 answers converged** (several verified by both agents running the engine — the engine arbitrating prose questions is the design working). Zero divergences; **four defects found anyway**, three by convergent flags and one by the protocol's third-opinion check: **(T1)** the beta band's spanning set is now "estimates KNOWN AT LOCK" — both agents flagged that a post-lock corroboration figure arguably widened it (the WDC legs had widened; the at-lock reading now governs and the corroboration prints beside). **(T2)** 40c's scoped full-scale cut named neither bracket end — now: the qualifying episode's own measured cut, else the 0.10 floor, stated E. **(T3)** the changelog had claimed the dividends cadence-E fix and **the rule text was never edited** — both agents read the un-edited rule identically strictly; the third-opinion catch landed the clause (the mc()-defect class, caught by the new instrument instead of a spent name). **(T4)** 218(ii)'s giveback "ceiling" wording tightened to "the corridor's top." Results paper: `v36-tabletop-1-2026-08-30.md`.
