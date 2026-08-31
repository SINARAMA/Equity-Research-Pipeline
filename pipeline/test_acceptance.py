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
# v64 / P8.26: this fixture carried no `cap_bound`, which the module used to read as False by
# default. compare() now demands the flag on every leg, so the fixture states it — a run whose
# cap did not bind says so, exactly as `f1_block()` emits it.
flo = lambda pw6, piv: dict(f1=0.0, floor_pinned=dict(hold=True, int=True),
                            cap_bound=False, e_uncapped=0.0, pw6=pw6, pwiv_ret=piv)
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
# v64 / P8.22: `e_uncapped` added. The cap is a gate, not a verdict — a leg is only PINNED at
# the cap where its UNCAPPED E reached it, and this fixture's did (6.4 clipped to 6.0).
cap = lambda pw6: dict(f1=6.0, cap_bound=True, e_uncapped=6.4,
                       floor_pinned=dict(hold=False, int=False),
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
ok(A.informative({"floor_pinned": {"hold": False, "int": False}, "cap_pinned": {},
                  "cap_bound": False}),
   "and neither is still informative — the fix must not make everything uninformative")

print("\n-- v64 / P8.22: the cap flag says the cap is ENGAGED, not that the score is AT it")
# `_capped` read rule 206's INPUT FLAG as a verdict, so two legs whose E never reached the cap
# were both called uninformative and routed to the raw test, and the report described two
# unclipped measurements as "two pinned constants". Against the live engine: E 3.00 vs 4.06
# under a 6.0 cap returned PASS (raw), worst raw leg delta 4.8% (tol 5%). It is now a HEADLINE
# comparison and |dF1| = 1.10 FAILS.
if live:
    _capleg = lambda m: f1_block(100.0, {"bear": 85 * m, "base": 95 * m, "bull": 105 * m},
                                 {"bear": 80 * m, "base": 95 * m, "bull": 110 * m}, 0.0, PR,
                                 cap_bound=True)
    _ca, _cb = _capleg(1.00), _capleg(1.05)
    ok(_ca["e_uncapped"] < 6.0 and _cb["e_uncapped"] < 6.0,
       "the engine's own cap-bound legs score 3.00 and 4.06 — the cap clipped NEITHER",
       f"{_ca['e_uncapped']:.2f} / {_cb['e_uncapped']:.2f}")
    ok(A.informative(_ca) and A.informative(_cb),
       "A CAP-BOUND LEG UNDER THE CAP IS INFORMATIVE — the flag is a gate, not a verdict")
    _cv = A.compare(_ca, _cb)
    ok(_cv["basis"] == "HEADLINE" and _cv["verdict"] == "FAIL",
       "and the pair is judged on the headline: dF1 = 1.10 FAILS where it returned PASS (raw)",
       A.report(_cv))
    ok("pinned constants" not in A.report(_cv),
       "the report no longer calls two unclipped measurements 'two pinned constants'")
_at_cap = dict(f1=6.0, cap_bound=True, e_uncapped=6.4,
               floor_pinned=dict(hold=False, int=False), pw6=0.10, pwiv_ret=0.10)
ok(not A.informative(_at_cap),
   "a leg whose UNCAPPED E reached the cap is still uninformative — v33's 6.0=6.0 stands")
_just_under = dict(f1=6.0, cap_bound=True, e_uncapped=5.96,
                   floor_pinned=dict(hold=False, int=False), pw6=0.10, pwiv_ret=0.10)
ok(A.informative(_just_under),
   "E 5.96 under a 6.0 cap is informative even though f1 ROUNDS to 6.0 — which is why the "
   "test is against e_uncapped and never against f1")
raises(lambda: A.informative(dict(f1=6.0, cap_bound=True,
                                  floor_pinned=dict(hold=False, int=False))),
       "acceptance.no_uncapped_e",
       "a leg claiming the cap engaged but publishing no e_uncapped RAISES — H7 says every "
       "entry records whether it BOUND, and f1 is the post-cap rounded number")

print("\n-- v64 / P8.26: a missing pin flag decides which tolerance judges the pair")
_srow_shape = {"f1": 4.2, "pw6": -0.128, "pwiv_ret": 0.40}
raises(lambda: A.compare(_srow_shape, dict(_srow_shape)), "acceptance.no_pin_flags",
       "THE _srow SHAPE — f1, pw6, pwiv_ret and no flags — RAISES instead of reading "
       "informative by default")
if live:
    from f1_engine import run as _run
    _si = dict(price=459.45, divs_window=0.30,
               g1_cells=dict(bear=78.66, base=158.76, bull=227.91),
               g2_cells=dict(bear=62.95, base=86.65, bull=109.13),
               weight_steps=[dict(against="G2", defect="year-1 not tied to guided cash figures")],
               probs=dict(bear=0.20, base=0.55, bull=0.25),
               ntm_today=dict(bear=9.65, base=16.84, bull=20.54),
               ntm_horizon=dict(bear=9.65, base=17.06, bull=20.54),
               current_mult=27.29, own_trough=3.68, pct75=7.45,
               eps_cut=0.434, full_scale=0.50, c=1/3,
               bull_choice=27.29, bull_named_argument=True,
               references=dict(floor=66.69, analogue=454.30, mib=218.47),
               cap_bound=False, recognition_share=0.95, with_sensitivities=True,
               band_locked_cells={
                   "lo_0.95": dict(g1=dict(bear=85.0, base=133.0, bull=181.0),
                                   g2=dict(bear=80.0, base=122.0, bull=159.0)),
                   "hi_1.25": dict(g1=dict(bear=75.0, base=118.0, bull=160.0),
                                   g2=dict(bear=72.0, base=109.0, bull=142.0))})
    _rows = _run(_si)["sensitivities"]
    _row = list(_rows.values())[0]
    while isinstance(_row, dict) and "f1" not in _row:
        _row = list(_row.values())[0]
    ok(set(_row) == {"f1", "pw6", "pwiv_ret"},
       "the engine really does emit flagless sensitivity rows (f1_engine.py:421)", str(set(_row)))
    raises(lambda: A.compare(_row, dict(_row)), "acceptance.no_pin_flags",
           "and handing one to compare() raises rather than being adjudicated on a default")
raises(lambda: A.informative({"f1": 4.2, "pw6": 0.1, "pwiv_ret": 0.1, "cap_bound": False}),
       "acceptance.no_pin_flags", "informative() refuses the same leg for the same reason")
raises(lambda: A.informative({"floor_pinned": {"hold": False}, "cap_bound": False}),
       "acceptance.no_pin_flags",
       "a half-filled floor_pinned decides nothing — F7-floor is about ANY floored E leg")
raises(lambda: A.compare(dict(f1=4.2, pw6=0.1, pwiv_ret=0.1,
                              floor_pinned=dict(hold=False, int=False)),
                         inf(4.6, 0.09)),
       "acceptance.no_cap_flag",
       "a leg with no cap flag raises too — a cap that did not bind is stated, not inferred")
raises(lambda: A.compare(inf(4.6, 0.09),
                         dict(f1=0.0, pw6=-0.4, pwiv_ret=-0.7,
                              floor_pinned=dict(hold=True, int=True))),
       "acceptance.no_cap_flag",
       "and the demand does not depend on the OTHER leg: a floor-pinned leg short-circuits "
       "informative(), so this used to raise or not according to what its partner said")

# ---------------------------------------------------------------------------
# The SECOND LEG of pass 5, landed from PR #2. Both legs read the same corpus
# under lens L1 without seeing each other, so some checks below re-prove a defect
# the block above also proves, from different evidence. Neither is deleted: two
# independent reproductions of one defect are worth more than one.
# ---------------------------------------------------------------------------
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
