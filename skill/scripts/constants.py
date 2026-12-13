"""
stock-analysis v37 — THE SINGLE SOURCE OF TRUTH for every number that appears in
both a prose rule and a script. (v37 adds rule 209b's monotonicity + boundary-continuity limbs, P-C13's staleness check and P-C14's raise; v36 added the engine selftest:
the whole deterministic layer is now code, certified against the WDC pair's chain.)

WHY THIS FILE EXISTS. Four defects of the same class have now been found, each a
constant or a step that lived in two places (or in an example instead of a rule)
and drifted:

  v32  edgar.filing_files() returned [] where the rulebook's silent-failure principle
       demands a raise -- it would have dropped the year-1 anchor with no error.
  v33  exit_targets() still took `others_contrib` after Factors M and S were dissolved;
       a stale value inflated every exit target by ~$14 with no warning.
  v34  f1_at_price() scored an out-of-range asymmetry leg 0.0 x 0.15 while scoring.md
       and rule 209a(iii) mandate pro-rata redistribution and PROHIBIT zero-leg.
       Measured gap: exactly 15% of E -- 1.11 points on the certification run.
  v35  rule 211's 8-quarter EPV window said "summed" and the /2 annualization lived
       only in a worked example acceptance legs are told not to copy; one WDC leg
       capitalized the two-year sum as an annual flow -- floors $151.44 vs $66.69,
       a 2.0x error in a bear-adequacy reference (run-log entry #11).
       epv_floor() now owns the bridge and this gate calls it.

None was caught by review. All four were caught by an agent running the skill in anger.
A rulebook and a codebase that restate the same number in two places will drift, and the
drift is silent because both sides look right on their own.

THE RULE (v34.1): a numeric constant that appears in BOTH a prose rule and a script is
declared HERE, once. The prose cites it by NAME. The script imports it. Neither restates
the digits. This is SKILL.md's "each rule lives in exactly one place" applied across the
prose/code boundary, where it was never enforced.
"""

# ---- Score weights (SKILL.md, "The Two-Factor..." block; scoring.md header) ----
# v69/P11.38: this comment cited the heading as "The Four-Factor..." — the name it carried
# before v33 dissolved M and S. The heading is now "The Two-Factor Investment Opportunity
# Score", so the citation named a block that no longer existed. The weights below did not
# move and never have; only the pointer to the rule they come from was stale.
W_E = 0.70                  # Factor E
W_Q = 0.30                  # Factor Q
                            # v33: M and S dissolved (rules 205-206)

# ---- Factor E leg weights (scoring.md sec.2; rule 55) ----
E_HOLD = 0.60               # holding-period return leg
E_INT  = 0.25               # intrinsic return leg
E_ASYM = 0.15               # asymmetry leg

# ---- Asymmetry n/m redistribution (SKILL.md rule 209a(iii); scoring.md) ----
# When the asymmetry ratio is undefined, its weight redistributes PRO RATA onto the two
# legs that remain defined. Zero-leg scoring is PROHIBITED: zero is a penalty, and the
# quantity is unmeasurable, which is a different thing. Derived, never hand-typed --
# hand-typing is how 0.706/0.294 came to exist in three files at once.
_E_DEFINED = E_HOLD + E_INT                 # 0.85
E_HOLD_NM  = E_HOLD / _E_DEFINED            # 0.7059
E_INT_NM   = E_INT  / _E_DEFINED            # 0.2941
# NOTE the consequence, measured on the v33 certification run: scoring the leg zero instead of
# redistributing multiplies E by _E_DEFINED = 0.85 — E, not the score.
# v64 / P8.77: this note used to say it "multiplies the WHOLE score by _E_DEFINED = 0.85", which
# is a different and larger claim, and it contradicted line 16 of this same file and SKILL.md:87,
# which both say "of E". Q is untouched by the haircut, so the score falls by W_E x 0.15 x E: at
# E 7.0 / Q 5.0, 6.40 -> 5.665, a factor of 0.885, not 0.85. The old wording overstated the
# damage by 0.225 points of score, and a comment a leg can quote is an instruction, not a gloss.
# It is a silent 15%-of-E haircut for having price outside the range, and it is still prohibited.

# ---- Scenario probability prior (SKILL.md, "Scenario probabilities") ----
PRIOR = {"bear": 0.25, "base": 0.50, "bull": 0.25}
PROB_STEP = 0.05            # ledger moves in 5pp increments

# ---- Convergence fraction c (SKILL.md rule 205) ----
# v70 / P11.5. C_LADDER USED TO READ (0.0, 1/6, 1/3, 0.5) — a FOUR-rung tuple with 0.0 as an
# unconditional first rung — while SKILL.md:922 makes exactly three rungs mandatory ("print the
# score at c = 1/6, 1/3 and 1/2 every time") and the fourth CONDITIONAL ("and at c = 0 wherever
# the recognition diagnostic exceeds two-thirds"). Nothing imported the tuple, so no number
# moved; what it did was leave the one importable statement of the ladder disagreeing with the
# rule, and f1_engine.sensitivities() restated the three unconditional rungs as the literal
# [1/6, 1/3, 1/2] rather than import a tuple it could not use — the exact drift this file
# exists to stop (lines 27-30). The shape now matches the rule: the mandatory rungs are the
# tuple, and the conditional rung and its trigger are declared beside it under their own names,
# because f1_engine restated those two digits (`0.0`, `2/3`) as well.
C_LADDER = (1/6, 1/3, 0.5)          # SKILL.md:922 — printed on EVERY run, in this order
C_ZERO_RUNG = 0.0                   # SKILL.md:922 — the conditional fourth rung
C_ZERO_RECOGNITION_MIN = 2/3        # SKILL.md:922 — "wherever the recognition diagnostic
                                    # exceeds two-thirds"; strictly greater
C_DEFAULT = 1/3
C_RECEPTIVITY_MAX_RUNGS = 1  # receptivity axis moves at most one rung

# ---- Beta: the 202c band and the two-source disagreement clause ----
# v70 / P11.5. THE +/-0.15 BAND WAS A DIGIT IN TWO SCRIPTS AND THREE PROSE SITES AND WAS NOT
# DECLARED HERE AT ALL — f1_engine.beta_blend(band_half=0.15) and valuation_model.beta_band(
# band=0.15), against valuation.md:376, SKILL.md and backtesting.md:88, which names it in one
# breath with the 0.75x trough floor that IS declared here as BEAR_FLOOR_MULT. Five restatements
# of one rule number, all currently agreeing, is precisely the state the four defects at the top
# of this file were in the day before they drifted. Both scripts now import this name; neither
# restates the digits.
BETA_BAND_HALF = 0.15       # valuation.md:376 — the rule-128 / 202c band half-width
# v70 / P11.1. valuation.md:345: "where the two sources disagree by more than ~0.3, the memo
# prints BOTH with their construction and treats the range as the discount-rate judgment --
# never a silent average." The threshold was a digit in NO script — beta_blend averaged the two
# industry legs unconditionally and there was no 0.3 anywhere in f1_engine.py — so the clause
# could not fire and the caller could not see that it applied. It is the rule's number and it is
# declared here rather than typed into the engine.
BETA_SOURCE_SPREAD_MAX = 0.30   # valuation.md:345 — past this the RANGE is the judgment

# ---- Method-group weighting (valuation.md rule 213) ----
GROUP_W_START = (0.50, 0.50)
GROUP_W_STEP  = 0.05
GROUP_W_CAP   = (0.60, 0.40)

# ---- Bear exit multiple floor (valuation.md rules 40-44) ----
BEAR_FLOOR_MULT = 0.75      # x own 5-yr trough forward multiple

# ---- EPV window (valuation.md rule 211; v35) ----
EPV_WINDOW_QUARTERS = 8     # summed, then annualized x 4/8 -- epv_floor() owns the bridge

# ---- Corporate-action severance (SKILL.md rule 216; v35) ----
SEVERANCE_GAP = 0.10        # single-day raw-close gap from a distribution/spin that
                            # severs the price series on BOTH routes -- episodes,
                            # analogue, troughs and sigma run post-event only

# ---- Leading-indicator cap on E (SKILL.md rule 206) ----
E_CAP = 6.0
E_CAP_MIN_QUARTERS = 2      # consecutive YoY deteriorations

# ---- Split guard (public_px.py, rule 203) ----
SPLIT_GUARD_TOL = 0.25      # unexplained single-day move that raises

# ---- Budgets (data-sources.md sec.8c, sec.12a-budget) ----
# v64 / P8.16. The 25 was declared here as `AV_CALLS_PER_RUN`, which is data-sources.md:284's
# free-tier allowance — "25 requests per DAY, shared across every session" — carried under a
# per-RUN name, in the one file whose whole purpose (lines 27-30) is that a constant living in
# both a prose rule and a script is declared ONCE. Wrong denominator, 5x the per-run ceiling the
# same paragraph sets, and a script sizing a run's budget off it would have spent a day's quota.
# The two quantities are now separate and named for their denominators.
AV_CALLS_PER_DAY         = 25   # data-sources.md:284 — free tier, shared across every session
AV_CALLS_PER_RUN_CEILING = 5    # data-sources.md:291 — "Hard ceiling, any single run"
# The ceiling is NOT reconciled here with rule 220's measured "3 Alpha Vantage calls" for a
# route-(c) F1 run: register row P7.4 is OPEN and records that tie, and breaking it is that
# row's job, not this one's. Fixing only the units and the name leaves whoever closes P7.4 one
# number to change, in one place.
# v70 / P11.5: this assignment appeared TWICE on consecutive lines, identical. Harmless while
# the two agreed, and unreadable the moment one of them was edited — a reader correcting the
# monthly allowance has no way to see that the line below silently overwrites the line above.
# The duplicate is deleted; the name is assigned once, which is this file's whole contract.
FIRECRAWL_MONTHLY    = 1000
FIRECRAWL_CONCURRENCY = 2

# ---- Price-series density receipt (public_px.load_public_px, drawdowns.load_factset_px) ----
# v66 / P9.13. The row-count floor in drawdowns.load_factset_px was replaced by the DENSITY
# receipt its sibling loader already applied to the identical (dates, px) contract — and the two
# were then restating 251 / 0.90 / 1.06 in two files, which is the drift this file exists to stop
# (lines 27-30). Declared here once; both loaders import it and neither restates the digits.
TRADING_DAYS_PER_YEAR = 251
DENSITY_LO, DENSITY_HI = 0.90, 1.06

# ---- Conformance floors (rule 214; v66 / P9.19) ----
# The selftest row below asserted `n_ok == len(sub)` with NO FLOOR ON THE DENOMINATOR, so an
# EMPTY selftest satisfied it: 0 == 0 is True. This is the floor that makes the row a check.
# Six is the number of control families the row's own detail string names (WDC chain, 202c,
# 207b day-count, 197-q glide, 213 cap, n/m); f1_engine.selftest() ships twelve controls, so
# the floor bites only when controls have been LOST, which is what it is for.
SELFTEST_MIN_CONTROLS = 6


def conformance_report():
    """Phase-0 gate. Print this in the topology block; a FAIL stops the run.

    Checks that the scripts actually behave the way the rulebook says -- not that the
    constants exist, which proves nothing, but that the FUNCTIONS consuming them produce
    the documented result. Each check is a defect that has actually happened.
    """
    import inspect, os, shutil, tempfile
    rows, ok = [], True

    def chk(name, passed, detail):
        nonlocal ok
        ok = ok and passed
        rows.append(f"  {'PASS' if passed else 'FAIL'}  {name:44s} {detail}")

    def skip(name, detail):
        """v37 / C1 (entry #13). An ENVIRONMENT failure is not a conformance failure.
        edgar.py used to makedirs an absolute cache path at import; on a host where that
        path was unwritable the gate printed *** FAIL -- STOP THE RUN *** for a filesystem
        permission, and under rule 214 that stops a run whose rulebook is perfectly sound.
        The cache default is fixed; this status exists so the NEXT such case is legible
        instead of fatal. A SKIP never sets ok = False -- but it always prints.

        v66 / P9.20: it has NO CALLER now. The edgar rows used to route their OSError here, and
        because a SKIP never sets ok = False that quietly removed the two rows standing over the
        v32 silent-[] fix and the P-C14 silent-None fix for any bad SEC_CACHE. The status is kept
        -- a genuine environment condition should still be legible rather than fatal -- but it may
        never again stand in front of a GUARANTEE: an unverifiable guarantee is a FAIL."""
        rows.append(f"  SKIP  {name:44s} {detail}")

    chk("weights sum to 1", abs(W_E + W_Q - 1.0) < 1e-9, f"{W_E} + {W_Q}")
    chk("E legs sum to 1", abs(E_HOLD + E_INT + E_ASYM - 1.0) < 1e-9,
        f"{E_HOLD} + {E_INT} + {E_ASYM}")
    chk("n/m redistribution sums to 1", abs(E_HOLD_NM + E_INT_NM - 1.0) < 1e-9,
        f"{E_HOLD_NM:.4f} + {E_INT_NM:.4f}")
    chk("prior sums to 1", abs(sum(PRIOR.values()) - 1.0) < 1e-9, str(PRIOR))

    # The v34 defect: does f1_at_price REDISTRIBUTE out of range, or score the leg zero?
    try:
        import valuation_model as vm
        v  = {"bear": 100.0, "base": 150.0, "bull": 200.0}
        hp = {"bear": 95.0,  "base": 150.0, "bull": 190.0}
        pr = dict(PRIOR)
        p_out = 95.0                                   # price BELOW bear -> asymmetry n/m
        # v64 / P8.5: this gate used to call f1_at_price with NO dividend and recompute its
        # own expectation with no dividend, so it was self-consistent at zero and could not
        # see the term at all -- which is how `divs=0.0` survived as a silent default. The
        # dividend is non-zero here now, and it is in BOTH the call and the expectation, so
        # dropping the term from either side fails this row.
        divs_out = 2.50
        got = vm.f1_at_price(p_out, v, hp, pr, divs_out, False)
        h = vm._interp(sum(pr[k]*(hp[k]+divs_out-p_out)/p_out for k in pr), vm.T_HOLD)
        i = vm._interp(sum(pr[k]*v[k] for k in pr)/p_out - 1, vm.T_INT)
        want_redis, want_zero = E_HOLD_NM*h + E_INT_NM*i, E_HOLD*h + E_INT*i
        chk("f1_at_price redistributes when n/m", abs(got - want_redis) < 1e-6,
            f"got {got:.3f} · redistribute {want_redis:.3f} · zero-leg {want_zero:.3f}"
            f" (zero-leg = {_E_DEFINED:.2f}x -- a silent haircut)")
        sig = inspect.signature(vm.exit_targets)
        chk("exit_targets on v6 weights",
            sig.parameters["wE"].default == W_E and sig.parameters["wQ"].default == W_Q,
            f"wE={sig.parameters['wE'].default} wQ={sig.parameters['wQ'].default}")
        raised = False
        try:
            # v64 / P8.28: exit_targets' signature became (run_inputs, q_score, cap_bound),
            # and this call still passed the v33-era quadruple -- so it raised TypeError on
            # ARITY and the row went on printing PASS while testing nothing. The guard is the
            # first statement in the body, so correct arity with placeholders reaches it and
            # a TypeError can only mean the guard fired. This is the C0 vacuity class inside
            # a conformance receipt: a check that passes for the wrong reason is not a check.
            vm.exit_targets({}, 5.0, False, others_contrib=0.8)
        except TypeError:
            raised = True
        chk("exit_targets rejects others_contrib", raised, "removed v33; must raise, not absorb")

        # The v35 defect: rule 211's annualization lived in a worked example, not the rule.
        ef = vm.epv_floor(ebit_8q_sum=8000.0, tax=0.25, wacc=0.10, net_cash=0.0, shares=1000.0)
        chk("epv_floor annualizes the 8Q window", abs(ef["ps"] - 30.0) < 1e-9,
            f"8000 summed -> {ef['ebit_annual']:.0f}/yr -> ps {ef['ps']:.1f};"
            f" un-annualized would print 60.0 (a 2.0x floor, entry #11)")
        ef2 = vm.epv_floor(ebit_8q_sum=8000.0, tax=0.25, wacc=0.10, net_cash=0.0,
                           shares=1000.0, addback_lines={"one-time gain (mirror)": -500.0})
        chk("epv_floor takes signed add-backs", ef2["ps"] < ef["ps"],
            f"gain removed -> ps {ef2['ps']:.3f} < {ef['ps']:.1f} (211's list is sign-symmetric, v35)")

        # The v35 docstring/code drift: rev0 is YEAR-0; growth[0] is year-1.
        s0 = vm.Scenario(rev0=100.0, growth=[0.10], opm=[0.10], capex=[0.0], da=[0.0],
                         term_opm=0.10, term_roic=0.20)
        i0 = vm.Inputs(r=0.10, g=0.02, shares=1.0, tax=0.0)
        r0 = vm.dcf(i0, s0)["rows"][0]["rev"]
        chk("dcf applies growth[0] to rev0", abs(r0 - 110.0) < 1e-9,
            f"rev0=100 -> year-1 rev {r0:.0f} (rev0 is year-0; docstring corrected v35)")
    except Exception as e:
        chk("valuation_model checks", False, f"{type(e).__name__}: {e}")

    # v36 / rule 217: the engine owns the deterministic layer. Its selftest reproduces
    # the WDC pair's published downstream chain (entry #11 controls, the rule-203
    # pattern) plus the constructions that historically diverged in prose.
    try:
        import f1_engine
        sub = f1_engine.selftest()
        n_ok = sum(1 for _, p, _ in sub if p)
        # v66 / P9.19. The row was `chk(..., n_ok == len(sub), ...)` with no floor on the
        # denominator, so an EMPTY selftest printed PASS — 0 == 0 — while the detail string went on
        # naming all six controls by name. Measured with f1_engine.selftest shimmed to return []:
        # "PASS f1_engine selftest (0 controls) 0/0 — WDC chain, 202c, 207b day-count, 197-q glide,
        # 213 cap, n/m", ok = True. That is P1.8's class (a check that reports PASS without
        # executing) inside the rule-214 receipt, and since a FAIL stops the run, a vacuous PASS is
        # what lets the run proceed with the controls unverified. The denominator now has a floor
        # and the detail states the count it was held to rather than a list nobody ran.
        chk(f"f1_engine selftest ({len(sub)} controls)",
            len(sub) >= SELFTEST_MIN_CONTROLS and n_ok == len(sub),
            f"{n_ok}/{len(sub)} against a floor of {SELFTEST_MIN_CONTROLS} controls — WDC chain, "
            f"202c, 207b day-count, 197-q glide, 213 cap, n/m"
            + ("" if len(sub) >= SELFTEST_MIN_CONTROLS else
               f" · ONLY {len(sub)} CONTROL(S) RAN: an empty or shortened selftest is not a pass"))
        for name, p, detail in sub:
            if not p:
                rows.append(f"        FAIL  {name}: {detail}")
    except Exception as e:
        chk("f1_engine selftest", False, f"{type(e).__name__}: {e}")

    # The v34.2 defect: a us-gaap-only lookup excluded every foreign private issuer.
    try:
        import xbrl
        chk("xbrl resolver knows both taxonomies",
            any("ifrs" in t.lower() or t in ("Borrowings", "Revenue",
                "ExpenseFromSharebasedPaymentTransactionsWithEmployees",
                "ProfitLossFromOperatingActivities")
                for cands in xbrl.CONCEPTS.values() for t in cands),
            "IFRS candidate tags present (rule 215)")
        chk("xbrl names its weak concepts", bool(xbrl.IFRS_WEAK),
            f"documented fallbacks for {sorted(xbrl.IFRS_WEAK)}")
    except Exception as e:
        chk("xbrl checks", False, f"{type(e).__name__}: {e}")

    # The v32 defect: silent-empty must raise.
    try:
        import edgar
        src = inspect.getsource(edgar.filing_files)
        chk("edgar.filing_files raises on empty", "raise RuntimeError" in src,
            "silent [] dropped the year-1 anchor on BSX")
        # v37 / P-C14: exhibit_text returned None on a non-match -- indistinguishable from
        # "the exhibit had no text", and a widened pattern silently yields R1.htm cover XBRL.
        xsrc = inspect.getsource(edgar.exhibit_text)
        chk("edgar.exhibit_text raises on no match",
            "raise RuntimeError" in xsrc and "return None" not in xsrc,
            "None is a silent failure; POOL's `xer` naming missed the old default (P-C14)")
        # v66 / P9.20, second limb: the two rows above read SOURCE TEXT, which is a proxy for the
        # guarantee. This one executes it — filing_files must RAISE when both index routes come
        # back with nothing, which is the v32 defect itself. No network: `_get` is replaced for the
        # duration with a stub that serves an empty index.json from disk, exactly as the suite does.
        _real_get, _tmp = edgar._get, tempfile.mkdtemp(prefix="conformance_edgar_")
        try:
            def _stub_get(url, name=None, expect=None):
                p = os.path.join(_tmp, "idx.json" if url.endswith(".json") else "idx.htm")
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write('{"directory": {"item": []}}' if url.endswith(".json")
                             else "<html><body>no document links</body></html>")
                return p
            edgar._get = _stub_get
            _raised = False
            try:
                edgar.filing_files(320193, "0000-00-0000")
            except RuntimeError:
                _raised = True
            chk("edgar.filing_files raises when BOTH routes are empty", _raised,
                "executed, not grepped: the v32 silent [] dropped the year-1 anchor on BSX")
        finally:
            edgar._get = _real_get
            shutil.rmtree(_tmp, ignore_errors=True)
    # v66 / P9.20. This was `except (OSError, PermissionError): skip("edgar checks", ...)`, and a
    # SKIP never sets ok = False. `import edgar` did an IMPORT-TIME os.makedirs (edgar.py:34; macro
    # had already moved its own into _ensure_cache() under P4.14), so ANY bad SEC_CACHE — not
    # merely an unwritable one — silently removed the two rows standing over the v32 silent-[] fix
    # and the P-C14 silent-None fix: SEC_CACHE=/proc/nope/edgar printed "SKIP edgar checks
    # ENVIRONMENT, not conformance: FileNotFoundError" and ok = True. The same except also
    # swallowed the OSError inspect.getsource raises when source is unavailable, which is a
    # different condition standing over the same two guarantees. The makedirs is off the import
    # now, and what remains is not an environment condition this gate may excuse: a guarantee that
    # could not be verified is not a PASS, and under rule 214 that stops the run — which is the
    # point, because the alternative is proceeding with the two silent-failure fixes unchecked.
    except Exception as e:
        chk("edgar checks", False,
            f"{type(e).__name__}: {e} — the v32 silent-[] and P-C14 silent-None guarantees could "
            f"NOT be verified; an unverifiable guarantee is not a PASS (v66 / P9.20)")

    # v37 / P-C13: coverage() reported `resolved 10/10` while returning a tag the issuer
    # abandoned in 2019 (POOL `cash`). A resolver that finds the TAG but not the DATA is
    # the silent-failure class this gate exists for. Synthetic facts -- no network.
    try:
        import xbrl as _x
        _cash = _x.CONCEPTS["cash"][0]
        _ebit = _x.CONCEPTS["ebit"][0]
        _facts = {"facts": {"us-gaap": {
            _cash: {"units": {"USD": [{"end": "2019-09-30", "val": 1.0, "fy": 2019}]}},
            _ebit: {"units": {"USD": [{"end": "2026-03-31", "val": 2.0, "fy": 2026}]}}}}}
        _cov = _x.coverage(_facts)
        chk("xbrl.coverage flags an abandoned tag",
            "cash" in _cov.get("stale", []) and _cov["detail"]["cash"].get("stale") is True
            and "cash" not in _cov["missing"],
            f"cash stops {_cov['detail']['cash']['latest_end']} vs latest "
            f"{_cov['latest_reported_period']} -> stale, OUT of resolved (POOL, entry #13)")
    except Exception as e:
        chk("xbrl staleness check", False, f"{type(e).__name__}: {e}")

    head = f"CONFORMANCE (constants.py) — {'PASS' if ok else '*** FAIL — STOP THE RUN ***'}"
    return head + "\n" + "\n".join(rows), ok


if __name__ == "__main__":
    report, ok = conformance_report()
    print(report)
    raise SystemExit(0 if ok else 1)
