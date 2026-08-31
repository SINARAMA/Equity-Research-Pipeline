"""pipeline/test_engine.py — v61. One test per confirmed defect in the two engine files.

Scope: `scripts/f1_engine.py` and `scripts/valuation_model.py`, register rows P4.1, P4.4,
P4.5, P4.6, P4.7, P4.8, P4.9, P4.10, P4.15, P4.16, P4.18, P4.19, P4.23, P4.24, and — added
in v64, audit pass 5 — P8.3, P8.4, P8.5, P8.6, P8.7, P8.8, P8.28.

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
# v64 / P8.4 added lattice()'s REQUIRED `base_value` (the empty cell). This fixture holds
# every cell at $20.00, so valuing the empty cell at $20.00 too leaves P4.16's expectation
# EXACTLY where it was — composite 20.00, weights summing to 1.00. The call moved; the
# assertion did not.
_lat = lambda ov: VM.lattice({"g": 20.0, "m": 20.0, "gm": 20.0},
                             {"g": 0.5, "m": 0.5}, 20.0, overrides=ov)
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

# ---------------------------------------------------------------- v64 · audit pass 5

import constants as CONST

print("\n-- P8.6 · the OTHER four rate entry points guard the percent/decimal boundary")
_RIN = VM.Inputs(r=0.10, g=0.02, shares=SHARES, tax=0.21, book0=1000.0)
def _p8_6():
    return (raised(lambda: VM.epv(_RIN, {"normalized EBIT": 5000.0}, r=10.0), ValueError)
            and raised(lambda: VM.epv_floor(8000.0, 0.25, 10.0, 0.0, 1000.0), ValueError)
            and raised(lambda: VM.ddm(_RIN, [3.0] * 5, 0.02, r=10.0), ValueError)
            and raised(lambda: VM.ddm(_RIN, [3.0] * 5, 2.0, r=0.10), ValueError)
            and raised(lambda: VM.residual_income(_RIN, [0.15] * 5, [10.0] * 5, 0.60, r=10.0),
                       ValueError)
            # and the decimal side still returns the gate's own certified floor
            and abs(VM.epv_floor(8000.0, 0.25, 0.10, 0.0, 1000.0)["ps"] - 30.0) < 1e-9)
ok(holds(_p8_6),
   "P8.6  a PERCENT rate RAISES at epv() / epv_floor() / ddm() / residual_income() — "
   "P4.15's guard reached three of this module's seven rate entry points and these four "
   "consumed a percent in silence: epv_floor 0.3000/share against 30.0000, epv 0.6693 "
   "against 66.9349, ddm 0.000508 against 0.059517, residual_income 0.001705 against "
   "2.2169 — a clean 100x, and epv_floor is rule 211's certified constructor of the "
   "structural floor, one of rule 209's three bear-adequacy references",
   f"epv_floor(wacc=10) -> {attempt(lambda: VM.epv_floor(8000.0, 0.25, 10.0, 0.0, 1000.0))[1]}"[:120])

print("\n-- P8.6b · tax and w_debt are FRACTIONS, and rates() now says so")
def _p8_6b():
    return (raised(lambda: E.rates(0.042, 1.10, 0.05, kd_pretax=0.05, tax=21, w_debt=0.30),
                   ValueError)
            and raised(lambda: E.rates(0.042, 1.10, 0.05, kd_pretax=0.05, tax=0.21, w_debt=30),
                       ValueError)
            and abs(E.rates(0.042, 1.10, 0.05, kd_pretax=0.05, tax=0.21,
                            w_debt=0.30)["wacc"] - 0.07975) < 1e-9
            # the endpoints stay legal: an all-debt structure is a structure, 0% tax is a fact
            and abs(E.rates(0.042, 1.10, 0.05, kd_pretax=0.05, tax=0.0,
                            w_debt=1.0)["wacc"] - 0.05) < 1e-9)
ok(holds(_p8_6b),
   "P8.6b  rates(tax=21) and rates(w_debt=30) RAISE — every RATE on that line was guarded "
   "by P4.15 and neither FRACTION was, so tax = 21 made the shield (1 - 21) = -20 and "
   "returned wacc -0.2321, and w_debt = 30 weighted ke at -29 and returned wacc -1.6280. "
   "Both finite, neither flagged; the correct wacc on those inputs is 0.07975",
   f"{attempt(lambda: E.rates(0.042, 1.10, 0.05, kd_pretax=0.05, tax=21, w_debt=0.30))[1]}"[:110])

print("\n-- P8.4 · the lattice's EMPTY CELL is valued at base, not renormalised away")
# Three downside legs at p = 0.30/0.25/0.20 over a $200 base, multiplicative: the empty
# cell — no leg fires — carries 0.70 x 0.75 x 0.80 = 42% of the whole distribution.
_LV = {"g": 170.0, "m": 180.0, "c": 185.0, "gm": 153.0, "gc": 157.25,
       "mc": 166.5, "gmc": 141.525}
_LP = {"g": 0.30, "m": 0.25, "c": 0.20}
def _p8_4():
    lat = VM.lattice(dict(_LV), dict(_LP), 200.0)
    wts = {c: w for c, w, _ in lat["table"]}
    vals = {c: v for c, _, v in lat["table"]}
    return (abs(lat["composite"] - 183.4316) < 5e-4
            and abs(wts[""] - 0.42) < 1e-12 and abs(vals[""] - 200.0) < 1e-12
            and abs(sum(wts.values()) - 1.0) < 1e-12 and len(lat["table"]) == 8
            # REQUIRED, not defaulted: a cell holding 42% of the mass takes no silent value
            and raised(lambda: VM.lattice(dict(_LV), dict(_LP)), TypeError))
ok(holds(_p8_4),
   "P8.4  the empty cell is enumerated at weight 0.4200 and value 200.00 and the composite "
   "is 183.4316 — it used to be dropped and its probability renormalised PRO RATA across "
   "the seven leg cells, giving 171.4338 (-6.54%), with 42% of the distribution pushed onto "
   "the legs and the error biased AWAY from base every time; SKILL.md:794 routes that mass "
   "into base and the line's own comment claimed it did",
   str(attempt(lambda: VM.lattice(dict(_LV), dict(_LP), 200.0)["composite"])[1])[:110])

print("\n-- P8.7 · term_roic's ZERO SENTINEL is resolved before it is interpolated")
def _TS(g, o, cx, troic, lab):
    return VM.Scenario(rev0=1000.0, growth=[g] * 5, opm=[o] * 5, capex=[cx] * 5,
                       da=[0.035] * 5, capex_pct=True, da_pct=True, term_opm=o,
                       term_roic=troic, label=lab)
_MCI = VM.Inputs(r=0.09, g=0.02, shares=SHARES, tax=0.21)
_mcscen = lambda base_troic: {"base": _TS(0.06, 0.14, 0.045, base_troic, "base"),
                              "bear": _TS(0.02, 0.11, 0.055, 0.12, "bear"),
                              "bull": _TS(0.09, 0.17, 0.040, 0.12, "bull")}
_MCKW = dict(n=400, seed=7, locked_base=2.0,
             single_method_reason="DCF-only draw; P8.7 sentinel probe")
def _p8_7():
    # THE INVARIANT: 218z row 18 pins term_roic = 0 to MEAN the discount rate, so writing
    # the discount rate out explicitly must not move a single draw.
    sent = VM.mc(_MCI, _mcscen(0.0), **_MCKW)
    expl = VM.mc(_MCI, _mcscen(0.09), **_MCKW)
    return (abs(sent["p50"] - expl["p50"]) < 1e-12
            and abs(sent["mean"] - expl["mean"]) < 1e-12
            and abs(sent["p50"] - 2.699158) < 1e-5)
ok(holds(_p8_7),
   "P8.7  mc() with the base cell on the 0-sentinel returns exactly what it returns with "
   "the sentinel written out as r = 0.09 (p50 2.699158) — it used to blend the SENTINEL "
   "against the 0.12 rail as if 0 were a rate, so this call RAISED 'terminal ROIC 0.0149 "
   "<= terminal growth 0.0200' naming a cause that was not the cause, and where it cleared "
   "it used troic 0.0600 where 0.1050 was meant: reinvestment 0.3333 against 0.1905, "
   "per-share 2.8152 against 3.2183, -12.53%",
   str(attempt(lambda: VM.mc(_MCI, _mcscen(0.0), **_MCKW)["p50"])[1])[:110])

print("\n-- P8.8 · a ledger row's pp carries no sign for the body to discard")
_mv = lambda pp: [{"from": "bear", "to": "bull", "pp": pp,
                   "evidence": "guided FY cash figures", "source": "2026-01-14 10-K"}]
def _p8_8():
    return (raised(lambda: E.probabilities(_mv(-0.05)), ValueError, want="UNSIGNED")
            and E.probabilities(_mv(0.05)) == dict(bear=0.20, base=0.50, bull=0.30))
ok(holds(_p8_8),
   "P8.8  a ledger row stating pp = -0.05 RAISES and pp = +0.05 still returns "
   "0.20/0.50/0.30 — the guard read abs(abs(pp) - PROB_STEP), which validated the SIGN and "
   "then admitted it, while the body applied +PROB_STEP unconditionally, so +0.05 and -0.05 "
   "returned the IDENTICAL distribution and a signed row's direction vanished",
   str(attempt(lambda: E.probabilities(_mv(-0.05)))[1])[:110])

print("\n-- P8.5 · the dividend is REQUIRED in the exit-plan machinery too")
def _p8_5():
    return (raised(lambda: VM.f1_at_price(100.0, dict(bear=78.0, base=120.0, bull=160.0),
                                          dict(bear=51.47, base=110.67, bull=148.50),
                                          dict(bear=0.25, base=0.50, bull=0.25)), TypeError)
            and raised(lambda: VM.exit_targets(
                {k: v for k, v in INPUTS().items() if k != "divs_window"}, 6.0, False),
                KeyError, want="divs_window"))
ok(holds(_p8_5),
   "P8.5  f1_at_price without `divs` is a TypeError and exit_targets on inputs missing "
   "`divs_window` is a KeyError — v60 added the parameter and DEFAULTED it to 0.0, the "
   "i.get('divs_window', 0.0) pattern P4.1 had just removed one function along. Dropping "
   "$2.50 on this $100 fixture moved the score-6.0 price 98.64 against 100.04, and the "
   "engine scores 6.1374 at the price the function called the score-6.0 price",
   str(attempt(lambda: VM.exit_targets(
       {k: v for k, v in INPUTS().items() if k != "divs_window"}, 6.0, False))[1])[:110])

print("\n-- P8.3 · a cap-bound run whose capped curve never reaches 6.0 has NO buy price")
def _p8_3():
    capped = VM.exit_targets(INPUTS(cap_bound=True), 4.0, True)
    return (capped[6.0] is None                      # 0.70 x 6.0 + 0.30 x 4.0 = 5.40 < 6.0
            and capped[5.0] is not None and capped[4.0] is not None
            # and the flag cannot disagree with the run it is solving
            and raised(lambda: VM.exit_targets(INPUTS(cap_bound=True), 4.0, False), ValueError))
ok(holds(_p8_3),
   "P8.3  on a rule-206 cap-bound run with Q = 4.0 the buy price is None — E is capped at "
   "E_CAP 6.0 so the total plateaus at 5.40 and NO price reaches 6.0, which is 'no BUY'. "
   "exit_targets and f1_at_price had no cap_bound parameter at all and solved "
   "0.70 x E_uncapped + 0.30 x Q, printing an entry at $95.57 on this fixture",
   str(attempt(lambda: VM.exit_targets(INPUTS(cap_bound=True), 4.0, True))[1])[:110])

print("\n-- P8.28 · exit_targets ROUND TRIP: the price returned for target t re-scores t")
# TOLERANCE, and where it comes from: the scan walks DOWN in $0.01 steps and returns the
# first price whose total reaches the target, so the answer overshoots by at most one
# step's worth of score. Measured on this fixture: 6.00046 at $100.06 against 5.99952 at
# $100.07 — 0.00094 per cent. 0.001 is one step, and nothing looser is claimed.
_RT_TOL = 0.001
_RT_I = INPUTS()
def _rescore(p, q=6.0, cap=False):
    """Re-score the run at price p with current_mult RE-DERIVED — rule 40's current_fwd is
    price / ntm_today, which is the term exit_targets used to hold frozen."""
    r = E.run(dict(_RT_I, price=p, current_mult=p / _RT_I["ntm_today"]["base"],
                   cap_bound=cap, with_sensitivities=False))
    e = r["core"]["e_uncapped"]
    return 0.70 * (min(e, CONST.E_CAP) if cap else e) + 0.30 * q
def _p8_28():
    rt = VM.exit_targets(_RT_I, 6.0, False)
    return (all(rt[t] is not None for t in (6.0, 5.0, 4.0))
            # (i) the round trip closes
            and all(abs(_rescore(rt[t]) - t) <= _RT_TOL for t in (6.0, 5.0, 4.0))
            # (ii) it is the HIGHEST such price: one cent up and the target is missed
            and all(_rescore(round(rt[t] + 0.01, 2)) < t for t in (6.0, 5.0, 4.0))
            # (iii) the T2 / refresh clause: at T2 the refreshed run scores 4.0, not 4.53
            and abs(_rescore(rt[4.0]) - 4.0) <= _RT_TOL)
ok(holds(_p8_28),
   "P8.28  every returned target re-scores its own target through f1_engine.run() with "
   "current_mult re-derived, within 0.001 (one $0.01 scan step): T1 $111.82 -> 5.00018, "
   "T2 $126.67 -> 4.00024. exit_targets was handed hp_prices computed at the run's OWN "
   "price and held them fixed as it varied the price, printing T1 $108.74 and T2 $118.01, "
   "which re-score 5.2469 and 4.5352 — 2.75% and 6.84% LOW, one-directional for every name "
   "and every c < 1, so the position is sold early",
   str(attempt(lambda: VM.exit_targets(_RT_I, 6.0, False))[1])[:110])

print(f"\n  test_engine: {P}/{P+F}")
sys.exit(1 if F else 0)
