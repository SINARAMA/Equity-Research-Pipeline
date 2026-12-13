#!/usr/bin/env bash
# scripts/negative_control.sh — DOES THE GATE STILL BITE?
#
# Re-commits the exact loss the owner caught by hand in v53 — Kenneth French deleted from the
# provider registry — and runs the full gate against the result. The gate MUST FAIL.
#
# This existed as a one-off experiment during the v60 pass, where it proved that C10 had been
# hard-wired to pass for seven releases and C11 could not see `pipeline/sources.py` at all. It is
# a permanent canary now, because a gate is only worth what it catches, and nothing else in the
# build checks that it catches anything.
#
# v64 / P8.47 — THE CANARY HAD ONE EYE. It committed exactly one loss, C10's, and it built the
# known-bad package ALONE in a temp directory. Both the gate's release-over-release checks —
# C11 in release.sh and C14's prior-register comparison, which locate the previous package by
# the same directory rule — therefore found no predecessor beside it and SKIPPED. So the one
# thing in the build that proves the gate catches anything did not exercise the check the gate
# had just gained: the C14 limb could have been deleted outright and this script would still
# have printed PASS. It now (a) copies the tree's newest release in beside the known-bad
# package so the comparison binds, (b) deletes an OPEN row from the known-bad register — the
# second known loss, the one C14 exists for — and (c) requires BOTH limbs to fire by name.
# The Kenneth French limb is untouched: it is the loss the owner caught by hand and it stays.
set -uo pipefail
TREE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/sn/stock-analysis"
cp -rL "$TREE"/{SKILL.md,CHANGELOG.md,references,scripts,pipeline,harvest} "$WORK/sn/stock-analysis/" 2>/dev/null
find "$WORK" \( -name __pycache__ -o -name '*.pyc' \) -exec rm -rf {} + 2>/dev/null

python3 - "$WORK/sn/stock-analysis/pipeline/sources.py" <<'PY'
import sys
p = sys.argv[1]; lines = open(p).read().split("\n")
def cut(lines, head):
    s = next(i for i, l in enumerate(lines) if l.strip().startswith(head))
    d = 0
    for j in range(s, len(lines)):
        d += lines[j].count("(") - lines[j].count(")")
        if d <= 0:
            return lines[:s] + lines[j + 1:]
    raise SystemExit(f"negative control could not locate {head}")
lines = cut(lines, '"beta_industry_ff": (')
lines = cut(lines, '"ken_french":')
open(p, "w").write("\n".join(lines))
print("  negative control: Kenneth French removed from the registry")
PY

# THE PREDECESSOR. C14's prior-register limb and release.sh's C11 step both take the previous
# release to be the highest-versioned `stock-analysis-v*.skill` sitting beside the package under
# test. Without one here the limb SKIPS — loudly, but a skip proves nothing about whether it
# bites — so the tree's newest release is copied in. No package in the tree is a HARD STOP, not
# a fallback: a canary that quietly tests one fewer check than it claims is the defect itself.
# v68 / P10.19: `sort -g` ran under the ambient collation here too, and this is the copy that
# decides which release the canary's C14 limb compares against. Same construction as the
# manifest sort that was measured reporting 14 changed lines on an UNCHANGED package; pinned to
# byte order so the predecessor cannot depend on the box the canary runs on.
PREV_SRC=$(ls -1 "$TREE"/releases/stock-analysis-v*.skill 2>/dev/null \
           | sed 's/.*-v\([0-9.]*\)\.skill/\1 &/' | LC_ALL=C sort -g | tail -1 | cut -d' ' -f2-)
if [ -z "$PREV_SRC" ] || [ ! -f "$PREV_SRC" ]; then
  echo "  NEGATIVE CONTROL CANNOT RUN — no stock-analysis-v*.skill in $TREE/releases to serve as the"
  echo "  predecessor, so C14's prior-register comparison would SKIP and this canary would be"
  echo "  testing one limb while claiming two. Put a released package back in the tree."
  exit 1
fi
PREV_NAME=$(basename "$PREV_SRC")
# The known-bad package is built as v99. A real v99 in the tree would be copied in and then
# overwritten by it, leaving no predecessor and a canary silently back to one eye — so it is a
# refusal, not a race (v64 / P8.47).
if [ "$PREV_NAME" = "stock-analysis-v99.skill" ]; then
  echo "  NEGATIVE CONTROL CANNOT RUN — the tree's newest release is $PREV_NAME, the same name"
  echo "  this canary builds its known-bad package under. Rename one of them; a collision here"
  echo "  would leave the C14 comparison with no predecessor and no way to say so."
  exit 1
fi
cp "$PREV_SRC" "$WORK/"
echo "  negative control: predecessor for the C14 comparison is $PREV_NAME"

# THE SECOND LOSS. A row that is OPEN in the PREDECESSOR's register, deleted from the known-bad
# package's — the shape of the P8.57 repro, where deleting all eight OPEN rows left 90 against a
# floor of 85 and the gate returned PASS. The id is read out of the predecessor rather than
# hard-coded: a hard-coded id goes stale the moment that row is fixed, and a canary that has
# gone stale reports a green light for a check it is no longer running.
KILLED=$(python3 - "$WORK/$PREV_NAME" "$WORK/sn/stock-analysis/pipeline/defects.py" <<'PY'
import sys, os, json, zipfile, tempfile, shutil, subprocess
prev_pkg, live = sys.argv[1], sys.argv[2]
tmp = tempfile.mkdtemp()
try:
    with zipfile.ZipFile(prev_pkg) as z:
        z.extractall(tmp)
    inner = os.path.join(tmp, "stock-analysis")
    root = inner if os.path.isdir(inner) else tmp
    reg = os.path.join(root, "pipeline", "defects.py")
    if not os.path.exists(reg):
        raise SystemExit(f"negative control: {prev_pkg} ships no pipeline/defects.py, so there "
                         f"is no prior OPEN row to delete")
    # Read the PREDECESSOR's register out of the package, not out of the working tree: the
    # comparison C14 makes is against the shipped bytes, so the canary must aim at the same
    # ones (rule 219).
    code = ("import sys, json;"
            f"sys.path[:] = [{os.path.join(root, 'pipeline')!r}];"
            "import defects as X; print(json.dumps(X.DEFECTS))")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise SystemExit(f"negative control: {prev_pkg}'s register did not import: "
                         f"{r.stderr.strip()[-200:]}")
    prev = json.loads(r.stdout)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
open_ids = [d["id"] for d in prev if d["status"] == "OPEN"]
if not open_ids:
    raise SystemExit(f"negative control: {os.path.basename(prev_pkg)} carries no OPEN row, so "
                     f"the C14 limb has nothing to lose; point this at a release that does")
text = open(live, encoding="utf-8").read().split("\n")
for did in open_ids:
    keep = [l for l in text if not l.lstrip().startswith(f'D("{did}"')]
    if len(keep) < len(text):
        open(live, "w", encoding="utf-8").write("\n".join(keep))
        print(did)
        break
else:
    raise SystemExit("negative control: none of the predecessor's OPEN rows could be located "
                     "in the working register to delete — the row format has changed")
PY
) || { echo "  NEGATIVE CONTROL CANNOT RUN — $KILLED"; exit 1; }
echo "  negative control: OPEN row $KILLED deleted from the register"

( cd "$WORK/sn" && zip -qr "$WORK/stock-analysis-v99.skill" stock-analysis )
sed -i.bak 's/^> \*\*Version v[0-9.]*/> **Version v99/' "$WORK/sn/stock-analysis/SKILL.md" 2>/dev/null
( cd "$WORK/sn" && rm -f "$WORK/stock-analysis-v99.skill" && zip -qr "$WORK/stock-analysis-v99.skill" stock-analysis )

echo "  running the gate against a KNOWN-BAD package..."
if STOCK_ANALYSIS_TREE="$WORK/sn/stock-analysis" python3 "$TREE/pipeline/consistency.py" \
     "$WORK/stock-analysis-v99.skill" > "$WORK/out.txt" 2>&1; then
  echo
  echo "  ############################################################"
  echo "  #  NEGATIVE CONTROL FAILED — THE GATE PASSED A KNOWN-BAD   #"
  echo "  #  PACKAGE. Kenneth French is gone and nothing noticed.    #"
  echo "  #  STOP AUDITING. Fix the gate. This is the whole pass.    #"
  echo "  ############################################################"
  grep -E "C9|C10|C14" "$WORK/out.txt" | head
  exit 1
fi

# A non-zero exit says SOMETHING failed. It does not say WHICH, and "the gate failed for some
# other reason" is how a blind limb hides inside a red build — so each planted loss must be
# named in the output by the limb that owns it (v64 / P8.47).
C10_HIT=$(grep -m1 "beta_industry_ff" "$WORK/out.txt")
C14_HIT=$(grep -m1 -- "$KILLED: was OPEN in" "$WORK/out.txt")
MISSED=""
[ -n "$C10_HIT" ] || MISSED="$MISSED C10(Kenneth French)"
[ -n "$C14_HIT" ] || MISSED="$MISSED C14($KILLED)"
if [ -n "$MISSED" ]; then
  echo
  echo "  ############################################################"
  echo "  #  NEGATIVE CONTROL FAILED — the gate failed, but NOT on   #"
  echo "  #  every loss planted in the package. A limb went blind    #"
  echo "  #  and a red build hid it.                                 #"
  echo "  ############################################################"
  echo "  limb(s) that did not fire:$MISSED"
  grep -E "FAIL|SKIP" "$WORK/out.txt" | head -12
  exit 1
fi
echo "  PASS — the gate caught BOTH planted losses:"
echo "    C10  a pinned provider dropped from the registry (Kenneth French)"
echo "         ${C10_HIT:0:150}"
echo "    C14  an OPEN defect row deleted from the register ($KILLED, against $PREV_NAME)"
echo "         $(echo "$C14_HIT" | sed 's/^ *//' | cut -c1-150)"
exit 0
