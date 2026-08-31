"""pipeline/test_engine.py — v61. One test per confirmed defect in the two engine files.

Scope: `scripts/f1_engine.py` and `scripts/valuation_model.py`, register rows P4.1, P4.4,
P4.5, P4.6, P4.7, P4.8, P4.9, P4.10, P4.15, P4.16, P4.18, P4.19, P4.23, P4.24.

EVERY check below was run against the pre-fix files first and FAILS there — the numbers in
the failure clauses are what the original code actually returned on these exact inputs, not
estimates. That is the only thing that makes a regression test a regression test: a check
that passes on the broken code certifies nothing, and this package has shipped one of those
before ("v58 fixed everything", when v58 had only added C12).

The harness is test_sources.py's, with one deviation named here: its `raises(fn, code, msg)`
matches a `sources.Raise.code` string, and these two modules raise plain KeyError/ValueError,
so `code` is the exception CLASS and an optional `want` substring stands in for the code.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import f1_engine as E
import valuation_model as VM

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")

def attempt(fn):
    """(True, value) on a return; (False, exception) on a raise — so a check can state
    what the ORIGINAL code did without the harness dying on the fixed code's raise."""
    try:
        return True, fn()
    except Exception as e:                      # noqa: BLE001 — the harness IS the reporter
        return False, e

def holds(fn):
    """True only where fn() returns True. An exception counts as a FAILED CHECK, never as
    a crashed file: these checks are aimed at code that does not carry the fix yet, where
    the call itself can be the failure — a TypeError (beta_band had no `size` parameter,
    mc() no `locked_base`) or a KeyError (there was no cap-end row to read)."""
    returned, v = attempt(fn)
    return returned and v is True

def raised(fn, code, want=None):
    returned, v = attempt(fn)
    return (not returned) and isinstance(v, code) and (want is None or want in str(v))

def raises(fn, code, name, want=None):
    returned, v = attempt(fn)
    if returned:
        ok(False, name, f"NO RAISE — returned {v!r}")
    elif not isinstance(v, code):
        ok(False, name, f"raised {type(v).__name__} not {code.__name__}: {v}")
    elif want is not None and want not in str(v):
        ok(False, name, f"message does not name {want!r}: {v}")
    else:
        ok(True, name)

# ---------------------------------------------------------------- shared fixtures

def INPUTS(**over):
    """A complete, valid INPUTS dict (f1_engine's module schema). $100 stock, dividends
    $2.50 over the window, bear/base/bull locked at 78/120/160, all three rule-209
    references below price so the bear stands. F1 = 6.0 on the fixed engine."""
    i = dict(
        price=100.0, divs_window=2.50,
        g1_cells=dict(bear=80.0, base=125.0, bull=170.0),
        g2_cells=dict(bear=76.0, base=115.0, bull=150.0),
        weight_steps=[],
        probs=dict(bear=0.25, base=0.50, bull=0.25),
        ntm_today=dict(bear=6.00, base=8.00, bull=9.50),
        ntm_horizon=dict(bear=6.10, base=8.30, bull=9.90),
        current_mult=12.50, own_trough=8.00, pct75=16.00,
        eps_cut=0.25, full_scale=0.40, c=1/3,
        references=dict(floor=70.0, analogue=82.0, mib=88.0),
        cap_bound=False, recognition_share=0.70, with_sensitivities=False)
    i.update(over)
    return i

BAND = {"lo_0.95": dict(g1=dict(bear=85.0, base=133.0, bull=181.0),
                        g2=dict(bear=80.0, base=122.0, bull=159.0)),
        "hi_1.25": dict(g1=dict(bear=75.0, base=118.0, bull=160.0),
                        g2=dict(bear=72.0, base=109.0, bull=142.0))}

# The valuation fixture. Rates are DECIMALS; the build-up is stated in full so the
# beta-band centre can be asserted against it (P4.9) and so P4.15's percent/decimal pair
# is measured on one scenario: ps = 2.4300 at r = 0.097, ps = 0.0187 at r = 9.7.
RF, BETA, ERP, SIZE, ILLIQ = 0.042, 1.10, 0.05, 0.01, 0.03
KE = VM.cost_of_equity(RF, BETA, ERP, 0.0, SIZE, ILLIQ)          # 0.137
SHARES = 590.1257303968492
SBASE = VM.Scenario(rev0=1000.0, growth=[0.06]*5, opm=[0.14]*5,
                    capex=[0.045]*5, da=[0.035]*5, capex_pct=True, da_pct=True,
                    term_opm=0.14, term_roic=0.0, label="base")
SBEAR = VM.Scenario(rev0=1000.0, growth=[0.02]*5, opm=[0.11]*5,
                    capex=[0.055]*5, da=[0.035]*5, capex_pct=True, da_pct=True,
                    term_opm=0.11, term_roic=0.0, label="bear")
SBULL = VM.Scenario(rev0=1000.0, growth=[0.09]*5, opm=[0.17]*5,
                    capex=[0.040]*5, da=[0.035]*5, capex_pct=True, da_pct=True,
                    term_opm=0.17, term_roic=0.0, label="bull")
INP = VM.Inputs(r=KE, g=0.02, shares=SHARES, tax=0.21)
SCEN = {"base": SBASE, "bear": SBEAR, "bull": SBULL}

# ---------------------------------------------------------------- f1_engine

print("\n-- P4.1 · the dividend is a REQUIRED input, not a default of zero")
_no_divs = {k: v for k, v in INPUTS().items() if k != "divs_window"}
raises(lambda: E.run(_no_divs),
       KeyError,
       "P4.1  omitting divs_window RAISES — it used to score the 60%-weight hold leg as "
       "a stock that pays nothing (F1 6.0 with $2.50 on a $100 stock, 5.8 without)",
       want="divs_window")

print("\n-- P4.4 · the rule-213 cap row is AT the cap, on a run with no weight steps")
_nosteps = lambda: E.sensitivities(INPUTS(with_sensitivities=True, band_locked_cells=BAND))
def _p4_4():
    caps = _nosteps()
    atcap = E.sensitivities(INPUTS(
        with_sensitivities=True, band_locked_cells=BAND,
        weight_steps=[dict(against="G2", defect="a"), dict(against="G2", defect="b")]))
    return (caps["weights_cap_against_G2"]["weights"] == (0.60, 0.40)
            and caps["weights_cap_against_G1"]["weights"] == (0.40, 0.60)
            and caps["weights_cap_against_G2"]["f1"] != caps["weights_50_50"]["f1"]
            and "note" not in atcap["weights_cap_against_G2"])
ok(holds(_p4_4),
   "P4.4  a run carrying no weight steps prints the cap row at 60/40 (F1 6.1) and at "
   "40/60 (5.9), not a second copy of the 50/50 row (6.0) — and a run ALREADY at the cap "
   "computes it instead of printing 'beyond 60/40 cap — not computable'",
   str({k: v for k, v in attempt(_nosteps)[1].items() if k.startswith("weights")})[:170]
   if attempt(_nosteps)[0] else str(attempt(_nosteps)[1])[:170])

print("\n-- P4.5 · an unmeasurable quantity is not a maximally unfavourable one")
raises(lambda: E.f1_block(100.0, dict(bear=80.0, base=120.0, bull=float("nan")),
                          dict(bear=85.0, base=125.0, bull=150.0), 1.0,
                          dict(bear=0.25, base=0.50, bull=0.25)),
       ValueError,
       "P4.5  a NaN locked bull RAISES in _interp — it used to map to the table's lowest "
       "band (0.0), scoring an unresolvable leg as maximally unfavourable: F1 4.6 vs 7.5, "
       "the exact reading rule 209a(iii) and the function's own docstring prohibit",
       want="209a(iii)")

print("\n-- P4.6 · the adequacy test's n/m outcome is handled, not fallen through")
_nm = INPUTS(price=60.0, current_mult=7.50,
             g1_cells=dict(bear=95.0, base=125.0, bull=170.0),
             g2_cells=dict(bear=91.0, base=115.0, bull=150.0))
ok(E.adequacy(93.0, 70.0, 82.0, 88.0, 60.0)["outcome"] == "n_m"
   and raised(lambda: E.run(_nm), ValueError, want="n/m"),
   "P4.6  a price below all three references (bear 93 over a shallowest of 88) RAISES — "
   "the engine used to score the bear the test had just rejected and print "
   "rails.note='bear stands; no rebuild required' over it — a full 10.0 on this input",
   str(attempt(lambda: E.run(_nm))[1])[:90])

print("\n-- P4.7 · a caller-supplied probs dict is still a distribution")
raises(lambda: E.run(INPUTS(probs=dict(bear=0.25, base=0.50, bull=0.20))),
       ValueError,
       "P4.7  probs summing to 0.95 RAISES — supplying the dict bypassed probabilities() "
       "and rule 208's own sum-to-1 test, and every PW object shrank together: F1 6.0 -> 5.6",
       want="rule 208")

print("\n-- P4.19 · the c = 0 row cannot be dropped by omitting its condition")
raises(lambda: E.sensitivities({k: v for k, v in
                                INPUTS(with_sensitivities=True,
                                       band_locked_cells=BAND).items()
                                if k != "recognition_share"}),
       ValueError,
       "P4.19  a missing recognition_share RAISES — it used to default to 0, fail the > 2/3 "
       "test and silently drop the MANDATORY c = 0 sensitivity row (6 rows printed, 7 owed)",
       want="recognition_share")

print("\n-- P4.18 · 'G1' and 'G2' are the closed list of group names")
_g1, _g2 = dict(bear=1.0, base=2.0, bull=3.0), dict(bear=3.0, base=4.0, bull=5.0)
raises(lambda: E.group_lock(_g1, _g2, [dict(against="g2", defect="year-1 not tied to "
                                                               "guided cash figures")]),
       ValueError,
       "P4.18  a weight step against 'g2' RAISES — any string but the exact 'G2' used to "
       "move the weight the OTHER way: 0.45/0.55 and base 3.1 against 0.55/0.45 and 2.9",
       want="G1")

print("\n-- P4.15 · rates cross a percent/decimal boundary and it is now guarded")
ok(raised(lambda: E.rates(4.25, 1.10, 4.33), ValueError)
   and raised(lambda: VM.dcf(INP, SBASE, r=9.7), ValueError)
   and raised(lambda: VM.cost_of_equity(4.25, 1.10, 4.33), ValueError),
   "P4.15  a PERCENT rate RAISES at rates() / cost_of_equity() / dcf() — macro.py emits "
   "4.25 and these took decimals, so rates(4.25, 1.10, 4.33) returned ke = 9.013 and "
   "dcf(r=9.7) returned $0.0187/share against $2.4300 at r = 0.097",
   f"{attempt(lambda: E.rates(4.25, 1.10, 4.33))[1]}"[:90])

print("\n-- P4.24 · the horizon price carries no net-buyback term, and now says why")
_hp = E.run(INPUTS())["horizon_prices"]
_want = {k: INPUTS()["ntm_horizon"][k] * E.run(INPUTS())["exits"][k] for k in E.SCEN}
ok(not hasattr(VM, "horizon_price") and all(abs(_hp[k] - _want[k]) < 1e-12 for k in _hp),
   "P4.24  valuation_model.horizon_price() is GONE and run() states at the site why: "
   "ntm_horizon is a PER-SHARE metric at the horizon, so its (1 + buyback_yield) would "
   "double-count the share-count change and its `distributions` would double-count the "
   "divs f1_block already adds once — a dead helper that looked load-bearing",
   f"horizon_price present={hasattr(VM, 'horizon_price')}")

# ---------------------------------------------------------------- valuation_model

print("\n-- P4.8 · the bear exit interpolates between ceiling and floor, both ends clamped")
_be = VM.bear_exit_multiple(12.0, 15.0, 8.0, -0.30, 0.50)
ok(abs(_be - 12.0) < 1e-9,
   "P4.8  a bear case modelling EPS GROWTH (eps_cut = -0.30) returns the 12.00 ceiling, "
   "not 15.60 — the un-floored min(1, cut/full_scale) went negative and walked the bear "
   "exit back out through the top, above the bull exit",
   f"got {_be:.4f}")

print("\n-- P4.9 · the beta band brackets the valuation the run actually locked")
_locked_ps = VM.dcf(INP, SBASE)["ps"]
def _p4_9():
    band = VM.beta_band(INP, SBASE, RF, ERP, BETA, size=SIZE, illiq=ILLIQ)
    return (abs(band[round(BETA, 2)] - _locked_ps) < 1e-9
            and raised(lambda: VM.beta_band(INP, SBASE, RF, ERP, BETA), ValueError))
ok(holds(_p4_9),
   "P4.9  beta_band takes the size/illiquidity premia and asserts its centre reproduces "
   f"dcf(inp, s)['ps'] = {_locked_ps:.4f}; omitting them RAISES instead of quietly "
   "bracketing a rate 4.0pp lower — measured centre 2.4300 against the locked 1.6767, +44.9%",
   str(attempt(lambda: VM.beta_band(INP, SBASE, RF, ERP, BETA, size=SIZE, illiq=ILLIQ))[1])[:120])

print("\n-- P4.10 · a correlation set that is not a correlation matrix stops the run")
ok(raised(lambda: VM._chol3(1.5, 0.0, 0.0), ValueError)
   and raised(lambda: VM._chol3(0.9, 0.9, -0.9), ValueError)
   and raised(lambda: VM.mc(INP, SCEN, corr={("g", "m"): 1.5}, n=200,
                            locked_base=2.0, single_method_reason="x"), ValueError),
   "P4.10  |rho| > 1 and a non-positive-definite set both RAISE — the two "
   "max(1e-12, ...) guards failed OPEN and printed a clean quantile table (p50 1.7938 at "
   "rho = 1.5, p50 1.7848 on a set no joint distribution has)",
   str(attempt(lambda: VM.mc(INP, SCEN, corr={("g", "m"): 1.5}, n=200,
                             locked_base=2.0, single_method_reason="x"))[1])[:90])

print("\n-- P4.16 · a lattice override names an existing cell or it is a mis-specification")
_lat = lambda ov: VM.lattice({"g": 20.0, "m": 20.0, "gm": 20.0},
                             {"g": 0.5, "m": 0.5}, overrides=ov)
_mg = _lat({"mg": 0.25})
ok(abs(_mg["composite"] - 20.0) < 1e-9
   and abs(sum(wt for _, wt, _ in _mg["table"]) - 1.0) < 1e-9
   and raised(lambda: _lat({"c": 0.25}), ValueError),
   "P4.16  an override keyed 'mg' now normalises onto the 'gm' cell it names (composite "
   "20.00, weights summing to 1.00) instead of joining the denominator as a fourth cell "
   "nothing reads — which printed composite 15.00 over weights summing to 0.75 — and a key "
   "naming NO cell RAISES rather than being absorbed",
   str(_mg))

print("\n-- P4.23 · mc() states the basis it actually has")
_stated = lambda: VM.mc(INP, SCEN, n=400, locked_base=2.0,
                        single_method_reason="owner-earnings DCF is the only rate-bearing cell")
def _p4_23():
    m = _stated()
    return (raised(lambda: VM.mc(INP, SCEN, n=200), ValueError)
            and m["basis_is_locked_blend"] is False and "NOT" in m["basis"]
            and "BASIS MISMATCH" in m["mismatch_line"]
            and ("ABOVE" in m["mismatch_line"] or "BELOW" in m["mismatch_line"]))
ok(holds(_p4_23),
   "P4.23  mc() RAISES without a stated single-method reason and a locked_base, and labels "
   "its output as DCF-parameterised and NOT rule 212's locked-blend basis — it used to "
   "return basis='DCF (drivers parameterize it directly)' under a docstring claiming v40 "
   "had fixed the line, while drawing every path through dcf() alone",
   str(attempt(lambda: VM.mc(INP, SCEN, n=200).get("basis"))[1])[:120])

print(f"\n  test_engine: {P}/{P+F}")
sys.exit(1 if F else 0)
