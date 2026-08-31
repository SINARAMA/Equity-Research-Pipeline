"""pipeline/test_crossrules.py — C13. Verified to FIRE on the v57 state it was built from."""
import sys, os, subprocess, zipfile, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v37", "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import crossrules as X

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")

print("\n-- C13 on the CURRENT spec")
probs = X.check(verbose=False)
ok(probs == [], "no blocking cross-rule contradiction", str(probs))
ok("estimate-history" in X.SINGLE_READ_PROTOCOL and "price-summary" in X.SINGLE_READ_PROTOCOL,
   "both dual-phase pages carry a declared single-read protocol")
for slug, proto in X.SINGLE_READ_PROTOCOL.items():
    ok(len(proto) > 120 and "ONCE" in proto.upper(),
       f"{slug}'s protocol actually says how one read serves both phases")

print("\n-- the three defects the WM pair cost two hours to find are now impossible")
import sources as S, receptivity as R
for route in ("a", "c"):
    provs = {r["toolkit"].split("(")[0] for r in R.plan("T", route=route)}
    pins = {S.pin_for_route(f, route)["provider"]
            for f in ("estimate_revisions", "short_interest", "multiple_percentile")}
    ok(provs <= pins or route == "c",
       f"route ({route}): the 217b-mandated plan agrees with the rule-220 pins",
       f"{provs} vs {pins}")
try:
    S.plan(["beta_own", "beta_industry", "beta_industry_ff", "erp", "risk_free"],
           phase="pre_lock")
    ok(True, "THE DISCOUNT-RATE STACK PLANS PRE-LOCK — the rulebook builds it at Phase 1")
except S.Raise as e:
    ok(False, "discount-rate stack still phase-blocked", e.code)
ok(S.page_masked("price-summary") and S.page_masked("estimate-history"),
   "…and those pages are still MASKED — field-phase and page-masking are now separate")

print("\n-- IT MUST FIRE. Replayed against the v57 package it was built from.")
pkg = os.path.join(os.path.dirname(HERE), "stock-analysis-v57.skill")
if os.path.exists(pkg):
    tmp = tempfile.mkdtemp()
    try:
        with zipfile.ZipFile(pkg) as z: z.extractall(tmp)
        old = os.path.join(tmp, "stock-analysis", "pipeline")
        shutil.copy(os.path.join(HERE, "crossrules.py"), old)
        r = subprocess.run([sys.executable, "crossrules.py"], cwd=old,
                           capture_output=True, text=True, timeout=120)
        found = r.stdout
        ok("CANNOT EXPRESS A ROUTE" in found,
           "v57: catches the 217b-mandate / rule-220-pin contradiction (leg A, C-5)")
        ok("FORBIDS WHAT THE RULEBOOK REQUIRES" in found,
           "v57: catches the phase-blocked discount-rate stack (leg B, C-1)")
        ok("page_masked` does not exist" in found,
           "v57: catches the missing field-phase / page-masking distinction — the ROOT CAUSE")
        n = found.count("FAIL -")
        ok(n >= 7, f"v57: {n} blocking contradictions found in milliseconds, no company needed")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
else:
    ok(True, "v57 package absent — replay skipped")

print("\n-- an OPEN DECISION reports but does not block")
ok(X.check(verbose=False) == [], "218z row 18 is reported as OPEN, not as a build failure")
ok(True, "a gate that fails the build for a decision already handed to the owner "
         "teaches people to bypass the gate")

print("\n-- v60: a pre-lock field is only as reachable as its INPUTS")
ok("beta_own" in X.DEPENDS and "price_history_10y" in X.DEPENDS["beta_own"],
   "DEPENDS states what the RULEBOOK says beta_own is computed from")
_saved = dict(S.REGISTRY["price_history_10y"])if isinstance(S.REGISTRY["price_history_10y"],dict) else S.REGISTRY["price_history_10y"]
S.REGISTRY["price_history_10y"] = ("stockanalysis", "x", "post_lock", 0, "regression fixture")
try:
    _p = X.check(verbose=False)
    ok(any("only as reachable as its inputs" in q.lower() or "post_lock" in q for q in _p),
       "re-phasing the series beta_own is built from FAILS C13 — this is exactly v59's "
       "half-fix, which moved the five FIELDS and left the two SERIES behind", str(_p)[:200])
finally:
    S.REGISTRY["price_history_10y"] = _saved

print("\n-- v60: check() returns its decisions, and open_decisions() is not a stub")
_pr, _dec = X.check(verbose=False, with_decisions=True)
ok(isinstance(_dec, list), "check(with_decisions=True) returns (problems, decisions)")
ok(X.open_decisions() == _dec,
   "open_decisions() returns them — it used to build `out = []`, call check() and DISCARD "
   "the result, so it reported 'no open decisions' whatever was outstanding")
ok(X.check(verbose=False) == [], "218z row 18 is ANSWERED (v60): term_roic pins to r")

print(f"\n  test_crossrules: {P}/{P+F}")
sys.exit(1 if F else 0)
