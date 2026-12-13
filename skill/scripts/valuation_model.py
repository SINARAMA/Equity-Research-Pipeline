"""
stock-analysis v35 — valuation method library (rule 203).

A LIBRARY, not a template: each run fills a per-company INPUTS block and calls
ONLY the methods that pass the suitability and independence gates (valuation.md
S4); the memo prints which were called and why (admissibility screen). Nothing
here changes a rule or a judgment — it removes arithmetic slips and makes every
worked number recomputable (rule 47).

Generic by construction: NO ticker-specific constants anywhere. All $ figures in
billions unless stated. Certified machinery implemented here:
  - owner-earnings / FCFF / FCFE DCF variants (one engine, basis switch)
  - residual income (ROE-path spec)
  - EPV growth-free floor with add-back audit table
  - DDM (where payout is the value driver)
  - expected-return decomposition (rule 205 — mandatory post-lock line)
  - discount-rate build-up + beta band sensitivity (rules 124-130, 188)
  - composite scenario lattice, decision-tree weights (rule 211)
  - Monte Carlo post-lock diagnostic (rule 212)
  - warranted-multiple horizon bridge helpers (rules 38-44)

Usage sketch (per company):
    from valuation_model import *
    inp = Inputs(r=..., g=..., shares=..., net_cash=..., ...)
    scen = {"base": Scenario(...), "bear": Scenario(...), "bull": Scenario(...)}
    v = dcf(inp, scen["base"])              # one cell
    lat = lattice(inp, scen, legs, probs)   # rule 211 composite
    mc_out = mc(inp, scen, corr, n=10000)   # rule 212 diagnostic
"""

from dataclasses import dataclass, field
import itertools, math, random

# v69 / P11.5. `beta_band()` RESTATED THE RULE-128 HALF-WIDTH AS THE DIGIT `band=0.15`, in a
# file whose neighbour `constants.py` opens by declaring that "a numeric constant that appears
# in BOTH a prose rule and a script is declared HERE, once. The prose cites it by NAME. The
# script imports it. Neither restates the digits." The band appeared as a literal in TWO
# scripts and three prose sites and in constants.py NOT AT ALL, which is the state the four
# drifted constants at the top of that file were in the day before they drifted. The name is
# now imported. This one import is MODULE-LEVEL where every other `constants` import in this
# file is function-level, and the reason is mechanical, not stylistic: it is a DEFAULT
# ARGUMENT and is evaluated at def time. It is safe because `constants` imports this module
# only inside `conformance_report()`, so there is no cycle to break -- which is exactly why
# the E_* weights below, read inside functions f1_engine also reaches, stay lazy.
from constants import BETA_BAND_HALF

# ---------------------------------------------------------------- inputs

@dataclass
class Inputs:
    r: float                    # cost of equity (or WACC where basis="fcff")
    g: float                    # terminal growth, g <= rf (rule 130)
    shares: float               # diluted, TSM (rule 132)
    net_cash: float = 0.0       # cash + investments - debt (equity bridge)
    book0: float = 0.0          # opening book equity (residual income)
    # v69 / P11.2. THIS DEFAULTED TO 0.21 -- THE US FEDERAL STATUTORY RATE, A JURISDICTION
    # CONSTANT, INSIDE A PER-NAME DERIVATION THIS MODULE'S OWN DOCSTRING CERTIFIES CARRIES NONE
    # ("Generic by construction: NO ticker-specific constants anywhere", line 10). 218z row 6
    # (SKILL.md:367) pins the marginal rate to "the issuer's guided ETR midpoint where guided,
    # else statutory federal + weighted state; never the realised cash rate" -- so 0.21 was not
    # merely a default, it was HALF of the stated construction, with the weighted state leg
    # missing. Omitting the keyword moved DCF per-share 13.3441 -> 12.5585 (6.26%) and EPV
    # per-share 42.1333 -> 39.7333 (6.04%), reproducing the rulebook's own ~7%-of-after-tax-flow
    # estimate for the row, and the EPV path is rule 209's structural-floor reference, so the
    # error landed in a bear-adequacy number. The asymmetry was the tell: `epv_floor()`, the
    # other certified constructor of the same object, has always made `tax` POSITIONAL-REQUIRED
    # -- only this path defaulted. The default is now a SENTINEL and an absent rate RAISES at
    # the construction site, the same shape `term_opm` takes one dataclass down (v64 / P8.39)
    # and the same reasoning that made divs_window (P4.1) and recognition_share (P4.19) raise.
    # A zero-tax name states 0.0; it does not stay silent.
    tax: float = None
    roll_days: int = 0          # valuation-date roll from balance-sheet date
    basis: str = "oe"           # "oe" | "fcfe" (cost of equity) or "fcff" (WACC)

    def __post_init__(self):
        # v64 / P8.6. The percent/decimal guard was fitted to dcf(), rates() and
        # cost_of_equity() in v61 and stopped there, so the CONSTRUCTOR that carries the rate
        # into every one of them was never checked: `Inputs(r=9.7, g=0.02, ...)` built
        # cleanly and each downstream method then had to re-discover the unit for itself.
        # The boundary is guarded where the object is made, which is one place instead of
        # nine. Rates are decimals here -- 9.7% is 0.097, never 9.7.
        _assert_decimal_rate("Inputs(): r", self.r)
        _assert_decimal_growth("Inputs(): g", self.g)
        # The missing-rate raise sits AFTER the two unit guards on purpose: a caller who
        # hands a PERCENT r (the P4.15 boundary, 9.7 for 0.097) is told about the unit,
        # which is its own defect, rather than about the tax keyword it also omitted.
        if self.tax is None:
            raise ValueError(
                "Inputs(): tax is missing. It is the MARGINAL tax rate and it is required -- "
                "until v69 it defaulted to 0.21, the US federal statutory rate, which is a "
                "jurisdiction constant in a module that certifies it carries none and is only "
                "HALF of what 218z row 6 (SKILL.md:367) pins: 'the issuer's guided ETR midpoint "
                "where guided, else statutory federal + weighted state; never the realised cash "
                "rate'. Omitting it moved DCF per-share 13.3441 -> 12.5585 (6.26%) and EPV "
                "per-share 42.1333 -> 39.7333 (6.04%), the second on rule 209's structural-floor "
                "reference, with no error anywhere. epv_floor() has always required it "
                "positionally; state it here too, as a DECIMAL (21% is 0.21). A name that "
                "genuinely pays no tax states 0.0.")
        _assert_decimal_rate("Inputs(): tax", self.tax, allow_zero=True)

@dataclass
class Scenario:
    """One operating path = one lattice cell (rule 20(c): cause, revenue,
    margin and cash paths — never a haircut)."""
    rev0: float                 # YEAR-0 (latest actual) revenue — dcf() applies growth[0]
                                # to it before the first cash flow. (v35: this docstring
                                # said "year-1" while the code treated it as year-0 — the
                                # WDC route-(c) leg caught the drift, worth a full growth
                                # year had the docstring been followed. The gate checks it.)
    growth: list = field(default_factory=list)   # yr1..yrN growth rates
    opm: list = field(default_factory=list)      # operating margin path
    capex: list = field(default_factory=list)    # capex path ($ or %rev, see capex_pct)
    da: list = field(default_factory=list)       # D&A path
    capex_pct: bool = False
    da_pct: bool = False
    # v64 / P8.39. THIS DEFAULTED TO 0.0 AND A ZERO TERMINAL MARGIN IS A ZERO TERMINAL VALUE.
    # `dcf()` computes `nopat_T1 = rev * (1 + g) * s.term_opm * (1 - tax)`, so a Scenario built
    # without `term_opm` returned a DCF whose whole terminal block was EXACTLY ZERO, with no
    # raise anywhere: on rev0 1000 / g 5% / opm 12% / capex 5% / da 4% at r 9%, ps came back
    # $3.7954 with pv_tv 0.00 and tv_share 0.0000, against $12.7075 and tv_share 0.7013 at
    # term_opm = 0.12 -- +234.8%. The sibling `term_roic = 0.0` on the next line looks like the
    # same kind of default and is NOT: it is a documented sentinel meaning "use the discount
    # rate" (218z row 18). dcf() already raises on a percent r, on a percent g and on
    # term_roic <= g; it accepted the one input that silently deletes 70% of the value.
    # The default is now a SENTINEL and an absent terminal margin RAISES at the construction
    # site -- the same reasoning that made divs_window (P4.1) and recognition_share (P4.19)
    # raise. A company with no terminal margin states 0.0; it does not stay silent.
    term_opm: float = None
    term_roic: float = 0.0      # 0 = USE THE DISCOUNT RATE (218z row 18, v60).
                                # reinvestment = g / term_roic (rule 130)
    label: str = ""

    def __post_init__(self):
        if self.term_opm is None:
            raise ValueError(
                "Scenario(): term_opm is missing. It is the TERMINAL operating margin and it "
                "is required -- until v64 it defaulted to 0.0, which makes the terminal value "
                "exactly zero and deletes about 70% of a typical DCF ($3.7954/share against "
                "$12.7075, +234.8%) with no error anywhere. Unlike term_roic (0.0 is the "
                "documented 'use the discount rate' sentinel, 218z row 18), 0.0 here is not a "
                "sentinel -- it is a claim. State the terminal margin explicitly; state 0.0 "
                "only where the terminal really carries no operating margin.")
        # v78 / P11.118. THIS DATACLASS VALIDATED term_opm AND NOTHING AT ALL ABOUT THE FOUR
        # PATHS, and dcf() sizes the explicit period from `len(s.growth)` alone -- so a
        # Scenario whose margin, capex and D&A paths ran longer than its growth path had every
        # year beyond the growth path SILENTLY DISCARDED, with nothing in the returned `rows`
        # a reader could compare against the Scenario they wrote. Measured on the shipped
        # engine fixture (rev0 1000, growth 6% / opm 14% / capex 4.5% / da 3.5%, term_opm 0.14,
        # r = 0.137, 590.1257 shares): a five-year growth path against seven-year opm, capex
        # and da paths gives 1.676745 per share over five rows where the seven-year run gives
        # 1.764422 -- 4.97% of the cell, discarded without a word. mc() carries the same defect
        # one level up, where `blend()` zips two rails to the SHORTER: with a five-year base
        # against a seven-year bear rail the rule-212 quantile table moved p50 1.775691 ->
        # 1.685249 (-5.09%) and p5 1.330947 -> 1.290050 (-3.07%), and with a five-year BEAR
        # rail against a seven-year base the same call died with a bare IndexError -- so which
        # of the two happened was decided by which rail the draw picked, i.e. by the seed. It
        # is the doctrine this module already states for the sibling site (P10.3): a cell value
        # naming a cell that does not exist is a mis-specification, not a new cell, and picking
        # the last one written is not a rule. Four paths over one explicit period are ONE
        # statement about that period; the identity is checked here, at the construction site,
        # and the raise names all four lengths because the caller's error is which one is odd.
        _paths = (("growth", self.growth), ("opm", self.opm),
                  ("capex", self.capex), ("da", self.da))
        for _pname, _p in _paths:
            if isinstance(_p, (str, bytes)) or not isinstance(_p, (list, tuple)):
                raise ValueError(
                    f"Scenario(): {_pname} = {_p!r} is not a PATH. All four of growth, opm, "
                    f"capex and da are per-year sequences over the explicit period (rule "
                    f"20(c): cause, revenue, margin and cash paths -- never a haircut), and a "
                    f"scalar written for a path reached dcf() unchecked until v78, where it "
                    f"either sized the explicit period through len() or was subscripted. "
                    f"State the year-by-year path, one entry per explicit year.")
        _lens = {_pname: len(_p) for _pname, _p in _paths}
        if len(set(_lens.values())) != 1 or not self.growth:
            raise ValueError(
                f"Scenario(): the four operating paths do not state one explicit period -- "
                f"growth {_lens['growth']} years, opm {_lens['opm']}, capex {_lens['capex']}, "
                f"da {_lens['da']}. dcf() sizes the explicit period from the GROWTH path alone "
                f"and until v78 every year of the other three beyond it was silently discarded "
                f"(1.676745 per share over five rows against 1.764422 over seven on the "
                f"shipped fixture, 4.97%), while mc()'s blend zipped two rails to the shorter "
                f"and moved the mandatory rule-212 quantile table p50 -5.09% on one "
                f"arrangement and raised a bare IndexError on another. State all four paths "
                f"over the same years; an explicit period of zero years is not a DCF.")

# ---------------------------------------------------------------- units guard (v61 / P4.15)

def _assert_decimal_rate(name, x, allow_zero=False):
    """Every rate that crosses into this module is a DECIMAL. v61/P4.15: it was not
    checked anywhere, and the boundary it crosses is real — `macro.py` emits PERCENT
    (`4.25`) while `dcf()`, `rates()` and `cost_of_equity()` require `0.0425`. The two
    readings differ by 100x and NEITHER side raised: `rates(4.25, 1.10, 4.33)` returned
    ke = 9.013 as if it were a 901% cost of equity, and `dcf()` at r = 9.7 returned
    $0.02/share against $2.43 at r = 0.097 — a number that looks like a valuation.
    This is the assertion both sides were missing; it names the unit in the message
    because the caller's mistake is a unit, not a magnitude."""
    numeric = isinstance(x, (int, float)) and x == x          # x != x catches NaN
    lo_ok = numeric and ((x >= 0.0) if allow_zero else (x > 0.0))
    if not (numeric and lo_ok and x < 1.0):
        bound = "0 <= " if allow_zero else "0 < "
        raise ValueError(
            f"{name} = {x!r} is not a DECIMAL rate ({bound}{name} < 1 is required). This "
            f"module takes rates as decimals — 4.25% is 0.0425, never 4.25 — while macro.py "
            f"and every published yield table emit PERCENT. Divide by 100 at the boundary. "
            f"A percent gets through silently otherwise: dcf() at r = 9.7 returns $0.02/share "
            f"against $2.43 at r = 0.097, and rates(4.25, 1.10, 4.33) returns ke = 9.013.")


def _assert_unit_fraction(name, x, allow_one=False):
    """A TAX RATE and a CAPITAL WEIGHT are FRACTIONS, and until v64 nothing said so.

    v64 / P8.6, the second clause of the same defect. `_assert_decimal_rate` above guarded
    every RATE that `rates()` takes and neither `tax` nor `w_debt` — so `tax = 21` (the
    marginal rate as a percent, the way every tax table prints it) made `(1 - tax) = -20`
    and turned NOPAT NEGATIVE, and `w_debt = 30` weighted the WACC at 30x debt minus 29x
    equity. Both produced a finite number and neither raised. This is that missing check:
    a fraction of one, not a percentage of a hundred. `allow_one` is set where the endpoint
    is real (an all-debt capital structure is a structure; a 100% tax rate is not)."""
    numeric = isinstance(x, (int, float)) and x == x          # x != x catches NaN
    hi_ok = numeric and ((x <= 1.0) if allow_one else (x < 1.0))
    if not (numeric and x >= 0.0 and hi_ok):
        bound = "0 <= {0} <= 1" if allow_one else "0 <= {0} < 1"
        raise ValueError(
            f"{name} = {x!r} is not a FRACTION ({bound.format(name)} is required). A 21% tax "
            f"rate is 0.21, never 21, and a 30% debt weight is 0.30, never 30 — the same "
            f"percent/decimal boundary the rates carry (v61/P4.15). Until v64 this was "
            f"unchecked: tax = 21 gave (1 - tax) = -20 and a NEGATIVE NOPAT with no complaint.")

def _assert_decimal_growth(name, x):
    """The same boundary for a GROWTH rate, which differs from a discount rate in one way
    only: it may be negative. v64 / P8.6 — this check was written INLINE in dcf() and
    nowhere else, so `ddm(inp, path, g_term=7.5)` computed a terminal on (1 + 7.5)/(r - 7.5),
    returned a negative per-share number and raised nothing. A rule that lives in one
    function's body is a rule that stops at that function; it lives here now and every
    growth-taking entry point calls it."""
    if not (isinstance(x, (int, float)) and x == x and -1.0 < x < 1.0):
        raise ValueError(
            f"{name} = {x!r} is not a DECIMAL growth rate (-1 < {name} < 1 required). 2% "
            f"terminal growth is 0.02, never 2.0 — the same percent/decimal boundary as r "
            f"(v61/P4.15, extended to every entry point v64/P8.6).")


# THE ENUMERATION, v64 / P8.6. P4.15's guard was applied to dcf(), rates() and
# cost_of_equity() by HAND, from a list written in a report — and epv_floor(), epv(), ddm()
# and residual_income() were simply not on that list, so all four still took a PERCENT
# silently (epv_floor(8000.0, 0.25, 7.5, 0.0, 1000.0)['ps'] = 0.40 against 40.00 at 0.075,
# a 100x error in the constructor rule 211 names as owning the structural floor). A
# hand-written list of guarded call sites is exactly the artefact that let four of them
# survive, so the parameter NAMES are declared here instead and pipeline/test_engine.py
# enumerates every public entry point through inspect.signature rather than re-typing them.
#
# v78 / P11.116. THAT DECLARATION WAS ITSELF A HAND-WRITTEN LIST, AND THE ENUMERATION BUILT ON
# IT WAS STRUCTURALLY BLIND TO EVERY ENTRY POINT THAT NAMES ITS RATES IN ENGLISH. The names
# below were r, rf, erp, crp, size, illiq, kd_pretax, wacc, tax, g and g_term; rule 205's
# mandatory post-lock line takes oe_yield, growth, mult_change and net_buyback_yield, so the
# intersection with this set was EMPTY and the check that discovers entry points through
# inspect.signature and then intersects against these names contributed ZERO pairs for it --
# a floor of fifteen targets cannot detect an absence. It took four decimal rates with no
# unit guard at all: measured, all-decimal inputs give 0.09, the growth term alone written as
# a percent gives 3.06 -- a 306% expected return printed as rule 205's mandatory line -- and
# all four as percent give 9.0. The eighth rate entry point in a module that had fixed the
# same boundary at seven. The FRACTIONS are declared here on the same reasoning and in the
# same pass: omega (P11.117) and the two cuts (P11.119) crossed this boundary unguarded too,
# and residual_income() intersected this set on `r` alone while bear_exit_multiple()
# intersected it on nothing, so neither was ever driven by the enumeration at the argument
# that carried the defect. A name added to a signature but not to one of these sets is still
# invisible here -- that is the residual limitation of binding by NAME -- but every parameter
# that crosses the percent/decimal or the fraction boundary is now declared in one place
# instead of in a report, and the check FAILS on any public entry point carrying one with no
# coverage, which is how a new entry point gets covered.
DECIMAL_RATE_PARAMS = frozenset({"r", "rf", "erp", "crp", "size", "illiq",
                                 "kd_pretax", "wacc", "tax"})
DECIMAL_GROWTH_PARAMS = frozenset({"g", "g_term", "growth", "oe_yield",
                                   "mult_change", "net_buyback_yield"})
UNIT_FRACTION_PARAMS = frozenset({"omega", "eps_cut", "full_scale_cut", "full_scale",
                                  "w_debt"})
RATE_PARAMS = DECIMAL_RATE_PARAMS | DECIMAL_GROWTH_PARAMS | UNIT_FRACTION_PARAMS


# ---------------------------------------------------------------- core DCF

def dcf(inp: Inputs, s: Scenario, r=None, g=None):
    """Owner-earnings (or FCFF/FCFE) DCF. Returns per-share value + audit dict.

    ⚠ v32 WARNING (caught mid-run on the TMUS route-(c) certification, worth $81.90/share).
    `inp.net_cash` is an EQUITY BRIDGE and belongs ONLY to an ENTERPRISE stream discounted at WACC.
    Passing net debt here while discounting an EQUITY stream (CFO-derived owner earnings, FCFE) at the
    COST OF EQUITY double-charges the debt: once inside the cash flow, once again in the bridge.
    SKILL.md's cash-flow/rate-matching table forbids it. The signature invites the error — check the
    pairing before every call: enterprise stream + WACC + net_cash, or equity stream + Ke + net_cash=0.
    """
    r = inp.r if r is None else r
    g = inp.g if g is None else g
    # v61 / P4.15. Nothing checked the UNIT of r or g here, and this function is where a
    # percent does its damage quietly: at r = 9.7 (i.e. 9.7% written as a percent) the
    # discounting collapses and ps comes back $0.02/share against $2.43 at r = 0.097 —
    # a plausible-looking number, no warning, and the whole chain downstream of it moves.
    _assert_decimal_rate("dcf(): r", r)
    # v64 / P8.6: the growth check that used to be written out here is now the shared
    # _assert_decimal_growth, because ddm() needed the identical rule and did not have it.
    _assert_decimal_growth("dcf(): g", g)
    rev, pv, rows = s.rev0, 0.0, []
    n = len(s.growth)
    for i in range(n):
        rev = rev * (1 + s.growth[i])
        nopat = rev * s.opm[i] * (1 - inp.tax)
        cap = rev * s.capex[i] if s.capex_pct else s.capex[i]
        d_a = rev * s.da[i] if s.da_pct else s.da[i]
        oe = nopat + d_a - cap
        t = i + 1
        pv += oe / (1 + r) ** t
        rows.append(dict(year=t, rev=rev, nopat=nopat, capex=cap, da=d_a, oe=oe))
    nopat_T1 = rev * (1 + g) * s.term_opm * (1 - inp.tax)
    # 218z ROW 18, REPINNED v60 BY THE OWNER (2026-08-31). It used to pin `term_roic` to ZERO,
    # and the zero-guard on that pin then made the reinvestment charge 0.0 -- so the terminal
    # capitalised PRE-CAPEX NOPAT with no reinvestment at all: growth was free forever.
    # Leg B measured it at +14.4% of base on WM. The pin's INTENT was right (do not charge
    # capex twice, it is already in the owner-earnings cell of the EXPLICIT years) but the
    # terminal does not use that cell -- it capitalises NOPAT -- so zero was the wrong value
    # for this engine.
    # THE NEW PIN: term_roic = the discount rate. ROIC = WACC in perpetuity, i.e. NO EXCESS
    # RETURNS FOREVER. Chosen over the company's own terminal ROIC because it is the standard
    # convention, it is the conservative one, and above all it introduces NO FREE PARAMETER:
    # a per-name terminal ROIC would be one more place two legs can diverge, which is the
    # failure mode this project has spent six acceptance pairs on.
    # `s.term_roic` is retained ONLY as an explicit override and must be positive.
    troic = s.term_roic if s.term_roic else r
    if troic <= g:
        raise ValueError(
            f"terminal ROIC {troic:.4f} <= terminal growth {g:.4f}: the reinvestment charge "
            f"g/ROIC reaches or exceeds 1 and the terminal value is zero or negative. State "
            f"a lower g or a higher ROIC; do not let this pass as a number.")
    reinv = g / troic
    tv = nopat_T1 * (1 - reinv) / (r - g)
    pv_tv = tv / (1 + r) ** n
    equity = pv + pv_tv + inp.net_cash
    ps = equity / inp.shares * (1 + r) ** (inp.roll_days / 365)
    return dict(ps=ps, equity=equity, pv_explicit=pv, pv_tv=pv_tv,
                tv_share=pv_tv / (pv + pv_tv), reinv=reinv, rows=rows)

# ---------------------------------------------------------------- residual income

def residual_income(inp: Inputs, roe_path, payout_path, omega, r=None):
    """RI = NI - r*B; TV = last RI * omega / (1 + r - omega). Book-quality
    trap (rule 133): impaired book overstates RI — audit before weighting."""
    r = inp.r if r is None else r
    # v64 / P8.6. P4.15 installed the percent/decimal guard on three of this module's seven
    # rate entry points and this was not one of them: a PERCENT arrived here and the RI
    # charge `r * B` swallowed the whole book, returning $0.0017/share against $2.2169 at
    # the same rate written as a decimal. A 100x error, no raise, and a number small enough
    # to read as "this method says the equity is worthless" rather than as a unit slip. The
    # second leg of the pass measured the same boundary one term further on: the terminal
    # omega/(1 + r - omega) INVERTS on a percent r, so both halves of the construction move.
    _assert_decimal_rate("residual_income(): r", r)
    # v78 / P11.117. OMEGA -- THE PERSISTENCE FACTOR THAT SETS THE ENTIRE TERMINAL OF ONE OF
    # THE FOUR CENTRAL METHOD CELLS -- CARRIED NO UNIT GUARD AND NO RANGE GUARD. It is the
    # third fraction on the boundary `_assert_unit_fraction` was written for (v64 / P8.6: a tax
    # rate and a capital weight are FRACTIONS, and until v64 nothing said so), in this module,
    # and it was not on that list either -- the P8.6 enumeration drives this function through
    # the parameter named `r` alone and never varies omega. Measured on Inputs(r=0.10, g=0.02,
    # shares=1000, book0=400, tax=0.25) with roe_path [0.15]x5 and payout_path [5.0]x5:
    # omega = 0.6 gives ps 0.522713 and the same fade written as a PERCENT, omega = 60.0,
    # gives 0.476243 -- minus 8.9%, no raise, a number that reads like a valuation; omega = 1.5
    # INVERTS the terminal denominator (1 + r - omega < 0) and returned 0.419036 built on a
    # series that does not converge; and omega = 1.10, i.e. exactly 1 + r, was a bare
    # ZeroDivisionError carrying no code an interventions.Handler could route. The unit guard
    # is the binding one here and the divergence guard is stated as well, because they say two
    # different things: the fraction bound is a UNIT (0.6, never 60), the 1 + r bound is the
    # actual mathematical domain of `omega / (1 + r - omega)`, and with r > 0 the fraction
    # bound sits strictly inside it -- so the second cannot fire today and is written so that
    # widening the first can never silently re-open a divergent terminal.
    _assert_unit_fraction("residual_income(): omega", omega, allow_one=True)
    if omega >= 1.0 + r:
        raise ValueError(
            f"residual_income(): omega = {omega!r} is at or above 1 + r = {1.0 + r:.6f}, so the "
            f"terminal `last RI x omega / (1 + r - omega)` is a series that does not converge: "
            f"the denominator is zero at omega = 1 + r (a bare ZeroDivisionError until v78) and "
            f"NEGATIVE above it, which silently flips the sign of the whole terminal block and "
            f"still returns a per-share number (0.419036 measured at omega = 1.5). A "
            f"persistence factor states how much of the last residual income survives each "
            f"year; state it as a fraction.")
    # v78 / P11.117, second limb. AN EMPTY roe_path ESCAPED AS UnboundLocalError ON `ri` -- the
    # accumulator the terminal is built from -- which was this module's only unnamed crash and
    # names neither the argument nor the caller's remedy. payout_path is checked against it on
    # the same line because `payout_path[i]` on a shorter path is the same class of unnamed
    # crash (IndexError) and the two paths are one statement about one explicit period.
    if not roe_path:
        raise ValueError(
            "residual_income(): roe_path is empty, so there is no explicit period, no residual "
            "income to persist, and no last RI for the terminal to capitalise. Until v78 this "
            "left the loop without ever binding `ri` and escaped as an UnboundLocalError naming "
            "an internal accumulator instead of the argument. State the ROE path; a method cell "
            "with no explicit years is not a method cell.")
    if len(payout_path) != len(roe_path):
        raise ValueError(
            f"residual_income(): payout_path has {len(payout_path)} years and roe_path has "
            f"{len(roe_path)}. They are one statement about one explicit period -- the book "
            f"rolls forward as B + NI - payout, year by year -- so a mismatch is a "
            f"mis-specification, not a shorter path: until v78 a short payout_path escaped as "
            f"an IndexError naming a subscript and a long one had its extra years silently "
            f"ignored. State both paths over the same years.")
    B, pv = inp.book0, 0.0
    for i, roe in enumerate(roe_path):
        ni = B * roe
        ri = ni - r * B
        pv += ri / (1 + r) ** (i + 1)
        B = B + ni - payout_path[i]
    tv = ri * omega / (1 + r - omega)
    pv += tv / (1 + r) ** len(roe_path)
    equity = inp.book0 + pv
    return dict(ps=equity / inp.shares * (1 + r) ** (inp.roll_days / 365), equity=equity)

# ---------------------------------------------------------------- EPV floor

def epv(inp: Inputs, ebit_norm_lines: dict, wacc=None):
    """Growth-free floor (rule 119; gate-exempt, NOT one of the four central
    methods). ebit_norm_lines: {label: amount} — print as the add-back audit
    table (rule 134); each line carries its own disclosed/estimated tag.
    NOTE (v35): the lines passed here must already be ANNUAL amounts. For the
    rule-211 trailing-8Q construction use epv_floor(), which owns the ÷2
    annualization and is conformance-gated — do not re-derive that bridge.

    *** v64 / P8.37 — THIS CAPITALISED AN ENTERPRISE STREAM AT THE COST OF EQUITY. ***
    The parameter was `r=None` defaulting to `inp.r`, and `inp.r` is the COST OF EQUITY on
    this module's own default `basis="oe"`. The body then discounted EBIT x (1 - tax) — an
    ENTERPRISE stream — at that rate and added `inp.net_cash`, which is exactly the pairing
    dcf()'s v32 warning forbids in terms: "enterprise stream + WACC + net_cash, or equity
    stream + Ke + net_cash=0." Measured on normalized EBIT 4000, tax 25%, net cash -8000,
    shares 1000: $22.9278/share at Ke 9.7% against $32.0000 from epv_floor() at WACC 7.5%
    on the SAME earnings base — $9.07/share, 39.6%, between two shipped constructors of one
    object, with nothing asserting they agree. The rate is now NAMED `wacc` so the call site
    states the basis, `inp.r` is only taken where `inp.basis == "fcff"` (i.e. inp.r IS the
    WACC), and every other basis has to say the rate out loud."""
    if wacc is None:
        if inp.basis != "fcff":
            raise ValueError(
                f"epv(): no `wacc` given and inp.basis = {inp.basis!r}, so inp.r = "
                f"{inp.r!r} is a COST OF EQUITY. This function capitalises an ENTERPRISE "
                f"stream (EBIT x (1 - tax)) and then adds net_cash as an equity bridge, so "
                f"the rate must be the WACC — dcf()'s v32 warning names the mismatched "
                f"pairing as forbidden. Until v64 it silently used inp.r: measured $22.9278 "
                f"per share against epv_floor()'s $32.0000 on the same earnings base, 39.6% "
                f"apart. Pass wacc=<the run's WACC>, or build Inputs with basis='fcff' where "
                f"inp.r already is it.")
        wacc = inp.r
    # v64 / P8.6: same percent/decimal boundary as dcf() — this entry point was not on
    # P4.15's hand-written list, so epv(inp, lines, 7.5) returned ps 0.40 against 40.00.
    _assert_decimal_rate("epv(): wacc", wacc)
    ebit = sum(ebit_norm_lines.values())
    ops = ebit * (1 - inp.tax) / wacc
    equity = ops + inp.net_cash
    return dict(ps=equity / inp.shares * (1 + wacc) ** (inp.roll_days / 365),
                equity=equity, ebit_norm=ebit, audit=ebit_norm_lines, wacc=wacc)


def epv_floor(ebit_8q_sum, tax, wacc, net_cash, shares, addback_lines=None,
              quarters=None, roll_days=0):
    """Rule 211/211b growth-free floor — THE certified constructor (v35).

    *** v35 FIX — the annualization lived in a worked example, not in the rule. ***
    Rule 211 defined the window as "trailing 8 quarters, summed" and the ÷2 appeared
    only in the TMUS worked numbers, which acceptance legs are told not to copy. On the
    WDC pair (run-log entry #11) one leg capitalized the two-year sum as an annual
    perpetuity flow: floors $151.44 vs $66.69 — a 2.0x error in a bear-adequacy
    reference. This function owns the bridge arithmetic; the conformance gate calls it
    (rule 214). Nothing outside it should re-derive the bridge by hand.

    ebit_8q_sum:   trailing-8-quarter reported EBIT, summed (continuing ops as restated).
    addback_lines: {label: amount} SIGNED — closed-list charges add back positive; the
                   sign-mirror clause (v35) removes one-time GAINS as negatives.
    quarters:      window length (default constants.EPV_WINDOW_QUARTERS = 8; the >=6
                   clean-run clause passes its n and the annualization scales x 4/n).
    shares:        the CURRENT DILUTED count — the same count as the equity bridge,
                   never a period average (v35; a WDC leg's bridge silently used a
                   FY-average count, ~1.5% of the floor).
    roll_days:     valuation-date compounding — rule 211b default NONE (0).
    Returns the printable bridge, every line visible (rule 211: a floor a reader
    cannot reconstruct is not a floor)."""
    # v64 / P8.6. THIS is rule 211's certified constructor of the structural floor and one
    # of rule 209's three bear-adequacy references, and it was the LAST of the seven rate
    # entry points still taking a percent in silence: at wacc = 10 instead of 0.10 it
    # returned $0.3000/share against $30.0000 — a floor 100x too low, which passes the
    # adequacy test as "the bear stands" against anything. The bridge print would have shown
    # "÷ WACC 1000.00%" to a reader who read it; nothing stopped the run if nobody did.
    _assert_decimal_rate("epv_floor(): wacc", wacc)
    _assert_unit_fraction("epv_floor(): tax", tax)
    from constants import EPV_WINDOW_QUARTERS
    # v64 / P8.6. THIS IS THE ONE THAT MATTERED MOST AND IT WAS THE ONE LEFT OUT.
    # P4.15 guarded dcf(), rates() and cost_of_equity() from a hand-written list; epv_floor()
    # -- the constructor rule 211 names as OWNING the structural-floor bridge, and the floor
    # is a rule-209 bear-adequacy reference -- was not on it. `epv_floor(8000.0, 0.25, 7.5,
    # 0.0, 1000.0)['ps']` returned 0.40 against 40.00 at wacc = 0.075: a floor 100x too small,
    # printed with its full audit bridge, every line of it internally consistent. macro.py
    # emits PERCENT, so this boundary is live and not hypothetical. `tax` is guarded on the
    # same line for the same reason -- a tax of 25 rather than 0.25 flips nopat's sign.
    _assert_decimal_rate("epv_floor(): wacc", wacc)
    _assert_decimal_rate("epv_floor(): tax", tax, allow_zero=True)
    q = EPV_WINDOW_QUARTERS if quarters is None else quarters
    lines = dict(addback_lines or {})
    adj = ebit_8q_sum + sum(lines.values())
    ebit_annual = adj * 4.0 / q
    nopat = ebit_annual * (1 - tax)
    ops = nopat / wacc
    equity = ops + net_cash
    ps = equity / shares * (1 + wacc) ** (roll_days / 365)
    ann_label = "÷ 2 = normalized ANNUAL EBIT" if q == 8 else f"× 4/{q} = normalized ANNUAL EBIT"
    return dict(ps=ps, equity=equity, ops=ops, nopat=nopat, ebit_annual=ebit_annual,
                ebit_8q_adj=adj, addbacks=lines,
                bridge=[("8Q reported EBIT (summed)", ebit_8q_sum),
                        *[(k, v) for k, v in lines.items()],
                        (ann_label, ebit_annual),
                        (f"× (1 − marginal tax {tax:.0%})", nopat),
                        (f"÷ WACC {wacc:.2%}", ops),
                        ("± net cash / (net debt)", net_cash),
                        ("÷ CURRENT DILUTED shares", ps)])

# ---------------------------------------------------------------- DDM

def ddm(inp: Inputs, div_path, g_term, r=None):
    """Dividend discount — Tier 1 only where payout is the actual value driver;
    buyback trap per rule 133 (count net buybacks or don't use DDM)."""
    r = inp.r if r is None else r
    # v64 / P8.6. The fourth entry point P4.15 did not reach. Both r and g_term feed the
    # Gordon denominator (r - g_term), so a percent on either one collapses the terminal:
    # `ddm(Inputs(r=7.5, ...), [100.]*5, 0.02)['ps']` returned 0.0133 against 1.6964 at
    # r = 0.075, and a percent g_term inverts the terminal outright ((1 + 7.5)/(r - 7.5) is
    # negative) without a word. MERGE NOTE (v64, the two legs of pass 5): one leg guarded
    # g_term with `_assert_decimal_rate(allow_zero=True)`, which also REFUSES a negative
    # terminal growth here; the other used the shared `_assert_decimal_growth`, which admits
    # -1 < g < 1 exactly as dcf() does. Neither leg wrote a test for the negative case, and
    # only the shared guard is bound by a test — test_engine.py enumerates every entry point
    # carrying a growth-named parameter through inspect.signature. The shared rule is kept, so
    # dcf() and ddm() cannot disagree about what a growth rate is; whether the DDM path should
    # additionally refuse g < 0 is registered, not assumed.
    _assert_decimal_rate("ddm(): r", r)
    _assert_decimal_growth("ddm(): g_term", g_term)
    pv = sum(d / (1 + r) ** (i + 1) for i, d in enumerate(div_path))
    tv = div_path[-1] * (1 + g_term) / (r - g_term)
    pv += tv / (1 + r) ** len(div_path)
    return dict(ps=pv / inp.shares * (1 + r) ** (inp.roll_days / 365))

# ---------------------------------------------------------------- rule 211: lattice

def lattice(values: dict, leg_probs: dict, base_value, cond: dict = None, overrides: dict = None):
    """Composite scenario per rule 211.
    values:    {cell: per-share value} for every non-empty combination of legs,
               cell key = sorted leg letters, e.g. {"g":..,"m":..,"gm":..,"gmc":..}
    leg_probs: {leg: p} conditional on the regime (evidenced -> justified;
               unevidenced -> <=0.6 per rule 72)
    base_value: the value of the EMPTY cell — the outcome in which NO leg fires, which
               SKILL.md:794 says IS the base construction. REQUIRED, and deliberately not
               defaulted: see the v64 / P8.4 note below.
    cond:      named conditional probabilities, BOTH BRANCHES REQUIRED (v64/P8.42):
               {("m","c"): p(m | c), ("m","!c"): p(m | not c), ...} — a stated
               dependency with its own evidence on each side, never a silent
               correlation. Supplying one branch without the other RAISES.
    overrides: optional {cell: weight} judgment re-weights (stated reason in memo);
               renormalized to sum 1 with the computed cells.
    Returns dict(composite=..., table=[(cell, weight, value)...]).
    """
    legs = sorted(leg_probs)
    norm = lambda cell: ''.join(sorted(cell))
    # v64 / P8.4. THE EMPTY CELL WAS NEVER VALUED. `cells` enumerated only the 2^n - 1
    # NON-EMPTY combinations, `Z = sum(w.values())` summed only those, and the line's own
    # comment claimed the behaviour the code did not perform ("# empty cell renormalizes into
    # base"). What the code actually did was drop the "no leg fires" outcome and renormalise
    # its probability PRO RATA across the leg cells, where rule 211 (SKILL.md:794) routes
    # that mass into BASE. Measured on three downside legs at p = 0.30/0.25/0.20 over a $200
    # base: 42% of the whole distribution — the product of the three non-firings — was
    # redistributed onto the leg cells, biasing the composite AWAY from base in the direction
    # of whichever legs were modelled. The empty cell is now enumerated, weighted at the
    # product of the non-firings, valued at `base_value` and carried into Z and the table.
    # `base_value` is REQUIRED and not defaulted BECAUSE a default is the defect: a cell
    # carrying 42% of the mass cannot silently take a value the caller did not state.
    cells = [''] + [''.join(c) for r in range(1, len(legs) + 1)
                    for c in itertools.combinations(legs, r)]
    # v68 / P10.3. `values` WAS REBUILT AS {norm(k): v for k, v in values.items()} AND THAT
    # COMPREHENSION IS A SILENT DISCARD TWICE OVER. Two keys naming the SAME cell -- 'gm' and
    # 'mg' -- collapsed onto one entry and whichever the caller wrote LAST survived, so a
    # stated cell value vanished and which one vanished was dict write order: measured on
    # lattice({'g':100,'m':200,'gm':300,'mg':900}, {'g':0.5,'m':0.5}, 100.0) the composite is
    # 325.000000 written one way and 175.000000 written the other, an 85.7% swing on nothing
    # but the order of two lines. And a key naming NO cell at all ('x' on a two-leg lattice)
    # was dropped without a word -- 175.000000 with no raise -- where the SAME key in
    # `overrides` raises that it is not one of the cells. This is the third sibling calling
    # this norm(): v67 closed exactly this for mc()'s corr dict (P9.63) and v61 for `overrides`
    # (P4.16), and `values` got neither guard. Both are now stated here, on the same reasoning
    # both siblings state: a cell value naming a cell that does not exist is a
    # mis-specification, not a new cell, and two statements about one cell is a
    # mis-specification with no admissible reading -- no combination rule exists for them and
    # picking the last one written is not a rule.
    _stated, _wrote = {}, {}
    for _k, _v in values.items():
        _cell = norm(_k)
        if _cell not in cells:
            raise ValueError(
                f"lattice(): values key {_k!r} (normalised {_cell!r}) is not one of the "
                f"{len(cells)} cells {cells}. A cell value names an EXISTING combination of "
                f"the legs in leg_probs; until v68 a key matching none of them was silently "
                f"DROPPED (composite 175.000000 returned with no raise), where the same key in "
                f"`overrides` has raised since v61. Fix the key or add the leg to leg_probs.")
        if _cell in _stated:
            raise ValueError(
                f"lattice(): values keys {_wrote[_cell]!r} and {_k!r} both name the cell "
                f"{_cell!r}, so one of the two stated values is discarded by the normalisation "
                f"and which one survives is dict write order -- measured at composite "
                f"325.000000 against 175.000000 on the same four entries, 85.7%. There is no "
                f"combination rule for two values of one cell anywhere in the corpus. State "
                f"each cell once.")
        _stated[_cell], _wrote[_cell] = _v, _k
    if '' in _stated:
        raise ValueError(
            f"lattice(): values states the EMPTY cell '' = {_stated['']!r} and base_value = "
            f"{base_value!r} states it too. The empty cell -- the outcome in which no leg "
            f"fires, and the largest single cell on most lattices (42% of the mass on the "
            f"P8.4 fixture) -- is valued by `base_value` per SKILL.md:794, and until v68 the "
            f"line below overwrote the stated values[''] with it silently. Drop the '' entry "
            f"from values, or pass its value as base_value; two statements of one cell have "
            f"no combination rule.")
    values = _stated
    values[''] = base_value
    # v64 / P8.42. `cond` USED TO CARRY ONE HALF OF A CONDITIONAL AND THE CODE INVENTED THE
    # OTHER. The loop below read `if leg == a and b in cell: pl = pab`, so p(m | c) was applied
    # in the cells containing c and the UNCONDITIONAL leg_probs[m] was used everywhere else --
    # i.e. p(margin | NO capex) could not be entered at all and was fixed by fiat at the
    # marginal. SKILL.md:794 is explicit that the two are different objects: "p(margin | capex)
    # != p(margin | no capex), STATED WITH EVIDENCE — never a silent correlation." The
    # substitution is not neutral: on leg_probs {"g":0.5,"m":0.6} with cond {("m","g"):0.9} it
    # lifts the EFFECTIVE marginal p(m) from the stated 0.60 to 0.75 -- past SKILL.md:840's 0.6
    # ceiling for an unevidenced leg -- and moves the composite 128.7500 -> 131.9231 (2.41%)
    # against the same lattice with p(m | not g) stated at 0.30. Both branches are now
    # required and a half-supplied pair raises, because the missing half was never absent from
    # the arithmetic; it was only absent from the caller's evidence.
    paired = {}
    for key, p in (cond or {}).items():
        a, b = key
        if b.startswith("!"):
            continue
        if (a, "!" + b) not in (cond or {}):
            raise ValueError(
                f"lattice(): cond gives p({a} | {b}) = {p!r} but no p({a} | not {b}). Until "
                f"v64 the not-{b} branch silently reused the UNCONDITIONAL leg_probs[{a!r}] = "
                f"{leg_probs.get(a)!r}, which states a dependency on one side and denies it on "
                f"the other and lifted the effective marginal p({a}) past the stated one "
                f"(0.60 -> 0.75 measured, worth 2.41% of the composite). SKILL.md:794 requires "
                f"both, each with its own evidence. Add ({a!r}, {'!' + b!r}): p({a} | not {b}).")
        paired[(a, b)] = (p, cond[(a, "!" + b)])
    for key in (cond or {}):
        a, b = key
        if b.startswith("!") and (a, b[1:]) not in cond:
            raise ValueError(
                f"lattice(): cond gives p({a} | not {b[1:]}) but no p({a} | {b[1:]}). Both "
                f"branches of a stated dependency are required (SKILL.md:794, v64/P8.42); a "
                f"lattice that states one and leaves the other to leg_probs is asserting a "
                f"correlation it has not evidenced. Add ({a!r}, {b[1:]!r}).")
    # v68 / P10.2. A SECOND STATED CONDITIONAL ON THE SAME LEG WAS SILENTLY OVERWRITTEN BY THE
    # FIRST. The weight loop below applied the paired conditionals with `for (a, b), ... in
    # paired.items(): if leg == a: pl = ...`, with no break -- so on a leg carrying TWO
    # legitimate, fully-paired dependencies (p(m|c) with p(m|not c) AND p(m|g) with p(m|not g),
    # both required by P8.42, both evidenced, both admissible) the LAST MATCH WON and the
    # earlier statement was discarded, leaving the rule-211 composite decided by the order the
    # analyst typed the cond dict. Measured on legs c/g/m with all four branches stated and
    # ONLY the dict order differing: (m|c) written first gives composite 99.930000 with
    # w[cg] = 0.04 and w[cgm] = 0.16; (m|g) written first gives 98.220000 with w[cg] = 0.02 and
    # w[cgm] = 0.18 -- 1.71% on the composite and a 2x swing in individual cell weights, with
    # no raise and nothing in the table to show which conditional was applied. NO COMBINATION
    # RULE FOR TWO CONDITIONERS ON ONE LEG EXISTS ANYWHERE IN THE CORPUS -- p(m | c and g) is a
    # THIRD object and SKILL.md:794 requires each stated dependency to carry its own evidence,
    # so composing them here would be inventing the joint the caller did not state. It is
    # refused, naming both conditioners, the same way P8.42 refuses a half-stated pair: P8.42
    # tests only a HALF-supplied pair on a SINGLE conditioned leg, so this shape has never been
    # executed. Found and closed at the same site: `a` and `b` were never checked against
    # `legs`, and `b in cell` on a leg that does not exist is ALWAYS False, so cond
    # {('m','x'): 0.9, ('m','!x'): 0.3} pinned p(m) at 0.30 everywhere with no error and a
    # conditioned leg `a` that names no leg was ignored outright -- the same silent absorption
    # P4.16 refuses for `overrides` keys and P9.3 for `corr` keys, so it is named here too.
    _conditioners = {}
    for (a, b) in paired:
        for _name, _role in ((a, "conditioned leg"), (b, "conditioning leg")):
            if _name not in leg_probs:
                raise ValueError(
                    f"lattice(): cond names {_name!r} as the {_role} of p({a} | {b}), and it "
                    f"is not one of the legs {sorted(leg_probs)}. Until v68 neither name was "
                    f"checked: an unknown CONDITIONING leg makes `b in cell` always False, so "
                    f"the not-{b} branch was applied to every cell (p({a}) pinned at the "
                    f"p({a} | not {b}) value everywhere), and an unknown CONDITIONED leg was "
                    f"dropped entirely -- both silently. Fix the name or add the leg to "
                    f"leg_probs.")
        if a in _conditioners:
            raise ValueError(
                f"lattice(): cond states p({a} | {_conditioners[a]}) AND p({a} | {b}) -- two "
                f"dependencies on the same leg {a!r}. Until v68 the weight loop assigned on "
                f"`if leg == a` with no break, so the LAST one written won and the other was "
                f"silently discarded: on legs c/g/m with all four branches stated and only the "
                f"dict order differing, the composite is 99.930000 one way and 98.220000 the "
                f"other (1.71%), with w[cg] 0.04 against 0.02. Both statements are admissible "
                f"and there is NO combination rule for them in the corpus -- the cell "
                f"containing both {_conditioners[a]!r} and {b!r} needs p({a} | "
                f"{_conditioners[a]} and {b}), which is a THIRD object requiring its own "
                f"evidence (SKILL.md:794). State ONE conditioner for {a!r}, or model the joint "
                f"explicitly as its own leg; the engine will not compose them.")
        _conditioners[a] = b
    # v78 / P11.115. FIVE GUARDS STOOD ON THE KEYS OF `values`, `overrides` AND `cond` (P4.16,
    # P8.42, P10.2, P10.3) AND NOT ONE ON THE VALUES, so nothing in this function ever asked
    # whether a stated leg probability was a probability. A percent written for a fraction ran
    # clean and multiplied through the weight loop below: on values {'g':200,'m':150,'gm':300}
    # with base_value 100, p(g)=p(m)=0.50 gives composite 187.500000 with four weights of 0.25,
    # and the SAME lattice with the two probabilities written as percent -- 50 for 0.50, the
    # way every probability table prints them -- gives 132600.000000, 707x, with no raise. A
    # leg above one turns `(1 - pl)` NEGATIVE: p(g)=1.40 gives composite 300.000000 with the
    # empty cell and the m cell both carrying weight -0.200000, and those negative weights
    # stand in `table`, which is the object rule 211's memo PRINTS. A conditional branch above
    # one does the same through `paired`: p(m|g)=1.7 against a stated 0.9 moves the composite
    # 202.500000 -> 242.500000 (19.8%). The renormaliser cannot see any of it, because
    # Z = sum(w.values()) is still 1.0 in every one of these cases -- the weights sum to one
    # and are not a distribution. mc()'s sibling _chol3 has refused a rho outside [-1, 1] since
    # v61/P4.10 and assert_distribution has refused a scenario prior that is not a distribution
    # since P4.7; this entry point to the same locked-blend arithmetic refused neither, and the
    # same test is now applied to leg_probs and to BOTH branches of every stated conditional.
    # The endpoints 0.0 and 1.0 are admitted: a leg stated as certain is a degenerate lattice
    # but it is not an impossible number, and refusing it would be deciding something about
    # evidence (SKILL.md:840's ceiling for an unevidenced leg) that this function does not own.
    _probs_stated = [(f"leg_probs[{_k!r}]", _v) for _k, _v in leg_probs.items()]
    for (_a, _b), (_pg, _png) in paired.items():
        _probs_stated.append((f"cond[({_a!r}, {_b!r})] = p({_a} | {_b})", _pg))
        _probs_stated.append((f"cond[({_a!r}, {'!' + _b!r})] = p({_a} | not {_b})", _png))
    for _what, _p in _probs_stated:
        if (isinstance(_p, bool) or not isinstance(_p, (int, float))
                or _p != _p or not 0.0 <= _p <= 1.0):
            raise ValueError(
                f"lattice(): {_what} = {_p!r} is not a probability (0 <= p <= 1 is required). "
                f"Until v78 this function checked the KEYS of values, overrides and cond five "
                f"different ways and never the VALUES, so a percent written for a fraction ran "
                f"straight through the weight loop: p 50 for p 0.50 on both legs took the "
                f"composite 187.500000 -> 132600.000000 (707x), and p = 1.40 made `1 - p` "
                f"NEGATIVE, printing cell weights of -0.200000 in the table the memo shows a "
                f"reader. The renormaliser cannot catch it -- the weights still sum to 1.0. "
                f"State each leg and each conditional branch as a FRACTION: 50% is 0.50.")
    w = {}
    for cell in cells:
        p = 1.0
        for leg in legs:
            inc = leg in cell
            pl = leg_probs[leg]
            for (a, b), (p_given, p_not_given) in paired.items():
                if leg == a:
                    pl = p_given if b in cell else p_not_given
            p *= pl if inc else (1 - pl)
        w[cell] = p
    # v61 / P4.16. `values` was normalised through norm() and `overrides` was not, so an
    # override keyed "mg" instead of "gm" did not REPLACE the gm weight — w.update() added a
    # FOURTH entry that nothing reads, which still counted in Z. The three real cells were
    # then divided by an inflated denominator: composite 20.00 -> 15.00 on equal $20 cells,
    # with the printed weights summing to 0.75 and no error anywhere. Overrides now go
    # through the same norm(), and a key that is not a cell RAISES rather than joining Z:
    # a re-weight naming a cell that does not exist is a mis-specification, not a new cell.
    for k, wt in (overrides or {}).items():
        cell = norm(k)
        if cell not in w:
            raise ValueError(
                f"lattice(): override key {k!r} (normalised {cell!r}) is not one of the "
                f"{len(cells)} cells {cells}. Re-weights name an EXISTING cell; a key that "
                f"matches none of them was silently added to the normaliser until v61, "
                f"understating every real cell. Fix the key or add the leg to leg_probs.")
        w[cell] = wt
    # Z now spans the FULL distribution, empty cell included, so it is 1.0 up to the
    # overrides — until v64 it summed the 2^n - 1 non-empty cells only and the division
    # inflated every one of them (v64 / P8.4). The comment that used to sit on this line
    # asserted the empty cell renormalised into base; it does now, because it is IN the table.
    Z = sum(w.values())
    table = [(c, w[c] / Z, values[c]) for c in cells]
    composite = sum(wt * v for _, wt, v in table)
    return dict(composite=composite, table=sorted(table, key=lambda x: -x[1]))

# ---------------------------------------------------------------- rule 212: Monte Carlo

# v69 / P11.4. THE SCALAR THAT SETS THE ENTIRE DISPERSION OF RULE 212'S MANDATORY QUANTILE
# TABLE WAS BURIED IN A LAMBDA BODY AS THE BARE LITERAL `x * 0.55`, WITH NOTHING ANYWHERE
# SAYING WHAT IT WAS. What the rulebook constrains is the CLIP and only the clip --
# references/valuation.md:146, "drawn continuously between the locked bear and bull rails
# (clipped -- tails beyond the rails are not modeled)"; the corpus says nothing about the
# SCALE, i.e. nothing about how many standard deviations of the driver normal map onto a
# rail. So this number is NOT derived from a rule, and it is stated here rather than implied.
# THE VALUE IS UNCHANGED AT 0.55 -- this fix moved no published number, and the value is the
# owner's call, not the auditor's. What it IMPLIES is now visible instead of buried: the clip
# below binds at |x * SCALE| = 1, so the rails sit at 1 / 0.55 = +/-1.82 sigma, and about 1.2%
# of draws land ON a rail. Sensitivity, measured n=4000 seed=7, varying only this scalar
# across defensible readings of "between the rails": p5 9.5235 -> 10.2139 at 0.40 (+7.2%) and
# -> 8.4010 at 1.00 (-11.8%); p95 16.1826 -> 15.2736 (-5.6%) and -> 17.9888 (+11.2%); the
# rail-pinned share 0.0124 -> 0.069 -> 0.317. The median is stable at 12.67, which is why the
# mandatory mismatch_line does not move and why this was a declaration defect rather than a
# wrong number. Changing it changes both tails of a published table: it is owner-reserved.
MC_DRAW_SCALE = 0.55

def _chol3(rgm, rgc, rmc):
    """Lower Cholesky factor of [[1,rgm,rgc],[rgm,1,rmc],[rgc,rmc,1]], VALIDATED.

    v61 / P4.10. The factorisation used to be inlined in mc() behind two
    `math.sqrt(max(1e-12, ...))` guards, and those guards FAIL OPEN: they do not stop a
    non-positive-definite correlation set or a |rho| > 1, they replace the impossible
    quantity with 1e-12 and carry on. The run then produced a full, clean-looking quantile
    table whose draws are not the stated correlation structure — the same species of silent
    failure as the v32 empty-list return, and worse here because the output is a printed
    diagnostic that a reader has no way to distrust. A correlation set that is not a
    correlation matrix is an INPUT ERROR and is now named as one."""
    for pair, x in (("(g,m)", rgm), ("(c,g)", rgc), ("(c,m)", rmc)):
        if x != x or not -1.0 <= x <= 1.0:
            raise ValueError(
                f"rule 212: correlation rho{pair} = {x!r} is outside [-1, 1] and is not a "
                f"correlation. Until v61 a max(1e-12, 1 - rho^2) guard absorbed it and the "
                f"quantile table printed anyway. State a rho in [-1, 1].")
    d2 = 1.0 - rgm ** 2
    if d2 <= 0:
        raise ValueError(
            f"rule 212: rho(g,m) = {rgm} is perfectly correlated, so the 2x2 leading minor is "
            f"singular and the factor divides by zero. The old max(1e-12, ...) guard turned "
            f"that division into a ~1e6 multiplier on the third driver instead of raising. "
            f"State drivers that are not the same driver twice.")
    l22 = math.sqrt(d2)
    l31, l32 = rgc, (rmc - rgm * rgc) / l22
    d3 = 1.0 - l31 ** 2 - l32 ** 2
    if d3 < 0:
        raise ValueError(
            f"rule 212: the stated correlation set (g,m {rgm} · c,g {rgc} · c,m {rmc}) is NOT "
            f"positive definite — 1 - l31^2 - l32^2 = {d3:.6f} < 0, i.e. no joint distribution "
            f"has these three pairwise correlations. Restate a consistent set (the third "
            f"correlation is bounded by the other two); do not let a quantile table be built "
            f"from it, which is what the max(1e-12, ...) guard did until v61.")
    return l22, l31, l32, math.sqrt(d3)


def mc(inp: Inputs, scen: dict, corr: dict = None, n: int = 10000,
       r_band=(None, None), seed: int = 7, price: float = None,
       locked_base: float = None, single_method_reason: str = None):
    """Post-lock diagnostic (rule 212). Draws each driver continuously between
    the locked bear and bull rails (clipped — tails beyond the rails are NOT
    modeled), correlations stated per pair, r uniform on the beta band.

    *** v61 / P4.23 — THE BASIS LINE SAID SOMETHING THIS FUNCTION CANNOT DO. ***
    rule 212 (`references/valuation.md:146`, memo.md:132) pins the basis to THE LOCKED
    BLEND. This function draws every path through `dcf()` and nothing else, so it CANNOT
    return a locked-blend distribution — and it nonetheless returned
    `basis="DCF (drivers parameterize it directly)"`, a label that reads like a stated
    convention rather than a breach, under a docstring claiming "v40 fixes the line".
    Three ways out were available: (a) silently rescale the DCF draws onto the blend —
    refused, because a DCF distribution multiplied by a constant is not the blend's
    distribution and the arithmetic must not change under a comment; (b) build the blend
    inside mc(), which needs the other three cells' functions, their weights and their
    own draws — a real feature, not a defect repair; (c) SAY WHAT IT IS. (c) is taken.
    The output now states in its own fields that it is DCF-parameterised and is NOT rule
    212's basis, and the rule's own escape — "where a single method is used for a stated
    reason, a mismatch line naming the method and the direction is mandatory" — is
    ENFORCED: `single_method_reason` and `locked_base` are required, because the direction
    cannot be computed without the locked blend to compare against. A caller who wants the
    rule's basis has to build it; a caller who runs the DCF alone now says so in print.

    NEVER sets or moves locked values. Divergence = consistency alarm only.
    scen: {"base": Scenario, "bear": Scenario, "bull": Scenario}
    corr: {("g","m"): rho, ...} for drivers g(growth)/m(margin)/c(capex+da+roic)
    locked_base:          the LOCKED BLEND base value per share — the object rule 212
                          names as the basis, and what the mismatch line measures against.
    single_method_reason: why this run is a single-method (DCF-only) simulation.
    """
    if not single_method_reason or locked_base is None:
        raise ValueError(
            "mc(): rule 212 pins the Monte Carlo basis to the LOCKED BLEND "
            "(references/valuation.md:146), and this function draws every path through "
            "dcf() alone — so what it returns is a DCF-parameterised distribution and NOT "
            "the rule's basis. Until v61 it said so in a `basis` string that read like a "
            "convention. The rule's escape is a stated reason plus a mandatory mismatch "
            "line naming the METHOD and the DIRECTION, so both are now required: pass "
            "`single_method_reason=<why the DCF alone>` and `locked_base=<the locked blend "
            "base per share>` (the direction cannot be computed without it). Both POOL legs "
            "ran this on one cell and reported a median 30% above the locked base.")
    # v66 / P9.7. THE BETA-BAND GUARD BELOW TESTED ELEMENT 0 ONLY -- `r = inp.r if
    # r_band[0] is None else rng.uniform(*r_band)` -- so a HALF-STATED band (None, 0.115)
    # silently fell back to the fixed inp.r and threw the stated upper end away, while the
    # mirror case (0.085, None) raised TypeError out of rng.uniform. The failure was one-sided,
    # which is the worst shape for it: measured at n=1500 seed=7 the stated band gives p50
    # 2.348673 and the half-stated band 2.447057 -- byte-identical to passing no band at all,
    # +4.2% on the median and +9.1% on p5 -- and the mandatory mismatch_line then measures the
    # DCF median against locked_base out of a distribution built on a rate that was never
    # varied. Both ends or neither, decided here rather than by which end was dropped.
    if len(tuple(r_band)) != 2:
        raise ValueError(
            f"mc(): r_band states the rule-128 beta band as exactly two ends (lo, hi); got "
            f"{r_band!r}. Pass (None, None) to hold the rate at inp.r.")
    if (r_band[0] is None) != (r_band[1] is None):
        raise ValueError(
            f"mc(): r_band = {r_band!r} states one end of the beta band and not the other. "
            f"Until v66 only element 0 was tested, so (None, hi) silently DISCARDED the stated "
            f"upper end and drew every path at the fixed inp.r -- byte-identical to passing no "
            f"band at all (p50 2.447057 against the stated band's 2.348673, +4.2%) -- while "
            f"(lo, None) raised. State BOTH ends of the band, or (None, None) to hold the rate "
            f"at inp.r; a half-stated band is a mis-specification, not a band.")
    # v66 / P9.3. THE CORRELATION DICT WAS NORMALISED TO SORTED TUPLES AND THEN READ WITH THREE
    # rho.get(pair, 0.0), so ANY key that did not normalise to exactly ('g','m'), ('c','g') or
    # ('c','m') -- a case slip, a spelled-out driver name, a three-tuple, a fourth driver -- was
    # DROPPED TO ZERO CORRELATION with no error, and _chol3 (the v61/P4.10 validator) only ever
    # inspected the three pairs it found, so an out-of-range rho on an unrecognised pair was
    # never validated either. Measured at n=2000 seed=7: the stated ('g','m'): 0.9 gives p5
    # 1.6983 / p95 3.2510, and the same value under the key ('g','M') gives 1.8962 / 2.9995 --
    # BYTE-IDENTICAL to corr=None, p5 +11.7% and p95 -7.7%, on the tails, which is the only
    # thing the rule-212 quantile table exists to say -- and rho = 1.9, the exact input P4.10
    # was written to refuse, ran clean on a mis-keyed pair. The key set is validated BEFORE the
    # .get()s now, the same way lattice()'s override keys are (v61/P4.16): a correlation naming
    # a pair that is not a pair of these drivers is a mis-specification, not a zero.
    # Found at the same site while fixing P9.3 and closed with it rather than carried: two
    # DIFFERENT keys can normalise to the SAME pair -- ("g","m") and ("m","g") in one dict --
    # and the comprehension below keeps whichever came last, so one stated correlation is
    # silently discarded by the same normalisation. Two statements about one pair is a
    # mis-specification with no admissible reading, so it is named here.
    _CORR_PAIRS = (("c", "g"), ("c", "m"), ("g", "m"))
    _seen = {}
    for _k in (corr or {}):
        try:
            _pair = tuple(sorted(_k))
        except TypeError:                  # unsortable key -> named below, never absorbed
            _pair = None
        if _pair not in _CORR_PAIRS:
            raise ValueError(
                f"rule 212: correlation key {_k!r} (normalised {_pair!r}) is not one of the "
                f"three driver pairs {_CORR_PAIRS}. The drivers are g (growth), m (margin) and "
                f"c (capex+da+roic), and mc() reads exactly those three. Until v66 anything "
                f"else was read as ZERO correlation with no error and never reached _chol3's "
                f"validation: ('g','M') printed a quantile table byte-identical to corr=None "
                f"(p5 1.8962 against the stated set's 1.6983, +11.7%) and a rho of 1.9 on a "
                f"mis-keyed pair ran clean. Fix the key.")
        if _pair in _seen:
            raise ValueError(
                f"rule 212: correlation keys {_seen[_pair]!r} and {_k!r} both name the pair "
                f"{_pair!r}, so one of the two stated correlations is discarded by the "
                f"normalisation and which one survives is dict order. State each pair once.")
        _seen[_pair] = _k
    rng = random.Random(seed)
    base, bear, bull = scen["base"], scen["bear"], scen["bull"]
    # v78 / P11.118, the second site. `blend()` below is a zip, and a zip stops at the SHORTER
    # sequence -- so three rails stating explicit periods of different lengths produced a drawn
    # Scenario whose paths were truncated to whichever rail the draw happened to lean on. v78's
    # length identity inside Scenario cannot see this: each of the three rails is internally
    # consistent, and it is the SET of them that is not one explicit period. Measured on the
    # shipped engine fixture, n=400 seed=7, a seven-year base against a seven-year bull and a
    # FIVE-year bear: the call died with a bare IndexError out of dcf(), because the growth
    # path was mixed against the seven-year bull while the margin path was mixed against the
    # five-year bear. A five-year base and bull against a seven-year bear instead returned a
    # full, clean rule-212 quantile table with p50 1.685249 against 1.775691 (-5.09%) and p5
    # 1.290050 against 1.330947 (-3.07%) -- so WHICH of the two happened was
    # decided by which rail each draw picked, i.e. by the seed: one seed truncated the
    # mandatory table silently and another crashed on the same inputs. Both are refused here,
    # before any draw, for the reason the correlation factorisation above is checked before any
    # draw: a bad input must stop the run before it has produced 10,000 plausible numbers.
    _rail_lens = {_k: len(scen[_k].growth) for _k in ("base", "bear", "bull")}
    if len(set(_rail_lens.values())) != 1:
        raise ValueError(
            f"mc(): the three locked rails state explicit periods of different lengths -- base "
            f"{_rail_lens['base']} years, bear {_rail_lens['bear']}, bull {_rail_lens['bull']}. "
            f"Every draw interpolates the base cell against one rail path by path, and until "
            f"v78 that interpolation was a zip: it stopped at the shorter rail, truncating the "
            f"drawn scenario silently (rule-212 p50 -5.09%, p5 -3.07% measured) on the "
            f"arrangements where the truncation was consistent and raising a bare IndexError "
            f"out of dcf() on the arrangements where it was not, with the seed deciding which. "
            f"Lock the three rails over the same explicit period.")
    rho = {tuple(sorted(k)): v for k, v in (corr or {}).items()}
    # Factor ONCE, before any draw: the correlation set is an input, not a per-path event,
    # and a bad one must stop the run before it has produced 10,000 plausible numbers.
    _l22, _l31, _l32, _l33 = _chol3(rho.get(("g", "m"), 0.0),
                                    rho.get(("c", "g"), 0.0),
                                    rho.get(("c", "m"), 0.0))
    _rgm = rho.get(("g", "m"), 0.0)

    def draws():
        # correlated normals via the validated Cholesky factor above
        g_ = rng.gauss(0, 1); m_ = rng.gauss(0, 1); c_ = rng.gauss(0, 1)
        m2 = _rgm * g_ + _l22 * m_
        c2 = _l31 * g_ + _l32 * m_ + _l33 * c_
        # The clip to [-1, 1] is valuation.md:146's rail; MC_DRAW_SCALE is the scale the
        # rulebook does NOT state, declared at the top of this section (v69 / P11.4).
        return [max(-1, min(1, x * MC_DRAW_SCALE)) for x in (g_, m2, c2)]

    def blend(a, b, t):
        return [x + (y - x) * t for x, y in zip(a, b)] if isinstance(a, list) else a + (b - a) * t

    vals = []
    for _ in range(n):
        zg, zm, zc = draws()
        # The rate is drawn BEFORE the cell is built, because the cell's terminal ROIC now
        # depends on it (v64 / P8.7 below). It used to be drawn after; nothing else moved.
        r = inp.r if r_band[0] is None else rng.uniform(*r_band)
        def mix(attr, z):
            tgt = bull if z > 0 else bear
            return blend(getattr(base, attr), getattr(tgt, attr), abs(z))
        # v64 / P8.7. `term_roic` WAS INTERPOLATED AS IF THE SENTINEL WERE A RATE.
        # `Scenario.term_roic` carries the v60 pin `0 = USE THE DISCOUNT RATE` (218z row 18),
        # and `mix("term_roic", zc)` blended that ZERO against an explicit rail: at a base
        # cell on the sentinel and a rail at 0.12, |z| = 0.5 produced 0.0600 where 0.1050 was
        # meant, a reinvestment charge g/ROIC of 0.3333 against 0.1905 and a per-share
        # 2.8152 against 3.2183 — 12.53% low, silently. Nearer the base cell the same
        # interpolant drove the ROIC BELOW g and dcf() raised naming the wrong cause
        # ("terminal ROIC 0.0149 <= terminal growth 0.0200" when g and ROIC are both fine),
        # so the diagnostic either mis-stated its terminal or refused for a reason that was
        # not the reason. The pin is untouched — its MEANING is resolved on each cell first
        # and the interpolation then runs between two real ROICs, which is what blending a
        # sentinel was always supposed to stand for.
        def _troic(sc):
            return sc.term_roic if sc.term_roic else r
        _tgt_c = bull if zc > 0 else bear
        s = Scenario(rev0=mix("rev0", zg), growth=mix("growth", zg), opm=mix("opm", zm),
                     capex=mix("capex", zc), da=mix("da", zc),
                     capex_pct=base.capex_pct, da_pct=base.da_pct,
                     term_opm=mix("term_opm", zm),
                     term_roic=blend(_troic(base), _troic(_tgt_c), abs(zc)))
        vals.append(dcf(inp, s, r=r)["ps"])
    vals.sort()
    q = lambda p: vals[min(n - 1, int(p * n))]
    p50 = q(.50)
    # v61 / P4.23. The basis is stated as the BREACH it is, not as a convention, and the
    # mismatch line rule 212 makes mandatory is COMPUTED here rather than hand-written in
    # the memo — the direction is the half a hand-written line drops.
    gap = p50 / locked_base - 1
    out = dict(n=n, p5=q(.05), p10=q(.10), p50=p50, p90=q(.90), p95=q(.95),
               mean=sum(vals) / n,
               basis="DCF cell ONLY — NOT rule 212's locked-blend basis (valuation.md:146)",
               basis_is_locked_blend=False,
               single_method_reason=single_method_reason,
               locked_base=locked_base,
               mismatch_line=(
                   f"BASIS MISMATCH (rule 212): simulation run on the owner-earnings DCF cell "
                   f"alone, not the locked blend. Median {p50:,.2f} is {abs(gap):.1%} "
                   f"{'ABOVE' if gap > 0 else 'BELOW'} the locked blend base {locked_base:,.2f}. "
                   f"Reason given: {single_method_reason}"))
    if price:
        out["p_below_price"] = sum(v < price for v in vals) / n
    return out

# ---------------------------------------------------------------- rule 205: ER decomposition

def expected_return_decomposition(oe_yield, growth, mult_change, net_buyback_yield):
    """Mandatory post-lock line: E[r] ~ starting owner-earnings yield + growth
    + annualized multiple change + net buyback yield. Contradiction with the
    DCF is resolved in the memo, never averaged away."""
    # v78 / P11.116. FOUR DECIMAL RATES, ZERO UNIT GUARDS, ON THE ONE LINE RULE 205 MAKES
    # MANDATORY AFTER THE LOCK. Measured: (0.05, 0.03, 0.00, 0.01) gives a total of 0.09, the
    # growth term alone written as a percent -- 3.0 for 0.03, the way every growth table prints
    # it, and the same macro.py-to-here boundary P4.15 named -- gives 3.06, i.e. a 306%
    # expected return printed as rule 205's line, and all four as percent give 9.0. This was
    # the eighth rate entry point in a module that had already fixed the same boundary at seven
    # (P4.15, P8.6), and it survived because the enumeration binds by parameter NAME and this
    # function names its rates in English: the intersection with RATE_PARAMS was empty, so the
    # check that exists to stop exactly this contributed no pairs for it. Both halves are
    # closed -- these guards, and the names, which are declared with RATE_PARAMS above.
    # _assert_decimal_growth is the right one of the three guards for all four terms and
    # _assert_decimal_rate is the wrong one: every term here is SIGNED. A de-rating states a
    # negative mult_change, a net issuer states a negative net_buyback_yield, and a company
    # earning nothing states an oe_yield of zero, so a strictly-positive rate guard would
    # refuse three admissible lines; what is not admissible is a term outside (-1, 1), which
    # is a percent.
    _assert_decimal_growth("expected_return_decomposition(): oe_yield", oe_yield)
    _assert_decimal_growth("expected_return_decomposition(): growth", growth)
    _assert_decimal_growth("expected_return_decomposition(): mult_change", mult_change)
    _assert_decimal_growth("expected_return_decomposition(): net_buyback_yield",
                           net_buyback_yield)
    total = oe_yield + growth + mult_change + net_buyback_yield
    return dict(oe_yield=oe_yield, growth=growth, mult_change=mult_change,
                net_buyback=net_buyback_yield, total=total)

# ---------------------------------------------------------------- discount rate

def cost_of_equity(rf, beta, erp, crp=0.0, size=0.0, illiq=0.0):
    """rf + beta*ERP + CRP + size + illiquidity (rule 124: same-provider ERP/rf
    pairing; size: micro<$300M +2.0pp / small $300M-2B +1.0pp / else 0; illiquidity
    +3.0pp separate condition — ALL of them DECIMALS here: +2.0pp is 0.02.
    Never reverse-engineered).

    v61 / P4.15: the premia in that sentence are quoted in PERCENTAGE POINTS and were
    consumed as decimals, with nothing checking which arrived. A size premium passed as
    2.0 adds 200 points of cost of equity and the function returned it without comment."""
    _assert_decimal_rate("cost_of_equity(): rf", rf)
    _assert_decimal_rate("cost_of_equity(): erp", erp, allow_zero=True)
    _assert_decimal_rate("cost_of_equity(): crp", crp, allow_zero=True)
    _assert_decimal_rate("cost_of_equity(): size", size, allow_zero=True)
    _assert_decimal_rate("cost_of_equity(): illiq", illiq, allow_zero=True)
    return rf + beta * erp + crp + size + illiq

def beta_band(inp: Inputs, scen_base: Scenario, rf, erp, beta, band=BETA_BAND_HALF, crp=0.0,
              size=0.0, illiq=0.0):
    """Rule 128: base value at both band ends (plus centre).

    *** v61 / P4.9 — THE BAND BRACKETED A VALUATION THE RUN NEVER LOCKED. ***
    This function could not take the size or illiquidity premia, so on any name carrying
    either one it rebuilt the rate WITHOUT them and the mandatory rule-128 sensitivity
    bracketed a different valuation than the locked one: measured centre 2.43 against the
    run's own base 2.14, +13.5%, with the two band ends inheriting the same shift. A
    sensitivity around the wrong centre is not a sensitivity. The premia are now passed
    through, AND the centre is asserted to reproduce `dcf(inp, scen_base)["ps"]` — the
    band's job is to move ONE input around the locked value, so a centre that does not
    land on it means the build-up handed here is not the build-up that produced `inp.r`.

    Returns {'lo'|'centre'|'hi': {'beta','r','ps'}, 'beta','band'} — keyed by POSITION in the
    band, never by the beta value itself (v68 / P10.4, below)."""
    centre_r = cost_of_equity(rf, beta, erp, crp, size, illiq)
    # v68 / P10.4. THE MANDATORY RULE-128 SENSITIVITY CAME BACK KEYED BY A ROUNDED FLOAT.
    # `out[round(b, 2)] = ...` made the three band points reachable only by re-deriving the
    # same rounding, so the natural caller index missed OUTRIGHT: at beta 1.10 / band 0.15 the
    # keys are [0.95, 1.1, 1.25] and `out[beta - band]` raises KeyError(0.9500000000000001),
    # because 1.10 - 0.15 is not 0.95 in binary. Worse at a narrow band, where round(x, 2)
    # maps two or three DISTINCT betas onto ONE key and the dict silently COLLAPSES: at
    # band = 0.004 all three of 1.096/1.100/1.104 round to 1.1, `out` holds a single entry --
    # the LAST written, the HIGH end -- and `centre_ps = out[round(beta, 2)]` then read the
    # high end as the centre and the P4.9 assertion below fired with "the band CENTRE prices
    # at 1.6741 but the locked base at inp.r = 0.137000 prices at 1.6767", blaming the build-up
    # for what is a rounding collision. Rule 128 pins the band at +/-0.15, which is why this
    # stayed narrow; it goes live the moment anyone acts on OPEN row P8.44's own note that a
    # caller CAN get both ends with two calls at different band values. The band is now keyed
    # by POSITION -- lo / centre / hi, which is what the three points ARE -- and each entry
    # carries its exact beta and its exact rate, so nothing has to be re-derived to read it and
    # no two points can collide. A band that is not a positive number is refused rather than
    # returned as three copies of the centre.
    if isinstance(band, bool) or not isinstance(band, (int, float)) or not band > 0:
        raise ValueError(
            f"beta_band(): band = {band!r} is not a positive half-width, so the three points "
            f"lo/centre/hi are not three points. Rule 128 states the sensitivity as beta "
            f"+/- {BETA_BAND_HALF} around the locked beta; until v68 the ends were keyed by "
            f"round(b, 2) "
            f"and a band that collapsed them onto the centre key returned a ONE-entry dict "
            f"whose 'centre' was the high end. State the half-width.")
    out = {"beta": beta, "band": band}
    for _label, b in (("lo", beta - band), ("centre", beta), ("hi", beta + band)):
        _r = cost_of_equity(rf, b, erp, crp, size, illiq)
        out[_label] = dict(beta=b, r=_r, ps=dcf(inp, scen_base, r=_r)["ps"])
    locked_ps = dcf(inp, scen_base)["ps"]          # at inp.r — the rate the run locked
    centre_ps = out["centre"]["ps"]
    if abs(centre_ps - locked_ps) > 1e-6 * max(1.0, abs(locked_ps)):
        raise ValueError(
            f"beta_band(): the band's CENTRE prices at {centre_ps:,.4f} but the locked base "
            f"at inp.r = {inp.r:.6f} prices at {locked_ps:,.4f} — the band is bracketing a "
            f"different valuation than the one locked (rule 128). The build-up passed here "
            f"(rf {rf} + beta {beta} x erp {erp} + crp {crp} + size {size} + illiq {illiq} "
            f"= {centre_r:.6f}) does not reproduce inp.r. Pass EVERY premium that built "
            f"inp.r — omitting size/illiquidity was measured at +13.5% of base (v61/P4.9).")
    return out

# ---------------------------------------------------------------- horizon bridge

def bear_exit_multiple(current_fwd, warranted, own_trough_5y, eps_cut, full_scale_cut):
    """Rules 40-44: ceiling = min(current, warranted); floor = 0.75 x own 5-yr
    trough; position = ceiling - (ceiling-floor) * min(1, cut/full_scale);
    floor governs if floor > ceiling. full_scale_cut bracketed [0.10, 0.50]."""
    # v78 / P11.119. BOTH CUTS WERE FAIL-OPEN, WHICH IS THE SHAPE P4.10 NAMES AT THE
    # CORRELATION SITE IN THIS MODULE: the bracket did not STOP an impossible quantity, it
    # REPLACED it and carried on. `full_scale_cut` went through min(0.50, max(0.10, ...)), so a
    # percent written for a fraction was ABSORBED rather than refused -- measured
    # bear_exit_multiple(12.5, 12.0, 8.0, 0.25, 0.40) = 8.25 against the same call with
    # full_scale_cut = 40.0 giving 9.00, +9.1%, because the clamp moved 40.0 to 0.50 -- and
    # `eps_cut` was not checked at all, so eps_cut = 25.0 for 0.25 pinned the bear at its
    # floor, 6.00 against 8.25, minus 27.3%. Both are rule-209 bear-adequacy inputs, so both
    # move the reference the score is built against. The admissible domain is stated first and
    # the rule-40c bracket clamps only INSIDE it: a full-scale cut is a fraction of earnings
    # (the [0.10, 0.50] bracket is a pinned 40c construction and is untouched -- 0.55 still
    # clamps to 0.50, which is P9.62's open question and not this row's), and an EPS cut is a
    # fraction of EPS in [-1, 1], negative where the bear case models EPS GROWTH. The negative
    # end is deliberately kept: P4.8 pinned eps_cut = -0.30 -> the 12.00 ceiling and that
    # clamp is unchanged. Refusing OUTSIDE [-1, 1] costs no expressiveness, which is why this
    # boundary is safe to draw here: every eps_cut at or above the full-scale cut already
    # saturates at min(1, ...) and returns the floor, and every negative one already returns
    # the ceiling, so 25.0 and 1.0 were the SAME answer and only one of them is a fraction.
    # This is NOT P9.62 -- that row asks which value the bracket should take where no
    # qualifying episode exists, and this one is that a quantity outside the domain was moved
    # into it instead of raising.
    _assert_unit_fraction("bear_exit_multiple(): full_scale_cut", full_scale_cut,
                          allow_one=True)
    if (isinstance(eps_cut, bool) or not isinstance(eps_cut, (int, float))
            or eps_cut != eps_cut or not -1.0 <= eps_cut <= 1.0):
        raise ValueError(
            f"bear_exit_multiple(): eps_cut = {eps_cut!r} is not a FRACTION of EPS "
            f"(-1 <= eps_cut <= 1 is required; a 25% cut is 0.25, never 25, and a bear case "
            f"modelling EPS GROWTH states a negative). Until v78 this argument was not checked "
            f"at all and the position term min(1, max(0, eps_cut / full_scale_cut)) absorbed "
            f"whatever arrived: eps_cut = 25.0 for 0.25 pinned the bear exit at its floor, "
            f"6.00 against 8.25 on (12.5, 12.0, 8.0, ., 0.40) -- minus 27.3% on a rule-209 "
            f"bear-adequacy input. Nothing is lost at this boundary: any cut at or above the "
            f"full-scale cut already returns the floor and any negative one already returns "
            f"the ceiling, so state the cut as a fraction.")
    ceiling = min(current_fwd, warranted)
    floor = 0.75 * own_trough_5y
    fsc = min(0.50, max(0.10, full_scale_cut))
    if floor >= ceiling:
        return floor
    # v61 / P4.8. The position term was `min(1.0, eps_cut / fsc)` — capped ABOVE at 1 and
    # unbounded BELOW. Rule 40's clause reads "ceiling - (ceiling - floor) x min(1, EPS cut
    # / full-scale cut)": it INTERPOLATES between the ceiling and the floor, so the
    # fraction is a position in [0, 1] and a negative one walks back out through the top.
    # A bear case modelling EPS GROWTH (eps_cut = -0.30, i.e. a cut of minus thirty
    # percent) returned a bear exit of 15.60 against this function's own stated ceiling of
    # 12.00 — a BEAR exit above the bull exit, with no raise anywhere. Clamped at both
    # ends: no cut means the bear sits AT the ceiling, which is the harshest-rule ceiling
    # and already the right answer for a bear whose earnings do not fall.
    return ceiling - (ceiling - floor) * min(1.0, max(0.0, eps_cut / fsc))

# v61 / P4.24: `valuation_model.horizon_price` was REMOVED here. It was called from nowhere.
# Its formula was `fwd_metric * exit_multiple * (1 + buyback_yield) + distributions`, and
# both of the terms it added beyond the engine's own `ntm_horizon[k] * ex[k]` are already
# accounted for elsewhere in the scored chain:
#   * the net buyback yield — `ntm_horizon` is a PER-SHARE metric measured from the horizon
#     date (f1_engine's INPUTS schema; rule 207b's equity bridge is price / per-share
#     metric; SKILL.md:848's "adjusted for expected share-count change"). A per-share metric
#     at the horizon is divided by the HORIZON share count, so the buyback is inside it
#     already; multiplying by (1 + buyback_yield) charges it a second time. The separate
#     net-buyback term in `expected_return_decomposition` is NOT this term — that
#     decomposition starts from aggregate growth, where the buyback still has to be added.
#   * distributions — `f1_block` adds `divs_window` exactly once, and says so in its own
#     docstring ("hp_prices: horizon prices EXCLUDING dividends; divs added here once").
# So the term is not missing from the engine; the FUNCTION was wrong for the engine's unit,
# and a dead helper that looks load-bearing is its own defect (P4.24's second limb). It is
# deleted rather than wired in — wiring it in would have double-counted both terms.


# ------------------------------------- exit plan (SKILL.md:1088, "Exit plan — printed on every BUY.")
#
# v69 / P11.6. THIS HEADER AND exit_targets()'s DOCSTRING BOTH CITED "rule 223" AS THE
# AUTHORITY FOR THE EXIT PLAN, AND THE ONLY 223 IN THE SHIPPED RULEBOOK SAYS SOMETHING ELSE
# ENTIRELY: SKILL.md:715, "223 (v60). THE PRICE-BLIND WALL IS A PROPERTY OF THE RULEBOOK, NOT
# OF THE LEG" -- verified by grep to be the only 223 in SKILL.md. The collision is historical:
# 223 was a DESIGN-PROPOSAL number for the exit plan (CHANGELOG.md:1357, rule 83, "[223 design
# A]") and v60 then minted rule 223 for the wall, so a leg checking the exit-plan machinery
# against its stated rule landed on the price-blind wall. No number moved; a rule citation that
# names an unrelated rule is the P6.18 class, which this project rated SERIOUS and fixed. The
# live text for the exit plan is SKILL.md:1088 and carries no number, so it is cited by
# location; the provenance is kept as what it actually is, a proposal number, not a rule.
# The citation carries the paragraph's OPENING WORDS as well as its line number, because a
# bare line number is a snapshot: the corpus is edited between releases and this paragraph
# moved two lines during the pass that wrote this comment. The words are what a reader
# searches for; the number is only a hint at where to start.

def _interp(x, table):
    """Anchor tables read as continuous piecewise-linear (rule 61); top band flat.

    *** v61 / P4.5 — NaN USED TO RETURN 0.0, WHICH IS THE PROHIBITED READING. ***
    An unresolvable input arriving here (a division by zero upstream, a missing cell, a
    NaN locked bull) was scored as the LOWEST band of the table — maximally unfavourable —
    which is exactly what rule 209a(iii) and `f1_at_price`'s own docstring below forbid in
    the same words: "not 10, and not 0 — zero is a penalty; the quantity is unmeasurable,
    which is a different thing". Measured on a NaN locked bull: F1 4.6 against 7.5, and
    the run printed a score rather than a failure. The n/m branch is the mechanism for a
    genuinely undefined leg; a NaN reaching the TABLE is an input defect, and it raises."""
    if x != x:  # NaN
        raise ValueError(
            "anchor-table lookup received NaN. Scoring it 0.0 (the v34 defect at the other "
            "end of the same rule) treats an UNMEASURABLE quantity as maximally unfavourable, "
            "which rule 209a(iii) prohibits — measured at F1 4.6 against 7.5 on a NaN locked "
            "bull. Resolve the input: a NaN here means an upstream division by zero or an "
            "unresolved cell. Where the leg is genuinely undefined, route it through the n/m "
            "branch (price <= bear), which redistributes the weight instead of penalising it.")
    if x <= table[0][0]:
        return table[0][1]
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x1 > x0 else y1
    return table[-1][1]

T_HOLD = [(-0.10, 0), (-0.10 + 1e-9, 2), (0.0, 4), (0.06, 5), (0.12, 6), (0.18, 7), (0.25, 8), (0.35, 9), (0.45, 10)]
T_INT  = [(-0.20, 0), (-0.20 + 1e-9, 2), (-0.05, 4), (0.05, 5), (0.15, 6), (0.25, 7), (0.35, 8), (0.45, 9), (0.60, 10)]
# v37 / rule 209b (C2, entry #13). The old table was [(0.5, 0), (0.5+1e-9, 2), ...] --
# a STEP at ratio 0.5 with a flat zero beneath it. Combined with the n/m branch that
# fires when price >= bull, that made F1 DISCONTINUOUS AND NON-MONOTONE in the locked
# bull: every bull in (price, price + 0.5*(price-bear)] scored 0 at a 15% weight, while
# a bull one cent BELOW price went n/m and recovered E / 0.85. Measured on the POOL pair:
# locked bull $188.16 -> F1 3.0, locked bull $187.20 -> F1 3.5. A WORSE bull scored HIGHER.
# The table is now continuous through the origin and the above-bull case is scored by the
# defined branch (floored at 0), not redistributed. n/m survives for price <= bear ONLY,
# which is the case scoring.md's justification was actually written about.
T_ASYM = [(0.0, 0), (0.5, 2), (1.0, 4), (1.5, 5.5), (2.0, 7), (3.0, 8.5), (4.0, 10)]

def f1_at_price(price, values, hp_prices, probs, divs, cap_bound):
    """F1 at a given price. In range: 0.60 hold + 0.25 intrinsic + 0.15 asymmetry.

    *** v34 FIX — the script contradicted the rulebook and the gap was 1.05 of E. ***
    Through v33 this function scored an out-of-range asymmetry leg at 0.0 x 0.15, while
    scoring.md and SKILL.md rule 209a(iii) mandate that an UNDEFINED asymmetry redistributes
    pro-rata onto the two return legs and explicitly PROHIBIT zero-leg scoring ("not 10, and
    not 0" — zero is a penalty; the quantity is unmeasurable, which is a different thing).
    Found by the route-(c) leg of the v33 acceptance pair, which measured both readings on the
    same run: 6.99 (redistribution, the rule) vs 5.94 (zero-leg, this script). It printed both
    and flagged that the rulebook did not name the governing treatment. v34 names it, and this
    is the code catching up to it.

    *** v37 FIX (rule 209b, C2 from entry #13) — the two branches used to CROSS. ***
    v34/v35 removed the zero-leg haircut from the n/m branch and left the defined branch's
    table bottoming out at 0 beneath ratio 0.5, so the haircut survived as a DISCONTINUITY
    at bull ~ price and F1 stopped being monotone in the locked bull. The POOL acceptance
    pair landed on opposite sides of it and the artefact cancelled most of a real 8.5%
    base-value gap. From v37 the sides are asymmetric BY CASE, which is what scoring.md's
    reasoning actually says:

      price <= bear  -> n/m, 0.15 redistributes 0.706/0.294. The market sits under even the
                        pessimistic case: FAVOURABLE, and genuinely unmeasurable. Zero-leg
                        scoring stays prohibited here (209a(iii)).
      price >  bear  -> DEFINED. ratio = (bull - price) / (price - bear), positive below the
                        bull and negative at or above it; T_ASYM is continuous through the
                        origin and floors at 0. An above-bull price is not unmeasurable --
                        it is maximally unfavourable, and it is scored that way.

    *** v64 / P8.3 — AND THE RULE-206 CAP WAS THE SECOND TERM THIS FUNCTION DID NOT CARRY. ***
    P3.2 fixed the missing dividend here in v60; the leading-indicator cap on E (rule 206,
    `f1_block`'s `cap_bound`) was still absent, so the two F1s went on disagreeing on any
    cap_bound run. `exit_targets` solves against THIS function, and on a cap_bound run it
    published a buy price and a T1 at which the run's own `f1_block` chain scores 1.20 and
    0.20 BELOW the target it named them for. Under the cap E <= 6.0, so the maximum
    attainable total is 4.2 + 0.3Q and at Q = 2.0 no price reaches 6.0 or 5.0 at all. The
    flag is carried here and applied exactly as f1_block applies it, so the structural
    identity `f1_at_price(p, ...) == f1_block(p, ...)["f1"]` holds for BOTH values of it —
    which is the only check that keeps these two F1s from drifting apart a third time.
    """
    # v60: `divs` WAS ABSENT. The scored chain's `f1_engine.f1_block` uses
    # (hp + divs - price)/price and this used (hp - price)/price, so every delivered
    # buy/T1/T2 price answered a DIFFERENT EQUATION than the score it is named for.
    # With divs = 2.50 on a $100 stock: E 7.3786 here against 7.5929 there — 0.15 of
    # total score, and `exit_targets` returned a buy price at which the run's own
    # chain scores 6.14, not 6.00.
    # v64 / P8.5: and then v60 DEFAULTED it to 0.0, which is the `i.get("divs_window", 0.0)`
    # pattern P4.1 had just been fixed by making a hard KeyError — the repair reinstated the
    # defect one function along. Omitting divs_window = 2.50 moved the published buy price
    # $1.45 (103.26 -> 101.81) and the engine scored 6.17 at the price this function called
    # the score-6.0 price. A zero dividend is a FACT and is stated as 0.0; it is not the
    # absence of the argument. `divs` is REQUIRED now, exactly like `price`.
    # v66 / P9.6. BOTH SUMS ITERATED `for k in probs` -- THE CALLER'S DICT, NOT THE SCENARIO
    # SET -- so a probs dict missing a scenario key quietly shrank E instead of raising, while
    # f1_engine.f1_block iterates `for k in SCEN` and raises KeyError on the same input. This
    # is the module's SECOND F1 implementation and constants.conformance_report() calls it,
    # i.e. the rule-214 gate ran through it. Measured on values 78/120/160, hp 85/125/150,
    # $2.50 divs at $100: full probs give E = 7.518994 and probs missing 'bull' give E =
    # 4.676136 with no raise -- 2.84 of E, 1.99 of the Investment Opportunity Score. It also
    # meant P8.3's structural identity f1_at_price == f1_block['f1'], installed to stop these
    # two F1s drifting apart a third time, held only for well-formed probs and broke silently
    # otherwise. v61/P4.7's assert_distribution guarded both entry points into run() and not
    # this one; it is the same test, called here, and the iteration set is now SCEN.
    # (f1_engine is imported inside the function because it imports THIS module at the top --
    # the same lazy import exit_targets() uses below, for the same cycle.)
    import f1_engine as _engine
    _engine.assert_distribution(probs, "f1_at_price()")
    pw6 = sum(probs[k] * (hp_prices[k] + divs - price) / price for k in _engine.SCEN)
    pwiv = sum(probs[k] * values[k] for k in _engine.SCEN)
    hold_s = _interp(pw6, T_HOLD)
    int_s = _interp(pwiv / price - 1, T_INT)
    if price > values["bear"]:
        asym = _interp((values["bull"] - price) / (price - values["bear"]), T_ASYM)
        from constants import E_HOLD, E_INT, E_ASYM
        e = E_HOLD * hold_s + E_INT * int_s + E_ASYM * asym
    else:
        # price <= bear: asymmetry n/m -> pro-rata redistribution, rule 209a(iii). NEVER 0.0 x 0.15.
        # Weights come from constants.py, derived, never hand-typed: hand-typing 0.706/0.294
        # is what put this number in three files at once and is why they drift.
        from constants import E_HOLD_NM, E_INT_NM
        e = E_HOLD_NM * hold_s + E_INT_NM * int_s
    # v64 / P8.3. THE CAP WAS NOT HERE AT ALL. `f1_engine.f1_block` applies min(e, E_CAP)
    # when rule 206's leading-indicator cap binds, and this function — the one the exit plan
    # solved against — had no cap_bound parameter, so it returned an UNCAPPED E and every
    # target was solved against a curve the scored chain does not have. On a cap-bound run
    # with Q = 4.0 the capped total plateaus at 0.70 x 6.0 + 0.30 x 4.0 = 5.40 and no price
    # reaches 6.0 — the answer is "no BUY" — and the old code printed an entry at $102.51.
    # REQUIRED, not defaulted to False: a default would make the cap-bound run the silent case.
    from constants import E_CAP
    return min(e, E_CAP) if cap_bound else e

def exit_targets(run_inputs, q_score, cap_bound, wE=0.70, wQ=0.30,
                 targets=(6.0, 5.0, 4.0), step=0.01, others_contrib=None):
    """The exit plan (SKILL.md:1088, "Exit plan — printed on every BUY."), re-weighted v33.
    Solve the prices at which the total score reaches each target, Factor Q held at the run's
    value.
    Provenance: design A of proposal 223, CHANGELOG rule 83. v69 / P11.6 — this line used to
    cite that proposal number as a RULE, and the rulebook's rule of that number is the
    price-blind wall (SKILL.md:715), an unrelated rule. The exit plan's live text carries no
    number, so it is cited by location. See the section header above.
    Weights v6 (owner-set 2026-08-29, v33): Score = 0.70E + 0.30Q. TWO factors.
      run_inputs = the run's own f1_engine INPUTS dict (the schema at the top of
                   f1_engine.py). REQUIRED, and it replaces the v33-era
                   (values, hp_prices, probs, divs) quadruple — see v64 / P8.28 below.
      q_score = Factor Q (durability, terminal & structural risk), weighted wQ = 0.30
      cap_bound = rule 206's leading-indicator cap on E. REQUIRED (v64 / P8.3).

    *** v33 BREAK — `others_contrib` IS GONE. ***
    Factors M and S no longer exist (SKILL.md rules 205-206): S's receptivity moved into
    the convergence fraction c, M's acceleration into the scenario growth paths, its
    dispersion and revisions into the year-1 anchor, and its leading-indicator divergence
    into a cap on E. Passing a v31-era others_contrib adds weight for factors that are no
    longer in the score and inflates every target -- so it now RAISES rather than being
    silently absorbed. Callers must drop the argument.
    The convergence fraction c lives upstream, inside hp_prices -- run this once per c
    when producing the mandatory c = 1/6 / 1/3 / 1/2 sensitivity.
    Returns {target: price or None}.
    v16 fix: the score-vs-price curve is NOT monotone at the bear boundary (asymmetry
    drops to 0 below the bear value), so a bisection can land on a spurious root far
    below the bear value. We scan downward from 1.5 x bull and return the HIGHEST price
    at which the score first reaches the target (the crossing the exit plan means);
    None where no price in (0.5 x bear, 1.5 x bull) reaches it — the memo then says so.
    Buy price = the 6.0 solution; T1 = 5.0 (sell half); T2 = 4.0 (sell the rest).

    *** v64 / P8.28 — THE TARGETS WERE NOT THE PRICES THE RULE DEFINES THEM AS. ***
    Rule 40's base exit is (1 - c) x current_fwd + c x warranted with current_fwd =
    price / ntm_today, so EVERY exit multiple — and with it every horizon price — is a
    function of the price being tested. This function was handed the run's `hp_prices`,
    computed once at the run's OWN price, and held them FIXED while it varied the price.
    On the shipped fixture (test_engine.py INPUTS(), F1 6.0 at $100, Q 6.0) it printed
    T1 $108.74 and T2 $118.01, at which re-scoring the run gives 5.23 and 4.53; the prices
    at which the run actually scores 5.0 and 4.0 are $111.82 and $126.67. 2.8% and 7.3%
    LOW, one-directional for every name and every c < 1 because hp rises with price — the
    position is sold early, every time.
    (The register's row P8.28 states $112.01 and $126.58 for those two. That pair solves
    against the ROUNDED 1-dp `core["f1"]`, which quantises the curve into 0.07-wide
    plateaus; this solves against `e_uncapped`, because a published target price may not
    depend on a display rounding. At $112.01 the run scores 4.98572, so $112.01 is not the
    score-5.0 price. Both readings agree the old numbers were low and by how much.) Rule 40's own consistency clause ("a refresh scoring
    below 4.0 at the current price is itself the T2 exit") requires the refresh path and the
    T2 path to coincide, and they did not.
    The scan now RE-RUNS `f1_engine.run()` at each candidate price with `current_mult`
    re-derived as price / ntm_today["base"], so current_mult, all three exit multiples, the
    horizon prices, the adequacy test and the cap are the run's own — one F1 implementation
    in the solve path, which is the other half of P3.2's lesson. It is slower and it is the
    only thing that makes the round trip close.

    WHERE THE ENGINE REFUSES A CANDIDATE PRICE. run() legitimately raises on some prices
    (C18's inverted cap, rule 209's n/m backstop) — on this fixture every price above ~$132
    inverts, because current_mult scales with price while the 75th-percentile cap does not.
    Those prices are not scored low, they are UNSCORABLE, and the scan records them instead
    of scoring them. That is safe ONLY where the crossing is strictly interior to the
    admissible region, so it is checked: if a target's answer is the highest admissible
    price scanned, the true crossing may lie inside the refused region (or above `hi`) and
    the function RAISES with the engine's own refusal rather than returning a number that
    looks solved. A refusal that provably cannot touch an answer does not stop the plan.
    *** v64 / P8.3 — and the cap that was never in the solve path. *** The pre-v64
    `f1_at_price` carried no rule-206 leading-indicator cap, so on a cap_bound run this
    returned prices for targets the run cannot reach: on the engine's own $100 fixture with
    cap_bound=True and Q = 2.0 it published {6.0: 90.56, 5.0: 98.46, 4.0: 107.05}, and
    $90.56 scores 0.70 x 6.0 + 0.30 x 2.0 = 4.80 on the run's own f1_block chain — 1.20
    below the 6.0 it is named for. Under the cap the maximum attainable total is 4.2 + 0.3Q,
    so at Q = 2.0 the 6.0 and 5.0 targets have NO solution and this function owes None by its
    own docstring. It bit every run with Q < 6.0 — the HOLD/SELL memos, which SKILL.md:1078
    says "print the buy price only", so the one number they print was the wrong one. The
    re-run above closes it structurally: the cap is applied by the engine's own chain, at
    every candidate price, rather than by a second implementation of the score."""
    if others_contrib is not None:
        raise TypeError(
            "exit_targets(): `others_contrib` was removed in v33 -- Factors M and S no longer "
            "exist (rules 205-206). Passing it inflates every target. Drop the argument.")
    # v64 / P8.5. `divs` used to be a parameter of this function DEFAULTED TO 0.0. It is now
    # read out of the run's own inputs, where `divs_window` is required and KeyErrors (P4.1) —
    # the same guarantee with one fewer place for the two to disagree. Read here, before the
    # scan, so the KeyError names this function rather than surfacing 14,000 runs deep.
    if "divs_window" not in run_inputs:
        raise KeyError(
            "exit_targets(): run_inputs has no `divs_window`. It is a REQUIRED input of the "
            "engine's own schema and it feeds the holding-period leg, 60% of E. Until v64 "
            "this function took a `divs` argument DEFAULTED TO 0.0 — the "
            "i.get('divs_window', 0.0) pattern P4.1 had just been removed one function along "
            "— and omitting $2.50 on a $100 stock moved the published buy price $1.45 "
            "(103.26 -> 101.81), with the engine scoring 6.17 at the price this function "
            "called the score-6.0 price. A zero dividend is stated as 0.0.")
    # v64 / P8.3. cap_bound is REQUIRED here and is asserted against the run's own inputs:
    # solving a capped run's exit plan on the uncapped curve is the defect, and taking the
    # flag from two places without checking them is how it would come back.
    if "cap_bound" in run_inputs and bool(run_inputs["cap_bound"]) != bool(cap_bound):
        raise ValueError(
            f"exit_targets(): cap_bound={cap_bound!r} contradicts run_inputs['cap_bound']="
            f"{run_inputs['cap_bound']!r}. Rule 206's cap moves the whole curve (a capped run "
            f"with Q = 4.0 plateaus at 5.40 and has NO 6.0 price); the exit plan and the "
            f"scored chain must be solving the same one.")
    import f1_engine as _engine
    from constants import E_CAP
    i0 = dict(run_inputs, cap_bound=cap_bound, with_sensitivities=False)
    ntm_base = i0["ntm_today"]["base"]
    locked = _engine.run(i0)["locked"]
    cache = {}

    def score_at(p):
        """(True, score) where the engine scores `p`; (False, message) where it REFUSES."""
        if p not in cache:
            try:
                r = _engine.run(dict(i0, price=p, current_mult=p / ntm_base))
            except ValueError as refusal:      # the engine's own refusal class, not a catch-all
                cache[p] = (False, str(refusal))
            else:
                e = r["core"]["e_uncapped"]
                cache[p] = (True, wE * (min(e, E_CAP) if cap_bound else e) + wQ * q_score)
        return cache[p]

    out = {}
    hi, lo = round(1.5 * locked["bull"], 2), 0.5 * locked["bear"]
    n = int((hi - lo) / step)
    for tgt in targets:
        found, top_admissible, first_refusal = None, None, None
        for k in range(n + 1):
            p = round(hi - k * step, 2)
            scored, v = score_at(p)
            if not scored:
                first_refusal = first_refusal or v
                continue
            if top_admissible is None:
                top_admissible = p
            if v >= tgt:
                found = p
                break
        if top_admissible is None:
            raise ValueError(
                f"exit_targets(): the engine refused EVERY price in the scan range "
                f"[{lo:,.2f}, {hi:,.2f}], so no target has been explored at all. First "
                f"refusal: {first_refusal}")
        if found is not None and found == top_admissible:
            raise ValueError(
                f"exit_targets(): target {tgt} is first met at {found:,.2f}, which is the "
                f"HIGHEST price the scan could score — so the crossing may lie above it, "
                f"inside the region the engine refused or above the scan ceiling "
                f"{hi:,.2f}. Returning it would state a target the scan did not bracket. "
                f"Widen the range or resolve the refusal"
                + (f": {first_refusal}" if first_refusal else "."))
        out[tgt] = found
    return out
