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
# v64 / P8.35: `fail` DELETED $PKG UNCONDITIONALLY, and $PKG is a path, not a thing this run
# made. Since v62 moved the outdir into the repo so the package lands beside its predecessor
# (P7.8), re-running a version that already ships -- `release.sh v63 .` on a tree carrying
# stock-analysis-v63.skill -- destroyed the SHIPPED ARTIFACT the moment any suite failed,
# before a single byte had been built. Observed: an abort at suite 2/11 removed the 666,776-byte
# v63 package; only `git checkout` brought it back, and outside git nothing would have.
# The build now writes to a DOT-PREFIXED TEMP in $OUT (invisible to C11's stock-analysis-v*
# glob) and moves it into place only after every check has passed, so a failed run cannot
# touch a package it did not create. `fail` removes the temp, never the destination.
STAGEDIR=""
fail() { echo; echo "  RELEASE ABORTED — $1"; rm -rf "${STAGEDIR:-}"; exit 1; }
TREE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# v62 / P7.8: OUT WAS USED VERBATIM. The zip step runs inside `cd "$STAGE"`, so a RELATIVE
# outdir -- `release.sh v62 .`, the natural form when the tree IS the repo -- wrote the
# package to $STAGE/./stock-analysis-v62.skill, which the EXIT trap then deleted. `zip`
# returned 0, so `|| fail "zip failed"` never fired; the build printed "built" with an
# empty size and only the gate noticed, by crashing on a missing file. Absolute now, and
# the package is asserted to exist before anything claims it was built.
OUT="$(cd "${2:-$(dirname "$TREE")}" 2>/dev/null && pwd)" || fail "outdir does not exist: ${2:-}"
PKG="$OUT/stock-analysis-$VER.skill"
# The build target: the REAL package basename (C7 parses the version out of the filename, and
# since v60 it fails CLOSED on a name it cannot read) inside a hidden directory in $OUT -- same
# filesystem, so the final move is atomic, and invisible to C11's $OUT/stock-analysis-v*.skill glob.
STAGEDIR=$(mktemp -d "$OUT/.release-XXXXXX") || fail "could not create a staging dir in $OUT"
STAGED="$STAGEDIR/stock-analysis-$VER.skill"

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

# v68 / P10.20: THE BUILD WAS NOT REPRODUCIBLE AND THE PRINTED sha256 WAS A BUILD-TIME STAMP,
# NOT A CONTENT IDENTITY. `cp -rL` reset every mtime to the build instant and `zip -qr` stored
# it, so two builds of a BYTE-IDENTICAL TREE produced two different packages. Measured by
# running the old step 3 verbatim twice, two seconds apart, on the unmodified tree: sha256
# e1288d912d00cd02ed2bb13bce34cffe against 8a6e79f397d9819cf50cd2cf566aaed2, identical sizes of
# 991822, identical entry set, identical entry order, ALL FILE CONTENTS IDENTICAL, and 90 of 90
# entries differing only in their stored mtime. No gate check was fooled — C8 hashes EXTRACTED
# PER-FILE CONTENTS and manifest.sh normalises — but rule 219 gates the ARTIFACT, and an
# artifact whose name cannot be re-derived from the tree it was built from cannot be verified
# by rebuilding it. Four sources of build-instant noise are removed here:
#   (1) STORED MTIMES, normalised to one epoch derived FROM THE VERSION, never from the clock;
#   (2) ENTRY ORDER, which was `zip -r`'s readdir order — now an explicit LC_ALL=C sort (P10.19
#       again: the same ambient-collation hazard, one layer down);
#   (3) THE EXTENDED-TIMESTAMP EXTRA FIELD, dropped by `zip -X`, which also drops uid/gid, so
#       the package does not carry the identity of the account that built it;
#   (4) TZ, because zip converts the mtime to LOCAL time for the DOS timestamp it stores, so a
#       normalised mtime read in two time zones is still two different packages. Pinned to UTC.
# The epoch is DERIVED, not chosen at build time: 1980-01-01T00:00:00Z (315532800, the earliest
# instant a ZIP DOS timestamp can represent) plus one day per tenth of a version. v67 -> 670
# days. It is a pure function of the version, the version is in the package FILENAME that C7
# already parses, and it is a multiple of 86400, so DOS's two-second granularity stores it
# exactly. Anyone holding the tree and the name can rebuild the bytes.
# --- BEGIN build_package (extracted verbatim by pipeline/test_regression.py) ---
zip_epoch() {
  # $1 = vNN or vNN.N -> the single mtime every entry in that release is stored with.
  # A version this cannot parse is REFUSED, never defaulted to the clock: the whole point of
  # the epoch is that it is re-derivable, and a fallback would silently restore the defect.
  local v="${1#v}" major minor days
  case "$v" in
    *[!0-9.]*|""|*.*.*) echo "zip_epoch: cannot derive a stored mtime from version '$1' — the build epoch is a function of the version, and guessing one would make the package unreproducible again" >&2; return 1 ;;
  esac
  major="${v%%.*}"
  # No minor component means the version IS the major number; that is the version grammar,
  # not a missing input, and .0 is the only reading it has.
  if [ "$v" = "$major" ]; then minor=0; else minor="${v#*.}"; fi
  [ -n "$major" ] && [ -n "$minor" ] || { echo "zip_epoch: version '$1' has an empty major or minor part" >&2; return 1; }
  days=$((major * 10 + minor))
  # The DOS timestamp a .skill stores runs out in 2107. A version that lands outside it would
  # be stored WRONG rather than refused, which is exactly the class of silence this fixes.
  [ "$days" -ge 0 ] && [ "$days" -le 40000 ] || { echo "zip_epoch: version '$1' maps outside the 1980-2107 window a ZIP timestamp can hold" >&2; return 1; }
  printf '%s' "$((315532800 + 86400 * days))"
}
build_package() {
  # $1 = tree  $2 = version  $3 = an empty staging directory (the caller owns its cleanup)
  # $4 = absolute destination .skill. Returns non-zero WITH A REASON on stderr; the caller
  # routes that through `fail`, which deletes the run's own staging dir and ships nothing.
  local tree="$1" ver="$2" stage="$3" dest="$4" epoch d
  epoch=$(zip_epoch "$ver") || return 1
  mkdir -p "$stage/stock-analysis" || { echo "build_package: could not create $stage/stock-analysis" >&2; return 1; }
  for d in SKILL.md CHANGELOG.md references scripts pipeline harvest; do
    cp -rL "$tree/$d" "$stage/stock-analysis/" 2>/dev/null || { echo "missing $d" >&2; return 1; }
  done
  find "$stage" \( -name __pycache__ -o -name '*.pyc' -o -name '.DS_Store' \) -exec rm -rf {} + 2>/dev/null
  # MODES, before mtimes. `cp` without -p applies the caller's umask, so the same tree built
  # under umask 002 and umask 022 stored different permission bits in the central directory —
  # the account's shell configuration leaking into the artifact's identity. The executable
  # distinction is PRESERVED rather than imposed: what was executable stays executable.
  find "$stage" -type d -exec chmod 755 {} + || return 1
  find "$stage" -type f -perm -u+x -exec chmod 755 {} + || return 1
  find "$stage" -type f ! -perm -u+x -exec chmod 644 {} + || return 1
  find "$stage" -exec touch -d "@$epoch" {} + || { echo "build_package: could not normalise mtimes to @$epoch" >&2; return 1; }
  # A stale destination would be ADDED TO by zip rather than replaced, which is a second way to
  # get two different packages from one tree.
  rm -f "$dest"
  ( cd "$stage" && find . -mindepth 1 -print | LC_ALL=C sort | TZ=UTC zip -q -X -@ "$dest" ) \
    || { echo "build_package: zip failed" >&2; return 1; }
  [ -s "$dest" ] || { echo "build_package: zip returned 0 but wrote no package at $dest" >&2; return 1; }
}
# --- END build_package ---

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
STAGE=$(mktemp -d); trap 'rm -rf "$STAGE" "${STAGEDIR:-}"' EXIT
# v68 / P10.20: the copy, the purge and the zip used to stand open here and stored the build
# instant. They are one extractable function now, for the reason P8.2 gave suite_count its own
# markers: nothing in the eleven suites had ever EXECUTED this path, so the suite could not
# build twice and compare. pipeline/test_regression.py now lifts build_package out of this file
# and does exactly that.
build_package "$TREE" "$VER" "$STAGE" "$STAGED" || fail "could not build the package"
[ -s "$STAGED" ] || fail "zip returned 0 but wrote no package at $STAGED"
echo "   built  $(du -h "$STAGED" | cut -f1)  $(python3 -c "import zipfile,sys;print(len(zipfile.ZipFile(sys.argv[1]).namelist()),'entries')" "$STAGED")"

# ---------------------------------------------------------------- 3b. the previous release
# v64 / P8.81: THE TWO FIXES THAT MET HERE PUT C14's PRIOR-ROW LIMBS TO SLEEP ON EVERY REAL
# BUILD. P8.35 moved the build into a hidden STAGING DIR so a failed run cannot delete a
# package it did not create; P8.57 gave C14 a limb that finds the previous register by
# globbing `stock-analysis-v*.skill` BESIDE THE PACKAGE UNDER TEST, mirroring C11's own rule
# so that C11 and C14 judge the same pair. Beside the package under test is now the staging
# dir, which contains exactly one file — so both C14 prior limbs reported SKIP and the gate
# printed `PASS [2 limb(s) SKIPPED, NOT VERIFIED]` on the very build that introduced them.
# The canary caught nothing because it plants its losses in a directory laid out the OLD way.
# PREV is therefore computed HERE, once, and handed to the gate explicitly; step 5 below reuses
# the same value, so the two release-over-release checks cannot drift onto two histories.
# v68 / P10.19: the `sort -g` here carried no LC_ALL=C, so which package counts as the
# PREDECESSOR was decided under the ambient collation — and `sort -g` reads a locale's decimal
# separator, so a version list containing v63.1 orders differently under a comma-decimal locale.
# No version list in this tree was found where that changes the answer, so this was recorded as
# a hazard rather than a defect; it is pinned anyway, because the sort in manifest.sh that DID
# change its answer (P10.19) was the same construction and all three were touched at once.
PREV=$(ls -1 "$OUT"/stock-analysis-v*.skill 2>/dev/null | grep -v "$VER" \
       | sed 's/.*-v\([0-9.]*\)\.skill/\1 &/' | LC_ALL=C sort -g | tail -1 | cut -d' ' -f2-)

# ---------------------------------------------------------------- 4. THE GATE
echo
echo "-- 4/4  consistency gate, run against THE BUILT PACKAGE (rule 219)"
# The override is EXPORTED ONLY WHEN THERE IS A PREDECESSOR. `STOCK_ANALYSIS_PREV_PACKAGE=""`
# would be an override naming no file, which the gate RAISES on by design — an override that
# fell back to discovery is the silent-nothing-examined failure C14 exists to stop. No
# predecessor at all is a real state (the first release in a directory) and the gate says SKIP
# for it, loudly; what must not happen is reaching that state merely because the build staged
# the package somewhere else.
if [ -n "$PREV" ] && [ -f "$PREV" ]; then
  echo "   C14 compares the register against $(basename "$PREV")"
  GATE_OK=0
  STOCK_ANALYSIS_TREE="$TREE" STOCK_ANALYSIS_PREV_PACKAGE="$PREV" \
    python3 "$TREE/pipeline/consistency.py" "$STAGED" || GATE_OK=1
else
  echo "   no previous package in $OUT — C14's prior-row limbs will report SKIP"
  GATE_OK=0
  STOCK_ANALYSIS_TREE="$TREE" python3 "$TREE/pipeline/consistency.py" "$STAGED" || GATE_OK=1
fi
[ "$GATE_OK" -eq 0 ] || fail "consistency gate FAILED — package deleted, nothing to ship"

# ---------------------------------------------------------------- 4b. C13 · cross-rule
echo
echo "-- 4b/5  C13 cross-rule contradictions (executes the spec against itself)"
# v60 — C13 USED TO RUN AGAINST THE WORKING TREE. That is rule 219's exact prohibition, and
# it is the combination v43 shipped: a gate check judging something other than the artifact.
# C8 happened to cover the modules C13 imports, so the two agreed -- but "happened to" is not
# a discipline. C13 now runs against the SAME EXTRACTED PACKAGE every other check judges.
C13DIR=$(mktemp -d); trap 'rm -rf "$STAGE" "$C13DIR" "${STAGEDIR:-}"' EXIT
unzip -qo "$STAGED" -d "$C13DIR" || fail "could not extract $STAGED for C13"
C13ROOT="$C13DIR/stock-analysis"
if ! PYTHONPATH="$C13ROOT/scripts" python3 "$C13ROOT/pipeline/crossrules.py"; then
  fail "C13: two rules contradict each other"
fi

# ---------------------------------------------------------------- 5. C11 · no silent loss
# PREV was computed at step 3b and handed to the gate; C11 and C14 judge the SAME pair by
# construction now, not by two copies of one glob agreeing (v64 / P8.81).
if [ -n "$PREV" ] && [ -f "$PREV" ]; then
  echo
  echo "-- 5/5  C11 no-silent-loss, against $(basename "$PREV")"
  if ! python3 -c "
import sys; sys.path.insert(0,'$TREE/pipeline')
import regression as R
probs,_ = R.compare('$STAGED','$PREV')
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
# Every check has passed. ONLY NOW does the destination change (v64 / P8.35).
mv -f "$STAGED" "$PKG" || fail "could not move $STAGED into place at $PKG"
echo "  RELEASE $VER OK  ->  $PKG"
# v68 / P10.20: this line used to print a BUILD-TIME STAMP and call it the release's identity.
# Two builds of the same tree, seconds apart, printed two different hashes, so the number below
# could not be re-derived from anything and verified nothing. With the stored mtimes, the entry
# order, the extra fields and TZ all pinned by build_package, it is now a CONTENT IDENTITY:
# rebuild this tree at this version on any box and the same sixteen characters come back.
echo "  sha256 $(sha256sum "$PKG" | cut -c1-16)   (reproducible: rebuilding $VER from this tree re-derives it)"

# ---------------------------------------------------------------- 6. shipcheck, on what was written
# v70 / P11.75, the WEAK limb, and it is worth being exact about how weak. The package one line
# up was built FROM THIS TREE seconds ago, so re-deriving it from this tree proves almost nothing
# about drift: it will agree by construction. What it does catch is the package not being where
# this script says it is — written to a path that was then removed, or to a different outdir than
# the one $PKG names. That is the P7.8 family, and P7.8 is exactly what happened here: a relative
# outdir wrote the package into a temp dir the EXIT trap deleted, `zip` returned 0 so no guard
# fired, and the build printed "built" with an empty size. THE REAL GATE IS THE MERGE — the
# pre-merge limb in .github/workflows/automerge.yml, which judges a COMMITTED artifact against the
# tree it was supposed to come from, some time after the build that made it. Passing here is not
# evidence that the repo ships what its tree builds; it is evidence that this run put its output
# where it claimed to. $PKG is passed EXPLICITLY rather than letting shipcheck glob for the newest
# package: with a non-repo outdir the newest .skill beside the tree is a DIFFERENT file, and a
# check that silently judged the wrong artifact would be worse than no check.
if [ -x "$TREE/scripts/shipcheck.sh" ] || [ -f "$TREE/scripts/shipcheck.sh" ]; then
  echo
  echo "-- 6/6  shipcheck on the package just written (P7.8 family only — the real gate is the merge)"
  bash "$TREE/scripts/shipcheck.sh" "$PKG" \
    || fail "shipcheck: $PKG is not what this tree builds, immediately after this run built it from this tree. The package was written somewhere other than where this script says it was, or something changed the tree between the build and now"
else
  fail "scripts/shipcheck.sh is missing from $TREE — since v70 the release path asserts that the package it just wrote is the package this tree builds, and a release that cannot make that assertion must not claim to have made it"
fi
