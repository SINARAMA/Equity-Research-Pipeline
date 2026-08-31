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
echo "  PASS — the gate caught it:"
grep -E "FAIL" "$WORK/out.txt" | head -4
exit 0
