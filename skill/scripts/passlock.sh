#!/usr/bin/env bash
# scripts/passlock.sh — ONE PASS AT A TIME, AND ONE VERSION NUMBER PER PASS (v71, P11.77).
#
# WHAT WAS WRONG. Every pass derived its version number from origin/main at pass start and
# nothing re-checked it, so two legs starting before either merged both built the same vNN
# from different trees. The second merge either conflicts or fast-forwards over the first, and
# nothing in the corpus could see it: C7 parses the version out of the package NAME and checks
# it against the SKILL.md header, so both legs pass C7 -- each is internally consistent. C8
# proves package<->tree identity for whatever package it is handed, so both pass C8. C11 diffs
# against the highest-versioned predecessor BESIDE the package, which for each leg is its own
# tree's vNN-1, never the other leg's vNN. And shipcheck.sh compares the committed package to a
# rebuild from HEAD, which agree after a bad fast-forward, because the pair that survives is
# consistent -- the loser's rows are simply gone with nothing on the tree to name the loss.
# Measured: claude/stoic-sagan-cwfaen at 8a676f8f committed stock-analysis-v69.skill hashing
# 966e3d3b465634f0 with 291 register rows while main's v69 hashed 8fa3a010146b4377 with 294.
# Two packages, one version number. It was harmless only because cwfaen's gate failed.
#
# The workflow's `concurrency: automerge-to-main` serialises the two RUNS. It does not stop the
# two legs choosing the same number hours earlier, which is where the collision is made.
#
# WHAT THIS DOES. Three subcommands, one per limb of the lock:
#
#   passlock.sh claim [REF]        section 0's stop rule. Fetches REF (default origin/main),
#                                  reads its LOOP-STATE.md IN FLIGHT block and prints a verdict.
#   passlock.sh decide BRANCH      the same decision over LOOP-STATE text on STDIN. Pure, no
#                                  network, and the form the suite exercises by execution.
#   passlock.sh version [REF]      the next free version, derived from the highest shipped
#                                  stock-analysis-v*.skill AT REF -- never from the local tree.
#   passlock.sh verify vNN [REF]   is vNN still free at REF? Non-zero if it has been taken.
#
# WHY A HELD LOCK EXITS ZERO. A lock held by another leg is not a failure of anything: the pass
# simply does not run, and a non-zero exit here would read as a broken build in every surface
# that reports one. The verdict is therefore on STDOUT, first token `PASSLOCK:`, and callers
# read the verdict rather than $?. That is the same shape as the guard P11.75 was raised
# against, so the structural form exists too: `--require-free` exits 3 on a held lock, for any
# caller that can only test an exit code. What must NEVER happen is a lock that cannot be read
# being treated as a lock that is free -- an unreadable, absent or malformed block REFUSES with
# exit 2 (doctrine 220: a missing input raises, it never falls back).
set -uo pipefail

STALE_AFTER_HOURS=6

TREE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
refuse() { echo "PASSLOCK: REFUSED — $1"; exit 2; }

# --- BEGIN in_flight_decide (extracted verbatim by pipeline/test_regression.py) ---
# The whole decision, over LOOP-STATE text on stdin. No network, no clock beyond `now`, and no
# path that returns PROCEED for a block it could not read.
in_flight_decide() {
  local self="$1" require_free="${2:-}" text line
  text="$(cat)"
  [ -n "$text" ] || refuse "the ref carries no LOOP-STATE.md — a lock file that is not there is not an unheld lock, and this ref predates the v71 lock. Land the IN FLIGHT block on it, or point this at a ref that carries one."
  # The FIRST IN FLIGHT line, anchored at column 0. LOOP-STATE.md quotes the block's own
  # grammar in the prose below it, and a substring match would read the documentation as a
  # claim -- the same defect class as the automerge trailer matched as a substring.
  line="$(printf '%s\n' "$text" | grep -m1 '^IN FLIGHT:' || true)"
  [ -n "$line" ] || refuse "LOOP-STATE.md at this ref carries no line beginning 'IN FLIGHT:'. A pass may not start against a lock it cannot read; this ref predates the v71 lock and must land it first."
  if [ "$line" = "IN FLIGHT: none" ]; then
    echo "PASSLOCK: PROCEED — IN FLIGHT: none"
    return 0
  fi
  STALE_AFTER_HOURS="$STALE_AFTER_HOURS" SELF="$self" LINE="$line" REQF="$require_free" \
  python3 - <<'PY'
import os, re, sys, datetime
line = os.environ["LINE"]; self = os.environ["SELF"]
stale_h = int(os.environ["STALE_AFTER_HOURS"]); require_free = os.environ["REQF"] == "1"
m = re.match(r"^IN FLIGHT: (\S+) \| version (v[0-9.]+) \| claimed (\S+) \| lens (\S+)\s*$", line)
if not m:
    print("PASSLOCK: REFUSED — the IN FLIGHT line does not parse. The grammar is exactly "
          "'IN FLIGHT: <branch> | version <vNN> | claimed <UTC ISO8601> | lens <Ln>' or exactly "
          "'IN FLIGHT: none'. A block that cannot be read is not a block that is free. Got: "
          + line)
    sys.exit(2)
branch, version, claimed, lens = m.groups()
try:
    t = datetime.datetime.fromisoformat(claimed.replace("Z", "+00:00"))
except ValueError:
    print(f"PASSLOCK: REFUSED — 'claimed {claimed}' is not an ISO 8601 timestamp, so the age of "
          f"the lock is unknown and a lock of unknown age may not be broken or honoured")
    sys.exit(2)
if t.tzinfo is None:
    print(f"PASSLOCK: REFUSED — 'claimed {claimed}' carries no timezone. The block is specified "
          f"in UTC and a naive stamp would be read in whatever zone the box is set to")
    sys.exit(2)
now = datetime.datetime.now(datetime.timezone.utc)
age_h = (now - t).total_seconds() / 3600.0
# A leg re-reading its OWN claim is not blocked by it: section 0 runs at the start of a pass and
# again on a resumed one, and a lock that stops its own holder cannot be released.
def norm(b):
    return re.sub(r"^(refs/heads/|refs/remotes/[^/]+/|origin/)", "", b)
if norm(branch) == norm(self):
    print(f"PASSLOCK: PROCEED — the lock is already held by this branch ({branch}), claimed "
          f"{claimed} for {version} under lens {lens}, {age_h:.2f}h ago")
    sys.exit(0)
if age_h < stale_h:
    print(f"PASSLOCK: STOP — pass not run — lock held by {branch} since {claimed} "
          f"({age_h:.2f}h ago, under the {stale_h}h threshold; it claimed {version}, lens {lens})")
    sys.exit(3 if require_free else 0)
print(f"PASSLOCK: PROCEED — stale lock broken: {branch} claimed {version} at {claimed}, "
      f"{age_h:.2f}h ago, past the {stale_h}h threshold. Say so in the pass report and name "
      f"the branch whose lock was broken.")
sys.exit(0)
PY
}
# --- END in_flight_decide ---

cmd="${1:-}"; shift || true

case "$cmd" in
  decide)
    SELF="${1:?usage: passlock.sh decide <this-branch> [--require-free]  (LOOP-STATE text on stdin)}"
    RF=0; [ "${2:-}" = "--require-free" ] && RF=1
    in_flight_decide "$SELF" "$RF"
    ;;

  claim)
    REF="origin/main"; RF=0
    for a in "$@"; do
      case "$a" in
        --require-free) RF=1 ;;
        *) REF="$a" ;;
      esac
    done
    SELF="$(git -C "$TREE" rev-parse --abbrev-ref HEAD 2>/dev/null)" \
      || refuse "not a git working tree at $TREE, so the branch holding the lock cannot be named"
    [ "$SELF" != "HEAD" ] || refuse "HEAD is detached, so this leg has no branch name to compare against the lock"
    # FETCHED, NEVER READ FROM THE LOCAL COPY. The whole point of the lock is what the OTHER
    # leg has already landed; a stale local ref is exactly the state the collision is made in.
    RB="${REF#origin/}"
    git -C "$TREE" fetch --no-tags origin "$RB" >/dev/null 2>&1 \
      || refuse "could not fetch $RB from origin. Section 0 reads the lock off the REMOTE ref; judging it from a stale local copy is the state the collision is made in, so this refuses rather than guessing."
    git -C "$TREE" show "$REF:LOOP-STATE.md" 2>/dev/null | in_flight_decide "$SELF" "$RF"
    ;;

  version)
    REF="${1:-origin/main}"
    RB="${REF#origin/}"
    git -C "$TREE" fetch --no-tags origin "$RB" >/dev/null 2>&1 \
      || refuse "could not fetch $RB from origin, and the next version is derived from what is SHIPPED THERE, never from this tree — a local tree carrying vNN says nothing about whether another leg has already taken it"
    local_list=$(git -C "$TREE" ls-tree --name-only "$REF" releases/ 2>/dev/null | sed 's|^releases/||' | grep -E '^stock-analysis-v[0-9.]+\.skill$' || true)
    [ -n "$local_list" ] || refuse "no stock-analysis-v*.skill at $REF — there is no shipped release to derive the next version from"
    # LC_ALL=C, for the reason written at scripts/manifest.sh and scripts/shipcheck.sh: `sort -g`
    # reads the locale's decimal separator, so v63.1 orders differently on a box set to de_DE
    # (v68 / P10.19, measured reporting 14 changed lines on an UNCHANGED package).
    highest=$(printf '%s\n' "$local_list" \
              | sed 's/^stock-analysis-v\([0-9.]*\)\.skill$/\1/' | LC_ALL=C sort -g | tail -1)
    [ -n "$highest" ] || refuse "could not parse a version out of the packages at $REF"
    echo "v$(( ${highest%%.*} + 1 ))"
    ;;

  verify)
    V="${1:?usage: passlock.sh verify vNN [REF]}"; REF="${2:-origin/main}"
    case "$V" in v[0-9]*) ;; *) refuse "'$V' is not a vNN version" ;; esac
    RB="${REF#origin/}"
    git -C "$TREE" fetch --no-tags origin "$RB" >/dev/null 2>&1 \
      || refuse "could not fetch $RB from origin, so whether $V has been taken there is unknown — and an unknown answer is not a free version"
    if git -C "$TREE" ls-tree --name-only "$REF" releases/ 2>/dev/null \
       | grep -qxF "releases/stock-analysis-$V.skill"; then
      echo "PASSLOCK: TAKEN — stock-analysis-$V.skill already exists at $REF. Do NOT force and"
      echo "  do NOT overwrite it: that is the second half of P11.77, where the winning leg's"
      echo "  package and tree stay consistent and the losing leg's rows vanish with nothing on"
      echo "  the tree to name the loss. Rebuild at the next free number against the merged"
      echo "  tree, re-run the gate and scripts/shipcheck.sh, then commit."
      exit 3
    fi
    echo "PASSLOCK: FREE — no stock-analysis-$V.skill at $REF"
    ;;

  *)
    echo "usage: scripts/passlock.sh claim [REF] [--require-free]"
    echo "       scripts/passlock.sh decide <this-branch> [--require-free]   # LOOP-STATE on stdin"
    echo "       scripts/passlock.sh version [REF]"
    echo "       scripts/passlock.sh verify vNN [REF]"
    exit 64
    ;;
esac
