#!/usr/bin/env bash
# scripts/manifest.sh — the content fingerprint used to decide whether a pass was CLEAN.
#
# sha256 per file, EXCLUDING the two things that change on every release by construction:
# SKILL.md's version-header line (line 8) and CHANGELOG.md. Two packages with the same manifest
# are MATERIALLY IDENTICAL, which is the owner's stop condition:
#
#   "We have to keep on running until we run it one time and really say, 'Okay, we have nothing
#    else to fix, and we fixed nothing in this version. It's the same as the previous version.'"
set -uo pipefail
PKG="${1:?usage: manifest.sh package.skill}"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
unzip -qo "$PKG" -d "$T"
R="$T/stock-analysis"
# v68 / P10.19: THE SORT CARRIED NO LC_ALL=C, so it ordered the file list by the AMBIENT
# COLLATION and the same package fingerprinted in two different LINE ORDERS. The manifest is
# consumed by DIFFING two runs (.claude/skills/audit-loop/SKILL.md:117-118), so an UNCHANGED
# package read as changed the moment the two manifests were produced under different collations
# — a different box, a different session, LANG inherited from an editor rather than a shell.
# Measured on one package under two locales: both manifests hashed their sorted content
# identically (21fbf5e04d2fee39ff539bad01a7e7cb) and both had 80 lines, yet diff reported 14
# changed lines. That is a false "not clean" on the owner's stop condition, computed from the
# one artifact the whole loop exists to make identical twice. The order is now byte order,
# which does not vary by machine.
( cd "$R" && find . -type f ! -name CHANGELOG.md ! -path '*__pycache__*' | LC_ALL=C sort | while read -r f; do
    if [ "$f" = "./SKILL.md" ]; then
      h=$(sed '8d' "$f" | sha256sum | cut -c1-16)
    else
      h=$(sha256sum "$f" | cut -c1-16)
    fi
    printf '%s  %s\n' "$h" "$f"
  done )
