# How the pipeline evolved

This project went from a written rulebook to a tested, gated codebase in about four weeks
(mid August to early September 2026). Every release is logged in [`CHANGELOG.md`](../CHANGELOG.md);
this page is the short version: what changed at each stage and why.

The working documents written at the turning points are in [milestones/](milestones/).

The pattern that repeats through all of it: **run the system on a real company, find where it
broke, and write the fix as a rule or a test so it cannot break the same way twice.**

## The score got simpler as the evidence came in

| Version | Score formula | Why it changed |
|---|---|---|
| v15 | 0.40E + 0.13D + 0.14R + 0.12M + 0.10Q + 0.08S + 0.03I | Seven factors, set by a certified rules register |
| v29 | 0.50E + 0.20R + 0.10M + 0.10Q + 0.10S | Two factors that asked the same question were merged |
| v31 | 0.60E + 0.20Q + 0.10M + 0.10S | The realization factor turned out to be circular with E (expected return), so it was dissolved |
| v33 | **0.70E + 0.30Q** | The remaining factors did not discriminate between companies (one gave the same 8.0 to three of six memos), so they went |

E is the probability-weighted expected return from the locked valuation. Q is business
durability and structural risk.

## Stages

### 1. Method foundations (v6 to v12)

A rulebook only, no code yet. Each version added rules bought with a real error:

- A data requisition step before any analysis: name every report needed, with its settings and fallback.
- A suitability gate: a valuation method only counts if its main input is actually disclosed for that company.
- Run every method the disclosure supports (two to five), and report how far apart they land as evidence.
- Beta discipline: the band is one standard error around the peer mean, and the peer set is cut to the four to six most comparable companies, with a mechanical outlier rule.

### 2. Certified rules (v13 to v16)

Rules were reviewed and certified in a register before being implemented (81, then 102, then
123 certified rules). v16 was the first build shaped by a live run (RKT), cutting the steps
that the run log showed were slow.

### 3. The first backtest (v17 to v20)

A full analysis of Microsoft as of 1 April 2026, then graded against what the stock actually did.
The rule for learning from it: the outcome may motivate a search for flaws, but only flaws that
were visible on 1 April are allowed to change the system. Otherwise the backtest just teaches the
model to fit the past. v20 turned open questions into a counted hypothesis register.

### 4. Retrospective and coverage (v21 to v28)

A [review of the first five analyses](milestones/RETROSPECTIVE-entries-1-5.md) (RKT, MSFT, BSX, TMUS, NVO) added support for foreign filers
and required three independent sources for industry beta (Damodaran, Fama-French 49 industries,
and a named peer set).

### 5. Fewer factors, public data only (v29 to v33)

The score was cut from five factors to two (see the table above). A public-data-only route was
added so a list of names can be screened unattended, with no terminal or browser.

### 6. Blind-pair acceptance tests (v33 to v39)

The acceptance test: two independent runs on the same company, blind to each other, must agree
within pre-registered tolerances. It failed four times, each time for a new reason:

| Version | Company | What failed |
|---|---|---|
| v33 | TMUS | A cap forced both runs to the same headline score while their base values sat 14% apart |
| v34 | WDC | The mirror case: a floor manufactured the agreement |
| v36 | POOL | A boundary rule did the same |
| v38.2 | MUSA | A genuine disagreement (4.8 against 2.5), with 18 of 26 tolerances breached |

Each failure traced back to arithmetic written in prose and re-derived by hand on every run.
**v36 moved that deterministic layer into code**, which is the turning point of the project.

### 7. The data layer (v44 to v54)

- One pinned provider per data field, so two runs never mix vendors and stay comparable.
- Rejected vendors recorded in code with the reason, so "we already looked at that" is a fact, not a memory.
- A consistency gate (checks C0 to C14) that fails the build on contradictions between the rulebook and the code.
- A release-over-release check (C11), added after a mechanical diff of v29 through v53 found content that had been lost.

### 8. System audit (v59 to v64)

[An audit of the shipped package](milestones/AUDIT-v59.md) found 89 defects across 67 files. A negative control
(deliberately deleting a data source and checking that the gate catches it) showed the gate
itself was not honest. The [defect register](milestones/DEFECT-REGISTER-v61.md) became code: a defect can only be marked fixed when
it names a test that fails on the old code and passes on the new.

### 9. Release engineering and the audit loop (v65 to v78)

An automated audit loop: an auditor agent and a fixer agent, each pass attacking the system from
a different angle (arithmetic and units, failure modes, determinism, prose against code, the gate
auditing itself, adversarial replay of the last fix, live end-to-end execution).

- The gate runs fully offline on recorded fixtures, and in CI.
- Every function that takes an as-of date is tested to actually filter on it, so a backtest cannot see its own future.
- The merge gate runs from the default branch, so a branch cannot weaken the check that guards it.
- v78, the last pass, executed every public function end to end and found 35 more defects, each reproduced by running the code.
- v78.1 (December) only moved the release packages into `releases/` for publication; the method is unchanged.

## Where it stands

All eleven test suites pass (1,646 checks as of v78). The remaining step before production use
is a blind pair that passes the acceptance test.
