#!/usr/bin/env bash
# scripts/shipcheck.sh — DOES THE COMMITTED PACKAGE RE-DERIVE FROM THE TREE THAT IS SUPPOSED
# TO PRODUCE IT? (v69, P11.74.)
#
# WHAT WAS WRONG. C8 proves the package under test is byte-identical to the tree it was built
# from, and it proves that for WHATEVER PACKAGE IS HANDED TO IT — so a package built from an
# older tree passes C8 against that older tree, and a rebuild of the current tree passes C8
# against the current tree, and the two packages are different. Nothing compared the artifact
# COMMITTED TO THE REPO against a rebuild from HEAD. Measured on main at 8dfcc06: the committed
# stock-analysis-v68.skill hashed 02421c03d7f7db05e while rebuilding v68 from the tree gave
# a1c7ae06bfa917af, 27 of 90 entries differing IN CONTENT with an IDENTICAL ENTRY SET — no file
# added and none removed, so nothing in the package named the drift. The measurable half was the
# register: the shipped package carried 299 rows and ZERO P11 rows against the tree's 373, so
# the whole of pass 8 plus P11.73 lived on the tree and in no artifact anyone could install.
# A pass could land rows on the tree that never reached the shipped package. This closes that.
#
# WHAT IT DOES. Takes the newest committed stock-analysis-v*.skill in the repo root, rebuilds
# THAT version from the tree at HEAD into a temp dir, and compares the two ENTRY BY ENTRY on
# content. Any difference — content, a missing entry, an extra one — exits non-zero and prints
# the differing files by name.
#
#   usage:  scripts/shipcheck.sh [package.skill]
#           no argument = the newest stock-analysis-v*.skill beside the tree
#
# THREE THINGS IT DELIBERATELY DOES NOT DO.
#
# 1. IT DOES NOT RE-TYPE THE BUILD. `build_package` and `zip_epoch` are EXTRACTED from
#    scripts/release.sh by its own BEGIN/END markers and sourced. Re-typing is the drift this
#    project has been bitten by three times — P8.6 (a guard fitted to three of seven entry
#    points from a list in a report), P8.55 (C11's unit words) and P9.13 (two loaders that
#    disagreed about whether a short export is fatal) — and a shipcheck built on its own copy
#    of the zip step would answer a question about that copy, not about the sanctioned build.
#    A missing marker is a REFUSAL here, never a fallback to a local implementation.
#
# 2. IT DOES NOT USE A RELATIVE OUTDIR. v62 / P7.8: release.sh's zip step runs inside
#    `cd "$STAGE"`, so a relative outdir wrote the package to $STAGE/./... which the EXIT trap
#    then deleted, `zip` returned 0, and the build printed "built" with an empty size. The
#    rebuild target here is an ABSOLUTE path under `mktemp -d`, and the package is asserted to
#    exist and be non-empty before a single byte is compared.
#
# 3. IT DOES NOT TOUCH THE COMMITTED PACKAGE. It only reads it. Nothing here can destroy the
#    artifact it is checking — P8.35's lesson, one script over.
#
# WHAT IT PROVES AND WHAT IT DOES NOT. build_package copies exactly SKILL.md, CHANGELOG.md,
# references/, scripts/, pipeline/ and harvest/. Everything else in the repo — LOOP-STATE.md,
# CLAUDE.md, .github/, .claude/ — is outside the package and outside this check by construction.
# So do the .skill files themselves, which sit at the repo ROOT: the artifact is not inside the
# tree it packages, which is why this comparison is not self-referential.
set -uo pipefail

TREE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RELEASE="$TREE/scripts/release.sh"
WORK=""
# The trap removes only this run's own temp dir. It never names the package under test.
cleanup() { rm -rf "${WORK:-}"; }
trap cleanup EXIT

fail() { echo; echo "  SHIPCHECK FAILED — $1"; exit 1; }

[ -f "$RELEASE" ] || fail "no scripts/release.sh beside the tree at $TREE — the build path this check re-runs is missing, and a shipcheck with nothing to re-run proves nothing"

# ---------------------------------------------------------------- 1. which package
# Same construction as release.sh's own PREV lookup, LC_ALL=C pinned: v68 / P10.19 found that
# `sort -g` reads the locale's decimal separator, so a version list containing v63.1 orders
# differently under a comma-decimal locale. Three sites were pinned at once; this is the fourth
# and it is pinned on arrival rather than after it bites.
if [ "$#" -ge 1 ]; then
  PKG="$1"
  [ -f "$PKG" ] || fail "no such package: $PKG"
  PKG="$(cd "$(dirname "$PKG")" && pwd)/$(basename "$PKG")"
else
  PKG=$(ls -1 "$TREE"/releases/stock-analysis-v*.skill 2>/dev/null \
        | sed 's/.*-v\([0-9.]*\)\.skill/\1 &/' | LC_ALL=C sort -g | tail -1 | cut -d' ' -f2-)
  [ -n "$PKG" ] && [ -f "$PKG" ] \
    || fail "no stock-analysis-v*.skill in $TREE/releases — there is no committed artifact to check. If this tree has never shipped, that is a real state and it is not this check's to invent one"
fi

VER=$(basename "$PKG" | sed -n 's/^stock-analysis-\(v[0-9.]*\)\.skill$/\1/p')
[ -n "$VER" ] \
  || fail "cannot read a version out of the package name $(basename "$PKG") — C7 parses the version out of the filename and has failed CLOSED on an unreadable name since v60 (P1.5); this refuses for the same reason rather than guessing"

echo "=============================================================="
echo "  SHIPCHECK $VER   tree=$TREE"
echo "=============================================================="
echo
echo "-- 1/3  committed package"
echo "   $(basename "$PKG")  $(sha256sum "$PKG" | cut -c1-16)"

# ---------------------------------------------------------------- 2. rebuild from the tree
echo
echo "-- 2/3  rebuilding $VER from the tree at HEAD"
# EXTRACTED, NEVER RE-TYPED. release.sh carries these two functions between markers precisely
# so another caller can execute the real build path; pipeline/test_regression.py already lifts
# build_package the same way to build one tree twice and compare.
LIFT="$(mktemp)" || fail "could not create a temp file for the extracted build path"
# The BEGIN marker carries a trailing note ("(extracted verbatim by pipeline/test_regression.py)"),
# so it is matched by PREFIX. An anchored-exact match on the whole line looked tighter and was
# simply wrong: it extracted nothing and this check refused on its own first run. That refusal
# was the right behaviour and is why the wrong pattern was caught in a second rather than
# silently comparing something else.
awk '/^# --- BEGIN build_package/,/^# --- END build_package ---$/' "$RELEASE" > "$LIFT"
if ! grep -q '^build_package()' "$LIFT" || ! grep -q '^zip_epoch()' "$LIFT"; then
  rm -f "$LIFT"
  fail "could not extract build_package/zip_epoch from scripts/release.sh between its BEGIN/END markers. This check REFUSES rather than falling back to a local copy of the zip step: a shipcheck built on its own build path answers a question about that copy, not about the sanctioned build (rule 219)"
fi
# shellcheck disable=SC1090
. "$LIFT" || { rm -f "$LIFT"; fail "the extracted build path did not source"; }
rm -f "$LIFT"

# ABSOLUTE, and outside the repo: a relative outdir is P7.8, and writing the rebuild beside the
# committed packages would put a second stock-analysis-$VER.skill under C11's own glob.
WORK="$(mktemp -d)" || fail "could not create a working directory"
STAGE="$WORK/stage"; mkdir -p "$STAGE" || fail "could not create $STAGE"
REBUILT="$WORK/stock-analysis-$VER.skill"

build_package "$TREE" "$VER" "$STAGE" "$REBUILT" \
  || fail "the rebuild of $VER from this tree did not complete — see the reason above. A shipcheck that cannot build has NOT verified the package; it has failed to ask the question"
[ -f "$REBUILT" ] || fail "build_package returned 0 but wrote no package at $REBUILT — this is P7.8's exact silence and it is asserted, never assumed"
[ -s "$REBUILT" ] || fail "the rebuild of $VER produced an EMPTY package at $REBUILT — zip can return 0 on a package with nothing in it, and an empty artifact must never read as a match"

echo "   rebuilt  $(sha256sum "$REBUILT" | cut -c1-16)  $(python3 -c "import zipfile,sys;print(len(zipfile.ZipFile(sys.argv[1]).namelist()),'entries')" "$REBUILT")"

# ---------------------------------------------------------------- 3. compare
echo
echo "-- 3/3  content comparison, entry by entry"
# Per-ENTRY content hashes, not just the two package hashes: the package hash says THAT they
# differ, and the pass that has to fix it needs to know WHICH files. C8 compares extracted
# per-file contents for the same reason.
python3 - "$PKG" "$REBUILT" <<'PY'
import hashlib, sys, zipfile

def digest(path):
    """Content hash per REGULAR FILE. The directory entries a zip carries have no content to
    compare, so they are excluded — and the exclusion is ASSERTED, never assumed."""
    z = zipfile.ZipFile(path)
    entries = z.namelist()
    files = [n for n in entries if not n.endswith("/")]
    dirs = [n for n in entries if n.endswith("/")]
    # v70 / P11.74's residue. The v69 report printed "91 entries" from the rebuild and then
    # "82 entries" in the comparison, and NOTHING IN THE CHECK RECONCILED THE TWO NUMBERS. The
    # gap was benign — 82 regular files plus 9 directory entries is exactly 91 — but a reader
    # could not tell that from the output, and the dangerous reading is identical in shape: nine
    # regular files silently dropped by the filter would look the same and would mean P11.74 was
    # closed over a partial comparison. A count this check PRINTS is now a count it PROVES.
    # Cross-checked against the archive's own is_dir(), not the trailing-slash spelling alone, so
    # a writer that flags a directory without the slash cannot slip an entry past both tests.
    by_flag = {i.filename for i in z.infolist() if i.is_dir()}
    if by_flag != set(dirs):
        raise SystemExit(
            f"   SHIPCHECK ABORTED — in {path}, the archive's is_dir() flags and the trailing-"
            f"slash test disagree about which entries are directories: {sorted(by_flag ^ set(dirs))}. "
            f"An entry whose kind is ambiguous is an entry this check cannot say it compared.")
    if len(files) + len(dirs) != len(entries):
        raise SystemExit(
            f"   SHIPCHECK ABORTED — {path} has {len(entries)} entries but {len(files)} files "
            f"plus {len(dirs)} directories. Every entry must be one or the other; anything else "
            f"means the comparison below is running over a subset it cannot name.")
    return {n: hashlib.sha256(z.read(n)).hexdigest() for n in files}, len(entries), len(dirs)

committed, n_ent_c, n_dir_c = digest(sys.argv[1])
rebuilt, n_ent_r, n_dir_r = digest(sys.argv[2])
only_c = sorted(set(committed) - set(rebuilt))
only_r = sorted(set(rebuilt) - set(committed))
changed = sorted(n for n in set(committed) & set(rebuilt) if committed[n] != rebuilt[n])

# Both numbers, every run, with the arithmetic shown — the v69 output printed one of them here
# and the other four lines up, and left the reader to guess whether they reconciled.
print(f"   committed: {len(committed)} files + {n_dir_c} dirs = {n_ent_c} entries")
print(f"   rebuild  : {len(rebuilt)} files + {n_dir_r} dirs = {n_ent_r} entries")
if not (only_c or only_r or changed):
    print()
    print("   PASS  the committed package re-derives from the tree at HEAD, entry for entry")
    sys.exit(0)

print()
print(f"   {len(changed) + len(only_c) + len(only_r)} DIFFERENCE(S):")
for n in changed:
    print(f"     CONTENT DIFFERS   {n}")
for n in only_c:
    print(f"     IN PACKAGE ONLY   {n}   (the tree no longer produces it)")
for n in only_r:
    print(f"     IN TREE ONLY      {n}   (built now, absent from the shipped artifact)")
print()
print("   The committed artifact is NOT what this tree builds. Anything landed on the tree")
print("   since that package was built is not in the thing anyone installs (P11.74). The fix")
print("   is to rebuild through scripts/release.sh — never to hand-assemble or hand-edit a zip.")
sys.exit(1)
PY
rc=$?

echo
if [ "$rc" -eq 0 ]; then
  echo "  SHIPCHECK $VER OK  ->  $(basename "$PKG") re-derives from this tree"
else
  echo "  SHIPCHECK $VER FAILED  ->  $(basename "$PKG") does not re-derive from this tree"
fi
exit "$rc"
