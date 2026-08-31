"""pipeline/test_acceptance.py — v56. Bound to the REAL engine, not a mock."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v37", "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import acceptance as A

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")
def raises(fn, code, name):
    try:
        fn(); ok(False, name, "no raise")
    except A.Raise as e:
        ok(e.code == code, name, f"got {e.code}")

PR = dict(bear=0.25, base=0.50, bull=0.25)

print("\n-- bound to the REAL engine output, not a mock")
try:
    from f1_engine import f1_block
    live = True
except Exception as e:
    live = False; print("   (engine not importable here:", e, ")")
if live:
    r = f1_block(459.45, dict(bear=59.52, base=200.0, bull=300.0),
                 dict(bear=100.0, base=250.0, bull=340.0), 0.0, PR)
    for k in ("f1", "pw6", "pwiv_ret", "floor_pinned"):
        ok(k in r, f"engine emits {k!r} — the comparison needs no adapter")
    ok(r["f1"] == 0.0 and r["floor_manufactured"],
       "the WDC-shaped case still floors to 0.0 — THE SCORE IS UNCHANGED")
    r2 = f1_block(459.45, dict(bear=59.52, base=205.0, bull=308.0),
                  dict(bear=104.0, base=256.0, bull=349.0), 0.0, PR)
    v = A.compare(r, r2)
    ok(v["basis"] == "RAW LEGS", "two floored legs adjudicate on RAW legs, not the headline")
    ok(v["agree"], "and these two genuinely agree", A.report(v))

print("\n-- THE POINT: a secret disagreement under a matching headline is now CAUGHT")
flo = lambda pw6, piv: dict(f1=0.0, floor_pinned=dict(hold=True, int=True),
                            pw6=pw6, pwiv_ret=piv)
same = A.compare(flo(-0.426, -0.712), flo(-0.431, -0.706))
ok(same["verdict"] == "PASS (raw)", "legs that truly agree pass", A.report(same))
secret = A.compare(flo(-0.426, -0.712), flo(-0.200, -0.350))
ok(secret["verdict"] == "FAIL (raw)",
   "TWO LEGS BOTH AT 0.0 THAT SECRETLY DISAGREE BY 36pp NOW FAIL", A.report(secret))
ok(secret["headline_delta"] == 0.0,
   "…and their headline delta is exactly 0.00 — which is why the old test passed them")
ok(secret["delta"] > 0.30, "the raw delta is what carries the information",
   str(secret["delta"]))

print("\n-- informative pairs still use the headline")
inf = lambda f1, pw6: dict(f1=f1, floor_pinned=dict(hold=False, int=False),
                           pw6=pw6, pwiv_ret=pw6 + 0.02, cap_bound=False)
v = A.compare(inf(4.8, 0.10), inf(4.6, 0.09))
ok(v["basis"] == "HEADLINE" and v["verdict"] == "PASS", "close headlines pass", A.report(v))
v = A.compare(inf(4.8, 0.10), inf(2.5, -0.02))
ok(v["verdict"] == "FAIL", "the MUSA shape — 4.8 vs 2.5 — still fails", A.report(v))
ok(A.compare(inf(4.8, .1), inf(4.3, .1))["agree"], "exactly at tolerance passes")
ok(not A.compare(inf(4.8, .1), inf(4.2, .1))["agree"], "just beyond tolerance fails")

print("\n-- a CAP-bound headline is treated the same way as a floored one")
cap = lambda pw6: dict(f1=6.0, cap_bound=True, floor_pinned=dict(hold=False, int=False),
                       pw6=pw6, pwiv_ret=pw6)
v = A.compare(cap(0.10), cap(0.45))
ok(v["basis"] == "RAW LEGS" and v["verdict"] == "FAIL (raw)",
   "v33's 6.0=6.0 cap pathology is caught by the same rule", A.report(v))
ok("cap-bound" in v["note"], "and the reason is named")

print("\n-- refusals")
raises(lambda: A.compare({"f1": 0.0}, flo(-0.4, -0.7)), "acceptance.no_raw_legs",
       "A LEG WITH NO RAW FIGURES CANNOT BE JUDGED — it raises rather than guessing")
raises(lambda: A.compare({"nope": 1}, flo(-0.4, -0.7)), "acceptance.malformed_leg",
       "a malformed leg raises")

print("\n-- the report must never let a raw PASS read like a headline PASS")
rep = A.report(same)
ok("RAW-LEG basis" in rep and "uninformative" in rep,
   "a raw-basis verdict says so, loudly")
ok("headline basis" in A.report(A.compare(inf(4.8, .1), inf(4.6, .1))),
   "and a headline verdict says that")

print("\n-- v60: F7-floor says ANY floored E leg, not BOTH")
_hold_only = {"f1": 5.0, "hold_subscore": 0.0, "int_subscore": 4.0,
              "floor_pinned": {"hold": True, "int": False},
              "cap_pinned": {}, "pw6": -0.128, "pwiv_ret": 0.40}
_int_only = {"f1": 5.0, "hold_subscore": 4.0, "int_subscore": 0.0,
             "floor_pinned": {"hold": False, "int": True},
             "cap_pinned": {}, "pw6": 0.40, "pwiv_ret": -0.128}
ok(not A.informative(_hold_only),
   "a leg floored on the HOLD leg alone is NOT informative — hold carries 60% of E, and "
   "`and` let two legs 52.8pp apart on pw6 report PASS on a headline of 0.00")
ok(not A.informative(_int_only), "and the same for the intrinsic leg alone")
ok(not A.informative({"floor_pinned": {"hold": True, "int": True}}), "both, as before")
ok(A.informative({"floor_pinned": {"hold": False, "int": False}, "cap_pinned": {}}),
   "and neither is still informative — the fix must not make everything uninformative")

print("\n-- v64 · P8.58: the verdict must be taken on the number the report PRINTS")
# The engine returns `f1=round(f1,1)`, so F1 lives on a 0.1 grid. Sweeping ONE hand-picked pair
# is what let this through for six releases: 92 of the 100 boundary pairs round inward and
# 4.8/4.3 (asserted above) is one of them. This sweeps all 101x101 ordered pairs.
_grid = [round(i * 0.1, 1) for i in range(101)]
_contradictions = []
for _a in _grid:
    for _b in _grid:
        _v = A.compare(inf(_a, .1), inf(_b, .1))
        if (_v["delta"] <= A.HEADLINE_TOL) != (_v["verdict"] == "PASS"):
            _contradictions.append((_a, _b, _v["delta"], _v["verdict"]))
ok(not _contradictions,
   "P8.58  no ordered pair on the engine's own 0.1 F1 grid is adjudicated against the delta "
   "its own report line prints — eight pairs printed 'FAIL … |ΔF1| = 0.50 (tol 0.5)'",
   f"{len(_contradictions)} contradictions, e.g. {_contradictions[:4]}")
for _a, _b in ((0.6, 1.1), (1.7, 2.2), (3.9, 4.4), (7.8, 8.3)):
    _v, _w = A.compare(inf(_a, .1), inf(_b, .1)), A.compare(inf(_b, .1), inf(_a, .1))
    ok(_v["verdict"] == "PASS" and _w["verdict"] == "PASS" and _v["delta"] == 0.5,
       f"P8.58  {_a}/{_b} and its mirror agree at exactly 0.50, both orders",
       f"{_v['verdict']} {_w['verdict']} {A.report(_v)}")
ok(A.compare(inf(4.8, .1), inf(4.2, .1))["verdict"] == "FAIL",
   "P8.58  and a genuine 0.60 gap still FAILS — the boundary did not move")
ok(A.HEADLINE_TOL == 0.5 and A.RAW_LEG_TOL == 0.05,
   "P8.58  THE TOLERANCES ARE UNCHANGED: 0.5 headline, 0.05 raw leg. The fix is to the "
   "comparison, not to the threshold")
# The raw limb had the identical split: -0.93 against -0.88 differences to 0.050000000000000044,
# prints "worst raw leg Δ = 5.0% (tol 5%)", and was adjudicated FAIL (raw).
_raw = A.compare(flo(-0.93, -0.93), flo(-0.88, -0.88))
ok(_raw["delta"] == 0.05 and _raw["verdict"] == "PASS (raw)",
   "P8.58  the RAW-LEG limb is compared on its printed delta too, so the two limbs cannot "
   "drift apart again", A.report(_raw))
ok(A.compare(flo(-0.93, -0.93), flo(-0.87, -0.87))["verdict"] == "FAIL (raw)",
   "P8.58  and a raw pair 6pp apart still fails")

print(f"\n  test_acceptance: {P}/{P+F}")
sys.exit(1 if F else 0)
