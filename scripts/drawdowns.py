"""
stock-analysis v16 — drawdown-episode engine (research.md "Drawdown-episode machinery"), certified on the RKT run.

Reads FactSet Price History exports (the 'Price History' sheet: header row contains 'Date' and 'Price') for
the stock and its matched benchmark (SPY or QQQ), both exported from the workstation. No API connector.

    from drawdowns import *
    d, p = load_factset_px('rkt_px.xlsx'); bd, bp = load_factset_px('spy_px.xlsx')
    eps = episodes(d, p, bd, bp, bench_bar=0.05, segment_share_at=seg)   # trailing-2-yr-high episodes
    #   `seg(date) -> the current dominant segment's revenue share at that date, or None if not known`
    print(episode_table(eps))
    print(return_windows(d, p, bd, bp))    # 1m/3m/6m/1y/2y/3y stock vs benchmark
    print(reaction_cycles(d, p, ['2026-08-07', ...]))   # pre-5 / day / post-5 around prints

research.md:17 admits an episode on THREE limbs, not two: two alternative TRIGGERS and, over both of them,
a GATE that every surviving episode must also clear.
Qualification (company leg): depth >= max(20%, 0.75 x trailing-3-yr annualized sigma at the peak), compared
at a band tolerance (v64 / P8.76), and None where that sigma is unmeasurable (v64 / P8.73) — an unmeasured
sigma is not a low one, and a load that does not REACH three years before the peak measures no 3-yr sigma
either (v69 / P11.51).
Market leg: benchmark drawdown inside the window >= 5% (SPY) or 8% (QQQ, where the issuer is IN that index) —
STATED by the caller as bench_bar, never defaulted (v66 / P9.18), None where the benchmark cannot measure the
window (v66 / P9.10, P9.11), and an episode dropped on an unmeasured market leg is receipted, never deleted in
silence.
Segment gate (research.md:17(c), SKILL.md:932): the company's current dominant segment was >= 50% of revenue
at the episode date, measured on the LATEST REPORTED QUARTER as of that date (SKILL.md:472). It is an INPUT —
STATED by the caller as `segment_share_at` or `segment_dates`, never derived from a price series and never
assumed (v69 / P11.50) — and the share it was decided on is recorded on every returned row. Recovery = days
from trough to the
first close at or above THE EPISODE'S OWN PEAK (i.e. the episode's end), None if not yet recovered.
v64 / P8.11: this line said "at or above the rolling trailing-2-year high", and the code did that — a
drawdown that merely stopped falling for two years reached the DECAYED rolling high without regaining
anything and was stamped COMPLETED. The docstring and SKILL.md:1062 disagreed and the RULE GOVERNS, so both
the sentence and the comparison now name the episode's own peak.
Depth never feeds a score — the table is recovery evidence and stress context.
"""
import bisect, math, statistics, datetime as dt
from openpyxl import load_workbook


class DrawdownRaise(RuntimeError):
    """A RuntimeError that interventions.Handler can ROUTE: it carries a stable .code and .klass.

    v66 / P9.10. Every raise in this module was a bare RuntimeError, which the handler reads as
    code='unclassified' and cannot route to a promoted rule or count across names — the P7.6
    class. The conditions raised below (a benchmark that cannot measure the market leg, a bar
    that was never stated) are structural, machine-identifiable and recurring, so they are
    classified AT the raise site. Same shape as macro.MacroRaise, and it subclasses RuntimeError
    so every existing `except RuntimeError` and every existing test still catches it.
    """
    def __init__(self, msg, code, klass="STRUCTURAL"):
        super().__init__(msg)
        self.code = code
        self.klass = klass


# The density receipt's band is DECLARED IN constants.py and imported by both loaders (v66 /
# P9.13): restating 251 / 0.90 / 1.06 here is the drift that put the two receipts out of step in
# the first place. Imported lazily inside the loader so `import drawdowns` keeps working where
# constants.py is not on the path — this module is used standalone from the CLI.


def load_factset_px(path):
    wb = load_workbook(path, read_only=True, data_only=True); ws = wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    hdr = next(i for i, r in enumerate(rows[:30]) if r and any(isinstance(x, str) and x.strip().lower() == 'date' for x in r))
    cols = [str(c).strip() if c is not None else '' for c in rows[hdr]]
    di, pi = cols.index('Date'), cols.index('Price')
    data = [(r[di].date() if hasattr(r[di], 'date') else r[di], float(r[pi])) for r in rows[hdr + 1:] if r and r[di] is not None and r[pi] is not None]
    data.sort()
    # v61 / P4.25. This receipt was an `assert`, which -O STRIPS: under `python -O` a
    # 12-row export loaded clean and every episode, sigma and analogue downstream was built
    # on it. public_px.py:47 raises RuntimeError for the identical check on the identical
    # object; the two must not disagree about whether a short export is fatal.
    if len(data) < 2:
        raise RuntimeError(f"{path}: {len(data)} usable row(s) — a series needs at least two dated "
                           f"closes before a density receipt can be computed at all (row-count receipt "
                           f"check). Re-export the full Price History sheet; do NOT build episodes on this.")
    # v66 / P9.13. The receipt here was `if len(data) <= 200: raise` — a ROW-COUNT FLOOR, not a
    # completeness test — while the sibling loader on the identical (dates, px) contract had been
    # rebuilt by P8.13 into a DENSITY receipt, and the comment three lines up says the two must not
    # disagree about whether a short export is fatal. They disagreed in both directions: 522 rows
    # spanning 9.98 years (density 0.21) loaded CLEAN here where public_px raises, and a complete
    # 6-month export raised here where public_px passes it. The gappy case is the one that silently
    # rescales everything downstream: _sigma3 annualises by sqrt(252) whatever the sampling
    # interval, so a weekly-sampled 30%-sigma process reads sigma3 0.667 and a qualification bar of
    # 50.0%, and every drawdown between 22% and 50% stops qualifying — episodes() returns [] as
    # though the stock had never fallen. The receipt is now public_px's, arithmetic for arithmetic.
    from constants import TRADING_DAYS_PER_YEAR, DENSITY_LO, DENSITY_HI
    span_years = (data[-1][0] - data[0][0]).days / 365.25
    exp = span_years * TRADING_DAYS_PER_YEAR
    if not (DENSITY_LO * exp <= len(data) <= DENSITY_HI * exp):
        raise RuntimeError(f"{path}: {len(data)} rows across {span_years:.2f}y ({data[0][0]}..{data[-1][0]}), "
                           f"~{exp:.0f} expected at {TRADING_DAYS_PER_YEAR} trading days/yr — DENSITY receipt "
                           f"check FAILED, the same standard public_px.load_public_px applies to the same "
                           f"(dates, px) contract. The export is gappy, weekly-sampled or double-counted, "
                           f"not merely short; re-export the full daily Price History sheet. _sigma3 "
                           f"annualises by sqrt(252) regardless of the sampling interval, so a sparse "
                           f"export silently rescales every qualification bar. A short-but-dense export "
                           f"does NOT land here.")
    return [d for d, _ in data], [p for _, p in data]

def _sigma3(dates, px, at):
    """research.md:17(a)'s trailing 3-yr annualized sigma as of `at`, or nan where it cannot be measured.

    v69 / P11.51. `lo` was handed straight to `bisect`, which CLAMPS to the start of the loaded
    series, and any window carrying more than 60 returns came back as a number — so a sigma
    measured over a few months was published under episode_table's own column heading
    "sigma3y@peak / bar", and it set the qualification bar. Measured on identical prices over the
    overlap with only the amount of PRIOR history differing, both loads passing the P9.13 density
    receipt: at the peak 2019-11-14 a 5.2-year load gave sigma 28.7% and a bar of 21.5%, so a
    -25.00% episode QUALIFIED, while a 1.6-year load gave sigma 47.8% and a bar of 35.8% and the
    same episode was ABSENT from the pool — the pool turning on how much history was loaded rather
    than on the prices. A second construction moved the bar 20.0% -> 33.1%, flipping every episode
    with depth in that range. On the mandated ten-year load that is every episode peaking in the
    first three years — 30% of the window, and 100% of it for any issuer listed under 13 years.
    This file already said what to do, twice: "A window that does not fit is not a short window; it
    is an unmeasured one" (P4.21) and "an unmeasured market move is n/m, never a small one" (P9.11).
    A window that does not FIT is nan now, and P8.73's `bar is None` / "n/a (sigma unmeasurable)"
    path carries it exactly as it already carried a window with too few returns.
    """
    lo = at - dt.timedelta(days=1095)
    if not dates or dates[0] > lo:
        return float('nan')                # the load begins INSIDE the 3-yr window: unmeasured, not short
    j = bisect.bisect_left(dates, lo); k = bisect.bisect_right(dates, at)
    rets = [math.log(px[m] / px[m - 1]) for m in range(max(j + 1, 1), k)]
    return statistics.pstdev(rets) * math.sqrt(252) if len(rets) > 60 else float('nan')

def _bench_move(bd, bp, a, b):
    """(move, max drawdown) of the benchmark ACROSS [a, b], or (nan, nan) where it cannot be measured.

    v66 / P9.11. This took whatever benchmark bars happened to fall inside the window and measured
    from w[0], so a benchmark export that STARTS INSIDE the episode returned a move over the days
    it happened to carry, wearing the label of the whole window. Only the EMPTY case returned NaN,
    so P4.17's honest 'n/a (no benchmark)' path was unreachable for a PARTIAL one. Measured on a
    benchmark starting inside a 14-month episode: bench_move -0.02, bmdd -0.02, market_leg False,
    rel_depth -0.2245 computed on THREE days of benchmark, where the full benchmark on the same
    episode gives bmdd -0.12, market_leg True and rel_depth -0.1245 — 10pp into the relative-depth
    column that feeds the bear-value drawdown analogue. A benchmark that does not span the episode
    measures nothing about it, and an unmeasured market move is n/m, never a small one.
    """
    if not bd or not bp:
        return float('nan'), float('nan')
    if bd[0] > a or bd[-1] < b:
        return float('nan'), float('nan')      # the export does not SPAN the episode: n/m, not flat
    S = dict(zip(bd, bp)); w = [(d, S[d]) for d in bd if a <= d <= b]
    if not w: return float('nan'), float('nan')
    hi = w[0][1]; mdd = 0.0
    for d, p in w:
        hi = max(hi, p); mdd = min(mdd, p / hi - 1)
    return w[-1][1] / w[0][1] - 1, mdd

# v64 / P8.76. The band comparisons below were bare float `>` / `<=`, so a drawdown of exactly
# 20.00% was dropped from the pool: 80.0/100.0-1 is -0.19999999999999996, `depth > -min_depth`
# was True, and the episode the rule ADMITS at the boundary came back as []. One cent deeper it
# existed and qualified. research.md:17's company leg fires AT max(20%, 0.75 sigma) and
# scoring.md:296 states the convention explicitly — a band boundary is decided by the rule, not
# by the binary representation of a decimal — so every band test here now carries this tolerance.
_BAND_TOL = 1e-9

# v67 / P10.18. This was `LAST_EXCLUSIONS = None`, a BARE MODULE GLOBAL overwritten by every
# episodes() call, in a receipt whose own docstring cites public_px.px_receipt's standard — and
# px_receipt is KEYED (symbol, years, field). SKILL.md's description explicitly covers "any request
# ranking two or more stocks", so two subjects in one process is a designed-for case, and the second
# call silently replaced the first's P9.10 blind-exclusion receipt. Measured: subject A recorded 18
# blind exclusions with a deepest of -0.1284 and subject B recorded 30, after which re-reading A's
# receipt as a caller writing A's memo would returned 30. The dangerous direction is worse — where B
# is analysed WITH a benchmark it has nothing blind, so A's memo then read drawdowns.exclusions() ->
# [] and asserted "no episode was undecided" for a run that had 18. A clean receipt for an unclean
# run is exactly what P9.10's third limb was built to make impossible. The receipts are KEYED by the
# series they were computed on now, and an ABSENT one is a coded raise, never an empty list.
RECEIPTS = {}                # series key -> the blind-exclusion receipt of that episodes() call

# research.md:17(c) / SKILL.md:932's own number. It is the RULE's threshold, not a tunable: 218z
# does not offer a second one, so it is not a parameter of this function (v69 / P11.50).
_SEGMENT_BAR = 0.50
SEGMENT_RECEIPTS = {}        # series key -> the episodes research.md:17(c) EXCLUDED on that call

# v78 / P11.124. research.md:17's rolling high is a TRAILING TWO-YEAR high, and `bisect` clamps to
# the start of the loaded series, so for every day in the first 730 of a load the "two-year high"
# was the high of however much history happened to be there. Since P8.10 the episode's depth is
# measured against that peak, so both published numbers came off a window the series does not span.
# Reproduced with identical prices over the overlap and only the amount of prior history differing,
# both loads passing the P9.13 density receipt: the short load gives a peak of 200.00 and a depth of
# -50.00% with the company leg True, the ten-year load gives 160.00 and -37.50% with the company leg
# unmeasured — and rule 210's analogue is the worst completed episode's depth, so that is a bear
# reference of 50.00 against 62.50 on a hundred-dollar two-year high, 25% apart, inside the
# 60%-weight hold leg. The mandated load is at least ten years, so this is the first 20% of every
# mandated window. It is the identical clamp P11.51 found in the sigma helper two lines below the
# detection line, at a different site and on different published numbers.
_TRAILING_HIGH_DAYS = 730
UNSPANNED_RECEIPTS = {}      # series key -> apparent episodes whose trailing high was UNMEASURED


def _segment_gate(segment_share_at, segment_dates, when, required):
    """(share, verdict) for research.md:17(c) at `when`. verdict None = the share is NOT KNOWN there.

    `when` is the episode's PEAK date. research.md:17(c) asks whether the current dominant segment
    "was ALREADY >=50% of revenue at the episode date", and the earliest date of the episode is the
    one that word dates; it is also the date this module already anchors sigma to ("sigma as of the
    episode's peak"). SKILL.md:472 records that the two WDC legs read this basis two ways, so the
    date the gate was decided on is RECORDED on the row rather than left to be re-derived, and a
    caller who dates the episode differently states the admissible dates directly via
    `segment_dates` instead of supplying a callable.
    """
    if segment_dates is not None:
        return None, when in segment_dates
    share = segment_share_at(when)
    if share is None:
        if not required:
            return None, None
        raise DrawdownRaise(
            f"episodes(): research.md:17(c)'s segment gate cannot be decided for the episode "
            f"peaking {when} — `segment_share_at({when})` returned None, i.e. the current dominant "
            f"segment's revenue share at that date is not known. This episode would otherwise be "
            f"PUBLISHED into the pool rule 210's analogue and rule 40c's trough read, so the gate "
            f"is not skippable here: supply the share (SKILL.md:472 — the LATEST REPORTED QUARTER "
            f"as of that date, never the fiscal year), or state the admissible episode dates "
            f"explicitly with segment_dates=. Where the segment history does not reach that far "
            f"back, say so in the memo and pass the dates it does reach.",
            code="drawdowns.segment_share_unknown")
    if isinstance(share, bool) or not isinstance(share, (int, float)) or share != share \
            or not (0.0 <= share <= 1.0):
        raise DrawdownRaise(
            f"episodes(): `segment_share_at({when})` returned {share!r}, which is not a revenue "
            f"share in [0, 1]. research.md:17(c) compares it against {_SEGMENT_BAR:.0%}; pass a "
            f"fraction (0.62), not a percentage (62), and None where the share is not known.",
            code="drawdowns.segment_share_unusable")
    return float(share), bool(share >= _SEGMENT_BAR - _BAND_TOL)


def _segment_dates_set(segment_dates):
    """The caller's explicit admissible episode dates, as a set of dt.date. Never guessed at."""
    out = set()
    for x in segment_dates:
        if isinstance(x, str):
            out.add(dt.date.fromisoformat(x))
        elif isinstance(x, dt.datetime):
            out.add(x.date())
        elif isinstance(x, dt.date):
            out.add(x)
        else:
            raise DrawdownRaise(
                f"episodes(): segment_dates carries {x!r}, which is not a date — pass "
                f"'YYYY-MM-DD' strings or datetime.date objects.",
                code="drawdowns.segment_dates_unusable")
    if not out:
        raise DrawdownRaise(
            "episodes(): segment_dates is EMPTY. An empty admissible-date set silently empties "
            "the episode pool, and a pool emptied by a lookup that returned nothing is "
            "indistinguishable from a company whose dominant segment never cleared 50%. State at "
            "least one admissible date, or say in the memo that research.md:17(c) admits no "
            "episode for this issuer and stop.",
            code="drawdowns.segment_dates_empty")
    return out


def segment_exclusions(dates, px):
    """Episodes research.md:17(c) excluded on the run over THIS (dates, px). Never an empty guess.

    v69 / P11.50. The segment gate was not applied at all and nothing recorded its verdict, so a
    leg applying (c) by hand and a leg using this engine built different pools from identical
    prices. An episode the gate removes is removed from rule 210's analogue with it — on the
    measured reproduction that moved the analogue from -48.45% to -25.00%, i.e. a bear reference of
    $51.55 against $75.00 on the same two-year high — so what it removed is a receipt, keyed by the
    series exactly as P10.18 keyed the blind-exclusion receipt, and an ABSENT receipt raises.
    """
    k = _series_key(dates, px)
    if k not in SEGMENT_RECEIPTS:
        raise DrawdownRaise(
            f"drawdowns.segment_exclusions(): episodes() has not run on that series in this "
            f"process (key {k}); the runs on record are {sorted(SEGMENT_RECEIPTS)}. An absent "
            f"receipt is not an empty one (public_px.px_receipt's standard) — run episodes() on "
            f"this series, or read the receipt of the run you actually published.",
            code="drawdowns.no_segment_receipt")
    return SEGMENT_RECEIPTS[k]


def _series_key(dates, px):
    """The identity of a price series, for the exclusion receipt. Two calls on the same subject
    overwrite each other — that is one run being re-run; two SUBJECTS never can."""
    if not dates or not px or len(dates) != len(px):
        raise DrawdownRaise(
            f"drawdowns: an exclusion receipt needs an aligned non-empty (dates, px), got "
            f"{len(dates or [])}/{len(px or [])}. Load the series before keying its receipt.",
            code="drawdowns.receipt_key_unusable")
    return (dates[0].isoformat(), dates[-1].isoformat(), len(dates), round(px[0], 6), round(px[-1], 6))


def exclusions(dates=None, px=None):
    """Episodes an episodes() call could not decide, because the market leg was UNMEASURABLE.

    Pass THE SAME (dates, px) episodes() was called on — that is the key the receipt is filed
    under. `exclusions()` with no series is answerable only while exactly one run is on record; with
    two or more it refuses rather than hand one run's memo another run's receipt (v67 / P10.18).

    v66 / P9.10. episodes() used to delete such an episode with nothing in the return saying an
    episode had been excluded on an unmeasured limb. RAISES when episodes() has not run in this
    process — an absent receipt is not an empty one, which is public_px.px_receipt's standard.
    """
    if not RECEIPTS:
        raise DrawdownRaise(
            "drawdowns.exclusions(): episodes() has not run in this process, so there is no "
            "blind-exclusion receipt to read. Call episodes() first; an absent receipt is not an "
            "empty one (public_px.px_receipt's standard).",
            code="drawdowns.no_exclusion_receipt")
    if dates is None or px is None:
        # v67 / P10.18: with one run on record the receipt is not ambiguous and this is the P9.10
        # single-subject call, unchanged. With two, the bare read is the defect itself — subject B's
        # empty receipt answering for subject A's 18 undecided episodes — so it is REFUSED and the
        # runs on record are named, rather than guessed at.
        if len(RECEIPTS) > 1:
            raise DrawdownRaise(
                f"drawdowns.exclusions(): {len(RECEIPTS)} episodes() runs are on record in this "
                f"process and no series was named, so there is no way to tell whose receipt this "
                f"would be. The runs are {sorted(RECEIPTS)}. Pass the SAME (dates, px) you passed "
                f"episodes() — a receipt read off the wrong run reports 'no episode was undecided' "
                f"for a run that had some, which is precisely the clean-receipt-for-an-unclean-run "
                f"P9.10's third limb exists to prevent.",
                code="drawdowns.exclusion_receipt_ambiguous")
        return next(iter(RECEIPTS.values()))
    k = _series_key(dates, px)
    if k not in RECEIPTS:
        raise DrawdownRaise(
            f"drawdowns.exclusions(): episodes() has not run on that series in this process "
            f"(key {k}); the runs on record are {sorted(RECEIPTS)}. An absent receipt is not an "
            f"empty one (public_px.px_receipt's standard) — run episodes() on this series, or read "
            f"the receipt of the run you actually published.",
            code="drawdowns.no_exclusion_receipt")
    return RECEIPTS[k]


def episodes(dates, px, bd=None, bp=None, min_depth=0.20, bench_bar=None, company_leg_only=False,
             segment_share_at=None, segment_dates=None):
    """research.md:17's episode pool, all THREE of its limbs: the company trigger OR the market
    trigger, both MEASURED, and then (c)'s segment gate, which every surviving episode must clear.

    `bench_bar` is REQUIRED whenever a benchmark series is passed (v66 / P9.18) and is recorded on
    every returned row. `company_leg_only=True` is the caller STATING that no benchmark is being
    tested, which is the only way the market limb may go unmeasured without a raise.

    The segment gate is REQUIRED, on the same footing (v69 / P11.50). State exactly one of:
      * `segment_share_at(date) -> float in [0, 1]`, the current dominant segment's share of
        revenue on the LATEST REPORTED QUARTER as of that date (SKILL.md:472), or None where the
        share is not known there; or
      * `segment_dates`, the explicit dates at which research.md:17(c) is satisfied — an episode
        is admissible when its PEAK date is one of them.
    Every returned row carries `segment_share`, `segment_leg`, `segment_date` and `segment_basis`;
    what the gate removed is in `segment_exclusions(dates, px)`.
    """
    # v66 / P9.18. bench_bar defaulted to 0.05 with no knowledge of WHICH benchmark was passed.
    # research.md:17 makes the market bar a function of index membership — QQQ >= 8% only where
    # the issuer is IN that index, 5% against SPY otherwise — and this function takes the
    # benchmark SERIES, never its identity, so it cannot derive the bar and must not guess it:
    # the CLI below passed a QQQ file at the 5% default while public_px.py:11 documents 0.08, two
    # callers in the corpus at two different bars. Measured with a benchmark max drawdown of -6.5%
    # against a -12.4% stock: at 0.05 the episode is returned with market_leg=True, at 0.08 the
    # pool is empty — the episode exists or does not exist on a defaulted threshold that rule 210's
    # analogue and rule 40c's worst episode then read. It is now stated by the caller or refused.
    if bd and bench_bar is None:
        raise DrawdownRaise(
            "episodes(): a benchmark series was passed with no `bench_bar`. research.md:17 sets the "
            "market leg at a benchmark drawdown of >= 8% for QQQ WHERE THE ISSUER IS IN THAT INDEX "
            "and >= 5% for SPY otherwise, and index membership is not derivable from a price series "
            "— this function will not guess it. Pass bench_bar=0.08 or bench_bar=0.05 explicitly and "
            "state which benchmark and why in the memo; the bar applied is recorded on every row.",
            code="drawdowns.bench_bar_unstated")
    # v69 / P11.50. research.md:17 is a THREE-limb rule — "(a) company leg ... (b) market leg ...
    # (c) Segment gate: the company's current dominant segment was >=50% of revenue at the episode
    # date" — and SKILL.md:932 makes (c) necessary rather than alternative ("qualifies ONLY IF").
    # This function took no segment argument, applied no gate, and said three times that the pool
    # has two triggers. The gate was not merely unapplied but UNEXPRESSIBLE: nothing on a returned
    # row recorded the share, so a leg applying (c) by hand and a leg using this engine built
    # different pools from identical prices. Measured on a synthetic 5.2-year series whose pool is
    # three episodes: excluding the one segment-failing episode moved rule 210's analogue from
    # -48.45% to -25.00%, which on a trailing two-year high of $100 moves the bear reference from
    # $51.55 to $75.00 — 45.5% apart, inside the 60%-weight hold leg — and SKILL.md:472 records
    # that this exact gate has already been read two ways by the two WDC legs. A revenue split is
    # no more derivable from a price series than index membership is, so this is P9.18's refusal
    # applied to P9.18's own precedent: the caller STATES it or the pool is not built.
    if (segment_share_at is None) == (segment_dates is None):
        _both = segment_share_at is not None
        _how = ("stated TWICE — segment_share_at and segment_dates were both passed, and they are "
                "two sources of truth for one gate (rule 220: one field, one provider)"
                if _both else
                "not stated — neither segment_share_at nor segment_dates was passed")
        raise DrawdownRaise(
            f"episodes(): research.md:17(c)'s segment gate was {_how}. "
            f"(c) admits a window only where the company's CURRENT dominant segment "
            f"was already >={_SEGMENT_BAR:.0%} of revenue at the episode date, measured on the "
            f"LATEST REPORTED QUARTER as of that date (SKILL.md:472, where the two WDC legs read "
            f"the basis two ways), and a revenue split is not derivable from a price series — this "
            f"function will not guess it, exactly as it will not guess bench_bar. Pass "
            f"segment_share_at=<callable date -> share in [0,1] or None>, OR segment_dates=<the "
            f"episode dates at which (c) is satisfied>, and say which in the memo; the share the "
            f"gate was decided on is recorded on every row.",
            code=("drawdowns.segment_input_ambiguous" if _both
                  else "drawdowns.segment_share_unstated"))
    if segment_dates is not None:
        segment_dates = _segment_dates_set(segment_dates)
    eps = []; cur = None; blind = []; segfail = []; unspanned = []; ucur = None
    for i, (d, p) in enumerate(zip(dates, px)):
        j = bisect.bisect_left(dates, d - dt.timedelta(days=_TRAILING_HIGH_DAYS))
        hi = max(px[j:i + 1]); dd = p / hi - 1          # the ROLLING high — episode DETECTION only
        # v78 / P11.124. `bisect` CLAMPS to the start of the loaded series, so on every day in the
        # first 730 of the load `hi` was the high of whatever history was there, published as a
        # trailing two-year high and — since P8.10 — used as the denominator of the depth. A window
        # that does not FIT is not a short window, it is an unmeasured one: this file says so at
        # return_windows (P4.21), at _bench_move (P9.11) and at _sigma3 (P11.51), and this was the
        # detection line those three sit around. Where the load does not span the window the high
        # is UNMEASURED, so no episode is OPENED on it and nothing is published from it. What the
        # prices do there is not deleted in silence either — it goes to a receipt, the standard
        # P9.10's third limb set for the other exclusion in this loop, and the refusal below fires
        # where an unmeasured episode could be the one rule 210's analogue reads.
        # `spanned` is monotone in `d` (the days that do not span the window are a PREFIX of the
        # load), so no real episode can be open while this branch runs.
        if dates[0] > d - dt.timedelta(days=_TRAILING_HIGH_DAYS):
            if ucur is None:
                if dd < 0:
                    ucur = dict(peak_date=dates[px.index(hi, j, i + 1)], peak=hi, trough_date=d,
                                trough=p, depth=dd, spanned=False,
                                why=(f"the trailing {_TRAILING_HIGH_DAYS}-day high at this peak is "
                                     f"UNMEASURED: the load begins {dates[0]}, inside the window "
                                     f"this episode's peak would have to be measured over. The "
                                     f"peak and depth shown are what the TRUNCATED window gives, "
                                     f"which understates the drawdown — a longer load can only "
                                     f"raise the high — so they are recorded here and NOT "
                                     f"published"))
            else:
                _dep = p / ucur['peak'] - 1
                if _dep < ucur['depth']:
                    ucur.update(trough_date=d, trough=p, depth=_dep)
                if p >= ucur['peak']:
                    unspanned.append(ucur); ucur = None
            continue
        if cur is None:
            if dd < 0:
                cur = dict(peak_date=dates[px.index(hi, j, i + 1)], peak=hi, trough_date=d, trough=p, depth=dd, end=None)
        else:
            # v64 / P8.10. depth was minimised against the ROLLING trailing-2-year `hi` while
            # `peak` stayed frozen at the high the episode opened on, so on any episode running
            # more than 730 days from peak to trough the row printed its two prices on one
            # denominator and its depth on another — and always LESS negative, because `hi` can
            # only FALL as the window rolls (a rise closed the episode). On the INTC-shaped
            # 3.3-year grind (68.47 2021-03-31 -> 18.99 2024-07-28) this read -61.02% where
            # trough/peak-1 is -72.27%, and the rule-210 analogue landed at 26.69 where 18.99
            # is correct (+40.5%). The second leg of the pass measured the same defect on a
            # 100.00 -> 40.00 decline over 784 days: depth -58.89% against trough/peak-1 of
            # -60.00%, 1.11pp apart, and it disagreed with itself in all three places depth is
            # used (company_leg, rel_depth, rule 210's analogue). Depth is now measured against
            # cur['peak'] — the price the row already prints — so the row is arithmetic on its
            # own two numbers, and the rolling high is kept for DETECTION only, one line above
            # (research.md:17 — one episode, one high).
            depth = p / cur['peak'] - 1
            if depth < cur['depth']: cur.update(trough_date=d, trough=p, depth=depth)
            # v64 / P8.11. the episode closed on the price regaining the ROLLING high, which
            # happens the moment the PEAK AGES OUT of the 730-day window rather than when the
            # price regains it: a stock still 26-51% below its peak was reported RECOVERED with
            # a recovery_days figure, and an OPEN episode entered the pool as COMPLETED. On a
            # flat-forever-after-the-crash control recovery_days was 730 exactly, always — the
            # window length, not a recovery. The second leg measured it on a -50% episode from a
            # 105.00 peak that ground back to 73.50: COMPLETED, recovery_days=683, at a price 37%
            # below its own peak, and rule 210's analogue took 36.75 where the only episode that
            # DID regain its peak gives 57.33 — 56% apart, applied as a cap on the bear horizon
            # price inside the 60%-weight hold leg. SKILL.md:1062: "the analogue = the worst
            # COMPLETED episode's depth ... Completed, because an open episode's trough is just a
            # recent low and using it is circular." It now closes only on p >= cur['peak'];
            # otherwise end stays None and recovery_days with it, which is what this module's
            # docstring promised, what rule 210 needs to mean COMPLETED, and what makes rule 40c's
            # "an OPEN episode QUALIFIES here" reachable at all.
            if p >= cur['peak']: cur['end'] = d; eps.append(cur); cur = None
    if cur: eps.append(cur)
    # v78 / P11.124: an apparent episode still open when the load's unspanned prefix ends is
    # recorded too — it never became a real episode, because the day it would have opened on had no
    # measurable trailing high, and an unrecorded one is a silent deletion.
    if ucur: unspanned.append(ucur)
    out = []
    for e in eps:
        # v64 / P8.73. `bar` was `max(0.20, 0.75 * s) if s == s else 0.20`, which scored an
        # UNMEASURABLE sigma as the floor — i.e. as the measured claim "sigma <= 26.7%". On one
        # seeded 63%-sigma name a -35.0% drawdown qualified for the company leg (sigma nan at that
        # peak, bar 20%) while a -32.7% drawdown on the same issuer did not (sigma 63%, bar 48%),
        # the ranking decided by whether sigma could be measured rather than by the drawdown. That
        # is the P4.17 class one line above the P4.17 fix: an unmeasured quantity became a measured
        # one. bar and company_leg are None when sigma is unmeasurable, and episode_table names it.
        s = _sigma3(dates, px, e['peak_date']); bar = max(min_depth, 0.75 * s) if s == s else None
        bm, bmdd = _bench_move(bd, bp, e['peak_date'], e['trough_date']) if bd else (float('nan'), float('nan'))
        company_leg = (e['depth'] <= -bar + _BAND_TOL) if bar is not None else None
        # v66 / P9.10. This read `... if bmdd == bmdd else False` — an UNMEASURABLE benchmark
        # scored as the measured claim "the market leg did not fire", one line below the P8.73 fix
        # that made exactly this correction for sigma and one line above the P4.17 fix that made it
        # for rel_depth. The gate below then DELETED the episode. Measured on one 45%-sigma stock
        # over the same dates: with a benchmark, 4 episodes, the last of them -30.18% and in the
        # pool on market_leg=True; with no benchmark, 3 — the -30.18% episode simply GONE, and
        # nothing in the return said an episode had been dropped on a limb nobody measured. Rule
        # 210's analogue is the worst COMPLETED episode's depth and rule 40c's trough reads the
        # same pool, so deleting the deepest episode jumps the analogue to a shallower one. It is
        # None now, the gate below decides only on MEASURED evidence, and the undecidable
        # exclusions are counted into a receipt instead of vanishing.
        market_leg = (bmdd <= -bench_bar + _BAND_TOL) if bmdd == bmdd else None
        # v64 / P8.12. the gate skipped an episode whose depth was shallower than the bare
        # min_depth unless the market leg fired, and so DROPPED THE SIGMA LIMB: `bar` was
        # computed above and used only to set a display flag. On a 53.6%-sigma synthetic the
        # single returned episode satisfied NEITHER research.md:17 trigger (-31.9% against
        # its own bar 40.2%), and on a 60%-sigma walk 5 of 8 returned episodes carried
        # company_leg=False and market_leg=False — one of which then became rule 210's "worst
        # episode". The gate is research.md:17's gate now: its two TRIGGERS themselves (and, since
        # v69 / P11.50, limb (c)'s segment gate over both of them — this sentence read "the two
        # triggers themselves" while the rule has three limbs), so
        # `min_depth` is not restated as a second, separate 0.20 — it IS the floor inside `bar`.
        # The one place it still stands alone is P8.73's unmeasurable-sigma branch, where the
        # company trigger max(min_depth, 0.75 sigma) has exactly one KNOWN limb; asserting the
        # other would be the measured claim P8.73 exists to refuse. Such an episode is admitted
        # on the floor it does clear and its leg column reads "n/a (sigma unmeasurable)" — never
        # "company", which is what a reader must not be told about a bar nobody measured.
        #
        # v66 / P9.10, second limb. The gate tested `not market_leg`, which is True for the
        # unmeasured leg as well as for the measured miss, so an episode could be dropped BECAUSE
        # of a quantity nobody had measured. It now fires only on measured evidence: an episode
        # enters the pool when a trigger is KNOWN to have fired (or, per P8.73, when the one known
        # limb of an unmeasurable company trigger is cleared), and an episode dropped while its
        # market leg was unmeasurable is recorded in `blind` rather than deleted in silence.
        fired = (company_leg is True) or (market_leg is True)
        drop = (not fired) and (e['depth'] > -min_depth + _BAND_TOL if company_leg is None else True)
        if drop:
            if market_leg is None:
                # v69 / P11.50: a blind row carries the segment verdict WHERE THE CALLER ALREADY
                # KNOWS IT (required=False — an episode that never reached the pool is not a place
                # to raise about a share nobody needed), because the refusal below compares blind
                # depths against the pool and an episode research.md:17(c) would have removed
                # anyway cannot be the one that makes the analogue turn on an unmeasured limb.
                bshare, bseg = _segment_gate(segment_share_at, segment_dates, e['peak_date'], False)
                blind.append(dict(peak_date=e['peak_date'], trough_date=e['trough_date'],
                                  peak=e['peak'], trough=e['trough'], depth=e['depth'],
                                  sigma3=s, bar=bar, company_leg=company_leg, market_leg=None,
                                  segment_share=bshare, segment_leg=bseg,
                                  why="the market leg was UNMEASURABLE (no benchmark, or a "
                                      "benchmark that does not span this episode), so whether "
                                      "research.md:17's market trigger fired is not known"))
            continue
        # v69 / P11.50. research.md:17(c) and SKILL.md:932 are a GATE, not a third alternative:
        # "qualifies ONLY IF the company's current largest revenue segment was already >=50% of
        # revenue at that date". So it is applied AFTER the two triggers and over both of them, an
        # episode that fails it leaves the pool however loudly (a) or (b) fired, and — because
        # removing an episode from this pool moves rule 210's analogue and rule 40c's trough with
        # it — what was removed is receipted rather than deleted in silence, which is the standard
        # P9.10's third limb set for the other exclusion in this loop.
        share, seg_leg = _segment_gate(segment_share_at, segment_dates, e['peak_date'], True)
        if seg_leg is not True:
            _why = (f"the current dominant segment held {share * 100:.1f}% of revenue at "
                    f"{e['peak_date']}, under the {_SEGMENT_BAR:.0%} bar" if share is not None else
                    f"{e['peak_date']} is not one of the admissible episode dates the caller "
                    f"stated")
            segfail.append(dict(peak_date=e['peak_date'], trough_date=e['trough_date'],
                                peak=e['peak'], trough=e['trough'], depth=e['depth'],
                                sigma3=s, bar=bar, company_leg=company_leg, market_leg=market_leg,
                                segment_share=share, segment_leg=False,
                                why=(f"research.md:17(c) EXCLUDED this episode: {_why} — a past "
                                     f"window whose gate does not clear is not comparable with "
                                     f"today's company and may not be borrowed from (SKILL.md:932)")))
            continue
        # v61 / P4.17. rel_depth was `e['depth'] - (bm if bm == bm else 0.0)`, which SUBSTITUTES
        # a flat benchmark when the benchmark move is unavailable (no bd/bp passed, or no
        # benchmark bar inside the window) and reports the ABSOLUTE depth in the RELATIVE
        # column: -44.1% either way, and nothing in the row says which one it is. rel_depth
        # feeds the bear-value drawdown analogue, so an unmeasured benchmark became a
        # measured "the market did nothing". It is None when bm is NaN, and episode_table
        # prints `n/a (no benchmark)` rather than a number.
        e.update(sigma3=s, bar=bar, bench_move=bm, bench_mdd=bmdd,
                 rel_depth=(e['depth'] - bm) if bm == bm else None,
                 company_leg=company_leg, market_leg=market_leg,
                 # v66 / P9.18: the bar the market leg was judged at is recorded on the row, so a
                 # reader can tell a 5% verdict from an 8% one. It used to be a default nobody stated.
                 bench_bar=(bench_bar if market_leg is not None else None),
                 # v69 / P11.50: the segment gate's verdict, the share it was decided on and the
                 # DATE it was read at are on the row. Nothing recorded any of the three before, so
                 # the gate was unexpressible: two legs building the pool from identical prices,
                 # one applying (c) by hand and one calling this engine, could not even compare
                 # what they had done. `segment_share` is None on the segment_dates route, where
                 # the caller stated the verdict rather than the share — never 0.0, which would be
                 # the measured claim "the segment was nothing", the P4.17/P8.73/P9.10 class.
                 segment_share=share, segment_leg=True, segment_date=e['peak_date'],
                 segment_basis=('stated share at the episode peak, vs %.0f%%' % (_SEGMENT_BAR * 100)
                                if share is not None else
                                'caller-stated admissible episode dates'),
                 recovery_days=(e['end'] - e['trough_date']).days if e['end'] else None)
        out.append(e)
    # v67 / P10.18: `LAST_EXCLUSIONS = blind` — one slot for every subject in the process, so the
    # second call's receipt WAS the first call's receipt. It is filed under this series' own key now
    # and read back with exclusions(dates, px), the way px_receipt(symbol, years, field) is.
    RECEIPTS[_series_key(dates, px)] = blind
    # v69 / P11.50: what research.md:17(c) removed is filed under the same key, and read back with
    # segment_exclusions(dates, px). An episode the gate removes is removed from rule 210's
    # analogue with it — the reproduction moved the analogue 23.45pp — so the removal is a receipt.
    SEGMENT_RECEIPTS[_series_key(dates, px)] = segfail
    # v78 / P11.124: the apparent episodes inside the load's unspanned prefix are filed under the
    # same key and read back with unspanned_episodes(dates, px). They are NOT in the pool: their
    # peak and their depth would be measured over a window the series does not span.
    UNSPANNED_RECEIPTS[_series_key(dates, px)] = unspanned
    # v66 / P9.10, third limb. An episode dropped on an UNMEASURED market leg is only a bookkeeping
    # note until it is the DEEPEST one: rule 210's analogue is the worst COMPLETED episode's depth
    # and rule 40c's trough reads the same pool, so an undecidable episode at least as deep as the
    # deepest admitted one (or any undecidable episode at all, where the pool came back empty) means
    # the published analogue turns on a quantity nobody measured. Swapping a silent deletion for a
    # silent admission would be the P8.12 defect coming back the other way round, so this REFUSES
    # instead: pass the benchmark, or state that the pool is company-leg-only. Below the rule's own
    # min_depth floor an episode could enter on the market leg alone and can never be the worst, so
    # it is counted into the receipt and does not stop the run.
    worst_out = min((x['depth'] for x in out), default=None)
    # v69 / P11.50: a blind episode whose segment verdict is KNOWN to be False could never have
    # entered the pool on any limb, so it cannot be the episode that makes the published analogue
    # turn on an unmeasured market leg, and refusing on it would be a refusal about nothing. An
    # UNKNOWN verdict (None) stays material — unknown is not excluded, which is this module's
    # standing rule for every other limb.
    material = [b for b in blind if b['depth'] <= -min_depth + _BAND_TOL
                and b['segment_leg'] is not False
                and (worst_out is None or b['depth'] <= worst_out)]
    if material and not company_leg_only:
        d0 = min(material, key=lambda b: b['depth'])
        raise DrawdownRaise(
            f"episodes(): {len(material)} episode(s) at or below the {min_depth:.0%} floor were "
            f"excluded on an UNMEASURABLE market leg, the deepest {d0['depth']:.2%} "
            f"({d0['peak_date']} {d0['peak']:.2f} -> {d0['trough_date']} {d0['trough']:.2f}), "
            f"against a returned pool whose worst episode is "
            f"{'EMPTY' if worst_out is None else f'{worst_out:.2%}'}. research.md:17's pool has "
            f"THREE limbs — two alternative TRIGGERS and (c)'s segment GATE over both — and one "
            f"of the two was not measured here, so the pool cannot be published as "
            f"that pool: rule 210's analogue and rule 40c's trough both read it. Either pass a "
            f"benchmark that SPANS these dates with the bench_bar research.md:17 sets for it, or "
            f"pass company_leg_only=True and say in the memo that the episode pool was built on the "
            f"company trigger alone. Do NOT let the deletion stand unstated — "
            f"drawdowns.exclusions(dates, px) lists all {len(blind)} undecided episode(s) for THIS "
            f"series (v67 / P10.18: the receipt used to be one module-wide slot, so a second "
            f"subject's run overwrote the first's).",
            code="drawdowns.market_leg_unmeasurable")
    # v78 / P11.124, THE SAME THIRD-LIMB TEST FOR THE OTHER UNMEASURED QUANTITY. An apparent
    # episode inside the load's unspanned prefix is a bookkeeping note until it is the DEEPEST one:
    # rule 210's analogue is the worst completed episode's depth and rule 40c's trough reads the
    # same pool. The comparison is sound in one direction only, and that is the direction it is
    # used in — a longer load can only RAISE the trailing high, so the truncated depth UNDERSTATES
    # the drawdown, and an apparent episode already at or below the pool's worst is at or below it
    # on the true high too. There is no company_leg_only-shaped escape here on purpose: the remedy
    # is not a caller's declaration but more history, and the history exists — the load simply did
    # not reach back far enough for the window the rule names.
    worst_unspanned = [u for u in unspanned if u['depth'] <= -min_depth + _BAND_TOL
                       and (worst_out is None or u['depth'] <= worst_out)]
    if worst_unspanned:
        u0 = min(worst_unspanned, key=lambda u: u['depth'])
        raise DrawdownRaise(
            f"episodes(): {len(worst_unspanned)} apparent episode(s) at or below the "
            f"{min_depth:.0%} floor sit inside the first {_TRAILING_HIGH_DAYS} days of this load, "
            f"where the trailing {_TRAILING_HIGH_DAYS}-day high research.md:17 measures the peak "
            f"and the depth against is UNMEASURED — the load begins {dates[0]} and the deepest of "
            f"them apparently runs {u0['peak_date']} {u0['peak']:.2f} -> {u0['trough_date']} "
            f"{u0['trough']:.2f} ({u0['depth']:.2%} on the TRUNCATED window, which understates it), "
            f"against a returned pool whose worst episode is "
            f"{'EMPTY' if worst_out is None else f'{worst_out:.2%}'}. It was NOT published: "
            f"`bisect` clamped that window to the start of the load, so the peak and the depth came "
            f"off however much history the box happened to hold — measured at 200.00 / -50.00% "
            f"against 160.00 / -37.50% on identical overlap prices, a 25% swing in rule 210's "
            f"analogue inside the 60%-weight hold leg. LOAD AT LEAST {_TRAILING_HIGH_DAYS} DAYS OF "
            f"PRICES BEFORE THE FIRST EPISODE and re-run, or state in the memo that the pool starts "
            f"{_TRAILING_HIGH_DAYS} days after the load does and why. "
            f"drawdowns.unspanned_episodes(dates, px) lists all {len(unspanned)} of them for THIS "
            f"series.",
            code="drawdowns.trailing_high_unmeasured")
    return out


def unspanned_episodes(dates, px):
    """Apparent episodes whose trailing 2-year high the run could not measure. Never a guess.

    v78 / P11.124. The rolling-high search clamped its lower bound to the start of the loaded
    series, so an episode peaking in the first two years had its peak and its depth computed over a
    window the series does not span — and since P8.10 the depth is measured against that peak.
    Those episodes are not in the pool and they are not deleted either: they are here, with the
    peak and depth the TRUNCATED window gives, marked `spanned=False` so nobody can mistake them
    for a measurement. An ABSENT receipt is not an empty one (public_px.px_receipt's standard).
    """
    k = _series_key(dates, px)
    if k not in UNSPANNED_RECEIPTS:
        raise DrawdownRaise(
            f"drawdowns.unspanned_episodes(): episodes() has not run on that series in this process "
            f"(key {k}); the runs on record are {sorted(UNSPANNED_RECEIPTS)}. An absent receipt is "
            f"not an empty one (public_px.px_receipt's standard) — run episodes() on this series, "
            f"or read the receipt of the run you actually published.",
            code="drawdowns.no_unspanned_receipt")
    return UNSPANNED_RECEIPTS[k]

def episode_table(eps):
    lines = ["| Peak → trough | Depth | Benchmark same window (max dd) | Relative depth | σ3y@peak / bar | Leg | Segment @ peak (17c) | Recovery days |", "|---|---:|---:|---:|---|---|---|---:|"]
    for e in eps:
        # v69 / P11.50: research.md:17(c)'s verdict is PRINTED, because the pool a reader is looking
        # at is the pool the gate left and nothing on the page used to say the gate had run at all.
        # A row built before the gate existed is REFUSED rather than printed with a blank cell — a
        # blank in this table means "did not fire", which is exactly what an ungated row is not.
        if 'segment_leg' not in e:
            raise DrawdownRaise(
                f"episode_table(): the episode peaking {e.get('peak_date')} carries no segment "
                f"verdict, so it was not built by this module's episodes() and research.md:17(c) "
                f"was never applied to it. Rebuild the pool with episodes(..., segment_share_at=) "
                f"or episodes(..., segment_dates=); a blank cell in this table means a limb did "
                f"not fire, and an ungated row is not that.",
                code="drawdowns.segment_verdict_absent")
        # v61 / P4.17: an unmeasurable relative depth is NAMED here. It used to print the
        # absolute depth in this column, which a reader cannot tell from a flat benchmark.
        rel = f"{e['rel_depth']*100:.0f}%" if e['rel_depth'] is not None else 'n/a (no benchmark)'
        bmv = f"{e['bench_move']*100:+.1f}% ({e['bench_mdd']*100:.1f}%)" if e['bench_move'] == e['bench_move'] else 'n/a (no benchmark)'
        # v64 / P8.73: an unmeasurable sigma is NAMED here, in both the bar column and the leg
        # column. The bar used to print `20%` — the floor, wearing the look of a measured
        # threshold — and the leg column printed `company` off a bar nobody had measured. This is
        # what P4.17 did for rel_depth two columns to the left, and it is the same reader who is
        # protected: a blank leg cell means "did not qualify", so an unmeasured one cannot be blank.
        sig = (f"{e['sigma3']*100:.0f}% / {e['bar']*100:.0f}%" if e['bar'] is not None
               else 'n/a (σ unmeasurable)')
        leg = ('n/a (σ unmeasurable)' if e['company_leg'] is None
               else ('company' if e['company_leg'] else ''))
        # v66 / P9.10: `'+market' if e['market_leg'] else ''` printed the same empty cell for a
        # market leg that was MEASURED and did not fire as for one that was never measured, which
        # is the reader-facing half of the defect. An unmeasured market leg is named here, exactly
        # as P8.73 names an unmeasured sigma and P4.17 names an unmeasured relative depth.
        mkt = ('+market' if e['market_leg'] is True
               else ('+market n/m (no benchmark covering this episode)'
                     if e['market_leg'] is None else ''))
        seg = (f"{e['segment_share']*100:.0f}% ≥ {_SEGMENT_BAR*100:.0f}% @ {e['segment_date']}"
               if e['segment_share'] is not None
               else f"admissible date (caller-stated) @ {e['segment_date']}")
        lines.append(f"| {e['peak_date']} {e['peak']:.2f} → {e['trough_date']} {e['trough']:.2f} | {e['depth']*100:.0f}% | {bmv} | {rel} | {sig} | {leg}{mkt} | {seg} | {e['recovery_days'] if e['recovery_days'] is not None else 'not recovered'} |")
    return '\n'.join(lines)

def return_windows(dates, px, bd=None, bp=None):
    """{label: (stock %, benchmark %)} — or None for a label whose window the series cannot cover.

    v61 / P4.21. `bisect_left` CLAMPS j to 0 when the window starts before the series does,
    so a 14-month history returned px[-1]/px[0]-1 under the labels `2y` AND `3y` — identical
    cells, both wrong, both printed under their full label with nothing marking them short.
    A window that does not fit is not a short window; it is an unmeasured one, and it now
    returns None. The benchmark leg is unchanged: it was already None when the dates miss.
    """
    S = dict(zip(bd, bp)) if bd else {}
    out = {}
    for lab, days in (('1m', 30), ('3m', 91), ('6m', 182), ('1y', 365), ('2y', 730), ('3y', 1095)):
        start = dates[-1] - dt.timedelta(days=days)
        if dates[0] > start:
            out[lab] = None                      # the series begins INSIDE the window — not measurable
            continue
        j = bisect.bisect_left(dates, start)
        r = px[-1] / px[j] - 1
        b = (S[dates[-1]] / S[dates[j]] - 1) if dates[-1] in S and dates[j] in S else float('nan')
        out[lab] = (round(r * 100, 1), round(b * 100, 1) if b == b else None)
    return out

def reaction_cycles(dates, px, print_dates, k=5):
    """Full conversion cycle around each print date (YYYY-MM-DD = first trading day after the release).

    `post` is None where the k-day window runs off the end of the series; `post_days` always
    states how many trading days the cell actually spans.

    v61 / P4.21. `post` was `px[min(i + k, len(dates) - 1)] / px[i] - 1`, which CLAMPS to the
    last available close and reports, say, a 2-day move in the 5-day column under the 5-day
    label. It fires precisely on the MOST RECENT print — the one the memo leads with, and the
    only one whose post window is still open — so the truncation is not a tail case, it is the
    headline cell. A window that does not fit is now None, never a shorter number wearing the
    full label.
    """
    out = []
    for s in print_dates:
        d = dt.date.fromisoformat(s); i = bisect.bisect_left(dates, d)
        # v66 / P9.23. `if i >= len(dates) or i < k + 1: continue` produced NO ROW AT ALL and no
        # marker for a print date after the last close or inside the first k+1 bars, so the caller
        # got a SHORTER list than the one it asked about and could not tell which dates had been
        # answered: 4 print dates in, 2 rows out, ['2027-01-04', '2024-01-03'] silently gone. That
        # fires on the same print P4.21 protected — the most recent one, the one the memo leads
        # with — whenever the price load lags the release by a day, and research.md's
        # full-conversion-cycle evidence was then read over N-1 prints with nothing saying so.
        # Every requested date now comes back, with `requested`, and an unanswerable one is n/m
        # and NAMED rather than absent.
        if i >= len(dates) or i < k + 1:
            why = (f"the series ends {dates[-1]} and this print is after it — reload the prices "
                   f"through the print date" if i >= len(dates) else
                   f"the series starts {dates[0]} and this print sits {i} bar(s) in, inside the "
                   f"{k}-day pre-window — load more history before the print")
            out.append(dict(requested=s, date=None, pre=None, day=None, post=None, post_days=0,
                            note=f"n/m: {why}"))
            continue
        fits = i + k < len(dates)
        pre = px[i - 1] / px[i - 1 - k] - 1; day = px[i] / px[i - 1] - 1
        post = (px[i + k] / px[i] - 1) if fits else None
        out.append(dict(requested=s, date=dates[i], pre=round(pre * 100, 1), day=round(day * 100, 1),
                        post=round(post * 100, 1) if fits else None,
                        post_days=k if fits else len(dates) - 1 - i,
                        note=None if fits else f"n/m: the post-{k} window runs off the end of the series"))
    return out

def ath(dates, px, listed=None):
    """The high of the LOADED WINDOW, stamped with the window it was computed over.

    Returns dict(date, high, drawdown, window_start, window_end, all_time, label). `label` is
    what the memo row prints: 'all-time high' only when the window reaches the listing.

    v64 / P8.15. this returned a bare (date, high, drawdown) triple of max(px) over the loaded
    window — capped at ten years by data-sources.md row 12 and by load_public_px(years=10) —
    and that triple was published as the ALL-TIME high with a drawdown measured from it. On a
    15-year series whose true all-time close is 74.88 the ten-year window reports 68.47 and
    -48.9% against the true -53.3%, and nothing in the return said which of the two it was;
    both certified controls (TMUS 2025-03-03, PEG 2024-11-26) sit inside ten years, so the
    certification could not see it. The window is now returned and stamped. `listed` — the
    issuer's first trading day — is REQUIRED and never inferred: whether this window reaches
    the listing is not derivable from the window, and guessing it is what shipped -48.9% as
    an all-time drawdown.
    """
    if len(dates) != len(px) or not px:
        raise RuntimeError(f"ath(): needs aligned non-empty dates/px, got {len(dates)}/{len(px)} — "
                           f"load the series before taking its high.")
    if listed is None:
        raise RuntimeError("ath(): `listed` (the issuer's first trading day) is REQUIRED — max(px) over "
                           "a ten-year load is a TEN-YEAR high, not an all-time one, and this function "
                           "will not guess which. Pass the listing date (data-sources.md row 12 'from "
                           "listing date or 10 years, whichever is shorter'); pass listed=dates[0] only "
                           "where the series is KNOWN to start at the listing.")
    listed = dt.date.fromisoformat(listed) if isinstance(listed, str) else listed
    m = max(px); i = px.index(m)
    all_time = dates[0] <= listed
    yrs = (dates[-1] - dates[0]).days / 365.25
    return dict(date=dates[i], high=m, drawdown=px[-1] / m - 1,
                window_start=dates[0], window_end=dates[-1], all_time=all_time,
                label='all-time high' if all_time else f"{yrs:.0f}-year high (window opens {dates[0]}, "
                                                       f"AFTER the {listed} listing — NOT the all-time high)")

if __name__ == '__main__':
    import sys
    # v64 / P8.15: the CLI printed `ath(d, p)` under the caption 'ATH'. The listing date is an
    # INPUT here, not something the export can be asked for, so it is passed explicitly and the
    # raise (rather than a guess) is the documented behaviour when it is missing.
    _listed = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--listed=')), None)
    # v66 / P9.18: this CLI passed a QQQ benchmark file at the 5% default while public_px.py:11
    # documents bench_bar=0.08 for the same benchmark — two callers in the corpus at two different
    # bars, on a threshold that decides whether an episode exists. The bar is now an ARGUMENT, and
    # episodes() refuses a benchmark without one; with no benchmark file the run is declared
    # company-leg-only rather than letting the market limb go unmeasured in silence.
    _bar = next((float(a.split('=', 1)[1]) for a in sys.argv[1:] if a.startswith('--bench-bar=')), None)
    # v69 / P11.50: research.md:17(c) is an INPUT this export cannot be asked for, so the CLI takes
    # it the way it takes --listed and --bench-bar: as a stated fact. --segment-ge50-from=DATE is
    # the caller saying "the current dominant segment has been >=50% of revenue since DATE", which
    # names the admissible episode dates EXACTLY — it does not invent a share for any of them, and
    # a run with no such flag hits the coded refusal rather than building a two-limb pool and
    # printing it as research.md:17's.
    _seg_from = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--segment-ge50-from=')), None)
    _files = [a for a in sys.argv[1:] if not a.startswith('--')]
    d, p = load_factset_px(_files[0]); bd, bp = load_factset_px(_files[1]) if len(_files) > 1 else (None, None)
    _a = ath(d, p, listed=_listed)
    print('rows', len(d), d[0], d[-1], _a['label'], _a['date'], f"{_a['high']:.2f}", f"{_a['drawdown']*100:.1f}%")
    if bd is None:
        print('NO BENCHMARK FILE: the market leg is UNMEASURED and this pool is company-leg-only '
              '(research.md:17 admits an episode on THREE limbs: the company trigger, the market '
              'trigger, and (c) the segment gate over both). Pass a benchmark export and '
              '--bench-bar=0.05|0.08.')
    _seg_dates = ([x for x in d if x >= dt.date.fromisoformat(_seg_from)]
                  if _seg_from is not None else None)
    print(episode_table(episodes(d, p, bd, bp, bench_bar=_bar, company_leg_only=bd is None,
                                 segment_dates=_seg_dates)))
    print(return_windows(d, p, bd, bp))


# ---------------------------------------------------------------------------
# v30 — the move base-rate engine (move_base_rate / move_profile / scored_bar /
# entry_threshold / drawdown_series, v29-v29.2) was REMOVED. It measured the wrong
# thing twice over: sigma-floored it collapsed to a constant 73% for every name
# above ~40% sigma by construction (2*(1-Phi(0.35))), un-floored it was a pure
# volatility readout -- unbiased or informative, never both -- and at conditioned
# effective_n ~7 its 95% CI was +/-37pp against 10-15pp anchor bands, so it could
# not place a stock in a band either way. It also duplicated, worse, the 10-year
# chart work the owner does himself before handing over a ticker.
# Full reasoning: CHANGELOG rules 189-192. Recover from stock-analysis-v29.2.skill
# if ever wanted -- but read rule 189 first.
#
# episodes() / episode_table() below are UNAFFECTED and still required: they feed
# the bear-value reconciliation's drawdown analogue and the Risk Class sigma test.
# As of v30 the episode table is built in working state and NOT delivered (owner-set).
