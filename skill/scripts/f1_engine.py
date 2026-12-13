"""
stock-analysis v37 — f1_engine (rule 217): THE DETERMINISTIC LAYER, IN CODE.

WHY THIS FILE EXISTS. Every acceptance failure to date — v33's cap-manufactured
6.0=6.0 over a 14.3% base gap, v34's floor-manufactured 0.0=0.0 over a 77.7%
floor gap — decomposed into the same species of defect: an arithmetic step or a
combination rule specified in prose and re-derived per run by a language model.
The ÷2 that lived in a worked example. A beta stack with no precedence order. An
unnamed ddof. An unnamed bias channel. None of these was an analytical
disagreement; two competent readers simply rebuilt the pipeline twice and the
prose under-determined it. The rulebook's own maxim — "you cannot fix this by
instructing the model to be more careful" — had been applied only to constants.
This file applies it to the pipeline.

THE MANDATE (rule 217). A run's judgment surface produces an INPUTS dict
(paths, probabilities, references, guides, defect citations — the things rules
license judgment on). EVERYTHING downstream of that surface — the beta blend
and band, the discount rates, the rule-213 weighting and locked values, the NTM
straddle and glide, the warranted multiple, all three exit multiples, horizon
prices, the 209/209a adequacy test, both PW legs, the anchor-table subscores,
F1 with its n/m redistribution and cap/floor handling, and the whole mandatory
sensitivity suite — comes from run() below. Hand-deriving an engine-owned
quantity is a defect of the same class as restating a constant. Method cells
(DCF / RI / mid-cycle / EPV values) come from valuation_model's functions —
also code — and enter here as inputs.

CONTROLS. selftest() reproduces the WDC acceptance pair's published downstream
chain (run-log entry #11) exactly — the rule-203 pattern: real, spent-name
numbers embedded as certification controls, never as targets for a live run.
The conformance gate (rule 214) calls selftest(); a FAIL stops every run.

INPUTS SCHEMA (all judgment/sourcing upstream; billions or per-share as noted):
  price, shares, divs_window                      # post-lock; $/share
  probs = {"bear","base","bull"}                  # from probabilities(moves)
  g1_cells, g2_cells = {"bear","base","bull"}     # group AVERAGE $/share values
  weight_steps = [{"against":"G1"|"G2","defect":str}, ...]   # rule 213
  ntm_today, ntm_horizon = {"bear","base","bull"} # per-share metric, day-count straddle
  current_mult                                    # price / ntm_today[base-basis]
  exits inputs: own_trough, pct75, eps_cut, full_scale, c, bull_choice,
                bull_named_argument
  references = {"floor","analogue","mib"}         # 209 references, $/share
  cap_bound (rule 206), recognition_share         # for c=0 print condition
  band_locked_cells = {"lo_<b>": {"g1":…,"g2":…}, "hi_<b>": {…}}   # beta-band re-locks
  growth_path_locked_cells = {"bear_path": {"g1":…,"g2":…},        # v70 / P11.32
                              "bull_path": {…}}  # re-locks on the acceleration paths;
                                                 # the third mandatory print (SKILL.md:1001)
"""

import datetime as _dt
import math as _math
# v70 / P11.5. THIS LINE IMPORTED W_E, W_Q AND BEAR_FLOOR_MULT AND USED NONE OF THEM. An import
# that is never referenced reads as a claim that this module consumes the constant, which is how
# P8.9 was found — bear_exit_multiple restated the 0.75 trough floor in digits while the name
# sat imported and unused here, so the file LOOKED compliant with the rule-214 contract at
# constants.py:27-30 at the one site where it was not. The three unused names are dropped, and
# the four constants this module was restating as literals (the beta band half-width, the c
# ladder, the c = 0 rung and its two-thirds trigger) are imported instead.
from constants import (E_HOLD, E_INT, E_ASYM, E_HOLD_NM, E_INT_NM,
                       PRIOR, PROB_STEP, GROUP_W_START, GROUP_W_STEP, GROUP_W_CAP,
                       E_CAP, C_DEFAULT, C_LADDER, C_ZERO_RUNG, C_ZERO_RECOGNITION_MIN,
                       BETA_BAND_HALF, BETA_SOURCE_SPREAD_MAX)
from valuation_model import (_interp, T_HOLD, T_INT, T_ASYM, bear_exit_multiple, dcf,
                             _assert_decimal_rate, _assert_unit_fraction)

SCEN = ("bear", "base", "bull")

# ---------------------------------------------------------------- 202c: beta

def beta_blend(own_5y_daily, industry_sources, override_fired,
               other_named_estimates=(), band_half=BETA_BAND_HALF,
               source_range_is_the_judgment=False):
    """Rule 202/202c. industry_sources: the named apposite-basis (VW for a
    large cap) relevered figures — the composite is their MEAN **only where the
    two sources agree within BETA_SOURCE_SPREAD_MAX**; past that spread
    valuation.md:345 governs, the two legs are printed BOTH with their
    construction, and the RANGE is the discount-rate judgment (v70 / P11.1 —
    this sentence used to read "the composite is their MEAN, never a lean",
    which pinned the opposite of the rule it cites).
    override_fired: the >~3x cap / >~2% index-weight trigger, assessed at
    Phase 0b on every route (route (c): ratio-only, computed in code).
    The band is +/-band_half widened to span every named estimate KNOWN AT LOCK
    (v36, tabletop-1): pass pre-lock estimates only in other_named_estimates; a
    post-lock corroboration figure prints beside the band, never inside it.

    Returns the composite AND `industry_legs` — each source with the beta it
    alone produces — plus `industry_spread`, so a leg obeying 217b's engine
    mandate can see whether the disagreement clause applies without rebuilding
    the blend by hand."""
    legs = list(industry_sources)
    industry = sum(legs) / len(legs)
    _blend = lambda ind: ind if override_fired else 0.5 * own_5y_daily + 0.5 * ind
    spread = max(legs) - min(legs)
    # v70 / P11.1. THIS FUNCTION TOOK THE SILENT AVERAGE valuation.md:345 FORBIDS BY NAME, AND
    # RETURNED NOTHING THE CALLER COULD NOTICE IT WITH. The rule: "where the two sources
    # disagree by more than ~0.3, the memo prints BOTH with their construction and treats the
    # range as the discount-rate judgment -- never a silent average." The body was
    # `industry = sum(industry_sources) / len(industry_sources)` unconditionally, there was no
    # 0.3 anywhere in this file, and the return carried ONE industry_composite scalar with
    # neither leg nor spread — so the clause could not fire and a leg could not even see that it
    # applied. Measured on valuation.md:343's OWN pair (US pharma 2026-08-27, value-weighted
    # 0.528 against equal-weighted 1.129, spread 0.601): this returned beta 0.96 with no flag,
    # where the rule hands the reader 0.81 against 1.11 — ke 7.895% against 9.245%, 135bp of
    # cost of equity, larger than the 107bp WDC beta split P6.12 records as having already split
    # an acceptance pair, and priced at valuation.md:343 at about 2 points of Investment
    # Opportunity Score. The mean is NOT wrong below the threshold and it is not recomputed; it
    # is the mean above the threshold, taken silently, that the rule refuses. So past the
    # threshold the composite may not be consumed until the caller states it has printed both —
    # `source_range_is_the_judgment=True` — and the returned object then carries the range the
    # discount rate is built on. Swapping the mean for a lean would be inventing a precedence
    # the rulebook does not state; refusing to hand over a single scalar is what it does state.
    if spread > BETA_SOURCE_SPREAD_MAX and not source_range_is_the_judgment:
        err = ValueError(
            f"rule 202c / valuation.md:345: the named industry sources disagree by "
            f"{spread:.4f}, more than the ~{BETA_SOURCE_SPREAD_MAX} the rule allows before the "
            f"RANGE becomes the discount-rate judgment. The legs are "
            f"{', '.join(f'{s:.4f} -> beta {_blend(s):.4f}' for s in sorted(legs))}, against the "
            f"mean composite {industry:.4f} -> beta {_blend(industry):.4f}. Until v70 this "
            f"function averaged them unconditionally and returned one scalar with neither leg "
            f"nor spread, so the clause could not fire: on the rule's own US pharma pair "
            f"(0.528 value-weighted / 1.129 equal-weighted) it returned beta 0.96 where the rule "
            f"hands the reader 0.81 against 1.11 — 135bp of cost of equity. Print BOTH sources "
            f"with their construction and their betas, state which basis is apposite for this "
            f"market cap and why (valuation.md:345), treat the range as the discount-rate "
            f"judgment, and then call this again with source_range_is_the_judgment=True to get "
            f"the composite back with `beta_range` beside it. Do not pick one leg here; the "
            f"engine will not choose between two named constructions.")
        err.code = "F1-202C-INDUSTRY-SOURCE-SPREAD"   # routable by interventions.Handler
        err.klass = "JUDGMENT"                        # the range IS the judgment; never promotable
        raise err
    beta = _blend(industry)
    named = [own_5y_daily, *legs, *other_named_estimates]
    lo = min(beta - band_half, *named)
    hi = max(beta + band_half, *named)
    # v64 / P8.41. THE BAND WAS WIDENED TO SPAN EVERY NAMED ESTIMATE AND THEN ROUNDED
    # TO NEAREST, WHICH CAN ROUND IT BACK INSIDE THEM. `round(hi, 2)` on a named estimate of
    # 2.1549 returned 2.15, and 2.15 < 2.1549 — the band no longer spans the figure it was
    # widened for, which is the ONE property this docstring promises. The existing selftest
    # control never caught it because its adversarial estimate is 2.157 and round(2.157, 2)
    # happens to round UP; a tenth of a basis point the other way and the control passes over
    # a broken band. Rounding is now OUTWARD — floor the low end, ceil the high end — so the
    # printed band always contains the exact one. The inner round() re-quantises first because
    # 1.16 * 100 is 115.99999999999999 in binary and a raw floor would drop it to 1.15.
    _floor2 = lambda x: _math.floor(round(x * 100.0, 9)) / 100.0
    _ceil2 = lambda x: _math.ceil(round(x * 100.0, 9)) / 100.0
    # v70 / P11.1, second limb. The legs and the spread are returned on EVERY call, not only on
    # the ones that trip the clause: the old return said `industry_composite` and stopped, so a
    # caller had no way to check whether the two sources were 0.02 apart or 0.29 apart, and the
    # suite's only beta_blend probe passed sources 0.19-0.20 apart — under the threshold, in
    # every one of eleven suites — which is why nothing saw this for eleven versions.
    out = dict(beta=round(beta, 2), industry_composite=round(industry, 4),
               industry_legs=[dict(source=s, beta=round(_blend(s), 4)) for s in legs],
               industry_spread=round(spread, 4),
               spread_exceeds_rule=spread > BETA_SOURCE_SPREAD_MAX,
               spread_threshold=BETA_SOURCE_SPREAD_MAX,
               band=(_floor2(lo), _ceil2(hi)), override_fired=override_fired)
    if spread > BETA_SOURCE_SPREAD_MAX:
        out.update(
            beta_range=(round(_blend(min(legs)), 4), round(_blend(max(legs)), 4)),
            range_is_the_judgment=True,
            disclosure=(f"valuation.md:345 — the two industry sources disagree by "
                        f"{spread:.4f} (> {BETA_SOURCE_SPREAD_MAX}); BOTH print with their "
                        f"construction and the range {_blend(min(legs)):.4f}-"
                        f"{_blend(max(legs)):.4f} IS the discount-rate judgment. The mean "
                        f"composite {industry:.4f} is printed as the midpoint of a stated "
                        f"range, never as the answer."))
    return out


def rates(rf, beta, erp, crp=0.0, size=0.0, illiq=0.0,
          kd_pretax=0.0, tax=0.0, w_debt=0.0):
    """Ke + WACC from the build-up (valuation.md §5, 211b pins). Every rate here is a
    DECIMAL: 4.25% is 0.0425, a +1.0pp size premium is 0.01.

    v61 / P4.15: this is one end of a real units boundary — `macro.py` emits PERCENT and
    this function consumed decimals, with no guard on either side. `rates(4.25, 1.10, 4.33)`
    returned ke = 9.013 (a 901% cost of equity) and every downstream object built on it
    looked ordinary. The check is shared with valuation_model so the rule lives once."""
    _assert_decimal_rate("rates(): rf", rf)
    _assert_decimal_rate("rates(): erp", erp, allow_zero=True)
    _assert_decimal_rate("rates(): crp", crp, allow_zero=True)
    _assert_decimal_rate("rates(): size", size, allow_zero=True)
    _assert_decimal_rate("rates(): illiq", illiq, allow_zero=True)
    _assert_decimal_rate("rates(): kd_pretax", kd_pretax, allow_zero=True)
    # v64 / P8.6. P4.15 guarded every RATE on this line and neither of the two FRACTIONS,
    # which sit on the same percent/decimal boundary and are printed as percents everywhere
    # a reader meets them. `tax = 21` made the tax shield `(1 - 21) = -20` and `kd * -20 *
    # w_debt` a large NEGATIVE term in the WACC; `w_debt = 30` weighted ke at -29. Both
    # returned a finite WACC and neither said anything. MERGE NOTE (the two legs of pass 5):
    # the other leg guarded `tax` with `_assert_decimal_rate` and left `w_debt` unguarded.
    # `_assert_unit_fraction` is kept because it covers both, says the right thing about what
    # a tax rate IS, and still satisfies that leg's enumeration — `tax` is in RATE_PARAMS and
    # a percent still raises ValueError through this guard.
    _assert_unit_fraction("rates(): tax", tax)
    _assert_unit_fraction("rates(): w_debt", w_debt, allow_one=True)
    ke = rf + beta * erp + crp + size + illiq
    wacc = ke * (1 - w_debt) + kd_pretax * (1 - tax) * w_debt
    return dict(ke=ke, wacc=wacc)

# ---------------------------------------------------------------- 207b: windows

def ntm_weights(from_date, fy_end_next):
    """Day-count pro-rata straddle (207b, v35). fy_end_next = the first fiscal
    year-end strictly after from_date. Returns (w_current_fy, w_next_fy).

    v64 / P8.40: a 366-day straddle is DEGENERATE, NOT INADMISSIBLE. The guard read
    `not 0 < days <= 365` and refused 366, which happens on every name whose analysis
    date is a fiscal year end with a Feb 29 in the following twelve months —
    ntm_weights("2027-02-28", "2028-02-29") raised while the neighbouring
    ntm_weights("2027-03-01", "2028-02-29") returned (1.0, 0.0). So a MANDATORY 207b
    construction hard-stopped on a calendar, and 217b makes a raise a reported failure
    rather than something a leg routes around. The guard was right about the arithmetic
    (days/365 > 1 would give w2 = -0.0027, a negative weight on the next FY) and wrong
    about the input: the entire NTM window falls inside the current fiscal year, so the
    answer is (1.0, 0.0) and it is stated rather than refused. Past 366 the raise stands —
    that is a second FY end inside the window, which is a mis-identified fy_end_next.

    v64 / P7.6: the raise carries `.code` so `interventions.Handler` can classify it.
    `getattr(exc, "code", "unclassified")` was returning "unclassified" for this one, which
    is the one bucket the promotion gate can never learn from."""
    if isinstance(from_date, str):
        from_date = _dt.date.fromisoformat(from_date)
    if isinstance(fy_end_next, str):
        fy_end_next = _dt.date.fromisoformat(fy_end_next)
    days = (fy_end_next - from_date).days
    if not 0 < days <= 366:
        err = ValueError(
            f"rule 207b: fy_end_next {fy_end_next} is {days} days after from_date "
            f"{from_date}; the first FY end strictly after the analysis date is at most 366 "
            f"days away (366 only across a Feb 29). A longer span means fy_end_next is not "
            f"the FIRST fiscal year end after from_date — re-derive it; the straddle cannot "
            f"be built from a window containing two of them.")
        err.code = "F1-207B-STRADDLE-WINDOW"      # v64/P7.6: routable by interventions.Handler
        err.klass = "STRUCTURAL"
        raise err
    if days > 365:
        # The leap-day case: the whole next-twelve-months window sits inside the current
        # fiscal year, so the next FY carries no weight. Stated, not refused.
        return (1.0, 0.0)
    w1 = days / 365.0
    return (w1, 1.0 - w1)


def glide_quarters(guided_q_yoy, next_fy_yoy, n_remaining):
    """197-q default glide (v35): YoY fading linearly from the guided quarter's
    rate to the base path's next-FY rate, reaching it one step past year-end.

    n_remaining is REQUIRED (v70 / P11.7). It used to default to 3, which is the
    count for an issuer guiding Q1 and for no other issuer: a name guiding Q2 has
    TWO unguided quarters left and a name guiding Q3 has one, and the caller's
    omission was invisible in the output — three numbers came back either way.
    It is a per-name fact and a per-name fact has no default, on the P4.19
    (recognition_share) and P8.43 (pct75) precedent. State it: the number of
    unguided quarters remaining in the guided fiscal year.

    NOTE, and it is NOT closed by this change: the divisor is n_remaining + 1, so
    the last unguided quarter lands one step SHORT of next_fy_yoy. Register row
    P11.7's first limb records that SKILL.md:771 names no divisor at all and that
    a plain reading of its prose gives [0.3933, 0.3367, 0.28] against this
    construction's [0.4075, 0.3650, 0.3225] — 2.83pp of year-one YoY growth.
    Which reading governs is a prose question and is not decided here."""
    if not isinstance(n_remaining, int) or isinstance(n_remaining, bool) or n_remaining < 1:
        raise ValueError(
            f"rule 197-q glide: n_remaining = {n_remaining!r}. It is the count of UNGUIDED "
            f"quarters remaining in the guided fiscal year — 3 after a Q1 guide, 2 after Q2, "
            f"1 after Q3 — and it must be a positive integer. Until v70 it DEFAULTED to 3, "
            f"i.e. it assumed every issuer guides Q1, and a Q2 guider silently got a "
            f"three-quarter glide with nothing in the returned list to show that the caller "
            f"never stated the count.")
    step = (next_fy_yoy - guided_q_yoy) / (n_remaining + 1)
    return [guided_q_yoy + step * (i + 1) for i in range(n_remaining)]

# ---------------------------------------------------------------- 213: weighting

def group_lock(g1_cells, g2_cells, weight_steps):
    """Rule 213. Weights start 50/50; each step = one 5pp increment citing one
    closed-list defect against a group; hard cap 60/40; the 50/50 values print
    beside the chosen ones. Raises past the cap — a group worse than 60/40 is
    an inadmissible method, not a heavier penalty."""
    w1 = GROUP_W_START[0]
    for s in weight_steps:
        if not s.get("defect"):
            raise ValueError("rule 213: every weight step must cite a closed-list defect")
        # v61 / P4.18. `s["against"]` was never validated and the increment read
        # `+STEP if s["against"] == "G2" else -STEP`, so EVERY value that was not the exact
        # string "G2" -- "g2", "G-2", "G2 ", a typo, a None -- moved the weight the OTHER
        # WAY and was indistinguishable from a deliberate step against G1. Measured: a step
        # citing "g2" produced 0.45/0.55 and a base of 3.1 where "G2" produces 0.55/0.45 and
        # 2.9, with the closed-list defect check passing on both. A group name that is not
        # a group is a mis-specification, and the two groups are the closed list.
        if s.get("against") not in ("G1", "G2"):
            raise ValueError(
                f"rule 213: weight step names against={s.get('against')!r}; the only group "
                f"names are 'G1' and 'G2' (case-sensitive). Until v61 anything else was "
                f"silently read as a step against G1 -- the OPPOSITE tilt from 'g2'.")
        w1 += GROUP_W_STEP if s["against"] == "G2" else -GROUP_W_STEP
    hi, lo = GROUP_W_CAP
    if not (lo - 1e-9 <= w1 <= hi + 1e-9):
        raise ValueError(f"rule 213: weights {w1:.2f}/{1-w1:.2f} exceed the 60/40 cap")
    locked = {k: w1 * g1_cells[k] + (1 - w1) * g2_cells[k] for k in SCEN}
    fifty = {k: 0.5 * g1_cells[k] + 0.5 * g2_cells[k] for k in SCEN}
    spread = (max(g1_cells["base"], g2_cells["base"]) /
              min(g1_cells["base"], g2_cells["base"]) - 1)
    return dict(weights=(round(w1, 2), round(1 - w1, 2)), locked=locked,
                fifty_fifty=fifty, spread=spread,
                defects=[s["defect"] for s in weight_steps])

# ---------------------------------------------------------------- probabilities

def assert_distribution(p, where):
    """Rule 208's distribution test, in ONE place (v61 / P4.7).

    It used to live only at the bottom of probabilities(), which meant it guarded the
    LEDGER path and nothing else -- and run() takes a caller-supplied `probs` dict that
    skips probabilities() entirely. A hand-written {"bear":.25,"base":.50,"bull":.20}
    (0.95, a scenario quietly worth 5% of nothing) ran clean end to end and moved F1 from
    6.1 to 5.6: every probability-weighted object -- both PW legs, the horizon prices,
    the intrinsic leg -- is a weighted SUM, so a short distribution shrinks all of them
    together and nothing looks wrong. Both entry points now run the same three checks."""
    if not isinstance(p, dict) or set(p) != set(SCEN):
        raise ValueError(
            f"rule 208 ({where}): probabilities must be a dict over exactly {list(SCEN)}; "
            f"got {p!r}. Build them with probabilities(moves) or state all three.")
    total = sum(p.values())
    if abs(total - 1.0) > 1e-9 or min(p.values()) < -1e-9:
        raise ValueError(
            f"rule 208 ({where}): probabilities must stay a distribution — {p} sums to "
            f"{total:.4f} with minimum {min(p.values())}. Every PW object is a weighted sum, "
            f"so a short distribution silently shrinks all of them (0.95 measured at F1 "
            f"6.1 -> 5.6). Fix the ledger; do not renormalise a typo.")
    return p


def probabilities(moves):
    """25/50/25 prior + 5pp ledger moves (rule 208). moves: [{"from","to","pp",
    "evidence","source"}]; each move must carry evidence + a dated source."""
    p = dict(PRIOR)
    for m in moves:
        # v64 / P8.8. THE GUARD VALIDATED THE SIGN AND THEN THREW IT AWAY. It read
        # `abs(abs(m["pp"]) - PROB_STEP)`, whose inner abs() deliberately ADMITS pp = -0.05,
        # while the body below applies +PROB_STEP unconditionally — so pp = +0.05 and
        # pp = -0.05 returned the IDENTICAL distribution and a ledger row that encoded its
        # direction in the sign had that direction silently discarded. Structurally the same
        # defect as P4.18, where group_lock's unvalidated "against" moved the weight the other
        # way; the project rated that one SERIOUS. `from`/`to` are the only direction this
        # function honours, so a signed pp is a mis-specification, not a second notation, and
        # it is now refused rather than absorbed. (The message names rule 208 the way every
        # other raise in this module names its rule — plain ValueError is this module's
        # convention; `primitives.SourcingRaise` and its `.code` live in the pipeline package
        # and scripts/ does not import it.)
        if abs(m["pp"] - PROB_STEP) > 1e-9:
            raise ValueError(
                f"rule 208: moves happen in 5pp increments and the increment is UNSIGNED — "
                f"this row states pp = {m['pp']!r}. Direction is carried by 'from' and 'to', "
                f"which is where this move takes its {PROB_STEP:+.2f} from. Until v64 the "
                f"guard read abs(abs(pp) - 0.05), so a negative pp passed and was then applied "
                f"as a POSITIVE step: pp = -0.05 and pp = +0.05 produced the same "
                f"distribution. State pp = {PROB_STEP} and swap 'from' and 'to' to reverse it.")
        if not (m.get("evidence") and m.get("source")):
            raise ValueError("rule 208: every move cites dated evidence")
        p[m["from"]] -= PROB_STEP
        p[m["to"]] += PROB_STEP
    return assert_distribution(p, "probabilities(moves)")

# ---------------------------------------------------------------- rule 40: exits

def exit_multiples(current_mult, warranted, own_trough, eps_cut, full_scale,
                   c, bull_choice=None, bull_named_argument=False, pct75=None):
    """All three exits (rule 40/40c, C18). bull_choice: the leg's bull multiple;
    engine enforces the cap and the C18 ordering clause."""
    # v64 / P8.43. `cap` read `max(pct75 if pct75 is not None else warranted, warranted)`, so
    # an omitted pct75 quietly collapsed the cap onto the warranted multiple — and rule 40's
    # cap is max(75th PERCENTILE, warranted), a strictly wider object. The failure is not a
    # softer test but a FALSE RAISE: on (12.5, 12.0, 8.0, 0.25, 0.40, 1/3, bull_choice=15.0)
    # the substituted cap is 12.0 and the engine refused a legitimate bull with "rule 40: bull
    # exit above max(75th pct, warranted) needs a named structural argument", where the real
    # pct75 of 16.0 makes the cap 16.0 and the same call clean. A leg that trusts the message
    # then invents a structural argument for a multiple that never needed one. The 5-year 75th
    # percentile is a MANDATORY route-scoped object under rule 40c and every shipped fixture
    # supplies it, so an absent one raises — the same reasoning that made divs_window (P4.1)
    # and recognition_share (P4.19) raise.
    if pct75 is None:
        raise ValueError(
            "rule 40c: pct75 is missing. The bull cap is max(5-year 75th percentile of the "
            "own-multiple series, warranted), and until v64 an absent percentile silently "
            "collapsed that cap onto `warranted` — which does not loosen the test, it RAISES "
            "on legitimate bull choices that sit between the two (cap 12.00 against a real "
            "16.00 on the certification fixture). The percentile is a mandatory route-scoped "
            "40c construction with a stated window; pass it. There is no default value for a "
            "measurement that was not taken.")
    bear = bear_exit_multiple(current_mult, warranted, own_trough, eps_cut, full_scale)
    base = current_mult + c * (warranted - current_mult)
    cap = max(pct75, warranted)
    bull = bull_choice if bull_choice is not None else min(cap, max(base, warranted))
    if bull > cap + 1e-9 and not bull_named_argument:
        raise ValueError("rule 40: bull exit above max(75th pct, warranted) needs a named structural argument")
    if bull < base - 1e-9:
        if not bull_named_argument:
            raise ValueError("C18: the cap computes below the base exit (inverted); "
                             "the named-structural-argument escape must govern — set it, with the argument printed")
        bull = max(bull, base)
    return dict(bear=bear, base=base, bull=bull, cap=cap)

# ---------------------------------------------------------------- 209/209a

def adequacy(bear_iv, floor, analogue, mib, price):
    """Two-sided bear adequacy test (209/209a). Returns the outcome and the
    value the bear leg carries forward. Mechanical given the three references;
    the 'one re-run' of a failing bear is judgment and happens upstream — this
    is the test applied to the bear as (re-)submitted."""
    refs = {"floor": floor, "analogue": analogue, "mib": mib}
    # v66 / P9.2. THE THREE REFERENCES WENT STRAIGHT INTO min()/max() WITH NO NUMERIC GUARD,
    # and Python's min/max SILENTLY IGNORE a NaN that is not first and silently RETURN one that
    # is -- so an unmeasurable reference either vanished from the test, leaving the other two
    # to decide the bear rail, or poisoned both bounds, and which of the two happened was
    # decided by the floor/analogue/mib INSERTION ORDER rather than by the data. Measured:
    # bear_iv 78 / floor 60 / mib 65 with the analogue measured at 90 gives outcome=stands,
    # bear 78.00; with the analogue unmeasurable it gave outcome=replaced_shallowest, bear
    # 65.00 -- the bear intrinsic rail moving 16.7% on whether a reference was measurable --
    # and floor=NaN returned bear=NaN under replaced_with='floor', with a full run() then
    # publishing F1 6.0 under rails.note 'bear stands; no rebuild required'. v61/P4.5 made
    # _interp RAISE on a NaN for exactly this reasoning; the function that PICKS the bear rail
    # had no equivalent and now refuses, NAMING the reference that was not measurable.
    for _name, _v in refs.items():
        if (isinstance(_v, bool) or not isinstance(_v, (int, float))
                or not _math.isfinite(_v)):
            raise ValueError(
                f"rule 209 (adequacy): reference {_name!r} = {_v!r} is not a finite number, so "
                f"the two-sided test has no bound to apply. Until v66 min()/max() absorbed it: "
                f"a NaN that was not first VANISHED from the test and the other two references "
                f"decided the bear rail (78.00 -> 65.00 measured, 16.7%), and a NaN that was "
                f"first was RETURNED, so the run carried bear=NaN under "
                f"replaced_with={_name!r}. Rule 209 needs THREE measured references; measure "
                f"this one or report the raise -- an unmeasurable reference is not a "
                f"reference, and it is not the other two either.")
    # v78 / P11.114. THE LOOP ABOVE GUARDED ARGUMENTS TWO THROUGH FOUR AND NOT ARGUMENT ONE:
    # the SUBJECT of the two-sided test -- the locked bear intrinsic -- was consumed unchecked,
    # and a NaN compares False against every one of the three comparisons that follow, so
    # control fell through the `deepest <= bear_iv <= shallowest` band, fell through
    # `bear_iv < deepest`, and landed on the replaced_shallowest arm, where the bear rail was
    # rebuilt at the MOST FAVOURABLE of the three references. Measured on the shipped engine
    # fixture (floor 70.00 / analogue 82.00 / mib 88.00, locked bear 78.00 on the measured
    # input): a bear cell of NaN -- the upstream division by zero P4.5 and P9.2 both name --
    # returned outcome='replaced_shallowest' with bear 88.00, and the run then published F1 7.1
    # against 6.0, 1.1 of F1 and about 0.77 of Investment Opportunity Score, under a rails note
    # asserting a rebuild that was never grounded. Plus and minus infinity take the same two
    # arms. It is P4.5 in reverse: _interp refuses a NaN because scoring it 0.0 would be
    # maximally UNFAVOURABLE, and this one landed on the favourable side, where nothing was
    # watching. It is the same finiteness test as the references get, extended to the one input
    # whose measurement this function exists to defend, and it is checked AFTER them so P9.2's
    # naming of an unmeasurable reference is unchanged wherever both are non-finite.
    if (isinstance(bear_iv, bool) or not isinstance(bear_iv, (int, float))
            or not _math.isfinite(bear_iv)):
        err = ValueError(
            f"rule 209 (adequacy): the locked bear intrinsic bear_iv = {bear_iv!r} is not a "
            f"finite number, so there is nothing for the two-sided test to test. Until v78 the "
            f"finiteness loop covered floor/analogue/mib only and this one fell through all "
            f"three comparisons -- a NaN is False against every one of them -- onto the "
            f"replaced_shallowest arm, which handed the bear rail the SHALLOWEST, i.e. the most "
            f"favourable, of the three references: 88.00 against a locked 78.00 on the shipped "
            f"fixture, F1 7.1 against 6.0. The bear intrinsic comes from the locked blend; a "
            f"NaN here means an upstream cell divided by zero or was never measured. Re-derive "
            f"that cell and re-submit the bear, or report this raise -- rule 209 replaces a "
            f"bear that FAILS the test, and a bear that cannot be compared has not failed it.")
        err.code = "F1-209-BEAR-UNMEASURABLE"   # routable by interventions.Handler
        err.klass = "JUDGMENT"                  # a per-name measurement, never promotable
        raise err
    # v68 / P10.1. WHICH REFERENCE BOUND WAS DECIDED BY DICT INSERTION ORDER, ON A TIE.
    # All three replacement branches below named the binding reference with
    # `max(refs, key=refs.get)` / `min(...)` / `max(below, ...)` over the dict literal above,
    # and Python returns the FIRST extremum in insertion order -- so where two references are
    # EQUAL the winner was floor, then analogue, then mib, a precedence stated nowhere.
    # SKILL.md:1023-1027 says only "replace with the shallowest reference and NAME WHICH ONE
    # BOUND"; on a tie there is no single shallowest and the rule's own demand is unanswerable.
    # The name is not decoration: run() reads `replaced_with` to set
    # `value_object = replaced_with in ('floor','mib')`, which decides whether the bear HORIZON
    # rail is ADDITIONALLY capped at the drawdown analogue -- 60% of E. Measured on the $100
    # fixture with bear_horizon_override = 95.0 and analogue == mib == 74.00: the tie gave
    # replaced_with='analogue', hp_bear 95.0000, pw6 0.187083, F1 7.0, uncapped; nudging mib
    # 1e-7 higher gave replaced_with='mib', hp_bear 74.0000, pw6 0.134583, F1 6.5, capped.
    # Half a point of F1 -- 0.35 of the Investment Opportunity Score -- and a 22% move in the
    # bear rail, decided by 'analogue' sitting before 'mib' in a dict literal. The
    # replaced_deepest branch carries the identical swing on the identical tie (floor/analogue
    # tied at 74.00 gave 'floor' -> capped -> F1 6.5, analogue/mib tied at 74.00 gave
    # 'analogue' -> uncapped -> F1 7.0), and the 209a(ii) backstop names its reference the same
    # way, so all three sites are guarded here rather than only the one the register measured.
    # Inventing a tie-break would be deciding something section 5 reserves to the rulebook, and
    # references are stated to 2dp in inputs.json so the tie is reachable. It REFUSES, naming
    # the tied references and the value they share. This fires even where both tied names are
    # value objects (floor/mib) and the cap outcome would coincide: the run PUBLISHES the name,
    # and "name which one bound and why" has no answer when two references bound equally.
    def _bound(candidates, extremum, which):
        tied = sorted(n for n, v in candidates.items() if v == extremum)
        if len(tied) > 1:
            err = ValueError(
                f"rule 209 (adequacy): the {which} reference is a TIE -- {' and '.join(tied)} "
                f"both sit at {extremum:.4f} -- so there is no single reference to name, and "
                f"SKILL.md:1023-1027 requires the replacement to NAME WHICH ONE BOUND. Until "
                f"v68 the winner was the first one in the floor/analogue/mib dict literal, "
                f"which is a precedence stated nowhere: run() reads that name to decide "
                f"value_object = replaced_with in ('floor','mib'), i.e. whether the bear "
                f"HORIZON rail is additionally capped at the drawdown analogue (60% of E). "
                f"Measured with analogue == mib == 74.00: 'analogue' left the rail at 95.0000 "
                f"(pw6 0.187083, F1 7.0) and 'mib' capped it to 74.0000 (pw6 0.134583, F1 "
                f"6.5). Re-measure the tied references so one of them binds, or state which "
                f"construction governs and re-run adequacy on that reference -- the engine "
                f"will not pick one, because no rule says which.")
            err.code = "F1-209-REFERENCE-TIE"      # routable by interventions.Handler
            err.klass = "JUDGMENT"                 # a per-name measurement, never promotable
            raise err
        return tied[0]

    deepest = min(refs.values())
    shallowest = max(refs.values())
    if deepest - 1e-9 <= bear_iv <= shallowest + 1e-9:
        return dict(outcome="stands", bear=bear_iv, deepest=deepest,
                    shallowest=shallowest, refs=refs, replaced_with=None)
    if bear_iv < deepest:
        target_name = _bound(refs, deepest, "DEEPEST")
        return dict(outcome="replaced_deepest", bear=deepest, deepest=deepest,
                    shallowest=shallowest, refs=refs, replaced_with=target_name)
    # bear above the shallowest reference
    if shallowest >= price:  # backstop: shallowest reference below price
        below = {k: v for k, v in refs.items() if v < price}
        if not below:
            return dict(outcome="n_m", bear=None, deepest=deepest,
                        shallowest=shallowest, refs=refs, replaced_with=None)
        # SHALLOWEST reference below price (209a-ii)
        k = _bound(below, max(below.values()), "SHALLOWEST-BELOW-PRICE (209a(ii) backstop)")
        return dict(outcome="replaced_backstop", bear=below[k], deepest=deepest,
                    shallowest=shallowest, refs=refs, replaced_with=k)
    k = _bound(refs, shallowest, "SHALLOWEST")
    return dict(outcome="replaced_shallowest", bear=shallowest, deepest=deepest,
                shallowest=shallowest, refs=refs, replaced_with=k)

# ---------------------------------------------------------------- F1 core

def _floor_pinned(x, table):
    return x <= table[0][0] + 1e-12


def f1_block(price, locked, hp_prices, divs, probs, cap_bound=False):
    """PW legs, subscores, asymmetry with 209a(iii) n/m redistribution, cap and
    floor handling. hp_prices: horizon prices EXCLUDING dividends; divs added
    here once. Returns every printable object, raw PW values included so the
    F7 / F7-floor prints can never go dark."""
    pw6 = sum(probs[k] * (hp_prices[k] + divs - price) / price for k in SCEN)
    pwiv = sum(probs[k] * locked[k] for k in SCEN)
    pwiv_ret = pwiv / price - 1
    hold_s = _interp(pw6, T_HOLD)
    int_s = _interp(pwiv_ret, T_INT)
    # v37 / rule 209b (C2, entry #13). The branch test used to be
    # `bear < price < bull`, which sent BOTH out-of-range sides to n/m. Combined with a
    # T_ASYM that bottomed out at 0 beneath ratio 0.5, that made F1 discontinuous and
    # NON-MONOTONE in the locked bull: a bull just above price scored 0 at a 15% weight,
    # while a bull just below it went n/m and recovered E / 0.85 (POOL: $188.16 -> 3.0,
    # $187.20 -> 3.5). The sides are now split by CASE, not by "out of range":
    #   price <= bear  -> n/m + redistribution. Favourable AND unmeasurable; 209a(iii).
    #   price >  bear  -> defined. The ratio goes negative at and above the bull and
    #                     T_ASYM (continuous through the origin) floors it at 0.
    if price > locked["bear"]:
        ratio = (locked["bull"] - price) / (price - locked["bear"])
        asym_s = _interp(ratio, T_ASYM)
        e = E_HOLD * hold_s + E_INT * int_s + E_ASYM * asym_s
        asym = dict(status="defined", ratio=ratio, subscore=asym_s,
                    above_bull=price >= locked["bull"])
    else:
        e = E_HOLD_NM * hold_s + E_INT_NM * int_s     # 209a(iii); zero-leg prohibited
        asym = dict(status="n/m", ratio=None, subscore=None,
                    weights=(round(E_HOLD_NM, 4), round(E_INT_NM, 4)))
    f1 = min(e, E_CAP) if cap_bound else e
    return dict(pw6=pw6, pwiv=pwiv, pwiv_ret=pwiv_ret,
                hold_subscore=hold_s, int_subscore=int_s, asym=asym,
                e_uncapped=e, f1=round(f1, 1), cap_bound=cap_bound,
                floor_pinned=dict(hold=_floor_pinned(pw6, T_HOLD),
                                  int=_floor_pinned(pwiv_ret, T_INT)),
                floor_manufactured=_floor_pinned(pw6, T_HOLD) and _floor_pinned(pwiv_ret, T_INT))

# ---------------------------------------------------------------- reverse rate

def _bisect_rate(f, a, b, tol, what):
    """Shared bisection for both reverse-rate solves, so the blend solve and the diagnostic
    cannot drift apart in their bracketing or their tolerance (v64/P8.78)."""
    fa, fb = f(a), f(b)
    # v66 / P9.4 (a). THE BRACKET GUARD BELOW READ `if fa * fb > 0` AND `nan > 0` IS FALSE, so
    # an interval whose endpoints could not even be evaluated PASSED the not-bracketed test and
    # the bisection ran on it. solve_reverse_rate's own docstring contemplates a blend cell
    # "that cannot take a rate -- a FLOAT" and nothing checked that float was finite. Measured
    # with one of the four locked method cells arriving as NaN: r_star came back 59.99999...%,
    # the scan CEILING rather than a root, delta_r = +50.30pp, and the returned basis string
    # asserted it had been solved on the locked blend -- only blend_at_r_star = NaN betrayed
    # it, and that is a diagnostic field. The market-implied bear derived from that delta_r is
    # one of adequacy()'s three references (P9.2 is the same failure at the other end). An
    # endpoint that is not a finite number is refused, naming which end.
    for _end, _r, _fx in (("low", a, fa), ("high", b, fb)):
        if not _math.isfinite(_fx):
            raise ValueError(
                f"reverse rate: the {_end} end of the bracket for {what} evaluates to {_fx!r} "
                f"at r = {_r:.4%}, which is not a finite number, so the interval cannot be "
                f"shown to be bracketed at all. Until v66 the guard was `fa * fb > 0` and "
                f"`nan > 0` is False, so this passed and the bisection returned the scan "
                f"CEILING as a root (59.9999...%, delta_r +50.30pp measured) under a basis "
                f"line stating it had been solved on the locked blend. Check the cells: a "
                f"non-rate-bearing cell entering the blend as a non-finite float does this.")
    if fa * fb > 0:
        raise ValueError(
            f"reverse rate not bracketed in [{a:.4%}, {b:.4%}] for {what}: the value is "
            f"{fa + 0:+.4f} at the low end and {fb + 0:+.4f} at the high end, both the same "
            f"sign, so no rate in the interval prices at the target. Widen the interval or "
            f"check the price and the cells; a bisection cannot be run on this bracket.")
    for _ in range(200):
        m = (a + b) / 2
        fm = f(m)
        if abs(fm) < tol:
            return m
        if fa * fm <= 0:
            b, fb = m, fm
        else:
            a, fa = m, fm
    # v66 / P9.4 (b). THIS LINE USED TO BE `return (a + b) / 2`, UNCONDITIONALLY: 200 halvings
    # that never met `tol` returned a rate anyway, and the returned rate is indistinguishable
    # from a solved one -- solve_reverse_rate stamps the same basis string on it either way and
    # publishes delta_r from it. 200 bisections of [0.5%, 60%] leave an interval of order
    # 1e-60, so a midpoint that still misses tol means there is no root here, not that more
    # iterations were needed; the only honest answer is a refusal. It now raises with the
    # residual it actually reached, so the caller can see whether the target or the cells are
    # wrong rather than being handed a number the solve did not find.
    raise ValueError(
        f"reverse rate did not converge for {what}: after 200 bisections the interval is "
        f"[{a:.6%}, {b:.6%}] and |f| is still {abs(fm):.6g} against tol {tol:g}, so no rate in "
        f"the bracket prices at the target. Until v66 this returned the midpoint "
        f"{(a + b) / 2:.4%} anyway, under the same basis string a solved rate carries. Check "
        f"the price and the blend cells; a discontinuous or non-finite cell does this.")


def solve_reverse_rate(inp, scen_base, price, blend=None, lo=0.005, hi=0.60, tol=1e-6):
    """Rule 209's reverse rate, SOLVED ON THE LOCKED BLEND (SKILL.md:1029).

    *** v64 / P8.78 — THIS BISECTED ON ONE DCF CELL AND CALLED THE ANSWER "the MIB's rate". ***
    SKILL.md:1029 settles the question in terms: "`solve_reverse_rate` is a single-DCF
    bisection and the locked base is a 55/45 or 60/40 blend of four cells, two of them
    non-DCF — so 'the rate at which the locked base equals the price' had no executable
    meaning ... **The rule: solve on the blend.**" The POOL legs split on exactly this and
    landed 9.7% apart on a rule-209 reference. The shipped function did the half the rule
    names as the DIAGNOSTIC and its docstring asserted that half IS the MIB's rate. Measured
    on a 60/40 blend of dcf() and residual_income() over one Inputs(r=0.09, g=0.02,
    shares=100, book0=400): the single-cell solve returns r* = 11.6031% where the mandated
    blend solve returns 9.1463% — 245.7bp — and the bear leg re-run at the two rates is a
    rule-209 adequacy reference apart. Nothing in the package computed the blend solve, so a
    leg had to hand-derive it, which 217(ii)/(iii) prohibits outright.

    All three quantities the rule requires printed are returned, so none of them is
    hand-derived: r*, the single-DCF r* beside it as a diagnostic, and the Δr applied.

    blend: THE LOCKED BLEND, as [(weight, cell), ...] summing to weight 1.0, where `cell` is
           either a CALLABLE f(r) -> per-share value (a rate-bearing cell) or a FLOAT (a cell
           that cannot take a rate — rule 209: "hold that cell's operating legs fixed").
           A rate-bearing cell built on a different base rate applies the SAME Δr in its own
           closure, e.g. `lambda r: dcf(inp_fcff, s, r=r - inp.r + wacc0)`.
           It is REQUIRED. There is no single-cell fallback: the fallback WAS the defect.
    scen_base / inp: the owner-earnings DCF cell, used for the named diagnostic and for the
           basis of Δr (Δr is measured from `inp.r`, the rate the run locked).
    """
    if blend is None:
        raise ValueError(
            "solve_reverse_rate(): `blend` is required. Rule 209 (SKILL.md:1029) solves the "
            "reverse rate ON THE LOCKED BLEND — 'the rate at which the locked base equals the "
            "price' has no executable meaning against one cell of a four-cell blend, and until "
            "v64 this function bisected the owner-earnings DCF alone and returned that as the "
            "MIB's rate (11.6031% against the blend's 9.1463% on the certification fixture, "
            "245.7bp, a rule-209 adequacy reference apart). Pass the blend as "
            "[(weight, cell), ...]: a callable f(r) for each rate-bearing cell, a float for "
            "each cell whose operating legs are held fixed. The single-DCF answer comes back "
            "in `r_star_single_dcf` as the diagnostic the rule names it.")
    blend = list(blend)
    wsum = sum(w for w, _ in blend)
    if abs(wsum - 1.0) > 1e-9:
        raise ValueError(
            f"solve_reverse_rate(): the blend weights sum to {wsum:.6f}, not 1.0. The locked "
            f"base is a weighted MEAN of its cells (rule 213's 50/50-to-60/40 ladder), so a "
            f"weight set that does not sum to 1 prices a different object than the run locked. "
            f"State every cell, including any cell weighted zero.")
    if not any(callable(cell) for _, cell in blend):
        raise ValueError(
            "solve_reverse_rate(): no cell in the blend is rate-bearing (every entry is a "
            "fixed value), so there is no rate to solve for. Rule 209 shifts EVERY "
            "rate-bearing cell by the same Δr; a blend with none of them cannot be inverted.")
    # r must sit above terminal g or the perpetuity flips sign
    a, b = max(lo, inp.g + 0.005), hi
    blended = lambda r: sum(w * (cell(r) if callable(cell) else cell) for w, cell in blend)
    r_star = _bisect_rate(lambda r: blended(r) - price, a, b, tol, "the locked blend")
    # The DIAGNOSTIC the rule names, printed beside r* — not the answer, and no longer
    # described as one.
    r_single = _bisect_rate(lambda r: dcf(inp, scen_base, r=r)["ps"] - price, a, b, tol,
                            "the owner-earnings DCF cell (diagnostic)")
    return dict(r_star=r_star,
                r_star_single_dcf=r_single,
                delta_r=r_star - inp.r,
                delta_r_vs_single=r_star - r_single,
                blend_base_at_locked_r=blended(inp.r),
                blend_at_r_star=blended(r_star),
                price=price,
                basis="rule 209 / SKILL.md:1029 — solved on the LOCKED BLEND; "
                      "r_star_single_dcf is the single-DCF diagnostic, never the MIB's rate")

# ---------------------------------------------------------------- run + sensitivities

def run(i):
    """The full downstream chain from one INPUTS dict (schema in the module
    docstring). Sensitivities re-run this same function with one input swapped —
    never a hand-scaled shortcut."""
    # v66 / P9.8. THE RULE-213 STEP LIST WAS READ AS `i.get("weight_steps", [])` ON A DECLARED
    # SCHEMA INPUT (line 36), so an inputs dict that LOST the key locked 50/50 and returned
    # `defects: []` -- an output stating that the run cited no closed-list defect, which is a
    # claim about the analysis and not the absence of a key. Measured on one step against G2
    # over cells 80/125/170 vs 70/105/138: present gives weights (0.55, 0.45), locked base
    # 116.0000, F1 5.6 and defects ['year-1 not tied to guided cash figures']; OMITTED gave
    # (0.50, 0.50), locked base 115.0000, F1 5.5, defects [] and no raise -- 0.1 of F1 at one
    # step and roughly double at the 60/40 cap, with the rule-213 evidence receipt silently
    # reading empty. A run that cites no defect states [] explicitly, exactly the way P4.1's
    # divs_window states a zero dividend as 0.0.
    if "weight_steps" not in i:
        raise ValueError(
            "weight_steps is missing: rule 213's step list is a declared INPUTS key and it is "
            "also the run's evidence receipt -- `defects` is built from it. Until v66 an "
            "absent key was read as [], which locks the weights at 50/50 AND publishes "
            "`defects: []`, i.e. states that the run cited nothing where in fact the key was "
            "lost (F1 5.5 against the cited run's 5.6 on the measured fixture). Pass "
            "weight_steps=[] where the run cites no closed-list defect.")
    lock = group_lock(i["g1_cells"], i["g2_cells"], i["weight_steps"])
    locked = lock["locked"]
    # v66 / P9.1. RUN() FABRICATED THE 25/50/25 PRIOR WHEN THE INPUTS STATED NO PROBABILITIES
    # AT ALL. Both keys were read with .get -- `probs` is a declared schema input (line 34) and
    # `moves` is not in the schema -- so an inputs dict carrying NEITHER fell through to
    # probabilities([]), which returns dict(PRIOR): a full, valid-looking distribution that
    # P4.7's assert_distribution then passes, because a fabricated prior IS a distribution.
    # Measured on the shipped test fixture: the run's own ledger probs 0.35/0.50/0.15 give
    # F1 4.8 and pw6 -1.8776%; with the probs key simply omitted the same inputs gave F1 6.0
    # and pw6 +7.8255% with no raise -- 1.2 of F1, 0.84 of the Investment Opportunity Score,
    # and pw6 CROSSING ZERO. A run whose ledger moved nothing states moves=[] and puts the
    # prior on the record as a statement; an absent key is not that statement. Same shape as
    # the recognition_share raise in sensitivities() below.
    if i.get("probs") is None and i.get("moves") is None:
        raise ValueError(
            "rule 208: the inputs state neither `probs` nor `moves`, so there is no stated "
            "distribution to score. Until v66 both keys were .get and the chain was computed "
            "on probabilities([]) -- the 25/50/25 PRIOR, fabricated (F1 6.0 / pw6 +7.83% "
            "against the same fixture's own ledger 4.8 / -1.88%, pw6 crossing zero). Pass "
            "`probs` = the three stated probabilities, or `moves` = the rule-208 ledger, "
            "which is [] where the ledger moved nothing -- that states the prior instead of "
            "leaving it to be assumed.")
    # v61 / P4.7. This line used to read `i["probs"] if isinstance(i.get("probs"), dict)
    # else probabilities(...)`: a caller-supplied dict went straight through, so rule 208's
    # own distribution test -- which lives at the bottom of probabilities() -- was applied
    # to the ledger path ONLY. It is now applied to both, through the same function.
    probs = (assert_distribution(i["probs"], "probs supplied directly to run()")
             if i.get("probs") is not None else probabilities(i["moves"]))
    warranted = locked["base"] / i["ntm_today"]["base"]
    ex = exit_multiples(i["current_mult"], warranted, i["own_trough"],
                        i["eps_cut"], i["full_scale"], i.get("c", C_DEFAULT),
                        bull_choice=i.get("bull_choice"),
                        bull_named_argument=i.get("bull_named_argument", False),
                        # v64 / P8.43: `i.get("pct75")` handed exit_multiples a None it then
                        # substituted `warranted` for. The key is required; it raises here.
                        pct75=i["pct75"])
    bear_submitted = i.get("bear_iv_override", locked["bear"])
    adq = adequacy(bear_submitted, i["references"]["floor"],
                   i["references"]["analogue"], i["references"]["mib"], i["price"])
    # --- RULE 209 BACKSTOP: the n/m outcome, handled. ------------------------------------
    # v61 / P4.6. Both guards below used to read `outcome != "stands" AND bear is not None`,
    # and the n_m outcome is the ONE outcome that sets bear=None -- so it fell through BOTH:
    # locked_eff kept the bear the adequacy test had just REJECTED, it was scored, and
    # rails.note printed "bear stands; no rebuild required" over the top of it. Reachable on
    # any name whose price sits below all three references (the cheap-stock case), which is
    # not an exotic input. Rule 209's backstop says what to do and it is not this: "print the
    # bear as n/m, state that the model located no downside anywhere, and DO NOT COMPUTE THE
    # HOLDING-PERIOD LEG" -- 60% of E, 70.6% under 209a(iii) redistribution. There is no
    # admissible score left to return, so the engine refuses, the same way the BOTH RAILS
    # branch below refuses to score one rail rebuilt and one not.
    if adq["outcome"] == "n_m":
        raise ValueError(
            f"rule 209 backstop: the bear adequacy test returned n/m. The submitted bear "
            f"({bear_submitted:.4f}) sits above every reference {adq['refs']} and NO reference "
            f"sits below the price {i['price']:.4f}, so there is no "
            f"admissible replacement to carry forward. The rule requires the bear to print as "
            f"`n/m`, the memo to state that the model located no downside anywhere, and the "
            f"HOLDING-PERIOD LEG NOT to be computed -- so there is no F1 for run() to return. "
            f"Re-run the bear once (rule 209; judgment, upstream) and resubmit, or deliver the "
            f"run with the bear as n/m and no holding-period leg. Until v61 this branch was "
            f"skipped and the engine scored the rejected bear under the note 'bear stands'.")
    # Every remaining non-"stands" outcome carries a replacement value, so the guards no
    # longer need the `bear is not None` clause that was hiding n_m.
    locked_eff = dict(locked)
    if adq["outcome"] != "stands":
        locked_eff["bear"] = adq["bear"]
    # v37 / C8: the mandatory market-implied-bear sensitivity substitutes unconditionally.
    # Only sensitivities() sets this; a run's own scored chain never does.
    if i.get("_force_bear") is not None:
        locked_eff["bear"] = i["_force_bear"]
    # RULE 73 HORIZON PRICE — and why there is no net-buyback term on this line (v61/P4.24).
    # `valuation_model.horizon_price` was REMOVED in v61; it was called from nowhere and it
    # multiplied by (1 + buyback_yield) and added `distributions`, and it LOOKED like the
    # term this line drops. It is not. `ntm_horizon` is a PER-SHARE metric measured FROM THE
    # HORIZON DATE (the INPUTS schema at the top of this file; rule 207b's equity bridge is
    # price / per-share metric; SKILL.md:848's "adjusted for expected share-count change"),
    # so the horizon share count -- and with it any buyback -- is already inside the metric,
    # and multiplying by (1 + buyback_yield) would charge it TWICE. Distributions are added
    # exactly once, in f1_block, whose docstring owns that step. The dead helper is deleted
    # rather than wired in; the WDC control values (ntm_horizon base 17.06 against ntm_today
    # 16.84 -- a per-share NTM EPS roll) are the numbers this reading is checked against.
    hp = {k: i["ntm_horizon"][k] * ex[k] for k in SCEN}
    # --- RULE 209 "BOTH RAILS", the other half. ------------------------------------
    # The rule: "the scenario is rebuilt at whatever produced the binding reference and
    # BOTH the bear intrinsic value and the bear horizon price fall out of that rebuild.
    # Where the binding reference is a VALUE rather than a price (the structural floor),
    # the bear horizon price is ADDITIONALLY CAPPED at the drawdown analogue."
    # Until v39 this function replaced the intrinsic rail and left the horizon rail
    # untouched, silently scoring one rail rebuilt and one not — and the holding-period
    # leg the horizon rail feeds is 60% of E, the LARGER channel. BOTH legs of the MUSA
    # acceptance pair found this independently and neither could act on it.
    #
    # v64 / P8.38. THE VALUE-OBJECT BRANCH APPLIED THE CAP AND SKIPPED THE REBUILD, AND
    # rails STAMPED `rebuilt: True` OVER IT. The rule has two clauses and this branch
    # implemented only the second: "the scenario is rebuilt at whatever produced the binding
    # reference and BOTH the bear intrinsic value and the bear horizon price fall out of that
    # rebuild" — THEN, "where the binding reference is a value ... the bear horizon price is
    # ADDITIONALLY capped at the drawdown analogue." ADDITIONALLY. The old code read
    # `elif replaced_with in ("floor", "mib"): hp["bear"] = min(hp["bear"], analogue)`, so on
    # a floor-bound run whose analogue sits above the unrebuilt horizon rail the min() is a
    # NO-OP and the horizon rail simply never moved while the intrinsic rail did. Measured on
    # the engine's own $100 fixture with references floor 85 / analogue 90 / mib 95: intrinsic
    # 78.00 -> 85.00, bear horizon 51.4688 -> 51.4688 (min(51.4688, 90.0)), rails
    # `rebuilt: True`, pw6 0.07826 and F1 6.3 — against the rebuild's 51.4688 x 85/78 = 56.0684,
    # pw6 0.08980 and F1 6.5. 0.2 of F1, systematically DOWNWARD, on the leg that is 60% of E,
    # and the flag said the rebuild had happened. The else branch below already refused to
    # score a price-object replacement without the rebuild; there is no reading of the rule on
    # which a VALUE object needs less. Both branches now demand it, and a rebuild that was not
    # supplied RAISES rather than being silently skipped under a flag claiming otherwise.
    rails = {"rebuilt": False, "note": "bear stands; no rebuild required"}
    if adq["outcome"] != "stands":          # v61/P4.6: `and adq["bear"] is not None` removed
        supplied = i.get("bear_horizon_override")
        value_object = adq.get("replaced_with") in ("floor", "mib")
        if supplied is None:
            raise ValueError(
                f"rule 209 BOTH RAILS: adequacy replaced the bear intrinsic rail with the "
                f"{adq.get('replaced_with')} "
                f"(a {'VALUE' if value_object else 'PRICE'} object), so the scenario is rebuilt "
                f"at whatever produced that reference and the bear HORIZON price falls out of "
                f"the same rebuild. It was not supplied, and the engine will not score one rail "
                f"rebuilt and one not — the horizon rail feeds 60% of E (70.6% under 209a(iii)). "
                f"Until v64 the floor/mib branch skipped the rebuild, applied only the "
                f"drawdown-analogue cap — a no-op wherever the analogue sits above the unrebuilt "
                f"rail — and stamped rails.rebuilt=True over it, worth 0.2 of F1 downward. "
                f"Supply `bear_horizon_override` = the bear horizon price from the rebuilt "
                f"scenario, or state why the rebuild leaves it unchanged and pass it explicitly.")
        hp["bear"] = float(supplied)
        rails = {"rebuilt": True, "replaced_with": adq.get("replaced_with"),
                 "note": f"caller supplied a rebuilt bear horizon rail {float(supplied):.4f}"}
        if value_object:
            # The ADDITIONAL cap, applied ON TOP OF the rebuild and never instead of it.
            cap = i["references"]["analogue"]
            before = hp["bear"]
            hp["bear"] = min(hp["bear"], cap)
            rails.update(capped_at_analogue=cap, before_cap=before,
                         note=f"binding reference {adq['replaced_with']} is a VALUE object — "
                              f"bear horizon REBUILT at {before:.4f} and then additionally "
                              f"capped at the drawdown analogue {cap:.4f} -> {hp['bear']:.4f}")
    # ------------------------------------------------------------------------------
    # v61 / P4.1. This read `i.get("divs_window", 0.0)`. `divs_window` is a REQUIRED input in
    # this module's own schema (line 33), and the leg it feeds is the holding-period return --
    # 60% of E, the largest channel in the score. A run that simply omitted the key was scored
    # as a stock that pays nothing, with no error and nothing in the output to show it:
    # omitting it against divs_window=2.50 on a $100 stock moves F1 6.4 -> 6.1. A zero
    # dividend is a FACT about a company and it is stated as 0.0; it is not the absence of the
    # input. This is now a KeyError exactly like `price`, which was never optional either.
    core = f1_block(i["price"], locked_eff, hp, i["divs_window"],
                    probs, cap_bound=i.get("cap_bound", False))
    out = dict(lock=lock, probs=probs, warranted=warranted, exits=ex,
               adequacy=adq, horizon_prices=hp, core=core, locked=locked_eff, rails=rails)
    if i.get("with_sensitivities", True):
        out["sensitivities"] = sensitivities(i, warranted)
    return out


def sensitivities(i, warranted=None):
    """The mandatory suite (F7 + F7-floor prints guaranteed by construction):
    c ladder (+ c = 0 where recognition > 2/3), market-implied bear, rule-213
    weights at 50/50 and the 60/40 cap, the beta band, and the GROWTH-PATH rows
    — the score at the bear and bull acceleration paths. Each row is a full
    re-run of run().

    v70 / P11.32: the growth-path rows did not exist. SKILL.md:1001 makes all
    THREE prints mandatory on every run — "the beta band, the c sensitivity at
    1/6, 1/3, 1/2, and (new in v33) a growth-path sensitivity: the score at the
    bear and bull acceleration paths, printed the same way" — and memo.md:178
    restates it. The token `growth` did not occur in this file at all, and no
    INPUTS key carried a growth path, so a leg had two options and both are
    defects: omit a mandatory print, or hand-derive an engine-owned quantity,
    which 217(iii) makes "a defect of the same class as restating a constant"."""
    rows = {}
    base_i = dict(i, with_sensitivities=False)
    _srow = lambda r: dict(f1=r["core"]["f1"], pw6=r["core"]["pw6"],
                           pwiv_ret=r["core"]["pwiv_ret"])
    # v61 / P4.19. This read `i.get("recognition_share", 0) > 2/3`, so a run that omitted the
    # key took the default 0, failed the test and DROPPED the mandatory c = 0 row -- silently,
    # and in exactly the direction that removes a sensitivity rather than adding one. The key
    # is a rule-205 judgment output and belongs in every inputs.json; C20 made the sibling
    # band_locked_cells raise for precisely this reasoning, and the reasoning does not stop at
    # one key. A run with no recognised share states 0.0; it does not stay silent.
    if "recognition_share" not in i:
        raise ValueError(
            "recognition_share is missing: the c = 0 sensitivity row is CONDITIONAL on it "
            "(> 2/3 prints the row), so an absent key silently decides a MANDATORY print. "
            "Pass it explicitly -- 0.0 where the run's recognition test found no recognised "
            "share. Pass with_sensitivities=False for a deliberate sub-run.")
    # v70 / P11.5. THIS LINE RESTATED constants.C_LADDER'S RUNGS AS THE LITERAL [1/6, 1/3, 1/2],
    # and the c = 0 rung and its two-thirds trigger as the literals 0.0 and 2/3, in the one
    # module whose header contract (constants.py:27-30) is "the script imports it; neither
    # restates the digits". C_LADDER was imported by nothing at all, which is why its SHAPE had
    # been wrong since it was declared — it carried 0.0 as an unconditional fourth rung where
    # SKILL.md:922 makes that rung conditional — with no number moving to show it. The tuple now
    # has the rule's shape and this line reads it, so the ladder is stated once.
    ladder = list(C_LADDER) + ([C_ZERO_RUNG]
                               if i["recognition_share"] > C_ZERO_RECOGNITION_MIN else [])
    for c in ladder:
        r = run(dict(base_i, c=c))
        rows[f"c={c:.3f}"] = dict(f1=r["core"]["f1"], pw6=r["core"]["pw6"], pwiv_ret=r["core"]["pwiv_ret"])
    # v37 / C8 (entry #13). This row used to pass the MIB through `bear_iv_override`, which
    # run() applies ONLY when the adequacy test FAILS -- so on every name whose bear stands
    # (the normal case) the mandatory "score at the market-implied bear, whether or not it
    # bound" print silently returned the BASE row. Both POOL legs found it independently and
    # both printed the number twice. The row now substitutes the MIB into the bear cells
    # unconditionally, which is what rule 209 asks for.
    mib = i["references"]["mib"]
    r = run(dict(base_i, bear_iv_override=mib, _force_bear=mib))
    rows["market_implied_bear"] = dict(f1=r["core"]["f1"], pw6=r["core"]["pw6"],
                                       pwiv_ret=r["core"]["pwiv_ret"], bear_used=mib)
    # v61 / P4.4. THE "WEIGHTS AT THE 60/40 CAP" ROW WAS NOT AT THE CAP.
    # It was built as `i.get("weight_steps", []) + [one more step] if i.get("weight_steps")
    # else []`, and the conditional governs the WHOLE expression -- so a run carrying no
    # weight steps (the normal case: 213 steps need a cited closed-list defect, and most runs
    # cite none) computed the cap row from `[]`, i.e. it re-ran 50/50 and printed it twice
    # under two labels. The mandatory disclosure of what the maximum admissible tilt does to
    # the score was, on those runs, a copy of the row above it. At the other end the same
    # expression appended a THIRD step to a run already at the cap, group_lock correctly
    # refused it, and the except-branch printed "beyond 60/40 cap -- not computable" for the
    # one point the row exists to show. Both failures come from deriving the cap row from the
    # run's own ladder instead of from the cap.
    # The row is now built from an EXPLICIT ladder to the cap: GROUP_W_START -> GROUP_W_CAP is
    # exactly two GROUP_W_STEP increments, so two steps in one direction land on 60/40 from
    # any run, at the cap or not. Both ends print, because a run with no cited defect has no
    # evidenced direction and picking one silently is the defect class this file exists for;
    # a run WITH steps sees its own direction marked. group_lock can no longer raise on these
    # ladders, so the try/except that swallowed ValueError is gone with it -- an exception
    # here is now a real failure and propagates instead of printing a note.
    _n_to_cap = int(round((GROUP_W_CAP[0] - GROUP_W_START[0]) / GROUP_W_STEP))     # 2 steps
    # v66 / P9.8, the second site. `i.get("weight_steps", [])` here decides `is_run_direction`,
    # the flag that tells a reader which of the two cap rows is the run's OWN tilt, and a lost
    # key silently marked BOTH rows as not the run's direction -- the same absent-key-reads-as-
    # no-steps failure that run() published as `defects: []`. sensitivities() is also called
    # directly (the C20 control below, and pipeline/test_engine.py), so the guard is stated
    # here as well and not left to the caller.
    if "weight_steps" not in i:
        raise ValueError(
            "weight_steps is missing: rule 213's step list is a declared INPUTS key, and the "
            "cap rows below mark which direction is the RUN's own from it. Until v66 an "
            "absent key was read as [] here and in run(), which locks 50/50 and publishes "
            "`defects: []` as though the run had cited nothing. Pass weight_steps=[] where "
            "the run cites no closed-list defect.")
    _own = {s["against"] for s in i["weight_steps"]}
    rows["weights_50_50"] = dict(_srow(run(dict(base_i, weight_steps=[]))), weights=(0.50, 0.50))
    for _against in ("G1", "G2"):
        _ladder = [dict(against=_against,
                        defect=f"rule 213 mandatory sensitivity print — weights at the "
                               f"60/40 cap against {_against} (step {_s + 1} of {_n_to_cap})")
                   for _s in range(_n_to_cap)]
        _r = run(dict(base_i, weight_steps=_ladder))
        rows[f"weights_cap_against_{_against}"] = dict(
            _srow(_r), weights=_r["lock"]["weights"], against=_against,
            is_run_direction=(_own == {_against}))
    # v37 / C20 (entry #13). This used to be `(i.get("band_locked_cells") or {}).items()`,
    # so a run that simply omitted the key got NO beta-band rows and no error -- one POOL leg
    # supplied them and the other produced its band OUTSIDE the engine, which under 217(ii)
    # is an engine-owned quantity. A mandatory sensitivity must not be optional: raise, the
    # same way exit_targets() raises on a stale others_contrib.
    band = i.get("band_locked_cells")
    if not band:
        raise ValueError(
            "band_locked_cells is missing: the beta-band sensitivity is MANDATORY and is "
            "engine-owned (rule 217(ii)). Re-lock the method cells at each band end and pass "
            "them as {'lo_<b>': {'g1':…,'g2':…}, 'hi_<b>': {…}}. Pass "
            "with_sensitivities=False for a deliberate sub-run.")
    for end, cells in band.items():
        r = run(dict(base_i, g1_cells=cells["g1"], g2_cells=cells["g2"]))
        rows[f"beta_{end}"] = dict(f1=r["core"]["f1"], pw6=r["core"]["pw6"], pwiv_ret=r["core"]["pwiv_ret"])
    # v70 / P11.32. THE THIRD MANDATORY SENSITIVITY PRINT DID NOT EXIST. SKILL.md:1001 and
    # memo.md:178 make three prints mandatory on EVERY run — the beta band, the c ladder, and
    # "a growth-path sensitivity: the score at the bear and bull acceleration paths, printed the
    # same way" — and SKILL.md:99 (217(ii)/(iii)) makes the entire mandatory suite engine-owned,
    # so hand-deriving the missing one is a defect of the same class as restating a constant.
    # This function emitted the c ladder, the MIB row, three weight rows and the two band rows
    # and stopped; `growth` did not occur in this file at all. It bites exactly where rule F7
    # says it matters: re-running the shipped fixture with cap_bound=True collapses four of the
    # ten emitted rows onto the cap (c=0.500 6.2->6.0, market_implied_bear 6.4->6.0,
    # weights_cap_against_G2 6.1->6.0, beta_lo_0.95 6.8->6.0), which is F7's own pathology, and
    # the one row memo.md:178 names as the escape — "the bear growth path is the one sensitivity
    # that escapes the cap; name it" — was the row that did not exist.
    # Built exactly the way the band rows above are: the group cells RE-LOCKED on each
    # acceleration path, and the chain re-run on them. An absent key raises for the same reason
    # band_locked_cells does (C20) — a mandatory sensitivity must not be optional, and a print
    # that silently disappears is the one failure mode a disclosure block cannot survive.
    paths = i.get("growth_path_locked_cells")
    if not paths:
        raise ValueError(
            "growth_path_locked_cells is missing: the growth-path sensitivity is MANDATORY on "
            "every run (SKILL.md:1001, memo.md:178 — the third of the three prints) and is "
            "engine-owned (rule 217(ii)); until v70 this row did not exist in the engine at "
            "all, so a leg either omitted a mandatory print or hand-derived it, which 217(iii) "
            "prohibits. Re-lock the method cells on the bear and the bull acceleration path and "
            "pass them as {'bear_path': {'g1':…,'g2':…}, 'bull_path': {…}} — the same shape as "
            "band_locked_cells. The bear path is the row memo.md:178 names as the one "
            "sensitivity that escapes the rule-206 cap, so it is the one that may least be "
            "dropped. Pass with_sensitivities=False for a deliberate sub-run.")
    for path, cells in paths.items():
        # Same failure mode as P9.8's `.get`: a re-lock that names no cells is a lost key, not
        # an unchanged path, and a path row computed off the RUN's own cells would print the
        # base row twice under a third label — which is exactly what P4.4 found the cap rows
        # doing. Both group cells are required and both are read by subscript.
        if not isinstance(cells, dict) or "g1" not in cells or "g2" not in cells:
            raise ValueError(
                f"growth_path_locked_cells[{path!r}] must carry BOTH re-locked group cells as "
                f"{{'g1': {{...}}, 'g2': {{...}}}}; got {cells!r}. A path row built off the "
                f"run's own cells is the base row printed a second time under a third label, "
                f"which is the defect P4.4 found in the rule-213 cap rows.")
        r = run(dict(base_i, g1_cells=cells["g1"], g2_cells=cells["g2"]))
        rows[f"growth_{path}"] = dict(f1=r["core"]["f1"], pw6=r["core"]["pw6"],
                                      pwiv_ret=r["core"]["pwiv_ret"])
    return rows

# ---------------------------------------------------------------- controls

def selftest():
    """Certification controls — the WDC pair's published downstream chain
    (entry #11; spent-name numbers as controls, the rule-203 pattern) plus
    synthetic in-range behaviour. Called by the conformance gate."""
    out = []

    # --- WDC route (c): the whole chain, exactly as delivered ---
    i = dict(
        price=459.45, divs_window=0.30,
        g1_cells=dict(bear=78.66, base=158.76, bull=227.91),
        g2_cells=dict(bear=62.95, base=86.65, bull=109.13),
        weight_steps=[dict(against="G2", defect="year-1 not tied to guided cash figures with a measured record")],
        probs=dict(bear=0.20, base=0.55, bull=0.25),
        ntm_today=dict(bear=9.65, base=16.84, bull=20.54),      # per-share NTM nG EPS
        ntm_horizon=dict(bear=9.65, base=17.06, bull=20.54),
        current_mult=27.29, own_trough=3.68, pct75=7.45,
        eps_cut=0.434, full_scale=0.50, c=1/3,
        bull_choice=27.29, bull_named_argument=True,
        references=dict(floor=66.69, analogue=454.30, mib=218.47),
        cap_bound=False, recognition_share=0.95, with_sensitivities=False)
    r = run(i)
    L = r["lock"]["locked"]; F = r["lock"]["fifty_fifty"]
    def close(a, b, tol): return abs(a - b) <= tol
    out.append(("engine: WDC-c locked values",
                close(L["bear"], 71.59, 0.01) and close(L["base"], 126.31, 0.01)
                and close(L["bull"], 174.46, 0.01) and close(F["base"], 122.70, 0.01),
                f"{L['bear']:.2f}/{L['base']:.2f}/{L['bull']:.2f} · 50/50 base {F['base']:.2f}"))
    out.append(("engine: WDC-c warranted + exits",
                close(r["warranted"], 7.50, 0.005) and close(r["exits"]["bear"], 3.39, 0.01)
                and close(r["exits"]["base"], 20.69, 0.01) and close(r["exits"]["bull"], 27.29, 0.001),
                f"warr {r['warranted']:.2f} · exits {r['exits']['bear']:.2f}/{r['exits']['base']:.2f}/{r['exits']['bull']:.2f}"))
    out.append(("engine: WDC-c adequacy stands",
                r["adequacy"]["outcome"] == "stands", f"{r['adequacy']['outcome']} (deep 66.69 ≤ 71.59 ≤ 454.30)"))
    c = r["core"]
    # v37 re-pin (C2): WDC's price sits far ABOVE its locked bull, so under rule 209b its
    # asymmetry is DEFINED-and-zero rather than n/m. Every published NUMBER is unchanged --
    # both PW legs sit on their table floors, so hold_s = int_s = 0 and E = 0 either way --
    # and only the status label moves. Recorded here rather than quietly re-fitted, the same
    # way tabletop-1's T1 re-pin was.
    out.append(("engine: WDC-c PW legs + F1 at the floor",
                close(c["pw6"], -0.258, 0.002) and close(c["pwiv_ret"], -0.723, 0.002)
                and c["f1"] == 0.0 and c["floor_manufactured"]
                and c["asym"]["status"] == "defined" and c["asym"]["above_bull"],
                f"PW6m {c['pw6']:.1%} · PWIV {c['pwiv_ret']:.1%} · F1 {c['f1']} · floor-manufactured;"
                f" asym defined-above-bull (v37 209b), numbers unchanged"))

    # --- WDC route (a), corrected floor: the adequacy split reproduces ---
    a = adequacy(59.52, 75.31, 376.10, 215.47, 459.45)
    out.append(("engine: WDC-a bear fails below the deepest",
                a["outcome"] == "replaced_deepest" and close(a["bear"], 75.31, 0.001)
                and a["replaced_with"] == "floor",
                f"{a['outcome']} → {a['bear']:.2f} ({a['replaced_with']})"))

    # --- 202c precedence + combination ---
    b1 = beta_blend(1.646, [1.16, 1.35], override_fired=False,
                    other_named_estimates=[2.157, 2.103])   # at-lock prints only (tabletop-1)
    b2 = beta_blend(1.646, [1.16, 1.35], override_fired=True, other_named_estimates=[2.103])
    out.append(("engine: 202c blend vs override",
                b1["beta"] == 1.45 and close(b2["beta"], 1.255, 0.006) and b1["band"][1] >= 2.157,
                f"blend {b1['beta']} · override {b2['beta']} (industry mean 1.255) · band spans 2.16 at-lock"))

    # --- 207b day-count straddle (route-a's WDC weights) ---
    w = ntm_weights("2026-08-29", "2027-07-02")
    out.append(("engine: day-count straddle",
                close(w[0], 0.841, 0.001) and close(w[1], 0.159, 0.001),
                f"{w[0]:.3f}/{w[1]:.3f} from 2026-08-29 vs FY end 2027-07-02"))

    # --- 197-q glide ---
    # v70 / P11.7: the quarter count is stated here rather than taken from a default. The
    # control's three numbers are unchanged — it was always the Q1 case — but a control that
    # relies on a default cannot notice the default going wrong, which is what this row is for.
    g = glide_quarters(0.45, 0.28, 3)
    _q2 = glide_quarters(0.45, 0.28, 2)
    out.append(("engine: 197-q glide", [round(x, 4) for x in g] == [0.4075, 0.3650, 0.3225]
                and len(_q2) == 2 and [round(x, 4) for x in _q2] == [0.3933, 0.3367],
                f"45% → 40.75/36.50/32.25 → 28% next FY; a Q2 guider (n=2) gets "
                f"{_q2[0]:.2%}/{_q2[1]:.2%}, two quarters, not three"))

    # --- synthetic in-range: standard weights, defined asymmetry ---
    s = f1_block(100.0, dict(bear=80.0, base=120.0, bull=160.0),
                 dict(bear=85.0, base=125.0, bull=150.0), 1.0,
                 dict(bear=0.25, base=0.50, bull=0.25))
    want = E_HOLD * s["hold_subscore"] + E_INT * s["int_subscore"] + E_ASYM * s["asym"]["subscore"]
    out.append(("engine: in-range uses 60/25/15", close(s["e_uncapped"], want, 1e-9)
                and s["asym"]["status"] == "defined", f"asym ratio {s['asym']['ratio']:.2f}, E {s['e_uncapped']:.2f}"))

    # --- v37 / rule 209b: F1 is MONOTONE NON-DECREASING in the locked bull ---
    # The invariant the POOL pair violated (entry #13, C2). Sweep the bull across the old
    # dead zone -- from well below price to well above it -- and require the score never to
    # fall as the bull rises. Under v36 this sweep printed 3.5 at a bull of $187.20 and 3.0
    # at $188.16: a worse valuation scoring half a point higher.
    _mono_price, _mono_bear = 188.07, 144.86
    _mono = []
    for _b in [150.0, 170.0, 185.0, 187.2, 188.06, 188.07, 188.08, 190.0, 192.0, 200.0, 210.0, 240.0]:
        _s = f1_block(_mono_price, dict(bear=_mono_bear, base=(_mono_bear + _b) / 2, bull=_b),
                      dict(bear=147.56, base=185.80, bull=208.64), 1.30,
                      dict(bear=0.25, base=0.50, bull=0.25))
        _mono.append((_b, _s["e_uncapped"]))
    _ok = all(_mono[k][1] <= _mono[k + 1][1] + 1e-9 for k in range(len(_mono) - 1))
    _worst = min((_mono[k + 1][1] - _mono[k][1]) for k in range(len(_mono) - 1))
    # Second limb, and the one that catches a revert of the BRANCH test rather than the
    # table: E must be CONTINUOUS across bull = price. Under v36 the two sides of that
    # boundary were 3.384 and 2.876 — a 0.508 step, because one side redistributed and the
    # other did not. A sweep alone would not catch a branch revert; this does.
    _lo, _hi = (f1_block(_mono_price, dict(bear=_mono_bear, base=170.0, bull=_mono_price - 0.01),
                         dict(bear=147.56, base=185.80, bull=208.64), 1.30,
                         dict(bear=0.25, base=0.50, bull=0.25))["e_uncapped"],
                f1_block(_mono_price, dict(bear=_mono_bear, base=170.0, bull=_mono_price + 0.01),
                         dict(bear=147.56, base=185.80, bull=208.64), 1.30,
                         dict(bear=0.25, base=0.50, bull=0.25))["e_uncapped"])
    _cont = abs(_hi - _lo) < 0.01
    out.append(("engine: F1 monotone + continuous at bull=price (209b)", _ok and _cont,
                f"12-pt sweep {_mono[0][0]:.0f}→{_mono[-1][0]:.0f}, worst step {_worst:+.4f};"
                f" boundary {_lo:.3f}|{_hi:.3f} Δ{abs(_hi - _lo):.4f} (v36: Δ0.508)"))

    # --- v37 / C20: the mandatory beta band cannot be silently skipped ---
    try:
        sensitivities(dict(i, with_sensitivities=True))
        _raised = False
    except ValueError as e:
        # v66 / P9.5. THIS PREDICATE WAS SET BY A BARE `except ValueError`, i.e. by "some
        # ValueError escaped sensitivities()" and not by "the band guard fired". sensitivities()
        # runs the c ladder, the MIB row and three weight rows -- about fourteen full run()
        # calls, every one of which can raise ValueError -- before it ever reaches the band
        # check, so with band_locked_cells SUPPLIED (the guard this control names then cannot
        # fire) and one unrelated mis-specification anywhere in the same inputs, the control
        # still printed PASS; deleting the band raise at the site outright left it printing PASS
        # too, on any inputs that raise for any other reason. A control that attests a repair it
        # did not verify is exactly what C14 exists to stop one level up. It now reads the
        # MESSAGE, so it can only pass on the guard it is named for.
        _raised = "band_locked_cells" in str(e)
    out.append(("engine: sensitivities demands band_locked_cells", _raised,
                "a mandatory sensitivity must raise when absent, not return quietly (C20)"))
    # v70 / P11.32, AND WHY THE THIRD MANDATORY PRINT HAS NO CONTROL HERE BESIDE THE BAND'S.
    # The growth-path rows are new in v70 and a control over them belongs in this list next to
    # the C20 row above — same guarantee, same shape, one print along. It is NOT here because
    # pipeline/test_datalayer.py:1228 asserts the literal string "12/12 against a floor of"
    # against conformance_report()'s output, so ADDING a thirteenth certification control fails
    # a suite this file's owner may not edit. constants.SELFTEST_MIN_CONTROLS is a FLOOR
    # precisely so that the count may grow (constants.py:117-123: "the floor bites only when
    # controls have been LOST"), and a downstream equality against the exact count converts that
    # floor into a ceiling. The guarantee is asserted instead in pipeline/test_engine.py, which
    # C14 reads; registered as a finding rather than worked around silently.

    # --- 213 cap raises ---
    try:
        group_lock(dict(bear=1, base=2, bull=3), dict(bear=1, base=2, bull=3),
                   [dict(against="G2", defect="a"), dict(against="G2", defect="b"),
                    dict(against="G2", defect="c")])
        raised = False
    except ValueError:
        raised = True
    out.append(("engine: 213 cap raises past 60/40", raised, "third increment refused"))

    return out


if __name__ == "__main__":
    ok = True
    for name, passed, detail in selftest():
        ok &= passed
        print(f"  {'PASS' if passed else 'FAIL'}  {name:44s} {detail}")
    raise SystemExit(0 if ok else 1)
