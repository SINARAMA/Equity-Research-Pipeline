"""pipeline/test_datalayer.py — v61. One test per confirmed defect in the data-fetch layer
(scripts/macro.py, edgar.py, public_px.py, drawdowns.py).

NO NETWORK ANYWHERE. Every fetch is monkeypatched or served from a synthetic fixture on disk;
every test was verified to FAIL against the stashed v60 originals and PASS against the fix, so
each one is a reproduction of its defect and not a restatement of the new code.
"""
import sys, os, re, json, inspect, tempfile, importlib, subprocess, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts")
sys.path.insert(0, SCRIPTS)

TMP = tempfile.mkdtemp(prefix="test_datalayer_")
os.environ["SEC_CACHE"] = TMP          # never touch a real cache, and never /home/claude/_edgar

import macro as M            # noqa: E402
import edgar as E            # noqa: E402
import public_px as PX       # noqa: E402
import drawdowns as DD       # noqa: E402
import constants as K        # noqa: E402

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")

def raises(fn, exc, name, want=""):
    """`fn` must raise `exc`, and the message must carry `want`."""
    try:
        v = fn()
    except exc as e:
        return ok(want in str(e), name, f"raised {type(e).__name__} but message lacks {want!r}: {str(e)[:150]}")
    except Exception as e:                                    # noqa: BLE001 — the harness classifies
        return ok(False, name, f"raised {type(e).__name__}, wanted {exc.__name__}: {str(e)[:150]}")
    return ok(False, name, f"NO RAISE — returned {v!r}"[:200])

def call(fn):
    """(value, exception). Lets one block FAIL rather than abort the file when it is run against
    the unfixed originals, where several of these calls do not even have the right arity."""
    try:
        return fn(), None
    except Exception as e:                                    # noqa: BLE001
        return None, e


# ================================================================ a synthetic EDGAR, installed
# BEFORE the first test: with the fixtures further down the file, the P4.3 edgar assertions ran
# against the real _get on the UNFIXED originals (where they do not raise) and reached the SEC.
FIXCIK = 320193
SUB_RECENT = dict(
    form=["4", "4", "6-K", "8-K", "4"],
    filingDate=["2026-06-20", "2026-06-18", "2026-06-05", "2026-06-10", "2026-06-01"],
    accessionNumber=["0000-26-0003", "0000-26-0005", "0000-26-0004", "0000-26-0002", "0000-26-0001"],
    primaryDocument=["f4.xml", "f4.xml", "6k.htm", "a8k.htm", "f4.xml"],
    reportDate=["2026-06-18", "2026-06-17", "2026-06-05", "2026-06-10", "2026-05-28"],
    items=["", "", "", "2.02,9.01", ""])
SUB_SHARD = dict(
    form=["4", "8-K"],
    filingDate=["2025-02-02", "2024-06-06"],
    accessionNumber=["0000-25-0001", "0000-24-0001"],
    primaryDocument=["f4.xml", "a8k.htm"],
    reportDate=["2025-02-01", "2024-06-06"],
    items=["", "2.02"])
SUB_JSON = json.dumps(dict(cik=FIXCIK, filings=dict(
    recent=SUB_RECENT,
    files=[dict(name="CIK0000320193-submissions-001.json", filingFrom="2024-01-02",
                filingTo="2026-05-31", filingCount=2)])))

def _f4(owner, txs, footnotes=()):
    """A Form 4 ownershipDocument. `txs` = [(code, aff10b5One, footnote-id-or-None)]."""
    body = []
    for i, (code, aff, fid) in enumerate(txs):
        body.append(
            "<nonDerivativeTransaction>"
            f"<transactionDate><value>2026-05-2{i}</value></transactionDate>"
            f"<transactionCoding><transactionFormType>4</transactionFormType>"
            f"<transactionCode>{code}</transactionCode><aff10b5One>{aff}</aff10b5One></transactionCoding>"
            f"<transactionAmounts><transactionShares><value>{100 * (i + 1)}</value></transactionShares>"
            "<transactionPricePerShare><value>10.00</value></transactionPricePerShare>"
            "<transactionAcquiredDisposedCode><value>D</value></transactionAcquiredDisposedCode>"
            "</transactionAmounts><postTransactionAmounts>"
            "<sharesOwnedFollowingTransaction><value>5000</value></sharesOwnedFollowingTransaction>"
            "</postTransactionAmounts><ownershipNature>"
            "<directOrIndirectOwnership><value>D</value></directOrIndirectOwnership></ownershipNature>"
            + (f'<footnoteId id="{fid}"/>' if fid else "") + "</nonDerivativeTransaction>")
    own = f"<reportingOwnerId><rptOwnerName>{owner}</rptOwnerName></reportingOwnerId>" if owner else ""
    fns = "".join(f'<footnote id="{i}">{t}</footnote>' for i, t in footnotes)
    return ('<?xml version="1.0"?><ownershipDocument><reportingOwner>' + own +
            "<reportingOwnerRelationship><officerTitle>EVP</officerTitle></reportingOwnerRelationship>"
            "</reportingOwner><nonDerivativeTable>" + "".join(body) + "</nonDerivativeTable>"
            f"<footnotes>{fns}</footnotes></ownershipDocument>")

FIX = {
    "sub_320193.json": SUB_JSON,
    "CIK0000320193-submissions-001.json": json.dumps(SUB_SHARD),
    # two sales on ONE filing: aff10b5One 1 and 0, one footnote, referenced by the FIRST only
    "0000-26-0001_f4.xml": _f4("DOE JANE", [("S", 1, "F1"), ("S", 0, None)],
                               [("F1", "Sale under a Rule 10b5-1 trading plan adopted on March 3, 2026.")]),
    "0000-26-0003_f4.xml": _f4("ROE RICHARD", [("S", 0, None)]),
    "0000-25-0001_f4.xml": _f4("SHARD SAM", [("P", 0, None)]),
    "0000-26-0005_f4.xml": _f4(None, [("S", 0, None)]),        # <-- no <rptOwnerName>
}
FILES = {"0000-26-0001": ["0000-26-0001-index.htm", "f4.xml"],
         "0000-26-0002": ["0000-26-0002-index.htm", "a8k.htm"],      # item 2.02, NO ex-99 exhibit
         "0000-26-0003": ["0000-26-0003-index.htm", "f4.xml"],
         "0000-26-0005": ["0000-26-0005-index.htm", "f4.xml"],
         "0000-25-0001": ["0000-25-0001-index.htm", "f4.xml"]}
BOOM = set()          # cache-names whose fetch must fail, for the P4.22 limb

def fake_get(url, name=None, expect=None):
    key = name or url.rsplit("/", 1)[-1]
    if key in BOOM:
        raise RuntimeError(f"edgar: FETCH FAILED for {url} (CalledProcessError: 22). Nothing was cached.")
    if key not in FIX:
        raise RuntimeError(f"fixture missing for {key} ({url}) — this test must never touch the network")
    p = os.path.join(TMP, key)
    open(p, "w", encoding="utf-8").write(FIX[key])
    return p

E._get = fake_get
E.filing_files = lambda cik, acc: FILES[acc]


# ================================================================ P4.2 · public_px.split_guard
print("\n-- P4.2 · the severance band is 10-25%, and it comes back as WORK for the caller")
_d0 = dt.date(2026, 1, 5)
DATES = [_d0 + dt.timedelta(days=i) for i in range(10)]
PXS = [100.0] * 5 + [85.0] * 5          # a -15% distribution: rule 216 severs, tol=0.25 never saw it
sev, err = call(lambda: PX.split_guard("WDCX", DATES, PXS))
ok(err is None and isinstance(sev, list) and len(sev) == 1 and sev[0]["date"] == DATES[5]
   and abs(sev[0]["gap"] + 0.15) < 1e-9,
   "P4.2 a -15% distribution is RETURNED for severance; flags built at tol=0.25 reported a clean series",
   f"{sev!r} {err!r}")
ok(err is None and sev and "SEVER" in sev[0]["action"],
   "P4.2 each entry names the rule-216 action the caller must take", f"{sev!r}")
_big = [100.0] * 5 + [70.0] * 5         # -30%: above SPLIT_GUARD_TOL, must still RAISE
raises(lambda: PX.split_guard("WDCX", DATES, _big), RuntimeError,
       "P4.2 an unexplained >25% move still raises — the raise threshold did not move", "unexplained >25%")
_expl, err = call(lambda: PX.split_guard("WDCX", DATES, PXS, splits=[(DATES[5], 2.0)]))
ok(err is None and _expl == [], "P4.2 a gap dated to a known split is explained, not severed", f"{_expl!r} {err!r}")
_ck, err = call(lambda: (inspect.signature(PX.split_guard).parameters["gap"].default == K.SEVERANCE_GAP
                         and inspect.signature(PX.split_guard).parameters["tol"].default == K.SPLIT_GUARD_TOL))
ok(err is None and _ck,
   "P4.2 both thresholds come FROM constants.py — 0.25 was a literal in this signature and there "
   "was no severance threshold at all", f"{err!r}")


# ================================================================ P4.3 · as_of is required (macro half)
print("\n-- P4.3 · as_of is REQUIRED on all five; no wall-clock upper bound")
def _ust(rows):
    """A treasury.gov daily yield-curve Atom feed. `rows` = [(date, 10y-or-None)]."""
    ent = []
    for d, v in rows:
        y = "" if v is None else f"<d:BC_10YEAR>{v}</d:BC_10YEAR>"
        ent.append(f"<entry><content><m:properties><d:NEW_DATE>{d}T00:00:00</d:NEW_DATE>"
                   f"<d:BC_2YEAR>3.5</d:BC_2YEAR>{y}</m:properties></content></entry>")
    return '<?xml version="1.0"?><feed xmlns:d="d" xmlns:m="m">' + "".join(ent) + "</feed>"

FEED = _ust([("2026-03-02", 4.10), ("2026-03-10", 4.20), ("2026-03-20", 4.99)])
M._get = lambda url, name, expect=None: FEED          # no network on either code path
v, err = call(lambda: M.treasury_10y("2026-03-10"))
ok(err is None and v == ("2026-03-10", 4.20),
   "P4.3 treasury_10y(as_of) is the 10-year AS OF T0 — 4.20, not the month's last print 4.99",
   f"{v!r} {err!r}")
raises(lambda: M.treasury_10y(), TypeError,
       "P4.3 treasury_10y() with no as_of RAISES — it had NO as_of parameter and read the wall clock")
raises(lambda: M.treasury_series(None), ValueError,
       "P4.3 treasury_series(None) RAISES rather than defaulting the month to today", "as_of must be")

raises(lambda: E.form4s(FIXCIK, "2026-05-01"), TypeError,
       "P4.3 edgar.form4s(cik, since) RAISES with no as_of — `until` defaulted to dt.date.today()")
raises(lambda: E.mar_article19(FIXCIK, "2026-05-01"), TypeError,
       "P4.3 edgar.mar_article19 the same — an FPI backtest read post-T0 managerial transactions")
raises(lambda: E.mar_governance(FIXCIK, "2026-05-01"), TypeError,
       "P4.3 edgar.mar_governance the same — post-T0 general meetings entered the governance record")


# ================================================================ P4.11 · treasury_series alignment
print("\n-- P4.11 · the yield feed is parsed per <entry>, never by zipping two scraped lists")
HOLE = _ust([("2026-03-02", 4.10), ("2026-03-10", None), ("2026-03-20", 4.99)])
M._get = lambda url, name, expect=None: HOLE
s, err = call(lambda: M.treasury_series("2026-03-31"))
ok(err is None and s == [("2026-03-02", 4.10), ("2026-03-20", 4.99)],
   "P4.11 one missing BC_10YEAR drops that DAY; zip() gave 2026-03-10 the NEXT day's 4.99 and lost 03-20",
   f"{s!r} {err!r}")
last, err = call(lambda: M.treasury_10y("2026-03-31"))
ok(err is None and last == ("2026-03-20", 4.99),
   "P4.11 so treasury_10y's s[-1] is the right (date, yield) pair — it was ('2026-03-10', 4.99)",
   f"{last!r} {err!r}")
M._get = lambda url, name, expect=None: '<?xml version="1.0"?><feed><d:NEW_DATE>2026-03-02</d:NEW_DATE></feed>'
raises(lambda: M.treasury_series("2026-03-31"), RuntimeError,
       "P4.11 a feed with dates but no <entry> blocks RAISES rather than being zipped", "feed shape changed")


# ================================================================ P4.12 · the 10b5-1 flag
print("\n-- P4.12 · the 10b5-1 flag is per TRANSACTION, not per document")
txs, err = call(lambda: E.form4s(FIXCIK, "2026-05-15", "2026-06-15"))     # positional: works on both
sales = [t for t in (txs or []) if t["code"] == "S" and t["acc"] == "0000-26-0001"]
ok(err is None and len(sales) == 2 and sales[0]["plan"] is True and sales[1]["plan"] is False,
   "P4.12 two sales on one Form 4 carrying aff10b5One 1 and 0 read True/False — both read True",
   f"{[(t['plan'], t['cause']) for t in sales]} {err!r}")
ok(err is None and len(sales) == 2 and sales[1]["cause"] == "discretionary sale",
   "P4.12 the unflagged sale is DISCRETIONARY — the scored distinction, not a plan sale",
   f"{[t['cause'] for t in sales]}")
ok(err is None and len(sales) == 2 and "March 3, 2026" in sales[0]["cause"]
   and "March 3, 2026" not in sales[1]["cause"],
   "P4.12 and only the flagged sale inherits the footnote adoption date",
   f"{[t['cause'] for t in sales]}")


# ================================================================ P4.13 · submissions shards + items
print("\n-- P4.13 · submissions() follows the filings.files shards, or raises")
rows, err = call(lambda: E.submissions(FIXCIK, since="2025-01-01"))
ok(err is None and rows is not None and any(r["acc"] == "0000-25-0001" for r in rows),
   "P4.13 a filing older than `recent`'s oldest is REACHED through the shard index",
   f"{err!r} {[r['acc'] for r in (rows or [])]}")
old, err = call(lambda: E.form4s(FIXCIK, "2025-01-01", "2026-06-15"))
ok(err is None and any(t["acc"] == "0000-25-0001" for t in (old or [])),
   "P4.13 so form4s(since=...) is no longer truncated at EDGAR's ~1000-filing `recent` cap",
   f"{err!r} {sorted({t['acc'] for t in (old or [])})}")
_save = FIX["CIK0000320193-submissions-001.json"]
FIX["CIK0000320193-submissions-001.json"] = json.dumps(
    dict(SUB_SHARD, form=["4"], filingDate=["2025-02-02"], accessionNumber=["0000-25-0001"],
         primaryDocument=["f4.xml"], reportDate=["2025-02-01"], items=[""]))     # 1 row vs filingCount 2
raises(lambda: E.submissions(FIXCIK, since="2025-01-01"), RuntimeError,
       "P4.13 a shard that does not deliver its own filingCount RAISES — the window cannot be certified",
       "row-count receipt FAILED")
FIX["CIK0000320193-submissions-001.json"] = _save
_save_sub = FIX["sub_320193.json"]
FIX["sub_320193.json"] = json.dumps(dict(cik=FIXCIK, filings=dict(
    recent={k: v for k, v in SUB_RECENT.items() if k != "items"}, files=[])))
raises(lambda: E.submissions(FIXCIK), RuntimeError,
       "P4.13 an absent `items` column RAISES — it defaulted to '' and latest_results_8k then "
       "matched '2.02' NOWHERE, reporting the guidance anchor absent", "items")
FIX["sub_320193.json"] = _save_sub


# ================================================================ P4.14 · macro's cache path
print("\n-- P4.14 · macro carries edgar.py:32, not the pre-v37 C1 defect")
_prev_env = os.environ.get("SEC_CACHE")
os.environ["SEC_CACHE"] = ""
_m, err = call(lambda: importlib.reload(M))
ok(err is None and getattr(M, "_C", "") and M._C.startswith(tempfile.gettempdir()),
   "P4.14 SEC_CACHE='' falls back to gettempdir() — macro's .get(k, default) KEPT the empty string "
   "and os.makedirs('') raised FileNotFoundError at IMPORT (edgar's `or` never did)",
   f"{err!r} {getattr(M, '_C', None)!r}")
os.environ["SEC_CACHE"] = _prev_env if _prev_env is not None else TMP
importlib.reload(M)
_cline = next(l for l in inspect.getsource(M).splitlines() if l.startswith("_C ="))
ok("/home/claude/_edgar" not in _cline and "gettempdir()" in _cline,
   "P4.14 the cache default IS edgar.py:32 — a hardcoded absolute path was assigned here", _cline)
ok("makedirs" not in _cline,
   "P4.14 and the makedirs is off the import line, where an unwritable cache killed `import macro`",
   _cline)


# ================================================================ P4.17 · rel_depth
print("\n-- P4.17 · an unmeasurable relative depth is None, and the table says so")
def _series():
    d, p = [], []
    day = dt.date(2024, 1, 1)
    for i in range(300):                       # 100 -> 200, a clean rise
        d.append(day + dt.timedelta(days=i)); p.append(100.0 + i / 3.0)
    for i in range(100):                       # 200 -> 110, a -45% drawdown
        d.append(d[-1] + dt.timedelta(days=1)); p.append(200.0 - 0.9 * (i + 1))
    for i in range(120):                       # recovery back through the old high
        d.append(d[-1] + dt.timedelta(days=1)); p.append(110.0 + i)
    return d, p
SD, SP = _series()
eps, err = call(lambda: DD.episodes(SD, SP))                    # NO benchmark passed
ok(err is None and eps and all(e["rel_depth"] is None for e in eps),
   "P4.17 rel_depth is None with no benchmark — it reported the ABSOLUTE depth as the relative one",
   f"{err!r} {[(round(e['depth'], 3), e['rel_depth']) for e in (eps or [])]}")
tbl, err = call(lambda: DD.episode_table(eps))
ok(err is None and "n/a (no benchmark)" in (tbl or ""),
   "P4.17 episode_table NAMES it instead of printing -45% in the relative column", f"{err!r}")


# ================================================================ P4.20 · latest_results_8k
print("\n-- P4.20 · the year-1 guidance anchor is located or the run stops")
raises(lambda: E.latest_results_8k(FIXCIK, "2026-01-01", "2026-03-01"), RuntimeError,
       "P4.20 no item-2.02 8-K in the window RAISES and names the window — it returned (None, None)",
       "NO item-2.02")
raises(lambda: E.latest_results_8k(FIXCIK, "2026-06-05", "2026-06-15"), RuntimeError,
       "P4.20 an item-2.02 8-K whose exhibit does not match RAISES — ('A', None) read like a success",
       "carries no")


# ================================================================ P4.21 · truncated windows
print("\n-- P4.21 · a window that does not fit is None, never a shorter number under the full label")
D14 = [dt.date(2025, 6, 1) + dt.timedelta(days=i) for i in range(426)]     # 14 months
P14 = [100.0 + i * 0.1 for i in range(426)]
rw, err = call(lambda: DD.return_windows(D14, P14))
ok(err is None and rw and rw["2y"] is None and rw["3y"] is None and rw["1y"] is not None,
   "P4.21 return_windows: 2y and 3y on a 14-month series are None — bisect clamped j to 0 and "
   "returned IDENTICAL cells under both full labels", f"{err!r} {rw!r}")
rc, err = call(lambda: DD.reaction_cycles(D14, P14, [D14[-3].isoformat()]))
ok(err is None and rc and rc[0]["post"] is None and rc[0].get("post_days") == 2,
   "P4.21 reaction_cycles: the post-5 cell on the MOST RECENT print is None, not a 2-day move "
   "reported in the 5-day column", f"{err!r} {rc!r}")
rc2, err = call(lambda: DD.reaction_cycles(D14, P14, [D14[-30].isoformat()]))
ok(err is None and rc2 and rc2[0]["post"] is not None and rc2[0].get("post_days") == 5,
   "P4.21 and a print with room still reports its full 5-day move", f"{err!r} {rc2!r}")


# ================================================================ P4.22 · the fetch layer
print("\n-- P4.22 · a poisoned cache re-fetches, a failed fetch raises, a parse miss raises")
importlib.reload(M)                       # restore the real _get after P4.3/P4.11
M._C = os.path.join(TMP, "macrocache"); os.makedirs(M._C, exist_ok=True)
POISON = "<html><head><title>403 Forbidden</title></head><body>Forbidden</body></html>"
GOOD = ("<html><body>Aswath Damodaran, Stern School of Business. "
        "Implied ERP on July 1, 2026 = 4.33% (Trailing 12 month, with adjusted payout). "
        "US treasury rate of 4.21% used as the riskfree rate.</body></html>")
CACHED = os.path.join(M._C, "damodaran_home.htm")
open(CACHED, "w", encoding="utf-8").write(POISON)

class FakeSub:
    """A curl that honours check= and writes what we tell it to. No process is spawned."""
    CalledProcessError = subprocess.CalledProcessError
    body, rc = GOOD, 0
    @staticmethod
    def run(cmd, **kw):
        out = cmd[cmd.index("-o") + 1]
        if FakeSub.rc:
            open(out, "w").write("")                     # curl -o creates the file even on failure
            if kw.get("check"):
                raise subprocess.CalledProcessError(FakeSub.rc, cmd)
            return subprocess.CompletedProcess(cmd, FakeSub.rc)
        open(out, "w", encoding="utf-8").write(FakeSub.body)
        return subprocess.CompletedProcess(cmd, 0)

_real_sub, M.subprocess = M.subprocess, FakeSub
d, err = call(M.damodaran_erp)
ok(err is None and d and d["erp_trailing_adj_payout"] == 4.33 and d["rf_used"] == 4.21,
   "P4.22 a 403 page in the cache is DETECTED and re-fetched — it was served for the rest of the run "
   "and damodaran_erp() returned {'date': None, 'erp': None, 'rf_used': None}", f"{d!r} {err!r}")
if os.path.exists(CACHED): os.remove(CACHED)
FakeSub.body = "<html><body>Aswath Damodaran's page, reorganised. No ERP sentence today.</body></html>"
raises(M.damodaran_erp, RuntimeError,
       "P4.22 a page that fetches clean but does not MATCH raises — all-None was returned normally",
       "implied-ERP line")
if os.path.exists(CACHED): os.remove(CACHED)
FakeSub.rc = 22
raises(M.damodaran_erp, RuntimeError,
       "P4.22 curl runs with --fail and check=True, so an HTTP 403 is an exception", "FETCH FAILED")
ok(not os.path.exists(CACHED),
   "P4.22 and the failed body is NOT cached — check=False cached it and _get re-served it forever")
FakeSub.rc, FakeSub.body = 0, GOOD
M.subprocess = _real_sub

BOOM.add("6k_0000-26-0004.htm")
raises(lambda: E.mar_article19(FIXCIK, "2026-06-01", "2026-06-15"), RuntimeError,
       "P4.22 a failed 6-K fetch RAISES — `except Exception: continue` made it look like a 6-K "
       "carrying no managerial transactions", "FETCH FAILED")
raises(lambda: E.mar_governance(FIXCIK, "2026-06-01", "2026-06-15"), RuntimeError,
       "P4.22 the same in mar_governance, where the swallow hid governance filings", "FETCH FAILED")
BOOM.clear()


# ================================================================ P4.25 · receipts and owner names
print("\n-- P4.25 · the row-count receipt raises, and a missed owner name is not '?'")
ROWS = [("Date", "Price")] + [(dt.date(2026, 1, i + 1), 10.0 + i) for i in range(5)]
class _WS:
    def iter_rows(self, values_only=True): return iter(ROWS)
class _WB:
    worksheets = [_WS()]
DD.load_workbook = lambda *a, **k: _WB()
raises(lambda: DD.load_factset_px("short.xlsx"), RuntimeError,
       "P4.25 a 5-row export raises RuntimeError, the same standard public_px.py:47 applies",
       "receipt check")
_child = (
    "import sys, datetime\n"
    f"sys.path.insert(0, {SCRIPTS!r})\n"
    "import drawdowns as D\n"
    "ROWS = [('Date','Price')] + [(datetime.date(2026,1,i+1), 10.0+i) for i in range(5)]\n"
    "class WS:\n"
    "    def iter_rows(self, values_only=True): return iter(ROWS)\n"
    "class WB:\n"
    "    worksheets = [WS()]\n"
    "D.load_workbook = lambda *a, **k: WB()\n"
    "try:\n"
    "    D.load_factset_px('short.xlsx'); print('NO RAISE')\n"
    "except RuntimeError: print('RAISED')\n"
    "except AssertionError: print('ASSERT')\n")
_r = subprocess.run([sys.executable, "-O", "-c", _child], capture_output=True, text=True)
ok(_r.stdout.strip() == "RAISED",
   "P4.25 and it still fires under `python -O`, which STRIPS assert and loaded a 5-row series clean",
   f"{_r.stdout.strip()!r} {_r.stderr[-160:]!r}")
raises(lambda: E.form4s(FIXCIK, "2026-06-16", "2026-06-19"), RuntimeError,
       "P4.25 a missed <rptOwnerName> RAISES — it became the owner '?', merging every unnamed "
       "insider into one and making distinct_buyers/distinct_sellers read 1",
       "rptOwnerName")

print(f"\n  test_datalayer: {P}/{P+F}")
sys.exit(1 if F else 0)
