"""
stock-analysis v16 — macro inputs without an API connector (certified 2026-08-25).

    from macro import *
    treasury_10y(as_of)     -> (date, yield%) last daily 10-year CMT AT OR BEFORE as_of (treasury.gov XML)
    treasury_series(as_of)  -> [(date, 10y)] for as_of's month, truncated at as_of
    damodaran_erp()         -> dict(date, erp_trailing_adj_payout, rf_used, raw_line) from the Stern home page (monthly)
    damodaran_betas(regex)  -> rows [industry, n, levered beta, D/E, tax, unlevered, cash/firm, unlevered cash-corrected]
    ff_industry_beta(ind, years, as_of)
                            -> v27: Fama-French 49-industry portfolio beta, VALUE- and EQUAL-weighted, with R2.
                               v67 / P10.14: `as_of` is REQUIRED and is the window's only upper bound — this
                               line used to read ff_industry_beta(ind), and the window ended at the last date
                               in whatever French zip the box held, i.e. after the caller's own as-of date.
    peer_betas(overviews)   -> RAISES. NOT A DISCOUNT-RATE SOURCE (P6.6, v61): the peer-set beta leg is DELETED,
                               the industry beta has exactly two legs, and v64 / P8.75 makes the code say so.
                               This line used to advertise it as the third source; see the function.

The ERP/rf pairing rule (valuation.md §5): Damodaran's implied ERP pairs with the spot 10-year he prints beside it;
the treasury.gov figure is the dated daily check for the analysis date. Both are printed with their dates.
"""
import re, html, subprocess, datetime as dt, os, time, tempfile

# v61 / P4.14. This was os.environ.get("SEC_CACHE", "/home/claude/_edgar") with an import-time
# os.makedirs -- the pre-v37 C1 defect verbatim, in the one file the v37 fix did not touch
# (edgar.py:27-33 documents finding and fixing exactly this). On a host where that absolute path
# is not writable, `import macro` raised PermissionError before a single function ran, and
# constants.conformance_report() has no skip() path for macro, so it surfaced mid-run as a raw
# traceback from an import rather than as an environment SKIP. Worse than edgar's version: .get(k,
# default) KEEPS an empty string where edgar's `or` discards it, so SEC_CACHE="" broke macro and
# not edgar -- os.makedirs("") raises FileNotFoundError. This is edgar.py:32 exactly, and the
# makedirs moved to the first FETCH, where an unwritable cache is actionable and legible.
_C = os.environ.get("SEC_CACHE") or os.path.join(tempfile.gettempdir(), "stock-analysis-edgar")

def _ensure_cache():
    try:
        os.makedirs(_C, exist_ok=True)
    except OSError as e:
        # v66 / P9.17: this raise carried no .code, so an unwritable cache — an ENVIRONMENT
        # failure with a one-line remedy — arrived at interventions.Handler as 'unclassified'
        # and was counted against data defects in the same promotion bucket.
        raise MacroRaise(f"macro: cache directory {_C!r} could not be created ({type(e).__name__}: {e}). "
                         f"Set SEC_CACHE to a writable directory and re-run. This is an ENVIRONMENT "
                         f"failure, not a data failure — do not record it as a source outage.",
                         code="macro.cache_unwritable", klass="ENVIRONMENT") from e

# v61 / P4.22. The fetch layer swallowed failures at three points at once: curl ran with
# check=False, so a 403, a 404 or a DNS failure was silent; whatever came back was cached
# PERMANENTLY; and _get re-used the cache whenever the file merely EXISTED and was non-empty --
# and an error page is a non-empty file. One throttled fetch therefore poisoned the cache for the
# rest of that run AND every later run on the same box, with damodaran_erp() returning
# {'date': None, 'erp_trailing_adj_payout': None, 'rf_used': None} and damodaran_betas()
# {'vintage': None, 'rows': []} -- both of which read as "the page has nothing today" rather than
# "the fetch failed", and both of which feed the discount rate. Now: --fail so curl exits non-zero
# on an HTTP error (without it curl exits 0 on a 403 and check=True would never fire), check=True
# so that exit is an exception, the failed body DELETED rather than cached, and a required
# `expect` marker re-checked on every reuse so a poisoned cache re-fetches instead of being served.
_ERROR_PAGE = re.compile(r'<title>\s*(?:[45]\d\d|Forbidden|Access Denied|Not Found)'
                         r'|Request Rate Threshold Exceeded'
                         r'|Your Request Originates from an Undeclared Automated Tool', re.I)

class MacroRaise(RuntimeError):
    """A RuntimeError that interventions.Handler can ROUTE: it carries a stable .code and .klass.

    v64 / P8.72. Every raise in this module was a bare RuntimeError, which the handler reads as
    code='unclassified' and cannot route to a promoted rule or count across names. The stale-cache
    condition below is structural, machine-identifiable and recurring — exactly the shape the
    taxonomy exists to carry — so it is classified AT the raise site. It subclasses RuntimeError
    so every existing `except RuntimeError` and every existing test still catches it.
    """
    def __init__(self, msg, code, klass="STRUCTURAL"):
        super().__init__(msg)
        self.code = code
        self.klass = klass


class MacroValueRaise(MacroRaise, ValueError):
    """A MacroRaise that is ALSO a ValueError, for the argument-shape refusals.

    v66 / P9.17. Nine of this module's eleven raises were bare RuntimeError/ValueError in the
    module that DEFINES MacroRaise and whose docstring above claims it classified them; only two
    sites were actually classified. interventions.Handler.handle reads getattr(exc, 'code',
    'unclassified'), so an as_of type error, an ERP regex miss and a treasury.gov fetch failure on
    three different tickers landed in ONE bucket {'unclassified': ['AAA','BBB','CCC']} and
    promotion_report emitted a single row with n=3 and klass STRUCTURAL — limb (b) of the
    promotion gate ("one name is an anecdote") satisfied by three DIFFERENT bugs counted as one
    code, and interventions.py:119 then applies whatever is promoted to EVERY uncoded raise in the
    package. The as_of refusal must stay a ValueError (its callers and tests catch ValueError), so
    it is classified without changing what it IS.
    """


def _payload_ok(path, expect):
    """Is the CACHED file the document we asked for, or an error page wearing its name?

    `expect` is a str regex (text payloads) or a bytes marker (binary payloads, e.g. a zip's
    PK magic). A cache entry that fails this is treated as absent, not as data.
    """
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return False
    if isinstance(expect, bytes):
        return expect in open(path, 'rb').read(4096)
    x = open(path, encoding='utf-8', errors='ignore').read()
    return not _ERROR_PAGE.search(x[:4096]) and bool(re.search(expect, x))

def _download(url, dest, expect):
    """Fetch UNCONDITIONALLY to `dest` and return it. `dest` is written only on success.

    v64 / P8.72. The curl used to write straight over the cache path, so a failed refresh
    destroyed a payload that was still the best copy on the box. It goes to a `.part` file and is
    os.replace()d in, which is what lets treasury_series REFUSE a stale month file and still raise
    the same coded raise on the next run instead of a bare "nothing was cached".
    """
    _ensure_cache()
    part = dest + '.part'
    try:
        subprocess.run(['curl', '-sS', '-L', '--fail', '-A', 'Mozilla/5.0', url, '-o', part], check=True)
    except (subprocess.CalledProcessError, OSError) as e:
        if os.path.exists(part):
            os.remove(part)                   # never cache a failure: it is served forever after
        # v66 / P9.17: uncoded, so a treasury.gov outage and an ERP wording change were the same
        # bucket to interventions.Handler. A fetch failure is its own class and is routed as one.
        raise MacroRaise(f"macro: FETCH FAILED for {url} ({type(e).__name__}: {e}). Nothing was "
                         f"cached. Retry once, or take the documented fallback for this input and "
                         f"say in the memo that it was unavailable — never continue on None.",
                         code="macro.fetch_failed") from e
    time.sleep(0.3)
    if not _payload_ok(part, expect):
        peek = open(part, 'rb').read(160)
        os.remove(part)
        # v66 / P9.17: uncoded. A payload that fetches 200 and is not the document is a DIFFERENT
        # failure from a fetch that never landed, and the two were indistinguishable to the handler.
        raise MacroRaise(f"macro: {url} returned a payload with no {expect!r} in it — an error or "
                         f"placeholder page, not the document. First bytes: {peek!r}. It was NOT "
                         f"cached, so a retry is a real retry.",
                         code="macro.payload_not_the_document")
    os.replace(part, dest)
    return dest

def _fetch(url, name, expect):
    """curl to the cache and return the PATH. `expect` is REQUIRED — an unvalidated cache is
    exactly what P4.22 was, and a default marker would be the same hole with a nicer name."""
    _ensure_cache()
    p = os.path.join(_C, name)
    if _payload_ok(p, expect):
        return p
    return _download(url, p, expect)

def _get(url, name, expect):
    return open(_fetch(url, name, expect), encoding='utf-8', errors='ignore').read()

def _get_path(url, name, expect):
    """Binary-safe sibling of _get: downloads to the cache and returns the PATH.
    Needed for zip payloads (Fama-French), where _get's text decode corrupts the file."""
    return _fetch(url, name, expect)

def _as_of_date(as_of, fn):
    """v61 / P4.3. as_of is REQUIRED on every function that has an upper bound.

    These defaulted the upper bound to dt.date.today(). This skill's stated feature is as-of
    backtesting ("imagine today is [date]"), and treasury_10y() had no as_of parameter AT ALL,
    so every backtest built its discount rate from the CURRENT 10-year — the wall clock leaking
    the future into the answer, silently, in the one input that reprices every scenario. There
    is no wall-clock default here by design: a caller that wants today passes today, in writing.
    """
    if isinstance(as_of, dt.datetime):
        return as_of.date()
    if isinstance(as_of, dt.date):
        return as_of
    if isinstance(as_of, str):
        try:
            return dt.date.fromisoformat(as_of)
        except ValueError:
            pass
    # v66 / P9.17: this stayed a ValueError — every caller and test catches ValueError — but it is
    # classified now, because a caller passing the wrong TYPE is a code defect, not a data outage,
    # and the handler could not tell the two apart.
    raise MacroValueRaise(f"{fn}: as_of must be a datetime.date or a 'YYYY-MM-DD' string, got {as_of!r}. "
                          f"Pass T0 (the analysis date) explicitly — on a live run that is today, written "
                          f"down; on a backtest it is the as-of date, and the two must never be confused.",
                          code="macro.as_of_invalid", klass="CALLER")

def _month_end(month):
    """Last calendar day of a YYYYMM string."""
    y, m = int(month[:4]), int(month[4:6])
    return dt.date(y + (m == 12), (m % 12) + 1, 1) - dt.timedelta(days=1)

# v66 / P9.9. The coverage deadline was min(as_of, month end) EXACTLY, which a same-day run can
# never meet: treasury.gov posts the day's curve around 6pm ET, and one as_of in three lands on a
# weekend or a federal holiday when no curve is published at all. Under P8.72 that was invisible —
# the verdict was computed and then discarded — but a gate that is actually enforced must be
# satisfiable, or every live run re-fetches forever and then raises on a file that is complete.
# The allowance is stated here rather than hidden in a tolerance: four calendar days back covers
# the publication lag plus a weekend plus a holiday, and nothing more. The defect this gate exists
# for is a file 24 days short of as_of, not one two days short.
_UST_LAG_DAYS = 4


def _coverage_deadline(as_of, month):
    """The last print date the cached ust_YYYYMM.xml must carry, or None where nothing is required.

    None means the deadline falls before the month began — an as_of in the first days of a month,
    where the month file may legitimately be empty and treasury_10y's prior-month fallback owns the
    answer. Demanding coverage there would raise on a file that is exactly right.
    """
    end = _month_end(month)
    deadline = min(as_of, end) - dt.timedelta(days=_UST_LAG_DAYS)
    return None if deadline < dt.date(int(month[:4]), int(month[4:6]), 1) else deadline


def _payload_covers(text, as_of, month):
    """None if THESE BYTES can answer for `as_of`; else why they cannot. Provenance-free.

    v78 / P11.120. The coverage verdict used to be reachable only through _month_file_covers,
    i.e. only through a PATH, and treasury_series only ever handed it a path that already held a
    cached payload — so a payload that arrived by fetch inside the call was never tested at all
    (see the cache gate in treasury_series). The test itself never needed a file: it is a question
    about a document's contents, so it is asked of the document. _month_file_covers is kept as the
    file-shaped caller of this, because the P11.78/P11.79 assertions drive it by path.
    """
    deadline = _coverage_deadline(as_of, month)
    if deadline is None:
        return None            # nothing in this month can be required yet; see _coverage_deadline
    prints = re.findall(r'<d:NEW_DATE[^>]*>(\d{4}-\d{2}-\d{2})', text)
    latest = max(prints) if prints else None
    if latest is not None and latest >= deadline.isoformat():
        return None
    # v74 / P11.79. The mtime limb stood at this point in _month_file_covers and is deleted, not
    # narrowed. The verdict is a function of the BYTES ALONE, so it is the same on the run that
    # wrote the file and on every run after it — which is the property the parameter was trying to
    # buy and could not. v78 / P11.120 makes that literal: this function never sees a path.
    return (f"its latest <d:NEW_DATE> is {latest or 'absent'} but this call needs coverage through "
            f"{deadline.isoformat()}, so the {month} payload does not carry the prints this call needs")


def _month_file_covers(path, as_of, month):
    """None if the cached ust_YYYYMM.xml can answer for `as_of`; else why it cannot.

    v64 / P8.72. _fetch re-used ust_YYYYMM.xml whenever the `expect` marker matched, and the
    marker matches on day 1 of the month. But the treasury monthly file GROWS THROUGH THE MONTH:
    a cache written on the 5th was served for the rest of that month, and for every later run on
    the box, so treasury_10y('2026-08-28') returned ('2026-08-04', 4.21) — a print 24 days before
    as_of — while its own docstring promises "the LAST daily 10-year CMT print AT OR BEFORE
    as_of" and this function promises "for as_of's month, TRUNCATED AT as_of". The returned list
    was truncated by the CACHE, not by as_of, and in this module's own fixture the 10-year moves
    4.10 -> 4.99 inside one month: up to 79bp of risk-free rate into Ke and every DCF.

    THE TEST IS ONE LIMB AND IT READS ONLY THE FILE: the file carries a print at or after the
    coverage deadline — min(as_of, month end) less _UST_LAG_DAYS — so nothing between its last
    print and as_of can be missing. Anything else re-fetches. A re-fetch that cannot happen
    RAISES in _fetch; it does not serve the short file, because a truncated series reads exactly
    like a complete one.

    v74 / P11.79. THERE WAS A SECOND LIMB AND IT IS GONE: `if mtime_is_evidence and
    dt.date.fromtimestamp(os.path.getmtime(path)) > end: return None` — "fetched after the month
    closed, so it cannot grow again". A FILESYSTEM MTIME IS NOT EVIDENCE ABOUT A FILE'S CONTENTS.
    It is a fact about when some process last wrote the path, and every writer of this path sets
    it: `_download` writes a `.part` and `os.replace()`s it in, stamping NOW. v71 (P11.78) saw
    that at treasury_series's post-re-fetch `still` site and disarmed the limb THERE, with a
    parameter. But the write PERSISTS, so the stamp `_download` left was read by the NEXT run at
    the FIRST site, where the limb was still armed — and there a short payload was not merely
    served without a re-test, it was served with NO RE-FETCH AND NO RAISE AT ALL. Measured, three
    runs of treasury_10y('2026-08-28') against a cache stopping 2026-08-04 and a feed returning
    the same short body: run 1 RAISED macro.treasury_cache_stale and left the file stamped today;
    runs 2 and 3 RETURNED ('2026-08-04', 4.21) with the fetch count still at one. THE RAISE'S OWN
    REMEDIATION TEXT WAS THE TRIGGER — "re-run after it does" — and the re-run was the run that
    read the file the raise left behind as final. v71 did not remove the escape; it moved it from
    run 1 to run 2 and took the raise off it (P11.79).

    WHY DELETION RATHER THAN A BETTER TIMESTAMP. The limb existed to keep a backtest cheap: "the
    March file downloaded in August is complete by construction". It never did that work. It is
    reached ONLY when the coverage limb has already failed, i.e. only for a file whose last print
    is BEFORE the deadline — and for a closed month a COMPLETE file never is. Measured over the
    252 months from 2015 to 2035 against the federal-holiday calendar with the observed-day rule:
    the largest gap between a month end and the last publishing day is THREE days (May 2021, 2027
    and 2032, where the 31st is Memorial Day and the last curve is Friday the 28th), against an
    allowance of four. So the limb only ever fired on a file that was genuinely short, which is
    the one case where serving it is wrong. Deleting it costs nothing that was ever protected.

    A month the source genuinely never published through — a real outage in the last week — now
    RAISES rather than being served, on every run. That is the intended direction: a raise is
    REPORTED (217b) and a wrong risk-free rate is not.

    v78 / P11.120. The verdict itself moved into _payload_covers, which takes the BYTES; this
    reads the file and asks that question of what it read. The split exists because the verdict
    was only ever reachable through a path, and the payload treasury_series serves is not always
    on a path it has read — a cold cache fetched and served one with no coverage test at all.
    """
    return _payload_covers(open(path, encoding='utf-8', errors='ignore').read(), as_of, month)

def treasury_series(as_of, month=None):
    """[(YYYY-MM-DD, 10-year %)] for as_of's month, TRUNCATED AT as_of. Ascending.

    `month` (YYYYMM) overrides only WHICH monthly file is fetched — treasury_10y's
    first-days-of-a-month fallback needs the prior month's file. The as_of cut always applies.

    v61 / P4.11. This scraped <d:NEW_DATE> and <d:BC_10YEAR> into two INDEPENDENT lists and
    zip()ed them. The feed publishes one <entry> per business day and a day can carry a date
    with no 10-year print, so a single missing BC_10YEAR silently shifted every later pair by
    one: each date then carried the NEXT day's yield and the last date was dropped by zip's
    shortest-list rule. treasury_10y() returns s[-1], i.e. a wrong (date, yield) pair, with no
    length check anywhere. Parsing per <entry> keeps the date and the yield in the same block,
    so a hole drops that day only and can never shift another.
    """
    a = _as_of_date(as_of, 'treasury_series')
    month = month or a.strftime('%Y%m')
    url = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml"
           f"?data=daily_treasury_yield_curve&field_tdr_date_value_month={month}")
    name, expect = f"ust_{month}.xml", r'<feed[\s>]|<d:NEW_DATE'
    p = os.path.join(_C, name)

    def _entries(text):
        """The <entry> blocks, or the coded feed-shape raise. Called again after a re-fetch,
        because the bytes parsed must be the bytes served (v78 / P11.120)."""
        ents = re.findall(r'<entry\b.*?</entry>', text, flags=re.S)
        if not ents and re.search(r'<d:NEW_DATE', text):
            # v66 / P9.17: uncoded. A feed-shape change is the recurring, machine-identifiable
            # class the taxonomy exists to carry, and it must not be counted with a fetch failure.
            raise MacroRaise(f"treasury_series({month}): the feed carries <d:NEW_DATE> elements but no "
                             f"<entry> blocks — the feed shape changed. Do NOT fall back to zipping the "
                             f"two element lists (P4.11): that misaligns every later date silently.",
                             code="macro.treasury_feed_shape")
        return ents

    # v64 / P8.72. THE COVERAGE GATE IS HERE, not in _fetch, because the question "is this payload
    # old?" is only answerable by the caller that knows what as_of it needs. _fetch re-uses
    # ust_YYYYMM.xml on the `expect` marker alone, and that marker matches on day 1 of the month.
    # A stale-but-valid month payload is refused and re-fetched; a re-fetch that cannot happen is a
    # CODED raise, never a silently truncated series — that is the "a missing input RAISES"
    # doctrine, and it is load-bearing in the one input that reprices every scenario.
    #
    # v78 / P11.120. THE GATE WAS CONDITIONED ON A CACHE EXISTING and this is where that was
    # written: `stale = _month_file_covers(p, a, month) if _payload_ok(p, expect) else None`. With
    # no readable payload on the box the verdict was None, the whole re-fetch-and-re-test block was
    # skipped, and the download went straight out through _get with NO COVERAGE TEST OF ANY KIND —
    # so the FIRST run in any fresh session served whatever the feed handed it. Measured with an
    # empty cache directory, identical source bytes and one fetch: run 1 returned the 2026-08-04
    # print for an as_of of 2026-08-28 (24 days short, up to 79bp of risk-free rate into Ke and
    # every DCF) and runs 2 and 3 RAISED macro.treasury_cache_stale on that same payload — identical
    # bytes, identical as_of, opposite verdicts, decided by whether the box happened to hold a
    # cache. The default cache root is a temp directory, so in a fresh container every run is run 1
    # and the raise never fired; P8.72, P9.9, P11.78 and P11.79 all repaired the CACHED path.
    # The verdict is now taken from the BYTES SERVED, after the fetch, wherever they came from:
    # `served` is the text this call will parse, and _payload_covers is asked about IT. `cached`
    # records only whether a re-fetch is still worth making — a payload this call just downloaded
    # cannot be improved by downloading it again, so that case raises here rather than fetching
    # twice. It is NOT a completeness signal and no mtime enters the decision (P11.79).
    cached = _payload_ok(p, expect)
    served = _get(url, name, expect)
    entries = _entries(served)
    stale = _payload_covers(served, a, month)
    if stale and not cached:
        raise MacroRaise(
            f"treasury_series({month}): the {name} payload FETCHED BY THIS CALL is short for as_of "
            f"{a} ({stale}). It was NOT served: the treasury monthly file GROWS THROUGH THE MONTH, "
            f"so serving it returns a print dated before as_of as though it were the last one at or "
            f"before as_of — in this module's own fixture up to 79bp of risk-free rate into Ke and "
            f"every DCF. There was no cached copy to re-fetch over, so a second download of the "
            f"same bytes would prove nothing. Either treasury.gov has not published through that "
            f"date yet, or the feed is being served from an intermediary cache; state in the memo "
            f"which print date was used and why. Never hand-source around this — report it "
            f"(rule 217b).",
            code="macro.treasury_cache_stale")
    if stale:
        try:
            _download(url, p, expect)
        except RuntimeError as e:
            raise MacroRaise(
                f"treasury_series({month}): the cached {name} is STALE for as_of {a} ({stale}) and "
                f"the re-fetch FAILED ({str(e)[:120]}). It was NOT served: the treasury monthly file "
                f"GROWS THROUGH THE MONTH, so serving it returns a print dated before as_of as though "
                f"it were the last one at or before as_of — in this module's own fixture that is up "
                f"to 79bp of risk-free rate into Ke and every DCF. Restore the fetch and re-run, or "
                f"state in the memo which print date was used and why.",
                code="macro.treasury_cache_stale") from e
        # v66 / P9.9, THE UNCLOSED HALF OF P8.72. The verdict above was computed BEFORE _download
        # and never re-tested afterwards: on a successful re-fetch the code fell straight through
        # to _get, which re-uses the file on the `expect` MARKER alone, so the re-fetched payload
        # was never checked against the deadline that had just been computed for it. The raise
        # fired only when the re-fetch FAILED — meaning that with the network UP the gate's entire
        # effect was to download the same short file and serve it. Measured with ust_202608.xml
        # stopping 2026-08-04 and the fetch returning the same body: treasury_10y('2026-08-28')
        # returned ('2026-08-04', 4.2) with no raise, having first computed the correct verdict and
        # then discarded it. A FIXED row whose defect is still reachable is worse than an OPEN one
        # (P8.75's standard), so the re-fetched file is re-tested and the SAME coded raise fires.
        # v71 / P11.78 passed `mtime_is_evidence=False` here, because the file being tested is the
        # one _download wrote a moment ago and os.replace() stamped with NOW. v74 / P11.79 removed
        # the limb and the parameter instead: disarming it at this site left it armed at the site
        # above, where the NEXT run read the stamp this one left and served the short file with no
        # re-fetch and no raise. The re-test is unchanged in what it does — it asks the same
        # contents question the first call asked, of the bytes that just arrived.
        # v78 / P11.120: it asks it of the bytes that will actually be PARSED — the re-fetched
        # payload is re-read and re-parsed here, where the old code re-tested the file and then
        # fell through to a `x = _get(...)` that read it a second time.
        served = _get(url, name, expect)
        entries = _entries(served)
        still = _payload_covers(served, a, month)
        if still:
            raise MacroRaise(
                f"treasury_series({month}): the cached {name} was STALE for as_of {a} ({stale}), the "
                f"re-fetch SUCCEEDED, and the payload that came back is STILL short ({still}). It was "
                f"NOT served: a truncated series reads exactly like a complete one, so treasury_10y "
                f"would return a print dated before as_of as though it were the last one at or before "
                f"as_of — up to 79bp of risk-free rate into Ke and every DCF. Either treasury.gov has "
                f"not published through that date yet (re-run after it does) or the feed is being "
                f"served from an intermediary cache; state in the memo which print date was used and "
                f"why. Never hand-source around this — report it (rule 217b).",
                code="macro.treasury_cache_stale")
    rows = []
    for ent in entries:
        d = re.search(r'<d:NEW_DATE[^>]*>(.*?)</d:NEW_DATE>', ent)
        v = re.search(r'<d:BC_10YEAR[^>]*>(.*?)</d:BC_10YEAR>', ent)
        if not d or not (v and v.group(1).strip()):
            continue                       # that business day has no 10-year print; drop the DAY, not the alignment
        rows.append((d.group(1)[:10], float(v.group(1))))
    cut = a.isoformat()
    return sorted(r for r in rows if r[0] <= cut)

def treasury_10y(as_of):
    """(date, yield %) — the last daily 10-year CMT print AT OR BEFORE as_of. as_of is REQUIRED.

    v61 / P4.3: this took no argument at all and read dt.date.today() twice (its own month
    fallback and treasury_series's), so a backtest's risk-free rate was the CURRENT 10-year.
    """
    a = _as_of_date(as_of, 'treasury_10y')
    s = treasury_series(a)
    if not s:  # first days of a month (or an as_of before the month's first print): fall back one month
        m = (a.replace(day=1) - dt.timedelta(days=1)).strftime('%Y%m'); s = treasury_series(a, month=m)
    if not s:
        # v66 / P9.17: uncoded, in the input that reprices every scenario.
        raise MacroRaise(f"treasury_10y({a}): no 10-year CMT print at or before {a} in the "
                         f"{a.strftime('%Y%m')} or prior-month feeds. Widen by hand and state the "
                         f"date used — never return an undated or a post-as_of yield.",
                         code="macro.treasury_no_print")
    return s[-1]

def damodaran_erp():
    x = _get("https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm", "damodaran_home.htm",
             expect=r'Damodaran')
    t = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', x)))
    m = re.search(r'Implied ERP on ([A-Z][a-z]+ \d{1,2}, \d{4}) = ?([\d. ]+)% \(Trailing 12 month, with adjusted payout\)', t)
    rf = re.search(r'US treasury rate of ([\d.]+)% used as the riskfree rate', t)
    # v61 / P4.22. This returned date=None, erp=None, rf_used=None on a regex miss and let the
    # caller carry it into the discount rate. An all-None dict is not a reading of the page; it is
    # the absence of one, and it was indistinguishable from a page that genuinely printed no ERP.
    # The ERP/rf PAIRING rule (valuation.md sec.5) needs both halves, so both are required here.
    if not m or not rf:
        # v66 / P9.17: uncoded — a page WORDING change routed as 'unclassified' beside a network
        # outage, and the two need opposite interventions.
        raise MacroRaise(
            f"damodaran_erp: the Stern home page fetched clean but "
            f"{'the implied-ERP line' if not m else 'the riskfree-rate line'} did not match. The page "
            f"was re-fetched and re-checked, so this is a WORDING change, not a cache artefact — "
            f"re-read the page and fix the regex; do not proceed on a None ERP. First 300 chars: {t[:300]!r}",
            code="macro.erp_line_not_matched")
    return dict(date=m.group(1), erp_trailing_adj_payout=float(m.group(2).replace(' ', '')),
                rf_used=float(rf.group(1)),
                raw_line=t[t.find('Implied ERP on'):t.find('Implied ERP on') + 300])

def damodaran_betas(pattern):
    x = _get("https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/Betas.html",
             "damodaran_betas.html", expect=r'Damodaran|[Uu]nlevered [Bb]eta')
    # v26: the page renders "Date of Analysis : Data used is as of January 2026" across tags,
    # so the old tag-anchored regex missed on four consecutive runs. Strip tags, then match.
    _flat = html.unescape(re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', x)))
    vint = re.search(r'[Dd]ata used is as of\s+([A-Z][a-z]+\s+\d{4})', _flat)
    out = []
    first_cells = []
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', x, flags=re.S):
        cells = [re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', c))).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)]
        if not cells:
            continue
        first_cells.append(cells[0])
        if re.search(pattern, cells[0], flags=re.I): out.append(cells[:8])
    # v61 / P4.22: vintage=None with rows=[] was returned NORMALLY, so a 403 page in the cache and
    # a real page with a renamed industry produced the same object — and an undated beta table is
    # unusable anyway (the vintage is what pairs it with the analysis date).
    if not vint:
        # v66 / P9.17: uncoded.
        raise MacroRaise(f"damodaran_betas: no 'Data used is as of <Month Year>' vintage on the page "
                         f"({len(first_cells)} table rows scanned). An UNDATED beta table cannot be "
                         f"paired with the analysis date — fix the vintage regex, do not return None.",
                         code="macro.betas_vintage_missing")
    if not out:
        # v66 / P9.17: uncoded, and distinct from the vintage miss above — a pattern that matches
        # nothing is the CALLER's industry name, a missing vintage is the page.
        raise MacroRaise(f"damodaran_betas: no industry row matched /{pattern}/ across {len(first_cells)} "
                         f"table rows. Example first cells: {first_cells[:6]}. Widen the pattern "
                         f"DELIBERATELY — an empty rows list is not 'no such industry'.",
                         code="macro.betas_industry_unmatched")
    return dict(vintage=vint.group(1).strip(), rows=out)

if __name__ == '__main__':
    import sys
    # v61 / P4.3: the as-of date is STATED, never defaulted. On a live run it is today, written
    # down and printed with the answer; on a backtest it is T0, passed as argv[1].
    _as_of = sys.argv[1] if len(sys.argv) > 1 else dt.date.today().isoformat()
    print('as_of', _as_of); print(treasury_10y(_as_of)); print(damodaran_erp())
    print(damodaran_betas(r'Financial Svcs|Software \(System|Total Market$'))


# ---------------------------------------------------------------- v27: industry betas
_FF_BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"

# v67 / P10.14. French publishes the daily 49-industry file and the daily factor file ONCE A
# MONTH, one to two months behind the last observation in them, so a panel whose last row sits a
# few weeks before as_of is the normal, complete state of the source and must not raise. The
# allowance is stated here rather than buried in a tolerance: 75 days covers a two-month
# publication lag plus the fortnight a box can sit between updates, and nothing more. The defect
# this gate exists for is a zip cached in Jun-2024 answering a 2026 as_of — years short — not one
# six weeks short.
_FF_LAG_DAYS = 75


def ff_industry_beta(industry, years=5, as_of=None, weighting='both'):
    """SECOND industry-beta source: regression beta of a Fama-French 49-industry portfolio.

    `as_of` is REQUIRED and is the ONLY upper bound on the regression window (v67 / P10.14).

    Free, primary, reproducible, and methodologically INDEPENDENT of Damodaran: French
    builds one value-weighted (and one equal-weighted) portfolio per industry from CRSP and
    publishes daily returns back to 1926, so the beta is computed here rather than taken
    from a table. Data updates monthly with a 1-2 month lag -- print the end date.

    `industry` is a French column name: Drugs, MedEq, Hlth, Softw, Hardw, Chips, Telcm,
    Banks, Insur, Rtail, Oil, Util, Autos, Trans, ... (49 in total; see the file header).

    RETURNS dict with value_weighted / equal_weighted, each {beta, r2, n}, plus `end`.

    ** The weighting is the whole point (v27). ** On 2026-08-27 the same industry, same
    window, gave 0.528 value-weighted and 1.129 equal-weighted -- a 0.60 spread that is
    worth ~2 points of Investment Opportunity Score. Damodaran's table is an equal-weighted
    average of individual firm regressions, so it sits near the equal-weighted end by
    construction. For a mega-cap the value-weighted number is the apposite one.
    """
    import statistics as st, zipfile, io
    # v67 / P10.14. THE SECOND DISCOUNT-RATE LEG TOOK NO AS-OF AT ALL. P4.3 made as_of REQUIRED on
    # treasury_10y because "every backtest's discount rate is built from today's 10-year" and
    # stopped there; this function — which sources.COMPOSITES composes beta_industry from, beside
    # damodaran_betas, and which every prose site cites as the second leg — bounded its window at
    # `stop = end or max(vw_d)`: THE LAST DATE IN WHATEVER FRENCH ZIP WAS ON THE BOX. A backtest at
    # T0 therefore regressed the industry beta over data running PAST ITS OWN AS-OF DATE, in the
    # input that reprices every scenario. Measured on synthetic French zips carrying a regime
    # change 0.80 -> 1.60 at 2024-07-01: the old documented call ff_industry_beta('Softw', 5) ended
    # at 20260828 and returned VW beta 1.146 on n=1305, where the as-of-correct call at
    # T0=2024-06-30 ends at 20240628 and returns 0.802 on n=1306 — 0.344 of beta, in a rulebook
    # whose materiality threshold at valuation.md:345 is 0.03. The `end=` parameter that used to sit
    # in this signature is GONE with it: no prose site, no test and no pipeline caller ever passed
    # it, and a second upper bound that is not the analysis date is the leak wearing a keyword.
    # There is exactly one upper bound now and it is T0, stated in writing by the caller.
    if as_of is None:
        raise MacroValueRaise(
            f"ff_industry_beta({industry!r}): as_of is REQUIRED and was not passed. This is the "
            f"SECOND leg of the industry beta (sources.COMPOSITES composes beta_industry from this "
            f"and damodaran_betas), and with no as_of the window ended at the last date in whatever "
            f"Kenneth French zip this box happens to hold — data PAST the as-of date, priced into "
            f"every scenario. Pass T0 (the analysis date): on a live run that is today, written "
            f"down; on a backtest it is the as-of date, and the two must never be confused. Call it "
            f"as macro.ff_industry_beta(name, years, as_of).",
            code="macro.ff_as_of_missing", klass="CALLER")
    a = _as_of_date(as_of, 'ff_industry_beta')
    cut = a.strftime('%Y%m%d')
    # v67 / P10.14, SECOND LIMB. The two zips were cached as ff49.zip / ff_factors.zip, KEYED BY
    # NOTHING and validated on the PK magic alone, where the sibling treasury_series keys its cache
    # ust_{month}.xml. max(vw_d) was therefore a function of when this box last fetched, so the same
    # call at the same as_of returned two different betas on two boxes. The cache is keyed by the
    # as-of MONTH, exactly as the treasury month file is, so a box asking for a new as_of fetches
    # rather than serving a zip that predates it — and the coverage receipt below refuses a keyed
    # file that still cannot reach the as-of date, because a window truncated by the CACHE reads
    # exactly like one truncated by the market.
    # v61 / P4.22: the zip MAGIC is the cache marker — a 403 HTML body cached under ff49.zip
    # used to reach zipfile.ZipFile as a BadZipFile on every later run of this box.
    _stamp = a.strftime('%Y%m')
    ind_zip = _get_path(_FF_BASE + "49_Industry_Portfolios_daily_CSV.zip", f"ff49_{_stamp}.zip", b'PK\x03\x04')
    fac_zip = _get_path(_FF_BASE + "F-F_Research_Data_Factors_daily_CSV.zip", f"ff_factors_{_stamp}.zip", b'PK\x03\x04')
    def _csv(path):
        with zipfile.ZipFile(path) as z:
            return z.read(z.namelist()[0]).decode('latin-1').split('\n')
    fac = {}
    for l in _csv(fac_zip):
        m = re.match(r'^\s*(\d{8}),\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+)\s*$', l)
        if m: fac[m.group(1)] = (float(m.group(2)), float(m.group(5)))   # Mkt-RF, RF
    lines = _csv(ind_zip)
    panels = [i for i, l in enumerate(lines) if l.strip().startswith('Average')]
    def _panel(i):
        hdr = [c.strip() for c in lines[i + 1].split(',')]
        d = {}
        for l in lines[i + 2:]:
            if not re.match(r'^\s*\d{8},', l): break
            p = [c.strip() for c in l.split(',')]
            d[p[0]] = [float(x) for x in p[1:]]
        return hdr, d
    def _beta(hdr, d, start, stop):
        j = hdr.index(industry) - 1
        X, Y = [], []
        for dt_, row in d.items():
            if not (start <= dt_ <= stop) or dt_ not in fac: continue
            r = row[j]
            if r <= -99: continue
            mkt, rf = fac[dt_]; X.append(mkt); Y.append(r - rf)
        mx, my = st.mean(X), st.mean(Y)
        cov = sum((a - mx) * (b - my) for a, b in zip(X, Y)) / (len(X) - 1)
        vx, vy = st.variance(X), st.variance(Y)
        return dict(beta=cov / vx, r2=(cov ** 2) / (vx * vy), n=len(X))
    vw_h, vw_d = _panel(panels[0]); ew_h, ew_d = _panel(panels[1])
    # v67 / P10.14: the window's upper bound is the last observation AT OR BEFORE as_of, never the
    # last observation in the file. `start` is unchanged — `years` back from that bound — so the
    # arithmetic of the window is the arithmetic v27 certified; what changed is which day ends it.
    at_or_before = [d for d in vw_d if d <= cut]
    fac_at_or_before = [d for d in fac if d <= cut]
    if not at_or_before or not fac_at_or_before:
        raise MacroRaise(
            f"ff_industry_beta({industry!r}, as_of={a}): the French "
            f"{'49-industry' if not at_or_before else 'factor'} file on this box carries NO daily "
            f"observation at or before {a} (its panel runs "
            f"{min(vw_d, default='-')}..{max(vw_d, default='-')}). A beta cannot be regressed on a "
            f"window with no data in it, and it must never be regressed on the data AFTER as_of that "
            f"this file does hold. Fetch the zip for this as_of, or state that the industry leg could "
            f"not be built at this date and why.",
            code="macro.ff_no_data_at_as_of")
    stop = max(at_or_before)
    fac_stop = max(fac_at_or_before)
    # v67 / P10.14: the two zips are joined date-by-date in _beta, so a factor file that stops
    # earlier than the industry file silently DROPS the top of the window — the same short-window-
    # wearing-a-full-window's-label failure P8.72 fixed for the treasury month file. Both files are
    # held to the same stated publication lag against as_of, and a file short of it RAISES rather
    # than being regressed on.
    for _what, _last in (('49-industry portfolio', stop), ('research factor', fac_stop)):
        _d = dt.date(int(_last[:4]), int(_last[4:6]), int(_last[6:8]))
        if (a - _d).days > _FF_LAG_DAYS:
            raise MacroRaise(
                f"ff_industry_beta({industry!r}, as_of={a}): the cached French {_what} file stops at "
                f"{_last}, {(a - _d).days} days before as_of, against a stated publication lag of "
                f"{_FF_LAG_DAYS} days. It was NOT regressed on: the window would end {_last} while "
                f"reading as a window ending at as_of, and on a box holding a current zip the same "
                f"call returns a different beta — which is the whole reason this cache is keyed by "
                f"the as-of month. Re-fetch ff49_{_stamp}.zip / ff_factors_{_stamp}.zip, or state in "
                f"the memo which window the industry beta was actually measured over.",
                code="macro.ff_zip_stale_for_as_of")
    start = f"{int(stop[:4]) - years}{stop[4:]}"
    return dict(end=stop, as_of=a.isoformat(), window_years=years, industry=industry,
                value_weighted=_beta(vw_h, vw_d, start, stop),
                equal_weighted=_beta(ew_h, ew_d, start, stop))

# NOT A DISCOUNT-RATE SOURCE (P6.6, v61)
def peer_betas(overviews):
    """RAISES. The peer-set beta leg is DELETED from the discount rate (P6.6, v61).

    It used to be documented here as the "THIRD industry-beta source", returning a peer-set
    median, equal-weighted mean and value-weighted mean off Alpha Vantage COMPANY_OVERVIEW,
    with the instruction to "report all three".

    v64 / P8.75. P6.6 struck this leg from four prose sites — SKILL.md:445, SKILL.md:370,
    valuation.md §5.3b and data-sources.md §8c row 3 — and marked itself FIXED, but the
    function went on shipping with the old docstring, so a leg following the CODE built a
    three-source industry composite where every rule now pins exactly two (`sources.COMPOSITES`
    composes beta_industry from two legs). A third source moves the mean by (c-(a+b)/2)/3:
    0.10 of beta at valuation.md:345's own materiality threshold, in a rulebook that prices
    0.03 of beta as worth pinning. The leg also runs on COMPANY_OVERVIEW, which rule 202 makes
    POST-LOCK, so it was unreachable at the moment the industry composite is built. A FIXED row
    with a live counter-example is worse than an OPEN one, so the counter-example is removed:
    the peer legs are ff_industry_beta() and damodaran_betas(), and this raises if called.

    The function is NOT deleted, deliberately: C11 fails a build on a token that vanishes with
    no deletion marker, and this raise IS the deletion marker, at the site, where a caller
    reaching for the old third source lands on it.
    """
    raise MacroRaise(
        f"macro.peer_betas is DELETED from the discount rate (P6.6, v61; enforced in code v64 / "
        f"P8.75) and was called with {len(overviews) if hasattr(overviews, '__len__') else '?'} "
        f"overview(s). The industry beta has EXACTLY TWO legs — macro.ff_industry_beta (VW and EW) "
        f"and macro.damodaran_betas — exactly as sources.COMPOSITES composes beta_industry; where "
        f"they disagree by more than ~0.3, valuation.md §5.3b's print-all-and-treat-the-range-as-a-"
        f"judgment rule governs, never a third source. COMPANY_OVERVIEW.Beta is POST-LOCK "
        f"corroboration only (rule 202). Peers are retained for the fundamental cross-check "
        f"(research.md §1) — that is a different use and it does not run through here.",
        code="macro.peer_betas_deleted")
