"""
pipeline/receptivity.py — the THREE STRUCK INPUTS of rule 200's `c` axis (v44).

WHY THIS EXISTS. Rule 200 scores route (c)'s receptivity axis at HALF WEIGHT because three
of its inputs had no admissible public source: estimate revisions, short interest, and the
five-year multiple percentile. Every route-(c) run this project has ever done carried that
half-score. It is not a small thing — `c` enters E directly.

Composio closes all three. `COMPOSIO_SEARCH_FINANCE` needs no authentication and is live now;
`TWELVE_DATA_EPS_REVISIONS` / `TWELVE_DATA_EPS_TREND_ACTION` and `POLYGON_GET_SHORT_INTEREST`
need one provider API key each.

--------------------------------------------------------------------------------------------
THE DIVISION OF LABOUR, which is the whole point of this module.

A pipeline module cannot call an MCP tool. That is not a limitation to work around — it is
the correct seam. The runner FETCHES (one named tool call, arguments fixed by this module's
`REQUESTS` table) and this module DECIDES (percentile, breadth, days-to-cover, the `c`
contribution). Nothing about the reading is left to the caller's discretion, which is what
217b requires and what the MUSA legs did not do when they hand-rolled sourcing.

So: `plan(ticker, as_of=...)` returns the exact calls to make. `read_*` takes each raw payload
AND THE ANALYSIS DATE and returns a decided number with its provenance. `receptivity()`
combines them or RAISES. All three readers require the as-of date since v67 (P10.6): every
vendor window here ends at NOW, so the reader is the only place the window can be closed.

--------------------------------------------------------------------------------------------
THE PRICE-BLIND WALL APPLIES TO THIS MODULE (rule 3b / the route-(c) lock line).

`COMPOSIO_SEARCH_FINANCE` RETURNS A PRICE. `multiple_percentile` is therefore a POST-LOCK
instrument and `plan()` refuses to emit it while `phase="pre_lock"`. This is the same failure
shape as the envelope test: a quantity that is perfectly legitimate after the lock and
contaminating before it. `envelope.py` solved it by never returning a level; here the level IS
the answer, so the gate is the phase instead. A run that calls this before its lock line has
broken the wall whether or not it looked at the number.
"""

import re as _re

RAISE = "receptivity."


class Raise(Exception):
    """A named refusal. 217b: report the code and stop; never hand-source around it."""
    def __init__(self, code, detail=""):
        self.code, self.detail = RAISE + code, detail
        super().__init__(f"{self.code}: {detail}")


# v67 · P10.6. OF THE THREE STRUCK-INPUT READERS `c` IS BUILT FROM, EXACTLY ONE TOOK `as_of`.
# `read_revisions` filtered on it and stated the doctrine in its own docstring -- "THE ROW IS
# SELECTED BY DATE, NEVER BY POSITION" -- while `read_multiple_percentile(payload,
# current=None)` and `read_short_interest(payload, adv_shares=None)` had no as-of parameter at
# all, and `plan()` had none either. So one sibling refused to read its own future and the
# other two could not do anything else: on 365 weekly bars running 100 -> 300 by 2024-06-30 and
# then down to 97.84 by 2026, a 2024-06-30 backtest read percentile 0.0 on n=365 with current
# 97.84, where the reading at that date is 99.6 on n=261 with current 300.2 -- the expectation
# bar read as the BOTTOM of its five-year range when it was the TOP, and short interest read
# off a 2026 settlement. `c` is one of three votes on rule 205's rung and `c` enters E directly.
# The doctrine is extended to both siblings here: every reader takes the analysis date, filters
# on it, and REFUSES without it, in the same shape `primitives.require_as_of` refuses.
_ISO_DATE = _re.compile(r"^\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])(?:\b|$)")


def _asof(as_of, where):
    """The analysis date as 'YYYY-MM-DD'. A date nobody supplied is not a date."""
    if as_of is None or as_of == "":
        raise Raise("as_of_required",
                    f"{where} needs the analysis date: it SELECTS which bars are readable, so "
                    f"it selects the reading. Defaulting to the end of the fetched payload is "
                    f"how a backtest reads its own future — pass the analysis date "
                    f"('YYYY-MM-DD').")
    s = str(as_of)
    if not _ISO_DATE.match(s):
        raise Raise("bad_as_of",
                    f"{where} was handed as_of={as_of!r}, which is not an ISO date. Every "
                    f"filter in this module is a STRING comparison against it, and '2024-6-1' "
                    f"sorts after '2024-06-30' — pass 'YYYY-MM-DD'.")
    return s[:10]


# ---------------------------------------------------------------- what the runner must call
REQUESTS = {
    # STRUCK INPUT #1 WAS ALREADY CLOSED AND NOBODY NOTICED. Alpha Vantage's
    # EARNINGS_ESTIMATES -- which RULE 200b ALREADY MAKES MANDATORY on route (c), and which
    # `consensus.py` has been caching since v38 -- carries
    # `eps_estimate_revision_up_trailing_30_days` / `..._down_...` and
    # `eps_estimate_average_30_days_ago`. The revision counts have been sitting in the
    # consensus cache of every route-(c) run this project has done, while rule 200 halved
    # `c` for want of a source. NO NEW KEY, NO NEW CALL, NO MARGINAL COST.
    #
    # Twelve Data's /eps_revisions and /eps_trend both 403 on anything below its `ultra`
    # plan, so the toolkit is NOT a free route to this input. It is recorded here as the
    # richer paid alternative, not as the default.
    "revisions": dict(
        toolkit="alpha_vantage(direct)", tool="EARNINGS_ESTIMATES",
        args=lambda t: {"symbol": t}, phase="any",
        closes="estimate revisions — struck input #1, ALREADY MANDATORY under 200b"),
    "short_interest": dict(
        toolkit="polygon", tool="POLYGON_GET_SHORT_INTEREST",
        args=lambda t: {"ticker": t, "limit": 24}, phase="any",
        closes="short interest and days-to-cover — struck input #2"),
    "multiple_percentile": dict(
        toolkit="composio_search", tool="COMPOSIO_SEARCH_FINANCE",
        args=lambda t: {"query": t, "window": "5Y"}, phase="post_lock",
        closes="five-year multiple percentile — struck input #3"),
}


# ROUTE (a) SERVES ALL THREE FROM FACTSET, AND THIS MODULE USED TO IGNORE THAT.
# Rule 217b MANDATES calling `receptivity.plan()`. Rule 220 pins every route-(a) field to
# FactSet/EDGAR. Until v59 this function was hard-coded to Alpha Vantage / Polygon /
# Composio, so **the mandated call returned a plan that VIOLATED the pin** — two of my own
# rules contradicting each other, and neither gate noticed. Leg A hit it (C-5) and had to
# decide on its own which rule won.
ROUTE_A_REQUESTS = {
    "revisions": dict(toolkit="factset_pw", tool="estimate-history",
                      args=lambda t: {"slug": "estimate-history", "ticker": f"{t}-US"},
                      phase="any", closes="Num Up / Num Down, monthly, 5 years"),
    "short_interest": dict(toolkit="factset_pw", tool="ownership-summary",
                           args=lambda t: {"slug": "ownership-summary", "ticker": f"{t}-US"},
                           phase="any", closes="days-to-cover and % of float"),
    "multiple_percentile": dict(toolkit="factset_pw", tool="estimate-history",
                                args=lambda t: {"slug": "estimate-history", "ticker": f"{t}-US"},
                                phase="post_lock",
                                closes="P/E (x) monthly, 5 years — the REAL multiple percentile"),
}


# v67 · P10.6, the plan's own limb. THE TWO WINDOWED CALLS THIS FUNCTION MANDATES ARE
# {'window': '5Y'} AND {'limit': 24}, AND BOTH WINDOWS END AT NOW. `plan()` took no as-of, so
# the analysis date was nowhere in the mandated call and nothing downstream of it could tell a
# 2024 run's payload from a 2026 one.
#
# THE BOUND IS APPLIED AT THE READ, AND THAT IS NOT A COMPROMISE. Neither vendor window can be
# closed from here without asserting a query parameter this project has not verified against
# the live tool -- and swapping an unverified default for an unverified argument is not a fix
# (rule 221: the search SELECTS, the document VERIFIES). So the plan CARRIES the analysis date
# and names the bound, and all three `read_*` functions REFUSE without it and filter on it.
# `as_of=None` is a LIVE plan and says so in the row: the vendor window ending at now is then
# the correct window, exactly as `sources.truncate_series(at=None)` is correct on a live run.
# It is not a licence to read an undated payload — the readers still refuse.
def plan(ticker, phase="post_lock", route="c", as_of=None):
    """The exact calls the runner makes, FOR THE NAMED ROUTE, AS OF A STATED DATE.

    `phase="pre_lock"` omits every price-bearing request. That omission is the wall.
    `route="a"` returns the FactSet pages, because rule 220 pins them there and a plan that
    contradicts the pin is worse than no plan.
    `as_of` is the analysis date. Each row carries it and the bound its reader must apply;
    omitted, the row says LIVE, and the reader still refuses to read without one."""
    if phase not in ("pre_lock", "post_lock"):
        raise Raise("bad_phase", phase)
    if route not in ("a", "b", "c"):
        raise Raise("bad_route", route)
    asof = _asof(as_of, "plan") if as_of is not None else None
    table = ROUTE_A_REQUESTS if route in ("a", "b") else REQUESTS
    out = []
    for key, r in table.items():
        if r["phase"] == "post_lock" and phase == "pre_lock":
            continue
        # v78 / P11.140 · `phase` WAS NOT ON THE ROW, AND C13'S PHASE-CONTRADICTION LIMB READS
        # IT. A plan row carried eight keys and the phase this table assigns each request was not
        # among them, so `crossrules.check`'s lookup answered None on every row and the guard
        # written for "two mandated calls assign one field opposite phases" — the exact v60
        # contradiction, `short_interest` planned pre-lock against a post-lock pin — was never
        # entered on any of the three routes. Measured: the contradiction planted on the plan
        # table and C13 returned ZERO problems, and planted on the other route, zero again; the
        # surviving sibling limb fires only in the mirror direction, where the REGISTRY moves.
        # The phase is the table's own, indexed and not defaulted, so a request row that declares
        # no phase is a broken table rather than a row that quietly opts out of the comparison.
        out.append(dict(key=key, toolkit=r["toolkit"], tool=r["tool"], route=route,
                        phase=r["phase"],
                        arguments=r["args"](ticker), closes=r["closes"], as_of=asof,
                        bound=(f"the vendor window ends NOW; the reader TRUNCATES at {asof} — "
                               f"pass as_of={asof!r} to the `read_*` that consumes this row"
                               if asof else
                               "LIVE RUN: no as-of supplied, so the vendor's window ending now "
                               "IS the window. The reader still requires the analysis date.")))
    return out


# ---------------------------------------------------------------- input 3 · multiple percentile
def _closes(payload, asof):
    """The 5Y weekly closes AT OR BEFORE `asof`, as (date, price), oldest first.

    v67 · P10.6. This returned BARE PRICES IN PAYLOAD ORDER and used the date field for one
    thing only -- de-duplicating the bare quote the feed repeats -- so the only date comparison
    in the whole reader was a row against itself. The dates are kept, checked, filtered and
    SORTED here, so `read_multiple_percentile` can select by date instead of by position."""
    g = (((payload or {}).get("data") or {}).get("results") or {}).get("graph") or []
    seen, out = set(), []
    for row in g:
        d, p = row.get("date"), row.get("price")
        if d is None or p is None or d in seen:
            continue                      # the feed repeats the last bar as a bare quote
        # v67 · P10.6. AN UNDATED BAR CANNOT BE PLACED RELATIVE TO THE ANALYSIS DATE, and the
        # old reader did not need it to be: it took the last element of the list. A bar whose
        # date this module cannot compare is not a bar it can admit into an as-of window, and
        # dropping it silently would leave the percentile short of its own denominator.
        if not _ISO_DATE.match(str(d)):
            raise Raise("undated_series",
                        f"a 5Y weekly bar carries date={d!r}, which is not an ISO date, so it "
                        f"cannot be placed at or before the as-of date. The percentile is read "
                        f"BY DATE now, never by position — fix the parse or report this.")
        seen.add(d)
        out.append((str(d)[:10], float(p)))
    out = [dp for dp in out if dp[0] <= asof]
    out.sort(key=lambda dp: dp[0])
    return out


def read_multiple_percentile(payload, current=None, as_of=None):
    """Where the level AT THE ANALYSIS DATE sits in its own five-year distribution.

    Returns the percentile of `current` among the 5Y weekly closes. Reported on the PRICE
    series, which is the multiple series up to the denominator — and the denominator is
    constant across the comparison only if earnings were flat, which they are not. SO THIS IS
    A PRICE PERCENTILE AND IS LABELLED ONE. Rule 200's input is the multiple percentile; the
    honest conversion needs a trailing-EPS series the free feed does not carry, so the run
    either supplies one (`eps_series`, same dates) or takes the price percentile WITH THE
    SUBSTITUTION NAMED. Never assert below your resolution: an unlabelled price percentile
    presented as a multiple percentile is exactly that error.

    `as_of` IS REQUIRED, on `read_revisions`' precedent: it bounds the distribution AND selects
    the level compared against it, so it selects the answer."""
    # v67 · P10.6. `cur = ... else px[-1]` READ TODAY'S LEVEL AS THE LAST ELEMENT OF A LIST, in
    # the same module whose sibling reader sorts by `settlement_date` before taking its last
    # row and whose other sibling's docstring says "THE ROW IS SELECTED BY DATE, NEVER BY
    # POSITION". Two consequences, both measured. (1) The window had no upper bound: at
    # as_of=2024-06-30 on 365 weekly bars it compared the 2026 close against all 365 of them
    # and returned percentile 0.0, n=365, current 97.84 -- BOTTOM of the range -- where the
    # reading at that date is 99.6 on n=261 with current 300.2, the TOP. That is one of the
    # three votes rule 205 moves a rung on, flipped end to end. (2) The answer depended on
    # PAYLOAD ORDER: the same 260 observations gave 99.6 ascending and 0.0 newest-first, so two
    # legs of one acceptance pair could disagree on nothing but the order the vendor replied in.
    asof = _asof(as_of, "read_multiple_percentile")
    px = _closes(payload, asof)
    if len(px) < 200:
        raise Raise("thin_series",
                    f"{len(px)} weekly closes at or before {asof}; need >=200 for a 5Y read. "
                    f"A window bounded at the analysis date is SHORTER than the fetched "
                    f"payload, and it is the bounded one the reading has to stand on.")
    prices = [p for _, p in px]
    cur = float(current) if current is not None else px[-1][1]
    below = sum(1 for p in prices if p < cur)
    pct = 100.0 * below / len(prices)
    return dict(percentile=round(pct, 1), n=len(prices), current=cur,
                low=min(prices), high=max(prices),
                as_of=asof, current_bar=px[-1][0],
                basis="PRICE percentile (multiple percentile requires an EPS series)",
                provenance="COMPOSIO_SEARCH_FINANCE 5Y weekly")


# ---------------------------------------------------------------- input 2 · short interest
def read_short_interest(payload, adv_shares=None, as_of=None):
    """Short interest and DAYS-TO-COVER at the latest settlement AT OR BEFORE `as_of`.

    `as_of` IS REQUIRED. POLYGON_GET_SHORT_INTEREST is called with `{'limit': 24}` — 24
    semi-monthly periods counted back from NOW — so the payload a backtest is handed reaches
    past its own analysis date and the reader is the only thing that can stop it."""
    # v67 · P10.6. THIS READER ALREADY SORTED BY `settlement_date` BEFORE TAKING ITS LAST ROW --
    # it was the sibling that got the "by date, never by position" half right -- and then had no
    # upper bound to sort against, so a 2024 backtest took a 2026 settlement's days-to-cover and
    # published it beside a 2024 as-of date. The same date field bounds the window now.
    asof = _asof(as_of, "read_short_interest")
    rows = ((payload or {}).get("data") or {}).get("results") or []
    if not rows:
        raise Raise("no_short_interest", "POLYGON_GET_SHORT_INTEREST returned no rows")
    # v67 · P10.6. `sorted(..., key=lambda r: r.get("settlement_date") or "")` SORTED AN UNDATED
    # ROW TO THE FRONT AND CARRIED ON. A row with no settlement date cannot be placed either in
    # the ordering or in the as-of window, and `settlement` is published as this reading's
    # provenance — the date IS half of what the caller is being told.
    undated = [r for r in rows if not _ISO_DATE.match(str(r.get("settlement_date")))]
    if undated:
        raise Raise("no_settlement_date",
                    f"{len(undated)} of {len(rows)} short-interest rows carry no ISO "
                    f"settlement_date (first: {undated[0].get('settlement_date')!r}). An "
                    f"undated row sorted silently to the front of the window and the reading "
                    f"is published WITH its settlement date — it cannot be one nobody knows.")
    in_window = [r for r in rows if str(r["settlement_date"])[:10] <= asof]
    if not in_window:
        raise Raise("si_rows_future",
                    f"every short-interest settlement in the payload is AFTER {asof}: "
                    f"{sorted(str(r['settlement_date']) for r in rows)[:4]}... — "
                    f"`{{'limit': 24}}` counts 24 periods back from NOW, so a backtest is handed "
                    f"its own future. There is no reading at that date; report this.")
    rows = sorted(in_window, key=lambda r: str(r["settlement_date"]))
    latest = rows[-1]
    si = latest.get("short_interest")
    if si in (None, ""):
        raise Raise("no_short_interest", "latest row carries no short_interest")
    si = float(si)
    dtc = latest.get("days_to_cover")
    if dtc in (None, "") and adv_shares:
        dtc = si / float(adv_shares)
    # v61 · P5.12. THIS FELL THROUGH TO `days_to_cover=None` INSIDE AN OTHERWISE COMPLETE DICT.
    # A Polygon row with no `days_to_cover` and no `adv_shares` returned
    # `{'short_interest': 1200000.0, 'days_to_cover': None, 'settlement': ..., 'n_periods': ...}`
    # -- a reading that looks whole, prints whole, and is half absent. Days-to-cover is HALF of
    # struck input #2: short interest without it is a share count with no denominator, and rule
    # 200's `c` axis wants the cover, not the count.
    # THE SIBLING READER ALREADY DOCUMENTS THE OPPOSITE CONTRACT, in `sources.py`:
    # "It never returns a partial silently: a page carrying the label but no parsable number is
    # a PARSER FAILURE." Two readers of ONE quantity disagreeing about what absence means is
    # how a run ends up with a hole it never notices. It raises, and the caller either supplies
    # `adv_shares` or reports the code.
    if dtc in (None, ""):
        raise Raise("no_days_to_cover",
                    f"settlement {latest.get('settlement_date')!r} carries no days_to_cover "
                    f"and no adv_shares was supplied to derive it. Days-to-cover is half of "
                    f"struck input #2 — a short-interest count with no cover is not the "
                    f"reading rule 200 asks for, and a None inside a complete-looking dict is "
                    f"not a way to say so.")
    prior = [float(r["short_interest"]) for r in rows[:-1]
             if r.get("short_interest") not in (None, "")]
    # `delta_vs_prior` is a DELTA and needs exactly one prior period. An earlier draft
    # required three, which conflated "compute a delta" with "establish a trend" and returned
    # None on the two-period case the fixture actually exercises. `n_periods` is published so
    # the caller can see how much history stands behind it rather than inferring a trend from
    # a single semi-monthly step.
    trend = None
    if prior and prior[-1]:
        trend = (si - prior[-1]) / prior[-1]
    return dict(short_interest=si,
                days_to_cover=round(float(dtc), 2),      # never None: see the raise above
                settlement=latest.get("settlement_date"), as_of=asof,
                delta_vs_prior=(round(trend, 4) if trend is not None else None),
                # v67 · P10.6: `n_periods` counts the rows INSIDE the as-of window, which is the
                # history that actually stands behind the reading, not the 24 the vendor sent.
                n_periods=len(rows), provenance="POLYGON_GET_SHORT_INTEREST")


# ---------------------------------------------------------------- input 1 · estimate revisions
# MERGE NOTE (the two legs of pass 5 both fixed P8.24 and disagreed on the REFUSAL SHAPE).
# The other leg made every refusal a coded `Raise` — no_consensus_average, drift_no_base,
# drift_straddles_zero — on the `no_days_to_cover` precedent (v61/P5.12): "a None inside a
# complete-looking dict is not a way to say so". Two things decide it the other way here.
# (1) A raise out of `read_revisions` kills BREADTH with it, and breadth, not drift, is the
# reading rule 200 asks for — trading one loss for another. P5.12's objection was to an
# UNEXPLAINED None, and `drift_basis` answers it directly: NO DATA / REFUSED / NOT COMPUTED
# are distinguishable by name, so no caller can read this None as a zero. (2) The other leg
# refuses EVERY sign straddle, including +0.50 -> -0.10, where the base is a real positive
# estimate and -120% is an ordinary percent change; refusing it asserts less than the data
# supports. Its opposite claim — that the drift belongs behind a routable code, and that a
# positive-base crossing is not assertable either — is NOT discarded: it is registered as
# P8.79, with the leg's own evidence, and it is the row to settle next pass.
# v64 · P8.24. THE DRIFT WAS ONE INLINE EXPRESSION IN `read_revisions`, DIVIDING BY A SIGNED
# BASE BEHIND A TRUTHINESS GUARD, and it was wrong in three separate ways.
#   * THE DENOMINATOR WENT NEGATIVE. On a loss-making name -- avg30 = -1.00 improving to
#     avg = -0.50 -- a signed base flips the sign of the reading: it returned -0.50 for an
#     IMPROVEMENT, and +1.00 for -0.50 deteriorating to -1.00. Every loss-maker's drift
#     carried the wrong sign, and rule 200's `c` axis reads the sign.
#   * THE GUARD TESTED THE NUMERATOR FOR TRUTHINESS, so it was False at avg = 0.0 and a
#     consensus collapsing +0.50 -> 0.00 -- a genuine -100% -- was reported as NO READING AT
#     ALL. The test is `is not None` now: 0.0 is a number an analyst published.
#   * A REFUSAL AND AN ABSENCE WERE THE SAME None. Both are still None, because BREADTH, not
#     drift, is the reading rule 200 asks for and killing the whole read over a secondary
#     field trades one loss for another; but `drift_basis` now names which, so neither can be
#     read as the other, nor as a zero. That is `sources.py:911`'s contract -- "it never
#     returns a partial silently" -- applied to a field that is allowed to be absent.
# THE BASE IS |avg30|, EXCEPT THAT A LOSS CROSSING INTO PROFIT REFUSES. Where avg30 > 0 the
# quantity is an ordinary percent change and is assertable at any avg, including a crossing
# DOWN into loss: the base is a real positive estimate. Where avg30 < 0 the base is a LOSS
# MAGNITUDE and the ratio means "fraction of the prior loss recovered" -- assertable while the
# estimate is still a loss, and NOT assertable once it crosses into profit, because a profit is
# not commensurable with the size of the loss it replaced and the number explodes off however
# small that loss was: -0.10 -> +0.40 returned -5.0, and +5.0 under a bare abs() is no better,
# being a statement about the prior loss being small rather than about the revision. Never
# assert below your resolution -- so that case REFUSES, by name.
def _drift(avg, avg30):
    """The 30-day consensus drift, with the ONE LINE that says what kind of answer it is."""
    if avg is None or avg30 is None:
        return None, ("NO DATA: the row carries no "
                      + " and no ".join(nm for nm, v in
                                        (("eps_estimate_average", avg),
                                         ("eps_estimate_average_30_days_ago", avg30))
                                        if v is None))
    if avg30 == 0:
        return None, ("REFUSED: the 30-day-ago consensus is 0.0, so there is no base to "
                      "measure a change against — a ratio on a zero base is not a reading")
    if avg30 < 0 < avg:
        return None, (f"REFUSED: the consensus crossed zero, {avg30} -> {avg}. The base is a "
                      f"LOSS magnitude and a profit is not a fraction of it; the ratio would "
                      f"be a statement about how small the prior loss was")
    return (round((avg - avg30) / abs(avg30), 4),
            f"(avg - avg30) / |avg30|, {avg30} -> {avg}: the base is a MAGNITUDE, so the sign "
            f"of the reading is the direction of the revision on a loss-maker too")


def read_revisions(estimates_payload, as_of=None):
    """Breadth of estimate revisions on the CURRENT fiscal year, from Alpha Vantage's
    EARNINGS_ESTIMATES — the call rule 200b already makes mandatory on route (c).

    `as_of` IS REQUIRED. It selects the fiscal year, so it selects the ANSWER (see below).

    breadth = (up - down) / (up + down) over the vendor's trailing 30 days. Breadth, not
    magnitude: magnitude is a consensus delta that moves with the price we are blind to,
    while breadth is a count of analysts.

    THE ROW IS SELECTED BY DATE, NEVER BY POSITION. The vendor returns its two `fiscal year`
    rows in DESCENDING date order, so the first one is NEXT year. Reading position 0 as
    "current" gave GOOGL +0.47 where the current-year row says **+1.00** (47 up, 0 down).
    That is the select-then-verify doctrine in one line: identify the row by a property of
    the row, not by where it sits in a list.
    """
    # v61 · P4.3: the `datetime` import is gone with the wall-clock default it existed for.
    d = (estimates_payload or {})
    d = d.get("payload", d)
    rows = d.get("estimates") or []
    fy = [r for r in rows if str(r.get("horizon", "")).strip().lower() == "fiscal year"
          and r.get("date")]
    if not fy:
        raise Raise("no_revisions", "EARNINGS_ESTIMATES carries no fiscal-year row")

    # v61 · P4.3. `as_of or _dt.date.today()` READ THE WALL CLOCK ON A SKILL WHOSE STATED
    # FEATURE IS AS-OF BACKTESTING, and this is not a cosmetic stamp: `as_of` is the thing that
    # SELECTS THE ROW, so the wall clock selected the answer. On the payload behind this fix
    # the default picked fiscal year 2026-12-31 and breadth -0.80, where a 2024 backtest's own
    # year (2024-12-31) reads +0.80 — the wrong fiscal year, the opposite sign, silently. The
    # check sits HERE rather than at the top of the function on purpose: a caller who hands in
    # an unusable payload should hear about the payload first, and `no_revisions` above is the
    # earlier, more specific answer. There is no default; a date nobody supplied is not a date.
    if as_of is None:
        raise Raise("as_of_required",
                    "read_revisions selects the fiscal-year row BY DATE, so the as-of date "
                    "selects the reading. Defaulting to the wall clock is how a backtest reads "
                    "its own future — pass the analysis date.")
    # v78 / P11.139 · THIS WAS THE ONE READER IN THE MODULE THAT SKIPPED ITS OWN DATE VALIDATOR.
    # `str(as_of)` accepted anything the caller handed it, and every filter here is a STRING
    # comparison — which is the hazard `_asof`'s own message names. Measured on the real GOOGL
    # cache: as_of='2026-8-30' selected fiscal year 2027-12-31 and returned breadth 0.4667
    # against the correct 1.0 at '2026-08-30', because the unpadded month sorts after the padded
    # end of every month. That is the identical wrong number this function's own docstring
    # records as the defect it was written to fix — reading position zero as current gave that
    # name 0.47 where the current-year row says 1.00 — so the repaired defect was reachable
    # again through the date. Both sibling readers already route their as-of through `_asof`;
    # this one now does too, and the P4.3 refusal above is kept ahead of it because its message
    # is about the WALL CLOCK, which is a different mistake from a malformed date.
    asof = _asof(as_of, "read_revisions")
    # v78 / P11.139, second limb. The payload's own dates were taken on trust, so a fiscal-year
    # row carrying '2026-1-31' — a year that ENDED SEVEN MONTHS BEFORE the as-of — sorted before
    # the true year end and was selected as the year CONTAINING it, giving that same wrong
    # reading from the other side. `read_short_interest` raises `no_settlement_date` and
    # `_closes` raises `undated_series` on exactly this; this reader raised nothing.
    undated = [r for r in fy if not _ISO_DATE.match(str(r["date"]))]
    if undated:
        raise Raise("no_fy_date",
                    f"{len(undated)} of {len(fy)} fiscal-year rows carry no ISO date "
                    f"(first: {undated[0]['date']!r}). The row is SELECTED BY DATE by a string "
                    f"comparison against the as-of, so an unpadded date is chosen as the year "
                    f"containing a date months after it ended — fix the parse or report this.")
    future = sorted((r for r in fy if str(r["date"]) >= asof), key=lambda r: str(r["date"]))
    if not future:
        raise Raise("fy_rows_stale",
                    f"every fiscal-year row ends before {asof}: "
                    f"{[str(r['date']) for r in fy]}")
    row = future[0]                      # the FY CONTAINING as_of == the earliest not-yet-ended

    def _n(k):
        # v78 / P11.143 · THE CAST GUARDED ONLY THE ABSENT AND EMPTY CASES, so an unparsable
        # vendor cell escaped as a bare ValueError with a code of None, where both sibling
        # readers raise coded refusals. Measured on the real GOOGL cache with one field made
        # unparsable at a time: a revision count of 'N/A', an estimate average of the string
        # 'None' and an analyst count of '--' each gave `ValueError` with `getattr(e, 'code',
        # None)` reading None, so `interventions.Handler` had nothing to route on and this
        # module's stated contract — report the code and stop — was not met. It is the family
        # the sourcing layer closed for itself in P9.50. The refusal names the key AND the value,
        # because a caller looking at a vendor payload needs to know which cell to go and read.
        v = row.get(k)
        if v in (None, ""):
            return None
        try:
            return float(v)
        except (TypeError, ValueError):
            raise Raise("unreadable_estimate_cell",
                        f"row {row['date']} carries {k}={v!r}, which is not a number. "
                        f"EARNINGS_ESTIMATES cells feed breadth, the analyst count and the "
                        f"30-day drift directly; a cell nobody can parse is not a zero and not "
                        f"an absence — read the payload for that field or report this code.")

    up, down = _n("eps_estimate_revision_up_trailing_30_days"), \
               _n("eps_estimate_revision_down_trailing_30_days")
    if up is None or down is None:
        raise Raise("no_revisions", f"row {row.get('date')} carries no revision counts")
    tot = up + down
    if tot == 0:
        # Zero revisions is a real reading (nobody moved), not a missing one. It is only
        # assertable when analysts are actually covering the name.
        n_an = _n("eps_estimate_analyst_count") or 0
        if n_an < 3:
            raise Raise("thin_coverage",
                        f"{n_an:.0f} analysts and no revisions — below resolution")
        return dict(up=0.0, down=0.0, breadth=0.0, n=0, analysts=n_an,
                    fy_end=str(row.get("date")), drift=None,
                    # v64 · P8.24: this branch published `drift=None` with nothing to say which
                    # of "not computed", "no data" and "refused" it meant. It reports breadth
                    # only and now says so, so a None here can never be read as a zero drift.
                    drift_basis="NOT COMPUTED: the zero-revision branch reports breadth only",
                    provenance="EARNINGS_ESTIMATES (Alpha Vantage, 200b-mandatory)")

    avg, avg30 = _n("eps_estimate_average"), _n("eps_estimate_average_30_days_ago")
    drift, drift_basis = _drift(avg, avg30)
    return dict(up=up, down=down, breadth=round((up - down) / tot, 4), n=int(tot),
                analysts=_n("eps_estimate_analyst_count"),
                fy_end=str(row.get("date")), drift=drift, drift_basis=drift_basis,
                provenance="EARNINGS_ESTIMATES (Alpha Vantage, 200b-mandatory)")


# ---------------------------------------------------------------- the `c` contribution
# v66 · P9.48. THE 217b-MANDATED COMBINER AWARDED RULE 200's FULL WEIGHT ON TRUTHINESS ALONE.
# `{k: v for ... if v}` asked only whether three objects were non-falsy, never what they were,
# so three placeholder strings reported weight 'full', "all three struck inputs sourced",
# missing []. The reachable path is the chained one, and it is why this is not a hypothetical:
# `sources.read_short_interest_page` (the mandated route-(a) reader) used to hand back
# `{'days_to_cover': None, 'pct_of_float': 2.13, ...}` on a half-rendered page — P9.45, fixed in
# the same pass — and that dict is TRUTHY, so `c` entered E at full weight with the one reading
# rule 200 asks for absent. `c` is not a footnote: it enters E directly.
#
# THE SHAPE IS CHECKED NOW, NOT THE TRUTH VALUE. Each leg must be its reader's own output: a
# dict carrying `provenance` (which of `read_revisions`, `read_short_interest` /
# `sources.read_short_interest_page`, `read_multiple_percentile` produced it) and the
# load-bearing number that leg exists to deliver. Anything else RAISES `input_absent` naming the
# leg — including under `strict=False`, because a malformed reading is not the ABSENCE the
# half-score was a concession to, and quietly counting it as missing would be that same
# substitution one layer down.
_REQUIRED_READING = {"revisions": "breadth",        # the count of analysts who moved
                     "short": "days_to_cover",      # the cover, not the count (v61/P5.12)
                     "percentile": "percentile"}    # where today's level sits in 5Y


def _leg_or_raise(leg, v):
    """A struck input is its reader's output, or it is not an input. Raises, never demotes."""
    if v is None:
        return None
    field = _REQUIRED_READING[leg]
    if not isinstance(v, dict):
        raise Raise("input_absent",
                    f"{leg}: got {type(v).__name__} {str(v)[:40]!r}, not the reading dict its "
                    f"`read_*` returns. Rule 200's full weight was awarded on truthiness alone, "
                    f"so any non-falsy object passed for a sourced input.")
    if "provenance" not in v or not str(v["provenance"]).strip():
        raise Raise("input_absent",
                    f"{leg}: the reading carries no `provenance`, so nothing says which reader "
                    f"produced it or from which call. An unprovenanced object is not evidence "
                    f"that the struck input was sourced.")
    if field not in v or v[field] is None:
        raise Raise("input_absent",
                    f"{leg}: provenance {v['provenance']!r} but `{field}` is "
                    f"{v.get(field)!r} — the load-bearing reading of this leg is ABSENT. A None "
                    f"inside a complete-looking dict is not a way to say so, and full weight on "
                    f"it would score `c` off a reading nobody has.")
    return v


def receptivity(revisions=None, short=None, percentile=None, strict=True):
    """Combine the three into `c`'s evidence set.

    `strict=True` RAISES when an input is absent, which is 217b's default limb: a run does not
    quietly fall back to the half-score once the source exists. The half-score was a
    concession to there being no source at all. It is not a licence to skip a live one.

    A leg that is PRESENT must be its reader's output — a dict with `provenance` and the
    load-bearing reading named in `_REQUIRED_READING`. Anything else raises `input_absent` on
    either setting of `strict`: full weight was awarded on truthiness alone until v66."""
    # v66 · P9.48: `if v` was the whole test — see the block above. Each present leg is now
    # SHAPE-CHECKED against its reader's contract before it can count toward the weight.
    have = {k: v for k, v in
            ((k, _leg_or_raise(k, v)) for k, v in
             dict(revisions=revisions, short=short, percentile=percentile).items())
            if v is not None}
    missing = [k for k in ("revisions", "short", "percentile") if k not in have]
    if missing and strict:
        raise Raise("input_absent",
                    f"{missing} — rule 200's half-weight applied only while these had NO "
                    f"admissible public source. Connect the toolkit or state the exception.")
    return dict(inputs=have, missing=missing,
                weight=("full" if not missing else "half"),
                note=("all three struck inputs sourced" if not missing else
                      f"still struck: {missing}"))
