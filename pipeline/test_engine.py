"""pipeline/test_engine.py — v61. One test per confirmed defect in the two engine files.

Scope: `scripts/f1_engine.py` and `scripts/valuation_model.py`, register rows P4.1, P4.4,
P4.5, P4.6, P4.7, P4.8, P4.9, P4.10, P4.15, P4.16, P4.18, P4.19, P4.23, P4.24; added
in v64, audit pass 5 — P8.3, P8.4, P8.5, P8.6, P8.7, P8.8, P8.28, P8.40, P8.41, P8.42, P8.43,
P8.78; and added in v66, audit pass 6 (lens L2, silent defaults and fail-open guards) —
P9.1, P9.2, P9.3, P9.4, P9.5, P9.6, P9.7, P9.8.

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

# v70 / P11.32. The method cells RE-LOCKED on the bear and the bull acceleration path — the
# third of the three sensitivity prints SKILL.md:1001 and memo.md:178 make mandatory on every
# run, and the one the engine did not emit at all. Same shape as BAND, because the row is built
# the same way: re-lock, re-run. Every locked bear here stays inside the fixture's rule-209
# references (floor 70, mib 88), so the rows exercise the growth path and not the BOTH-RAILS
# raise, which is P4.6's control and a different guarantee.
GROWTH = {"bear_path": dict(g1=dict(bear=74.0, base=112.0, bull=150.0),
                            g2=dict(bear=70.0, base=104.0, bull=133.0)),
          "bull_path": dict(g1=dict(bear=86.0, base=138.0, bull=190.0),
                            g2=dict(bear=82.0, base=127.0, bull=167.0))}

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
# v70 / P11.32: both calls now also carry growth_path_locked_cells, which sensitivities()
# requires since the third mandatory print landed. The FIXTURE gained an input; the P4.4
# expectations below — 60/40, 40/60, and a cap row that is not a copy of the 50/50 row — are
# unchanged, and so are their numbers.
_nosteps = lambda: E.sensitivities(INPUTS(with_sensitivities=True, band_locked_cells=BAND,
                                          growth_path_locked_cells=GROWTH))
def _p4_4():
    caps = _nosteps()
    atcap = E.sensitivities(INPUTS(
        with_sensitivities=True, band_locked_cells=BAND, growth_path_locked_cells=GROWTH,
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
    # v68 / P10.4 moved the ACCESSOR, not the assertion: the band used to be keyed by
    # round(b, 2) and this line read band[round(BETA, 2)]. It is keyed by POSITION now, so the
    # centre is named rather than re-derived. The quantity asserted -- the centre reproduces
    # dcf(inp, scen_base)["ps"] at inp.r -- is P4.9's, unchanged, to the same 1e-9.
    return (abs(band["centre"]["ps"] - _locked_ps) < 1e-9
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
    return (raised(lambda: VM.epv(_RIN, {"normalized EBIT": 5000.0}, wacc=10.0), ValueError)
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

# ---------------------------------------------------------------------------
# The SECOND LEG of pass 5, landed from PR #2. Both legs read the same corpus
# under lens L1 without seeing each other, so some checks below re-prove a defect
# the block above also proves, from different evidence. Neither is deleted: two
# independent reproductions of one defect are worth more than one.
# ---------------------------------------------------------------------------
# ================================================================ v64 · the engine and model rows
# Same discipline as the block above: every check here was run against the STASHED pre-fix
# scripts/f1_engine.py and scripts/valuation_model.py first and FAILS there. The numbers in
# the failure clauses are what the original code actually returned on these exact inputs.

import inspect as _inspect

print("\n-- P8.78 · the reverse rate is solved on the LOCKED BLEND, not on one DCF cell")
RR_INP = VM.Inputs(r=0.09, g=0.02, shares=100.0, book0=400.0, tax=0.21)
RR_SCEN = VM.Scenario(rev0=1000.0, growth=[0.05]*5, opm=[0.12]*5, capex=[0.05]*5,
                      da=[0.04]*5, capex_pct=True, da_pct=True, term_opm=0.12, label="base")
RR_BLEND = [(0.60, lambda r: VM.dcf(RR_INP, RR_SCEN, r=r)["ps"]),
            (0.40, lambda r: VM.residual_income(RR_INP, [0.15]*5, [5.0]*5, 0.60, r=r)["ps"])]
RR_PRICE = 9.6875
def _p8_34():
    out = E.solve_reverse_rate(RR_INP, RR_SCEN, RR_PRICE, blend=RR_BLEND)
    blended = lambda r: sum(w * c(r) for w, c in RR_BLEND)
    return (abs(blended(out["r_star"]) - RR_PRICE) < 1e-6          # solved ON the blend
            and abs(out["r_star"] - 0.0914626) < 1e-5              # the mandated answer
            and abs(out["r_star_single_dcf"] - 0.1160307) < 1e-5   # the diagnostic, kept
            and abs(out["delta_r"] - (out["r_star"] - RR_INP.r)) < 1e-12
            and out["r_star"] != out["r_star_single_dcf"]
            # a blend that is not stated RAISES; there is no single-cell fallback
            and raised(lambda: E.solve_reverse_rate(RR_INP, RR_SCEN, RR_PRICE), ValueError)
            and raised(lambda: E.solve_reverse_rate(RR_INP, RR_SCEN, RR_PRICE,
                                                    blend=[(0.6, RR_BLEND[0][1])]), ValueError))
ok(holds(_p8_34),
   "P8.78  solve_reverse_rate bisects the LOCKED BLEND (SKILL.md:1029, 'The rule: solve on "
   "the blend') and returns all three objects rule 209 requires printed — r* 9.1463%, the "
   "single-DCF r* 11.6031% beside it as the DIAGNOSTIC, and the delta-r — where it used to "
   "return the single-cell number alone, 245.7bp away, under a docstring calling it 'the "
   "MIB's rate'; a blend that is not stated now RAISES instead of falling back to one cell",
   str(attempt(lambda: E.solve_reverse_rate(RR_INP, RR_SCEN, RR_PRICE, blend=RR_BLEND))[1])[:150])

print("\n-- P8.3 · f1_at_price IS f1_block, under the rule-206 cap as well as without it")
_R35 = E.run(INPUTS(cap_bound=True))
_V35, _HP35, _PR35 = _R35["locked"], _R35["horizon_prices"], _R35["probs"]
def _p8_35():
    from constants import E_CAP
    # THE STRUCTURAL CHECK: the two F1s are one function, swept over price, for BOTH values
    # of cap_bound. This closes P8.3 and guards P3.2's dividend term at the same time.
    for cb in (False, True):
        for k in range(1, 401):
            p = 40.0 + k * 0.5
            a = VM.f1_at_price(p, _V35, _HP35, _PR35, 2.50, cap_bound=cb)
            b = E.f1_block(p, _V35, _HP35, 2.50, _PR35, cap_bound=cb)
            if abs(round(a, 1) - b["f1"]) > 1e-9:
                return False
            if abs(a - (min(b["e_uncapped"], E_CAP) if cb else b["e_uncapped"])) > 1e-12:
                return False
    # MERGE NOTE: the second leg wrote this against the pre-P8.28 signature
    # exit_targets(values, hp_prices, probs, q, divs=, cap_bound=) and pinned {6.0: 90.56,
    # 5.0: 98.46, 4.0: 107.05}. P8.28 replaced that scan: the targets are now solved by
    # RE-RUNNING f1_engine.run() at each candidate price, so the horizon prices move with the
    # price and those three constants are the OLD curve's. The claim under test is unchanged
    # and is the one the register row states — under the cap the maximum attainable total is
    # 4.2 + 0.3Q, so at Q = 2.0 the 6.0 and 5.0 targets have NO solution and the function owes
    # None by its own docstring, where it used to publish a price for each.
    capped = VM.exit_targets(INPUTS(cap_bound=True), 2.0, True)
    return capped[6.0] is None and capped[5.0] is None
ok(holds(_p8_35),
   "P8.3  f1_at_price(p, ...) == f1_block(p, ...)['f1'] over an 800-point price sweep for "
   "BOTH values of cap_bound, and exit_targets returns None for a target the cap makes "
   "unreachable — on this cap_bound run at Q = 2.0 it used to publish {6.0: 90.56, 5.0: "
   "98.46}, and 90.56 scores 0.70 x 6.0 + 0.30 x 2.0 = 4.80 on the run's own f1_block chain, "
   "1.20 below the target it was named for (98.46 likewise 0.20 below 5.0)",
   str(attempt(lambda: VM.exit_targets(INPUTS(cap_bound=True), 2.0, True))[1])[:150])

print("\n-- P8.6 · EVERY public entry point that takes a rate refuses a percent (enumerated)")
# The functions are found by inspect.signature, NEVER re-typed: P4.15's guard was applied
# from a hand-written list of three and the four entry points that were not on that list
# survived for three releases. A public callable carrying a rate-named parameter with no
# entry in _P836_CALLS FAILS this check — adding one is how a new entry point gets covered.
_P836_INP = VM.Inputs(r=0.10, g=0.02, shares=1000.0, net_cash=0.0, book0=400.0, tax=0.25)
_P836_SCEN = VM.Scenario(rev0=1000.0, growth=[0.05]*5, opm=[0.12]*5, capex=[0.05]*5,
                         da=[0.04]*5, capex_pct=True, da_pct=True, term_opm=0.12)
_merge = lambda base, kw: dict(base, **kw)
_P836_CALLS = {
    # v70 / P11.2 (Fixer B): `tax` is stated here. This entry used to build Inputs with no tax
    # at all, and once P11.2 made tax REQUIRED the call raised for the MISSING KEYWORD rather
    # than for the percent the check injects — `raised(..., ValueError)` cannot tell the two
    # apart, so the row would have gone on printing PASS while testing a different guard. That
    # is the P9.10 / P9.64 / P9.75 shape: a check that passes for the wrong reason.
    "Inputs":          lambda **kw: VM.Inputs(**_merge(dict(r=0.10, g=0.02, shares=1000.0,
                                                            tax=0.25), kw)),
    "dcf":             lambda **kw: VM.dcf(_P836_INP, _P836_SCEN, **kw),
    # v78 / P11.116: `omega` moved from the positional 0.60 to a merged keyword. The
    # enumeration now drives this entry point at omega as well as at r (P11.117 put omega's
    # name in VM.RATE_PARAMS), and injecting a keyword the call already passes positionally is
    # a TypeError, which `raised(..., ValueError)` would have reported as a coverage failure
    # rather than as what it is. The rate injection and the 0.60 fade are both unchanged.
    "residual_income": lambda **kw: VM.residual_income(_P836_INP, [0.15]*5, [5.0]*5,
                                                       **_merge(dict(omega=0.60), kw)),
    "epv":             lambda **kw: VM.epv(_P836_INP, {"normalized EBIT": 4000.0}, **kw),
    "epv_floor":       lambda **kw: VM.epv_floor(**_merge(
        dict(ebit_8q_sum=8000.0, tax=0.25, wacc=0.075, net_cash=0.0, shares=1000.0), kw)),
    "ddm":             lambda **kw: VM.ddm(**_merge(
        dict(inp=_P836_INP, div_path=[100.0]*5, g_term=0.02), kw)),
    "cost_of_equity":  lambda **kw: VM.cost_of_equity(**_merge(
        dict(rf=0.042, beta=1.10, erp=0.05), kw)),
    "beta_band":       lambda **kw: VM.beta_band(**_merge(
        dict(inp=INP, scen_base=SBASE, rf=RF, erp=ERP, beta=BETA, size=SIZE, illiq=ILLIQ), kw)),
    "rates":           lambda **kw: E.rates(**_merge(dict(rf=0.042, beta=1.10, erp=0.05), kw)),
    # v78 / P11.116. FOUR ENTRY POINTS THAT THIS ENUMERATION HAD NEVER DRIVEN, because it binds
    # by parameter NAME and none of their names were declared: rule 205's mandatory post-lock
    # line names its four rates in English (oe_yield, growth, mult_change, net_buyback_yield)
    # and intersected VM.RATE_PARAMS on NOTHING, so the check advertising discovery over both
    # modules returned 28 pairs and contributed none for it while it took four decimal rates
    # with no unit guard at all. bear_exit_multiple() intersected on nothing either (P11.119),
    # Scenario's growth PATH on nothing (P11.118), and residual_income() on `r` alone while
    # omega sat unguarded in the same call (P11.117). The names are declared with RATE_PARAMS
    # now, which is what puts these four rows here: an entry point carrying a declared name
    # with no entry in this dict FAILS the check, and that is the whole mechanism.
    "Scenario":        lambda **kw: VM.Scenario(**_merge(
        dict(rev0=1000.0, growth=[0.05]*5, opm=[0.12]*5, capex=[0.05]*5, da=[0.04]*5,
             capex_pct=True, da_pct=True, term_opm=0.12), kw)),
    "bear_exit_multiple": lambda **kw: VM.bear_exit_multiple(**_merge(
        dict(current_fwd=12.5, warranted=12.0, own_trough_5y=8.0, eps_cut=0.25,
             full_scale_cut=0.40), kw)),
    "expected_return_decomposition": lambda **kw: VM.expected_return_decomposition(**_merge(
        dict(oe_yield=0.05, growth=0.03, mult_change=0.0, net_buyback_yield=0.01), kw)),
    "exit_multiples":  lambda **kw: E.exit_multiples(**_merge(
        dict(current_mult=12.5, warranted=12.0, own_trough=8.0, eps_cut=0.25, full_scale=0.40,
             c=1/3, pct75=16.0), kw)),
}
def _p8_36_targets():
    found = []
    for mod in (VM, E):
        for name, obj in list(vars(mod).items()):
            if name.startswith("_") or not (_inspect.isfunction(obj) or _inspect.isclass(obj)):
                continue
            if getattr(obj, "__module__", None) != mod.__name__:
                continue
            try:
                params = set(_inspect.signature(obj).parameters)
            except (TypeError, ValueError):
                continue
            for p in sorted(params & set(VM.RATE_PARAMS)):
                found.append((name, p))
    return found
def _p8_36():
    targets = _p8_36_targets()
    if len(targets) < 15:                       # the enumeration must actually find them
        return False
    for name, p in targets:
        call = _P836_CALLS.get(name)
        if call is None:
            return False                        # a rate-taking entry point with no coverage
        if not raised(lambda: call(**{p: 7.5}), ValueError):
            return False
    # and the three measured 100x readings from the register row, as calls that are legal
    # against BOTH the pre-fix and the post-fix signatures
    return (raised(lambda: VM.epv_floor(8000.0, 0.25, 7.5, 0.0, 1000.0), ValueError)
            and raised(lambda: VM.residual_income(_P836_INP, [0.15]*5, [5.0]*5, 0.60, r=7.5),
                       ValueError)
            # This one deliberately omits `tax`, and the ORDER INSIDE Inputs.__post_init__ is
            # load-bearing for it: P8.6's percent-unit guards run BEFORE P11.2's required-tax
            # sentinel, so r = 7.5 raises on the UNIT, which is the register's measured 100x
            # reading (ps 0.0133 against 1.6964) and the only thing this line asserts. Move the
            # tax sentinel ahead of the unit guards and this check silently starts testing the
            # missing keyword instead — the same wrong-reason pass the "Inputs" entry above was
            # rescued from. Do not reorder them.
            and raised(lambda: VM.ddm(VM.Inputs(r=7.5, g=0.02, shares=100.0), [100.]*5, 0.02),
                       ValueError))
ok(holds(_p8_36),
   "P8.6  every public entry point carrying a rate-named parameter — found through "
   "inspect.signature over both modules, not from a list — RAISES on a percent. P4.15 guarded "
   "dcf/rates/cost_of_equity from a hand-written list of three and left epv_floor(), epv(), "
   "ddm() and residual_income() taking a percent silently: epv_floor(8000.0, 0.25, 7.5, 0.0, "
   "1000.0)['ps'] returned 0.40 against 40.00 at 0.075 — a 100x error in the constructor rule "
   "211 names as owning the structural floor — epv(inp, {'EBIT': 4000.0}, 7.5)['ps'] 0.40 "
   "against 40.00, ddm(Inputs(r=7.5), [100.]*5, 0.02)['ps'] 0.0133 against 1.6964",
   str(attempt(lambda: f"{len(_p8_36_targets())} rate-taking (function, param) pairs: "
                       f"{sorted(set(n for n, _ in _p8_36_targets()))}")[1])[:220])

print("\n-- P8.37 · the two shipped EPV constructors build one object and now agree")
_EPV_INP = VM.Inputs(r=0.097, g=0.02, shares=1000.0, net_cash=-8000.0, tax=0.25)
def _p8_37():
    # THE CROSS-CONSTRUCTOR CHECK: the same earnings base through both, at the same WACC.
    a = VM.epv(_EPV_INP, {"normalized EBIT": 4000.0}, wacc=0.075)["ps"]
    b = VM.epv_floor(8000.0, 0.25, 0.075, -8000.0, 1000.0)["ps"]
    return (abs(a - b) < 1e-9 and abs(a - 32.0) < 1e-9
            # and an enterprise stream will not be capitalised at inp.r on an EQUITY basis
            and raised(lambda: VM.epv(_EPV_INP, {"normalized EBIT": 4000.0}), ValueError)
            and abs(VM.epv(VM.Inputs(r=0.075, g=0.02, shares=1000.0, net_cash=-8000.0,
                                     tax=0.25, basis="fcff"),
                           {"normalized EBIT": 4000.0})["ps"] - 32.0) < 1e-9)
ok(holds(_p8_37),
   "P8.37  epv() capitalises its ENTERPRISE stream at the WACC and agrees with epv_floor() on "
   "the same earnings base — 32.0000 = 32.0000 — where it used to default to inp.r, the COST "
   "OF EQUITY on the module's own basis='oe', and return 22.9278: $9.07/share, 39.6%, between "
   "two shipped constructors of one object, the exact enterprise-stream + Ke + net_cash "
   "pairing dcf()'s own v32 warning names as forbidden. inp.r is taken only on basis='fcff'",
   str(attempt(lambda: VM.epv(_EPV_INP, {"normalized EBIT": 4000.0}, wacc=0.075))[1])[:150])

print("\n-- P8.38 · a VALUE-object binding reference rebuilds BOTH rails, then caps")
_REFS38 = dict(floor=85.0, analogue=90.0, mib=95.0)
def _p8_38():
    if not raised(lambda: E.run(INPUTS(references=_REFS38)), ValueError, "BOTH RAILS"):
        return False
    reb = 51.46875 * 85.0 / 78.0                # the bear horizon out of the same rebuild
    r = E.run(INPUTS(references=_REFS38, bear_horizon_override=reb))
    if not (abs(r["horizon_prices"]["bear"] - reb) < 1e-9 and r["rails"]["rebuilt"] is True
            and abs(r["core"]["pw6"] - 0.0898027) < 1e-6 and r["core"]["f1"] == 6.5):
        return False
    # the drawdown-analogue cap is ADDITIONAL to the rebuild, never instead of it
    r2 = E.run(INPUTS(references=_REFS38, bear_horizon_override=120.0))
    return (abs(r2["horizon_prices"]["bear"] - 90.0) < 1e-9
            and abs(r2["rails"]["capped_at_analogue"] - 90.0) < 1e-9
            and abs(r2["rails"]["before_cap"] - 120.0) < 1e-9)
ok(holds(_p8_38),
   "P8.38  a floor-bound adequacy result demands the bear HORIZON rebuild and then caps it at "
   "the drawdown analogue — the branch used to apply only the cap, which is a no-op wherever "
   "the analogue sits above the unrebuilt rail (min(51.4688, 90.0)), while rails stamped "
   "rebuilt=True over it: intrinsic 78.00 -> 85.00 with the horizon rail unmoved, pw6 0.07826 "
   "and F1 6.3 against the rebuild's 56.0877, pw6 0.08980 and F1 6.5 — 0.2 of F1, "
   "systematically downward, on the leg that is 60% of E",
   str(attempt(lambda: E.run(INPUTS(references=_REFS38)))[1])[:150])

print("\n-- P8.39 · an absent terminal margin RAISES; it is never taken as 0.0")
_S39 = lambda **kw: VM.Scenario(rev0=1000.0, growth=[0.05]*5, opm=[0.12]*5, capex=[0.05]*5,
                                da=[0.04]*5, capex_pct=True, da_pct=True, **kw)
def _p8_39():
    inp = VM.Inputs(r=0.09, g=0.02, shares=100.0, tax=0.21)
    stated = VM.dcf(inp, _S39(term_opm=0.12))
    return (abs(stated["ps"] - 12.7075) < 5e-4 and abs(stated["tv_share"] - 0.7013) < 5e-4
            and raised(lambda: _S39(), ValueError, "term_opm")
            # term_roic = 0.0 on the next line IS a documented sentinel and still is
            and abs(VM.dcf(inp, _S39(term_opm=0.12, term_roic=0.0))["ps"] - stated["ps"]) < 1e-9)
ok(holds(_p8_39),
   "P8.39  a Scenario built without term_opm RAISES — it used to default to 0.0, which makes "
   "nopat_T1 and therefore the WHOLE TERMINAL BLOCK exactly zero with no error: ps $3.7954 "
   "with pv_tv 0.00 and tv_share 0.0000, against $12.7075 and tv_share 0.7013 at term_opm = "
   "0.12, +234.8%. dcf() already raised on a percent r, a percent g and term_roic <= g and "
   "accepted the one input that silently deletes 70% of the value; term_roic = 0.0 stays the "
   "documented 'use the discount rate' sentinel it is (218z row 18)",
   str(attempt(lambda: _S39())[1])[:150])

print("\n-- P8.40 · a 366-day straddle is degenerate, not inadmissible")
def _p8_40():
    over = attempt(lambda: E.ntm_weights("2027-02-28", "2029-02-28"))[1]
    return (E.ntm_weights("2027-02-28", "2028-02-29") == (1.0, 0.0)
            and E.ntm_weights("2027-03-01", "2028-02-29") == (1.0, 0.0)
            and isinstance(over, ValueError)
            # P7.6, closed on the same line: the raise carries a .code Handler can route
            and getattr(over, "code", "unclassified") == "F1-207B-STRADDLE-WINDOW"
            and abs(E.ntm_weights("2026-08-29", "2027-07-02")[0] - 0.841) < 0.001)
ok(holds(_p8_40),
   "P8.40  ntm_weights('2027-02-28', '2028-02-29') returns (1.0, 0.0) instead of raising — the "
   "366-day case is a fiscal year end with a Feb 29 in the next twelve months, the whole NTM "
   "window falls inside the current FY, and the neighbouring '2027-03-01' start already "
   "returned (1.0, 0.0); a MANDATORY 207b construction used to hard-stop on that calendar. "
   "Past 366 days the raise stands and now carries code='F1-207B-STRADDLE-WINDOW', which is "
   "P7.6 on the same line — an unclassified exception cannot be routed by interventions.Handler",
   str(attempt(lambda: E.ntm_weights("2027-02-28", "2028-02-29"))[1])[:150])

print("\n-- P8.41 · the beta band rounds OUTWARD, so it still spans what it was widened for")
def _p8_41():
    for named in ([2.1549], [0.7451], [2.155], [1.0450001]):
        b = E.beta_blend(1.20, [1.10, 1.30], override_fired=False, other_named_estimates=named)
        lo, hi = b["band"]
        if not all(lo <= e <= hi for e in [1.20, 1.10, 1.30, *named]):
            return False
    # the existing at-lock control, which passed only because round(2.157, 2) rounds UP
    b3 = E.beta_blend(1.646, [1.16, 1.35], override_fired=False,
                      other_named_estimates=[2.157, 2.103])
    return b3["beta"] == 1.45 and b3["band"][1] >= 2.157 and b3["band"][0] <= 1.16
ok(holds(_p8_41),
   "P8.41  the band spans every named estimate AFTER rounding — the ends were widened and "
   "then rounded to nearest, which rounds back INSIDE them: a named 2.1549 gave a band ending "
   "2.15 and 2.15 < 2.1549, breaking the one property the docstring promises. The low end is "
   "floored and the high end ceiled to 2dp; the selftest control passed only because "
   "round(2.157, 2) happens to round up",
   str(attempt(lambda: E.beta_blend(1.20, [1.10, 1.30], override_fired=False,
                                    other_named_estimates=[2.1549])["band"])[1])[:150])

print("\n-- P8.42 · p(margin | no capex) is stated with its own evidence, never substituted")
_LV42 = {"g": 110.0, "m": 115.0, "gm": 140.0}
_LP42 = {"g": 0.5, "m": 0.6}
def _p8_42():
    # MERGE NOTE: the second leg pinned the composite at 131.9231 against 128.7500. Both are
    # PRE-P8.4 numbers — that lattice dropped the EMPTY cell and renormalised its 20% of the
    # mass pro rata across the leg cells. With the empty cell valued at base (P8.4, the first
    # leg's fix on the line above) the same two lattices read 120.75 and 123.00. The DEFECT is
    # unchanged and so is its direction and shape: substituting the unconditional leg_probs[m]
    # = 0.60 for a stated p(m | not g) = 0.30 moves the composite by +2.25 (1.86%), and lifts
    # the effective marginal p(m) from the stated 0.60 to 0.75. The two fixes are on different
    # arguments of one function and both are kept; only the arithmetic they share moved.
    both = VM.lattice(_LV42, _LP42, 100.0, cond={("m", "g"): 0.9, ("m", "!g"): 0.30})
    fiat = VM.lattice(_LV42, _LP42, 100.0, cond={("m", "g"): 0.9, ("m", "!g"): 0.60})
    return (abs(both["composite"] - 120.75) < 5e-4
            and abs(fiat["composite"] - both["composite"] - 2.25) < 5e-4
            and raised(lambda: VM.lattice(_LV42, _LP42, 100.0, cond={("m", "g"): 0.9}), ValueError)
            and raised(lambda: VM.lattice(_LV42, _LP42, 100.0, cond={("m", "!g"): 0.30}), ValueError))
ok(holds(_p8_42),
   "P8.42  lattice() takes BOTH branches of a stated dependency and a half-supplied pair "
   "RAISES — it accepted only p(m | c) and silently used the UNCONDITIONAL leg_probs[m] for "
   "the not-c branch, so p(margin | no capex) could not be entered and was fixed by fiat: "
   "composite 123.00 against 120.75 with p(m | not g) stated at 0.30 — +2.25, 1.86% — and the "
   "substitution lifts the effective marginal p(m) from a stated 0.60 to 0.75 — past "
   "SKILL.md:840's 0.6 ceiling for an unevidenced leg. SKILL.md:794: never a silent correlation",
   str(attempt(lambda: VM.lattice(_LV42, _LP42, 100.0, cond={("m", "g"): 0.9}))[1])[:150])

print("\n-- P8.43 · the 40c 75th percentile is a required object, not something to substitute")
def _p8_43():
    good = E.exit_multiples(12.5, 12.0, 8.0, 0.25, 0.40, 1/3, bull_choice=15.0, pct75=16.0)
    return (abs(good["cap"] - 16.0) < 1e-9 and abs(good["bull"] - 15.0) < 1e-9
            and raised(lambda: E.exit_multiples(12.5, 12.0, 8.0, 0.25, 0.40, 1/3,
                                                bull_choice=15.0), ValueError, "pct75")
            and raised(lambda: E.run({k: v for k, v in INPUTS().items() if k != "pct75"}),
                       KeyError, "pct75"))
ok(holds(_p8_43),
   "P8.43  a missing pct75 RAISES naming pct75 and rule 40c, at exit_multiples and at run() — "
   "it used to substitute `warranted` for the absent percentile, which does not loosen the "
   "cap but turns a legitimate bull into a FALSE RAISE: exit_multiples(12.5, 12.0, 8.0, 0.25, "
   "0.40, 1/3, bull_choice=15.0) refused with 'rule 40: bull exit above max(75th pct, "
   "warranted) needs a named structural argument', while the real pct75 of 16.0 makes the cap "
   "16.0 and the same call clean. Same reasoning as divs_window (P4.1) and P4.19",
   str(attempt(lambda: E.exit_multiples(12.5, 12.0, 8.0, 0.25, 0.40, 1/3,
                                        bull_choice=15.0))[1])[:150])

# ---------------------------------------------------------------------------
# ================================================================ v66 · audit pass 6, lens L2
# Register rows P9.1 - P9.8: silent defaults and fail-open guards in the two engine files.
# Same discipline as the two blocks above. EVERY check here was run against the STASHED
# pre-fix scripts/f1_engine.py and scripts/valuation_model.py first and FAILS there, and every
# number in a failure clause is what the original code actually returned on these exact
# inputs — not an estimate, and not the register's fixture restated.

print("\n-- P9.1 · a run states its probabilities; it does not inherit the prior by omission")
_led91 = INPUTS(probs=dict(bear=0.35, base=0.50, bull=0.15))
_noprobs91 = {k: v for k, v in _led91.items() if k != "probs"}
def _p9_1():
    r = E.run(_led91)
    return (r["core"]["f1"] == 4.8 and abs(r["core"]["pw6"] + 0.0187760) < 1e-6
            and raised(lambda: E.run(_noprobs91), ValueError, "rule 208")
            and raised(lambda: E.run(dict(_noprobs91, probs=None)), ValueError, "rule 208")
            # and the ledger path is untouched: moves = [] STATES the prior, and still runs
            and E.run(dict(_noprobs91, moves=[]))["probs"] == dict(bear=0.25, base=0.50, bull=0.25)
            and E.run(INPUTS())["core"]["f1"] == 6.0)
ok(holds(_p9_1),
   "P9.1  run() RAISES when the inputs state neither probs nor moves — both keys were .get, "
   "so an inputs dict carrying NEITHER fell through to probabilities([]) and the whole "
   "probability-weighted chain was computed on a FABRICATED 25/50/25 prior that P4.7's "
   "assert_distribution passes, because a fabricated prior is a distribution. On this "
   "fixture the run's own ledger 0.35/0.50/0.15 gives F1 4.8 and pw6 -1.8776%; omitting the "
   "key gave F1 6.0 and pw6 +7.8255% with no raise — 1.2 of F1, 0.84 of the Investment "
   "Opportunity Score, and pw6 CROSSING ZERO. moves=[] still states the prior explicitly",
   str(attempt(lambda: E.run(_noprobs91))[1])[:150])

print("\n-- P9.2 · an unmeasurable rule-209 reference is refused, never min()'d away")
_nan92 = float("nan")
def _p9_2():
    good = E.adequacy(78.0, 60.0, 90.0, 65.0, 100.0)
    return (good["outcome"] == "stands" and abs(good["bear"] - 78.0) < 1e-9
            and raised(lambda: E.adequacy(78.0, 60.0, _nan92, 65.0, 100.0), ValueError, "analogue")
            and raised(lambda: E.adequacy(78.0, _nan92, 90.0, 65.0, 100.0), ValueError, "floor")
            and raised(lambda: E.adequacy(78.0, 60.0, 90.0, _nan92, 100.0), ValueError, "mib")
            and raised(lambda: E.adequacy(78.0, 60.0, None, 65.0, 100.0), ValueError, "analogue")
            and raised(lambda: E.run(INPUTS(references=dict(floor=70.0, analogue=_nan92,
                                                            mib=88.0))), ValueError, "analogue")
            # the measurable case is unchanged, at run() as well as at the function
            and E.run(INPUTS())["adequacy"]["outcome"] == "stands")
ok(holds(_p9_2),
   "P9.2  a non-finite rule-209 reference RAISES, naming which one — min()/max() silently "
   "IGNORE a NaN that is not first and silently RETURN one that is, so an unmeasurable "
   "reference either vanished from the two-sided test or poisoned both bounds, decided by "
   "the floor/analogue/mib INSERTION ORDER rather than by the data: bear_iv 78 / floor 60 / "
   "mib 65 with the analogue at 90 gives outcome=stands, bear 78.00, and with the analogue "
   "unmeasurable gave outcome=replaced_shallowest, bear 65.00 — the bear intrinsic rail "
   "moving 16.7% on whether a reference was measurable — while floor=NaN returned bear=NaN "
   "under replaced_with='floor' and a full run() published F1 6.0 carrying rails.note 'bear "
   "stands; no rebuild required'. P4.5 made _interp raise on a NaN for the same reasoning",
   str(attempt(lambda: E.adequacy(78.0, 60.0, _nan92, 65.0, 100.0))[1])[:150])

print("\n-- P9.4 · a bisection that was never bracketed, and one that never converged")
_RRB94 = [(0.60, lambda r: VM.dcf(RR_INP, RR_SCEN, r=r)["ps"]), (0.40, float("nan"))]
def _p9_4():
    return (raised(lambda: E.solve_reverse_rate(RR_INP, RR_SCEN, RR_PRICE, blend=_RRB94),
                   ValueError, "finite")
            and raised(lambda: E._bisect_rate(lambda r: -1.0 if r < 0.30 else 1.0,
                                              0.01, 0.60, 1e-6, "a step"), ValueError, "converge")
            # and the solved case is untouched — P8.78's mandated blend answer, to 1e-5
            and abs(E.solve_reverse_rate(RR_INP, RR_SCEN, RR_PRICE,
                                         blend=RR_BLEND)["r_star"] - 0.0914626) < 1e-5)
ok(holds(_p9_4),
   "P9.4  a non-finite bracket end and a bisection that never met tol both RAISE — the "
   "bracket guard was `fa * fb > 0` and `nan > 0` is False, so an interval that was never "
   "bracketed PASSED it: one locked method cell arriving as NaN returned r_star = "
   "59.99999...%, the scan CEILING rather than a root, delta_r +51.00pp, under a basis "
   "string asserting it had been solved on the locked blend, with only the diagnostic "
   "blend_at_r_star = NaN to betray it. And the 200-iteration loop fell through to "
   "`return (a + b) / 2` unconditionally — a bracketed step function whose |f| is 1.0 "
   "throughout returned 0.2999999999999999 as a solved rate",
   str(attempt(lambda: E.solve_reverse_rate(RR_INP, RR_SCEN, RR_PRICE, blend=_RRB94))[1])[:150])

print("\n-- P9.5 · the C20 control attests the guard it names, not any ValueError at all")
def _p9_5():
    # This check reads SOURCE, so it reads CODE: comments are stripped first, exactly as
    # crossrules.py does, because the comment at the site QUOTES the old predicate.
    src = "\n".join(l.split("#")[0] for l in _inspect.getsource(E.selftest).splitlines())
    predicate = ('_raised = "band_locked_cells" in str(e)' in src
                 and "_raised = True" not in src)
    # The input the bare predicate passed on: band_locked_cells SUPPLIED, so the guard the
    # control names CANNOT fire, plus one unrelated mis-specification (probs summing to 0.95,
    # P4.7's own input) that raises out of one of the ~14 nested run() calls first.
    _unrelated = INPUTS(with_sensitivities=True, band_locked_cells=BAND,
                        probs=dict(bear=0.25, base=0.50, bull=0.20))
    returned, e = attempt(lambda: E.sensitivities(_unrelated))
    bare_would_have_passed = (not returned) and isinstance(e, ValueError)
    return (predicate and bare_would_have_passed
            and "band_locked_cells" not in str(e)
            # and the control still PASSES on the case it exists for
            and all(p for _n, p, _d in E.selftest()))
ok(holds(_p9_5),
   "P9.5  the C20 control reads the band_locked_cells message, not any ValueError — its "
   "predicate was set by a BARE `except ValueError`, i.e. by 'some ValueError escaped "
   "sensitivities()' and not by 'the band guard fired', and sensitivities() makes about "
   "fourteen full run() calls before it reaches the band check. With the band SUPPLIED (so "
   "the named guard cannot fire) and one unrelated mis-specification in the same inputs the "
   "control printed PASS, and deleting the band raise outright left it printing PASS too — "
   "the gate attesting a repair it did not verify, which is what C14 stops one level up",
   str(attempt(lambda: E.sensitivities(INPUTS(with_sensitivities=True, band_locked_cells=BAND,
                                              probs=dict(bear=0.25, base=0.50, bull=0.20))))[1])[:150])

print("\n-- P9.8 · the rule-213 step list is an input, and `defects: []` is a claim")
_W98 = INPUTS(g1_cells=dict(bear=80.0, base=125.0, bull=170.0),
              g2_cells=dict(bear=70.0, base=105.0, bull=138.0),
              weight_steps=[dict(against="G2",
                                 defect="year-1 not tied to guided cash figures")])
_NO98 = {k: v for k, v in _W98.items() if k != "weight_steps"}
def _p9_8():
    r = E.run(_W98)
    return (r["lock"]["weights"] == (0.55, 0.45)
            and abs(r["lock"]["locked"]["base"] - 116.0) < 1e-9 and r["core"]["f1"] == 5.6
            and r["lock"]["defects"] == ["year-1 not tied to guided cash figures"]
            and raised(lambda: E.run(_NO98), ValueError, "weight_steps")
            and raised(lambda: E.sensitivities(dict(_NO98, with_sensitivities=True,
                                                    band_locked_cells=BAND)),
                       ValueError, "weight_steps")
            # a run that cites no defect says so explicitly, and still scores
            and E.run(INPUTS())["lock"]["defects"] == [])
ok(holds(_p9_8),
   "P9.8  a missing weight_steps RAISES instead of publishing defects: [] — it was read as "
   "i.get('weight_steps', []) on a declared schema input, so a LOST key locked the weights "
   "at 50/50 and returned `defects: []`, an output stating that the run cited no closed-list "
   "defect, which is a claim about the analysis and not the absence of a key. Measured on "
   "one step against G2 over cells 80/125/170 vs 70/105/138: present gives (0.55, 0.45), "
   "locked base 116.0000, F1 5.6 and the cited defect; omitted gave (0.50, 0.50), 115.0000, "
   "F1 5.5 and defects [] with no raise — 0.1 of F1 at one step, roughly double at the cap",
   str(attempt(lambda: E.run(_NO98))[1])[:150])

print("\n-- P9.6 · f1_at_price iterates the SCENARIO SET, not whatever the caller passed")
_V96 = dict(bear=78.0, base=120.0, bull=160.0)
_HP96 = dict(bear=85.0, base=125.0, bull=150.0)
_short96 = dict(bear=0.25, base=0.50)
def _p9_6():
    full = VM.f1_at_price(100.0, _V96, _HP96, dict(bear=0.25, base=0.50, bull=0.25), 2.50, False)
    return (abs(full - 7.518994) < 1e-6
            and raised(lambda: VM.f1_at_price(100.0, _V96, _HP96, _short96, 2.50, False),
                       ValueError, "f1_at_price()")
            # a SHORT distribution over all three keys is refused here too, as in run()
            and raised(lambda: VM.f1_at_price(100.0, _V96, _HP96,
                                              dict(bear=0.25, base=0.50, bull=0.20), 2.50, False),
                       ValueError, "rule 208")
            # the engine's own F1 already refused this input; the two now agree on it
            and raised(lambda: E.f1_block(100.0, _V96, _HP96, 2.50, _short96), KeyError))
ok(holds(_p9_6),
   "P9.6  f1_at_price iterates SCEN and asserts the distribution — both sums read `for k in "
   "probs`, the CALLER'S dict, so a probs dict missing a scenario key silently shrank E "
   "instead of raising, where f1_engine.f1_block iterates `for k in SCEN` and raises KeyError "
   "on the same input. On values 78/120/160, hp 85/125/150, $2.50 divs at $100: full probs "
   "E = 7.518994, probs missing 'bull' E = 4.676136 with no raise — 2.84 of E, 1.99 of the "
   "Investment Opportunity Score. This is the module's SECOND F1 implementation and "
   "constants.conformance_report() calls it, so the rule-214 gate ran through it, and P8.3's "
   "identity f1_at_price == f1_block['f1'] held only for well-formed probs",
   str(attempt(lambda: VM.f1_at_price(100.0, _V96, _HP96, _short96, 2.50, False))[1])[:150])

# One fixture for both mc() rows. r = 0.09 with the term_roic sentinel resolving to it, so
# the beta band (8.5%, 11.5%) brackets the locked rate the way rule 128's band does.
_MC9 = VM.Inputs(r=0.09, g=0.02, shares=SHARES, tax=0.21)
_MCKW9 = dict(seed=7, locked_base=2.0, single_method_reason="P9.3/P9.7 probe: DCF-only draw")

print("\n-- P9.3 · a correlation this function does not read is refused, not zeroed")
def _p9_3():
    stated = VM.mc(_MC9, SCEN, corr={("g", "m"): 0.9}, n=2000, **_MCKW9)
    return (abs(stated["p5"] - 1.8200) < 5e-4 and abs(stated["p95"] - 3.5029) < 5e-4
            and raised(lambda: VM.mc(_MC9, SCEN, corr={("g", "M"): 0.9}, n=200, **_MCKW9),
                       ValueError, "('c', 'g')")
            # the rho P4.10 refuses, on a key that never reached P4.10's validator
            and raised(lambda: VM.mc(_MC9, SCEN, corr={("g", "M"): 1.9}, n=200, **_MCKW9),
                       ValueError, "rule 212")
            and raised(lambda: VM.mc(_MC9, SCEN, corr={("growth", "margin"): 0.5}, n=200,
                                     **_MCKW9), ValueError, "rule 212")
            # two keys normalising to ONE pair: one of the two was silently discarded
            and raised(lambda: VM.mc(_MC9, SCEN, corr={("g", "m"): 0.5, ("m", "g"): 0.2},
                                     n=200, **_MCKW9), ValueError, "rule 212"))
ok(holds(_p9_3),
   "P9.3  a correlation key that names no driver pair RAISES, naming the key and the three "
   "admissible pairs — mc() normalised the dict to sorted tuples and then read it with three "
   "rho.get(pair, 0.0), so ANY key not normalising to ('g','m'), ('c','g') or ('c','m') was "
   "DROPPED TO ZERO with no error, and _chol3 (P4.10's validator) only ever inspected the "
   "three it found. At n=2000 seed=7 the stated ('g','m'): 0.9 gives p5 1.8200 / p95 3.5029; "
   "the same value under ('g','M') gave 2.0282 / 3.2345, byte-identical to corr=None — p5 "
   "+11.4%, p95 -7.7%, on the TAILS, which is the only thing the rule-212 quantile table "
   "exists to say — and rho = 1.9, the exact input P4.10 refuses, ran clean on a mis-key",
   str(attempt(lambda: VM.mc(_MC9, SCEN, corr={("g", "M"): 0.9}, n=200, **_MCKW9))[1])[:150])

print("\n-- P9.7 · a beta band states both ends or neither; half of one is not a band")
def _p9_7():
    stated = VM.mc(_MC9, SCEN, r_band=(0.085, 0.115), n=1500, **_MCKW9)
    fixed = VM.mc(_MC9, SCEN, n=1500, **_MCKW9)
    return (abs(stated["p50"] - 2.330870) < 5e-5 and abs(stated["p5"] - 1.743834) < 5e-5
            and abs(fixed["p50"] - 2.622060) < 5e-5
            and raised(lambda: VM.mc(_MC9, SCEN, r_band=(None, 0.115), n=200, **_MCKW9),
                       ValueError, "half-stated")
            and raised(lambda: VM.mc(_MC9, SCEN, r_band=(0.085, None), n=200, **_MCKW9),
                       ValueError, "half-stated")
            and raised(lambda: VM.mc(_MC9, SCEN, r_band=(0.085,), n=200, **_MCKW9),
                       ValueError, "two ends"))
ok(holds(_p9_7),
   "P9.7  a half-stated r_band RAISES at both ends, not just one — the guard read `r = inp.r "
   "if r_band[0] is None else rng.uniform(*r_band)`, testing element 0 ONLY, so (None, 0.115) "
   "silently discarded the stated upper end and drew every path at the fixed inp.r while the "
   "mirror (0.085, None) raised TypeError: the failure was ONE-SIDED. At n=1500 seed=7 the "
   "stated band gives p50 2.330870 / p5 1.743834 and the half-stated band gave 2.622060 / "
   "2.012358 — byte-identical to passing no band at all, +12.5% on the median — and the "
   "mandatory mismatch_line then measures the DCF median against locked_base out of a "
   "distribution built on a rate that was never varied",
   str(attempt(lambda: VM.mc(_MC9, SCEN, r_band=(None, 0.115), n=200, **_MCKW9))[1])[:150])

# ---------------------------------------------------------------------------
# ================================================================ v68 · audit pass 7, lens L3
# Register rows P10.1 - P10.4: determinism — quantities decided by DICT ORDER rather than by
# the rulebook, and a published object keyed by a rounded float. Same discipline as the three
# blocks above: EVERY check here was run against the STASHED pre-fix scripts/f1_engine.py and
# scripts/valuation_model.py first and FAILS there, and every number in a failure clause is
# what the original code actually returned on these exact inputs.
#
# The rule these four are written FROM, not the behaviour they are written against:
# SKILL.md:1023-1027 requires the replacement to NAME WHICH ONE BOUND; SKILL.md:794 requires
# each stated dependency to carry its own evidence and gives no rule for composing two of
# them, and none for two values of one cell; rule 128 states a band as three points. Where the
# corpus states no resolution, the admissible answer is a REFUSAL, never an invented order.

print("\n-- P10.1 · the rule-209 reference tie has no name, so adequacy refuses to invent one")
# analogue == mib == 74.00, bear_iv 78.00 above both: the SHALLOWEST is two references and
# SKILL.md:1023-1027 asks which one bound. run() turns that name into `value_object =
# replaced_with in ('floor','mib')`, which decides the ADDITIONAL drawdown-analogue cap on the
# bear HORIZON rail — 60% of E. The 1e-7 nudge is the whole measurement: it changes nothing a
# reader could see and it moves half a point of F1.
_TIE101 = lambda mib, **kw: INPUTS(references=dict(floor=60.0, analogue=74.0, mib=mib),
                                   bear_horizon_override=95.0, **kw)
def _p10_1():
    nudged = E.run(_TIE101(74.0000001))
    return (# the nudged run is untouched by the fix and pins the OTHER side of the tie:
            # mib strictly shallowest -> a VALUE object -> the horizon rail capped at 74.00
            nudged["adequacy"]["replaced_with"] == "mib"
            and abs(nudged["horizon_prices"]["bear"] - 74.0) < 1e-9
            and abs(nudged["core"]["pw6"] - 0.134583) < 1e-6 and nudged["core"]["f1"] == 6.5
            # the TIE itself: the original returned 'analogue', hp_bear 95.0000, F1 7.0
            and raised(lambda: E.run(_TIE101(74.0)), ValueError, "SHALLOWEST reference is a TIE")
            # the raise is CLASSIFIED — interventions.Handler cannot route an unclassified one,
            # and a per-name measurement must never be promoted into a standing tie-break
            and getattr(attempt(lambda: E.run(_TIE101(74.0)))[1], "code", None)
                == "F1-209-REFERENCE-TIE"
            and getattr(attempt(lambda: E.run(_TIE101(74.0)))[1], "klass", None) == "JUDGMENT"
            # the SAME tie at the DEEPEST end carries the same swing and was never guarded:
            # floor/analogue tied gave 'floor' (capped, F1 6.5), analogue/mib tied gave
            # 'analogue' (uncapped, F1 7.0) — same tie value, opposite cap
            and raised(lambda: E.run(INPUTS(references=dict(floor=74.0, analogue=74.0, mib=88.0),
                                            bear_iv_override=60.0, bear_horizon_override=95.0)),
                       ValueError, "DEEPEST reference is a TIE")
            # and at the 209a(ii) backstop, which names its reference the same way
            and raised(lambda: E.adequacy(150.0, 74.0, 74.0, 120.0, 100.0), ValueError,
                       "209a(ii) backstop")
            # three DISTINCT references still decide, at the function and through run()
            and E.adequacy(78.0, 60.0, 90.0, 65.0, 100.0)["outcome"] == "stands"
            and E.adequacy(96.0, 40.0, 50.0, 95.0, 60.0)["replaced_with"] == "analogue"
            and E.run(INPUTS())["core"]["f1"] == 6.0)
ok(holds(_p10_1),
   "P10.1  a TIE between two rule-209 references RAISES with code F1-209-REFERENCE-TIE and "
   "klass JUDGMENT, at all three replacement branches — which reference bound was resolved by "
   "max(refs, key=refs.get) over the floor/analogue/mib dict literal, and Python returns the "
   "FIRST extremum in insertion order, so on a tie the winner was floor then analogue then "
   "mib, a precedence stated NOWHERE. The name is load-bearing: run() reads replaced_with to "
   "set value_object = replaced_with in ('floor','mib'), which decides whether the bear "
   "HORIZON rail is additionally capped at the drawdown analogue — 60% of E. With "
   "bear_horizon_override 95.0 and analogue == mib == 74.00 the tie gave replaced_with "
   "'analogue', hp_bear 95.0000, pw6 0.187083, F1 7.0, uncapped; nudging mib by 1e-7 gives "
   "'mib', hp_bear 74.0000, pw6 0.134583, F1 6.5, capped — 0.5 of F1, 0.35 of the Investment "
   "Opportunity Score and 22% of the bear rail, decided by dict order. References print to "
   "2dp in inputs.json, so the tie is reachable; no fixture had ever executed it",
   str(attempt(lambda: E.run(_TIE101(74.0)))[1])[:150])

print("\n-- P10.2 · two stated conditionals on one leg are two statements, not the last one")
# Legs c/g/m, ALL FOUR branches of BOTH dependencies stated — every one of them admissible
# under P8.42, every one evidenced. The two fixtures differ ONLY in the order the analyst
# typed the cond dict.
_LP102 = dict(c=0.5, g=0.4, m=0.5)
_LV102 = {"c": 110.0, "g": 105.0, "m": 115.0, "cg": 95.0, "cm": 100.0, "gm": 98.0, "cgm": 80.0}
_MC102 = {("m", "c"): 0.9, ("m", "!c"): 0.2, ("m", "g"): 0.8, ("m", "!g"): 0.3}
_MG102 = {("m", "g"): 0.8, ("m", "!g"): 0.3, ("m", "c"): 0.9, ("m", "!c"): 0.2}
def _p10_2():
    return (raised(lambda: VM.lattice(dict(_LV102), dict(_LP102), 100.0, cond=_MC102),
                   ValueError, "two dependencies on the same leg 'm'")
            and raised(lambda: VM.lattice(dict(_LV102), dict(_LP102), 100.0, cond=_MG102),
                       ValueError, "two dependencies on the same leg 'm'")
            # a conditioner that names no leg: `b in cell` was always False, so the not-b
            # branch was applied to EVERY cell and p(m) was pinned at 0.30 with no error
            and raised(lambda: VM.lattice(dict(_LV102), dict(_LP102), 100.0,
                                          cond={("m", "x"): 0.9, ("m", "!x"): 0.3}),
                       ValueError, "conditioning leg")
            and raised(lambda: VM.lattice(dict(_LV102), dict(_LP102), 100.0,
                                          cond={("x", "m"): 0.9, ("x", "!m"): 0.3}),
                       ValueError, "conditioned leg")
            # ONE conditioner on a leg is the shape P8.42 fixed and it is untouched: the
            # composite is still 120.75 and the half-supplied pair still raises
            and abs(VM.lattice(dict(_LV42), dict(_LP42), 100.0,
                               cond={("m", "g"): 0.9, ("m", "!g"): 0.30})["composite"]
                    - 120.75) < 5e-4
            and raised(lambda: VM.lattice(dict(_LV42), dict(_LP42), 100.0,
                                          cond={("m", "g"): 0.9}), ValueError)
            # and a lattice with two conditionals on DIFFERENT legs still runs
            and abs(VM.lattice(dict(_LV102), dict(_LP102), 100.0,
                               cond={("m", "c"): 0.9, ("m", "!c"): 0.2,
                                     ("g", "c"): 0.7, ("g", "!c"): 0.2})["composite"]
                    - 95.235) < 5e-4)
ok(holds(_p10_2),
   "P10.2  a cond dict stating TWO dependencies on the same leg RAISES, naming both "
   "conditioners — the loop applied them with `if leg == a` and no break, so LAST MATCH WON "
   "over dict insertion order and the earlier statement was silently overwritten, leaving the "
   "rule-211 composite decided by the order the analyst typed the dict. On legs c/g/m with "
   "all four branches of p(m|c) and p(m|g) stated and ONLY the order differing: (m|c) first "
   "gave composite 99.930000 with w[cg] = 0.04 and w[cgm] = 0.16, (m|g) first gave 98.220000 "
   "with w[cg] = 0.02 and w[cgm] = 0.18 — 1.71% on the composite and a 2x swing in individual "
   "cell weights, no raise, nothing in the table showing which conditional was applied. Both "
   "are admissible under P8.42 and NO combination rule exists in the corpus: p(m | c and g) "
   "is a third object needing its own evidence (SKILL.md:794). P8.42 tests only a HALF-"
   "supplied pair on a SINGLE conditioned leg, so this shape had never been executed",
   str(attempt(lambda: VM.lattice(dict(_LV102), dict(_LP102), 100.0, cond=_MC102))[1])[:150])

print("\n-- P10.3 · a lattice cell value names one cell, and one cell is named once")
_DUP103 = {"g": 100.0, "m": 200.0, "gm": 300.0, "mg": 900.0}
_REV103 = {"g": 100.0, "m": 200.0, "mg": 900.0, "gm": 300.0}
_LP103 = {"g": 0.5, "m": 0.5}
def _p10_3():
    return (raised(lambda: VM.lattice(dict(_DUP103), dict(_LP103), 100.0), ValueError,
                   "both name the cell 'gm'")
            and raised(lambda: VM.lattice(dict(_REV103), dict(_LP103), 100.0), ValueError,
                       "both name the cell 'gm'")
            # a key naming NO cell — `overrides` has raised on exactly this since P4.16
            and raised(lambda: VM.lattice({"g": 100.0, "m": 200.0, "gm": 300.0, "x": 500.0},
                                          dict(_LP103), 100.0), ValueError,
                       "is not one of the 4 cells")
            and raised(lambda: VM.lattice({"g": 20.0, "m": 20.0, "gm": 20.0}, dict(_LP103),
                                          20.0, overrides={"x": 0.25}), ValueError)
            # the EMPTY cell stated twice — values[''] used to be overwritten by base_value
            and raised(lambda: VM.lattice({"g": 100.0, "m": 200.0, "gm": 300.0, "": 5.0},
                                          dict(_LP103), 100.0), ValueError, "EMPTY cell")
            # one key per cell still computes, written either way, and 'mg' still normalises
            and abs(VM.lattice({"g": 100.0, "m": 200.0, "gm": 300.0}, dict(_LP103),
                               100.0)["composite"] - 175.0) < 1e-9
            and abs(VM.lattice({"g": 100.0, "m": 200.0, "mg": 300.0}, dict(_LP103),
                               100.0)["composite"] - 175.0) < 1e-9
            # P8.4's fixture and composite are untouched
            and abs(VM.lattice(dict(_LV), dict(_LP), 200.0)["composite"] - 183.4316) < 5e-4)
ok(holds(_p10_3),
   "P10.3  two values keys naming ONE cell RAISE, and a key naming NO cell RAISES — `values` "
   "was rebuilt as {norm(k): v for k, v in values.items()}, which collapsed 'gm' and 'mg' onto "
   "one entry and kept whichever the caller wrote LAST, silently discarding a stated cell "
   "value: lattice({'g':100,'m':200,'gm':300,'mg':900}, {'g':.5,'m':.5}, 100.0) returned "
   "composite 325.000000 written one way and 175.000000 written the other, 85.7% on nothing "
   "but the order of two lines. The same comprehension dropped a key naming no cell at all — "
   "'x' returned 175.000000 with no raise, where the SAME key in `overrides` has raised since "
   "v61/P4.16 — and a stated values[''] was overwritten by base_value. This is the THIRD "
   "sibling calling this norm(): v67 closed it for mc()'s corr dict (P9.63) and v61 for "
   "overrides (P4.16), and values got neither guard",
   str(attempt(lambda: VM.lattice(dict(_DUP103), dict(_LP103), 100.0))[1])[:150])

print("\n-- P10.4 · the rule-128 band is keyed by POSITION, not by a rounded float")
def _p10_4():
    b = VM.beta_band(INP, SBASE, RF, ERP, BETA, size=SIZE, illiq=ILLIQ)
    narrow = VM.beta_band(INP, SBASE, RF, ERP, BETA, band=0.004, size=SIZE, illiq=ILLIQ)
    return (# three points, each carrying the EXACT beta and rate it was priced at — no
            # rounding to re-derive, so nothing has to be guessed to read the band
            sorted(k for k in b if isinstance(b[k], dict)) == ["centre", "hi", "lo"]
            and b["lo"]["beta"] == BETA - 0.15 and b["hi"]["beta"] == BETA + 0.15
            and abs(b["lo"]["r"] - 0.1295) < 1e-12 and abs(b["hi"]["r"] - 0.1445) < 1e-12
            and abs(b["lo"]["ps"] - 1.781928) < 1e-6
            and abs(b["centre"]["ps"] - 1.676745) < 1e-6
            and abs(b["hi"]["ps"] - 1.582711) < 1e-6
            and b["band"] == 0.15 and b["beta"] == BETA
            # the ORIGINAL keying: out[round(b, 2)] made this index a KeyError, because
            # 1.10 - 0.15 is 0.9500000000000001 and the key was 0.95
            and 0.95 not in b and (BETA - 0.15) not in b
            # the NARROW band no longer collapses: at band = 0.004 all three betas rounded
            # onto 1.1, the dict held ONE entry (the high end) and the P4.9 centre assertion
            # fired at 1.6741 against the locked 1.6767, blaming the build-up for a rounding
            # collision. The three points are now distinct and the centre is the centre.
            and abs(narrow["centre"]["ps"] - 1.676745) < 1e-6
            and abs(narrow["lo"]["ps"] - 1.679397) < 1e-6
            and abs(narrow["hi"]["ps"] - 1.674101) < 1e-6
            and narrow["lo"]["ps"] > narrow["centre"]["ps"] > narrow["hi"]["ps"]
            # a band that is not a positive half-width is three copies of the centre, not a
            # band; it is refused rather than returned
            and raised(lambda: VM.beta_band(INP, SBASE, RF, ERP, BETA, band=0.0,
                                            size=SIZE, illiq=ILLIQ),
                       ValueError, "positive half-width")
            # P4.9's guard is untouched: the centre still has to reproduce the locked base
            and raised(lambda: VM.beta_band(INP, SBASE, RF, ERP, BETA), ValueError, "CENTRE"))
ok(holds(_p10_4),
   "P10.4  beta_band returns lo/centre/hi, each with its exact beta, rate and per-share value "
   "— the mandatory rule-128 sensitivity came back keyed by round(b, 2), so the natural caller "
   "index out[beta - band] missed OUTRIGHT (keys [0.95, 1.1, 1.25], KeyError "
   "0.9500000000000001, because 1.10 - 0.15 is not 0.95 in binary), and at a narrow band the "
   "rounding COLLAPSED the three points onto one key: at band = 0.004 the dict held a single "
   "entry — the last written, the HIGH end — and centre_ps = out[round(beta, 2)] read it as "
   "the centre, after which the P4.9 assertion fired with 'the band CENTRE prices at 1.6741 "
   "but the locked base at inp.r = 0.137000 prices at 1.6767', blaming the build-up for a "
   "rounding collision. The centre now prices at 1.676745 at both band widths. Narrow while "
   "rule 128 pins +/-0.15; live the moment anyone acts on OPEN row P8.44's note that a caller "
   "CAN get both ends with two calls at different band values",
   str(attempt(lambda: VM.beta_band(INP, SBASE, RF, ERP, BETA, band=0.004,
                                    size=SIZE, illiq=ILLIQ))[1])[:150])

# ---------------------------------------------------------------------------
# v70, audit pass 8, lens L4 (cross-rule contradiction). Register rows P11.1, P11.5,
# P11.7 and P11.32 — the engine against valuation.md:345, constants.py's own rule-214
# header contract, SKILL.md:771 and SKILL.md:1001/memo.md:178.
# ---------------------------------------------------------------------------

print("\n-- P11.1 · two industry sources more than 0.3 apart are a RANGE, not an average")
# valuation.md:343's OWN pair: US pharma 2026-08-27, value-weighted 0.528 against
# equal-weighted 1.129. own_5y_daily 1.092 is the figure that reproduces the register's
# measured trio — mean composite -> beta 0.96, the VW leg -> 0.81, the EW leg -> 1.11.
_PHARMA_OWN, _PHARMA_VW, _PHARMA_EW = 1.092, 0.528, 1.129
def _p11_1():
    silent = attempt(lambda: E.beta_blend(_PHARMA_OWN, [_PHARMA_VW, _PHARMA_EW],
                                          override_fired=False))
    if silent[0]:                      # the ORIGINAL path: a scalar, no flag, no legs
        return False
    err = silent[1]
    ack = E.beta_blend(_PHARMA_OWN, [_PHARMA_VW, _PHARMA_EW], override_fired=False,
                       source_range_is_the_judgment=True)
    near = E.beta_blend(1.20, [1.10, 1.30], override_fired=False)
    return (# the clause fires, with a code interventions.Handler can route
            isinstance(err, ValueError) and getattr(err, "code", "unclassified")
            == "F1-202C-INDUSTRY-SOURCE-SPREAD"
            and "valuation.md:345" in str(err)
            # and the message hands the reader BOTH legs with their betas, which is what
            # the rule asks the memo to print
            and "0.5280" in str(err) and "1.1290" in str(err)
            and "0.8100" in str(err) and "1.1105" in str(err)
            # acknowledged, the composite comes back WITH the range beside it
            and abs(ack["industry_composite"] - 0.8285) < 1e-9
            and ack["beta"] == 0.96 and ack["industry_spread"] == 0.601
            and ack["spread_exceeds_rule"] is True
            and ack["beta_range"] == (0.81, 1.1105)
            and [l["beta"] for l in ack["industry_legs"]] == [0.81, 1.1105]
            and "never as the answer" in ack["disclosure"]
            # BELOW the threshold nothing changes: the mean is still the composite, and
            # the legs and the spread are returned anyway so the caller can SEE that the
            # clause does not apply rather than having to assume it
            and near["beta"] == 1.20 and near["industry_composite"] == 1.20
            and near["industry_spread"] == 0.20
            and near["spread_exceeds_rule"] is False
            and near["spread_threshold"] == 0.30
            and "beta_range" not in near
            # and the docstring no longer pins the opposite of the rule it cites. Whitespace
            # is normalised because the corrected sentence wraps; the OLD docstring pinned
            # "the composite is their MEAN, never a lean" flat, with no condition on it.
            and "the composite is their MEAN **only where the two sources agree within "
                "BETA_SOURCE_SPREAD_MAX**" in " ".join(E.beta_blend.__doc__.split())
            and "valuation.md:345 governs" in " ".join(E.beta_blend.__doc__.split()))
ok(holds(_p11_1),
   "P11.1  two industry sources 0.601 apart REFUSE to become a silent average — beta_blend ran "
   "`industry = sum(industry_sources)/len(industry_sources)` unconditionally under a docstring "
   "reading 'the composite is their MEAN, never a lean', where valuation.md:345 says 'where the "
   "two sources disagree by more than ~0.3, the memo prints BOTH with their construction and "
   "treats the range as the discount-rate judgment — never a silent average'. There was no 0.3 "
   "anywhere in f1_engine.py and the return carried one industry_composite scalar with neither "
   "leg nor spread, so a leg obeying 217b could not see the clause applied. On the rule's own "
   "US pharma pair (VW 0.528 / EW 1.129) it returned beta 0.96 with no flag against the rule's "
   "0.81 to 1.11 — ke 7.895% vs 9.245%, 135bp, larger than the 107bp WDC split that already "
   "broke a pair. The legs and the spread now come back on EVERY call; past the threshold the "
   "composite is unavailable until the caller states it has printed both",
   str(attempt(lambda: E.beta_blend(_PHARMA_OWN, [_PHARMA_VW, _PHARMA_EW],
                                    override_fired=False))[1])[:170])

print("\n-- P11.5 · constants.py's own rule-214 contract, at the four sites that broke it")
def _p11_5():
    # Source with comments AND docstrings stripped, so a comment quoting the old literal
    # cannot satisfy a check about the literal (crossrules.py's convention, P9.5's site).
    def code_only(obj):
        src = "\n".join(l.split("#")[0] for l in _inspect.getsource(obj).splitlines())
        out, i = [], 0
        while i < len(src):                      # drop triple-quoted blocks
            j = min([p for p in (src.find('"""', i), src.find("'''", i)) if p != -1],
                    default=-1)
            if j == -1:
                out.append(src[i:]); break
            out.append(src[i:j])
            k = src.find(src[j:j + 3], j + 3)
            i = len(src) if k == -1 else k + 3
        return "".join(out)
    eng, cons = code_only(E), code_only(CONST)
    sens = code_only(E.sensitivities)
    rows = E.sensitivities(INPUTS(with_sensitivities=True, band_locked_cells=BAND,
                                  growth_path_locked_cells=GROWTH, recognition_share=0.95))
    return (# (c) the +/-0.15 beta band is DECLARED, under the exact name valuation_model
            # imports, and the engine takes its default from the name
            CONST.BETA_BAND_HALF == 0.15
            and (_inspect.signature(E.beta_blend).parameters["band_half"].default
                 is CONST.BETA_BAND_HALF)
            and "band_half=0.15" not in eng
            # (b) + the SHAPE limb: C_LADDER is the three UNCONDITIONAL rungs SKILL.md:922
            # prints every time, and the conditional c = 0 rung and its two-thirds trigger
            # are named beside it; sensitivities() imports all three instead of restating
            and CONST.C_LADDER == (1/6, 1/3, 0.5)
            and CONST.C_ZERO_RUNG == 0.0 and CONST.C_ZERO_RECOGNITION_MIN == 2/3
            and "C_LADDER" in sens and "[1/6, 1/3, 1/2]" not in sens
            and "C_ZERO_RUNG" in sens and "C_ZERO_RECOGNITION_MIN" in sens
            # and NO NUMBER MOVED: the ladder still prints the same four rows in the same
            # order on a run whose recognition share clears two-thirds
            and [k for k in rows if k.startswith("c=")] == ["c=0.167", "c=0.333",
                                                            "c=0.500", "c=0.000"]
            # (d) the three imported-and-never-referenced names are gone from the engine
            and not hasattr(E, "W_E") and not hasattr(E, "W_Q")
            and not hasattr(E, "BEAR_FLOOR_MULT")
            # ...and are still exported by constants, where valuation_model reads them
            and CONST.W_E == 0.70 and CONST.W_Q == 0.30 and CONST.BEAR_FLOOR_MULT == 0.75
            # (e) FIRECRAWL_MONTHLY is assigned ONCE
            and sum(1 for l in cons.splitlines()
                    if l.startswith("FIRECRAWL_MONTHLY")) == 1
            and CONST.FIRECRAWL_MONTHLY == 1000
            # and the conformance gate is unmoved by all of it
            and CONST.conformance_report()[1] is True)
ok(holds(_p11_5),
   "P11.5  the rule-214 contract holds at its four broken sites — BETA_BAND_HALF is declared "
   "once and imported (the +/-0.15 band was a digit in f1_engine's band_half=0.15 and "
   "valuation_model's band=0.15 and three prose sites, and in constants.py NOT AT ALL); "
   "C_LADDER is imported by sensitivities() instead of being restated as [1/6, 1/3, 1/2], "
   "which is why nothing had ever noticed its SHAPE was wrong — it carried 0.0 as an "
   "unconditional fourth rung where SKILL.md:922 makes c = 0 conditional on recognition > 2/3; "
   "W_E, W_Q and BEAR_FLOOR_MULT are no longer imported-and-unused (the state P8.9 was found "
   "in); and FIRECRAWL_MONTHLY is assigned once, not twice on consecutive lines. No number "
   "moves — the c ladder prints the same four rows in the same order",
   str(attempt(lambda: (CONST.BETA_BAND_HALF, CONST.C_LADDER))[1])[:170])

print("\n-- P11.7 · the count of unguided quarters is a per-name fact, not a default of 3")
def _p11_7():
    return (# the omission is now visible: it is an arity error, not three numbers
            raised(lambda: E.glide_quarters(0.45, 0.28), TypeError)
            # a Q2 guider has TWO quarters left and gets two of them
            and [round(x, 4) for x in E.glide_quarters(0.45, 0.28, 2)] == [0.3933, 0.3367]
            and [round(x, 4) for x in E.glide_quarters(0.45, 0.28, 1)] == [0.365]
            # the Q1 case is unchanged, which is what the selftest control certifies
            and [round(x, 4) for x in E.glide_quarters(0.45, 0.28, 3)] == [0.4075, 0.3650,
                                                                          0.3225]
            # and a count that is not a positive integer is refused rather than returning
            # an EMPTY glide (n_remaining = 0 used to return [] with no error at all)
            and raised(lambda: E.glide_quarters(0.45, 0.28, 0), ValueError, "n_remaining")
            and raised(lambda: E.glide_quarters(0.45, 0.28, 2.5), ValueError, "n_remaining")
            and raised(lambda: E.glide_quarters(0.45, 0.28, True), ValueError, "n_remaining")
            # the divisor is UNTOUCHED: n_remaining + 1, so the last unguided quarter still
            # lands short of next_fy_yoy. P11.7's first limb is a prose question and is not
            # decided here; this check pins the construction so a silent change to it fails
            and abs(E.glide_quarters(0.45, 0.28, 3)[-1]
                    - (0.45 + (0.28 - 0.45) / 4 * 3)) < 1e-12)
ok(holds(_p11_7),
   "P11.7  glide_quarters requires n_remaining — it DEFAULTED to 3, i.e. it assumed every "
   "issuer guides Q1, so an issuer guiding Q2 (two quarters remaining) silently received a "
   "three-quarter glide and the caller's omission was invisible in the output: three numbers "
   "came back either way. A per-name fact has no default (P4.19 recognition_share, P8.43 "
   "pct75). n_remaining = 0 also used to return an EMPTY glide with no error. The n_remaining "
   "+ 1 divisor is deliberately UNCHANGED and pinned here — which reading of SKILL.md:771 "
   "governs is P11.7's first limb and a prose question",
   str(attempt(lambda: E.glide_quarters(0.45, 0.28))[1])[:170])

print("\n-- P11.32 · the third mandatory sensitivity print exists, and cannot be skipped")
def _p11_32():
    rows = E.sensitivities(INPUTS(with_sensitivities=True, band_locked_cells=BAND,
                                  growth_path_locked_cells=GROWTH))
    base = E.run(INPUTS())["core"]["f1"]
    bear_row, bull_row = rows["growth_bear_path"], rows["growth_bull_path"]
    return (# all THREE prints SKILL.md:1001 makes mandatory are emitted by the engine
            any(k.startswith("beta_") for k in rows)
            and any(k.startswith("c=") for k in rows)
            and any(k.startswith("growth_") for k in rows)
            and rows["market_implied_bear"]["bear_used"] == 88.0
            # each growth row is a full re-run, in the same shape every other row prints in
            and set(bear_row) == {"f1", "pw6", "pwiv_ret"}
            and set(bull_row) == {"f1", "pw6", "pwiv_ret"}
            # and it is a real re-lock, not the base row printed a third time
            and bear_row["f1"] < base < bull_row["f1"]
            and bear_row["pw6"] < bull_row["pw6"]
            # absent, it RAISES — the C20 standard, applied to the print that had no row
            and raised(lambda: E.sensitivities(INPUTS(with_sensitivities=True,
                                                      band_locked_cells=BAND)),
                       ValueError, "growth_path_locked_cells")
            # ...and so does a re-lock that names no cells, which is a lost key and not an
            # unchanged path
            and raised(lambda: E.sensitivities(
                           INPUTS(with_sensitivities=True, band_locked_cells=BAND,
                                  growth_path_locked_cells={"bear_path": {"g1": GROWTH[
                                      "bear_path"]["g1"]}})),
                       ValueError, "growth_path_locked_cells['bear_path']")
            # run() carries them through, so nothing downstream has to re-derive them
            and set(E.run(INPUTS(with_sensitivities=True, band_locked_cells=BAND,
                                 growth_path_locked_cells=GROWTH))["sensitivities"])
                >= {"growth_bear_path", "growth_bull_path"}
            # the token that did not occur in the engine at all
            and "growth" in _inspect.getsource(E.sensitivities))
ok(holds(_p11_32),
   "P11.32  sensitivities() emits the growth-path rows and RAISES when the acceleration-path "
   "re-locks are absent — SKILL.md:1001 and memo.md:178 make three prints mandatory on every "
   "run ('the beta band, the c sensitivity at 1/6, 1/3, 1/2, and a growth-path sensitivity: "
   "the score at the bear and bull acceleration paths'), SKILL.md:99 (217(ii)/(iii)) makes the "
   "entire suite engine-owned and hand-deriving it a defect of the same class as restating a "
   "constant, and the engine emitted the c ladder, the MIB row, three weight rows and two band "
   "rows and stopped — the token `growth` did not occur in f1_engine.py at all. A leg had two "
   "options and both were defects. It bites where F7 says it matters: at cap_bound=True four "
   "of the ten emitted rows collapse onto the cap, and the one row memo.md:178 names as the "
   "escape — the bear growth path — was the row that did not exist",
   str(attempt(lambda: E.sensitivities(INPUTS(with_sensitivities=True,
                                              band_locked_cells=BAND)))[1])[:170])

print("\n-- P11.114 · the bear the two-sided test is ABOUT is guarded like the three references")
_nan114 = float("nan")
def _p11_114():
    # The three arms a non-finite bear used to reach, one call each: NaN and both infinities
    # fall through `deepest <= bear_iv <= shallowest` and through `bear_iv < deepest` onto
    # replaced_shallowest, which is the FAVOURABLE end of the three references.
    for _b in (_nan114, float("inf"), float("-inf"), None, "78.0", True):
        if not raised(lambda b=_b: E.adequacy(b, 70.0, 82.0, 88.0, 100.0),
                      ValueError, "bear_iv"):
            return False
    _exc = attempt(lambda: E.adequacy(_nan114, 70.0, 82.0, 88.0, 100.0))[1]
    return (getattr(_exc, "code", None) == "F1-209-BEAR-UNMEASURABLE"   # routable, not bare
            and getattr(_exc, "klass", None) == "JUDGMENT"
            # the whole run refuses too, where it used to publish 7.1 against 6.0
            and raised(lambda: E.run(INPUTS(bear_horizon_override=95.0,
                                            g1_cells=dict(bear=_nan114, base=125.0,
                                                          bull=170.0))),
                       ValueError, "bear_iv")
            # ...and every measurable case is untouched: the fixture still stands at 78.00,
            # a bear below the deepest reference is still replaced by it, and P9.2's three
            # reference raises still name the REFERENCE and not the bear
            and E.adequacy(78.0, 70.0, 82.0, 88.0, 100.0)["outcome"] == "stands"
            and E.adequacy(60.0, 70.0, 82.0, 88.0, 100.0)["bear"] == 70.0
            and E.adequacy(95.0, 70.0, 82.0, 88.0, 100.0)["outcome"] == "replaced_shallowest"
            and raised(lambda: E.adequacy(78.0, 70.0, _nan114, 88.0, 100.0),
                       ValueError, "analogue")
            and E.run(INPUTS())["core"]["f1"] == 6.0
            and E.run(INPUTS(bear_horizon_override=95.0))["core"]["f1"] == 6.0)
ok(holds(_p11_114),
   "P11.114  a non-finite locked bear intrinsic RAISES at adequacy(), carrying a routable "
   "code — the finiteness loop P9.2 installed at this site covered arguments two through "
   "four (floor, analogue, mib) and never argument one, the bear the test is ABOUT. NaN "
   "compares False against all three comparisons that follow, so it fell through the "
   "in-band arm, fell through the below-deepest arm, and landed on replaced_shallowest, "
   "where the rail was rebuilt at the MOST FAVOURABLE of the three references: measured on "
   "this fixture (floor 70.00 / analogue 82.00 / mib 88.00, locked bear 78.00) a NaN bear "
   "cell gave outcome='replaced_shallowest' with bear 88.00 and run() published F1 7.1 "
   "against 6.0 — 1.1 of F1, about 0.77 of Investment Opportunity Score — under rails.note "
   "asserting a rebuild that was never grounded. Both infinities took the same two arms. It "
   "is P4.5 in reverse: _interp refuses a NaN because 0.0 would be maximally UNFAVOURABLE, "
   "and this one landed on the favourable side",
   str(attempt(lambda: E.adequacy(_nan114, 70.0, 82.0, 88.0, 100.0))[1])[:170])

print("\n-- P11.115 · a leg probability is checked to BE a probability, not only to be keyed right")
_V115 = {"g": 200, "m": 150, "gm": 300}
_L115 = {"g": 0.5, "m": 0.5}
def _p11_115():
    return (# the four readings the register measured, each a legal call before the fix
            raised(lambda: VM.lattice(_V115, {"g": 50, "m": 50}, 100.0),
                   ValueError, "leg_probs['g']")
            and raised(lambda: VM.lattice(_V115, {"g": 1.4, "m": 0.5}, 100.0),
                       ValueError, "not a probability")
            and raised(lambda: VM.lattice(_V115, {"g": -0.1, "m": 0.5}, 100.0),
                       ValueError, "not a probability")
            and raised(lambda: VM.lattice(_V115, {"g": float("nan"), "m": 0.5}, 100.0),
                       ValueError, "not a probability")
            # BOTH branches of a stated conditional, which reach the same weight loop
            and raised(lambda: VM.lattice(_V115, _L115, 100.0,
                                          cond={("m", "g"): 1.7, ("m", "!g"): 0.3}),
                       ValueError, "p(m | g)")
            and raised(lambda: VM.lattice(_V115, _L115, 100.0,
                                          cond={("m", "g"): 0.9, ("m", "!g"): 30}),
                       ValueError, "p(m | not g)")
            # every admissible lattice is untouched, endpoints included
            and abs(VM.lattice(_V115, _L115, 100.0)["composite"] - 187.5) < 1e-9
            and abs(VM.lattice(_V115, _L115, 100.0,
                               cond={("m", "g"): 0.9, ("m", "!g"): 0.3})["composite"]
                    - 202.5) < 1e-9
            and abs(VM.lattice(_V115, {"g": 0.0, "m": 1.0}, 100.0)["composite"] - 150.0) < 1e-9
            # and no weight in a passing table is negative, which is what an out-of-range leg
            # printed into the memo: p(g) = 1.40 gave weights of -0.200000 on two cells
            and all(wt >= 0.0 for _, wt, _ in VM.lattice(_V115, _L115, 100.0)["table"]))
ok(holds(_p11_115),
   "P11.115  lattice() RAISES on a leg probability or a conditional branch outside [0, 1] — "
   "five guards stood on the KEYS of values, overrides and cond (P4.16, P8.42, P10.2, P10.3) "
   "and none on the VALUES. Measured on values {'g':200,'m':150,'gm':300} with base_value "
   "100: p(g) = p(m) = 0.50 gives composite 187.500000 with four weights of 0.25, and the "
   "same two probabilities written as PERCENT — 50 for 0.50 — gave 132600.000000, 707x, with "
   "no raise; p(g) = 1.40 gave 300.000000 with the empty cell and the m cell both at weight "
   "-0.200000, negative weights standing in the table rule 211's memo prints; a stated "
   "p(m | g) of 1.7 against 0.9 moved the composite 202.500000 -> 242.500000, 19.8%. The "
   "renormaliser cannot see any of it: Z is 1.0 in every one of those cases, so the weights "
   "sum to one and are not a distribution. _chol3 has refused a rho outside [-1, 1] since "
   "P4.10 and assert_distribution a non-distribution prior since P4.7",
   str(attempt(lambda: VM.lattice(_V115, {"g": 50, "m": 50}, 100.0))[1])[:170])

print("\n-- P11.117 · the persistence factor is a FRACTION, and an empty explicit period is named")
_RI117 = VM.Inputs(r=0.10, g=0.02, shares=1000.0, net_cash=0.0, book0=400.0, tax=0.25)
_ri117 = lambda om, roe=5, pay=5: VM.residual_income(_RI117, [0.15] * roe, [5.0] * pay, om)
def _p11_117():
    return (# the fade written as a percent — the reading that returned a valuation
            raised(lambda: _ri117(60.0), ValueError, "omega")
            # the divergent series and the exact 1 + r bare ZeroDivisionError
            and raised(lambda: _ri117(1.5), ValueError, "omega")
            and raised(lambda: _ri117(1.10), ValueError, "omega")
            and raised(lambda: _ri117(-0.1), ValueError, "omega")
            and raised(lambda: _ri117(float("nan")), ValueError, "omega")
            # neither of the two unnamed crashes survives: no UnboundLocalError on `ri`, no
            # IndexError on a subscript
            and raised(lambda: _ri117(0.60, roe=0, pay=0), ValueError, "roe_path is empty")
            and raised(lambda: _ri117(0.60, roe=5, pay=3), ValueError, "payout_path")
            and raised(lambda: _ri117(0.60, roe=4, pay=5), ValueError, "payout_path")
            # the admissible cases are untouched, the no-fade endpoint included
            and abs(_ri117(0.60)["ps"] - 0.5227130575097328) < 1e-12
            and abs(_ri117(1.0)["ps"] - 0.7070271412471821) < 1e-12
            # and the guard order is load-bearing: a PERCENT r still raises on the UNIT
            # (P8.6), not on omega, so _p8_36's enumerated reading keeps testing its own guard
            and raised(lambda: VM.residual_income(_RI117, [0.15] * 5, [5.0] * 5, 0.60, r=7.5),
                       ValueError, "DECIMAL rate"))
ok(holds(_p11_117),
   "P11.117  residual_income() RAISES on an omega that is not a fraction, on an omega at or "
   "above 1 + r, and on an empty roe_path — omega sets the whole terminal of one of the four "
   "central method cells and carried no unit guard and no range guard. Measured on "
   "Inputs(r=0.10, g=0.02, shares=1000, book0=400, tax=0.25), roe_path [0.15]x5, payout_path "
   "[5.0]x5: omega 0.6 gives ps 0.522713 and the same fade as a PERCENT, omega 60.0, gave "
   "0.476243 — minus 8.9%, no raise; omega 1.5 inverted the terminal denominator and returned "
   "0.419036 on a series that does not converge; omega 1.10, exactly 1 + r, was a bare "
   "ZeroDivisionError with no code an interventions.Handler could route; and an empty "
   "roe_path escaped as UnboundLocalError on the accumulator `ri`, this module's only unnamed "
   "crash. It is the third fraction on the boundary _assert_unit_fraction was written for "
   "(P8.6), and the P8.6 enumeration drives this function through `r` alone",
   str(attempt(lambda: _ri117(60.0))[1])[:170])

print("\n-- P11.118 · four paths over one explicit period, and three rails over one too")
# Built from the SHIPPED valuation fixture above (INP / SBASE / SBEAR / SBULL) with the four
# paths re-stated at n years, so the numbers in the failure clause are this file's own base
# cell and not a second fixture: _S118(5, ...) IS SBASE.
def _S118(n, g, o, c, t):
    return VM.Scenario(rev0=1000.0, growth=[g]*n, opm=[o]*n, capex=[c]*n, da=[0.035]*n,
                       capex_pct=True, da_pct=True, term_opm=t, term_roic=0.0)
_B118 = lambda n: _S118(n, 0.06, 0.14, 0.045, 0.14)
_BE118 = lambda n: _S118(n, 0.02, 0.11, 0.055, 0.11)
_BU118 = lambda n: _S118(n, 0.09, 0.17, 0.040, 0.17)
_MCK118 = dict(n=400, seed=7, locked_base=1.6767450019187136, single_method_reason="fixture")
def _p11_118():
    ragged = lambda: VM.Scenario(rev0=1000.0, growth=[0.06]*5, opm=[0.14]*7, capex=[0.045]*7,
                                 da=[0.035]*7, capex_pct=True, da_pct=True, term_opm=0.14,
                                 term_roic=0.0)
    # the three rails, each internally consistent, stating different explicit periods: the
    # arrangement that used to CRASH and the arrangement that used to truncate silently
    crash = {"base": _B118(7), "bear": _BE118(5), "bull": _BU118(7)}
    quiet = {"base": _B118(5), "bear": _BE118(7), "bull": _BU118(5)}
    full = {"base": _B118(7), "bear": _BE118(7), "bull": _BU118(7)}
    return (# the raise names all four lengths, because which one is odd is the caller's error
            raised(ragged, ValueError, "growth 5 years, opm 7, capex 7, da 7")
            and raised(lambda: VM.Scenario(rev0=1000.0, growth=[0.06]*5, opm=[0.14]*5,
                                           capex=[0.045]*4, da=[0.035]*5, term_opm=0.14),
                       ValueError, "capex 4")
            # a scalar written for a path, and an explicit period of zero years
            and raised(lambda: VM.Scenario(rev0=1000.0, growth=7.5, opm=[0.14]*5,
                                           capex=[0.045]*5, da=[0.035]*5, term_opm=0.14),
                       ValueError, "is not a PATH")
            and raised(lambda: VM.Scenario(rev0=1000.0, term_opm=0.14), ValueError, "growth 0")
            # both mc() arrangements refuse BEFORE the draws, so neither the seed-dependent
            # IndexError nor the silently-moved quantile table can happen
            and raised(lambda: VM.mc(INP, crash, **_MCK118), ValueError, "different lengths")
            and raised(lambda: VM.mc(INP, quiet, **_MCK118), ValueError, "different lengths")
            # and every well-formed case is untouched: the five-year fixture is SBASE itself
            and abs(VM.dcf(INP, _B118(5))["ps"] - VM.dcf(INP, SBASE)["ps"]) < 1e-12
            and abs(VM.dcf(INP, _B118(5))["ps"] - 1.676745) < 5e-7
            and abs(VM.dcf(INP, _B118(7))["ps"] - 1.764422) < 5e-7
            and len(VM.dcf(INP, _B118(7))["rows"]) == 7
            and abs(VM.mc(INP, full, **_MCK118)["p50"] - 1.775691) < 5e-7)
ok(holds(_p11_118),
   "P11.118  a Scenario whose four paths state different explicit periods RAISES, naming all "
   "four lengths, and mc() RAISES where the three rails state different ones — dcf() sizes "
   "the explicit period from len(s.growth) ALONE and silently discarded every year of margin, "
   "capex and D&A beyond it: measured on the shipped fixture, a five-year growth path against "
   "seven-year opm/capex/da paths gives 1.676745 per share over five rows where the seven-year "
   "run gives 1.764422, 4.97% of the cell, with nothing in `rows` a reader could compare "
   "against the Scenario they wrote. mc()'s blend is a zip and stopped at the shorter rail: a "
   "five-year base and bull against a seven-year bear moved the mandatory rule-212 quantile "
   "table p50 1.775691 -> 1.685249 (-5.09%) and p5 1.330947 -> 1.290050 (-3.07%), while a "
   "five-year BEAR against a seven-year base died with a bare IndexError on the same inputs — "
   "the seed decided which. Scenario validated term_opm and nothing about the four paths",
   str(attempt(lambda: VM.Scenario(rev0=1000.0, growth=[0.06]*5, opm=[0.14]*7,
                                   capex=[0.045]*7, da=[0.035]*7, term_opm=0.14))[1])[:170])

print("\n-- P11.119 · an out-of-domain cut is REFUSED; the 40c bracket clamps only inside it")
def _p11_119():
    _b = lambda ec, fsc: VM.bear_exit_multiple(12.5, 12.0, 8.0, ec, fsc)
    return (# the two measured percent readings, each of which returned a bear rail
            raised(lambda: _b(0.25, 40.0), ValueError, "full_scale_cut")
            and raised(lambda: _b(25.0, 0.40), ValueError, "eps_cut")
            and raised(lambda: _b(-30.0, 0.40), ValueError, "eps_cut")
            and raised(lambda: _b(1.2, 0.40), ValueError, "eps_cut")
            and raised(lambda: _b(float("nan"), 0.40), ValueError, "eps_cut")
            and raised(lambda: _b(0.25, float("nan")), ValueError, "full_scale_cut")
            and raised(lambda: _b(0.25, -0.10), ValueError, "full_scale_cut")
            # INSIDE the admissible domain the rule-40c bracket is untouched: 0.55 still
            # clamps to 0.50 and 0.05 still clamps to 0.10 (P9.62's open question, not this
            # row's), and P4.8's negative eps_cut still returns the ceiling
            and abs(_b(0.25, 0.40) - 8.25) < 1e-9
            and abs(_b(0.25, 0.55) - 9.00) < 1e-9
            and abs(_b(0.25, 0.05) - 6.00) < 1e-9
            and abs(VM.bear_exit_multiple(12.0, 15.0, 8.0, -0.30, 0.50) - 12.0) < 1e-9
            and abs(VM.bear_exit_multiple(12.0, 15.0, 8.0, -1.0, 0.50) - 12.0) < 1e-9
            # and the whole engine chain refuses too, where rule 40 reads these two inputs
            and raised(lambda: E.run(INPUTS(full_scale=40.0)), ValueError, "full_scale_cut")
            and raised(lambda: E.run(INPUTS(eps_cut=25.0)), ValueError, "eps_cut")
            and E.run(INPUTS())["core"]["f1"] == 6.0)
ok(holds(_p11_119),
   "P11.119  bear_exit_multiple() RAISES on a cut outside its admissible domain instead of "
   "clamping it in — the fail-open shape P4.10 names at the correlation site in this module: "
   "the bracket did not stop an impossible quantity, it replaced it and carried on. Measured: "
   "(12.5, 12.0, 8.0, 0.25, 0.40) gives a bear exit of 8.25 and the same call with "
   "full_scale_cut = 40.0 gave 9.00, +9.1%, because min(0.50, max(0.10, 40.0)) moved it to "
   "0.50; and eps_cut = 25.0 for 0.25 — an argument that was not checked at all — pinned the "
   "bear at its floor, 6.00 against 8.25, minus 27.3%. Both are rule-209 bear-adequacy "
   "inputs, so both move the reference the score is built against. The [0.10, 0.50] bracket "
   "is a pinned 40c construction and still clamps everything inside the domain (0.55 -> 0.50, "
   "0.05 -> 0.10), and P4.8's eps_cut = -0.30 still returns the 12.00 ceiling",
   f"{attempt(lambda: VM.bear_exit_multiple(12.5, 12.0, 8.0, 0.25, 40.0))[1]}"[:170])

print("\n-- P11.116 · rule 205's mandatory line takes guarded rates, and the enumeration binds it")
def _p11_116():
    _er = VM.expected_return_decomposition
    targets = _p8_36_targets()
    bound = {(n, p) for n, p in targets}
    return (# the all-decimal line is unchanged, to the digit it published
            abs(_er(0.05, 0.03, 0.00, 0.01)["total"] - 0.09) < 1e-12
            # every one of the four terms refuses a percent, singly and together
            and raised(lambda: _er(0.05, 3.0, 0.00, 0.01), ValueError, "growth")
            and raised(lambda: _er(5.0, 0.03, 0.00, 0.01), ValueError, "oe_yield")
            and raised(lambda: _er(0.05, 0.03, 2.0, 0.01), ValueError, "mult_change")
            and raised(lambda: _er(0.05, 0.03, 0.00, 1.0), ValueError, "net_buyback_yield")
            and raised(lambda: _er(5.0, 3.0, 0.0, 1.0), ValueError, "oe_yield")
            # the SIGNED readings stay admissible: a de-rating, a net issuer, a company
            # earning nothing. _assert_decimal_rate would have refused all three.
            and abs(_er(0.05, 0.03, -0.02, -0.01)["total"] - 0.05) < 1e-12
            and abs(_er(0.0, 0.03, 0.00, 0.01)["total"] - 0.04) < 1e-12
            # and the BLINDNESS, which is the finding: the enumeration that discovers entry
            # points through inspect.signature must actually bind these four English-named
            # rates, and the two other call sites the same list could not see
            and {("expected_return_decomposition", p) for p in
                 ("oe_yield", "growth", "mult_change", "net_buyback_yield")} <= bound
            and ("residual_income", "omega") in bound
            and ("bear_exit_multiple", "eps_cut") in bound
            and ("bear_exit_multiple", "full_scale_cut") in bound
            and ("exit_multiples", "eps_cut") in bound
            and ("Scenario", "growth") in bound
            and len(targets) >= 39)
ok(holds(_p11_116),
   "P11.116  rule 205's mandatory post-lock line RAISES on a percent in any of its four "
   "terms, and the P8.6 enumeration BINDS it — it took four decimal rates with zero unit "
   "guards, the eighth rate entry point in a module that had fixed the same boundary at "
   "seven, and the check written to stop exactly that was structurally blind to it: "
   "VM.RATE_PARAMS was a hand-written list of parameter NAMES (r, rf, erp, crp, size, illiq, "
   "kd_pretax, wacc, tax, g, g_term) and this function names its rates in English, so the "
   "intersection was EMPTY, the enumeration returned 28 pairs and contributed none for it, "
   "and a floor of fifteen targets cannot detect an absence. Measured: all-decimal inputs "
   "give 0.09, the growth term alone as a percent gave 3.06 — a 306% expected return printed "
   "as the mandatory line — and all four as percent gave 9.0. residual_income() intersected "
   "on r alone with omega unguarded beside it, and bear_exit_multiple() on nothing",
   str(attempt(lambda: VM.expected_return_decomposition(0.05, 3.0, 0.00, 0.01))[1])[:170])

print(f"\n  test_engine: {P}/{P+F}")
sys.exit(1 if F else 0)
