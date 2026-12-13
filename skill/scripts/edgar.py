"""
stock-analysis v16 — EDGAR helpers (certified on the RKT run, 2026-08-25).

Primary-source retrieval without any API connector. Every function downloads to
disk (quiet), parses on disk and returns compact Python objects — never print a
payload. Set the SEC User-Agent once per run:

    from edgar import *
    set_ua("Analyst Name email@example.com")

Functions
    cik_for(ticker)                     -> CIK (int) from the SEC ticker file
    submissions(cik, since=None)        -> list of dicts (form, date, acc, doc, report, items);
                                           pass `since` and it follows the filings.files SHARDS
    filing_files(cik, acc)              -> file names in the filing folder (index.json)
    rfiles(cik, acc, pattern)           -> [(HtmlFileName, LongName)] from FilingSummary.xml
    rfile_rows(cik, acc, rfile)         -> [[label, v1, v2, ...]] with the definition rows stripped
    exhibit_text(cik, acc, pattern)     -> plain text of the first matching exhibit (ex99 / earnings)
    grep_lines(text, pattern, n)        -> matching lines (operating bullets, guidance)
    form4s(cik, since, as_of)           -> classified Section 16 transactions (cause, 10b5-1 flag/adoption)
    sched13(cik, since, as_of)          -> latest 13D/13G per REPORTING PERSON with names / % /
                                           shares / purpose
                                           (v67 / P10.15: `as_of` is REQUIRED — this line read
                                           sched13(cik, since) and the function had NO upper bound at all;
                                           v78 / P11.121: this line said "per filer" and the reduction
                                           keyed on the accession prefix, i.e. the transmitting agent)
    latest_results_8k(cik, start, end)  -> (acc, exhibit_name) of the results 8-K (item 2.02) in a window
All fetches sleep 0.35 s (SEC fair-use). Nothing here is ticker-specific.
"""
import json, re, html, os, time, subprocess, tempfile, datetime as dt

_UA = os.environ.get("SEC_UA", "stock-analysis skill contact@example.com")
# v37 / C1 (entry #13). This defaulted to the absolute path "/home/claude/_edgar" and
# makedirs'd it at IMPORT. On any host where that path is not writable the import raised
# PermissionError, the rule-214 gate's edgar check reported a CONFORMANCE FAIL, and under
# rule 214 a FAIL stops the run -- for a filesystem reason with nothing to do with
# conformance. Found on the owner's own workspace VM, pre-dispatch, before the POOL pair.
_CACHE = os.environ.get("SEC_CACHE") or os.path.join(tempfile.gettempdir(), "stock-analysis-edgar")

# v66 / P9.20. The makedirs above ran AT IMPORT — the half of the v37 fix that was never
# finished, and that macro.py completed for itself under P4.14 by moving its own makedirs into
# _ensure_cache(). So `import edgar` still raised for ANY bad SEC_CACHE, not merely an unwritable
# one (SEC_CACHE=/proc/nope/edgar raises FileNotFoundError), and constants.conformance_report()
# caught that at the import and SKIPPED the two rows that verify the v32 silent-[] fix and the
# P-C14 silent-None fix — a SKIP never sets ok=False, so the gate printed PASS with two
# guarantees unverified. The directory is created at the first FETCH now, where an unwritable
# cache is actionable and legible, and where it cannot take a conformance row down with it.
def _ensure_cache():
    try:
        os.makedirs(_CACHE, exist_ok=True)
    except OSError as e:
        raise RuntimeError(f"edgar: cache directory {_CACHE!r} could not be created "
                           f"({type(e).__name__}: {e}). Set SEC_CACHE to a writable directory and "
                           f"re-run. This is an ENVIRONMENT failure, not a data failure — do not "
                           f"record it as a source outage.") from e

def set_ua(ua):
    global _UA; _UA = ua

# v61 / P4.22. SEC serves its throttle and its "undeclared automated tool" refusals as ordinary
# HTML BODIES, and curl exits 0 on an HTTP error unless --fail is given, so `check=False` meant a
# 403 landed in the cache looking exactly like a filing. _get then re-used any file that merely
# EXISTED and was non-empty, so that one refusal was served for the rest of the run and every run
# after it -- silently, because a parse of an error page returns empty lists, not an exception.
_ERROR_PAGE = re.compile(r'Request Rate Threshold Exceeded'
                         r'|Your Request Originates from an Undeclared Automated Tool'
                         r'|<title>\s*(?:[45]\d\d|Forbidden|Access Denied|Not Found)', re.I)
# The cheap content-type check: EDGAR payloads are typed by the name we cache them under, and an
# HTML refusal in a .json slot is detectable without parsing megabytes.
_SHAPE = {'.json': '{[', '.xml': '<', '.htm': '<', '.html': '<', '.txt': ''}

def _payload_ok(path, expect):
    """Is the CACHED file the document we asked for, or an error page wearing its name?

    `expect` (optional) is a regex the payload must contain — the strongest form of the check.
    Shape and error-page markers apply always, so even _get's two-argument callers are covered.
    """
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return False
    head = open(path, encoding='utf-8', errors='ignore').read(4096)
    lead = head.lstrip('\ufeff \t\r\n')      # a BOM is not whitespace to str.lstrip(); EDGAR emits them
    want = _SHAPE.get(os.path.splitext(path)[1].lower())
    if want and (not lead or lead[0] not in want):
        return False
    if _ERROR_PAGE.search(head):
        return False
    if expect is None:
        return True
    return bool(re.search(expect, open(path, encoding='utf-8', errors='ignore').read()))

def _get(url, name=None, expect=None):
    """curl to disk, return path. Cached by URL, and the CACHE IS VALIDATED before reuse (P4.22)."""
    name = name or re.sub(r'[^A-Za-z0-9._-]', '_', url.split('sec.gov/')[-1])[-150:]
    _ensure_cache()                          # v66 / P9.20: at the first fetch, never at import
    path = os.path.join(_CACHE, name)
    if _payload_ok(path, expect):
        return path
    try:
        subprocess.run(['curl', '-sS', '-L', '--fail', '-H', f'User-Agent: {_UA}', url, '-o', path],
                       check=True)
    except (subprocess.CalledProcessError, OSError) as e:
        if os.path.exists(path):
            os.remove(path)                   # never cache a failure: it is served forever after
        raise RuntimeError(f"edgar: FETCH FAILED for {url} ({type(e).__name__}: {e}). Nothing was "
                           f"cached. Check set_ua() names a real contact (SEC 403s a default UA), "
                           f"then retry — do NOT continue as though the document were empty.") from e
    time.sleep(0.35)
    if not _payload_ok(path, expect):
        peek = open(path, 'rb').read(160)
        os.remove(path)
        raise RuntimeError(f"edgar: {url} returned a payload that is not the document asked for "
                           f"(shape/marker check failed{'' if expect is None else f', expected /{expect}/'}). "
                           f"First bytes: {peek!r}. It was NOT cached, so a retry is a real retry.")
    return path

def _text(path):
    return open(path, encoding='utf-8', errors='ignore').read()

def _date_str(v, fn, what):
    """'YYYY-MM-DD' from a str or a date. Everything here compares filing dates as STRINGS."""
    if isinstance(v, dt.datetime):
        return v.date().isoformat()
    if isinstance(v, dt.date):
        return v.isoformat()
    if isinstance(v, str):
        try:
            return dt.date.fromisoformat(v).isoformat()
        except ValueError:
            pass
    raise ValueError(f"{fn}: {what} must be 'YYYY-MM-DD' or a datetime.date, got {v!r}.")

def _window(since, as_of, fn):
    """v61 / P4.3. `as_of` is REQUIRED on every windowed function in this module.

    form4s, mar_article19 and mar_governance each defaulted their upper bound to
    `dt.date.today().isoformat()`. This skill's stated feature is as-of backtesting ("imagine
    today is [date]"), and a wall-clock upper bound puts filings dated AFTER the as-of date into
    the insider record, the managerial-transaction record and the governance record of a run
    that is supposed to know nothing after T0 — a hindsight leak into scored evidence, produced
    by leaving an argument out. There is no default: a live run passes today, in writing.
    """
    since = _date_str(since, fn, 'since')
    as_of = _date_str(as_of, fn, 'as_of (the analysis date T0 — pass it explicitly, there is no '
                                 'wall-clock default: a backtest that reads the clock leaks the future)')
    if as_of < since:
        raise ValueError(f"{fn}: as_of {as_of} precedes since {since} — the window is empty. "
                         f"Check which of the two the caller meant to move.")
    return since, as_of

def cik_for(ticker):
    p = _get("https://www.sec.gov/files/company_tickers.json", "company_tickers.json")
    d = json.load(open(p))
    for v in d.values():
        if v['ticker'].upper() == ticker.upper():
            return int(v['cik_str'])
    raise KeyError(ticker)

_SUB_COLS = ('form', 'filingDate', 'accessionNumber', 'primaryDocument', 'reportDate', 'items')

def _sub_rows(f, src, cik):
    """One dict per filing from a column-array block — `filings.recent` or a shard file.

    v61 / P4.13. The items column was read as `f.get('items', [''] * n)`. `items` is what
    latest_results_8k tests for '2.02', so on any payload where the column was absent EVERY test
    matched the empty string, no results 8-K was ever found, and the year-1 guidance anchor was
    reported missing rather than the index being reported broken. A missing column now raises.
    The equal-length check is the same class: these are parallel arrays, and a short one would
    misalign form against date exactly as P4.11's zip did in macro.
    """
    missing = [c for c in _SUB_COLS if c not in f]
    if missing:
        raise RuntimeError(f"submissions({cik}): {src} has no {missing} column(s). latest_results_8k "
                           f"tests `'2.02' in items`, so an absent `items` silently finds NO results "
                           f"8-K at all. Re-fetch the submissions JSON; do not default the column.")
    n = len(f['form'])
    bad = {c: len(f[c]) for c in _SUB_COLS if len(f[c]) != n}
    if bad:
        raise RuntimeError(f"submissions({cik}): {src} column lengths {bad} against {n} forms — the "
                           f"parallel arrays are misaligned and every row after the short one would "
                           f"carry another filing's field. Re-fetch.")
    return [dict(form=f['form'][i], date=f['filingDate'][i], acc=f['accessionNumber'][i],
                 doc=f['primaryDocument'][i], report=f['reportDate'][i], items=f['items'][i])
            for i in range(n)]

def submissions(cik, since=None):
    """Returns a LIST of dicts (one per filing), NOT a dict keyed by form.
    Documented v26 after it cost a call on two separate runs.

    `since` (YYYY-MM-DD) is the OLDEST filing date the caller needs, and every windowed caller
    passes it.

    v61 / P4.13. This read `d['filings']['recent']` and nothing else. EDGAR CAPS `recent` at
    ~1000 filings and puts the rest in `filings.files` shards, and 1000 filings is well under a
    year for a heavy Form 4 filer, so form4s(since=...) and sched13(since=...) returned a
    TRUNCATED history presented as a complete one — the insider population, which is scored,
    silently missing its older half with no gap anywhere in the output. With `since`, the shards
    that can hold a filing in the window are followed and merged; anything that stops the window
    being covered RAISES instead of returning the short answer.
    """
    p = _get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json", f"sub_{cik}.json",
             expect=r'"filings"')
    d = json.load(open(p)); filings = d['filings']
    rows = _sub_rows(filings['recent'], 'filings.recent', cik)
    if since is None:
        return rows
    oldest = min((r['date'] for r in rows), default=None)
    if oldest is not None and oldest <= since:
        return rows                          # `recent` already reaches past the window; no shard needed
    shards = filings['files']                # [] when `recent` IS the whole history
    need = [sh for sh in shards if sh['filingTo'] >= since]
    # v66 / P9.15. The window-coverage receipt used to sit BELOW the shard walk and read
    # `unfollowed = [sh['name'] for sh in shards if sh['filingTo'] >= since and sh not in need]` —
    # the `need` comprehension with an extra `sh not in need`, so it was ALWAYS [] and the raise it
    # guarded could never fire. Nothing else checked that the followed shards REACH `since`.
    # Measured on a files[] index whose oldest shard starts in 2025 with the call asking back to
    # 2023-01-01: 2 rows, oldest 2025-02-02, NO RAISE, need=1, unfollowed=[] — and form4s(since=)
    # and sched13(since=) then present a truncated insider/ownership population as a complete one.
    # The real receipt is EDGAR's own index: `recent` plus the shards is the whole history, so the
    # earliest date the index can offer is the earliest filingFrom it declares. If that is after
    # `since`, the requested window CANNOT be covered by any walk of this payload, and the
    # docstring's promise ("anything that stops the window being covered RAISES instead of
    # returning the short answer") is kept here rather than by a comprehension that cannot fire.
    # The limb fires only where `recent` was CAPPED, i.e. where EDGAR sharded the filer: there the
    # shard index is the ONLY statement about what lies behind the cap, and a statement that starts
    # after `since` cannot certify the window. With no shards at all, `recent` IS the whole history
    # and EDGAR is saying so — a light filer is not a truncated one, and refusing there would raise
    # on a complete answer.
    declared = [sh['filingFrom'] for sh in shards] + ([oldest] if oldest is not None else [])
    if not declared:
        raise RuntimeError(f"submissions({cik}, since={since}): the payload carries NO filings at all "
                           f"— neither a `recent` row nor a shard. That is an index failure, not an "
                           f"issuer with no history; re-fetch before reading anything off it.")
    reachable = min(declared)
    if shards and reachable > since:
        raise RuntimeError(
            f"submissions({cik}, since={since}): EDGAR's own index does not reach that far back — "
            f"the earliest filing it declares is {reachable} ({len(shards)} shard(s) plus `recent`, "
            f"whose oldest row is {oldest}). Everything before {reachable} would be MISSING from the "
            f"answer with nothing marking it, and form4s/sched13 would present a truncated Section 16 "
            f"or ownership population as a complete one. Narrow `since` to {reachable} and say in the "
            f"memo that the history was cut there, or verify the issuer's first filing date and state "
            f"it — do not read the short answer as 'nothing was filed'.")
    for sh in need:
        try:
            sd = json.load(open(_get(f"https://data.sec.gov/submissions/{sh['name']}", sh['name'],
                                     expect=r'"form"')))
            srows = _sub_rows(sd, f"shard {sh['name']}", cik)
        except Exception as e:
            raise RuntimeError(
                f"submissions({cik}, since={since}): shard {sh['name']} (covering {sh['filingFrom']}.."
                f"{sh['filingTo']}) could not be read — {type(e).__name__}: {e}. `recent` reaches back "
                f"only to {oldest}, so THE REQUESTED WINDOW CANNOT BE COVERED. Retry, or narrow "
                f"`since` to {oldest} and say in the memo that the history was cut there.") from e
        if len(srows) != sh['filingCount']:
            raise RuntimeError(
                f"submissions({cik}, since={since}): shard {sh['name']} delivered {len(srows)} filings "
                f"against EDGAR's own filingCount {sh['filingCount']} — row-count receipt FAILED, same "
                f"standard as public_px.py's. The window cannot be certified as covered.")
        rows += srows
    rows.sort(key=lambda r: r['date'], reverse=True)
    return rows

def _accdir(cik, acc):
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}"

def filing_files(cik, acc):
    """File names in an accession directory.

    v32 FIX (certified 2026-08-27, BSX route-(c) run): index.json LAGS for very recent accessions and
    returned [] for the two newest BSX 8-Ks — the Q2'26 earnings release and the cyber 8-K. exhibit_text()
    then returned an empty string rather than raising, which would have silently dropped the current-year
    guidance, i.e. the year-1 anchor of the whole valuation, with no error anywhere. This is the
    "returns something page-shaped with no data in it" failure mode, occurring inside a certified script.

    Now: index.json first, -index.htm regex as fallback, and RAISE on empty. Never return [] quietly.
    """
    # v66 / P9.25. Both fetch/parse steps here were wrapped in a bare `except Exception: names =
    # []`, which re-labelled a FETCH REFUSAL as an empty filing: _get's carefully worded raise
    # ("Check set_ua() names a real contact — SEC 403s a default UA") was discarded, un-chained,
    # and replaced with a different diagnosis — "BOTH index.json and -index.htm returned nothing".
    # The operator was told the folder was empty when SEC had refused the request, so the P4.22
    # remediation instruction never reached them, and a 403 on index.json alone could be masked by
    # a partial -index.htm parse. A REFUSAL and an EMPTY INDEX are now different things: the v32
    # silent-[] case (index.json fetches clean and lists only wrappers) still falls through to the
    # -index.htm route, and a refusal is carried, named and chained.
    refusal = shape = None
    try:
        p = _get(_accdir(cik, acc) + "/index.json", f"idx_{acc}.json")
        # v67 / P10.17, FIRST LIMB. This route preserved EDGAR's ARRAY ORDER while the -index.htm
        # fallback thirty lines below returns sorted({...}), so ONE accession came back in two
        # different orders depending on which route answered — and exhibit_text's sort key ties for
        # the near-universal ex99-1.htm / ex99-2.htm pair (both contain '99', both length 10) and
        # fell through to exactly that insertion order. Measured on one 8-K whose ex99-1.htm carries
        # "FY2026 guidance: EPS $4.10-$4.20" and whose ex99-2.htm carries "Supplemental slides. No
        # guidance in this exhibit": the two index routes really do produce the two orders, and the
        # year-1 guidance anchor was the press release or the slides according to whether index.json
        # had lagged — the v32 condition this function is documented as fixing, "confirmed twice" on
        # BSX. The two routes return the same order for the same accession now. This is determinism
        # only: WHICH exhibit is the anchor is a content decision and _pick_exhibit refuses to make
        # it positionally.
        names = sorted(i['name'] for i in json.load(open(p))['directory']['item'])
    except RuntimeError as e:
        refusal = e            # the fetch itself was refused/failed — NOT an empty filing
        names = []
    except (KeyError, TypeError, ValueError) as e:
        shape = e              # index.json landed but is not the shape this parse assumes
        names = []
    # index.json can return ONLY index/wrapper entries for some 8-Ks (BSX, confirmed twice) — that is the
    # silent-empty case, and it does not look empty. Treat "no real document" as empty and fall through.
    def _real(n):
        return not (n.startswith(acc) or n.lower().endswith((".zip", ".xsd")) or "-index" in n.lower())
    if not any(_real(n) for n in names):
        names = []
    if not names:
        # -index.htm carries the real document table even when index.json lags. Take basenames of every
        # href inside THIS accession's own directory; the wrapper/nav links point elsewhere and drop out.
        try:
            p = _get(_accdir(cik, acc) + "/" + acc + "-index.htm", f"idxhtm_{acc}.htm")
            d = "/Archives" + _accdir(cik, acc).split("/Archives")[1]
            names = sorted({h.rsplit("/", 1)[1]
                            for h in re.findall(r'href="(/Archives[^"]+)"', _text(p), flags=re.I)
                            if h.startswith(d + "/") and not h.rsplit("/", 1)[1].startswith(acc)})
        except RuntimeError as e:
            raise RuntimeError(
                f"filing_files({cik}, {acc}): the -index.htm FETCH WAS REFUSED OR FAILED "
                f"({type(e).__name__}: {e}). The filing is NOT known to be empty"
                f"{'' if refusal is None else f'; index.json before it: {type(refusal).__name__}: {refusal}'}"
                f". Fix the fetch — do NOT proceed as though the folder had no documents, which is "
                f"how the year-1 guidance anchor gets dropped in silence.") from e
        except (OSError, ValueError) as e:
            raise RuntimeError(
                f"filing_files({cik}, {acc}): -index.htm landed but could not be read "
                f"({type(e).__name__}: {e}). That is not an empty filing either.") from e
    # v66 / P9.25: a REFUSAL of index.json is reported even when -index.htm did produce a list —
    # the swallow used to let a 403 be masked by a partial fallback parse, so the operator learned
    # nothing about a throttle that is about to refuse the document fetches too, and could not tell
    # a complete file list from a partial one. A clean index.json that merely LAGS (the v32 case,
    # BSX, confirmed twice) is not a refusal and still falls through to -index.htm in silence.
    if refusal is not None:
        raise RuntimeError(
            f"filing_files({cik}, {acc}): index.json WAS REFUSED OR FAILED ({type(refusal).__name__}: "
            f"{refusal}). {len(names)} name(s) were recovered from -index.htm, but a file list built "
            f"while SEC is refusing requests cannot be certified complete and the document fetches "
            f"that follow will hit the same refusal. Act on the refusal above — a default User-Agent "
            f"is 403'd by SEC, so set_ua() must name a real contact — then retry. Do NOT proceed as "
            f"though this were the filing's contents.") from refusal
    if not names:
        raise RuntimeError(f"filing_files({cik}, {acc}): BOTH index.json and -index.htm returned nothing"
                           f"{'' if shape is None else f' (index.json was not the expected shape: {type(shape).__name__}: {shape})'}"
                           f". Do NOT proceed as though the filing were empty — this silently drops guidance.")
    return names

def rfiles(cik, acc, pattern=None):
    """[(HtmlFileName, LongName)] from FilingSummary.xml. RAISES on empty — never [] quietly.

    v78 / P11.122. This returned [] on a FilingSummary that fetched clean and matched nothing,
    which is indistinguishable from an empty render, and it did so in a pinned provider: the
    discrete quarterly cash flow comes by year-to-date subtraction from these renders and the IFRS
    capex fallback (data-sources.md:510) is REQUIRED to name the route it used, so an empty list
    here reads downstream as "this filing has no cash-flow render" and the route is named for a
    document nobody read. It violated the doctrine stated one screen above it in this same file,
    at filing_files: index first, the regex as fallback, and RAISE on empty; never return [] quietly.
    That doctrine was verified by the conformance report for the sibling and for the sibling only,
    and both of these functions carried ZERO assertions across all eleven suites.
    """
    p = _get(_accdir(cik, acc) + "/FilingSummary.xml", f"fs_{acc}.xml")
    x = _text(p); out = []
    seen = []
    for rp in re.findall(r'<Report[^>]*>.*?</Report>', x, flags=re.S):
        ln = re.search(r'<LongName>(.*?)</LongName>', rp); hf = re.search(r'<HtmlFileName>(.*?)</HtmlFileName>', rp)
        if ln:
            seen.append(html.unescape(ln.group(1)))
        if ln and hf and (pattern is None or re.search(pattern, ln.group(1), flags=re.I)):
            out.append((hf.group(1), html.unescape(ln.group(1))))
    # v78 / P11.122. The two empty cases are named apart, as damodaran_betas names its vintage miss
    # apart from its pattern miss: a summary carrying NO named report at all is the document or the
    # fetch, and a summary full of reports where the CALLER's pattern matched none is the pattern.
    if not out:
        raise RuntimeError(
            f"rfiles({cik}, {acc}, {pattern!r}): FilingSummary.xml landed clean and "
            + (f"carries NO <Report> with a <LongName> at all ({len(x)} bytes read)."
               if not seen else
               f"none of its {len(seen)} named reports matched the pattern. First names seen: "
               f"{seen[:8]}.")
            + f" This used to return [] — indistinguishable from an empty render — into the route "
              f"that builds discrete quarters by YTD subtraction and the IFRS capex fallback, both "
              f"CORE E and Q inputs. Widen the pattern DELIBERATELY, or read the filing by hand and "
              f"record which render was used; an empty list is not 'this filing has no such report'.")
    return out

def rfile_rows(cik, acc, rfile):
    """Rows of an R-file render: [label, values...]. Stops at the first definition block ('X' rows).

    RAISES on empty (v78 / P11.122) — see rfiles above for why an empty list here is not data.
    """
    p = _get(_accdir(cik, acc) + f"/{rfile}", f"{acc}_{rfile}")
    x = _text(p); rows = []
    trs = re.findall(r'<tr[^>]*>(.*?)</tr>', x, flags=re.S)
    for r in trs:
        cells = [html.unescape(re.sub('<[^>]+>', '', c)).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)]
        if not cells: continue
        if cells[0] in ('X', '') and len(cells) == 1: break
        if cells[0].startswith('Definition') or cells[0].startswith('+ Details') or cells[0].startswith('Name:'): break
        rows.append([re.sub(r'\s+', ' ', c) for c in cells])
    # v78 / P11.122. A NAMED R-file that renders no data row returned [], and the caller subtracting
    # year-to-date columns to get a discrete quarter cannot tell that from a render with no numbers
    # in it — it just produces no quarter, silently. The number of <tr> blocks actually seen is in
    # the message, because "the file has no rows" and "every row was a definition row" are
    # different documents and want different actions.
    if not rows:
        raise RuntimeError(
            f"rfile_rows({cik}, {acc}, {rfile!r}): the R-file landed clean and yielded NO data row "
            f"({len(trs)} <tr> block(s) seen, {len(x)} bytes read) — the render is empty, or every "
            f"row before the first definition block was one. This used to return [] into the YTD "
            f"subtraction that builds discrete quarterly cash flow, a CORE E and Q input, where an "
            f"empty list reads as a quarter with no data rather than as a render nobody could parse. "
            f"Name the R-file from rfiles() and read it, or record the quarter by hand.")
    return rows

def _EXHIBIT_RANK(f):
    """The ranking exhibit_text has always applied: an `ex99` name first, then the shortest."""
    return ('99' not in f), len(f)


def _pick_exhibit(files, acc, fn, pattern):
    """The ONE exhibit `pattern` names, or a RAISE saying the choice would have been positional.

    v67 / P10.17, SECOND LIMB. WHICH EXHIBIT BECAME THE YEAR-1 GUIDANCE ANCHOR WAS DECIDED BY LIST
    POSITION. latest_results_8k took files[0] from an UNSORTED filter, and exhibit_text sorted by
    (('99' not in f), len(f)) — a key that TIES for the near-universal ex99-1.htm / ex99-2.htm pair,
    both carrying '99', both of length 10 — and then took the first of the tied group, i.e. whatever
    the index route had put there. Measured on one 8-K where ex99-1.htm carries "FY2026 guidance:
    EPS $4.10-$4.20" and ex99-2.htm carries "Supplemental slides. No guidance in this exhibit": the
    order ['ex99-1.htm','ex99-2.htm'] read the guidance and ['ex99-2.htm','ex99-1.htm'] read "No
    guidance in this exhibit", off the same filing.

    The order limb is fixed in filing_files. This limb is NOT an ordering problem: the press release
    and the supplemental slide deck are a REAL CONTENT DECISION and no rule in this corpus pins one
    filename over the other — the exhibit NUMBER is not reliably in the name (JNJ files its EX-99.1
    as `a2026q2exhibit991.htm`; POOL files `pool-qNyyyyxer.htm`), which is why pipeline/primitives.py
    ranks on the DECLARED type from the filing index instead. Inventing a precedence here and
    calling it a fix would swap one unverified assumption for another, so where the stated key does
    not separate the candidates this REFUSES and names them, per rule 221: the search SELECTS (the
    caller's pattern), the document VERIFIES.
    """
    ranked = sorted(files, key=lambda f: (_EXHIBIT_RANK(f), f))
    tied = [f for f in ranked if _EXHIBIT_RANK(f) == _EXHIBIT_RANK(ranked[0])]
    if len(tied) > 1:
        raise RuntimeError(
            f"{fn}: /{pattern}/ matched {len(files)} .htm file(s) in {acc} and {len(tied)} of them "
            f"are TIED at the top of the ranking, so the choice between them would be decided by "
            f"list position, not by a rule: {tied}. That choice is "
            f"the year-1 guidance anchor (P4.20) — on one measured 8-K ex99-1.htm carried the FY "
            f"guidance and ex99-2.htm carried supplemental slides saying there was no guidance in "
            f"it, and the two index routes served the two orders for the same accession. Name the "
            f"exhibit you mean with a narrower `pattern` (e.g. r'ex[-_]?99[-_]?1') and say in the "
            f"memo which exhibit the guidance was read from, or use pipeline.primitives' results "
            f"exhibit selection, which ranks on the DECLARED exhibit type in the filing index rather "
            f"than on the filename. Never take the first of a tie.")
    return ranked[0]


def _html_to_text(x):
    t = re.sub(r'<style.*?</style>', '', x, flags=re.S); t = re.sub(r'<br\s*/?>', '\n', t)
    t = re.sub(r'</(p|div|tr|li|h\d)>', '\n', t); t = re.sub(r'</t[dh]>', ' | ', t)
    t = re.sub('<[^>]+>', '', t); t = html.unescape(t)
    t = re.sub(r'[ \t\xa0]+', ' ', t); t = re.sub(r'\n\s*\n+', '\n', t)
    return t

def exhibit_text(cik, acc, pattern=r'ex[-_]?99|earnings|release|xer'):
    """Text of a filing's press-release exhibit.

    v37 / C14 (entry #13). This returned None on a non-match, which is the silent-failure
    class rule 214 exists for: None is indistinguishable from "the exhibit had no text", and
    a caller that widens the pattern to `\.htm` gets R1.htm cover XBRL, which READS like a
    document. It now RAISES and names what it saw, exactly as filing_files() was made to
    raise on empty in v32. `xer` is added to the default pattern -- POOL names its releases
    `pool-qNyyyyxer.htm` and the old default missed every one of them.
    """
    every = filing_files(cik, acc)
    files = [f for f in every if f.endswith('.htm') and re.search(pattern, f, flags=re.I)]
    if not files:
        raise RuntimeError(
            f"exhibit_text: no .htm matched /{pattern}/ in {acc}. Files present: "
            f"{[f for f in every if f.endswith('.htm')][:12]}. Widen the pattern DELIBERATELY "
            f"-- never to a bare r'\\.htm', which matches R1.htm cover XBRL.")
    # v67 / P10.17: `files.sort(key=lambda f: (('99' not in f), len(f)))` followed by files[0] took
    # the first of a TIE — ex99-1.htm and ex99-2.htm score identically on that key — so the exhibit
    # was chosen by insertion order. The ranking is unchanged; what changed is that a tie is refused
    # rather than resolved by position. See _pick_exhibit.
    pick = _pick_exhibit(files, acc, 'exhibit_text', pattern)
    p = _get(_accdir(cik, acc) + f"/{pick}", f"{acc}_{pick}")
    return _html_to_text(_text(p))

def grep_lines(text, pattern, n=20, width=400):
    out = []
    for l in text.split('\n'):
        if re.search(pattern, l, flags=re.I):
            out.append(l.strip()[:width])
            if len(out) >= n: break
    return out

def latest_results_8k(cik, start, end):
    """Returns a TUPLE (accession, exhibit_filename) — not a bare accession. Unwrap before use.

    v61 / P4.20. This returned the silent-None pair that v37/C14 removed from its sibling
    exhibit_text(): `(None, None)` when no item-2.02 8-K sat in the window, and `('A', None)`
    when the 8-K was found but no exhibit matched. THIS IS THE FUNCTION THAT LOCATES THE YEAR-1
    GUIDANCE ANCHOR, so a None here does not stop anything — it produces a run whose anchor was
    never found, and `(acc, None)` is worse still because it looks like a successful location.
    It now raises and names the window and the forms it saw, exactly as C14 made exhibit_text
    raise and name the files it saw.

    v64 / P8.74. This was the one windowed function in the module that never put its window
    through _date_str/_window — form4s, mar_article19, mar_governance and sched13 all do — and
    everything here compares filing dates as STRINGS. So `start='2026-6-1'` excluded every filing
    in the window by lexicographic order ('2026-06-10' < '2026-6-1') and the function raised
    "NO item-2.02 8-K between 2026-6-1 and 2026-06-30" over an 8-K that was sitting in the list,
    with its own evidence line "8-Ks seen in that window: []" empty, so nothing in the message
    contradicted it — a FALSE raise wearing the shape of a true one. A datetime.date raised a
    bare TypeError from the `<=` with no .code, which interventions.Handler cannot route (the
    P7.6 class). This is NOT P4.20 at the same site: P4.20 removed the silent (None, None) and
    is untouched here; this defect is the un-normalised window feeding it.
    """
    start, end = _window(start, end, 'latest_results_8k')
    seen = []
    hits = []
    for s in submissions(cik, since=start):
        if not (start <= s['date'] <= end):
            continue
        if s['form'].startswith('8-K'):
            seen.append((s['date'], s['form'], s['items'] or '-'))   # amendments listed, never matched
        if s['form'] == '8-K':
            if '2.02' in (s['items'] or ''):
                hits.append(s)
    # v66 / P9.24. This returned the FIRST item-2.02 match it walked — i.e. it was not a max. That
    # is correct only if submissions() returns newest-first, which only ONE of its two return paths
    # guarantees: the shard path sorts reverse=True, the early return (where `recent` already
    # reaches past `since`) hands back the payload's own order untouched. Measured with `recent` in
    # ascending order and two item-2.02 8-Ks in the window: the function returned the 2026-06-02
    # filing when the latest in the window was 2026-06-20 — the PRIOR QUARTER's release standing as
    # the year-1 guidance anchor (P4.20) for the whole valuation, and nothing anywhere saying so.
    # A function named `latest` now TAKES A MAX over its own candidates instead of trusting an
    # undocumented vendor guarantee about filings.recent ordering.
    if hits:
        s = max(hits, key=lambda r: (r['date'], r['acc']))
        every = filing_files(cik, s['acc'])
        files = [f for f in every if f.endswith('.htm') and re.search(r'ex[-_]?99|earnings|release', f, flags=re.I)]
        if not files:
            raise RuntimeError(
                f"latest_results_8k: the item-2.02 8-K {s['acc']} ({s['date']}) carries no "
                f".htm matching /ex99|earnings|release/. Files present: "
                f"{[f for f in every if f.endswith('.htm')][:12]}. Returning (acc, None) here "
                f"used to look like a successful location of the year-1 guidance anchor.")
        # v67 / P10.17: this returned files[0] of an UNSORTED filter, so THE FUNCTION THAT LOCATES
        # THE YEAR-1 GUIDANCE ANCHOR picked its exhibit by list position — not even by the ranking
        # its sibling exhibit_text applies. It goes through the one ranking now, and a tie at the top
        # (the ex99-1 / ex99-2 pair) is refused and named instead of resolved by position.
        return s['acc'], _pick_exhibit(files, s['acc'], 'latest_results_8k', r'ex[-_]?99|earnings|release')
    raise RuntimeError(f"latest_results_8k: NO item-2.02 8-K between {start} and {end} for CIK {cik}. "
                       f"8-Ks seen in that window (date, form, items): {seen[:12]}. Widen the window, or "
                       f"state that the guidance anchor could not be located and why — never proceed "
                       f"on a (None, None) that reads like an absence of guidance.")

# ------------------------------------------- Foreign private issuers: MAR Article 19 (v26)

_MAR_FIELDS = [
    ('name',     r'Associated Person\s+(.*?)\s+2 Reason'),
    ('position', r'Position/status\s+(.*?)\s+b\) Initial'),
    ('nature',   r'Nature of the transaction\s+(.*?)\s+c\) Price'),
    ('pricevol', r'c\) Price\(s\) and volume\(s\)\s*(.*?)\s*d\) Aggregated'),
    ('agg',      r'Aggregated (?:information|volume).{0,40}?Price\s*(.*?)\s*e\) Date'),
    ('date',     r'Date of the transaction\s+(.*?)\s+f\) Place'),
]

def mar_article19(cik, since, as_of, title=r'[Tt]rading in .{0,40}shares'):
    """Managerial transactions for a FOREIGN PRIVATE ISSUER, from the 6-K stream.

    An FPI files no Section 16 Form 4s. That is NOT an evidence gap: EU issuers disclose
    every managerial transaction under Article 19 of MAR 596/2014 and furnish it on 6-K,
    at full transaction level. Certified on NVO 2026-08-27: 75 6-Ks fetched, 9 matched,
    36 transactions parsed in ~40 s.

    Returns one dict per transaction: filing_date, name, position, nature, pricevol, agg, date, acc.
    `nature` is prose written by the issuer, so tax-cover, award-vesting, gift and
    discretionary sales identify themselves without footnote inference — read it, do not
    classify from the numbers.
    """
    # v61 / P4.3: `until` defaulted to dt.date.today(), so an FPI backtest read managerial
    # transactions disclosed AFTER T0. `as_of` is required; see _window().
    since, as_of = _window(since, as_of, 'mar_article19')
    out = []
    for s in submissions(cik, since=since):
        if s['form'] != '6-K' or not (since <= s['date'] <= as_of):
            continue
        url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{s['acc'].replace('-','')}/{s['doc']}"
        # v61 / P4.22: this was wrapped in `except Exception: continue`, which turns a throttled or
        # failed fetch into a 6-K that simply "had no managerial transactions". The filing count in
        # the certified NVO sweep (75 fetched, 9 matched) is the only thing that would have shown it,
        # and nothing checks that count. A fetch failure is now the exception _get raises.
        raw = _text(_get(url, f"6k_{s['acc']}.htm"))
        txt = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', raw)))
        if not re.search(title, txt):
            continue
        for part in re.split(r'1 Details of the person discharging managerial responsibilities', txt)[1:]:
            rec = dict(filing_date=s['date'], acc=s['acc'])
            for key, pat in _MAR_FIELDS:
                m = re.search(pat, part)
                rec[key] = m.group(1).strip() if m else None
            # v66 / P9.22. The record was appended UNCONDITIONALLY, so a 6-K that matched `title`
            # but whose table the issuer had reformatted yielded a "managerial transaction" with no
            # name, no date and no volume — {'name': None, 'position': None, 'nature': None,
            # 'pricevol': None, 'agg': None, 'date': None} — counted in the list and in the count.
            # For a foreign private issuer this list IS the insider record and the count is the only
            # visible receipt, so unparsed blocks INFLATED it. P4.22 fixed the `except Exception:
            # continue` at this site and left the all-None record standing; its all-None limb was
            # closed in macro.damodaran_erp and not here. An all-None record is not a reading of the
            # block, it is the absence of one, and it now RAISES with the text to read by hand.
            if rec['name'] is None or rec['date'] is None:
                got = [k for k, v in rec.items() if k not in ('filing_date', 'acc') and v is not None]
                raise RuntimeError(
                    f"mar_article19: 6-K {s['acc']} filed {s['date']} matched /{title}/ but its "
                    f"Article 19 block did not parse — no "
                    f"{'name' if rec['name'] is None else 'transaction date'}"
                    f"{f' (fields that did match: {got})' if got else ' (NOTHING matched)'}. The "
                    f"issuer has reformatted the table, or this is a different disclosure. Read the "
                    f"block by hand and record it, or fix _MAR_FIELDS — an all-None transaction "
                    f"used to be appended here and it INFLATES the only count anyone can see. "
                    f"Block starts: {part[:200]!r}")
            out.append(rec)
    return out

def mar_governance(cik, since, as_of,
                   title=r'[Ee]xtraordinary [Gg]eneral [Mm]eeting|[Aa]nnual [Gg]eneral [Mm]eeting|[Bb]oard of [Dd]irectors'):
    """The same 6-K stream carries the governance record — general-meeting notices and
    resolutions, board changes, remuneration reports. For a controlled issuer this is
    usually more consequential than the transactions. Returns (date, acc, doc, first 400 chars)."""
    # v61 / P4.3 + P4.22: same two defects as mar_article19 — a wall-clock upper bound, and a
    # bare `except Exception: continue` that made a failed fetch indistinguishable from a 6-K
    # carrying no governance item.
    since, as_of = _window(since, as_of, 'mar_governance')
    out = []
    for s in submissions(cik, since=since):
        if s['form'] != '6-K' or not (since <= s['date'] <= as_of):
            continue
        url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{s['acc'].replace('-','')}/{s['doc']}"
        raw = _text(_get(url, f"6k_{s['acc']}.htm"))
        txt = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', raw)))
        if re.search(title, txt):
            i = txt.find('Form 40-F')
            out.append((s['date'], s['acc'], s['doc'], txt[i:i + 400] if i > 0 else txt[:400]))
    return out

# ------------------------------------------------------------------ Form 4
_CAUSE = {'F': 'tax withholding on vesting (mechanical)', 'A': 'award/grant (mechanical)', 'M': 'option/RSU conversion (mechanical)',
          'G': 'gift/transfer', 'P': 'OPEN-MARKET PURCHASE (scored)', 'S': 'sale', 'D': 'disposition to issuer', 'C': 'conversion', 'J': 'other (read footnote)'}

_ADOPT = r'10b5-1[^.]*?(?:adopted|entered into)[^.]*?on ([A-Z][a-z]+ \d{1,2}, \d{4}|\d{1,2}/\d{1,2}/\d{4})'

def form4s(cik, since, as_of):
    """Every Form 4 filed in [since, as_of] (YYYY-MM-DD): one dict per non-derivative transaction
    with cause resolved. 10b5-1: the XML flag aff10b5One PER TRANSACTION, plus the footnote regex
    for the adoption date. Never infer a plan from cadence. `as_of` is REQUIRED (v61 / P4.3)."""
    since, as_of = _window(since, as_of, 'form4s')
    out = []
    for s in submissions(cik, since=since):
        if s['form'] != '4' or not (since <= s['date'] <= as_of): continue
        files = [f for f in filing_files(cik, s['acc']) if f.endswith('.xml') and 'form4' in f.lower() or f.endswith('.xml') and 'primary' in f.lower()]
        every = None
        if not files:
            every = filing_files(cik, s['acc'])
            files = [f for f in every if f.endswith('.xml')]
        if not files:
            # v61 / P4.22 (same class as sched13's): `continue` DROPPED the filing, so the Section 16
            # population silently lost a member and form4_summary's distinct counts — which are scored
            # — were computed on an incomplete set with nothing saying so.
            raise RuntimeError(f"form4s: Form 4 {s['acc']} filed {s['date']} carries no .xml document "
                               f"(files: {every[:12]}). Read it by hand "
                               f"and record it, or narrow the window — it must not vanish silently.")
        x = _text(_get(_accdir(cik, s['acc']) + f"/{files[0]}", f"{s['acc']}_{files[0]}",
                       expect=r'<ownershipDocument|<rptOwnerName'))
        # v61 / P4.25. `name = (re.search(...) or [None, '?'])[1]` collapsed EVERY insider on a
        # filing whose owner-name regex missed to the single string '?', so form4_summary's
        # distinct_buyers / distinct_sellers — a SCORED quantity — read 1 no matter how many
        # people transacted, and read it confidently.
        # v78 / P11.123. THIS WAS `re.search`, ONE MATCH, AND THE FIRST NAME WAS STAMPED ON EVERY
        # TRANSACTION IN THE FILING WHILE THE OTHER REPORTING OWNERS WERE DISCARDED. A joint Form 4
        # — a director and their family trust, two co-filing funds, an officer and their LLC — is
        # ordinary, and on a two-owner filing both transactions came back under the first owner,
        # the second owner appeared NOWHERE in the return, and form4_summary read one distinct
        # seller where the document declares two reporting persons. That is the harm P4.25 names,
        # understating the scored distinct counts, at the sibling case P4.25 did not touch: P4.25
        # covers the pattern MISSING and collapsing to a placeholder '?', this is the pattern
        # MATCHING and the rest being discarded. Every Form 4 fixture in the corpus built a single
        # reporting-owner block, so the joint shape was unconstructed.
        # WHAT IS AND IS NOT DECIDED HERE: the full declared population is carried on the row as
        # `owners`, so it is visible and countable. Whether a director and their own trust are ONE
        # seller or TWO is a rulebook question reserved to the owner, so the counting rule in
        # form4_summary is untouched and `owner` still carries the first declared reporting person
        # exactly as before — the row states who else is on the filing rather than asserting a
        # merge or a split nobody has ruled on.
        owners = [html.unescape(n) for n in re.findall(r'<rptOwnerName>(.*?)</rptOwnerName>', x)]
        if not owners:
            raise RuntimeError(f"form4s: no <rptOwnerName> in {s['acc']} ({files[0]}, filed {s['date']}). "
                               f"This used to become the owner '?', which merges every unnamed insider "
                               f"into one and understates distinct_buyers/distinct_sellers.")
        name = owners[0]
        # v78 / P11.123: the officer title and the director flag are read DOCUMENT-WIDE and stamped
        # on every row, which on a joint filing attributes one person's title to another's
        # transactions. That is left as it stands and is NOT repaired here: mapping a title to the
        # owner it belongs to means parsing each <reportingOwner> block and deciding which owner a
        # transaction belongs to, and WHICH OWNER TRANSACTED is exactly the question the SEC schema
        # does not answer on a joint filing. The row now says how many people the title could
        # belong to; it does not guess. Registered rather than guessed at.
        title = ', '.join(re.findall(r'<officerTitle>(.*?)</officerTitle>', x)) or ('director' if '<isDirector>1' in x or '<isDirector>true' in x else '')
        # v61 / P4.12. The 10b5-1 flag was ONE re.search over the whole document, stamped on every
        # transaction in it — on a Form 4 carrying two sales with aff10b5One 1 and 0, both came back
        # plan=True and both inherited the same footnote adoption date. Planned-vs-discretionary is
        # the scored distinction in the insider section (scoring.md sec.6), so this converted a
        # discretionary CEO sale into a plan sale with a fabricated adoption date. g() was already
        # scoped to the transaction block `t`; the flag is now read there, and the adoption date is
        # taken from the footnotes THAT TRANSACTION references (falling back to the document only
        # when the whole filing carries exactly one adoption date, i.e. when it cannot be ambiguous).
        fnmap = {i: html.unescape(re.sub(r'\s+', ' ', n))
                 for i, n in re.findall(r'<footnote id="([^"]*)">(.*?)</footnote>', x, flags=re.S)}
        doc_adopt = sorted(set(re.findall(_ADOPT, ' '.join(fnmap.values()))))
        for t in re.findall(r'<nonDerivativeTransaction>(.*?)</nonDerivativeTransaction>', x, flags=re.S):
            # v66 / P9.21. g() returned '' for EVERY missing element, so a transaction block whose
            # transactionCode, transactionShares or transactionPricePerShare did not match was
            # published as a complete record carrying those fields as empty strings — {'owner':
            # 'DOE JANE', 'code': '', 'ad': 'D', 'shares': '', 'price': ''}. It counted in len(txs)
            # and landed in NO form4_summary bucket (buyer, seller, withholding and planned all
            # miss it), so the Section 16 population was silently short a member — the harm P4.25
            # fixed for the OWNER NAME, at the sibling fields P4.25 did not touch. ABSENT is now
            # None and distinguishable from a stated empty value; the fields the population is
            # counted on are REQUIRED below, and the ones that are legitimately absent (a price on
            # a gift or an award) stay None and say so rather than reading as an empty string.
            def g(tag):
                m = re.search(rf'<{tag}>\s*<value>(.*?)</value>', t, flags=re.S) or re.search(rf'<{tag}>(.*?)</{tag}>', t, flags=re.S)
                return re.sub('<[^>]+>', '', m.group(1)).strip() if m else None

            def need(tag):
                v = g(tag)
                if v is None or v == '':
                    raise RuntimeError(
                        f"form4s: transaction block in {s['acc']} ({files[0]}, filed {s['date']}, "
                        f"owner {name!r}) has no <{tag}>. This used to be published as an empty "
                        f"string on an otherwise complete row: it counts in len(txs) and appears in "
                        f"NO form4_summary bucket, so the scored Section 16 population is short a "
                        f"member with nothing saying so. Read the filing and record the transaction "
                        f"by hand, or narrow the window — it must not vanish silently. Block starts: "
                        f"{t[:200]!r}")
                return v
            code = need('transactionCode'); ad = g('transactionAcquiredDisposedCode')
            # v66 / P9.12. `plan = g('aff10b5One').strip().lower() in ('1','true')` read the ABSENT
            # element as a stated NO: aff10b5One is OPTIONAL in the SEC ownership schema and many
            # filers disclose the plan in a footnote only. Measured on one Form 4, code S, no
            # aff10b5One element, footnote "Shares sold pursuant to a Rule 10b5-1 trading plan.":
            # the row published plan=False, cause='discretionary sale' and form4_summary reported
            # planned=0 — an absence asserted as a negative, on the scored planned-versus-
            # discretionary distinction (scoring.md section 6). P4.12 moved the flag read INTO the
            # transaction block but left the absent case indistinguishable from a stated 0, and its
            # fixture always writes the element. plan is None when the filing does not state it.
            _aff = g('aff10b5One')
            plan = None if _aff is None or _aff == '' else _aff.strip().lower() in ('1', 'true')
            own_fn = ' '.join(fnmap[i] for i in re.findall(r'<footnoteId id="([^"]+)"', t) if i in fnmap)
            own_adopt = sorted(set(re.findall(_ADOPT, own_fn)))
            adopted = (own_adopt[0] if len(own_adopt) == 1 else
                       (doc_adopt[0] if not own_adopt and len(doc_adopt) == 1 else None))
            # v66 / P9.21: `_CAUSE.get(code, code)` handed an unrecognised code back as its own
            # description, so a row read `cause: 'X'` and looked like a classification.
            cause = _CAUSE.get(code) or (f"UNRECOGNISED transaction code {code!r} — read the filing "
                                         f"and classify it by hand; this is not a description")
            if code == 'S':
                if plan is None:
                    cause = ("sale, 10b5-1 status NOT STATED in the filing (no aff10b5One element) — "
                             f"read the footnotes{f': adoption date {adopted} appears in them' if adopted else ''}"
                             " and classify by hand; ABSENT is not 'discretionary'")
                else:
                    cause = (f"10b5-1 sale (adopted {adopted or 'date not in footnote'})" if plan
                             else 'discretionary sale')
            # v78 / P11.123: `owner=html.unescape(name)` — the unescape moved up to where the owner
            # list is built, so every declared name is unescaped once and by the same rule, and
            # `owners` carries the whole declared population beside the first name. Applying it
            # twice here would turn a filer whose name really contains '&amp;' into one that does
            # not, so it is done once, at the read.
            out.append(dict(filed=s['date'], date=need('transactionDate'), owner=name, owners=owners,
                            title=html.unescape(title), code=code, ad=ad,
                            shares=need('transactionShares'), price=g('transactionPricePerShare'), post=g('sharesOwnedFollowingTransaction'),
                            own=g('directOrIndirectOwnership'), plan=plan, cause=cause, acc=s['acc']))
    return out

def form4_summary(txs):
    buyers = sorted({t['owner'] for t in txs if t['code'] == 'P'})
    sellers = sorted({t['owner'] for t in txs if t['code'] == 'S'})
    # v78 / P11.123. distinct_buyers and distinct_sellers are UNCHANGED — they still count the
    # first declared reporting person per transaction, because whether a director and their own
    # trust are one seller or two is a rulebook question reserved to the owner and moving the count
    # here would answer it in code. What was missing is that nobody could SEE the question: on a
    # joint filing the other reporting owners were discarded before this function ran, so a reader
    # comparing these counts against the filings had nothing to compare against. The declared
    # population and the joint filings it comes from are stated beside the counts, so a count built
    # on one convention is legible as such.
    joint = sorted({t['acc'] for t in txs if len(t['owners']) > 1})
    declared = sorted({n for t in txs for n in t['owners']})
    # v66 / P9.12: `planned` counted a stated 1 and read every other sale as not planned, which
    # buried the sales whose filing states NOTHING (plan is None). Those are the ones a reader has
    # to go and read, so they are counted separately instead of falling into the same silence.
    return dict(distinct_buyers=len(buyers), buyers=buyers, distinct_sellers=len(sellers), sellers=sellers,
                withholding=sum(1 for t in txs if t['code'] == 'F'),
                planned=sum(1 for t in txs if t['code'] == 'S' and t['plan'] is True),
                plan_unstated=sum(1 for t in txs if t['code'] == 'S' and t['plan'] is None),
                reporting_persons=declared, declared_persons=len(declared), joint_filings=joint)

# ------------------------------------------------------------------ 13D / 13G
def _sched13_read(cik, s):
    """One Schedule 13D/13G filing, read into its published shape. Raises rather than guessing.

    v78 / P11.121. This block used to sit inside sched13's SECOND loop, i.e. it ran only on the
    filings that had already survived the latest-per-key reduction — which is why the reduction had
    nothing to key on but the accession, and keyed on the wrong entity. It is lifted out so the
    reporting person is known BEFORE the reduction runs. The cost is stated rather than hidden:
    every 13D/G in the window is now fetched, where before only the survivor of each key was. That
    is the price of grouping by who filed instead of by who transmitted, and the alternative is the
    measured one — an activist stake deleted from the record with no raise and no receipt.
    """
    every = filing_files(cik, s['acc'])
    files = [f for f in every if f.endswith('.xml')]
    # v61 / P4.22: `continue` dropped the whole FILER from the ownership/activism record with no
    # trace — a 13D with no XML document read as "no 13D from that filer".
    if not files:
        raise RuntimeError(f"sched13: {s['form']} {s['acc']} filed {s['date']} carries no .xml "
                           f"document (files: {every[:12]}) — a pre-2024 paper/HTML schedule. Read "
                           f"it by hand and record the filer; it must not drop out silently.")
    x = _text(_get(_accdir(cik, s['acc']) + f"/{files[0]}", f"{s['acc']}_{files[0]}"))
    names = [html.unescape(n) for n in re.findall(r'<(?:reportingPersonName|name)>(.*?)</(?:reportingPersonName|name)>', x)]
    # v78 / P11.121. The reporting person is the KEY now, so a filing that does not state one
    # cannot be grouped at all. It must not fall back to the accession prefix — that fallback IS
    # the defect this row records, and a key that silently means something else deletes the filer
    # it collides with. An unreadable identity is reported, per rule 217b.
    if not names:
        raise RuntimeError(f"sched13: {s['form']} {s['acc']} filed {s['date']} ({files[0]}) states no "
                           f"<reportingPersonName> and no <name>, so THERE IS NO FILER IDENTITY to "
                           f"reduce latest-per-filer on. Read the schedule by hand and record the "
                           f"reporting person — this must not be keyed on the accession prefix, which "
                           f"is the EDGAR transmitting agent and collapses two filers who share one.")
    pct = re.findall(r'<percentOfClass>(.*?)</percentOfClass>', x)
    amt = re.findall(r'<aggregateAmountOwned>(.*?)</aggregateAmountOwned>', x)
    ev = re.findall(r'<(?:eventDateRequiringFilingOfThisStatement|dateOfEvent|eventDate)>(.*?)</', x)
    purpose = re.findall(r'<(?:purposeOfTransaction|item4)>(.*?)</(?:purposeOfTransaction|item4)>', x, flags=re.S)
    ptxt = html.unescape(re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', purpose[0])))[:600] if purpose else ''
    # v78 / P11.121. THE PUBLISHED KEY USED TO BE `filer_cik=k`, WHERE k WAS `acc.split('-')[0]` —
    # the accession prefix, which is the EDGAR transmitting agent and not the filer. Over this
    # repo's own harvest fixtures 5 of 11 prefixes differ from the filing entity's CIK and one
    # prefix is shared by three different subjects, so the field asserted an identity it did not
    # hold, under a docstring reading "per filer CIK". The field it names is withdrawn rather than
    # re-pointed: this key is a REPORTING PERSON, normalised for grouping only, and calling it a
    # CIK would be the same false assertion with a different value in it. The accession is on the
    # row as `acc` for anyone who wants the transmitting prefix.
    return dict(form=s['form'], filed=s['date'], filer_key=_sched13_key(names), names=names[:3],
                pct=pct[:2], shares=amt[:2], event=ev[:1], purpose=ptxt, acc=s['acc'])


def _sched13_key(names):
    """The grouping identity of a 13D/G: its reporting person(s), whitespace- and case-normalised.

    v78 / P11.121. A group filing declares several reporting persons and they are one filer, so
    the key is the whole declared set in document order, not the first name. Normalisation is
    limited to case and internal whitespace — anything more (stripping 'LP', matching on a prefix)
    would be a judgement about when two names are one holder, which is a rulebook question and is
    NOT decided here.
    """
    return ' | '.join(re.sub(r'\s+', ' ', n).strip().upper() for n in names)


def sched13(cik, since, as_of):
    """Latest Schedule 13D/13G per REPORTING PERSON in [since, as_of]: names, percent, amount,
    event date, purpose snippet. `as_of` is REQUIRED (v67 / P10.15).

    v78 / P11.121: this line read "per filer CIK" and the reduction was keyed on the accession
    prefix, which is the transmitting agent — see the key in the loop below.
    """
    # v67 / P10.15. THIS WAS THE FOURTH WINDOWED FUNCTION IN THIS MODULE AND THE ONLY ONE WITH NO
    # as_of. form4s, mar_article19 and mar_governance all run their window through _window(), whose
    # docstring says a wall-clock upper bound "puts filings dated AFTER the as-of date into the
    # insider record and the governance record of a run that is supposed to know nothing after T0";
    # sched13(cik, since) filtered on `s['date'] >= since` and NOTHING ELSE — no upper bound at all,
    # so it was not even CAPABLE of being fenced at T0 while data-sources.md:317 pins it as the sole
    # source for 13D/13G holders, campaigns and exits and sources.py:479 pins it for activism.
    # Measured on one filer with two SC 13D/A filings — 4.9% passive on 2026-03-02 and 11.4%
    # activist on 2026-06-20 — at T0=2026-04-01: it returned the 2026-06-20 filing, 11.4%,
    # 21,000,000 shares and "intends to seek BOARD REPRESENTATION", i.e. a backtest at 2026-04-01
    # was handed an activist stake that did not exist until eleven weeks after its own as-of date,
    # with no argument available to exclude it. The window is _window()'s now, like its three
    # siblings', and there is no wall-clock default: a live run passes today, in writing.
    since, as_of = _window(since, as_of, 'sched13')
    seen = {}
    for s in submissions(cik, since=since):
        if re.match(r'(SC 13|SCHEDULE 13)', s['form']) and since <= s['date'] <= as_of:
            # v78 / P11.121. THE KEY WAS `k = s['acc'].split('-')[0]`, THE ACCESSION PREFIX, WHICH
            # IS THE EDGAR TRANSMITTING AGENT AND NOT THE FILER. Two 13D/G filers who happen to
            # file through the same agent collapsed into one key and the loser was deleted from the
            # activism record with no raise and no receipt. Measured on a three-filer window: two
            # rows came back, and the one deleted was the ACTIVIST — a 13D/A at 9.8% and 19,000,000
            # shares stating an intent to seek board representation and a sale of the company —
            # because it was transmitted through the same agent as a later PASSIVE 13G/A from a
            # different holder, whose date and accession sorted higher. This is the sole pinned
            # source for activism (data-sources.md:323), and P10.16 fixed WHICH filing wins inside
            # a key while leaving the key naming the wrong entity. The key is the REPORTING PERSON
            # declared in the document, which means the document is read first — _sched13_read
            # above does that, and raises where no reporting person is stated rather than falling
            # back to the prefix.
            rec = _sched13_read(cik, s)
            k = rec['filer_key']
            # v67 / P10.16. `if k not in seen: seen[k] = s` is "latest" ONLY IF submissions()
            # returns newest-first, and P9.24 established at the sibling site (latest_results_8k,
            # above) that only ONE of that function's two return paths guarantees it: the shard path
            # sorts reverse=True, the early return — taken whenever `recent` already reaches past
            # `since`, the ordinary case — hands back the payload's own order. P9.24 made
            # latest_results_8k take a max and left this site trusting the same undocumented vendor
            # guarantee. Measured on ONE payload with the early return taken and only the row order
            # differing: ascending gave SC 13D/A 2026-03-02, 4.9%, 9,000,000 shares, "Held for
            # investment. PASSIVE", and the same payload reversed gave SC 13D/A 2026-06-20, 11.4%,
            # 21,000,000 shares, "intends to seek BOARD REPRESENTATION and a sale of the company" —
            # the activism record reading passive or activist according to EDGAR's array order. It
            # TAKES A MAX over the filer's own candidates now, the same reduction P9.24 applied.
            # v78 / P11.121: the candidates compared under one key are now RECORDS, already read,
            # so the max is taken over (filed date, accession) of the rows themselves. The
            # reduction rule P10.16 certified is unchanged — only what it groups by moved.
            if k not in seen or (rec['filed'], rec['acc']) > (seen[k]['filed'], seen[k]['acc']):
                seen[k] = rec
    return sorted(seen.values(), key=lambda r: r['filed'], reverse=True)

if __name__ == '__main__':
    import sys
    tk = sys.argv[1] if len(sys.argv) > 1 else 'RKT'
    c = cik_for(tk); print(tk, c)
    subs = submissions(c)
    print('latest 10-Q:', next(s for s in subs if s['form'] == '10-Q'))
    print('R-files (cover/balance):', rfiles(c, next(s for s in subs if s['form'] == '10-Q')['acc'], r'cover|balance sheets$')[:3])
