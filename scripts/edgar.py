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
    sched13(cik, since)                 -> latest 13D/13G per filer with names / % / shares / purpose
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
os.makedirs(_CACHE, exist_ok=True)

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
    unfollowed = [sh['name'] for sh in shards if sh['filingTo'] >= since and sh not in need]
    if unfollowed:
        raise RuntimeError(f"submissions({cik}, since={since}): shard(s) {unfollowed} overlap the "
                           f"window and were not followed — the history would be truncated silently.")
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
    try:
        p = _get(_accdir(cik, acc) + "/index.json", f"idx_{acc}.json")
        names = [i['name'] for i in json.load(open(p))['directory']['item']]
    except Exception:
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
        except Exception:
            names = []
    if not names:
        raise RuntimeError(f"filing_files({cik}, {acc}): BOTH index.json and -index.htm returned nothing. "
                           f"Do NOT proceed as though the filing were empty — this silently drops guidance.")
    return names

def rfiles(cik, acc, pattern=None):
    p = _get(_accdir(cik, acc) + "/FilingSummary.xml", f"fs_{acc}.xml")
    x = _text(p); out = []
    for rp in re.findall(r'<Report[^>]*>.*?</Report>', x, flags=re.S):
        ln = re.search(r'<LongName>(.*?)</LongName>', rp); hf = re.search(r'<HtmlFileName>(.*?)</HtmlFileName>', rp)
        if ln and hf and (pattern is None or re.search(pattern, ln.group(1), flags=re.I)):
            out.append((hf.group(1), html.unescape(ln.group(1))))
    return out

def rfile_rows(cik, acc, rfile):
    """Rows of an R-file render: [label, values...]. Stops at the first definition block ('X' rows)."""
    p = _get(_accdir(cik, acc) + f"/{rfile}", f"{acc}_{rfile}")
    x = _text(p); rows = []
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', x, flags=re.S):
        cells = [html.unescape(re.sub('<[^>]+>', '', c)).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)]
        if not cells: continue
        if cells[0] in ('X', '') and len(cells) == 1: break
        if cells[0].startswith('Definition') or cells[0].startswith('+ Details') or cells[0].startswith('Name:'): break
        rows.append([re.sub(r'\s+', ' ', c) for c in cells])
    return rows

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
    files.sort(key=lambda f: (('99' not in f), len(f)))
    p = _get(_accdir(cik, acc) + f"/{files[0]}", f"{acc}_{files[0]}")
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
    for s in submissions(cik, since=start):
        if not (start <= s['date'] <= end):
            continue
        if s['form'].startswith('8-K'):
            seen.append((s['date'], s['form'], s['items'] or '-'))   # amendments listed, never matched
        if s['form'] == '8-K':
            if '2.02' in (s['items'] or ''):
                every = filing_files(cik, s['acc'])
                files = [f for f in every if f.endswith('.htm') and re.search(r'ex[-_]?99|earnings|release', f, flags=re.I)]
                if not files:
                    raise RuntimeError(
                        f"latest_results_8k: the item-2.02 8-K {s['acc']} ({s['date']}) carries no "
                        f".htm matching /ex99|earnings|release/. Files present: "
                        f"{[f for f in every if f.endswith('.htm')][:12]}. Returning (acc, None) here "
                        f"used to look like a successful location of the year-1 guidance anchor.")
                return s['acc'], files[0]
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
        m_owner = re.search(r'<rptOwnerName>(.*?)</rptOwnerName>', x)
        if not m_owner:
            raise RuntimeError(f"form4s: no <rptOwnerName> in {s['acc']} ({files[0]}, filed {s['date']}). "
                               f"This used to become the owner '?', which merges every unnamed insider "
                               f"into one and understates distinct_buyers/distinct_sellers.")
        name = m_owner.group(1)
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
            def g(tag):
                m = re.search(rf'<{tag}>\s*<value>(.*?)</value>', t, flags=re.S) or re.search(rf'<{tag}>(.*?)</{tag}>', t, flags=re.S)
                return re.sub('<[^>]+>', '', m.group(1)).strip() if m else ''
            code = g('transactionCode'); ad = g('transactionAcquiredDisposedCode')
            plan = g('aff10b5One').strip().lower() in ('1', 'true')
            own_fn = ' '.join(fnmap[i] for i in re.findall(r'<footnoteId id="([^"]+)"', t) if i in fnmap)
            own_adopt = sorted(set(re.findall(_ADOPT, own_fn)))
            adopted = (own_adopt[0] if len(own_adopt) == 1 else
                       (doc_adopt[0] if not own_adopt and len(doc_adopt) == 1 else None))
            cause = _CAUSE.get(code, code)
            if code == 'S': cause = f"10b5-1 sale (adopted {adopted or 'date not in footnote'})" if plan else 'discretionary sale'
            out.append(dict(filed=s['date'], date=g('transactionDate'), owner=html.unescape(name), title=html.unescape(title), code=code, ad=ad,
                            shares=g('transactionShares'), price=g('transactionPricePerShare'), post=g('sharesOwnedFollowingTransaction'),
                            own=g('directOrIndirectOwnership'), plan=plan, cause=cause, acc=s['acc']))
    return out

def form4_summary(txs):
    buyers = sorted({t['owner'] for t in txs if t['code'] == 'P'})
    sellers = sorted({t['owner'] for t in txs if t['code'] == 'S'})
    return dict(distinct_buyers=len(buyers), buyers=buyers, distinct_sellers=len(sellers), sellers=sellers,
                withholding=sum(1 for t in txs if t['code'] == 'F'), planned=sum(1 for t in txs if t['code'] == 'S' and t['plan']))

# ------------------------------------------------------------------ 13D / 13G
def sched13(cik, since):
    """Latest Schedule 13D/13G per filer CIK since `since`: names, percent, amount, event date, purpose snippet."""
    since = _date_str(since, 'sched13', 'since')     # v61 / P4.13: `since` now steers the shard walk too
    seen = {}
    for s in submissions(cik, since=since):
        if re.match(r'(SC 13|SCHEDULE 13)', s['form']) and s['date'] >= since:
            k = s['acc'].split('-')[0]
            if k not in seen: seen[k] = s
    out = []
    for k, s in seen.items():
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
        pct = re.findall(r'<percentOfClass>(.*?)</percentOfClass>', x)
        amt = re.findall(r'<aggregateAmountOwned>(.*?)</aggregateAmountOwned>', x)
        ev = re.findall(r'<(?:eventDateRequiringFilingOfThisStatement|dateOfEvent|eventDate)>(.*?)</', x)
        purpose = re.findall(r'<(?:purposeOfTransaction|item4)>(.*?)</(?:purposeOfTransaction|item4)>', x, flags=re.S)
        ptxt = html.unescape(re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', purpose[0])))[:600] if purpose else ''
        out.append(dict(form=s['form'], filed=s['date'], filer_cik=k, names=names[:3], pct=pct[:2], shares=amt[:2], event=ev[:1], purpose=ptxt, acc=s['acc']))
    return sorted(out, key=lambda r: r['filed'], reverse=True)

if __name__ == '__main__':
    import sys
    tk = sys.argv[1] if len(sys.argv) > 1 else 'RKT'
    c = cik_for(tk); print(tk, c)
    subs = submissions(c)
    print('latest 10-Q:', next(s for s in subs if s['form'] == '10-Q'))
    print('R-files (cover/balance):', rfiles(c, next(s for s in subs if s['form'] == '10-Q')['acc'], r'cover|balance sheets$')[:3])
