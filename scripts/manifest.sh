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
( cd "$R" && find . -type f ! -name CHANGELOG.md ! -path '*__pycache__*' | sort | while read -r f; do
    if [ "$f" = "./SKILL.md" ]; then
      h=$(sed '8d' "$f" | sha256sum | cut -c1-16)
    else
      h=$(sha256sum "$f" | cut -c1-16)
    fi
    printf '%s  %s\n' "$h" "$f"
  done )
