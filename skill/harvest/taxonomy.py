"""Build the ranked exception taxonomy from the probe output."""
import json, glob, re
from collections import Counter, defaultdict

runs = []
for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "probe_*.json")):
    runs += json.load(open(f))
# de-dup (POOL/CASY/WDC ran in the smoke test)
seen, names = {}, []
for r in runs:
    if r["ticker"] not in seen:
        seen[r["ticker"]] = r; names.append(r["ticker"])
runs = [seen[t] for t in names]

N = len(runs)
print(f"SAMPLE: {N} names\n{' '.join(names)}\n")

# --- per-check failure frequency, split by class -------------------------------
by_check = defaultdict(lambda: {"RAISE": 0, "PASS": 0, "classes": Counter(), "examples": []})
for r in runs:
    for c in r["checks"]:
        b = by_check[c["check"]]
        b[c["status"]] += 1
        if c["status"] == "RAISE":
            b["classes"][c.get("class", "?")] += 1
            b["examples"].append((r["ticker"], c["detail"]))

print("=" * 100)
print(f"{'CHECK':18s}{'RAISES':>8}{'RATE':>8}   CLASS SPLIT")
print("=" * 100)
order = sorted(by_check.items(), key=lambda kv: -kv[1]["RAISE"])
for name, b in order:
    if b["RAISE"] == 0:
        continue
    cls = " ".join(f"{k}:{v}" for k, v in b["classes"].most_common())
    print(f"{name:18s}{b['RAISE']:>8}{b['RAISE']/N:>7.0%}   {cls}")
clean = [n for n, b in by_check.items() if b["RAISE"] == 0]
print(f"\nchecks that never raised: {clean or 'none'}")

# --- reachability -------------------------------------------------------------
print("\n" + "=" * 100)
print("REACHABILITY — how many names a code-only sourcing layer completes end to end")
print("=" * 100)
full, partial, hard = [], [], []
for r in runs:
    n = sum(1 for c in r["checks"] if c["status"] == "RAISE")
    (full if n == 0 else partial if n <= 3 else hard).append((r["ticker"], n))
print(f"  0 raises (fully deterministic today): {len(full):2d}  {[t for t,_ in full]}")
print(f"  1-3 raises (near miss)              : {len(partial):2d}  {[t for t,_ in sorted(partial, key=lambda x: x[1])]}")
print(f"  4+ raises (needs real work)         : {len(hard):2d}  {[f'{t}:{n}' for t,n in sorted(hard, key=lambda x: x[1])]}")

# --- the asymptote question ---------------------------------------------------
print("\n" + "=" * 100)
print("THE ASYMPTOTE — every raise, classified")
print("=" * 100)
tot = Counter()
for r in runs:
    for c in r["checks"]:
        if c["status"] == "RAISE":
            tot[c.get("class", "?")] += 1
T = sum(tot.values())
for k, v in tot.most_common():
    print(f"  {k:12s} {v:4d}  {v/T:5.1%}")
print(f"\n  TOTAL RAISES {T} across {N} names = {T/N:.1f} per name")

# --- what to code first -------------------------------------------------------
print("\n" + "=" * 100)
print("BUILD ORDER — structural exceptions by frequency, with one worked example each")
print("=" * 100)
for name, b in order:
    if b["RAISE"] == 0 or b["classes"].get("STRUCTURAL", 0) == 0:
        continue
    tick, det = b["examples"][0]
    print(f"\n[{b['classes']['STRUCTURAL']:2d}/{N}] {name}")
    print(f"        e.g. {tick}: {det[:190]}")

# --- judgment residue ---------------------------------------------------------
print("\n" + "=" * 100)
print("JUDGMENT RESIDUE — never promotable, always escalates to the LLM")
print("=" * 100)
for r in runs:
    for c in r["checks"]:
        if c["status"] == "RAISE" and c.get("class") == "JUDGMENT":
            print(f"  {r['ticker']:6s} {c['check']:18s} {c['detail'][:120]}")

# --- env noise ----------------------------------------------------------------
env = [(r["ticker"], c["check"], c["detail"]) for r in runs for c in r["checks"]
       if c["status"] == "RAISE" and c.get("class") == "ENV"]
if env:
    print("\n" + "=" * 100)
    print("ENV / PROBE DEFECTS — not findings; fix the probe")
    print("=" * 100)
    for t, ch, d in env:
        print(f"  {t:6s} {ch:18s} {d[:130]}")
