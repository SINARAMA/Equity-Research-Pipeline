# stock-analysis — repository notes

A **specification plus a code package** that scores any US-listed company with a market cap
≥ $10bn on a 0–10 Investment Opportunity Score, calibrated to a long-only six-month horizon.

**The design principle:** code does everything deterministic; the LLM is called only for genuine
judgment. Every number in a published analysis must be reproducible by machine.

**The gate to shipping** is a twin blind acceptance pair: two independent legs analyse the same
company from this specification without seeing each other's work, and their outputs must agree.
Six pairs have failed. **Five of the six failed on the instrument, not on the analysis.** That is
why this repository is being audited before another pair is run.

## Build

`scripts/release.sh vNN` is the **only** sanctioned build path. It runs eleven suites, checks the
header version, builds the zip, gates the **package** (never the working tree — rule 219), runs
C13 and C11, and **deletes the package if anything fails**, so a failed gate leaves nothing to
ship. Never hand-assemble a zip. Never edit a `.skill` file.

## Landing work on `main`

**Two workflow files, and the split is load-bearing (v72 / P11.80).**
`.github/workflows/automerge-trigger.yml` is `on: push` to `claude/**` and `proof/**` and does
NOTHING — GitHub runs a push workflow from the *pushed ref*, so this is the half a branch can
rewrite, and it is given nothing to do and no permissions to do it with.
`.github/workflows/automerge.yml` is `on: workflow_run` of that trigger, which GitHub always runs
from the **default branch**: it re-reads the trailer off the pushed commit with `git log`,
re-runs `shipcheck.sh` against that commit's tree, and ignores the triggering run's conclusion
entirely. Until v72 the gate was one `on: push` file, so **a branch that deleted the shipcheck
step in its own copy merged without it** — the guard was removable by the thing it guarded.
Deleting or renaming the trigger on a branch fires no run at all, so that branch merges nothing:
**fail-closed.**

**The handler deletes the branch it merged (v74).** Inside the successful-push arm only — a branch
that was refused is the only copy of work that has not landed — refusing a ref that moved during
the gate, accepting only `claude/**` and `proof/**`, and **verifying the deletion by re-reading
the ref**, because `git push --delete` from a sandboxed session answers `Everything up-to-date`
and can leave the ref standing.

**Proven, not asserted.** `proof/gate-tamper` deleted the shipcheck step from its own copy of the
handler *and* left its committed `.skill` one commit stale; run
[33482017319](https://github.com/SINARAMA/Stock-analysis/actions/runs/33482017319) — read from
`main`, not from that branch — failed at step 6, *shipcheck — does the branch's committed `.skill`
re-derive from its own tree?*, skipped the merge step, and `main` did not move.

The gate merges every `claude/**` branch with no human merge step, but **only when a pass
closes** — the head commit of the push must carry the trailer `Automerge: pass-closed` on its own
line. Mid-pass WIP snapshots do not carry it and are a silent no-op in CI, because a mid-pass
tree is not supposed to build. When the handler fires the gate runs whole: eleven suites, the
negative control and `release.sh` against the merged tree, before any push to `main`.

## The gate

C0 vacuity · C1 contradictions · C2 enumerations · C3 deletions · C4 module refs · C5 mandated
calls · C6 packaging · C7 version · C8 tree↔package byte identity · C9 pinned providers ·
C10 composites · C11 release-over-release loss · C12/C12b the price-blind wall · C13 cross-rule
contradictions · C14 the defect register.

`C0`–`C14` are gate checks. `P-Cnn` are findings from the POOL acceptance pair — a different
namespace, do not conflate them.

## The defect register

`pipeline/defects.py` ships inside the package. C11 protects it from silent deletion and **C14
fails the build** if a row marked `FIXED` does not name a test that exists and contains its probe
string, or if a row marked `OPEN` is deleted.

**A fix without a test is a claim, not a repair.** This project has already shipped "v58 fixed
everything" when v58 had only added C12.

## Doctrines

- **217** every published number reproduces from that run's own `inputs.json` via `f1_engine.run()`
- **217b** named `pipeline/` calls; no admissible alternative route; a raise is REPORTED, never
  hand-sourced around
- **219** the gate is verified against that release's own extracted package, never a working tree
- **220** one field, one provider; `sources.failed()` RAISES and never falls back
- **221** the search SELECTS, the document VERIFIES
- **222** the score is right to floor at 0; the TEST was reading the wrong number
- **§7 override** a converged score built on disagreeing inputs is a FAIL
- **"Never assert below your resolution."**

Factors are **E and Q only**, weighted **0.70 E + 0.30 Q**, frozen since v33. F7 is a
findings-register ID, not a factor.

## Working here

- Find the problem, implement the solution. Never hand back a list of recommendations.
- Reports are short: problem → solution → proof. Always give found/fixed/carried as a computed
  fraction, never a summary adjective.
- **Lose nothing.** Anything found mid-pass is either implemented or registered in
  `pipeline/defects.py`. Nothing gets silently dropped between versions — this has happened
  (Capital IQ, Kenneth French), the owner caught it both times, and C10 and C11 exist because of it.
- Lead with the assessment. State the strongest objection before executing.

## Running an audit pass

Use the `audit-loop` skill. One pass per session. `LOOP-STATE.md` carries the loop.
