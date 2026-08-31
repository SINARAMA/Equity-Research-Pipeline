#!/usr/bin/env bash
# scripts/release.sh — THE ONLY SANCTIONED WAY TO BUILD A PACKAGE (rule 219, v44).
#
# Runs the suites, builds the zip, gates the ZIP, and DELETES the zip if the gate fails.
# A failed gate therefore leaves no artifact to ship. That is the point: the discipline is
# structural rather than remembered. v43 shipped a gate that was never run against the thing
# it was gating; this script makes that combination impossible.
#
#   usage:  scripts/release.sh v44 [outdir]
set -uo pipefail

VER="${1:?usage: release.sh vNN [outdir]}"
fail() { echo; echo "  RELEASE ABORTED — $1"; rm -f "${PKG:-}"; exit 1; }
TREE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# v62 / P7.8: OUT WAS USED VERBATIM. The zip step runs inside `cd "$STAGE"`, so a RELATIVE
# outdir -- `release.sh v62 .`, the natural form when the tree IS the repo -- wrote the
# package to $STAGE/./stock-analysis-v62.skill, which the EXIT trap then deleted. `zip`
# returned 0, so `|| fail "zip failed"` never fired; the build printed "built" with an
# empty size and only the gate noticed, by crashing on a missing file. Absolute now, and
# the package is asserted to exist before anything claims it was built.
OUT="$(cd "${2:-$(dirname "$TREE")}" 2>/dev/null && pwd)" || fail "outdir does not exist: ${2:-}"
PKG="$OUT/stock-analysis-$VER.skill"

# v64 / P8.2: THE SUITE RECEIPT WAS `grep -oE '[0-9]+/[0-9]+' | tail -1` OVER THE WHOLE STDOUT.
# That is prose-matching, not parsing: the last `n/m`-shaped substring test_consensus emits is
# inside P5.10's probe text, "the 52/53-week filer", so the release printed
# `PASS  test_consensus  52/53` for a suite that ran 48 checks with 0 failures — a fiscal-calendar
# phrase displayed as a pass count. test_envelope (23 checks) and test_identity emit no such
# substring at all and printed an EMPTY count, which read as success. Gating is by exit code and
# was always sound; the RECEIPT is the proof this project runs on, and it was fiction.
# The suites emit exactly two summary forms today and this reads BOTH, from the SUMMARY LINE
# ONLY (anchored, whole-line), and normalises them to one form `passed/total`:
#     "  test_regression: 12/12"   and   "  48 passed, 0 failed"
# It returns non-zero when no summary line parses, and the caller ABORTS — a blank receipt must
# not read as a pass. A parsed total of 0 is treated the same way: a suite that ran nothing
# proves nothing (C0's argument, one level up).
# --- BEGIN suite_count (extracted verbatim by pipeline/test_regression.py) ---
suite_count() {
  local out="$1" line n m
  line=$(printf '%s\n' "$out" | grep -oE '^[[:space:]]*[a-z_]+: [0-9]+/[0-9]+[[:space:]]*$' | tail -1)
  if [ -n "$line" ]; then
    n=$(printf '%s' "$line" | sed -E 's#.*: ([0-9]+)/([0-9]+).*#\1#')
    m=$(printf '%s' "$line" | sed -E 's#.*: ([0-9]+)/([0-9]+).*#\2#')
  else
    line=$(printf '%s\n' "$out" | grep -oE '^[[:space:]]*[0-9]+ passed, [0-9]+ failed[[:space:]]*$' | tail -1)
    [ -n "$line" ] || return 1
    n=$(printf '%s' "$line" | sed -E 's#^[[:space:]]*([0-9]+) passed, ([0-9]+) failed.*#\1#')
    m=$(printf '%s' "$line" | sed -E 's#^[[:space:]]*([0-9]+) passed, ([0-9]+) failed.*#\2#')
    m=$((n + m))
  fi
  [ "$m" -gt 0 ] || return 1
  printf '%s/%s' "$n" "$m"
}
# --- END suite_count ---

echo "=============================================================="
echo "  RELEASE $VER   tree=$TREE"
echo "=============================================================="


# ---------------------------------------------------------------- 1. suites
echo
echo "-- 1/4  regression suites"
# v61: three new suites. test_engine and test_datalayer cover the 25 scripts/ defects the
# v59 audit found and v61 fixed; test_interventions covers the promotion gate's dead limb (d).
for t in test_consensus test_identity test_envelope test_receptivity test_sources test_regression \
         test_acceptance test_crossrules test_engine test_datalayer test_interventions; do
  if ! out=$(cd "$TREE/pipeline" && python3 "$t.py" 2>&1); then
    echo "$out" | tail -20; fail "$t did not pass"
  fi
  # v64 / P8.2: the count came from `grep -oE '[0-9]+/[0-9]+' | tail -1` over the whole stdout,
  # which printed prose ("52/53" out of "the 52/53-week filer") for one suite and nothing at all
  # for two others. It is parsed from the summary line now, and an unparsable receipt ABORTS.
  if ! cnt=$(suite_count "$out"); then
    echo "$out" | tail -5
    fail "$t exited 0 but emitted no parsable summary count — a blank receipt is not a pass"
  fi
  echo "   PASS  $t   $cnt"
done

# ---------------------------------------------------------------- 2. header
echo
echo "-- 2/4  header version"
HV=$(grep -oE '^. \*\*Version v[0-9.]+' "$TREE/SKILL.md" | head -1 | grep -oE 'v[0-9.]+')
[ "$HV" = "$VER" ] || fail "SKILL.md header is $HV, building $VER (C7 would fail)"
echo "   PASS  header $HV"

# ---------------------------------------------------------------- 3. build
echo
echo "-- 3/4  build $PKG"
rm -f "$PKG"
STAGE=$(mktemp -d); trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/stock-analysis"
for d in SKILL.md CHANGELOG.md references scripts pipeline harvest; do
  cp -rL "$TREE/$d" "$STAGE/stock-analysis/" 2>/dev/null || fail "missing $d"
done
find "$STAGE" \( -name __pycache__ -o -name '*.pyc' -o -name '.DS_Store' \) -exec rm -rf {} + 2>/dev/null
( cd "$STAGE" && zip -qr "$PKG" stock-analysis ) || fail "zip failed"
[ -s "$PKG" ] || fail "zip returned 0 but wrote no package at $PKG"
echo "   built  $(du -h "$PKG" | cut -f1)  $(python3 -c "import zipfile,sys;print(len(zipfile.ZipFile(sys.argv[1]).namelist()),'entries')" "$PKG")"

# ---------------------------------------------------------------- 4. THE GATE
echo
echo "-- 4/4  consistency gate, run against THE BUILT PACKAGE (rule 219)"
if ! STOCK_ANALYSIS_TREE="$TREE" python3 "$TREE/pipeline/consistency.py" "$PKG"; then
  fail "consistency gate FAILED — package deleted, nothing to ship"
fi

# ---------------------------------------------------------------- 4b. C13 · cross-rule
echo
echo "-- 4b/5  C13 cross-rule contradictions (executes the spec against itself)"
# v60 — C13 USED TO RUN AGAINST THE WORKING TREE. That is rule 219's exact prohibition, and
# it is the combination v43 shipped: a gate check judging something other than the artifact.
# C8 happened to cover the modules C13 imports, so the two agreed -- but "happened to" is not
# a discipline. C13 now runs against the SAME EXTRACTED PACKAGE every other check judges.
C13DIR=$(mktemp -d); trap 'rm -rf "$STAGE" "$C13DIR"' EXIT
unzip -qo "$PKG" -d "$C13DIR" || fail "could not extract $PKG for C13"
C13ROOT="$C13DIR/stock-analysis"
if ! PYTHONPATH="$C13ROOT/scripts" python3 "$C13ROOT/pipeline/crossrules.py"; then
  fail "C13: two rules contradict each other"
fi

# ---------------------------------------------------------------- 5. C11 · no silent loss
PREV=$(ls -1 "$OUT"/stock-analysis-v*.skill 2>/dev/null | grep -v "$VER" \
       | sed 's/.*-v\([0-9.]*\)\.skill/\1 &/' | sort -g | tail -1 | cut -d' ' -f2-)
if [ -n "$PREV" ] && [ -f "$PREV" ]; then
  echo
  echo "-- 5/5  C11 no-silent-loss, against $(basename "$PREV")"
  if ! python3 -c "
import sys; sys.path.insert(0,'$TREE/pipeline')
import regression as R
probs,_ = R.compare('$PKG','$PREV')
if probs:
    print()
    [print('  LOST:',p) for p in probs]
    sys.exit(1)
print()
print('  PASS  nothing vanished without an explicit deletion marker')
"; then
    fail "C11: something was LOST from the previous release with no deletion marker"
  fi
else
  echo
  echo "-- 5/5  C11 skipped — no previous package found"
fi

echo
echo "  RELEASE $VER OK  ->  $PKG"
echo "  sha256 $(sha256sum "$PKG" | cut -c1-16)"
