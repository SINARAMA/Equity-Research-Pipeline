"""
pipeline/consensus.py — the non-guider anchor's data layer (rule 197c).

WHY THIS EXISTS. Rule 197 anchors year 1 on company guidance and discounts it by that
company's measured guide-record bias. Roughly a third of the >=$10bn US-GAAP universe
issues no guidance at all (GOOGL, COST, JPM, PGR, O, ROL, WSO, JBHT, RLI, UFPT ...), and
for those names the rulebook fell through to a flat TTM anchor with no bias correction --
a structurally weaker construction, applied silently. 197c keeps rule 197's SHAPE and
swaps the forecaster:

      guider                       non-guider (197c)
      ------                       -----------------
      anchor  = company guidance   anchor  = consensus, summed from QUARTERLY estimates
      bias    = the guide record    bias    = the SURPRISE record (estimate vs actual)
      width   = guide dispersion    width   = analyst dispersion / revision spread

Consensus ESTIMATES are admissible pre-lock; the analyst-view quarantine covers targets
and ratings, which are conclusions. Estimates are data about expectations
(references/data-sources.md:460, references/research.md).

THE FOUR VERIFICATIONS, AND WHY EACH ONE IS HERE. Every one was found in the first two
names checked, which is the whole argument for select-then-verify over trust:

  V1  THE ANNUAL FIELD IS NOT TRUSTWORTHY. GOOGL FY2026 annual 20.6043 against its own
      quarterly sum 11.9080 -- a 42% gap, and the annual figure had jumped from 14.2607
      thirty days earlier with no matching revision count. ROL agrees to 2.2%. So the
      anchor is built from the SUM OF QUARTERS and the annual field is demoted to a
      cross-check that RAISES on disagreement. Never the reverse.

  V2  THE ESTIMATE HISTORY MIXES SPLIT CONVENTIONS. GOOGL 2022-03-31 q-estimate 25.96
      against 2022-06-30 q-estimate 1.30, across the July 2022 20:1. Identical defect
      class to per_share.convention_break, and the same instrument fixes it: filed-date
      lattice, never a ratio.

  V3  THE ANNUAL ARRAY CARRIES A YTD STUB AS ITS NEWEST ROW. ROL's newest annualEarnings
      row is fiscalDateEnding 2026-06-30 -> 0.56, which is exactly H1 (0.24 + 0.32) on a
      December filer. A naive "latest annual EPS" read gets HALF A YEAR. Same class as
      FIX B (future-dated facts).

  V4  THE BIAS TERM HAS A RESOLUTION FLOOR. ROL's EPS is carried to two decimals on a
      $0.20-0.35 base, so surprisePercentage reads exactly 0.0 in more than half of ~120
      quarters. That is ROUNDING, NOT PRECISION. The measured bias therefore cannot
      resolve below roughly +/-1.5-2% on a low-EPS name -- the same order as the bias it
      is trying to measure. bias_and_resolution() returns its own resolution alongside
      the estimate and REFUSES to assert a bias it cannot see.

CACHING IS PART OF THE DESIGN, NOT AN OPTIMISATION. Alpha Vantage's free tier is 25
requests/day and 197c needs two endpoints per name, which naively caps the universe at
12 names/day. But the data is very nearly static: the surprise record is APPEND-ONLY and
changes exactly four times a year per name, immediately after that name reports. So the
cache refreshes on REPORT EVENTS, not on a clock. At steady state a 250-name universe
costs ~4 refreshes/day plus one bulk EARNINGS_CALENDAR call to know who reported --
comfortably inside the free tier. The cost is the one-time BACKFILL, which is a
scheduling problem, not a rate-limit problem.
"""
import json, os, calendar as _calendar, datetime as _dt
from decimal import Decimal, ROUND_HALF_UP
from statistics import mean, pstdev

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from primitives import SourcingRaise, require_as_of

CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state", "consensus_cache")
ANNUAL_TOL = 0.10          # V1: quarterly sum vs annual field
STUB_TOL = 0.02            # V3: a YTD stub matches the partial-year sum this closely
BIAS_WINDOW = 8            # quarters. RULE C3's cap, and 197c says "same capped window".
# This read 12 until the 2026-08-30 tabletop pair, where BOTH blind analysts independently
# read 8 out of the rulebook while the code used 12 and its own comment claimed the two
# matched. The rulebook governs and the cap has a stated reason — "so it cannot pool
# regimes". It is not cosmetic: on JBHT the correction moves the measured surprise bias
# from -0.18% (unassertable) to +5.63% (assertable), a 5.6% change in the year-1 anchor,
# because 2024's three consecutive misses were being pooled with the 2025-26 beat run.
# Note the resolution floor does NOT improve with a longer window — it is tick/scale, not
# a standard error — so a wider window buys nothing and pools regimes.
MIN_SURPRISES = 6          # 6 of 8; SKILL.md: "fewer than 6 estimate/actual pairs"


def _d(s):
    return _dt.date.fromisoformat(s[:10])


def _f(x):
    try:
        v = float(x)
        return v
    except (TypeError, ValueError):
        return None


def _relative_gap(cross, total):
    """V1's disagreement between the annual field and the sum of its own four quarters.

    v66 / P9.26: both V1 sites computed this inline as `None if cross is None or not total
    else abs(cross - total) / abs(total)`, and `not total` cannot tell "there is no sum"
    from "the sum is exactly 0.0". A zero sum therefore produced gap=None, which both
    consumers read as "V1 did not need to run". A zero year-1 sum against a non-zero annual
    field is the largest disagreement the pair can have, so it is answered — infinite
    relative gap — instead of being divided by, and a zero against a zero agrees.
    """
    if cross is None or total is None:
        raise SourcingRaise(
            f"V1 was asked for the gap between annual field {cross!r} and quarterly sum "
            f"{total!r}; a missing side is not a gap of zero and must be refused upstream",
            "STRUCTURAL", "consensus", code="consensus.annual_row_missing")
    if total == 0.0:
        return 0.0 if cross == 0.0 else float("inf")
    return abs(cross - total) / abs(total)


def _date_or_none(s):
    """A date, or None where the value is absent OR present and unreadable.

    v66 / P9.34: three call sites tested a date field for TRUTHINESS and then handed it to
    _d(), so the string "N/A" — which is truthy — passed the guard and blew up inside
    `datetime.date.fromisoformat` with "Invalid isoformat string", an exception carrying no
    `.code` at all. That BYPASSED the `consensus.surprise_row_undated` raise written for
    exactly this row, and interventions.Handler can only bucket an uncoded raise as
    'unclassified', where it can never reach PROMOTION_THRESHOLD. Presence is not
    readability, so both are decided here in one place.
    """
    if s is None:
        return None
    try:
        return _d(str(s))
    except (TypeError, ValueError):
        return None


def _normalized_estimates(payload, where):
    """An ESTIMATES payload as {quarterlyEstimates, annualEstimates}, or a CODED raise.

    v66 / P9.34: `norm = from_alpha_vantage(payload) if "estimates" in payload else payload`
    followed by `norm["annualEstimates"]` stood at two load-bearing sites
    (current_fiscal_year and fiscal_year_anchor). On a rate-limit note, an empty dict or a
    payload whose key the vendor renamed, that is a bare KeyError with `.code` NONE; on a
    payload that is a STRING, `"estimates" in payload` is a substring test and the next line
    is a TypeError. Neither can be routed. The shape is now checked once, and refused with a
    code naming what was missing.
    """
    if not isinstance(payload, dict):
        raise SourcingRaise(
            f"{where}: the consensus ESTIMATES payload is a {type(payload).__name__}, not a "
            f"mapping — a vendor error page or rate-limit note reaches this line looking "
            f"exactly like this. Supply the parsed EARNINGS_ESTIMATES object",
            "STRUCTURAL", "consensus", code="consensus.estimates_payload_unreadable")
    norm = from_alpha_vantage(payload) if "estimates" in payload else payload
    missing = [k for k in ("quarterlyEstimates", "annualEstimates") if not norm.get(k)]
    if missing:
        raise SourcingRaise(
            f"{where}: the consensus ESTIMATES payload carries no {' and no '.join(missing)} "
            f"(keys present: {sorted(norm)[:8]}). A KeyError with no .code used to be raised "
            f"here, which interventions.Handler can only log as unclassified. Re-fetch the "
            f"EARNINGS_ESTIMATES endpoint for this symbol",
            "STRUCTURAL", "consensus", code="consensus.estimates_payload_unreadable")
    return norm


def _printed_decimals(x):
    """How many digits the vendor PRINTED after the '.' in one value.

    v64 / P8.18: this counted characters inline at three call sites and each of them
    treated the answer as the vendor's precision. It is not. A printed decimal string is
    ONE-SIDED evidence: an encoder drops trailing zeros but never invents digits, so k
    printed decimals proves the vendor quotes to AT LEAST k and says NOTHING about at
    most k. The count is kept here; the inference is made in _field_tick(), which is the
    only place allowed to turn counts into a tick.

    Exponent notation carries no readable decimal count at all ("4e-2" would count 0 and
    read as a $1 tick), so it RAISES rather than returning a number that means nothing.

    v78 / P11.126: A PYTHON FLOAT WAS COUNTED AS THOUGH IT WERE A VENDOR PRINT. `str(x)` on a
    binary float shows whatever repr needs to round-trip it — `str(0.34 / 1.5)` is
    '0.22666666666666668', eighteen digits after the dot — and that count was then read as
    the vendor's quotation precision. It is not a print by the vendor at all; it is this
    package's own division rendered by the C library. The one producer of such values inside
    the package was normalize_estimate_history (V2), whose output the year-1 bias term is
    measured on, so composing V2 with V4 collapsed the resolution floor to zero: on the
    shipped ROL rows the measured bias -1.199% went from 2 printed decimals and a floor of
    +/-1.796% (NOT assertable) to 17 decimals and a floor of +/-0.000% (assertable), and the
    anchor took a -1.20% bias correction that V4 exists to refuse. A float carries no
    formatting evidence, exactly as an exponent print carries none, so it is the same
    refusal. V2 re-emits its rescaled rows as quantized decimal STRINGS (see
    _rescaled_print) so that what V4 counts is a print with a defensible tick behind it.
    """
    if isinstance(x, float):
        raise SourcingRaise(
            f"the decimal granularity of {x!r} was asked for, but a Python float carries no "
            f"printed precision — str() renders whatever round-trips it (0.34/1.5 shows 17 "
            f"digits after the dot), and counting those digits reads a computed value as the "
            f"vendor's quotation tick. Supply the vendor's own printed string for this field, "
            f"or a value quantized to a stated tick and re-emitted as a string",
            "STRUCTURAL", "consensus", code="consensus.tick_unreadable")
    s = str(x)
    if "e" in s or "E" in s:
        raise SourcingRaise(
            f"vendor value {s!r} is printed in exponent notation, whose digits-after-the-dot "
            f"count is not its decimal precision — the quotation tick cannot be read from it. "
            f"Re-serialise the payload in plain decimal notation before caching it",
            "STRUCTURAL", "consensus", code="consensus.tick_unreadable")
    return len(s.split(".")[1]) if "." in s else 0


def _rescaled_print(printed, factor):
    """One vendor print divided by a split factor, RE-PRINTED on a tick that survives V4.

    v78 / P11.126: V2 wrote `v / factor` — a bare Python float — back into the row, and V4
    then counted the digits of its repr as the vendor's precision. The rescale itself is
    right; what was missing was the PRINT. A value quoted to 10**-dp and divided by `factor`
    is known to 10**-dp / factor, and that is generally not a power of ten (a cent divided by
    20 is $0.0005), so no decimal string can state it exactly. A printed decimal count is
    ONE-SIDED evidence — k digits proves AT LEAST k, never at most (see _printed_decimals) —
    so the count is rounded to the side that cannot overstate the vendor: dp plus
    floor(log10(factor)), taken as a Decimal's `adjusted` exponent, which is exact where
    math.log10 on a float is not. The printed tick is then always COARSER than or equal to
    the true rescaled tick, so V4's floor can only hold or widen, never collapse — it moves by
    at most the factor's leading digit (20:1 widens the floor 2x) and it is never a
    formatting artefact. The value is quantized onto the tick it claims, so the row keeps
    saying only what it can support, and half-tick ties round away from zero rather than to
    even, which is how the vendor prints its own restated history.
    """
    dp = _printed_decimals(printed)          # refuses a float or an exponent print
    v, f = Decimal(str(printed)), Decimal(str(factor))
    if not v.is_finite():
        # float("NaN") is a number to _f() and survived the old `v / factor` as a silent nan
        # in the surprise record; quantizing it here would be an uncoded InvalidOperation out
        # of the decimal module, which interventions.Handler cannot route either.
        raise SourcingRaise(
            f"the value {printed!r} parses as a number but not as a finite decimal amount, so "
            f"it cannot be placed on a split-adjusted tick — it used to pass through the "
            f"rescale as a silent nan. Drop the row upstream and say so, or supply the value",
            "STRUCTURAL", "consensus", code="consensus.tick_unreadable")
    out_dp = max(0, dp + f.adjusted())
    return format((v / f).quantize(Decimal(1).scaleb(-out_dp), rounding=ROUND_HALF_UP), "f")


def _field_tick(rows, key):
    """The vendor's quotation tick for ONE field, taken across the WHOLE window.

    v64 / P8.18: THE TICK WAS READ OFF A SINGLE ROW'S PRINTED STRING, so a stripped
    trailing zero was read as coarse quotation. The shipped WSO cache prints
    2026-06-30 reportedEPS "4" against estimatedEPS "4.38" and surprise "-0.38" — the
    row's own redundancy puts the value at 4.00 to the CENT — and `_tick` read it as
    precise to the DOLLAR. V4 then propagated that one row's artefact to the whole
    8-quarter window through `decimals = min(ticks)`, inflating the rounding floor 100x
    (+/-15.1979% against +/-0.1520%) and flipping WSO's measured bias from ASSERTABLE to
    not; V5's row tolerance was inflated 34x on the same row (0.51 against 0.015), which
    waved through a surprise corrupted from -0.38 to -0.87.

    Each print is a LOWER bound on the field's precision, so the only defensible estimator
    over a window is the FINEST print in it — the maximum. The old `min` read the weakest
    observation in the window as if it were the strongest, which is exactly backwards, and
    made a FORMATTING ARTEFACT reachable: one stripped zero anywhere set the tick for
    everything.

    HOW A REAL DOLLAR-QUOTING VENDOR IS STILL DISTINGUISHED FROM A STRIPPED ZERO, since
    swapping one unverified assumption for the other would be no fix. They differ in the
    REST OF THE FIELD: a vendor genuinely quoting to the dollar prints no fractional digit
    anywhere in the window, so max is 0 and the $1 tick survives intact and is still read
    as such. A stripped zero is a coarse print sitting BESIDE finer prints of the SAME
    FIELD, which is only possible if the field is quoted at the finer precision. That is
    evidence about the ENCODER, and it is not admissible as evidence about the vendor.
    Corroborated on the shipped corpus: all 172 est/act/surprise triples across the five
    caches satisfy (act - est) - sur = 0.0 EXACTLY, which is what uniform quantization
    plus trailing-zero stripping produces and what genuine per-row rounding would not.

    Returns None where the field has no parseable print at all; every caller RAISES on
    that rather than substituting a default tick.
    """
    dps = [_printed_decimals(r.get(key)) for r in rows if _f(r.get(key)) is not None]
    return 10 ** (-max(dps)) if dps else None


def _as_of_date(as_of, where):
    """The as-of date as a datetime.date. REQUIRED — see primitives.require_as_of (P4.3).

    Two functions in this module opened with `as_of = as_of or _dt.date.today()`, so a
    backtest that forgot to pass one was silently rebased onto the wall clock and read
    consensus rows and reported quarters the analysis date could not have seen. Nothing
    printed. The default is gone; a missing date now raises with `asof.required`.
    """
    require_as_of(as_of, where)
    if isinstance(as_of, _dt.datetime):
        return as_of.date()
    if isinstance(as_of, _dt.date):
        return as_of
    return _d(str(as_of))


# ------------------------------------------------------------------ cache

# THE TWO ENDPOINT NAMES THIS MODULE KNOWS — the names Alpha Vantage serves, the names every
# caller asks for and the names the cache files on disk carry.
EP_EARNINGS = "EARNINGS"
EP_ESTIMATES = "EARNINGS_ESTIMATES"
ENDPOINTS = (EP_EARNINGS, EP_ESTIMATES)


def endpoint_name(endpoint):
    """The one canonical spelling of an endpoint, for the filename AND for store()'s guard.

    v67 / P10.13: P9.29's verification guard read `if verify and endpoint == "ESTIMATES"`, and
    NOTHING has ever spelled it that way — harvest/probe6.py:210 asks load_cached() for
    "EARNINGS_ESTIMATES" and the shipped cache files are *.EARNINGS_ESTIMATES.json. The bare
    literal "ESTIMATES" existed in exactly two places in the package, the guard and the test
    that certified the guard, so the shape check P9.29 added NEVER RAN IN PRODUCTION and the
    register row's own words — "store() verifies NOTHING for endpoint == ESTIMATES" — stayed
    true under the name production uses. Measured: store(endpoint="ESTIMATES") refused a
    rate-limit note while store(endpoint="EARNINGS_ESTIMATES") WROTE it, after which
    load_cached() served "Thank you for using Alpha Vantage! Our standard API r..." as a
    company's estimate record with verified=None.

    A SECOND STRING LITERAL BESIDE THE FIRST WOULD ONLY DEFER THE SAME DRIFT. The endpoint is
    resolved HERE, once, and both cache_path() (which decides the filename) and store()
    (which decides what gets verified) go through it, so the name a payload is written under
    and the name its verification binds on are the SAME STRING by construction. A name this
    module does not know is REFUSED rather than written unverified — an unrecognised endpoint
    silently skipping verification is the defect itself, not an extensibility feature.
    """
    name = str(endpoint).strip().upper()
    if name not in ENDPOINTS:
        raise SourcingRaise(
            f"{endpoint!r} is not an endpoint this cache knows ({', '.join(ENDPOINTS)}). "
            f"store() verifies a payload by endpoint, so a name it does not recognise would "
            f"be written to disk with no check at all — which is exactly how a rate-limit "
            f"note was cached as a verified estimate record under EARNINGS_ESTIMATES while "
            f"the guard watched a string called 'ESTIMATES'. Use one of the names above",
            "STRUCTURAL", "consensus", code="consensus.endpoint_unknown")
    return name


def cache_path(symbol, endpoint):
    return os.path.join(CACHE_DIR, f"{symbol.upper()}.{endpoint_name(endpoint)}.json")


def load_cached(symbol, endpoint):
    p = cache_path(symbol, endpoint)
    if not os.path.exists(p):
        return None
    return json.load(open(p))


def check_earnings_integrity(payload):
    """V5 — a cached EARNINGS payload must be self-consistent BEFORE anything trusts it.

    WHY. Alpha Vantage prints FOUR facts per quarter — estimatedEPS, reportedEPS,
    surprise, surprisePercentage — and the last two are derivable from the first two.
    That redundancy is a free write-time check, and it is the same instrument as the
    per-share accounting identity: a WITHIN-ROW identity where all the facts move
    together, never a ratio between rows (lesson 2). It catches vendor corruption and
    transport/transcription damage at the cache boundary, which is the only place a bad
    number can still be stopped cheaply — after this point the bias term, the anchor and
    every downstream score inherit it silently.

    RESOLUTION IS DERIVED, NOT ASSUMED (lesson 3). The tolerance on each row is that
    row's own printed tick: a difference of two rounded numbers carries up to one full
    tick of the coarser one. Asserting tighter than that would flag the vendor's
    rounding as corruption.

    Returns a list of failures; empty means the payload is internally consistent.

    IT RETURNED CLEAN FOR A PAYLOAD IT NEVER LOOKED AT (v66 / P9.29). `qrows =
    payload.get("quarterlyEarnings") or []` and then a loop over it: an absent, empty,
    renamed or null array produced an EMPTY FAILURE LIST, which store() reads as "internally
    consistent" and writes to disk — against SKILL.md:622, "store() refuses any record that
    fails that identity". Measured: a rate-limit note, an empty dict, an HTML error page, a
    key typo and an all-"None" payload ALL returned failures: [], store() accepted the
    rate-limit note, and load_cached() then served "Thank you for using Alpha Vantage! Our
    standard..." as the surprise record for the rest of the run. That is P4.22's class
    ("a whole fetch layer caching 403 pages and serving them") inside pipeline/, and it is
    the enabling condition for P9.27. The payload must now BE readable and the check must
    have something to read: a shape that cannot be checked is refused with a code, never
    returned as an empty failure list.
    """
    fails = []
    if not isinstance(payload, dict) or not isinstance(payload.get("quarterlyEarnings"), list) \
            or not payload["quarterlyEarnings"]:
        raise SourcingRaise(
            f"the EARNINGS payload carries no usable `quarterlyEarnings` array (got a "
            f"{type(payload).__name__}"
            + (f" with keys {sorted(payload)[:8]}" if isinstance(payload, dict) else "")
            + f"). V5 verifies the vendor's own within-row redundancy and there is nothing "
              f"here to verify — an empty failure list used to come back from this and read "
              f"as 'internally consistent', which is how a vendor error page reached the "
              f"cache. Supply the parsed EARNINGS response",
            "STRUCTURAL", "consensus", code="consensus.earnings_payload_unreadable")
    qrows = payload["quarterlyEarnings"]
    # v64 / P8.18: `_tick` was a closure over the CURRENT ROW's printed string, so the WSO
    # 2026-06-30 row printing reportedEPS "4" for 4.00 bought a $1.00 tick and a tolerance
    # of 0.51 on a $4 EPS — 34x the 0.015 the same row earns the moment it prints "4.00",
    # and enough to pass a surprise corrupted from -0.38 to -0.87 through the one place a
    # bad number could still be stopped cheaply. The tick is a property of the FIELD, not
    # of one row's formatting, so it is measured once over the whole payload by
    # _field_tick() (the finest print wins; see the argument there).
    t_field = {k: _field_tick(qrows, k) for k in
               ("estimatedEPS", "reportedEPS", "surprise", "surprisePercentage")}
    pairs = 0
    for r in qrows:
        est, act = _f(r.get("estimatedEPS")), _f(r.get("reportedEPS"))
        sur, pct = _f(r.get("surprise")), _f(r.get("surprisePercentage"))
        if est is None or act is None:
            continue
        pairs += 1
        def _tick(key):
            t = t_field[key]
            if t is None:
                raise SourcingRaise(
                    f"row {r.get('fiscalDateEnding')} carries a value for {key} but no row in "
                    f"the payload prints a parseable one, so its quotation tick cannot be "
                    f"measured — the row's own tolerance is not derivable. Supply the field "
                    f"consistently or drop it from the payload",
                    "STRUCTURAL", "consensus", code="consensus.tick_unreadable")
            return t
        t_est, t_act = _tick("estimatedEPS"), _tick("reportedEPS")
        per = r.get("fiscalDateEnding")
        if sur is not None:
            t_sur = _tick("surprise")
            # HALF a tick each, not a full one. A difference of rounded numbers carries at
            # most half the rounding of each term it is built from; asserting a full tick
            # would be twice as loose as the arithmetic allows and would wave through an
            # error exactly the size of the coarsest field's last digit — which is the most
            # likely transcription error there is.
            tol = 0.5 * (t_est + t_act + t_sur) + 1e-9
            if abs((act - est) - sur) > tol:
                fails.append(dict(period=per, field="surprise", printed=sur,
                                  implied=round(act - est, 6), tol=round(tol, 6)))
            if pct is not None and est:
                implied = sur / abs(est) * 100.0
                t_pct = _tick("surprisePercentage")
                tol_pct = (0.5 * t_sur / abs(est)
                           + abs(sur) * 0.5 * t_est / (est * est)) * 100.0 + 0.5 * t_pct + 1e-9
                if abs(implied - pct) > tol_pct:
                    fails.append(dict(period=per, field="surprisePercentage", printed=pct,
                                      implied=round(implied, 4), tol=round(tol_pct, 4)))
    if pairs == 0:
        # The other half of P9.29: rows whose estimatedEPS/reportedEPS do not parse are
        # `continue`d above, so an array of rows all printed "None" — or an HTML error page
        # parsed into row-shaped dicts — ran the loop, tested NOTHING and came back with an
        # empty failure list that store() read as a pass. Zero rows examined is a refusal.
        raise SourcingRaise(
            f"the EARNINGS payload carries {len(qrows)} quarter(s) and not one of them "
            f"prints a parseable estimatedEPS/reportedEPS pair, so V5 examined nothing "
            f"(e.g. {qrows[0]}). An empty failure list from an unexamined payload is how a "
            f"vendor note reached the cache",
            "STRUCTURAL", "consensus", code="consensus.earnings_payload_unreadable")
    return fails


def earnings_check_coverage(payload):
    """What V5 was actually ABLE to examine in this payload — recorded, never assumed.

    v66 / P9.29: check_earnings_integrity() returns only failures, so "verified 44 rows
    against their own arithmetic" and "found nothing to verify" were the same answer, []. The
    shipped ROL cache is the honest version of that shape: 12 quarters, every one carrying an
    estimate and an actual, and NOT ONE carrying a `surprise` field, so the within-row
    redundancy is checkable on none of them. That is a fact about the vendor's record and it
    belongs in the cache record beside the payload, not inferred later from an empty list.
    """
    q = payload["quarterlyEarnings"]
    pairs = [r for r in q if _f(r.get("estimatedEPS")) is not None
             and _f(r.get("reportedEPS")) is not None]
    return dict(rows=len(q), est_act_pairs=len(pairs),
                redundancy_checked=sum(1 for r in pairs if _f(r.get("surprise")) is not None))


def store(symbol, endpoint, payload, provenance=None, verify=True):
    """Write a vendor payload into the cache, refusing an internally inconsistent one.

    `provenance` records anything done to the payload between the wire and the disk —
    notably truncation of a very long history — so that a later reader can tell a short
    cache from a short record. Nothing is ever silently dropped.

    IT VERIFIED NOTHING AT ALL FOR endpoint == "ESTIMATES" (v66 / P9.29). Half the data 197c
    runs on comes through that endpoint — the whole year-1 anchor is the sum of four of its
    quarterly rows — and any object whatsoever could be written under that name and served
    from the cache for the rest of the run. It gets a shape check now: not an arithmetic
    identity (the estimates carry no redundancy to check), but the structural minimum
    every reader of this cache dereferences.

    AND THAT SHAPE CHECK WAS KEYED ON A NAME NOTHING USES (v67 / P10.13). The guard compared
    `endpoint` against the bare literal "ESTIMATES" while every caller and every file on disk
    says EARNINGS_ESTIMATES, so P9.29's fix was live for a string no run ever passes and the
    real endpoint went to disk unverified. The comparison is against the resolved constant
    now — see endpoint_name(), which cache_path() shares, so the filename and the guard read
    the same string or neither of them runs.
    """
    endpoint = endpoint_name(endpoint)
    verified = None
    if verify and endpoint == EP_EARNINGS:
        bad = check_earnings_integrity(payload)
        if bad:
            raise SourcingRaise(
                f"{symbol}: EARNINGS payload fails its own arithmetic in {len(bad)} row(s) "
                f"— first {bad[0]} — refusing to cache",
                "STRUCTURAL", "consensus", code="consensus.cache_integrity")
        verified = earnings_check_coverage(payload)
    if verify and endpoint == EP_ESTIMATES:
        norm = _normalized_estimates(payload, f"consensus.store({symbol}, {EP_ESTIMATES})")
        dated = [r for r in norm["quarterlyEstimates"] + norm["annualEstimates"]
                 if _date_or_none(str(r.get("horizon"))[:10])
                 and _f(r.get("epsEstimateAverage")) is not None]
        if len(dated) < 4:
            raise SourcingRaise(
                f"{symbol}: the ESTIMATES payload carries only {len(dated)} row(s) with both "
                f"a readable horizon date and a parseable epsEstimateAverage "
                f"({len(norm['quarterlyEstimates'])} quarterly + "
                f"{len(norm['annualEstimates'])} annual rows supplied), and the year-1 anchor "
                f"is the sum of FOUR quarterly rows — refusing to cache a payload no anchor "
                f"can be built from. This endpoint used to be written to disk unverified",
                "STRUCTURAL", "consensus", code="consensus.cache_integrity")
        verified = dict(rows=len(norm["quarterlyEstimates"]) + len(norm["annualEstimates"]),
                        dated_with_estimate=len(dated))
    os.makedirs(CACHE_DIR, exist_ok=True)
    rec = dict(symbol=symbol.upper(), endpoint=endpoint,
               fetched_at=_dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
               payload=payload)
    if verified is not None:
        # WHAT V5 COULD CHECK IS WRITTEN BESIDE THE PAYLOAD. `bad == []` alone cannot tell a
        # payload verified across 44 rows from one where nothing was checkable (P9.29).
        rec["verified"] = dict(verified, endpoint=endpoint)
    if provenance:
        rec["provenance"] = provenance
    json.dump(rec, open(cache_path(symbol, endpoint), "w"), indent=1)
    return rec


def needs_refresh(symbol, last_report_date):
    """A cached surprise record is stale only once the name has REPORTED again.

    This is the whole rate-limit answer: refresh on events, not on a clock.
    Returns (bool, reason) so the scheduler can be audited.
    """
    rec = load_cached(symbol, "EARNINGS")
    if rec is None:
        return True, "no cached record — backfill"
    rows = rec["payload"].get("quarterlyEarnings") or []
    if not rows:
        return True, "cached record carries no quarters"
    # v66 / P9.34: `max(_d(r["reportedDate"]) for r in rows if r.get("reportedDate"))` raised
    # "max() arg is an empty sequence" — a bare ValueError with no `.code` — the moment no
    # cached row carried a reportedDate, which is precisely what P9.29 used to let into the
    # cache. The comprehension also used truthiness, so a row printing "N/A" survived it and
    # died inside _d(). Both are decided by _date_or_none() now, and the empty case is a
    # coded refusal.
    dated = [d for d in (_date_or_none(r.get("reportedDate")) for r in rows) if d]
    if not dated:
        raise SourcingRaise(
            f"{symbol}: the cached EARNINGS record holds {len(rows)} quarter(s) and not one "
            f"carries a readable reportedDate, so how current the cache is cannot be "
            f"established at all (an uncoded 'max() arg is an empty sequence' used to come "
            f"out of here). Re-fetch the EARNINGS endpoint for this symbol",
            "STRUCTURAL", "consensus", code="consensus.cache_rows_undated")
    newest = max(dated)
    if last_report_date is None:
        # `return False, f"cached through {newest}; no newer report known"` STOOD HERE, so
        # "we do not know when this name last reported" came back as the SAME BOOLEAN as
        # "the cache is current" (v66 / P9.35). The scheduler consumes that boolean; only the
        # reason string carried the distinction, and nothing reads the reason string. A name
        # the bulk EARNINGS_CALENDAR call did not return could therefore age indefinitely,
        # in the surprise record the year-1 bias is measured on. It is a missing input now.
        raise SourcingRaise(
            f"{symbol}: no last-report date was supplied, so whether the cache (through "
            f"{newest}) is current cannot be decided — an unknown report date used to be "
            f"answered 'current' and the name was then never refreshed. Pass the date the "
            f"bulk EARNINGS_CALENDAR call gives for this symbol, or refresh it unconditionally",
            "STRUCTURAL", "consensus", code="consensus.report_date_unknown")
    # v78 / P11.130: this line read `_d(str(last_report_date))` on a value guarded three lines
    # above for being None and for nothing else, so PRESENCE was checked and READABILITY was
    # not — the exact split _date_or_none() was written to close (P9.34), at the one date
    # field that fix did not reach. The vendor's "N/A", an empty string and an impossible
    # month (2026-13-01) each came out of here as a bare ValueError from inside
    # datetime.date.fromisoformat, with `.code` None, from the staleness test and from
    # refresh_plan alike; per P9.46 interventions.Handler buckets an uncoded raise by its
    # traceback site and an unclassified raise defaults to the class that PERMITS promotion.
    # An unreadable report date decides staleness no better than a missing one, so it is the
    # same refusal, with a code of its own so the two vendor faults do not pool.
    supplied = _date_or_none(last_report_date)
    if supplied is None:
        raise SourcingRaise(
            f"{symbol}: the last-report date supplied is {last_report_date!r}, which does not "
            f"read as a date, so whether the cache (through {newest}) is current cannot be "
            f"decided — this used to escape as an uncoded ValueError from inside "
            f"fromisoformat. Pass an ISO date from the bulk EARNINGS_CALENDAR call, or "
            f"refresh this symbol unconditionally",
            "STRUCTURAL", "consensus", code="consensus.report_date_unreadable")
    if supplied > newest:
        return True, f"reported {last_report_date}, cache holds {newest}"
    return False, f"cached through {newest} — current"


# ------------------------------------------------ the fiscal calendar (V6)

def _last_day(year, month):
    return _dt.date(year, month, _calendar.monthrange(year, month)[1])


def fy_end_month(annual_rows, date_key="fiscalDateEnding"):
    """The month a filer's fiscal year ends in — the MODE across its annual rows.

    Select, then verify: the mode is the selection, and every rule below re-checks the
    row it lands on. The mode is used rather than the newest row precisely because the
    newest row is the one most likely to be a YTD stub (V3) and therefore off-cycle.

    `return max(set(months), key=months.count)` DECIDED A TIE BY ITERATING A SET, so which
    month came back was settled by CPython's small-int hash-table layout and not by the data
    (v67 / P10.10) — and a tie is the NORMAL case here, not an edge one, because the vendor's
    annualEarnings array is short and its newest row is a YTD stub. Measured on the shipped
    ROL cache, which carries exactly two annual rows, months {12: 1, 6: 1}: the Q2 vintage
    happened to give 12 and V3 correctly dropped 2026-06-30, while the SAME payload one
    quarter earlier — newest row the 2026-03-31 stub, EPS 0.24 — gave 3 for a December filer,
    V3 did not fire at all, and a single quarter's 0.24 survived in the annual array as a
    complete fiscal year. For a December filer with one real year and one stub the stub's
    month won in 7 of the 11 possible stub months; only {04, 05, 06, 07} left 12 standing.
    The quantity V3 exists to remove, disabled for one vintage in four by arithmetic on a
    month number.

    THE TIE IS BROKEN BY THE FUNCTION'S OWN STATED EVIDENCE, NOT BY AN INVENTED PRECEDENCE.
    The paragraph above says why the mode is preferred to the newest row: the newest row is
    the one most likely to be a YTD stub, and V3's whole premise is that a stub can only ever
    be the newest row — every older annual row is a CLOSED fiscal year and therefore on
    cycle. So where the mode does not discriminate, the newest row is dropped and the mode is
    re-taken over the rows that cannot be stubs. The newest row is identified by its DATE and
    not by its position, because nothing here guarantees the vendor's ordering. A tie that
    survives that has no evidence behind it and is REFUSED rather than resolved by hash
    order — the caller can pass `month=` to drop_ytd_stubs if it knows the filer's calendar
    from somewhere this payload does not.
    """
    dated = [(str(r[date_key])[:10], int(str(r[date_key])[5:7])) for r in annual_rows
             if r.get(date_key) and str(r[date_key])[5:7].isdigit()]
    if not dated:
        raise SourcingRaise("no annual rows carry a period end — cannot locate the fiscal year",
                            "STRUCTURAL", "consensus", code="consensus.fy_month_unknown")

    def _modal_months(pairs):
        """Every month tied for most frequent, in ascending order — never just one of them."""
        months = [m for _, m in pairs]
        counts = {m: months.count(m) for m in set(months)}
        top = max(counts.values())
        return sorted(m for m, c in counts.items() if c == top)

    top = _modal_months(dated)
    if len(top) == 1:
        return top[0]
    newest = max(d for d, _ in dated)
    closed = [p for p in dated if p[0] != newest]
    settled = _modal_months(closed) if closed else []
    if len(settled) == 1:
        return settled[0]
    raise SourcingRaise(
        f"the filer's fiscal year end month is not decided by these annual rows: months "
        f"{sorted(m for _, m in dated)} tie at {top}, and dropping the newest row {newest} "
        f"(the only one V3 can be a YTD stub) leaves {settled or 'nothing'}. A tie used to be "
        f"broken by set-iteration order, which handed drop_ytd_stubs a stub's month for one "
        f"vintage in four and switched V3 off. Supply more annual rows, or pass the filer's "
        f"fiscal year end month explicitly with month=",
        "STRUCTURAL", "consensus", code="consensus.fy_month_ambiguous")


def fy_containing(d, month):
    """The fiscal-year END DATE of the fiscal year that contains date `d`.

    THIS IS THE FIX FOR THE CALENDAR-YEAR ASSUMPTION. Every grouping in this module used
    to key a quarter to a fiscal year by the first four characters of its date, which is
    the calendar year. That is correct for a December filer and WRONG for every other
    one, and it fails SILENTLY: on COST (August FY) it summed FY27-Q1 with FY26-Q2..Q4
    and the annual cross-check still passed at 1.5%, so a 2.9% error in the year-1 anchor
    arrived stamped 'verified'. A check that agrees while the inputs beneath it disagree
    is the exact failure species this project has failed three acceptance tests on.

    IT SNAPPED TO THE MONTH END WITH NO DRIFT ALLOWANCE, WHICH PUT A JANUARY-CROSSING
    FISCAL YEAR END A WHOLE YEAR OUT (v64 / P8.64). The lattice point is a calendar month
    end, but a 52/53-week filer's year end wanders either side of it — JNJ closed FY2025 on
    2026-01-03 — and `d <= end` sent that date to 2026-12-31, twelve months from the year
    it ends, while its own quarters mapped to 2025-12-31. Nothing matched anything and
    drop_ytd_stubs' V3 never fired. A date falling within FY_END_TOL_DAYS AFTER a lattice
    point now belongs to the year ending at that point — the same drift allowance
    quarters_of_fy already applies, so the two functions agree about where a year ends.
    Dates more than a week past a month end are unaffected: 2025-11-30 on an August filer
    still belongs to FY2026, and 2026-09-30 still belongs to FY2027.
    """
    d = _d(str(d))
    prev = _last_day(d.year - 1, month)
    if (d - prev).days <= FY_END_TOL_DAYS:
        return prev
    end = _last_day(d.year, month)
    return end if (d - end).days <= FY_END_TOL_DAYS else _last_day(d.year + 1, month)


FY_END_TOL_DAYS = 7            # a 52/53-week year end drifts up to a week either side
FY_QUARTER_SPAN_DAYS = 300     # a fiscal year's FIRST quarter ends 273-280d before its end


def quarters_of_fy(qdates, fy_end, month=None):
    """The quarter end dates belonging to the fiscal year ending `fy_end`.

    IT MATCHED ON `_last_day` EQUALITY, WHICH NO 52/53-WEEK FILER CAN EVER SATISFY (P5.10).
    Every candidate quarter was mapped through fy_containing() onto a CALENDAR MONTH END and
    then compared for EXACT EQUALITY against the recorded fiscal year end. For a December
    filer the two are the same date and the rule worked; for a 52/53-week filer they are
    never the same date, and the failure is total rather than partial —
    anchor_from_quarters with fy_label 2026-12-26 and quarters ending 2026-03-28 ..
    2026-12-26 selected NOTHING and raised `consensus.quarters_insufficient: selection
    yielded 0 quarterly consensus points`, so the non-guider anchor was BLOCKED for that
    whole class of issuer. primitives.py's RC5 note counts 11 of 33 harvest names as
    non-calendar filers whose MM-DD drifts year to year (TSCO 1228, JNJ 0103), which is
    also why no fixed MM-DD field can be substituted for this: JNJ's year end crosses the
    January boundary and the month anchor is then a MONTH away, not a week.

    THE RECORDED FISCAL YEAR END IS THE AUTHORITY NOW, not a calendar month derived from
    it. A quarter belongs to the year ending `fy_end` when it ends no more than
    FY_END_TOL_DAYS after that date (the 53rd week's drift) and no more than
    FY_QUARTER_SPAN_DAYS before it. Those bounds separate cleanly: the year's own first
    quarter ends 273-280 days back and the PREVIOUS year's end is 364-366 days back, a
    64-day margin, so no widening of the tolerance is being traded against correctness.
    `month` is still accepted for compatibility and is deliberately NOT consulted —
    reading a calendar month instead of the filer's own reported end IS the defect.
    (fy_containing() still returns a month END — the lattice point — but it now allows the
    same FY_END_TOL_DAYS of drift on the way in, because a January-crossing year end was
    landing a full year away from its own quarters. THE PARENTHESIS HERE USED TO EXCUSE
    drop_ytd_stubs on the ground that it "maps BOTH sides of its comparison through the
    same function, so the drift cancels there". It did not: it compared the row's RAW date
    against a mapped one, which is v64 / P8.64, and the excuse is what stopped anyone
    looking. Both of its sides are mapped now.)
    """
    fy = _d(str(fy_end))
    lo = fy - _dt.timedelta(days=FY_QUARTER_SPAN_DAYS)
    hi = fy + _dt.timedelta(days=FY_END_TOL_DAYS)
    return sorted(k for k in qdates if lo < _d(str(k)) <= hi)


# The longest a fiscal year can be: 53 weeks. It is not a tolerance, it is the length of the
# thing — a fiscal year that CONTAINS the as-of date therefore ends at most this many days
# after it, so an "ahead[0]" further out than this is not year 1, it is the first year the
# payload happens to carry. See current_fiscal_year (v67 / P10.8).
MAX_FY_REMAINING = 371


def current_fiscal_year(payload, as_of):
    """Which fiscal year is 'year 1' for a non-guider — decided by the calendar, not taste.

    The vendor labels each annual estimate row by its fiscal-year END date, so the answer
    is a lookup: the first FY row ending on or after the AS-OF DATE. `days_remaining` comes
    back with it because a fiscal year about to close is not a forward year, and the caller
    must not be able to ignore that silently — see year1_anchor().

    P4.3: this opened `as_of = as_of or _dt.date.today()`, so a backtest that did not pass
    a date chose "year 1" against the wall clock — on a 2021 as-of that is the 2026 fiscal
    year, and every days_remaining and MIN_FY_REMAINING verdict built on it. The parameter
    is REQUIRED now and None raises rather than defaulting.

    AND THE DEFECT SURVIVED THE REMOVAL OF THE WALL CLOCK (v67 / P10.8). Passing the date
    explicitly did not change the answer, because `fys` is built ONLY from annualEstimates
    and Alpha Vantage publishes exactly TWO annual rows — so `ahead[0]` was the payload's
    oldest annual horizon for every as-of date from -infinity to that row's own end. Measured
    on the shipped WSO cache: current_fiscal_year(est, "2021-06-30") came back fy_end
    2026-12-31, days_remaining 2010, and year1_anchor then handed that to fiscal_year_anchor
    and published 12.1431 — BIT-IDENTICAL at 2021-06-30, 2022-03-01 and 2026-08-30, while the
    bias measured beside it on the same as-of date moved from +0.15472 to -0.05281. The two
    halves of 197c were answering different fiscal years: a bias measured over the quarters
    reported by 2022, applied to a year closing in 2026. The paragraph above describes that
    outcome in the past tense and it was still live; only its CAUSE had been removed.

    MIN_FY_REMAINING BOUNDED THIS FROM BELOW ONLY, which is why 2010 days looked like an
    answer. The other side of the bound is not a tolerance and is not a choice: year 1 is the
    fiscal year that CONTAINS the as-of date, and a fiscal year is at most 53 weeks long, so
    its end is at most MAX_FY_REMAINING days away. Further out than that means the payload's
    annual coverage BEGINS AFTER the as-of date and the year the date falls in is simply not
    in it — which no substitution can repair, so it is refused. The date now reaches the
    published number: outside the payload's coverage there is no number.
    """
    as_of = _as_of_date(as_of, "consensus.current_fiscal_year")
    norm = _normalized_estimates(payload, "consensus.current_fiscal_year")
    fys = sorted({str(r["horizon"])[:10] for r in norm["annualEstimates"] if r.get("horizon")})
    ahead = [f for f in fys if _d(f) >= as_of]
    if not ahead:
        raise SourcingRaise(
            f"every annual consensus row ends before {as_of} — no forward fiscal year to anchor",
            "STRUCTURAL", "consensus", code="consensus.no_forward_fy")
    fy = ahead[0]
    remaining = (_d(fy) - as_of).days
    if remaining > MAX_FY_REMAINING:
        raise SourcingRaise(
            f"the earliest annual consensus row this payload carries ends {fy}, {remaining}d "
            f"after the as-of date {as_of} — further than one whole fiscal year "
            f"({MAX_FY_REMAINING}d, 53 weeks), so it is NOT the fiscal year containing "
            f"{as_of}; that year is absent from the payload and {fy} is merely the oldest "
            f"annual horizon on offer (rows: {fys}). Year 1 used to be read off this row for "
            f"every as-of date back to -infinity, publishing one bit-identical anchor beside "
            f"a bias that did move with the date. Supply an EARNINGS_ESTIMATES payload whose "
            f"annual rows cover {as_of}, or run this name at an as-of date inside the "
            f"coverage this payload has",
            "STRUCTURAL", "consensus", code="consensus.fy_outside_payload")
    return dict(fy_end=fy, days_remaining=remaining, next_fy=ahead[1] if len(ahead) > 1 else None,
                note=f"FY ending {fy}, {remaining}d remaining")


MIN_FY_REMAINING = 90          # half the six-month horizon


ANCHOR_SPLIT_TOL = 0.05    # V7; see the calibration note below
# A quarter that ended this long before the as-of date HAS been reported by it. The SEC's
# 10-Q deadline is 40 days for a large accelerated filer and 45 for an accelerated one; 100
# leaves the annual 10-K's 60-day deadline and a late filer inside the margin, and is what
# V7 uses to tell "this quarter has not reported yet" from "this payload does not know".
REPORTED_BY_DAYS = 100


def year1_anchor(payload, earnings, as_of):
    """The 197c year-1 anchor, end to end — and V7, the check that decides whether it exists.

    THE NEARLY-CLOSED YEAR. On 2026-08-30 COST's FY2026 has ONE DAY left. Anchoring a
    six-month view on it puts five and a half of those months outside the year the anchor
    covers. The obvious repair — roll to the next fiscal year — is NOT AVAILABLE from the
    data: the vendor publishes roughly two quarters ahead, so FY2027 has one quarterly
    estimate, not four, and V1 forbids anchoring on the annual field instead. So this
    RAISES rather than guessing, and the construction that resolves it has to match how
    rule 197 treats a nearly-closed year for GUIDERS or the two branches diverge on names
    that differ only in whether the company happens to issue guidance.

    V7 — THE TWO ADMISSIBLE CONSTRUCTIONS MUST AGREE. By the time year 1 is anchored, some
    of its quarters have already REPORTED, and the vendor does not backfill a reported
    quarter's estimate row with the actual. That leaves exactly two defensible ways to
    build the year, and they are not the same number:

        est-only    sum the four quarterly ESTIMATES. One basis throughout (adjusted
                    consensus), but stale for every quarter already reported.
        actual+est  actuals for the reported quarters, estimates for the rest. Current,
                    but the vendor's `reportedEPS` is GAAP while `estimatedEPS` is
                    adjusted, so it can mix two bases. VERIFIED, not inferred: Alpha
                    Vantage's GOOGL reportedEPS equals us-gaap:EarningsPerShareDiluted
                    from the filings digit for digit — 2.81 / 2.31 / 2.87 / 5.11 / 9.11
                    for 2025-03-31 through 2026-06-30.

    On ROL, WSO, JBHT and COST the two land within 1.4-3.0% of each other and the choice
    does not matter. On GOOGL they are 72.7% apart, because two GAAP quarters carrying
    large unrealised equity gains (2026-03-31 +102%, 2026-06-30 +216% "surprises") sit
    inside the year. There the choice between two defensible constructions moves year 1 by
    a factor of 1.7 — and a score built on a number that arbitrary is exactly the
    manufactured convergence this project has failed three acceptance tests on. So it
    RAISES: not because either construction is wrong, but because the data does not decide
    between them.

    Note what V7 does that V1 could not. V1 compares the quarterly sum to the vendor's
    annual field, and on GOOGL it fires — but for the wrong reason, blaming the annual
    field. The annual field tracks the actual+est construction to 0.18% on GOOGL, 0.19% on
    JBHT and 0.80% on ROL: it is rebuilt from actuals plus forward estimates, and it is
    the est-only sum that is stale. V1 was reading the right disagreement off the wrong
    pair of numbers.

    CALIBRATION, STATED. ANCHOR_SPLIT_TOL = 5% sits above the four clean observations
    (1.4, 1.7, 2.9, 3.0%) and an order of magnitude below the defect (72.7%). n = 5 names.
    It is a threshold on real but thin evidence and must be re-fitted as the corpus grows;
    the gap itself is always returned so the calibration can be audited from run logs
    rather than re-derived.

    P4.3: `as_of = as_of or _dt.date.today()` stood here too, and this is the function that
    decides which quarters count as REPORTED — so a backtest without a date substituted
    actuals the analysis date could not have known and then certified the two constructions
    against each other on that basis. Both `earnings` and `as_of` are REQUIRED now; pass
    `earnings=None` explicitly to skip V7. Ordering `earnings` before `as_of` is not
    cosmetic: it keeps every existing positional call site meaning what it meant, so a
    caller that forgets the date fails loudly instead of silently binding a surprise
    payload to `as_of`.
    """
    as_of = _as_of_date(as_of, "consensus.year1_anchor")
    cf = current_fiscal_year(payload, as_of)
    if cf["days_remaining"] < MIN_FY_REMAINING:
        raise SourcingRaise(
            f"year-1 fiscal year ends {cf['fy_end']}, {cf['days_remaining']}d away "
            f"(< {MIN_FY_REMAINING}d, half the six-month horizon), and the next fiscal year "
            f"cannot be summed from four quarterly estimates — no defensible year-1 anchor",
            "STRUCTURAL", "consensus", code="consensus.fy_nearly_closed")
    # V1's cross-check is DEFERRED past V7 deliberately. On GOOGL both fire, and V1's
    # message blames the annual field while V7 names the actual cause; whichever runs
    # first is the diagnosis a reader acts on, so the more informative one runs first.
    a = fiscal_year_anchor(payload, cf["fy_end"], cross_check=False)
    a["days_remaining"] = cf["days_remaining"]
    a["basis"] = "est-only"
    if earnings is None:
        a["v7"] = "not run — no surprise record supplied"
        _v1(a)
        return a

    # V7 CERTIFIED "constructions agree to 0.00%" ON A PAYLOAD IT COULD NOT READ (v66 /
    # P9.27). `for r in earnings.get("quarterlyEarnings") or []` turned a rate-limit note, an
    # empty dict, a schema-drifted key or an all-"None" reportedEPS array into "no quarter
    # has reported", so `hybrid` equalled the est-only sum BY CONSTRUCTION, gap came out
    # exactly 0.0, and the record asserted that the two admissible constructions agree. The
    # documented way to skip V7 is earnings=None, which records "not run"; a GARBAGE payload
    # got a POSITIVE CERTIFICATION instead. Measured on the real GOOGL fixtures as of
    # 2026-08-30: fed real data the name RAISES consensus.anchor_construction_split (a 72.7%
    # split); with the earnings payload replaced by a rate-limit note it PUBLISHED anchor
    # 11.908, v7 "constructions agree to 0.00%" and reported_quarters [] — when GOOGL's
    # FY2026 quarters reported by that date are 2026-03-31 and 2026-06-30. That is the
    # manufactured convergence the docstring above says V7 exists to stop.
    if not isinstance(earnings, dict) or not isinstance(earnings.get("quarterlyEarnings"), list) \
            or not earnings["quarterlyEarnings"]:
        raise SourcingRaise(
            f"V7 was handed an earnings payload with no usable `quarterlyEarnings` array "
            f"(got a {type(earnings).__name__} with keys "
            f"{sorted(earnings)[:6] if isinstance(earnings, dict) else 'n/a'}). V7 compares "
            f"the est-only sum against actuals-for-reported-quarters, and a payload with no "
            f"readable quarter makes those two constructions IDENTICAL, which reads as a "
            f"0.00% agreement rather than as a failure to read the vendor. Pass "
            f"earnings=None to record V7 as not run, or supply the EARNINGS payload",
            "STRUCTURAL", "consensus", code="consensus.earnings_payload_unreadable")
    act = {}
    for r in earnings["quarterlyEarnings"]:
        v, rd = _f(r.get("reportedEPS")), _date_or_none(r.get("reportedDate"))
        if v is not None and rd and rd <= as_of:
            act[str(r["fiscalDateEnding"])[:10]] = v
    # AND THE DERIVED REPORTED SET MUST BE CONSISTENT WITH THE AS-OF DATE. A payload that
    # parses but carries none of year 1's already-closed quarters is the same defect wearing
    # a valid shape: a quarter that ended more than REPORTED_BY_DAYS before the analysis date
    # has been reported by then (the SEC's own 10-Q deadline is 40-45 days for a large
    # accelerated filer), so its absence means the record is stale or truncated, not that the
    # quarter is still open. Without this, "no quarter has reported" is unfalsifiable.
    overdue = [k for k in a["quarters"]
               if (as_of - _d(k)).days > REPORTED_BY_DAYS and k not in act]
    if overdue:
        raise SourcingRaise(
            f"the earnings payload reports no actual for {overdue}, "
            f"{'which ended' if len(overdue) == 1 else 'which ended'} more than "
            f"{REPORTED_BY_DAYS}d before the as-of date {as_of} and must therefore have been "
            f"reported by it (it carries {len(earnings['quarterlyEarnings'])} row(s), newest "
            f"{max((str(r.get('fiscalDateEnding'))[:10] for r in earnings['quarterlyEarnings']), default='none')}). "
            f"V7 would otherwise treat those quarters as UNREPORTED, which makes the "
            f"actual+est construction identical to the est-only one and certifies a 0.00% "
            f"agreement it never measured. Refresh the EARNINGS record for this symbol",
            "STRUCTURAL", "consensus", code="consensus.earnings_record_stale")
    per_q = dict(zip(a["quarters"], a["per_quarter"]))
    hybrid, comp = 0.0, []
    for k in a["quarters"]:
        if k in act:
            hybrid += act[k]; comp.append((k, "actual", act[k], per_q[k]))
        else:
            hybrid += per_q[k]; comp.append((k, "estimate", per_q[k], None))
    reported = [k for k, w, *_ in comp if w == "actual"]
    if not reported:
        # AND V7 STILL CERTIFIED "constructions agree to 0.00%" WITH NOTHING TO COMPARE
        # (v67 / P10.8, the second-order half). P9.27 closed the route where an UNREADABLE
        # earnings payload made the two constructions identical; the same certification came
        # back through the AS-OF door, on a payload that reads perfectly. Where no quarter of
        # year 1 has reported by the as-of date, `hybrid` IS the est-only sum term for term,
        # so gap is exactly 0.0 by construction and the record asserted that the two
        # admissible constructions agree. Measured on the shipped WSO pair at 2022-03-01:
        # reported_quarters [] and v7 "constructions agree to 0.00%" — a measurement of
        # nothing, printed in the same words as JBHT's real 2.92%. P9.27's overdue guard
        # cannot see this: it fires on a quarter that ENDED more than REPORTED_BY_DAYS before
        # the as-of date, and early in a fiscal year none of its quarters has ended at all.
        # An unreported year is a legitimate state, unlike an unreadable payload, so this is
        # not a refusal — it is V7 NOT RUN, stamped the way the earnings=None skip above is,
        # with construction_gap None rather than a 0.0 nobody measured.
        a.update(hybrid=hybrid, composition=comp, construction_gap=None,
                 reported_quarters=[])
        a["v7"] = (f"not run — no quarter of the fiscal year ending {a['fy_end']} had "
                   f"reported by {as_of}, so actual+est is the est-only sum term for term "
                   f"and their agreement would be a construction, not a measurement")
        _v1(a)
        return a
    gap = abs(hybrid - a["anchor"]) / abs(a["anchor"]) if a["anchor"] else float("inf")
    a.update(hybrid=hybrid, composition=comp, construction_gap=gap,
             reported_quarters=reported)
    if gap > ANCHOR_SPLIT_TOL:
        moved = [(k, e, v) for k, w, v, e in comp if w == "actual"
                 and e and abs(v - e) / abs(e) > ANCHOR_SPLIT_TOL]
        raise SourcingRaise(
            f"the two admissible year-1 constructions disagree by {gap:.1%} "
            f"(tolerance {ANCHOR_SPLIT_TOL:.0%}): summing four quarterly estimates gives "
            f"{a['anchor']:.4f}, substituting actuals for the {len(a['reported_quarters'])} "
            f"already-reported quarters gives {hybrid:.4f}. Driven by "
            f"{', '.join(f'{k} est {e:.4f} vs actual {v:.4f}' for k, e, v in moved) or 'no single quarter'}"
            f" — the vendor's reportedEPS is GAAP where its estimates are adjusted, so the "
            f"gap is a basis conflict, not a beat. The data does not choose the anchor",
            "STRUCTURAL", "consensus", code="consensus.anchor_construction_split")
    a["v7"] = f"constructions agree to {gap:.2%} (est-only {a['anchor']:.4f} / actual+est {hybrid:.4f})"
    _v1(a)
    return a


def _v1(a):
    """V1 applied after V7, against the anchor actually chosen.

    v66 / P9.26: this was guarded on `a.get("gap") is not None` and STAMPED NOTHING. Where
    fiscal_year_anchor() handed back gap=None — an absent annual row, a row printed "None",
    or a quarterly sum of exactly 0.0 — V1 simply did not run and the returned anchor
    carried no field saying so, so a reader had no way to tell a V1 that passed from a V1
    that never happened. V7 stamps 'not run — no surprise record supplied' when it skips;
    V1 now stamps its own verdict, and its inputs are refused at the source rather than
    turned into a None that reads as a pass.
    """
    gap = a["gap"]                      # fiscal_year_anchor refuses to return this as None
    if gap > ANNUAL_TOL:
        raise SourcingRaise(
            f"FY{a['fy']}: consensus annual field {a['annual_cross']:.4f} disagrees with the "
            f"sum of its own four quarters {a['anchor']:.4f} by {a['gap']:.1%} — the annual "
            f"figure is not reconcilable and must not anchor",
            "STRUCTURAL", "consensus", code="consensus.annual_vs_quarters")
    a["v1"] = (f"annual field {a['annual_cross']:.4f} reconciles with the sum of its own "
               f"four quarters {a['anchor']:.4f} to {gap:.2%} (tolerance {ANNUAL_TOL:.0%})")


# ------------------------------------------------- V1 · annual vs quarterly sum

def anchor_from_quarters(estimates, fy_label=None, as_of=None):
    """The year-1 anchor: the SUM OF QUARTERLY consensus EPS, with the annual field
    used only to cross-check. Raises where the two disagree beyond ANNUAL_TOL."""
    q = estimates.get("quarterlyEstimates") or estimates.get("quarterly") or []
    a = estimates.get("annualEstimates") or estimates.get("annual") or []

    # THE SAME FALSY-ZERO DEFECT AS THE CROSS-CHECK BELOW, ONE STEP EARLIER (P5.2). The
    # value was picked with `r.get(a) or r.get(b) or ...`, and `or` cannot tell "this field
    # is absent" from "this field is 0.0" — so an annual or quarterly consensus row printed
    # as exactly zero was not merely mis-selected, it was DROPPED FROM THE PAYLOAD
    # ENTIRELY. That is how {2017-12-31: 4.90, 2026-12-31: 0.0} arrived at the cross-check
    # below looking like a payload with no FY2026 row at all, which the old `or` there then
    # answered by substituting 2017. Fields are chosen by PRESENCE now, first one that
    # parses wins, and a legitimate 0.0 survives to be checked like any other number.
    _VKEYS = ("epsEstimateAverage", "eps_estimate_average", "estimatedEPS", "eps")

    def horizon(rows):
        out = {}
        for r in rows:
            h = r.get("horizon") or r.get("fiscalDateEnding") or r.get("date")
            v = next((x for x in (_f(r[k]) for k in _VKEYS if k in r) if x is not None), None)
            if h and v is not None:
                out.setdefault(str(h)[:10], v)
        return out

    qs, ann = horizon(q), horizon(a)
    if len(qs) < 4:
        raise SourcingRaise(
            f"only {len(qs)} quarterly consensus points — cannot sum a full forward year",
            "STRUCTURAL", "consensus", code="consensus.quarters_insufficient")

    if fy_label is not None:
        keys = quarters_of_fy(qs, fy_label)
    elif as_of is not None:
        keys = sorted(k for k in qs if _d(k) >= _d(str(as_of)))[:4]
    elif len(qs) == 4:
        keys = sorted(qs)
    else:
        # `sorted(qs)[:4]` used to stand here — the four OLDEST rows in the payload.
        # Harmless while the cache held only forward estimates (ROL's compact payload),
        # silently catastrophic the moment a payload carries history: WSO and COST both
        # reach back to 2017, so the "year-1 anchor" would have been built from 2017.
        # With more than four quarters on the table the selection is not implied by the
        # data, so it is REFUSED rather than guessed.
        raise SourcingRaise(
            f"{len(qs)} quarterly consensus points supplied with neither a fiscal year "
            f"nor an as-of date — which four make up year 1 is not implied by the data",
            "STRUCTURAL", "consensus", code="consensus.quarter_selection_ambiguous")
    if len(keys) != 4:
        raise SourcingRaise(
            f"selection yielded {len(keys)} quarterly consensus points, not 4 ({keys})",
            "STRUCTURAL", "consensus", code="consensus.quarters_insufficient")

    total = sum(qs[k] for k in keys)

    # `cross = ann.get(akey) or ann[sorted(ann)[0]]` STOOD HERE, AND IT SUBSTITUTED THE
    # OLDEST ANNUAL ROW IN THE PAYLOAD WHENEVER THE RIGHT ONE WAS ABSENT — OR LEGITIMATELY
    # ZERO (P5.2). `or` cannot tell "no such row" from "that row is 0.0", and both fell
    # through to `sorted(ann)[0]`, which is the EARLIEST fiscal year the payload carries.
    # The module's own note thirty lines up records that WSO and COST payloads reach back to
    # 2017, so the substitution is not hypothetical: four FY2026 quarters at 1.20 (sum 4.80)
    # against annual rows {2017-12-31: 4.90, 2026-12-31: 0.0} produced annual_cross 4.90, a
    # gap of 2.08%, and V1 PASSED — the FY2026 anchor reconciled against 2017 and stamped
    # verified. That is the same species as the calendar-year bug fy_containing() was
    # written for: a cross-check that agrees while the things beneath it disagree.
    #
    # The row is taken by KEY now and by nothing else, and a missing key RAISES. V1 is a
    # correctness gate, and a gate that borrows another year's number to have something to
    # compare against is worse than no gate, because it reports a pass.
    cross = None
    if ann:
        # With a fiscal year named, that IS the key. Without one, `keys` is the set this
        # function selected and its LAST member is the fiscal year end those four quarters
        # run to — which the previous line re-derived through fy_containing() and a modal
        # month, reintroducing the calendar-month assumption on a value it already had.
        akey = str(fy_label)[:10] if fy_label else str(keys[-1])
        if akey not in ann:
            raise SourcingRaise(
                f"the payload carries annual consensus rows for {sorted(ann)} but none for "
                f"{akey}, the fiscal year end these four quarters {keys} run to — V1's "
                f"cross-check cannot be run and another year's row may not stand in for it "
                f"(the oldest row used to, silently). Supply the annual row for {akey}, or "
                f"pass no annual array at all if this selection is a next-twelve-months set "
                f"rather than a fiscal year",
                "STRUCTURAL", "consensus", code="consensus.annual_row_missing")
        cross = ann[akey]
    # `if cross is not None and total:` STOOD HERE (v66 / P9.26). The second half is the
    # falsy-zero pattern this function's own P5.2 comment condemns, still live: a year-1
    # quarterly sum of exactly 0.0 skipped V1 ENTIRELY, against an annual field of any size.
    # A zero sum is a measured quantity, not a missing one — see _relative_gap().
    if cross is not None:
        gap = _relative_gap(cross, total)
        if gap > ANNUAL_TOL:
            raise SourcingRaise(
                f"consensus annual field {cross:.4f} disagrees with the sum of its own "
                f"four quarters {total:.4f} by {gap:.1%} (tolerance {ANNUAL_TOL:.0%}) — "
                f"the vendor's annual figure is not reconcilable and must not anchor",
                "STRUCTURAL", "consensus", code="consensus.annual_vs_quarters")
    return dict(anchor=total, quarters=keys, per_quarter=[qs[k] for k in keys],
                annual_cross=cross,
                # `gap=None if cross is None or not total else ...` (P9.26): gap None meant
                # BOTH "no annual array was supplied, which is the documented next-twelve-
                # months case" AND "the sum is 0.0", and only the first is a legitimate skip.
                gap=None if cross is None else _relative_gap(cross, total),
                v1=("not run — no annual consensus array supplied (a next-twelve-months "
                    "selection, not a fiscal year)" if cross is None else
                    f"annual field {cross:.4f} vs the sum of its own four quarters "
                    f"{total:.4f}, gap {_relative_gap(cross, total):.2%} "
                    f"(tolerance {ANNUAL_TOL:.0%})"))


# ---------------------------------------------------- V2 · split conventions

def normalize_estimate_history(rows, split_effectives, date_key="fiscalDateEnding",
                               value_keys=("estimatedEPS", "reportedEPS"),
                               diff_keys=("surprise",),
                               published_key="reportedDate"):
    """Rescale per-share history onto the CURRENT convention using tagged split factors
    and the FILED-DATE LATTICE — never a ratio between consecutive periods, which cannot
    distinguish a split from a real earnings move (the CAT/FAST lesson).

    split_effectives: [(EX_DATE, factor)] — EXACTLY TWO ELEMENTS PER ENTRY, factor > 1 for
    a forward split.

    `value_keys` are per-share AMOUNTS and divide by the factor. `diff_keys` are DIFFERENCES
    of those amounts — Alpha Vantage's `surprise` is reportedEPS minus estimatedEPS — and
    divide by the same factor for the same reason; they were left behind (v78 / P11.127, see
    the site below). `surprisePercentage` is a RATIO of two amounts that both scale, so it is
    invariant and appears in neither list: rescaling it would be the mirror-image defect.

    IT CUT ON THE ROW'S FISCAL PERIOD END, NOT ON THE DATE THE ROW WAS PUBLISHED (v64 /
    P8.63). A quarter's estimate and actual are printed on the convention in force when
    the vendor PUBLISHES them, which is the reportedDate, and every split leaves exactly
    one row whose period ends before the ex-date and whose publication falls after it —
    always the first row already restated onto the new convention. That row was divided by
    the full factor a SECOND time. GOOGL's 20:1 went ex 2022-07-18; its 2022-06-30 row
    carries estimatedEPS 1.3000 POST-SPLIT (reportedDate 2022-07-26, reportedEPS 1.21) and
    came out as 0.065, twenty times wrong, in the surprise record the year-1 bias term is
    measured on. V2 in this module's header says "filed-date lattice, never a ratio" and
    the period end is neither. `published_key` is the discriminator now, and a row that
    carries no publication date RAISES (`consensus.publication_row_undated`): a split
    history cannot be placed on the lattice without one, and guessing with the period end
    is the defect itself.

    THE PARAMETER WAS NAMED `split_events` AND ACCEPTED ANY TUPLE SHAPE, WHICH MADE THE
    ONE OBVIOUS INTEGRATION IN THE PACKAGE A TRAP (P5.13). The only producer of split
    facts here is `primitives.split_events`, and it returns (CONTEXT_END, factor,
    first_filed) — its first element is the END OF THE CONTEXT THE SPLIT WAS DISCLOSED IN,
    not the ex-date, and the two differ by up to a full fiscal period.
    `primitives.per_share_normalized` says so at its own rescale site in as many words:
    "Compare against the split fact's FIRST FILING, not its context end." Wiring the two
    together — which the shared name invited, and which the old `[(e[0], e[1]) if len(e)
    == 2 else (e[0], e[1]) for e in ...]` comprehension quietly accepted, both arms being
    identical — would have rescaled EVERY estimate row between the true ex-date and that
    context end by the FULL factor, silently, in the surprise record the year-1 bias is
    measured on.

    THE CONSUMER IS THE SIDE THAT CHANGED, because the producer cannot be fixed: an
    ex-date is not in companyfacts. `primitives.split_events` reports what the issuer
    tagged, and the ex-date is recovered from the PRICE GAP by
    `primitives.locate_and_adjust_splits`, whose `applied[i]["ex_date"]` is the value this
    function wants. So the parameter is renamed off the collision, and a 3-tuple — the
    exact shape `primitives.split_events` emits — is now REFUSED by shape, with the
    conversion named in the message. The trap cannot be walked into by accident any more;
    it has to be argued past.
    """
    if not split_effectives:
        return rows, []
    ev = []
    for e in split_effectives:
        e = tuple(e)
        if len(e) != 2:
            raise SourcingRaise(
                f"normalize_estimate_history was handed a {len(e)}-element split entry "
                f"{e!r}; this argument is [(EX_DATE, factor)] and nothing else. "
                f"`primitives.split_events` returns (CONTEXT_END, factor, first_filed) and "
                f"its first element is the split fact's CONTEXT END, which can precede the "
                f"ex-date by a full fiscal period — rescaling on it multiplies every "
                f"estimate row in between by the whole factor. Recover the ex-date from the "
                f"price gap with primitives.locate_and_adjust_splits(...)['splits'][i]"
                f"['ex_date'] and pass (ex_date, factor) pairs",
                "STRUCTURAL", "consensus", code="consensus.split_effective_date_required")
        ev.append((str(e[0])[:10], float(e[1])))
    ev.sort()
    out, touched = [], []
    for r in rows:
        r = dict(r)
        d = r.get(date_key)
        # v64 / P8.63: the cut was `if str(d)[:10] < eff`, d being the row's fiscal PERIOD
        # END, and a row with no period end was passed through unrescaled. Both are wrong
        # for the same reason: what settles a row's split convention is WHEN THE VENDOR
        # PUBLISHED IT. The period end is now carried for the `touched` record only, and
        # the lattice cut is on the publication date, which is REQUIRED — never defaulted
        # back to the period end, which is how GOOGL 2022-06-30 got halved twenty times.
        pub = r.get(published_key)
        try:
            pub_d = _d(str(pub))
        except (TypeError, ValueError):          # absent, empty, or not a date at all
            pub_d = None
        if pub_d is None:
            raise SourcingRaise(
                f"a per-share history row (period {d!r}) carries no readable "
                f"'{published_key}' (got {pub!r}), so "
                f"it cannot be placed on the filed-date lattice against split ex-date(s) "
                f"{[e for e, _ in ev]} — and its fiscal period end is NOT a substitute: the "
                f"one quarter per split that ends before the ex-date and is published after "
                f"it is already on the new convention, and cutting on the period end divides "
                f"it by the whole factor a second time (GOOGL 2022-06-30, 1.30 -> 0.065). "
                f"Supply the publication date on every row, or name the key that carries it "
                f"with published_key=",
                "STRUCTURAL", "consensus", code="consensus.publication_row_undated")
        factor = 1.0
        for eff, f in ev:
            if pub_d < _d(eff):
                factor *= f
        if factor != 1.0:
            # v78 / P11.127: ONLY `value_keys` WERE RESCALED, and Alpha Vantage prints FOUR
            # facts per quarter. `surprise` is actual MINUS estimate — a difference of two
            # per-share amounts, so it carries the same units and divides by the same factor
            # — and it was left on the pre-split convention beside two post-split values.
            # That made V2's own output fail the within-row identity V5 checks, by
            # construction: on the shipped GOOGL EARNINGS payload across its 20:1, V5 reports
            # 0 failures on the raw payload and 54 on V2's output (2022-03-31 printing a
            # surprise of -0.06 against an implied -0.003 at a tolerance of 5e-05), and
            # store() then refused V2's work with consensus.cache_integrity — the one place a
            # bad number is stopped cheaply, stopping its own sibling. `surprisePercentage`
            # is the fourth fact and is deliberately NOT here: a ratio of two amounts that
            # both divide by the factor is scale-invariant, and dividing it would corrupt the
            # one field a split cannot touch. This is arithmetic, not a judgement: the
            # difference scales, the percentage does not.
            for k in tuple(value_keys) + tuple(diff_keys):
                if _f(r.get(k)) is None:
                    continue
                # v78 / P11.126: this was `r[k] = _f(r.get(k)) / factor`, which wrote a
                # BINARY FLOAT into the surprise record. _printed_decimals counted the digits
                # of its repr as the vendor's quotation precision and V4's resolution floor
                # collapsed on formatting alone. The rescaled value is re-emitted as a
                # decimal string quantized to a tick that cannot overstate the vendor's;
                # _rescaled_print carries the argument for which tick that is.
                r[k] = _rescaled_print(r[k], factor)
            touched.append((d, factor))
        out.append(r)
    return out, touched


# --------------------------------------------------------- V3 · YTD stubs

def drop_ytd_stubs(annual_rows, quarterly_rows, value_key="reportedEPS",
                   date_key="fiscalDateEnding", month=None):
    """Remove rows from an 'annual' array that are actually year-to-date partials.

    ROL's newest annualEarnings row is 2026-06-30 -> 0.56, which equals Q1+Q2
    (0.24+0.32) on a December filer. Test: does the row equal the sum of the quarters
    that share its fiscal year and end on or before it, with FEWER than four of them?

    The row is then classified `annual.ytd_stub` (the year is not finished) or
    `annual.quarter_missing` (the row IS the year end and the vendor has lost a quarter),
    and 197c raises on the second only — see the comment at the classification below for
    what v64 / P8.64 was doing to that split on any filer whose year end drifts.
    """
    qs = {}
    for r in quarterly_rows:
        d, v = r.get(date_key), _f(r.get(value_key))
        if d and v is not None:
            qs[str(d)[:10]] = v
    m = month or fy_end_month(annual_rows, date_key)
    kept, dropped = [], []
    for r in annual_rows:
        d, v = r.get(date_key), _f(r.get(value_key))
        if not d or v is None:
            # `kept.append(r); continue` STOOD HERE, so a row the vendor printed as the
            # string "None" — the idiom this suite certifies as skipped-not-failed on the
            # QUARTERLY side — landed on the KEEP side of V3 with NO RECORD in `dropped`
            # (v66 / P9.36). Measured on the ROL shape: kept ['2026-06-30', '2025-12-31',
            # '2024-12-31'], dropped [], with the 2026-06-30 YTD stub surviving as an annual
            # row because nothing could classify it. V3 exists to stop exactly that row
            # (ROL's 0.56 half-year masquerading as a fiscal year), and an unparseable print
            # is not evidence that the row is a real fiscal year — it is evidence that V3
            # could not run on it. The keep side is a verdict, so it is refused instead.
            raise SourcingRaise(
                f"an annual row cannot be classified by V3: period {d!r}, {value_key} "
                f"{r.get(value_key)!r} does not parse as a number. Keeping it used to be "
                f"silent, and an unclassifiable row on the KEEP side is a candidate annual "
                f"EPS — a YTD stub that cannot be recognised is exactly the half-year V3 "
                f"exists to remove. Drop the row upstream and say so, or supply its value",
                "STRUCTURAL", "consensus", code="consensus.annual_row_unreadable")
        d = str(d)[:10]
        fy = fy_containing(d, m)
        same = sorted(k for k in qs if fy_containing(k, m) == fy and k <= d)
        if 0 < len(same) < 4:
            partial = sum(qs[k] for k in same)
            if v != 0 and abs(partial - v) / abs(v) <= STUB_TOL:
                # TWO ROOT CAUSES, ONE OLD CODE. Splitting them is the difference between
                # "the vendor has not finished the year" and "the vendor has LOST a quarter
                # and silently reported the short sum as the full year". Both must leave the
                # annual array; only the second is a data defect, and only the second says
                # anything about the quarterly record the bias term is measured on.
                #
                # v64 / P8.64: this read `partial_year = d < str(fy)` — the row's RAW date
                # against a date that had been through fy_containing(), so only ONE side of
                # the comparison was normalised. On a 52/53-week filer the raw end is never
                # the month end its own fiscal year maps to, so `d < fy` was TRUE for every
                # row including the ones that ARE the year end: an FY ending 2026-12-26 with
                # a quarter the vendor had lost came out `annual.ytd_stub`, and 197c only
                # RAISES on `annual.quarter_missing`, so the understated year passed as an
                # unfinished one. The two sides are both real dates on the same lattice now,
                # compared with the same 53rd-week drift allowance the lattice itself uses.
                partial_year = (fy - _d(d)).days > FY_END_TOL_DAYS
                dropped.append(dict(
                    period=d, value=v, quarters=len(same), matches_sum=round(partial, 6),
                    fy_end=str(fy),
                    reason="annual.ytd_stub" if partial_year else "annual.quarter_missing",
                    detail=(f"period ends {4 - len(same)} quarter(s) before the fiscal year "
                            f"end {fy} — a year-to-date partial") if partial_year else
                           # v64 / P8.64: this said "the fiscal year end {fy}" and printed the
                           # LATTICE point, so on the filer this branch now reaches at all the
                           # message named 2026-12-31 for a year that ends 2026-12-26. The
                           # recorded end leads and the lattice point follows it in brackets.
                           (f"row IS the fiscal year end {d} (the year ending on the {fy} "
                            f"lattice point), but only {len(same)} quarters "
                            f"({', '.join(same)}) exist in the record and they sum to it — the "
                            f"vendor's annual figure inherits its own missing quarter and is "
                            f"understated by one")))
                continue
        kept.append(r)
    return kept, dropped


# ------------------------------------------------- V4 · bias with resolution

def bias_and_resolution(quarterly_rows, as_of, window=BIAS_WINDOW):
    """The non-guider analogue of rule 197's measured guide bias.

    Returns the mean surprise AND the resolution floor implied by the vendor's decimal
    granularity. Where the measured bias is smaller than what the rounding can resolve,
    `assertable` is False and the anchor takes NO bias correction — stated, not silent.

    (a) IT TOOK NO AS-OF DATE AND FILTERED NOTHING ON `reportedDate` (P5.6). The rows were
    sorted by `fiscalDateEnding` and the newest `window` taken, so every quarter in the
    payload was pooled regardless of when the market learned it: on eight quarters whose
    last four were reported between 2026-04 and 2027-01, a backtest dated 2026-03-01
    measured a bias of +19.50% out of pure hindsight and handed it to the year-1 anchor as
    the discount. Its sibling year1_anchor() has filtered its actuals on
    `reportedDate <= as_of` since V7 was written; this function simply never did, and the
    two therefore disagreed about what the analysis date could see. `as_of` is REQUIRED
    now. A row carrying no `reportedDate` cannot be placed against it at all, so it RAISES
    rather than being quietly kept (which leaks the future) or quietly dropped (which thins
    the record without saying so) — the surprise record is what the bias term IS.

    (b) MIN_SURPRISES WAS CHECKED AGAINST `rows` WHILE THE BIAS WAS COMPUTED ON `errs`
    (P5.6). The `est == 0` rows are dropped INSIDE the loop below — after the gate — so six
    rows of which five carry estimatedEPS 0 cleared the "6 of 8" floor and then produced
    n = 1: bias +30.0%, dispersion exactly 0.0, assertable True. A bias asserted, and a
    zero dispersion published, FROM ONE QUARTER, with the floor that exists to prevent
    exactly that reporting satisfied. The floor runs after the loop now and counts the
    pairs the bias is actually measured on.
    """
    cutoff = _as_of_date(as_of, "consensus.bias_and_resolution")
    rows = [r for r in quarterly_rows
            if _f(r.get("estimatedEPS")) is not None and _f(r.get("reportedEPS")) is not None]
    # v66 / P9.34: this guard tested `not r.get("reportedDate")` — PRESENCE, not readability
    # — so the string "N/A" (and "TBD", and an empty-ish placeholder) passed it and then blew
    # up two lines down inside _d() with "Invalid isoformat string: 'N/A'", a ValueError
    # carrying no `.code`. That BYPASSED the consensus.surprise_row_undated raise written for
    # exactly this row: interventions.Handler buckets an uncoded raise as 'unclassified',
    # where it can never group with its own recurrences or reach PROMOTION_THRESHOLD. A date
    # that cannot be parsed places a row against the as-of date no better than a missing one,
    # so both are the same refusal now.
    dates = {id(r): _date_or_none(r.get("reportedDate")) for r in rows}
    undated = [f"{r.get('fiscalDateEnding')} (reportedDate {r.get('reportedDate')!r})"
               for r in rows if dates[id(r)] is None]
    if undated:
        raise SourcingRaise(
            f"{len(undated)} surprise row(s) carry no readable reportedDate (e.g. "
            f"{undated[:3]}), so "
            f"they cannot be placed against the as-of date {cutoff} — a surprise exists only "
            f"once the quarter has been REPORTED, and a row that cannot be dated is neither "
            f"kept nor dropped here. Supply reportedDate on every row, or drop the undated "
            f"ones upstream and say so in the record",
            "STRUCTURAL", "consensus", code="consensus.surprise_row_undated")
    rows = [r for r in rows if dates[id(r)] <= cutoff]
    rows.sort(key=lambda r: str(r.get("fiscalDateEnding")), reverse=True)
    rows = rows[:window]

    errs, measured = [], []
    for r in rows:
        est, act = _f(r["estimatedEPS"]), _f(r["reportedEPS"])
        if est == 0:
            continue
        errs.append((act - est) / abs(est))
        measured.append(r)
    if not errs:
        raise SourcingRaise(
            f"every estimate in the {window}-quarter window reported on or before {cutoff} "
            f"is zero — no measurable bias",
            "STRUCTURAL", "consensus", code="consensus.surprise_record_thin")
    if len(errs) < MIN_SURPRISES:
        raise SourcingRaise(
            f"only {len(errs)} usable estimate/actual pairs in the last {window} quarters "
            f"reported on or before {cutoff} (minimum {MIN_SURPRISES}) — {len(rows)} row(s) "
            f"fell in the window but {len(rows) - len(errs)} carry estimatedEPS 0 and hold no "
            f"measurable surprise. No bias record to measure",
            "STRUCTURAL", "consensus", code="consensus.surprise_record_thin")

    # v64 / P8.18: THIS READ `min(ticks)` OVER EVERY INDIVIDUAL PRINTED STRING IN THE
    # WINDOW, so the COARSEST single print set the floor for all eight quarters — and one
    # stripped trailing zero is the coarsest print there is. On the shipped WSO cache the
    # 2026-06-30 row prints reportedEPS "4" for a value its own row arithmetic pins at 4.00
    # (4.38 + -0.38), and that one character took decimals from 2 to 0: the resolution went
    # +/-0.1520% -> +/-15.1979%, the measured bias -5.2806% went from ASSERTABLE to
    # unassertable, and WSO's year-1 anchor from x0.9472 to x1.0000 — a 5.3% move in the
    # anchor of one of the ten names SKILL.md:598 names for 197c, decided by a JSON encoder.
    #
    # TWO SEPARATE QUESTIONS WERE COLLAPSED INTO ONE `min`, and both halves are restored:
    #   1. What does the vendor quote each FIELD to? (_field_tick, per field.)
    #   2. Which field's tick binds the SURPRISE? The coarser of the two, because a
    #      difference of rounded numbers carries the rounding of the coarser term. That is
    #      what the `min` was for and it is kept — but it now ranges over two per-field
    #      window estimates, not over sixteen individual strings.
    #
    # MERGE NOTE (the two legs of pass 5 both fixed this and disagreed on question 1).
    # One leg took the FINEST print of the field: a print is a lower bound on precision and
    # never an upper one, so max is the only defensible reduction and a formatting artefact
    # cannot reach it. The other leg took the MODE, with the counter-example that max is
    # min's mistake in the other direction — this very window carries one estimatedEPS
    # printed "2.1895", and a field-max would assert a $0.0001 tick on a name the vendor
    # prints to the cent fifteen times in sixteen, which is asserting BELOW the resolution.
    # Both counter-examples are real and both legs shipped a test. The mode answers both:
    # it is what the vendor prints FOR THE NAME (SKILL.md:618, V4), a single stripped zero
    # cannot drag it down and a single fine print cannot drag it up. Ties break to the
    # COARSER print, which is the conservative side of a floor. Question 2's cross-field
    # `min` is kept on top of it, so a field the vendor genuinely quotes coarsely still
    # binds the difference. Both legs' test blocks pass against this and are both kept.
    #
    # On WSO that is min(mode est dp 2, mode act dp 2) = 2. It is measured on the rows the
    # bias is actually measured on (`measured`), not on `rows`, for the same reason P5.6
    # moved the MIN_SURPRISES floor there.
    est_dp = [_printed_decimals(r["estimatedEPS"]) for r in measured]
    act_dp = [_printed_decimals(r["reportedEPS"]) for r in measured]
    if not est_dp or not act_dp:
        # `min(ticks) if ticks else 2` stood here and SUBSTITUTED a two-decimal tick when it
        # had measured nothing — a silent default on the quantity that decides whether the
        # bias is asserted at all. It raises now.
        raise SourcingRaise(
            f"the {window}-quarter window reported on or before {cutoff} yields no printed "
            f"estimatedEPS/reportedEPS pair to read the vendor's decimal granularity from, so "
            f"the bias has no resolution floor and must not be asserted against one. Supply "
            f"the printed values, not parsed floats stripped of their formatting",
            "STRUCTURAL", "consensus", code="consensus.resolution_unmeasurable")

    def _field_tick(dps):
        """The decimal granularity the vendor prints for ONE field over the window: the
        MODE, ties to the coarser print. See the merge note above for why neither the
        coarsest (min, the defect) nor the finest (max) print is the answer."""
        counts = {d: dps.count(d) for d in set(dps)}
        top = max(counts.values())
        return min(d for d, c in counts.items() if c == top)

    decimals = min(_field_tick(est_dp), _field_tick(act_dp))
    tick = 10 ** (-decimals)
    scale = mean(abs(_f(r["estimatedEPS"])) for r in rows if _f(r["estimatedEPS"]))
    resolution = (tick / 2) / scale if scale else float("inf")

    m, sd = mean(errs), (pstdev(errs) if len(errs) > 1 else 0.0)
    zero_share = sum(1 for e in errs if e == 0) / len(errs)
    return dict(bias=m, dispersion=sd, n=len(errs), window=window, as_of=str(cutoff),
                rows_in_window=len(rows),
                resolution=resolution, decimals=decimals, zero_share=zero_share,
                assertable=abs(m) > resolution,
                note=("bias exceeds the vendor's rounding resolution"
                      if abs(m) > resolution else
                      f"measured bias {m:+.2%} is INSIDE the rounding resolution "
                      f"+/-{resolution:.2%} — NOT asserted; anchor takes no bias correction"))


# ------------------------------------------------------- the refresh scheduler

def refresh_plan(universe, report_dates, budget=25, calendar_calls=1):
    """Which names actually need a call today, and what that costs.

    THE RATE LIMIT IS A BACKFILL PROBLEM, NOT A STEADY-STATE ONE, and this function is
    the proof. Alpha Vantage's free tier is 25 requests/day; 197c needs two endpoints per
    name, so a naive fetch-per-run caps the universe at 12 names/day. But the surprise
    record is APPEND-ONLY -- it changes exactly four times a year per name, immediately
    after that name reports -- and forward estimates drift slowly enough that the 7/30/
    60/90-day revision fields say whether a refresh is even warranted. So the cache
    refreshes on REPORT EVENTS.

    One bulk EARNINGS_CALENDAR call per day supplies every name's next report date for
    the whole market, which is what makes event-driven refresh possible at all.

    Steady state, 250 names:  250 x 4 reports/yr / 365 = ~2.7 names/day
                              x 2 endpoints             = ~5.5 calls/day
                              + 1 bulk calendar call    = ~6.5 of 25.  Comfortable.
    Backfill, 250 names:      500 calls = 20 days at 25/day, or one afternoon on a paid
                              key. It is a scheduling problem and it happens once.
    """
    # `report_dates.get(sym)` STOOD HERE — an implicit None default on the quantity that
    # DECIDES STALENESS (v66 / P9.35) — and needs_refresh mapped that None to (False, "no
    # newer report known"), so a symbol the bulk EARNINGS_CALENDAR call simply did not return
    # was classified CURRENT and never refreshed again. Measured: refresh_plan over
    # [WSO, ROL, TYPO] where the calendar returned only ROL put WSO in `current`. The
    # unknown names are named and refused together, because one plan built on a name whose
    # staleness nobody knows is not a plan; the fix is a calendar call that covers the
    # universe, not a default.
    unknown = [s for s in universe if report_dates.get(s) is None]
    if unknown:
        raise SourcingRaise(
            f"{len(unknown)} symbol(s) in the universe carry no last-report date "
            f"({unknown[:8]}): the bulk EARNINGS_CALENDAR call did not return them, or "
            f"returned them empty. Staleness is decided by the report date and nothing else, "
            f"so these cannot be scheduled — they used to be classified CURRENT and never "
            f"refreshed. Supply their dates, or drop them from the universe explicitly",
            "STRUCTURAL", "consensus", code="consensus.report_date_unknown")
    # v78 / P11.130: the guard above tested PRESENCE only, so a calendar row printing "N/A",
    # "" or an impossible month reached needs_refresh and died there inside fromisoformat
    # with an uncoded ValueError — on the FIRST such symbol, which also meant the plan never
    # said how many of the universe were affected. Unreadable dates are named together here
    # for the same reason the unknown ones are: one plan built on a name whose staleness
    # nobody can read is not a plan.
    unreadable = [(s, report_dates[s]) for s in universe
                  if _date_or_none(report_dates[s]) is None]
    if unreadable:
        raise SourcingRaise(
            f"{len(unreadable)} symbol(s) carry a last-report date that does not read as a "
            f"date ({unreadable[:8]}): staleness is decided by the report date and nothing "
            f"else, so these cannot be scheduled. An uncoded ValueError used to come out of "
            f"the first one. Supply ISO dates, or drop them from the universe explicitly",
            "STRUCTURAL", "consensus", code="consensus.report_date_unreadable")
    due, current = [], []
    for sym in universe:
        stale, why = needs_refresh(sym, report_dates[sym])
        (due if stale else current).append((sym, why))
    capacity = max(0, budget - calendar_calls) // 2
    return dict(due=[s for s, _ in due], current=[s for s, _ in current],
                reasons=dict(due + current),
                calls_needed=len(due) * 2 + calendar_calls,
                capacity_names=capacity,
                within_budget=len(due) <= capacity,
                deferred=[s for s, _ in due[capacity:]])


# ------------------------------------------------------------ vendor adapter

def from_alpha_vantage(payload):
    """Normalize Alpha Vantage's EARNINGS_ESTIMATES shape.

    It returns ONE flat `estimates` array discriminated by a `horizon` string
    ("fiscal year" / "fiscal quarter") rather than separate arrays, and the FY row and
    its own four quarters sit side by side in the same list -- which is exactly why V1
    is possible and exactly why it is necessary.
    """
    q, a = [], []
    for r in payload.get("estimates", []):
        row = {"horizon": r.get("date"),
               "epsEstimateAverage": _f(r.get("eps_estimate_average")),
               "analysts": _f(r.get("eps_estimate_analyst_count")),
               "avg_30d_ago": _f(r.get("eps_estimate_average_30_days_ago")),
               "rev_up_30d": _f(r.get("eps_estimate_revision_up_trailing_30_days")),
               "rev_down_30d": _f(r.get("eps_estimate_revision_down_trailing_30_days"))}
        (a if "year" in str(r.get("horizon", "")).lower() else q).append(row)
    return {"quarterlyEstimates": q, "annualEstimates": a}


def fiscal_year_anchor(payload, fy_end, cross_check=True):
    """The 197c anchor for a named fiscal year: sum that FY's four quarterly estimates,
    cross-check against the vendor's own annual row for the same year.

    V1 FAILED OPEN HERE, IN THE PATH year1_anchor ACTUALLY USES (v66 / P9.26). `cross =
    next((...), None)` followed by `gap = None if cross is None or not total else ...` meant
    an annual row that was ABSENT, or present and printed "None" (the Alpha Vantage idiom
    this suite certifies as skipped-not-failed elsewhere), produced gap=None — and _v1()
    guards on `gap is not None`, so V1 SILENTLY DID NOT RUN and nothing in the returned
    record said so, while V7 two functions up stamps "not run" when it skips. The sibling
    anchor_from_quarters() has RAISED consensus.annual_row_missing on the identical input
    since P5.2; that fix was applied to the sibling and never carried here, and this is the
    function year1_anchor() calls. Measured on the real WSO payload: shipped, V1 runs and
    gap=0.0036; with the FY2026 annual value set to "None" the anchor still published
    12.1431 with V1 never run, while the same row carrying 20.00 — 64% wrong — raised. The
    check bound on a wrong number and not on an absent one. It is REFUSED now, on both.

    `cross_check=False` still defers the COMPARISON to _v1() (V7's diagnosis is the more
    informative one and runs first). It does not, and never should have, waive SOURCING the
    row the comparison is made against.
    """
    norm = _normalized_estimates(payload, "consensus.fiscal_year_anchor")
    q = {str(r["horizon"])[:10]: r["epsEstimateAverage"] for r in norm["quarterlyEstimates"]
         if r["epsEstimateAverage"] is not None}
    fy_end = str(fy_end)[:10]
    yr = fy_end[:4]
    keys = quarters_of_fy(q, fy_end)
    if len(keys) != 4:
        raise SourcingRaise(
            f"FY ending {fy_end} has {len(keys)} quarterly consensus points, not 4 "
            f"({keys}) — cannot sum the year",
            "STRUCTURAL", "consensus", code="consensus.quarters_insufficient")
    span = (_d(fy_end) - _d(keys[0])).days
    if not 240 <= span <= 300:
        raise SourcingRaise(
            f"FY ending {fy_end}: its four quarters span {span}d ({keys[0]}..{fy_end}), "
            f"outside 240-300d — the set is not one fiscal year",
            "STRUCTURAL", "consensus", code="consensus.quarters_not_contiguous")
    total = sum(q[k] for k in keys)
    rows = [r for r in norm["annualEstimates"] if str(r.get("horizon"))[:10] == fy_end]
    cross = next((r["epsEstimateAverage"] for r in rows
                  if r.get("epsEstimateAverage") is not None), None)
    if cross is None:
        raise SourcingRaise(
            f"the payload carries annual consensus rows for "
            f"{sorted({str(r.get('horizon'))[:10] for r in norm['annualEstimates']})} but no "
            f"READABLE value for {fy_end}, the fiscal year end these four quarters {keys} "
            f"run to ({len(rows)} row(s) match that horizon; the vendor prints an absent "
            f"estimate as the string 'None'). V1's cross-check cannot be run against it and "
            f"a cross-check that cannot run is not a cross-check that passed — the anchor "
            f"{total:.4f} used to be published with V1 silently skipped. Supply the annual "
            f"row for {fy_end}",
            "STRUCTURAL", "consensus", code="consensus.annual_row_missing")
    # `not total` STOOD WHERE `total is None` BELONGS — the falsy-zero pattern P5.2's own
    # comment condemns, still live here (P9.26). A year-1 quarterly sum of exactly 0.0 made
    # `gap` None and skipped V1 against an annual field of 5.00, which is the largest
    # disagreement the two numbers can have. A zero sum is a real quantity: it agrees with a
    # zero annual field and disagrees with every other one, and it is reported that way
    # rather than dividing by it.
    gap = _relative_gap(cross, total)
    if cross_check and gap > ANNUAL_TOL:
        raise SourcingRaise(
            f"FY{yr}: consensus annual field {cross:.4f} disagrees with the sum of its own "
            f"four quarters {total:.4f} by {gap:.1%} — the annual figure is not "
            f"reconcilable and must not anchor",
            "STRUCTURAL", "consensus", code="consensus.annual_vs_quarters")
    return dict(anchor=total, fy=yr, fy_end=fy_end, quarters=keys,
                per_quarter=[q[k] for k in keys], annual_cross=cross, gap=gap)
