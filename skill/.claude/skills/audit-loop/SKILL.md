---
name: audit-loop
description: Run ONE check-the-system pass over the stock-analysis skill — audit under a rotating lens, register every finding, fix what is fixable with a test that fails-before/passes-after, ship the next version through release.sh, and update LOOP-STATE.md. Use for "run the next audit pass", "audit pass", "continue the audit loop", or when LOOP-STATE.md says the loop is RUNNING.
---

# ONE PASS. NOT THE WHOLE LOOP.

Each run does **exactly one pass** and stops. `LOOP-STATE.md` carries the loop across runs.
A single session cannot hold twelve passes without compaction eating the findings — and a finding
lost to compaction is the failure mode this whole project exists to stop.

## 0 · THE PASS LOCK — the FIRST action of any pass, before the negative control

**Two legs must never claim the same version number.** Each pass derives its version from
`origin/main` at pass start, so two legs starting before either merges both build the same `vNN`
from different trees; the second merge conflicts or fast-forwards over the first, and nothing in
the gate can see it. C7 checks the package name against the header, so both legs pass — each is
internally consistent. C8 proves package↔tree identity for whatever package it is handed, so both
pass. `shipcheck.sh` compares the committed package to a rebuild from HEAD, and after a bad
fast-forward those agree, because the pair that survives is consistent and the loser's rows are
simply gone with nothing on the tree to name the loss. Measured on the v69 pass:
`claude/stoic-sagan-cwfaen` at `8a676f8f` committed `stock-analysis-v69.skill` hashing
`966e3d3b465634f0` with 291 register rows while `main`'s v69 hashed `8fa3a010146b4377` with 294.
Two packages, one version number. It was harmless only because that leg's gate failed. **P11.77.**

```bash
scripts/passlock.sh claim          # fetches origin/main, reads its LOOP-STATE.md IN FLIGHT block
```

Read the verdict, not the exit code — a lock held by someone else is not a failure of anything,
so it exits **zero** deliberately (`--require-free` exits 3 instead, for a caller that can only
test `$?`). What is never permitted is treating a lock it could not *read* as a lock that is
free: an absent, missing or malformed `IN FLIGHT` block **REFUSES** with exit 2 (doctrine 220).

| verdict | what to do |
|---|---|
| `PASSLOCK: STOP — pass not run — lock held by <branch> since <T>` | **STOP.** Register nothing, fix nothing, build nothing. Report that line and **exit zero**. This is not a failed pass; it is a pass that did not run. |
| `PASSLOCK: PROCEED — stale lock broken: <branch> …` | Proceed, and **say in the report that you broke a stale lock and which one.** The threshold is 6 hours. |
| `PASSLOCK: PROCEED — IN FLIGHT: none` | Proceed. |
| `PASSLOCK: PROCEED — the lock is already held by this branch` | Proceed; this is a resumed pass re-reading its own claim. |
| `PASSLOCK: REFUSED — …` | Stop and fix the block. A lock that cannot be read has not been checked. |

**Then take the lock in `LOOP-STATE.md`,** as the one machine-readable line the check above reads:

```
IN FLIGHT: <branch> | version <vNN> | claimed <UTC ISO8601> | lens <Ln>
```

Exactly that grammar, or exactly `IN FLIGHT: none`. **It is released by §7's EXPLICIT RELEASE
STEP, at the close of the pass — never as a side effect of the trailer commit** (v75 / P11.82,
the owner's decision). A pass that lands more than once **keeps `IN FLIGHT` set across every
landing** and releases only when it is actually finished. A pass that dies mid-flight leaves the
claim standing until the 6-hour break clears it.

**Why the rule changed.** It used to read *released in the same commit that carries the trailer*,
which is sound only while a pass closes once. Pass 12 could not: P11.80's fix was a
`workflow_run` handler, and `workflow_run` fires only for handlers already on the default branch,
so the proof runs that were its passes-after evidence could not exist until the fix had landed and
the row could not be flipped until a **second** landing. Obeying the old rule literally would have
written `IN FLIGHT: none` to `main` while the pass still held the next version number — and
`scripts/passlock.sh version` derives that number from `main`'s `.skill` files, so a second leg
starting in that window computes the SAME `vNN`. **That is P11.77, re-opened by the rule written
to close it.** The release is now a step you perform, not a property of a commit.

**The lock alone cannot prevent the collision, which is why §6 and §7 re-check the number.** A
leg cannot write `IN FLIGHT` to `main` until it merges, so between two legs' pass starts the
block on `main` still reads `none` for both. The lock narrows the window; the version re-check
closes it.

## 0b · ORIENT (always, after the lock, before anything else)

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
bash scripts/negative_control.sh          # `bash` explicitly — P11.81, and see below
```

**Read the OUTPUT, never the exit code alone (v72 / P11.81).** This script shipped mode 100644,
so `scripts/negative_control.sh` exited **126 Permission denied** — non-zero, printing nothing,
having planted nothing and deleted nothing. The criterion below is *the gate MUST FAIL*, so a
caller testing only for non-zero reads a control that never ran as a control that bit. **A canary
that looks like evidence and is not is the very thing this step exists to catch, one layer down.**
The verdict is the line `PASS — the gate caught BOTH planted losses`; anything else, including
silence, is a control that did not run.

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

**First, re-derive the version number. §0's lock cannot prevent the collision on its own** — a leg
cannot write `IN FLIGHT` to `main` until it merges, so between two legs' pass starts the block on
`main` reads `none` for both. **Immediately before running `release.sh`, re-fetch `origin/main` and
recompute the next version from the highest shipped `.skill` there. If it moved, use the new
number.**

```bash
scripts/passlock.sh version        # re-fetches origin/main; prints the next free vNN THERE
```

Never derive it from this tree. A local tree carrying `vNN` says nothing about whether another leg
has already taken `vNN`, which is exactly the state P11.77 is made in.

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
# v72 / P11.81. `bash` EXPLICITLY, and the two manifests are PROVEN NON-EMPTY before they are
# compared. manifest.sh, negative_control.sh and release.sh shipped mode 100644 while passlock.sh
# and shipcheck.sh shipped 100755, so the form this recipe used to prescribe — `scripts/manifest.sh
# ... > /tmp/new.man` — exited 126 Permission denied, `>` redirects STDOUT ONLY so both files were
# created EMPTY, and `diff` of two empty files succeeds: the recipe printed MATERIALLY IDENTICAL,
# the owner's stop condition, off a comparison that examined zero files. Measured on the v72 build:
# the prescribed form printed MATERIALLY IDENTICAL from 0 bytes and 0 bytes while the real answer
# was CHANGED over three paths. That is C10's seven-release PASS (P1.1) arriving in the CLEAN
# definition. The mode bits are fixed; `bash` and this guard are what make it stay fixed.
bash scripts/manifest.sh stock-analysis-vNN.skill   > /tmp/new.man
bash scripts/manifest.sh stock-analysis-vPREV.skill > /tmp/prev.man
if [ ! -s /tmp/new.man ] || [ ! -s /tmp/prev.man ]; then
  echo "REFUSED: a manifest is EMPTY, so it did not run — this is NOT MATERIALLY IDENTICAL (220)"
elif diff /tmp/prev.man /tmp/new.man; then echo "MATERIALLY IDENTICAL"; else echo "CHANGED"; fi

# v69 / P11.74 — DOES THE ARTIFACT YOU JUST COMMITTED MATCH THE TREE YOU JUST COMMITTED?
# Run this LAST, after release.sh has written the package and after every tree edit is in.
# It rebuilds the newest committed .skill from the tree at HEAD and compares entry by entry.
bash scripts/shipcheck.sh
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

**Re-check the version once more, immediately before the final commit.** The build in §6 took
minutes and another leg may have landed in them.

```bash
scripts/passlock.sh verify vNN     # re-fetches origin/main; non-zero if vNN has been taken there
```

If it comes back `TAKEN`, **do NOT force and do NOT overwrite.** Overwriting is the half of P11.77
that leaves no trace: the surviving package and tree stay consistent, `shipcheck.sh` passes, and
the losing leg's rows are gone with nothing on the tree to name the loss. Merge `origin/main`,
**rebuild at the next free number against the merged tree, re-run the gate and
`scripts/shipcheck.sh`, then commit.**

**RELEASE THE LOCK — an explicit step, and the last thing the pass does to `LOOP-STATE.md`.**
Set the block back to exactly `IN FLIGHT: none`. Do it **only when the pass is finished** — every
landing done, every row flipped, every proof in hand — and put it in the closing commit as an act,
not as a rule about which commit that is.

**A pass that lands more than once keeps `IN FLIGHT` SET ACROSS EVERY LANDING** (v75 / P11.82).
The intermediate landings carry the trailer too — they must, or they do not merge — and each one
advances the claim to the version still to come rather than releasing it. Releasing at the first
landing writes `IN FLIGHT: none` to `main` while this pass still holds the next number, and §6
derives that number from `main`: a second leg starting in that window computes the same `vNN`,
which is P11.77 exactly. **The claim is a statement about the pass, not about the commit.**

A pass that dies mid-flight leaves its claim standing until §0's 6-hour break clears it, which is
the case that rule was designed for and is unchanged.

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

**Since v72 that file is `on: workflow_run`, not `on: push` (P11.80).** A push workflow is run
from the PUSHED REF, so the gate used to be the branch's own copy of itself: delete the shipcheck
step in `automerge.yml` on your branch and your branch merged without shipcheck. The trigger is
now `automerge-trigger.yml`, which does nothing and is the only half a branch can rewrite; the
handler runs from the DEFAULT BRANCH, re-reads the trailer off the commit with `git log` rather
than out of the event payload, re-runs `shipcheck.sh` itself, and does not look at the triggering
run's conclusion. **Nothing here changes what a pass does** — write the trailer exactly as above.
What changed is that a branch can no longer edit the thing judging it, and that deleting the
trigger fires nothing and therefore merges nothing.

**Mid-pass WIP snapshots must NOT carry it.** Snapshot early and often — a finding lost to
compaction is the failure this project exists to stop — but a mid-pass tree is not supposed to
build: a fixer lands the test for a defect before the fix that closes it, and `test_regression`
is legitimately short until it finishes. Without the trailer those pushes are a silent no-op in
CI. With it, roughly twenty runs failed on 2026-08-31 across three branches, each one the gate
being right about a tree nobody claimed was finished. A red run that is expected to be red is a
canary nobody reads.

**Set `STATUS: DONE` only after TWO CONSECUTIVE CLEAN passes under DIFFERENT lenses.** One clean
pass is not evidence — it may be a pass that did not look. Two under different lenses is.

Set `STATUS: DONE` also at pass 40 regardless, and say plainly what is still open. **The cap is
40, raised from 12 by the owner in v72** (it was 8 before that). Each raise has the same cause:
the cap is counted in PASSES and the terminator is counted in LENSES, so any pass that spends no
lens — a re-run, a blocked pass, an owner-scoped maintenance pass, a pass whose fixing outgrew
its session — walks the cap toward its stop without moving the terminator one step. Four of the
first twelve were exactly that (passes 9, 10, 11 and 12, each scoped by the owner), so 12 could
have ended the audit with four of the eight lenses in `references/lenses.md` never run. **THE CAP
IS A BACKSTOP AND IT IS NOT THE STOP CONDITION.** Two consecutive CLEAN passes under different
lenses is, and it still ends the loop the moment it happens, whether that is at pass 4 or pass
39. A pass that reads the cap as a schedule has misread it: reaching 40 would be this loop
failing to converge, not finishing.

**Nothing in the gate or the suites reads the cap.** It is expressed in prose only — here and in
`LOOP-STATE.md`'s header — so raising it is an edit to those two surfaces and to nothing else,
and a check that appeared to enforce it would be a third surface to go stale (P11.76's class).

## 8 · REPORT

Lead with the assessment. Always give found/fixed/carried as a fraction, computed from the
register — never a summary adjective. You may write "all defects closed" only when the computed
open count is 0. State the strongest objection to declaring this pass clean. End with what you
did, not what someone should do.
