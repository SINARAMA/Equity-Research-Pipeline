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

So: `plan(ticker)` returns the exact calls to make. `read_*` takes each raw payload and
returns a decided number with its provenance. `receptivity()` combines them or RAISES.

--------------------------------------------------------------------------------------------
THE PRICE-BLIND WALL APPLIES TO THIS MODULE (rule 3b / the route-(c) lock line).

`COMPOSIO_SEARCH_FINANCE` RETURNS A PRICE. `multiple_percentile` is therefore a POST-LOCK
instrument and `plan()` refuses to emit it while `phase="pre_lock"`. This is the same failure
shape as the envelope test: a quantity that is perfectly legitimate after the lock and
contaminating before it. `envelope.py` solved it by never returning a level; here the level IS
the answer, so the gate is the phase instead. A run that calls this before its lock line has
broken the wall whether or not it looked at the number.
"""

RAISE = "receptivity."


class Raise(Exception):
    """A named refusal. 217b: report the code and stop; never hand-source around it."""
    def __init__(self, code, detail=""):
        self.code, self.detail = RAISE + code, detail
        super().__init__(f"{self.code}: {detail}")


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


def plan(ticker, phase="post_lock", route="c"):
    """The exact calls the runner makes, FOR THE NAMED ROUTE.

    `phase="pre_lock"` omits every price-bearing request. That omission is the wall.
    `route="a"` returns the FactSet pages, because rule 220 pins them there and a plan that
    contradicts the pin is worse than no plan."""
    if phase not in ("pre_lock", "post_lock"):
        raise Raise("bad_phase", phase)
    if route not in ("a", "b", "c"):
        raise Raise("bad_route", route)
    table = ROUTE_A_REQUESTS if route in ("a", "b") else REQUESTS
    out = []
    for key, r in table.items():
        if r["phase"] == "post_lock" and phase == "pre_lock":
            continue
        out.append(dict(key=key, toolkit=r["toolkit"], tool=r["tool"], route=route,
                        arguments=r["args"](ticker), closes=r["closes"]))
    return out


# ---------------------------------------------------------------- input 3 · multiple percentile
def _closes(payload):
    g = (((payload or {}).get("data") or {}).get("results") or {}).get("graph") or []
    seen, out = set(), []
    for row in g:
        d, p = row.get("date"), row.get("price")
        if d is None or p is None or d in seen:
            continue                      # the feed repeats the last bar as a bare quote
        seen.add(d)
        out.append(float(p))
    return out


def read_multiple_percentile(payload, current=None):
    """Where today's level sits in its own five-year distribution.

    Returns the percentile of `current` among the 5Y weekly closes. Reported on the PRICE
    series, which is the multiple series up to the denominator — and the denominator is
    constant across the comparison only if earnings were flat, which they are not. SO THIS IS
    A PRICE PERCENTILE AND IS LABELLED ONE. Rule 200's input is the multiple percentile; the
    honest conversion needs a trailing-EPS series the free feed does not carry, so the run
    either supplies one (`eps_series`, same dates) or takes the price percentile WITH THE
    SUBSTITUTION NAMED. Never assert below your resolution: an unlabelled price percentile
    presented as a multiple percentile is exactly that error."""
    px = _closes(payload)
    if len(px) < 200:
        raise Raise("thin_series", f"{len(px)} weekly closes; need >=200 for a 5Y read")
    cur = float(current) if current is not None else px[-1]
    below = sum(1 for p in px if p < cur)
    pct = 100.0 * below / len(px)
    return dict(percentile=round(pct, 1), n=len(px), current=cur,
                low=min(px), high=max(px),
                basis="PRICE percentile (multiple percentile requires an EPS series)",
                provenance="COMPOSIO_SEARCH_FINANCE 5Y weekly")


# ---------------------------------------------------------------- input 2 · short interest
def read_short_interest(payload, adv_shares=None):
    rows = ((payload or {}).get("data") or {}).get("results") or []
    if not rows:
        raise Raise("no_short_interest", "POLYGON_GET_SHORT_INTEREST returned no rows")
    rows = sorted(rows, key=lambda r: r.get("settlement_date") or "")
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
                settlement=latest.get("settlement_date"),
                delta_vs_prior=(round(trend, 4) if trend is not None else None),
                n_periods=len(rows), provenance="POLYGON_GET_SHORT_INTEREST")


# ---------------------------------------------------------------- input 1 · estimate revisions
def _drift(avg, avg30, fy_end=None):
    """The 30-day consensus drift, signed as an IMPROVEMENT, or a coded refusal.

    v64 · P8.24. THE DENOMINATOR WAS SIGNED. The difference over the RAW 30-days-ago figure is
    a percentage change only where the base is positive; on a loss-making name the negative
    denominator FLIPPED THE SIGN of the reading:

        -0.50 -> -0.40   a 20% IMPROVEMENT   published as drift -0.20
        -0.40 -> -0.50   a 25% DETERIORATION published as +0.25
         2.00 ->  2.50   (profitable control)          +0.25, correct

    So the one class of name where an estimate revision matters most — the one still in loss —
    read exactly backwards, and read plausibly, which is the shape of every defect in this
    register that survived a release. Dividing by `abs(avg30)` fixes the sign and leaves the
    profitable case untouched.

    A STRADDLE IS NOT A PERCENTAGE CHANGE AND IS NOT RETURNED AS ONE. Where `avg` and `avg30`
    sit on opposite sides of zero (-0.10 -> +0.10, a swing to profit) the old expression
    returned -2.00: wrong sign and a magnitude that means nothing, because there is no base
    the move can be expressed as a fraction of. Same for a zero base. "Never assert below your
    resolution" — and the module's own precedent (`no_days_to_cover`, v61/P5.12: "a None
    inside a complete-looking dict is not a way to say so") is to RAISE with a code the
    `interventions.Handler` can route, not to hand back a number nobody can check or a silent
    `None` that reads as "no drift". The swing itself is real and reportable — as two levels,
    which is what the caller is told to print.

    The old truthiness guard on the two averages also read a legitimate 0.0 as absent and
    returned nothing. Absence now raises with its own code, because a missing input raises and
    never falls back."""
    where = f" (fiscal year {fy_end})" if fy_end else ""
    if avg is None or avg30 is None:
        raise Raise("no_consensus_average",
                    f"row{where} carries no {'eps_estimate_average' if avg is None else ''}"
                    f"{' and ' if avg is None and avg30 is None else ''}"
                    f"{'eps_estimate_average_30_days_ago' if avg30 is None else ''} — the "
                    f"30-day drift has no base. Supply the field or report this code — the "
                    f"truthiness guard that stood here returned a silent None and also read a "
                    f"real 0.0 as absent.")
    if avg30 == 0.0:
        raise Raise("drift_no_base",
                    f"the 30-days-ago consensus{where} is exactly 0.00, so a percentage change "
                    f"off it is undefined. Report the two levels, not a ratio.")
    if (avg < 0.0) != (avg30 < 0.0):
        raise Raise("drift_straddles_zero",
                    f"consensus{where} moved from {avg30} to {avg}, across zero. A percentage "
                    f"change has no meaning across a sign change — the base is not a magnitude "
                    f"the move is a fraction of. Report the two levels and the swing itself.")
    return round((avg - avg30) / abs(avg30), 4)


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
    asof = str(as_of)
    future = sorted((r for r in fy if str(r["date"]) >= asof), key=lambda r: str(r["date"]))
    if not future:
        raise Raise("fy_rows_stale",
                    f"every fiscal-year row ends before {asof}: "
                    f"{[str(r['date']) for r in fy]}")
    row = future[0]                      # the FY CONTAINING as_of == the earliest not-yet-ended

    def _n(k):
        v = row.get(k)
        return None if v in (None, "") else float(v)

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
                    # v64 · P8.24. `drift=None` used to arrive here AND out of the computed
                    # branch below, so a caller could not tell "nobody revised, there is no
                    # 30-day drift to compute" from "the drift could not be computed". The
                    # basis is now stated in both returns, and the only `None` left is this
                    # one, which says why it is None.
                    drift_basis="NOT COMPUTED — no revisions in the trailing 30 days",
                    provenance="EARNINGS_ESTIMATES (Alpha Vantage, 200b-mandatory)")

    avg, avg30 = _n("eps_estimate_average"), _n("eps_estimate_average_30_days_ago")
    return dict(up=up, down=down, breadth=round((up - down) / tot, 4), n=int(tot),
                analysts=_n("eps_estimate_analyst_count"),
                fy_end=str(row.get("date")),
                drift=_drift(avg, avg30, row.get("date")),
                drift_basis="(avg - avg30) / abs(avg30), signed as an IMPROVEMENT",
                provenance="EARNINGS_ESTIMATES (Alpha Vantage, 200b-mandatory)")


# ---------------------------------------------------------------- the `c` contribution
def receptivity(revisions=None, short=None, percentile=None, strict=True):
    """Combine the three into `c`'s evidence set.

    `strict=True` RAISES when an input is absent, which is 217b's default limb: a run does not
    quietly fall back to the half-score once the source exists. The half-score was a
    concession to there being no source at all. It is not a licence to skip a live one."""
    have = {k: v for k, v in
            dict(revisions=revisions, short=short, percentile=percentile).items() if v}
    missing = [k for k in ("revisions", "short", "percentile") if k not in have]
    if missing and strict:
        raise Raise("input_absent",
                    f"{missing} — rule 200's half-weight applied only while these had NO "
                    f"admissible public source. Connect the toolkit or state the exception.")
    return dict(inputs=have, missing=missing,
                weight=("full" if not missing else "half"),
                note=("all three struck inputs sourced" if not missing else
                      f"still struck: {missing}"))
