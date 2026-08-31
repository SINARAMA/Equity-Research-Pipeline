---
name: audit-loop
description: Run ONE check-the-system pass over the stock-analysis skill — audit under a rotating lens, register every finding, fix what is fixable with a test that fails-before/passes-after, ship the next version through release.sh, and update LOOP-STATE.md. Use for "run the next audit pass", "audit pass", "continue the audit loop", or when LOOP-STATE.md says the loop is RUNNING.
---

# ONE PASS. NOT THE WHOLE LOOP.

Each run does **exactly one pass** and stops. `LOOP-STATE.md` carries the loop across runs.
A single session cannot hold twelve passes without compaction eating the findings — and a finding
lost to compaction is the failure mode this whole project exists to stop.

## 0 · ORIENT (always, before anything else)

```bash
cat LOOP-STATE.md
python3 -c "
import sys; sys.path.insert(0,'pipeline'); import defects as X
from collections import Counter
print(len(X.DEFECTS),'tracked', dict(Counter(d['status'] for d in X.DEFECTS)))
print('OPEN:', [(d['id'],d['severity']) for d in X.DEFECTS if d['status']=='OPEN'])"
ls stock-analysis-v*.skill 2>/dev/null | tail -3
```

If `LOOP-STATE.md` says **`STATUS: DONE`** or **`STATUS: BLOCKED`**, stop immediately and report why.
Do not start a pass.

## 1 · THE NEGATIVE CONTROL — run this FIRST, every pass, before auditing anything

A gate is only worth what it catches. Prove it still bites before you trust a word it says.

```bash
scripts/negative_control.sh
```

It deletes Kenneth French from `pipeline/sources.py` in a scratch copy — the exact loss the owner
caught by hand in v53, which passed the entire v59 gate clean — rebuilds, and runs the gate.
**The gate MUST FAIL.** If it PASSES, stop auditing: register that as a BLOCKING defect, fix the
gate, and make it the whole of this pass. A gate that no longer catches a known-bad package is a
worse problem than anything the audit would have found.

## 2 · PICK THE LENS

Read `LOOP-STATE.md` for the lenses already used. Take the next unused lens from
`references/lenses.md`, in order. **Never repeat the previous pass's lens.** A pass that re-reads
with the same lens finds nothing and proves nothing — that is how a loop terminates on exhaustion
rather than on correctness.

## 3 · AUDIT UNDER THAT LENS

Fan out with the `auditor` subagent — one per file group, in a single message so they run in
parallel. Give each the lens, the file list, and the register so it does not re-report a known row.

Groups: `scripts/f1_engine.py`+`valuation_model.py` · the rest of `scripts/` ·
`pipeline/primitives.py`+`consensus.py` · the rest of `pipeline/` · `SKILL.md`+`references/`.

**Every finding is REGISTERED BEFORE IT IS FIXED.** Add a row to `pipeline/defects.py` with
status `"OPEN"` the moment it is confirmed. A finding you fix without registering is a finding
that never happened, and the next pass will not know it was ever there.

## 4 · FIX

Use the `fixer` subagent, same fan-out, disjoint file sets, isolated copies merged back.

Non-negotiable, and C14 enforces the last one:

1. **A missing input RAISES. It never falls back.** No `.get(k, default)`, no `or 0`, no bare
   `except`, no silent `None` on a load-bearing quantity. Raise with a `.code` where the module
   has one — an unclassified exception cannot be routed by `interventions.Handler`.
2. **Every fix lands a test that FAILS against the stashed original and PASSES against the fix.**
   Stash the file to `/tmp` first and prove both directions. Report the two numbers.
3. **Flip the register row to `FIXED` with `fixed_in`, `test` and `probe`.** The probe must be a
   verbatim substring of that test file. Verify it before you build.
4. **Never delete an OPEN row.** Never mark FIXED without a test.
5. **Every comment explains WHY, at the site, in the past tense of the defect** — "X was Y, which
   did Z; it is now W". Match the existing voice; it is distinctive.

## 5 · WHAT YOU MAY NOT DECIDE

Stop the pass, set `STATUS: BLOCKED` in `LOOP-STATE.md`, and report — do not proceed:

- Any change to a **pinned construction** (rule 218z). The v40 pinning pass exists to stop those
  moving quietly. `term_roic` was one; it took the owner's answer.
- Any change to the **factor weights** (0.70 E + 0.30 Q), the probability prior (25/50/25), or the
  acceptance tolerances (`HEADLINE_TOL` 0.5, `RAW_LEG_TOL` 0.05).
- **P6.14** — the 52-week diagnostic. One checklist row requires it in the memo and the row two
  down forbids all price-path statistics. Both are marked UNRESOLVED. It is the owner's call.
- Anything where the two sides of a contradiction are both defensible and the corpus gives no
  measured cost to break the tie.

## 6 · BUILD

`scripts/release.sh vNN .` is the **only** sanctioned build path — **note the trailing dot.**
It is the output directory, and it must be the repo root so the package lands in git beside its
predecessor, which C11 needs to diff against. Omitting it writes outside the repo (and before v62
a relative outdir silently wrote into a temp dir that was then deleted — defect P7.8). It runs the suites, checks the
header, builds, gates the **package** (rule 219), runs C13 and C11, and deletes the package on
failure. Never hand-assemble a zip.

Before building: bump the `> **Version vNN` line at `SKILL.md` line 8, and add a `## vNN` entry to
`CHANGELOG.md`. **No currency amount with cents may appear in that header** — C12 fails the build,
and putting a live close there is what voided the v57 acceptance pair.

If C11 reports a loss, it is usually right. Either restore the token or write the deletion marker
at the site. If it is wrong, that is a defect in C11 — register and fix it.

## 7 · CLOSE THE PASS

Compute, never assert:

```bash
python3 - <<'PY'
import sys, hashlib, zipfile, subprocess
sys.path.insert(0,'pipeline'); import defects as X
op=[d for d in X.DEFECTS if d['status']=='OPEN']
print(f"tracked={len(X.DEFECTS)} open={len(op)} blocking_open={sum(1 for d in op if d['severity']=='BLOCKING')}")
PY
scripts/manifest.sh stock-analysis-vNN.skill   > /tmp/new.man
scripts/manifest.sh stock-analysis-vPREV.skill > /tmp/prev.man
diff /tmp/prev.man /tmp/new.man && echo "MATERIALLY IDENTICAL" || echo "CHANGED"

# v69 / P11.74 — DOES THE ARTIFACT YOU JUST COMMITTED MATCH THE TREE YOU JUST COMMITTED?
# Run this LAST, after release.sh has written the package and after every tree edit is in.
# It rebuilds the newest committed .skill from the tree at HEAD and compares entry by entry.
scripts/shipcheck.sh
```

A pass is **CLEAN** when all four hold:
- it added **zero** new OPEN rows to the register, and
- `release.sh` succeeded, and
- the manifest diff says **MATERIALLY IDENTICAL** (the manifest excludes the version header line
  and CHANGELOG, which change every release by construction), and
- `scripts/shipcheck.sh` passes — the committed `.skill` re-derives from the tree at HEAD.

**The fourth condition is v69's, and it is here because the first three could all hold on a pass
whose work never shipped.** C8 proves the package under test is byte-identical to the tree it was
built from, for whatever package it is handed; nothing compared the artifact COMMITTED TO THE REPO
against a rebuild from HEAD. Measured on main at 8dfcc06: the committed `stock-analysis-v68.skill`
hashed `02421c03d7f7db05e` while rebuilding v68 from the tree gave `a1c7ae06bfa917af`, 27 of 90
entries differing in content with an identical entry set — and the shipped register carried 299
rows and **zero** P11 rows against the tree's 373. The whole of pass 8 was on the tree and in no
artifact anyone could install. Rows on the tree are not the deliverable; the package is.

`shipcheck.sh` must be run **after** the last edit to any packaged path — `SKILL.md`,
`CHANGELOG.md`, `references/`, `scripts/`, `pipeline/`, `harvest/`. Editing one of those after
`release.sh` and before the commit is exactly how the divergence is re-created, and this check
will say so by name. `LOOP-STATE.md` is outside the package and may be updated afterwards.

Append the pass to `LOOP-STATE.md`: number, lens, found, fixed, carried, CLEAN or NOT, version
built, negative-control result. Commit everything, including `pipeline/defects.py` and
`LOOP-STATE.md`. Push.

**The closing commit — and ONLY the closing commit — carries the automerge trailer.** Put it on
its own line at the end of the message, exactly:

```bash
git commit -m "vNN: <the pass headline>" -m "..." -m "Automerge: pass-closed"
```

`.github/workflows/automerge.yml` matches that line whole (`grep -qxF`), on the head commit of
the push, and merges into `main` only after gating the merged tree. It is the pass saying **this
tree is meant to build** — so write it only once the build in section 6 has actually succeeded.

**Mid-pass WIP snapshots must NOT carry it.** Snapshot early and often — a finding lost to
compaction is the failure this project exists to stop — but a mid-pass tree is not supposed to
build: a fixer lands the test for a defect before the fix that closes it, and `test_regression`
is legitimately short until it finishes. Without the trailer those pushes are a silent no-op in
CI. With it, roughly twenty runs failed on 2026-08-31 across three branches, each one the gate
being right about a tree nobody claimed was finished. A red run that is expected to be red is a
canary nobody reads.

**Set `STATUS: DONE` only after TWO CONSECUTIVE CLEAN passes under DIFFERENT lenses.** One clean
pass is not evidence — it may be a pass that did not look. Two under different lenses is.

Set `STATUS: DONE` also at pass 12 regardless, and say plainly what is still open. The cap is 12
so that all eight lenses in `references/lenses.md` get run at least once — it was 8, which a loop
that rotates through eight lenses could reach with lenses still unused. **The cap is not the stop
condition.** Two consecutive CLEAN passes under different lenses is, and it still ends the loop
the moment it happens, whether that is at pass 4 or pass 11.

## 8 · REPORT

Lead with the assessment. Always give found/fixed/carried as a fraction, computed from the
register — never a summary adjective. You may write "all defects closed" only when the computed
open count is 0. State the strongest objection to declaring this pass clean. End with what you
did, not what someone should do.
