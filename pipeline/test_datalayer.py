"""pipeline/test_datalayer.py — v61. One test per confirmed defect in the data-fetch layer
(scripts/macro.py, edgar.py, public_px.py, drawdowns.py).

NO NETWORK ANYWHERE. Every fetch is monkeypatched or served from a synthetic fixture on disk;
every test was verified to FAIL against the stashed v60 originals and PASS against the fix, so
each one is a reproduction of its defect and not a restatement of the new code.
"""
import sys, os, re, ast, json, inspect, textwrap, tempfile, importlib, subprocess, datetime as dt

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
# v66 / P9.25: the wholesale monkeypatch below means the suite never executed the REAL
# filing_files' error paths — where a fetch refusal was re-labelled an empty filing. The original
# is kept so that function can be driven directly, with its own stubbed _get, further down.
_REAL_FILING_FILES = E.filing_files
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
# v66 / P9.16: this passed splits=[(DATES[5], 2.0)] against the -15% series above, i.e. it declared
# a 2:1 to explain a gap a 2:1 cannot produce, and it passed only because the declared FACTOR was
# never compared against the observed move. The assertion it was written to make — a gap dated to a
# known split is explained — is unchanged; it is now made with a split whose magnitude matches.
_SPLIT2 = [100.0] * 5 + [50.0] * 5      # an actual 2:1 on DATES[5]
_expl, err = call(lambda: PX.split_guard("WDCX", DATES, _SPLIT2, splits=[(DATES[5], 2.0)]))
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
# v78 / P11.120, AND THE ADJUSTMENT IS REPORTED, NOT SILENT. These two assertions ran at an as_of
# of 2026-03-31 against a March payload whose last print is 2026-03-20 — eleven days short of the
# 2026-03-27 coverage deadline — and passed only because the coverage verdict was computed solely
# when a cached payload already sat on the box, which under this monkeypatched `_get` it never
# does. That is P11.120 itself, so the old as_of was reading the defect. WHAT IS ASSERTED HAS NOT
# MOVED: the expected series and the expected (date, yield) pair are unchanged to the byte, and
# the claim is still that one missing BC_10YEAR drops that DAY and shifts nothing. Only the
# as-of moves, to a date the fixture's own prints actually cover, so this block tests alignment
# and the coverage gate below tests coverage.
s, err = call(lambda: M.treasury_series("2026-03-23"))
ok(err is None and s == [("2026-03-02", 4.10), ("2026-03-20", 4.99)],
   "P4.11 one missing BC_10YEAR drops that DAY; zip() gave 2026-03-10 the NEXT day's 4.99 and lost 03-20",
   f"{s!r} {err!r}")
last, err = call(lambda: M.treasury_10y("2026-03-23"))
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


# v69 / P11.50: episodes() now REQUIRES research.md:17(c)'s segment input, so every fixture in this
# file that predates the gate GAINS that input. None of them gains an expectation: each is about a
# different limb of the rule, and `_seg_all` is the caller STATING what those fixtures always
# silently assumed — this synthetic issuer's current dominant segment was 100% of revenue at every
# date, so limb (c) admits every episode and the limb under test is the only one deciding. The
# fixtures that are ABOUT the gate state something else, and they are further down under P11.50.
def _seg_all(_d):
    """research.md:17(c), STATED for a fixture whose subject is another limb: 100% throughout."""
    return 1.0


# ================================================================ P4.17 · rel_depth
print("\n-- P4.17 · an unmeasurable relative depth is None, and the table says so")
def _series():
    # v69 / P11.51: this series began 300 days before its only peak and the bar that admitted its
    # -45% episode was a "3-yr" sigma measured over ten months. It now opens with 1150 days of a
    # strictly rising quiet ramp — the fixture GAINS the three years of prior history the label
    # always claimed, opens no episode of its own (a rising series is never underwater), and every
    # assertion below is unchanged.
    d, p = [], []
    day = dt.date(2020, 11, 8)
    for i in range(1150):                      # 90 -> 100, quiet and strictly rising: no episode
        d.append(day + dt.timedelta(days=i)); p.append(90.0 + 10.0 * i / 1150)
    day = d[-1] + dt.timedelta(days=1)
    for i in range(300):                       # 100 -> 200, a clean rise
        d.append(day + dt.timedelta(days=i)); p.append(100.0 + i / 3.0)
    for i in range(100):                       # 200 -> 110, a -45% drawdown
        d.append(d[-1] + dt.timedelta(days=1)); p.append(200.0 - 0.9 * (i + 1))
    for i in range(120):                       # recovery back through the old high
        d.append(d[-1] + dt.timedelta(days=1)); p.append(110.0 + i)
    return d, p
SD, SP = _series()
eps, err = call(lambda: DD.episodes(SD, SP, segment_share_at=_seg_all))                    # NO benchmark passed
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

# ================================================================ v64 · the drawdown-engine pass
# Four synthetic price series, no network and no fixture file. Each is shaped from the measurement
# recorded in pipeline/defects.py for its row, so the assertion below is the defect, not a
# restatement of the new code.
def _weekdays(start, n):
    d, cur = [], start
    while len(d) < n:
        if cur.weekday() < 5: d.append(cur)
        cur += dt.timedelta(days=1)
    return d


# ================================================================ P8.10 · depth vs the frozen peak
print("\n-- P8.10 · depth is measured against the EPISODE's peak, not the rolling 2-year high")
def _grind():
    """INTC-shaped: 68.47 on 2021-03-31 grinding to 18.99 on 2024-07-26, 3.3 years peak to trough,
    so the peak leaves the 730-day window long before the trough is reached."""
    d, p = [], []
    a, k, t, z = dt.date(2019, 1, 1), dt.date(2021, 3, 31), dt.date(2024, 7, 26), dt.date(2026, 6, 30)
    cur = a
    while cur <= z:
        if cur.weekday() < 5:
            if cur <= k:   v = 40.0 + (cur - a).days / (k - a).days * (68.47 - 40.0)
            elif cur <= t: v = 68.47 + (cur - k).days / (t - k).days * (18.99 - 68.47)
            else:          v = 18.99 + (cur - t).days / (z - t).days * (22.00 - 18.99)
            d.append(cur); p.append(round(v, 4))
        cur += dt.timedelta(days=1)
    p[d.index(k)] = 68.47; p[d.index(t)] = 18.99
    return d, p
GD, GP = _grind()
geps, err = call(lambda: DD.episodes(GD, GP, segment_share_at=_seg_all))
_g = (geps or [None])[0]
ok(err is None and _g is not None and abs(_g["depth"] - (_g["trough"] / _g["peak"] - 1)) < 1e-12,
   "P8.10 depth is arithmetic on the row's own two prices — it was minimised against the ROLLING "
   "2-year high while `peak` stayed frozen, two denominators in one row",
   f"{err!r} depth={_g and round(_g['depth'], 4)} trough/peak-1="
   f"{_g and round(_g['trough'] / _g['peak'] - 1, 4)}")
ok(err is None and _g is not None and abs(_g["depth"] + 0.7227) < 5e-4,
   "P8.10 the 3.3-year grind reads -72.27%, not the -61.06% the rolling high produced",
   f"{_g and round(_g['depth'] * 100, 2)}")
ok(err is None and _g is not None and abs(68.47 * (1 + _g["depth"]) - 18.99) < 0.02,
   "P8.10 so rule 210's analogue on a 2y high of 68.47 lands at 18.99, not at 26.66 (+40.5%)",
   f"{_g and round(68.47 * (1 + _g['depth']), 2)}")


# ================================================================ P8.11 · an episode ends on RECOVERY
print("\n-- P8.11 · an episode closes when the price regains its peak, never when the peak ages out")
def _flat_after_crash():
    """-40% and flat forever after: nothing here is a recovery, at any horizon."""
    d = []
    cur = dt.date(2019, 1, 1)
    while cur <= dt.date(2026, 6, 30):
        if cur.weekday() < 5: d.append(cur)
        cur += dt.timedelta(days=1)
    p = [(50.0 + i * 0.1) if i < 500 else
         (100.0 * (1 - 0.40 * (i - 499) / 60) if i < 560 else 60.0) for i in range(len(d))]
    p[499] = 100.0
    return d, p
FD, FP = _flat_after_crash()
feps, err = call(lambda: DD.episodes(FD, FP, segment_share_at=_seg_all))
_f = (feps or [None])[0]
ok(err is None and _f is not None and _f["end"] is None and _f["recovery_days"] is None,
   "P8.11 a stock 40% below its peak and flat forever is OPEN — it was closed the day its peak "
   "aged out of the 730-day window and reported recovered in 728 days at a close of 60.00",
   f"{err!r} end={_f and _f['end']} rec={_f and _f['recovery_days']} last={FP[-1]}")
ok(err is None and _f is not None and FP[-1] < _f["peak"],
   "P8.11 (control) the series never regains its peak, so there is nothing a recovery could mean",
   f"{FP[-1]} vs {_f and _f['peak']}")
def _recovers():
    d = _weekdays(dt.date(2022, 1, 3), 900)
    p = [50.0 + i * (50.0 / 300) if i < 300 else
         (100.0 - 40.0 * (i - 299) / 100 if i < 400 else
          (60.0 + 45.0 * (i - 399) / 200 if i < 600 else 105.0)) for i in range(len(d))]
    return d, p
RD, RP = _recovers()
reps, err = call(lambda: DD.episodes(RD, RP, segment_share_at=_seg_all))
_r2 = (reps or [None])[0]
ok(err is None and _r2 is not None and _r2["end"] is not None
   and RP[RD.index(_r2["end"])] >= _r2["peak"] and _r2["recovery_days"] == 250,
   "P8.11 and a genuine recovery still closes, on the first close AT OR ABOVE the peak",
   f"{err!r} {_r2 and (_r2['end'], _r2['recovery_days'])}")


# ================================================================ P8.12 · the sigma limb of the gate
print("\n-- P8.12 · qualification is research.md:17's two triggers, not a bare 0.20")
def _highvol():
    """~53% trailing sigma at the first peak: a -31.9% leg is BELOW its own bar (39.8%) and must
    not qualify; a later -45.0% leg is above its bar (32.0%) and must.

    v69 / P11.51: this ran 780 alternating bars before the first peak — 1092 calendar days, three
    days short of the 1095 research.md:17(a) names — so the sigma that sets the 39.8% bar was
    measured over a window that does not reach three years. It is 800 bars now: the fixture GAINS
    the history the 3-yr label always required, and no assertion below moved.
    v69: the alternating tops were EXACTLY equal, and `peak_date=dates[px.index(hi, j, i+1)]` takes
    the FIRST bar in the rolling window attaining the high, so the -31.9% episode's peak_date
    resolved to a tied bar 14 months before the episode began and its sigma was read as of that
    date. `_DRIFT` breaks the tie so each top is strictly higher than the last and the peak IS the
    episode's own peak, which is what this fixture was always asserting about. (The engine's
    tie-resolution is a separate finding, registered rather than fixed here.)"""
    _DRIFT = 1e-4
    p = [100.0 * (1 + _DRIFT * i) * (1.034 if i % 2 == 0 else 1.0) for i in range(800)]
    if p[-1] < p[-2]: p.append(p[-2] * (1 + _DRIFT))
    k1 = p[-1]
    p += [k1 * (1 - 0.319 * (i + 1) / 120) for i in range(120)]
    lo = p[-1]
    p += [lo + (k1 * 1.25 - lo) * (i + 1) / 160 for i in range(160)]
    k2 = p[-1]
    p += [k2 * (1 - 0.45 * (i + 1) / 150) for i in range(150)]
    p += [p[-1]] * 120
    return _weekdays(dt.date(2018, 1, 1), len(p)), p
VD, VP = _highvol()
veps, err = call(lambda: DD.episodes(VD, VP, segment_share_at=_seg_all))
# v66 / P9.10: this asserted `all(e["company_leg"] or e["market_leg"])` on episodes() called with NO
# benchmark, and on a pool built with no benchmark the market leg is UNMEASURED — so the assertion
# was satisfied by an unmeasured leg reading falsy, which is the defect P9.10 names, standing inside
# the test for P8.12. What P8.12 requires is that every returned episode fires a MEASURED trigger,
# and that is what is asserted now: `is True`, never mere truthiness.
ok(err is None and veps is not None and veps
   and all(e["company_leg"] is True or e["market_leg"] is True for e in veps),
   "P8.12 every returned episode fires a trigger — the sigma limb was dropped and a -31.9% leg "
   "against its own 39.8% bar came back qualified on the bare 0.20",
   f"{err!r} {[(round(e['depth'] * 100, 1), round(e['bar'] * 100, 1), e['company_leg'], e['market_leg']) for e in (veps or [])]}")
ok(err is None and veps is not None and len(veps) == 1 and abs(veps[0]["depth"] + 0.45) < 1e-3,
   "P8.12 the -45.0% leg (bar 32.0%) survives — the gate got narrower, not empty",
   f"{[round(e['depth'] * 100, 1) for e in (veps or [])]}")
_bar1 = _sig = None
if veps is not None and veps:
    _bar1 = veps[0]["bar"]; _sig = veps[0]["sigma3"]
ok(_bar1 is not None and abs(_bar1 - max(0.20, 0.75 * _sig)) < 1e-12,
   "P8.12 and the bar the gate uses IS max(min_depth, 0.75 x sigma3) — one path, not two",
   f"bar={_bar1} sigma={_sig}")


# ================================================================ P8.15 · ath() stamps its window
print("\n-- P8.15 · ath() names the window it saw; the all-time claim is never guessed")
def _fifteen():
    """True all-time close 74.88 in 2013; the ten-year window's high is 68.47; last close 35.00."""
    d = _weekdays(dt.date(2011, 1, 3), 3900)
    p = []
    for i, day in enumerate(d):
        if day.year <= 2013:   p.append(50.0 + (74.88 - 50.0) * min(i, 780) / 780)
        elif day.year <= 2016: p.append(60.0)
        elif day <= dt.date(2021, 3, 31): p.append(45.0 + (68.47 - 45.0) * (day - dt.date(2017, 1, 3)).days / (dt.date(2021, 3, 31) - dt.date(2017, 1, 3)).days)
        else: p.append(35.0)
    p[780] = 74.88
    p[d.index(dt.date(2021, 3, 31))] = 68.47
    return d, p
AD, AP = _fifteen()
_cut = next(i for i, x in enumerate(AD) if x >= AD[-1] - dt.timedelta(days=3653))
raises(lambda: DD.ath(AD[_cut:], AP[_cut:]), RuntimeError,
       "P8.15 ath() with no `listed` RAISES — max(px) over a ten-year load was returned bare and "
       "published as the ALL-TIME high", "listed")
a10, err = call(lambda: DD.ath(AD[_cut:], AP[_cut:], listed=AD[0]))
ok(err is None and a10 is not None and a10["all_time"] is False and "10-year high" in a10["label"]
   and abs(a10["high"] - 68.47) < 1e-9,
   "P8.15 a ten-year window on a 15-year issuer is stamped a 10-YEAR high, not an all-time one",
   f"{err!r} {a10!r}")
ok(err is None and a10 is not None and a10["window_start"] == AD[_cut] and a10["window_end"] == AD[-1]
   and abs(a10["drawdown"] + 0.4888) < 1e-3,
   "P8.15 and the window it was computed over comes back with it — the -48.9% is now labelled, "
   "where the true all-time drawdown is -53.3%",
   f"{err!r} {a10 and (a10['window_start'], a10['window_end'], round(a10['drawdown'], 4))}")
aall, err = call(lambda: DD.ath(AD, AP, listed=AD[0]))
ok(err is None and aall is not None and aall["all_time"] is True and aall["label"] == "all-time high"
   and abs(aall["high"] - 74.88) < 1e-9 and abs(aall["drawdown"] + 0.5326) < 1e-3,
   "P8.15 the full history IS the all-time high, 74.88 and -53.3%",
   f"{err!r} {aall!r}")


# ================================================================ P8.13 · density, not listing age
print("\n-- P8.13 · the row-count receipt measures DENSITY; a short listing is stamped, not failed")
class _FakeURL:
    """Stands in for public_px's `urllib`. No socket is opened anywhere in this file."""
    payload = ""
    class _Resp:
        def __init__(self, body): self._b = body
        def read(self): return self._b
        def __enter__(self): return self
        def __exit__(self, *a): return False
    class request:
        @staticmethod
        def Request(url, headers=None): return url
        @staticmethod
        def urlopen(req, timeout=None): return _FakeURL._Resp(_FakeURL.payload)

def _feed(days):
    return json.dumps(dict(status=200, data=[dict(t=d.isoformat(), c=100.0 + i * 0.01)
                                             for i, d in enumerate(days)]))

def _trading_days(a, b, skip=26):
    """Weekdays a..b less roughly one holiday in every `skip` — a real exchange calendar's density."""
    out, cur, n = [], a, 0
    while cur <= b:
        if cur.weekday() < 5:
            n += 1
            if n % skip: out.append(cur)
        cur += dt.timedelta(days=1)
    return out

_real_urllib, PX.urllib = PX.urllib, _FakeURL
SPOT_DAYS = _trading_days(dt.date(2018, 4, 3), dt.date(2026, 8, 28))     # listed 2018-04, complete
_FakeURL.payload = _feed(SPOT_DAYS)
sd, err = call(lambda: PX.load_public_px("SPOT", years=10))
ok(err is None and sd is not None and len(sd[0]) == len(SPOT_DAYS),
   "P8.13 SPOT's COMPLETE 8.4-year history loads on a 10Y request — exp = years*251 with a 0.90 "
   "floor demanded 9.0 years of closes and raised 'receipt check FAILED' on a sound series",
   f"{err!r}")
rec, err2 = call(lambda: PX.px_receipt("SPOT", years=10))
ok(err2 is None and rec is not None and rec["span_short"] is True and rec["rows"] == len(SPOT_DAYS)
   and 0.90 <= rec["density"] <= 1.06 and "SHORT WINDOW" in rec["label"],
   "P8.13 and it is STAMPED short — a short history is distinguishable from a gappy one, and "
   "both from a complete one", f"{err2!r} {rec!r}")
FULL_DAYS = _trading_days(dt.date(2016, 8, 26), dt.date(2026, 8, 26))
_FakeURL.payload = _feed(FULL_DAYS)
fd, err = call(lambda: PX.load_public_px("BSXX", years=10))
_frec, err2 = call(lambda: PX.px_receipt("BSXX", years=10))
ok(err is None and err2 is None and _frec is not None and _frec["span_short"] is False
   and "full 10Y window" in _frec["label"],
   "P8.13 a full 10-year issuer is stamped complete, and nothing about that case moved",
   f"{err!r} {err2!r} {_frec!r}")
GAPPY = FULL_DAYS[::2]                        # ten years of span, half the trading days
_FakeURL.payload = _feed(GAPPY)
raises(lambda: PX.load_public_px("GAPY", years=10), RuntimeError,
       "P8.13 a GAPPY ten-year series still raises, and says so in those words — the old message "
       "could not tell a hole from a young listing", "DENSITY receipt check FAILED")
raises(lambda: PX.px_receipt("NEVR", years=10), RuntimeError,
       "P8.13 px_receipt on a series that was never loaded RAISES — an absent receipt is not a "
       "clean one", "no price receipt")
PX.urllib = _real_urllib

# ---------------------------------------------------------------------------
# The SECOND LEG of pass 5, landed from PR #2. Both legs read the same corpus
# under lens L1 without seeing each other, so some checks below re-prove a defect
# the block above also proves, from different evidence. Neither is deleted: two
# independent reproductions of one defect are worth more than one.
# ---------------------------------------------------------------------------
# ================================================================ v64 · the data-layer rows
# Appended in the v64 pass, lens L1. Same standard as everything above: every assertion below
# was run against the stashed v63 originals of drawdowns.py / macro.py / edgar.py / constants.py
# and FAILED there, and passes against the fix. Still no network: the treasury limb drives the
# REAL _fetch/_payload_ok path with a fake curl, and the edgar limb runs on the fixture above.

def _px_series(legs, start=dt.date(2016, 1, 4)):
    """A daily (dates, px) series from [(n_days, end_price)] legs, linear inside each leg."""
    d = [start]; p = [legs[0][1]]
    for n, target in legs[1:]:
        p0 = p[-1]
        for i in range(1, n + 1):
            d.append(d[-1] + dt.timedelta(days=1))
            p.append(p0 + (target - p0) * i / n)
    return d, p


# ---------------------------------------------------------------- P8.11 · recovery is the OWN peak
print("\n-- P8.11 · an episode closes when it regains ITS OWN peak, never the decayed rolling high")
# 105.00 peak -> 52.50 -> a 900-day grind back to 73.50: the rolling trailing-2-year high decays
# onto the rising price, so `dd >= 0` fired while the stock was still ~37% below its peak.
GD, GP = _px_series([(0, 60.0), (560, 105.00), (100, 52.50), (900, 73.50)],
                    start=dt.date(2016, 1, 4))
geps, err = call(lambda: DD.episodes(GD, GP, segment_share_at=_seg_all))
_deep = [e for e in (geps or []) if e["depth"] < -0.45]
ok(err is None and len(_deep) == 1 and _deep[0]["end"] is None and _deep[0]["recovery_days"] is None,
   "P8.11  a -50% drawdown that never regains its peak is NOT completed — it closed on the rolling "
   "trailing-2-year high and reported recovery_days at a price still 37% below the peak",
   f"{err!r} {[(round(e['depth'],3), e['end'], e['recovery_days']) for e in (geps or [])]}")
_PXBY = dict(zip(GD, GP))
ok(err is None and geps is not None and all(_PXBY[e["end"]] >= e["peak"] - 1e-9
                                            for e in geps if e["end"] is not None),
   "P8.11  and every episode that IS completed closed at or above its own peak — rule 210's "
   "analogue takes the worst COMPLETED episode, so an open one entering that set is circular",
   f"{[(e['peak'], e['end'], None if e['end'] is None else _PXBY[e['end']]) for e in (geps or [])]}")
_doc = DD.__doc__ or ""
ok("rolling trailing-2-year high" not in _doc.split("v64 / P8.11")[0],
   "P8.11  the module docstring no longer instructs the rolling-high behaviour the rule forbids",
   _doc[:200])


# ---------------------------------------------------------------- P8.10 · one episode, one high
print("\n-- P8.10 · depth is measured from the episode's OWN peak, so the row reconciles")
# 100.00 on day 0 -> 40.00 on day 784: longer than the 730-day rolling window, which is exactly
# where the frozen peak and the rolling denominator part company.
LD, LP = _px_series([(0, 30.0), (400, 100.00), (784, 40.00), (60, 44.0)],
                    start=dt.date(2016, 6, 1))
leps, err = call(lambda: DD.episodes(LD, LP, segment_share_at=_seg_all))
_worst = max(leps or [], key=lambda e: -e["depth"], default=None)
ok(err is None and _worst is not None and abs(_worst["depth"] - (_worst["trough"] / _worst["peak"] - 1)) < 1e-9,
   "P8.10  depth == trough/peak - 1 exactly — depth was min(p / rolling_2y_high - 1) against a peak "
   "frozen at episode start, so a -60.00% decline printed -58.89% beside its own peak and trough",
   f"{err!r} {None if _worst is None else (_worst['peak'], _worst['trough'], _worst['depth'])}")
ok(err is None and leps is not None
   and all(abs(e["depth"] - (e["trough"] / e["peak"] - 1)) < 1e-9 for e in leps),
   "P8.10  and the invariant holds for EVERY episode in the table, not just the worst",
   f"{[(e['peak'], e['trough'], e['depth']) for e in (leps or [])]}")


# ---------------------------------------------------------------- P8.73 · an unmeasurable sigma
print("\n-- P8.73 · an unmeasurable sigma is None, never the 20% floor wearing a measurement")
# The peak sits 30 bars into the series, so _sigma3 has <= 60 returns and returns nan.
ND, NP = _px_series([(0, 100.0), (30, 130.0), (40, 84.5), (30, 88.0)], start=dt.date(2020, 1, 6))
neps, err = call(lambda: DD.episodes(ND, NP, segment_share_at=_seg_all))
ok(err is None and len(neps or []) == 1 and neps[0]["sigma3"] != neps[0]["sigma3"]
   and neps[0]["bar"] is None and neps[0]["company_leg"] is None,
   "P8.73  bar and company_leg are None when sigma3 is nan — `max(0.20, 0.75*s) if s == s else 0.20` "
   "scored an UNMEASURED sigma as the measured claim 'sigma <= 26.7%' and passed the company leg",
   f"{err!r} {[(e['sigma3'], e['bar'], e['company_leg']) for e in (neps or [])]}")
ntbl, err = call(lambda: DD.episode_table(neps))
ok(err is None and "unmeasurable" in (ntbl or ""),
   "P8.73  and episode_table NAMES it in the bar and leg columns, exactly as P4.17 made rel_depth do",
   f"{err!r} {(ntbl or '')[-220:]}")
meps, err = call(lambda: DD.episodes(SD, SP, segment_share_at=_seg_all))          # the P4.17 series: sigma IS measurable
ok(err is None and meps and all(isinstance(e["company_leg"], bool) and e["bar"] is not None
                                for e in meps),
   "P8.73  a MEASURED sigma still yields a bool leg and a numeric bar — the contract changed only "
   "for the unmeasurable case", f"{err!r} {[(e['bar'], e['company_leg']) for e in (meps or [])]}")


# ---------------------------------------------------------------- P8.76 · the band boundary
print("\n-- P8.76 · a drawdown of exactly 20.00% is IN, and binary floating point does not decide")
BD_ = [dt.date(2022, 1, 3) + dt.timedelta(days=i) for i in range(1300)]
# The peak is the LAST bar before the drop, so sigma3 at that peak is measurable and the bar is
# the 20% floor — this limb is about the boundary, not about P8.73's unmeasurable case.
# v69 / P11.51: "measurable" used to mean 250 flat bars, i.e. a 3-yr sigma read off ten months.
# The flat run is 1150 bars now so the window FITS; the flat prefix opens no episode and the two
# price paths below, the boundary they test and the 20% floor they land on are all unchanged.
BP_ = [90.0] * 1150 + [95.0] * 49 + [100.0] + [80.0] * 100  # 80.0/100.0-1 == -0.19999999999999996
beps, err = call(lambda: DD.episodes(BD_, BP_, segment_share_at=_seg_all))
ok(err is None and len(beps or []) == 1 and abs(beps[0]["depth"] + 0.20) < 1e-9,
   "P8.76  the episode the rule admits AT the 20% boundary is returned — `depth > -min_depth` was "
   "True on -0.19999999999999996 and the pool came back []",
   f"{err!r} {[(e['depth'], e['company_leg']) for e in (beps or [])]}")
ok(err is None and len(beps or []) == 1 and beps[0]["company_leg"] is True,
   "P8.76  and it QUALIFIES on the company leg at the same boundary, consistently with the filter",
   f"{err!r} {[(e['bar'], e['company_leg']) for e in (beps or [])]}")
SP_ = [90.0] * 1150 + [95.0] * 49 + [100.0] + [80.5] * 100  # -19.5%: still OUT
sh, err = call(lambda: DD.episodes(BD_, SP_, segment_share_at=_seg_all))
ok(err is None and sh == [],
   "P8.76  a -19.5% drawdown is still excluded — the fix is a 1e-9 band, not a widened rule",
   f"{err!r} {sh!r}")


# ---------------------------------------------------------------- P8.74 · latest_results_8k's window
print("\n-- P8.74 · latest_results_8k normalises its window like every other windowed function")
FILES["0000-24-0001"] = ["0000-24-0001-index.htm", "ex99-1.htm"]
_want = ("0000-24-0001", "ex99-1.htm")
g0, err = call(lambda: E.latest_results_8k(FIXCIK, "2024-06-01", "2024-06-30"))
ok(err is None and g0 == _want,
   "P8.74  the padded window locates the results 8-K (the control)", f"{g0!r} {err!r}")
raises(lambda: E.latest_results_8k(FIXCIK, "2024-6-1", "2024-06-30"), ValueError,
       "P8.74  '2024-6-1' is REFUSED by name, as form4s/mar_article19/sched13 refuse it — everything "
       "here compares filing dates as STRINGS, so the unpadded date used to exclude the window "
       "lexicographically and raise 'NO item-2.02 8-K' over a filing that was in the list, with its "
       "own '8-Ks seen in that window' evidence line empty and nothing to contradict it",
       "got '2024-6-1'")
g2, err = call(lambda: E.latest_results_8k(FIXCIK, dt.date(2024, 6, 1), dt.date(2024, 6, 30)))
ok(err is None and g2 == _want,
   "P8.74  and a datetime.date is accepted as it is by form4s/mar_article19/sched13 — it raised a "
   "bare TypeError from the `<=`, with no .code for interventions.Handler to route (the P7.6 class)",
   f"{g2!r} {err!r}")
raises(lambda: E.latest_results_8k(FIXCIK, "2024-06-30", "2024-06-01"), ValueError,
       "P8.74  an inverted window is a ValueError naming the two dates, not a silent empty scan",
       "precedes since")


# ---------------------------------------------------------------- P8.72 · the treasury month cache
print("\n-- P8.72 · a treasury month file that GREW since it was cached is re-fetched, or raises")
UST = tempfile.mkdtemp(prefix="test_ust_")
os.environ["SEC_CACHE"] = UST
importlib.reload(M)                            # real _fetch/_payload_ok, cache pointed at UST
_AUG = os.path.join(UST, "ust_202608.xml")
_EARLY = _ust([("2026-08-03", 4.10), ("2026-08-04", 4.21)])
_FULL = _ust([("2026-08-03", 4.10), ("2026-08-04", 4.21), ("2026-08-27", 4.99)])

class _Curl:
    """A curl that writes `body`, or fails like a box with no network. No process is spawned."""
    CalledProcessError = subprocess.CalledProcessError
    body, rc = _FULL, 0
    @staticmethod
    def run(cmd, **kw):
        out = cmd[cmd.index("-o") + 1]
        if _Curl.rc:
            open(out, "w").write("")
            if kw.get("check"):
                raise subprocess.CalledProcessError(_Curl.rc, cmd)
            return subprocess.CompletedProcess(cmd, _Curl.rc)
        open(out, "w", encoding="utf-8").write(_Curl.body)
        return subprocess.CompletedProcess(cmd, 0)

M.subprocess = _Curl
open(_AUG, "w", encoding="utf-8").write(_EARLY)      # a cache written on the 5th of the month
os.utime(_AUG, (dt.datetime(2026, 8, 5).timestamp(),) * 2)
_Curl.rc = 7                                         # ... and no network to refresh it with
_e = call(lambda: M.treasury_10y("2026-08-28"))[1]
ok(isinstance(_e, RuntimeError) and "STALE" in str(_e) and getattr(_e, "code", None) == "macro.treasury_cache_stale",
   "P8.72  a month cache that stops 24 days before as_of RAISES a coded raise when it cannot be "
   "re-fetched — treasury_10y('2026-08-28') served ('2026-08-04', 4.21) out of the cache, and the "
   "monthly file GROWS through the month, so the list was truncated by the CACHE, not by as_of",
   f"{type(_e).__name__ if _e else None}: {str(_e)[:160]}")
open(_AUG, "w", encoding="utf-8").write(_EARLY)      # rewrite: the failed fetch removed it
os.utime(_AUG, (dt.datetime(2026, 8, 5).timestamp(),) * 2)
_Curl.rc, _Curl.body = 0, _FULL                      # network back: the file must be re-fetched
v27, err = call(lambda: M.treasury_10y("2026-08-28"))
ok(err is None and v27 == ("2026-08-27", 4.99),
   "P8.72  with the fetch available it re-fetches and returns the last print AT OR BEFORE as_of — "
   "4.21 vs 4.99 is 78bp of risk-free rate into Ke and every DCF", f"{v27!r} {err!r}")
# v74 / P11.83. THIS WAS ONE ASSERTION AND ITS MESSAGE CREDITED A LIMB IT NEVER EXECUTED. It
# planted the COMPLETE fixture, stamped it 2026-09-02 under the comment "fetched AFTER the month
# closed", and read "a month file fetched after its month CLOSED is still served from cache — it
# cannot grow again". THE MTIME WAS NEVER READ: _FULL's last print is 2026-08-27 and the deadline
# is 2026-08-24, so _month_file_covers returned None from the COVERAGE limb two lines earlier.
# Measured by replacing os.path.getmtime with a function that raises — this fixture passed
# untouched, the SHORT fixture reached the limb and raised. So the mtime limb had NO coverage in
# either direction while appearing to have some, and pass 12 read this message, believed the limb
# was load-bearing and protected, and deferred a BLOCKING fix for a whole pass on it. The two
# statements it conflated are now separate, and the second one is the one that was never made.
open(_AUG, "w", encoding="utf-8").write(_FULL)
os.utime(_AUG, (dt.datetime(2026, 9, 2).timestamp(),) * 2)   # deliberately still set: it must not matter
_Curl.rc = 7                                                  # any fetch now fails
v27b, err = call(lambda: M.treasury_10y("2026-08-28"))
ok(err is None and v27b == ("2026-08-27", 4.99),
   "P8.72/P11.83  a COMPLETE month file is served from cache with no re-fetch — and the reason is "
   "its CONTENTS, its last print 2026-08-27 being at or after the 2026-08-24 deadline, not the "
   "date on the inode. So the fix does not turn every backtest into a re-fetch it has no network "
   "for", f"{v27b!r} {err!r}")
# THE SAME BYTES STAMPED MID-MONTH. Under the deleted limb this was the state that could only be
# rescued by the mtime; it is served here on contents alone, with no network, which is the direct
# demonstration that the limb was carrying nothing.
os.utime(_AUG, (dt.datetime(2026, 8, 5).timestamp(),) * 2)
v27c, err = call(lambda: M.treasury_10y("2026-08-28"))
ok(err is None and v27c == ("2026-08-27", 4.99),
   "P11.83  and the SAME complete file stamped mid-month is served identically — the verdict is a "
   "function of the bytes and of nothing else, so it cannot change when the clock or the "
   "filesystem does", f"{v27c!r} {err!r}")
# THE NEGATIVE CASE, WHICH THE OLD SINGLE ASSERTION NEVER MADE. This is what its message was
# really claiming, and it is the case that matters: a SHORT file is never served, however
# recently it was written. Under the pre-v74 tree this returned ('2026-08-04', 4.21).
open(_AUG, "w", encoding="utf-8").write(_EARLY)
os.utime(_AUG, (dt.datetime(2026, 9, 2).timestamp(),) * 2)   # written after the month closed
v27d, err = call(lambda: M.treasury_10y("2026-08-28"))
ok(v27d is None and isinstance(err, RuntimeError)
   and getattr(err, "code", None) == "macro.treasury_cache_stale",
   "P11.83  a SHORT month file is NEVER served, however recently it was written — the statement "
   "the old assertion's message was making and the one it never tested",
   f"{v27d!r} {type(err).__name__ if err else None}: {str(err)[:120]}")
M.subprocess = _real_sub
os.environ["SEC_CACHE"] = TMP
importlib.reload(M)


# ---------------------------------------------------------------- P8.75 · the peer-beta leg
print("\n-- P8.75 · peer_betas is not a discount-rate source, and the CODE says so now")
_OV = [dict(Symbol="AAA", Beta="1.10", MarketCapitalization="200000000000"),
       dict(Symbol="BBB", Beta="0.90", MarketCapitalization="100000000000")]
_pe = call(lambda: M.peer_betas(_OV))[1]
ok(isinstance(_pe, RuntimeError) and getattr(_pe, "code", None) == "macro.peer_betas_deleted",
   "P8.75  peer_betas RAISES a coded raise instead of returning a third industry-beta estimate — "
   "P6.6 struck the leg from four prose sites and left the function shipping, so a leg following "
   "the code built a three-source composite where every rule pins two",
   f"{type(_pe).__name__ if _pe else None}: {str(_pe)[:160]}")
_psrc = inspect.getsource(M.peer_betas)
ok("NOT A DISCOUNT-RATE SOURCE" in inspect.getsource(M).split("def peer_betas")[0][-400:]
   and "THIRD industry-beta source" not in _psrc.split("It used to be documented")[0],
   "P8.75  and the docstring no longer titles it the THIRD industry-beta source a run should "
   "'report all three' of", _psrc[:220])
ok(hasattr(M, "peer_betas"),
   "P8.75  the function is NOT deleted — C11 fails a build on a token that vanishes with no "
   "deletion marker, and the raise IS the marker")


# ---------------------------------------------------------------- P8.16 · the Alpha Vantage budget
print("\n-- P8.16 · the free-tier 25 is per DAY and the run ceiling is 5")
ok(getattr(K, "AV_CALLS_PER_DAY", None) == 25 and getattr(K, "AV_CALLS_PER_RUN_CEILING", None) == 5,
   "P8.16  both budgets exist, each named for its own denominator — data-sources.md:284's per-DAY "
   "25 was declared as AV_CALLS_PER_RUN, 5x the hard per-run ceiling on line 291",
   f"day={getattr(K, 'AV_CALLS_PER_DAY', None)!r} run={getattr(K, 'AV_CALLS_PER_RUN_CEILING', None)!r}")
ok(not hasattr(K, "AV_CALLS_PER_RUN"),
   "P8.16  and the mis-denominated name is gone, so no caller can size a run off a day's quota",
   f"{getattr(K, 'AV_CALLS_PER_RUN', None)!r}")


# ---------------------------------------------------------------- P8.77 · the n/m haircut comment
print("\n-- P8.77 · the zero-leg haircut multiplies E, not the score")
_E, _Q = 7.0, 5.0
_full = K.W_E * _E + K.W_Q * _Q                                  # 6.40
_zero = K.W_E * (_E * K._E_DEFINED) + K.W_Q * _Q                 # 5.665
ok(abs(_full - 6.40) < 1e-9 and abs(_zero - 5.665) < 1e-9 and abs(_zero / _full - 0.885) < 0.001,
   "P8.77  the arithmetic: at E 7.0 / Q 5.0 the zero-leg score is 5.665, a factor of 0.885 of the "
   "score — 0.85 is the factor on E, and Q does not move", f"{_full} -> {_zero}")
_ksrc = inspect.getsource(K)
# The INSTRUCTION is what the note says before the v64 marker; what follows the marker is the
# past-tense description of the defect, and it quotes the old claim, so it is stripped before the
# check — a grep that cannot tell an instruction from a description of a defect proves nothing.
_kbefore, _kmark, _kafter = _ksrc.partition("# v64 / P8.77")
ok(bool(_kmark) and "multiplies the WHOLE score" not in _kbefore
   and "E, not the score" in _kbefore and "0.885" in _kafter,
   "P8.77  and the comment says so: it claimed the haircut multiplies the WHOLE score by 0.85, "
   "overstating by 0.225 points of score and contradicting line 16 of its own file and SKILL.md:87",
   _kbefore[_kbefore.find("NOTE the consequence"):][:200])


# ---------------------------------------------------------------------------
# v66 · pass 6, lens L2 (failure modes and silent defaults). Rows P9.9-P9.25.
# Same standard as everything above: every assertion below was run against the stashed v65
# originals of drawdowns.py / macro.py / public_px.py / xbrl.py / edgar.py / constants.py and
# FAILED there, and passes against the fix. Still no network anywhere: the treasury limb drives
# the REAL _fetch/_payload_ok with a fake curl, the edgar limb runs on the fixture above, and the
# price limbs are synthetic series shaped from the measurement recorded in pipeline/defects.py.
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------- P9.9 · the staleness gate closes
print("\n-- P9.9 · the RE-FETCHED treasury payload is re-tested, and the deadline is satisfiable")
UST9 = tempfile.mkdtemp(prefix="test_ust9_")
os.environ["SEC_CACHE"] = UST9
importlib.reload(M)
_AUG9 = os.path.join(UST9, "ust_202608.xml")
_SHORT9 = _ust([("2026-08-03", 4.10), ("2026-08-04", 4.21)])
_FULL9 = _ust([("2026-08-03", 4.10), ("2026-08-04", 4.21), ("2026-08-27", 4.99)])

class _Curl9:
    """A curl that writes `body`, or fails like a box with no network. No process is spawned."""
    CalledProcessError = subprocess.CalledProcessError
    body, rc = _SHORT9, 0
    @staticmethod
    def run(cmd, **kw):
        out = cmd[cmd.index("-o") + 1]
        if _Curl9.rc:
            open(out, "w").write("")
            if kw.get("check"):
                raise subprocess.CalledProcessError(_Curl9.rc, cmd)
            return subprocess.CompletedProcess(cmd, _Curl9.rc)
        open(out, "w", encoding="utf-8").write(_Curl9.body)
        return subprocess.CompletedProcess(cmd, 0)

M.subprocess = _Curl9
open(_AUG9, "w", encoding="utf-8").write(_SHORT9)          # cached on the 5th, stops 2026-08-04
os.utime(_AUG9, (dt.datetime(2026, 8, 5).timestamp(),) * 2)
_Curl9.rc, _Curl9.body = 0, _SHORT9                        # the network is UP and serves the SAME file
_e9 = call(lambda: M.treasury_10y("2026-08-28"))
ok(isinstance(_e9[1], RuntimeError) and getattr(_e9[1], "code", None) == "macro.treasury_cache_stale",
   "P9.9  a re-fetched treasury month file is RE-TESTED, never served on the marker alone — the "
   "staleness verdict was computed BEFORE _download and never re-applied, so with the network UP "
   "the gate's whole effect was to download the same short file and serve it: "
   "treasury_10y('2026-08-28') returned ('2026-08-04', 4.2) with no raise, up to 79bp of risk-free "
   "rate into Ke and every DCF",
   f"{_e9[0]!r} {type(_e9[1]).__name__ if _e9[1] else None}: {str(_e9[1])[:160]}")
ok(_e9[1] is not None and "STILL short" in str(_e9[1]),
   "P9.9  and the raise says which half fired — the re-fetch SUCCEEDED and came back short, which "
   "is a different instruction to the operator than 'the re-fetch failed'", f"{str(_e9[1])[:200]}")
open(_AUG9, "w", encoding="utf-8").write(_FULL9)            # covers through the last business day
os.utime(_AUG9, (dt.datetime(2026, 8, 27).timestamp(),) * 2)
_Curl9.rc = 7                                               # ... and no network at all
v9, err = call(lambda: M.treasury_10y("2026-08-28"))
ok(err is None and v9 == ("2026-08-27", 4.99),
   "P9.9  a same-day run is not permanently stale: the deadline allows the publication lag (the "
   "curve posts ~6pm ET) plus a weekend, so a file carrying the last business day's print is "
   "SERVED. min(as_of, month end) exactly could never be met and would have re-fetched forever",
   f"{v9!r} {err!r}")
_dl, err = call(lambda: (M._coverage_deadline(dt.date(2026, 8, 28), "202608"),
                         M._coverage_deadline(dt.date(2026, 8, 2), "202608")))
ok(err is None and _dl == (dt.date(2026, 8, 24), None),
   "P9.9  the deadline is stated, not a hidden tolerance: 4 calendar days back from min(as_of, "
   "month end), and None in the first days of a month where the file may legitimately be empty "
   "and treasury_10y's prior-month fallback owns the answer", f"{_dl!r} {err!r}")
_Curl9.rc = 0
M.subprocess = _real_sub
os.environ["SEC_CACHE"] = TMP
importlib.reload(M)


# ---------------------------------------------------------------- P9.17 · every macro raise is coded
print("\n-- P9.17 · nine of eleven raises in the module that DEFINES MacroRaise carried no .code")
import ast as _ast
_mtree = _ast.parse(inspect.getsource(M))
_uncoded = []
for _n in _ast.walk(_mtree):
    if isinstance(_n, _ast.Raise) and _n.exc is not None:
        _f = _n.exc.func if isinstance(_n.exc, _ast.Call) else _n.exc
        _nm = getattr(_f, "id", None) or getattr(_f, "attr", None)
        if _nm not in ("MacroRaise", "MacroValueRaise"):
            _uncoded.append((_nm, _n.lineno))
ok(_uncoded == [],
   "P9.17  every raise in macro.py carries a .code — the AST is read, not the text, so a comment "
   "quoting the old bare RuntimeError cannot pass this. Nine sites were uncoded, so an as_of type "
   "error, an ERP regex miss and a treasury.gov fetch failure on three tickers landed in ONE "
   "'unclassified' bucket and promotion_report emitted a single row with n=3",
   f"{_uncoded!r}")
_c1 = call(lambda: M.treasury_series(None))[1]
ok(isinstance(_c1, ValueError) and getattr(_c1, "code", None) == "macro.as_of_invalid",
   "P9.17  the as_of refusal is still a ValueError — every caller and test catches ValueError — "
   "and it is classified now", f"{type(_c1).__name__}: {getattr(_c1, 'code', None)!r}")
M._get = lambda url, name, expect=None: '<?xml version="1.0"?><feed><d:NEW_DATE>2026-03-02</d:NEW_DATE></feed>'
_c2 = call(lambda: M.treasury_series("2026-03-31"))[1]
ok(getattr(_c2, "code", None) == "macro.treasury_feed_shape",
   "P9.17  a feed-shape change carries its own code, not the fetch failure's",
   f"{type(_c2).__name__}: {getattr(_c2, 'code', None)!r}")
M._get = lambda url, name, expect=None: _ust([("2026-03-02", 4.10)])
_c3 = call(lambda: M.treasury_10y("2026-02-01"))[1]
ok(getattr(_c3, "code", None) == "macro.treasury_no_print",
   "P9.17  and so does 'no 10-year print at or before as_of', in the input that reprices every "
   "scenario", f"{type(_c3).__name__}: {getattr(_c3, 'code', None)!r}")
M._get = lambda url, name, expect=None: "<html><body>Damodaran, reorganised. No ERP sentence.</body></html>"
_c4 = call(M.damodaran_erp)[1]
ok(getattr(_c4, "code", None) == "macro.erp_line_not_matched",
   "P9.17  a page WORDING change and a network outage are different codes now — they need "
   "opposite interventions", f"{type(_c4).__name__}: {getattr(_c4, 'code', None)!r}")
M._get = lambda url, name, expect=None: "<html><body>unlevered beta table, no vintage line</body></html>"
_c5 = call(lambda: M.damodaran_betas(r"Software"))[1]
ok(getattr(_c5, "code", None) == "macro.betas_vintage_missing",
   "P9.17  an UNDATED beta table is its own code", f"{type(_c5).__name__}: {getattr(_c5, 'code', None)!r}")
M._get = lambda url, name, expect=None: ("<html><body>Data used is as of January 2026"
                                         "<table><tr><td>Air Transport</td><td>1</td></tr></table></body></html>")
_c6 = call(lambda: M.damodaran_betas(r"Semiconductor"))[1]
ok(getattr(_c6, "code", None) == "macro.betas_industry_unmatched",
   "P9.17  and an industry pattern that matches nothing is a DIFFERENT code from a missing vintage: "
   "one is the caller's pattern, the other is the page",
   f"{type(_c6).__name__}: {getattr(_c6, 'code', None)!r}")
importlib.reload(M)
_C9 = tempfile.mkdtemp(prefix="test_macro9_")
M._C = os.path.join(_C9, "nope.txt")
open(M._C, "w").write("not a directory")
_c7 = call(M._ensure_cache)[1]
ok(getattr(_c7, "code", None) == "macro.cache_unwritable" and getattr(_c7, "klass", None) == "ENVIRONMENT",
   "P9.17  an unwritable cache is coded ENVIRONMENT, so it stops being counted against data "
   "defects in the same promotion bucket", f"{type(_c7).__name__}: {getattr(_c7, 'code', None)!r}")
importlib.reload(M)


# ---------------------------------------------------------------- P9.10 · the unmeasured market leg
print("\n-- P9.10 · an unmeasurable benchmark is None, and an episode is never deleted on it")
def _vol45():
    """~45% trailing sigma (bar 33.8%) with ONE -30% drawdown: the register's measured shape — the
    episode fails its own company bar and lives or dies on the market leg.

    v69: the alternating tops were EXACTLY equal here too, so the -30% episode's peak_date resolved
    to a tied bar two years earlier (2019-01-30 for an episode that starts 2021-01-27) and the bar
    this fixture is named for was read as of the wrong date. `_DRIFT` makes each top strictly
    higher, so the episode's peak is its own peak and sigma 45.1% / bar 33.8% is measured where the
    docstring says it is. No assertion below moved."""
    _DRIFT = 1e-4
    p = [100.0 * (1 + _DRIFT * i) * (1.02876 if i % 2 == 0 else 1.0) for i in range(800)]
    if p[-1] < p[-2]: p.append(p[-2] * (1 + _DRIFT))
    k = p[-1]
    p += [k * (1 - 0.30 * (i + 1) / 100) for i in range(100)]
    p += [p[-1]] * 60
    return _weekdays(dt.date(2018, 1, 3), len(p)), p
WD, WP = _vol45()
_deep_i = len(WP) - 161            # the last bar before the -30% leg begins
def _bench_for(d, drop_from, drop_over=100, drop=0.08):
    bp = []
    for i in range(len(d)):
        if i <= drop_from: bp.append(100.0)
        elif i <= drop_from + drop_over: bp.append(100.0 * (1 - drop * (i - drop_from) / drop_over))
        else: bp.append(100.0 * (1 - drop))
    return list(d), bp
BWD, BWP = _bench_for(WD, _deep_i)
wb, err = call(lambda: DD.episodes(WD, WP, BWD, BWP, bench_bar=0.05, segment_share_at=_seg_all))
_w30 = [e for e in (wb or []) if e["depth"] < -0.25]
ok(err is None and len(_w30) == 1 and _w30[0]["market_leg"] is True,
   "P9.10  (control) WITH a benchmark the -30% episode is in the pool on the market leg — this is "
   "the episode the no-benchmark call used to delete", f"{err!r} {[(round(e['depth'],4), e['company_leg'], e['market_leg']) for e in (wb or [])]}")
_wn = call(lambda: DD.episodes(WD, WP, segment_share_at=_seg_all))
ok(isinstance(_wn[1], RuntimeError)
   and getattr(_wn[1], "code", None) == "drawdowns.market_leg_unmeasurable",
   "P9.10  an UNMEASURABLE benchmark leg is None, never False — with no benchmark the same "
   "-30% episode was scored 'the market leg did not fire' and DELETED from the pool, and nothing "
   "in the return said an episode had gone on an unmeasured limb. Rule 210's analogue is the worst "
   "COMPLETED episode's depth and rule 40c's trough reads the same pool, so it REFUSES instead",
   f"{_wn[0]!r} {type(_wn[1]).__name__ if _wn[1] else None}: {str(_wn[1])[:160]}")
_wc, err = call(lambda: DD.episodes(WD, WP, company_leg_only=True, segment_share_at=_seg_all))
# v67 / P10.18: this read `DD.exclusions()` — the bare, unkeyed read. By this point in the suite a
# dozen other subjects have run episodes(), and the receipt of the last of them is exactly what the
# unkeyed read used to hand back; the series is named now, which is what makes this assertion about
# THIS run. The assertion itself is P9.10's, unchanged.
_wx, err2 = call(lambda: DD.exclusions(WD, WP))
ok(err is None and err2 is None and _wx is not None
   and any(b["depth"] < -0.25 and b["market_leg"] is None for b in _wx),
   "P9.10  and the caller who STATES the pool is company-leg-only gets it, with the undecided "
   "episodes in a receipt rather than deleted in silence",
   f"{err!r} {err2!r} {None if _wx is None else [(round(b['depth'],4), b['market_leg']) for b in _wx][:4]}")
veps2, err = call(lambda: DD.episodes(VD, VP, segment_share_at=_seg_all))          # the P8.12 series, no benchmark
ok(err is None and veps2 and all(e["market_leg"] is None for e in veps2),
   "P9.10  every returned episode carries market_leg=None where no benchmark measured it — it "
   "read False, one line below P8.73's fix for sigma and one line above P4.17's for rel_depth",
   f"{err!r} {[(round(e['depth'],3), e['company_leg'], e['market_leg']) for e in (veps2 or [])]}")
_vt, err = call(lambda: DD.episode_table(veps2))
ok(err is None and "market n/m" in (_vt or ""),
   "P9.10  and episode_table NAMES the unmeasured market leg, where an empty cell used to mean "
   "both 'measured and did not fire' and 'never measured'", f"{err!r} {(_vt or '')[-200:]}")


# ---------------------------------------------------------------- P9.11 · a benchmark that does not span
print("\n-- P9.11 · a benchmark export starting inside the episode measures nothing about it")
ED, EP = _px_series([(0, 60.0), (300, 100.0), (60, 75.0), (200, 105.0)], start=dt.date(2020, 1, 6))
_pk = EP.index(100.0)
FULLD, FULLP = list(ED), [100.0 if i <= _pk else (100.0 * (1 - 0.12 * min((i - _pk) / 60.0, 1.0)))
                          for i in range(len(ED))]
_start_in = _pk + 57                                   # the export starts 3 bars before the trough
PARTD, PARTP = FULLD[_start_in:], FULLP[_start_in:]
efull, err = call(lambda: DD.episodes(ED, EP, FULLD, FULLP, bench_bar=0.05, segment_share_at=_seg_all))
_ef = (efull or [None])[0]
ok(err is None and _ef is not None and _ef["market_leg"] is True
   and abs(_ef["bench_mdd"] + 0.12) < 5e-3 and _ef["rel_depth"] is not None,
   "P9.11  (control) a benchmark that SPANS the episode measures it: bmdd -12%, market leg fires, "
   "relative depth is a number", f"{err!r} {_ef and (round(_ef['bench_mdd'], 4), _ef['market_leg'], _ef['rel_depth'])}")
epart, err = call(lambda: DD.episodes(ED, EP, PARTD, PARTP, bench_bar=0.05, segment_share_at=_seg_all))
_ep = (epart or [None])[0]
ok(err is None and _ep is not None and _ep["bench_mdd"] != _ep["bench_mdd"]
   and _ep["market_leg"] is None and _ep["rel_depth"] is None,
   "P9.11  a benchmark that does not SPAN the episode measures nothing about it — it took whatever "
   "bars fell inside the window and measured from the first AVAILABLE one, so three days of "
   "benchmark came back as bench_move -0.02 / market_leg False and the RELATIVE depth printed "
   "-22.45% where the true figure is -12.45%. Only the EMPTY case reached P4.17's honest n/a path",
   f"{err!r} {_ep and (_ep['bench_move'], _ep['bench_mdd'], _ep['market_leg'], _ep['rel_depth'])}")
_pt, err = call(lambda: DD.episode_table(epart))
ok(err is None and "n/a (no benchmark)" in (_pt or ""),
   "P9.11  and the table prints n/a in both benchmark columns rather than a number computed on "
   "three bars", f"{err!r} {(_pt or '')[-200:]}")


# ---------------------------------------------------------------- P9.18 · the market bar is stated
print("\n-- P9.18 · bench_bar is research.md:17's index-membership decision, not a default")
QD, QP = _px_series([(0, 90.0), (200, 100.0), (40, 87.6), (150, 101.0)], start=dt.date(2021, 1, 4))
_qpk = QP.index(100.0)
QBD, QBP = list(QD), [100.0 if i <= _qpk else (100.0 * (1 - 0.065 * min((i - _qpk) / 40.0, 1.0)))
                      for i in range(len(QD))]
_qn = call(lambda: DD.episodes(QD, QP, QBD, QBP, segment_share_at=_seg_all))
ok(isinstance(_qn[1], RuntimeError) and getattr(_qn[1], "code", None) == "drawdowns.bench_bar_unstated",
   "P9.18  bench_bar is STATED by the caller or refused — it defaulted to 0.05 with no knowledge "
   "of WHICH benchmark was passed, while research.md:17 sets 8% for QQQ where the issuer is IN "
   "that index and 5% for SPY, and this CLI passed a QQQ file at the 5% default while "
   "public_px.py:11 documents 0.08: two callers in the corpus, two different bars",
   f"{_qn[0]!r} {type(_qn[1]).__name__ if _qn[1] else None}: {str(_qn[1])[:160]}")
q5, err = call(lambda: DD.episodes(QD, QP, QBD, QBP, bench_bar=0.05, segment_share_at=_seg_all))
q8, err8 = call(lambda: DD.episodes(QD, QP, QBD, QBP, bench_bar=0.08, segment_share_at=_seg_all))
ok(err is None and err8 is None and len(q5 or []) == 1 and q5[0]["market_leg"] is True
   and q8 == [] and q5[0].get("bench_bar") == 0.05,
   "P9.18  and the bar decides whether the episode EXISTS: a -6.5% benchmark drawdown against a "
   "-12.4% stock is in the pool at 0.05 and out at 0.08, so the bar applied is recorded on the row",
   f"{err!r} {err8!r} {[(round(e['depth'],4), e['market_leg'], e.get('bench_bar')) for e in (q5 or [])]} {q8!r}")


# ---------------------------------------------------------------- P9.13 · the density receipt
print("\n-- P9.13 · load_factset_px measures DENSITY, the same receipt as its sibling loader")
def _xlsx(rows):
    class _S:
        def iter_rows(self, values_only=True): return iter(rows)
    class _B:
        worksheets = [_S()]
    return lambda *a, **k: _B()
_WEEKLY = [("Date", "Price")] + [(dt.date(2016, 8, 29) + dt.timedelta(days=7 * i), 100.0 + i)
                                 for i in range(522)]          # 522 rows across 9.98 years
DD.load_workbook = _xlsx(_WEEKLY)
raises(lambda: DD.load_factset_px("weekly.xlsx"), RuntimeError,
       "P9.13  load_factset_px applies public_px's DENSITY receipt, not a row-count floor — 522 "
       "rows spanning 9.98 years (density 0.21) loaded CLEAN through `if len(data) <= 200`, and "
       "_sigma3 annualises by sqrt(252) whatever the sampling interval, so a weekly-sampled "
       "30%-sigma name reads sigma3 0.667 and a bar of 50.0% and every drawdown between 22% and "
       "50% stops qualifying — episodes() comes back [] as though the stock had never fallen",
       "DENSITY receipt check FAILED")
_SHORTD = [d for d in (dt.date(2026, 1, 1) + dt.timedelta(days=i) for i in range(182))
           if d.weekday() < 5]
DD.load_workbook = _xlsx([("Date", "Price")] + [(d, 100.0 + i) for i, d in enumerate(_SHORTD)])
_sd, err = call(lambda: DD.load_factset_px("short_dense.xlsx"))
ok(err is None and _sd is not None and len(_sd[0]) == len(_SHORTD),
   "P9.13  and a SHORT BUT DENSE export loads, which is the same direction P8.13 fixed in "
   "public_px — the two loaders disagreed about whether a short export is fatal in both "
   "directions, and drawdowns.py's own comment says they must not",
   f"{err!r} {len(_SHORTD)} rows")


# ---------------------------------------------------------------- P9.23 · every print date answered
print("\n-- P9.23 · a print date the series cannot answer for comes back NAMED, never dropped")
RCD = [dt.date(2025, 6, 2) + dt.timedelta(days=i) for i in range(120)]
RCP = [100.0 + i * 0.1 for i in range(120)]
_asked = [RCD[2].isoformat(), RCD[40].isoformat(), RCD[80].isoformat(), "2027-01-04"]
rc9, err = call(lambda: DD.reaction_cycles(RCD, RCP, _asked))
ok(err is None and rc9 is not None and len(rc9) == len(_asked)
   and [r["requested"] for r in rc9] == _asked,
   "P9.23  every print date comes back, answered or NAMED — `if i >= len(dates) or i < k + 1: "
   "continue` produced NO ROW AT ALL and no marker, so 4 print dates went in and 2 rows came out "
   "with the caller unable to tell which dates had been answered; that fires on the MOST RECENT "
   "print, the one the memo leads with, whenever the price load lags the release by a day",
   f"{err!r} {[(r.get('requested'), r.get('date')) for r in (rc9 or [])]}")
ok(err is None and rc9 is not None and len(rc9) == 4
   and rc9[0]["date"] is None and "n/m" in (rc9[0]["note"] or "")
   and rc9[3]["date"] is None and "after it" in (rc9[3]["note"] or "")
   and rc9[1]["post"] is not None,
   "P9.23  and each unanswerable one says WHY — before the series' first k+1 bars, or after its "
   "last close — while the answerable ones are unchanged",
   f"{err!r} {[(r.get('date'), r.get('note')) for r in (rc9 or [])]}")


# ---------------------------------------------------------------- P9.16 · the split factor is checked
print("\n-- P9.16 · a declared split date is not a blanket amnesty for any magnitude")
SD9 = [dt.date(2026, 1, 5) + dt.timedelta(days=i) for i in range(10)]
_SPLITS = [(dt.date(2026, 1, 10), 2.0)]                  # a declared 2:1 on 2026-01-10
_P_2FOR1_THEN_CRASH = [100.0] * 5 + [50.0] + [50.0] + [32.5] * 3      # 2:1, then -35% on 01-12
raises(lambda: PX.split_guard("WDCX", SD9, _P_2FOR1_THEN_CRASH, splits=_SPLITS), RuntimeError,
       "P9.16  a declared split explains its own MAGNITUDE or nothing — a 2:1 on 2026-01-10 plus an "
       "unexplained -35% collapse on 2026-01-12 returned [], the clean series this docstring "
       "defines, because `unexplained` dropped any flag within 2 days of a known split date and "
       "the FACTOR the caller passed was never compared against the observed gap",
       "unexplained >25%")
_P_95 = [100.0] * 5 + [5.0] * 5                          # -95% ON the declared 2:1 date
raises(lambda: PX.split_guard("WDCX", SD9, _P_95, splits=_SPLITS), RuntimeError,
       "P9.16  and a -95% move ON the declared 2:1 date raises at SPLIT_GUARD_TOL — the amnesty "
       "excused any magnitude at all on the ex-date",
       "unexplained >25%")
_P_15 = [100.0] * 5 + [85.0] * 5                          # -15%: in the severance band, not a 2:1
_s15, err = call(lambda: PX.split_guard("WDCX", SD9, _P_15, splits=_SPLITS))
ok(err is None and isinstance(_s15, list) and len(_s15) == 1 and "SEVER" in _s15[0]["action"],
   "P9.16  a -15% gap on the declared 2:1 date is RETURNED for severance, not amnestied: rule 216 "
   "severs a distribution or spin landing on or beside a split, and split_guard is MANDATORY "
   "before episodes()", f"{_s15!r} {err!r}")
_P_CLEAN = [100.0] * 5 + [50.0] * 5
_sc, err = call(lambda: PX.split_guard("WDCX", SD9, _P_CLEAN, splits=_SPLITS))
ok(err is None and _sc == [],
   "P9.16  (control) the actual 2:1 IS explained — the residual with the declared factor divided "
   "out is held to this module's own flag threshold, so no new tolerance is invented",
   f"{_sc!r} {err!r}")
raises(lambda: PX.split_guard("WDCX", SD9, _P_95, splits=[(dt.date(2026, 1, 10),)]), RuntimeError,
       "P9.16  and a declared split with NO factor is refused rather than honoured — a bare date is "
       "the blanket amnesty itself", "no factor")


# ---------------------------------------------------------------- P9.14 · a tag with no facts
print("\n-- P9.14 · resolve() finds the DATA, not merely the tag, and coverage counts what it tested")
import xbrl as X                                                     # noqa: E402
_REV0, _REV1 = X.CONCEPTS["revenue"][0], X.CONCEPTS["revenue"][1]
_EMPTY_FACTS = {"facts": {"us-gaap": {
    _REV0: {"units": {"USD": []}},
    _REV1: {"units": {"USD": [{"end": "2026-03-31", "val": 9000000, "fy": 2026}]}}}}}
_r14, err = call(lambda: X.resolve(_EMPTY_FACTS, "revenue"))
ok(err is None and _r14 is not None and _r14[1] == _REV1 and len(_r14[2]) == 1,
   "P9.14  a tag with zero facts is not a resolution — resolve() returned the FIRST candidate "
   "merely PRESENT in the payload, so a declared-but-unpopulated tag shadowed the populated "
   "fallback and the fallback was unreachable: 'a resolver that finds the TAG but not the DATA', "
   "the P-C13/POOL defect the coverage() docstring says v37 closed",
   f"{err!r} {None if _r14 is None else (_r14[1], len(_r14[2]))}")
_cov14, err = call(lambda: X.coverage(_EMPTY_FACTS))
ok(err is None and _cov14 is not None and _cov14["detail"]["revenue"]["tag"] == _REV1
   and _cov14["detail"]["revenue"]["n"] == 1,
   "P9.14  so coverage()'s detail row names the tag that carries the 9,000,000, not the empty one "
   "it used to report as resolved", f"{err!r} {_cov14 and _cov14['detail']['revenue']}")
_UNDATED = {"facts": {"us-gaap": {
    _REV1: {"units": {"USD": [{"val": 1.0, "fy": 2026}]}},
    X.CONCEPTS["ebit"][0]: {"units": {"USD": [{"val": 2.0, "fy": 2026}]}}}}}
_cu, err = call(lambda: X.coverage(_UNDATED))
ok(err is None and _cu is not None and _cu["latest_reported_period"] is None
   and _cu.get("staleness_tested") is False and sorted(_cu.get("undated", [])) == ["ebit", "revenue"]
   and _cu["resolved"] == len(X.CONCEPTS) - len(_cu["missing"]) - len(_cu.get("undated", [])),
   "P9.14  and a concept whose points carry no `end` is UNDATED, counted OUT of resolved and "
   "named — the staleness limb was guarded by `if v and v['latest_end']`, which such a concept "
   "can never satisfy, so the whole test silently did not run and the receipt was "
   "indistinguishable from 'nothing is stale' while resolved counted it",
   f"{err!r} {_cu and (_cu['resolved'], _cu.get('undated'), _cu.get('staleness_tested'))}")


# ---------------------------------------------------------------- P9.19 · the selftest denominator
print("\n-- P9.19 · a conformance row with no floor on its denominator passes on 0 == 0")
import f1_engine as _FE                                              # noqa: E402
# conformance_report() EXECUTES edgar.filing_files (v66 / P9.20), and this suite replaced that
# attribute wholesale at the top of the file; the shipped function is what the gate must be asked
# about, so it is put back for the duration of these two calls.
_stub_ff, E.filing_files = E.filing_files, _REAL_FILING_FILES
_real_selftest, _FE.selftest = _FE.selftest, lambda: []
_rep, _okk = call(lambda: K.conformance_report())[0] or ("", None)
_FE.selftest = _real_selftest
ok(_okk is False and "ONLY 0 CONTROL(S) RAN" in _rep,
   "P9.19  an EMPTY selftest is not a PASS — the row was chk(..., n_ok == len(sub), ...) with no "
   "floor on the denominator, so 0 == 0 printed PASS while the detail string went on naming all "
   "six controls by name, and under rule 214 a FAIL stops the run so a vacuous PASS is what lets "
   "the run proceed with the controls unverified",
   f"ok={_okk!r} {[l for l in _rep.splitlines() if 'selftest' in l]}")
_rep2, _ok2 = K.conformance_report()
E.filing_files = _stub_ff
ok(_ok2 is True and "12/12 against a floor of" in _rep2,
   "P9.19  and the real selftest still passes, for the right reason: 12 controls against the "
   "floor of 6 the row's own detail names", f"{_ok2!r} {[l for l in _rep2.splitlines() if 'selftest' in l]}")


# ---------------------------------------------------------------- P9.20 · the swallowed environment
print("\n-- P9.20 · a bad SEC_CACHE must not delete the two rows standing over the silent-failure fixes")
_etree = _ast.parse(inspect.getsource(E))
_import_makedirs = [n.lineno for n in _etree.body
                    if not isinstance(n, (_ast.FunctionDef, _ast.AsyncFunctionDef, _ast.ClassDef))
                    for x in _ast.walk(n) if isinstance(x, _ast.Call)
                    and getattr(getattr(x.func, "value", None), "id", None) == "os"
                    and getattr(x.func, "attr", None) == "makedirs"]
ok(_import_makedirs == [],
   "P9.20  a bad SEC_CACHE no longer deletes the edgar guarantees: the makedirs is off the IMPORT "
   "line (the AST is read, not the text), where macro moved its own under P4.14 — `import edgar` "
   "raised for ANY bad SEC_CACHE, not merely an unwritable one",
   f"module-level os.makedirs at lines {_import_makedirs}")
_probe = (
    "import sys\n"
    f"sys.path.insert(0, {SCRIPTS!r})\n"
    "import constants\n"
    "rep, ok = constants.conformance_report()\n"
    "print('SKIPPED' if 'SKIP  edgar' in rep else 'RAN', ok,\n"
    "      'filing_files' in rep and 'exhibit_text' in rep)\n")
_env = dict(os.environ, SEC_CACHE="/proc/nope/edgar")
_pr = subprocess.run([sys.executable, "-c", _probe], capture_output=True, text=True, env=_env)
ok(_pr.stdout.strip() == "RAN True True",
   "P9.20  with SEC_CACHE=/proc/nope/edgar the two rows RUN — the `except (OSError, "
   "PermissionError): skip(...)` swallowed the import-time FileNotFoundError and a SKIP never "
   "sets ok = False, so the gate printed PASS with the v32 silent-[] fix and the P-C14 "
   "silent-None fix unverified", f"{_pr.stdout.strip()!r} {_pr.stderr[-200:]!r}")
_ktree = _ast.parse(inspect.getsource(K))
_skip_calls = [n.lineno for n in _ast.walk(_ktree)
               if isinstance(n, _ast.Call) and getattr(n.func, "id", None) == "skip"]
ok(_skip_calls == [],
   "P9.20  and no guarantee routes through skip() any more (the AST again, so the status's own "
   "docstring cannot pass this): an unverifiable guarantee is a FAIL, which is exactly what rule "
   "214 is for", f"skip() called at lines {_skip_calls}")


# ================================================================ the edgar fixtures for P9.12-P9.25
def _f4_raw(owner, blocks, footnotes=()):
    """A Form 4 whose transaction blocks are written VERBATIM — the P4.12 helper always writes
    every element, which is why the absent-element cases below were never reachable."""
    own = f"<reportingOwnerId><rptOwnerName>{owner}</rptOwnerName></reportingOwnerId>"
    fns = "".join(f'<footnote id="{i}">{t}</footnote>' for i, t in footnotes)
    return ('<?xml version="1.0"?><ownershipDocument><reportingOwner>' + own +
            "<reportingOwnerRelationship><officerTitle>EVP</officerTitle></reportingOwnerRelationship>"
            "</reportingOwner><nonDerivativeTable>" +
            "".join(f"<nonDerivativeTransaction>{b}</nonDerivativeTransaction>" for b in blocks) +
            f"</nonDerivativeTable><footnotes>{fns}</footnotes></ownershipDocument>")

_TX_NOFLAG = ("<transactionDate><value>2026-06-11</value></transactionDate>"
              "<transactionCoding><transactionCode>S</transactionCode></transactionCoding>"
              "<transactionAmounts><transactionShares><value>500</value></transactionShares>"
              "<transactionPricePerShare><value>10.00</value></transactionPricePerShare>"
              "<transactionAcquiredDisposedCode><value>D</value></transactionAcquiredDisposedCode>"
              "</transactionAmounts>"
              '<footnoteId id="F1"/>')
_TX_NOSHARES = ("<transactionDate><value>2026-06-11</value></transactionDate>"
                "<transactionCoding><transactionCode>S</transactionCode>"
                "<aff10b5One>0</aff10b5One></transactionCoding>"
                "<transactionAmounts>"
                "<transactionPricePerShare><value>10.00</value></transactionPricePerShare>"
                "<transactionAcquiredDisposedCode><value>D</value></transactionAcquiredDisposedCode>"
                "</transactionAmounts>")
_TX_ODDCODE = ("<transactionDate><value>2026-06-11</value></transactionDate>"
               "<transactionCoding><transactionCode>Z</transactionCode>"
               "<aff10b5One>0</aff10b5One></transactionCoding>"
               "<transactionAmounts><transactionShares><value>7</value></transactionShares>"
               "<transactionPricePerShare><value>1.00</value></transactionPricePerShare>"
               "<transactionAcquiredDisposedCode><value>D</value></transactionAcquiredDisposedCode>"
               "</transactionAmounts>")
FIX["0000-26-0011_f4.xml"] = _f4_raw(
    "PLAN PAULA", [_TX_NOFLAG],
    [("F1", "Shares sold pursuant to a Rule 10b5-1 trading plan.")])
FIX["0000-26-0012_f4.xml"] = _f4_raw("SHORT SAM", [_TX_NOSHARES])
FIX["0000-26-0013_f4.xml"] = _f4_raw("ODD OLIVE", [_TX_ODDCODE])
for _a in ("0000-26-0011", "0000-26-0012", "0000-26-0013"):
    FILES[_a] = [f"{_a}-index.htm", "f4.xml"]

_SUB_P9 = dict(
    form=["4", "4", "4"],
    filingDate=["2026-06-12", "2026-06-12", "2026-06-12"],
    accessionNumber=["0000-26-0011", "0000-26-0012", "0000-26-0013"],
    primaryDocument=["f4.xml", "f4.xml", "f4.xml"],
    reportDate=["2026-06-11", "2026-06-11", "2026-06-11"],
    items=["", "", ""])
_SUB_SAVE = FIX["sub_320193.json"]


def _use_sub(recent, files=()):
    FIX["sub_320193.json"] = json.dumps(dict(cik=FIXCIK, filings=dict(recent=recent, files=list(files))))


# ---------------------------------------------------------------- P9.12 · an absent 10b5-1 flag
print("\n-- P9.12 · aff10b5One is OPTIONAL, so its absence is not a stated 'discretionary'")
_use_sub(dict(_SUB_P9, form=["4"], filingDate=["2026-06-12"], accessionNumber=["0000-26-0011"],
              primaryDocument=["f4.xml"], reportDate=["2026-06-11"], items=[""]))
t12, err = call(lambda: E.form4s(FIXCIK, "2026-06-01", "2026-06-30"))
_t0 = (t12 or [None])[0]
ok(err is None and _t0 is not None and _t0["plan"] is None and "NOT STATED" in _t0["cause"],
   "P9.12  an absent aff10b5One is not a stated 'discretionary sale' — g() returned '' for the "
   "missing element, so `'' in ('1','true')` was False and the row published plan=False with "
   "cause='discretionary sale' on a filing whose footnote says 'Shares sold pursuant to a Rule "
   "10b5-1 trading plan.' Planned-versus-discretionary is the scored distinction (scoring.md "
   "section 6) and ABSENCE WAS ASSERTED AS A NEGATIVE",
   f"{err!r} {_t0 and (_t0['plan'], _t0['cause'])}")
_sum12, err = call(lambda: E.form4_summary(t12 or []))
ok(err is None and _sum12 is not None and _sum12["planned"] == 0 and _sum12.get("plan_unstated") == 1,
   "P9.12  and form4_summary counts the unstated ones separately instead of burying them with the "
   "sales the filing really does call discretionary", f"{err!r} {_sum12!r}")


# ---------------------------------------------------------------- P9.21 · the other Form 4 fields
print("\n-- P9.21 · a transaction block missing its own fields is not a complete record")
_use_sub(dict(_SUB_P9, form=["4"], filingDate=["2026-06-12"], accessionNumber=["0000-26-0012"],
              primaryDocument=["f4.xml"], reportDate=["2026-06-11"], items=[""]))
raises(lambda: E.form4s(FIXCIK, "2026-06-01", "2026-06-30"), RuntimeError,
       "P9.21  a Form 4 transaction block missing its own fields RAISES — g() returned '' for EVERY "
       "missing element, so a block with no transactionShares was published as {'code':'S', "
       "'shares':'', 'price':''}: it counts in len(txs) and lands in NO form4_summary bucket, so "
       "the scored Section 16 population is silently short a member. That is the harm P4.25 fixed "
       "for the OWNER NAME, at the sibling fields P4.25 did not touch",
       "transactionShares")
_use_sub(dict(_SUB_P9, form=["4"], filingDate=["2026-06-12"], accessionNumber=["0000-26-0013"],
              primaryDocument=["f4.xml"], reportDate=["2026-06-11"], items=[""]))
t21, err = call(lambda: E.form4s(FIXCIK, "2026-06-01", "2026-06-30"))
_t21 = (t21 or [None])[0]
ok(err is None and _t21 is not None and "UNRECOGNISED" in _t21["cause"],
   "P9.21  and an unrecognised transaction code is named as unrecognised — `_CAUSE.get(code, "
   "code)` handed the letter back as its own description, so a row read cause: 'Z' and looked "
   "like a classification", f"{err!r} {_t21 and (_t21['code'], _t21['cause'])}")
FIX["sub_320193.json"] = _SUB_SAVE


# ---------------------------------------------------------------- P9.15 · the window-coverage receipt
print("\n-- P9.15 · the receipt written to close P4.13 was empty by construction")
_use_sub(SUB_RECENT, [dict(name="CIK0000320193-submissions-001.json", filingFrom="2025-01-02",
                           filingTo="2025-06-30", filingCount=2)])
raises(lambda: E.submissions(FIXCIK, since="2023-01-01"), RuntimeError,
       "P9.15  the window-coverage receipt can actually fire — `unfollowed` was the `need` "
       "comprehension with an extra `sh not in need`, so it was ALWAYS [] and its raise could "
       "never fire, and nothing else checked that the followed shards reach `since`: a files[] "
       "index whose oldest shard starts in 2025 answered a call asking back to 2023-01-01 with 2 "
       "rows, oldest 2025-02-02, NO RAISE — form4s(since=) and sched13(since=) presenting a "
       "truncated insider population as a complete one",
       "does not reach that far back")
_cov15, err = call(lambda: E.submissions(FIXCIK, since="2025-02-01"))
ok(err is None and _cov15 and any(r["acc"] == "0000-25-0001" for r in _cov15),
   "P9.15  (control) a window the index DOES cover is answered, not refused — the receipt fires on "
   "coverage, not on the presence of a filing on the exact day",
   f"{err!r} {[r['acc'] for r in (_cov15 or [])]}")
FIX["sub_320193.json"] = _SUB_SAVE


# ---------------------------------------------------------------- P9.24 · `latest` takes a max
print("\n-- P9.24 · latest_results_8k depended on an undocumented ordering guarantee")
_ASC = dict(
    form=["4", "8-K", "8-K"],
    filingDate=["2026-06-01", "2026-06-02", "2026-06-20"],          # ASCENDING, as EDGAR may serve
    accessionNumber=["0000-26-0021", "0000-26-0022", "0000-26-0023"],
    primaryDocument=["f4.xml", "a8k.htm", "a8k.htm"],
    reportDate=["2026-06-01", "2026-06-02", "2026-06-20"],
    items=["", "2.02,9.01", "2.02,9.01"])
FILES["0000-26-0022"] = ["0000-26-0022-index.htm", "ex99-1.htm"]
FILES["0000-26-0023"] = ["0000-26-0023-index.htm", "ex99-1.htm"]
_use_sub(_ASC)
g24, err = call(lambda: E.latest_results_8k(FIXCIK, "2026-06-01", "2026-06-30"))
ok(err is None and g24 == ("0000-26-0023", "ex99-1.htm"),
   "P9.24  latest_results_8k takes a MAX, it does not read order — it returned the FIRST item-2.02 "
   "match it walked, which is the latest only if submissions() returns newest-first, and only ONE "
   "of that function's two return paths guarantees it: the early return (where `recent` already "
   "reaches past `since`) hands back the payload's own order. With `recent` ascending it returned "
   "the 2026-06-02 filing as the year-1 guidance anchor when the latest in the window was 2026-06-20",
   f"{g24!r} {err!r}")
FIX["sub_320193.json"] = _SUB_SAVE


# ---------------------------------------------------------------- P9.22 · the all-None transaction
print("\n-- P9.22 · an Article 19 block that did not parse is not a managerial transaction")
_MAR_GOOD = ("<html><body>Trading in the shares of the issuer. "
             "1 Details of the person discharging managerial responsibilities "
             "a) Associated Person JENSEN NIELS 2 Reason for the notification "
             "b) Position/status Chief Executive Officer b) Initial notification "
             "3 Details a) Nature of the transaction Sale of shares c) Price(s) and volume(s) "
             "c) Price(s) and volume(s) DKK 900.00 / 1,000 d) Aggregated information "
             "Aggregated volume and Price DKK 900,000 e) Date of the transaction 2026-06-01 "
             "f) Place of the transaction Nasdaq Copenhagen</body></html>")
FIX["6k_0000-26-0004.htm"] = _MAR_GOOD
m22, err = call(lambda: E.mar_article19(FIXCIK, "2026-06-01", "2026-06-15"))
ok(err is None and len(m22 or []) == 1 and m22[0]["name"] == "JENSEN NIELS"
   and m22[0]["date"] == "2026-06-01",
   "P9.22  (control) a well-formed Article 19 block still parses to a full record",
   f"{err!r} {m22!r}")
FIX["6k_0000-26-0004.htm"] = ("<html><body>Trading in the shares of the issuer. "
                              "1 Details of the person discharging managerial responsibilities "
                              "(table reformatted by the issuer; none of the labelled fields "
                              "appear)</body></html>")
raises(lambda: E.mar_article19(FIXCIK, "2026-06-01", "2026-06-15"), RuntimeError,
       "P9.22  an all-None managerial transaction is not appended — the record was built with "
       "`m.group(1) if m else None` and appended UNCONDITIONALLY, so a 6-K that matched the title "
       "but whose table the issuer had reformatted produced a 'managerial transaction' with no "
       "name, no date and no volume. For a foreign private issuer this list IS the insider record "
       "and the count is the only visible receipt, so unparsed blocks INFLATED it",
       "did not parse")
del FIX["6k_0000-26-0004.htm"]


# ---------------------------------------------------------------- P9.25 · a refusal is not an empty filing
print("\n-- P9.25 · the real filing_files' error paths, which the wholesale monkeypatch never ran")
_REFUSAL = ("edgar: FETCH FAILED for https://www.sec.gov/Archives/edgar/data/320193/000026009/index.json "
            "(CalledProcessError: 22). Nothing was cached. Check set_ua() names a real contact "
            "(SEC 403s a default UA), then retry")
def _refuse_all(url, name=None, expect=None):
    raise RuntimeError(_REFUSAL)
_real_eget, E._get = E._get, _refuse_all
_r25 = call(lambda: _REAL_FILING_FILES(FIXCIK, "0000-26-0009"))[1]
ok(isinstance(_r25, RuntimeError) and "REFUSED" in str(_r25) and "set_ua" in str(_r25)
   and _r25.__cause__ is not None,
   "P9.25  a fetch refusal is not re-labelled an empty filing — two bare `except Exception: names "
   "= []` discarded _get's raise, un-chained, and replaced it with 'BOTH index.json and -index.htm "
   "returned nothing. Do NOT proceed as though the filing were empty', so the operator was told "
   "the folder was empty when SEC had refused the request and the P4.22 remediation instruction "
   "never reached them", f"{type(_r25).__name__ if _r25 else None}: {str(_r25)[:200]}")
def _refuse_json_only(url, name=None, expect=None):
    if url.endswith(".json"):
        raise RuntimeError(_REFUSAL)
    p = os.path.join(TMP, "idxhtm_probe.htm")
    open(p, "w", encoding="utf-8").write(
        '<html><a href="/Archives/edgar/data/320193/000026009/ex99-1.htm">EX-99.1</a></html>')
    return p
E._get = _refuse_json_only
_r25b = call(lambda: _REAL_FILING_FILES(FIXCIK, "0000-26-0009"))
ok(isinstance(_r25b[1], RuntimeError) and "REFUSED" in str(_r25b[1]),
   "P9.25  and a 403 on index.json alone is REPORTED rather than masked by a partial -index.htm "
   "parse — a file list built while SEC is refusing requests cannot be certified complete, and the "
   "document fetches that follow hit the same refusal",
   f"{_r25b[0]!r} {type(_r25b[1]).__name__ if _r25b[1] else None}: {str(_r25b[1])[:160]}")
def _empty_both(url, name=None, expect=None):
    p = os.path.join(TMP, "idx_probe.json" if url.endswith(".json") else "idxhtm_probe2.htm")
    open(p, "w", encoding="utf-8").write('{"directory": {"item": []}}' if url.endswith(".json")
                                         else "<html><body>no links</body></html>")
    return p
E._get = _empty_both
raises(lambda: _REAL_FILING_FILES(FIXCIK, "0000-26-0009"), RuntimeError,
       "P9.25  (control) the v32 case is untouched: both routes fetch CLEAN and list nothing, and "
       "that still raises in the words it was given in v32",
       "BOTH index.json and -index.htm returned nothing")
E._get = _real_eget


# ---------------------------------------------------------------- P10.14 · the SECOND discount-rate leg
print("\n-- P10.14 · ff_industry_beta had no as_of at all, and its zips were cached under no date")
# NO SUITE IN THE CORPUS EXECUTED ff_industry_beta — test_regression.py:32,726 assert only that its
# NAME appears as a token in the prose — so this block executes it, offline, on two synthetic
# Kenneth French zips carrying a real regime change 0.80 -> 1.60 at 2024-07-01.
import zipfile as _zf                                     # noqa: E402 — fixture construction only
_FFDIR = tempfile.mkdtemp(prefix="test_ff_")


def _ff_days(a, b):
    out, cur = [], a
    while cur <= b:
        if cur.weekday() < 5: out.append(cur)
        cur += dt.timedelta(days=1)
    return out


def _ff_rows(a, b, switch=dt.date(2024, 7, 1), b0=0.80, b1=1.60):
    """[(YYYYMMDD, Mkt-RF, VW industry total return, EW industry total return)], RF = 0.010."""
    rows, x = [], 987654321
    for d in _ff_days(a, b):
        x = (1103515245 * x + 12345) % 2147483648
        mkt = ((x >> 7) % 2001 - 1000) / 1000.0            # -1.00 .. +1.00 (percent per day)
        x = (1103515245 * x + 12345) % 2147483648
        eps = ((x >> 7) % 401 - 200) / 1000.0              # idiosyncratic, so R2 < 1
        bt = b0 if d < switch else b1
        rows.append((d.strftime("%Y%m%d"), mkt, bt * mkt + eps + 0.010, 1.25 * mkt + eps + 0.010))
    return rows


def _ff_zips(rows, tag):
    """(industry zip path, factor zip path) in French's own layout."""
    ind = [" This file was created by CMPT_IND_RETS using the 202608 CRSP database.", "",
           "  Average Value Weighted Returns -- Daily"]
    ind.append(",Agric,Softw,Util")
    for d, mkt, vw, ew in rows: ind.append(f"{d}, {vw:8.4f}, {vw:8.4f}, {vw:8.4f}")
    ind += ["", "  Average Equal Weighted Returns -- Daily", ",Agric,Softw,Util"]
    for d, mkt, vw, ew in rows: ind.append(f"{d}, {ew:8.4f}, {ew:8.4f}, {ew:8.4f}")
    fac = ["This file was created by CMPT_ME_BEME_RETS.", "", ",Mkt-RF,SMB,HML,RF"]
    for d, mkt, vw, ew in rows: fac.append(f"{d}, {mkt:8.4f}, 0.01, 0.02, 0.010")
    pi = os.path.join(_FFDIR, f"ind_{tag}.zip"); pf = os.path.join(_FFDIR, f"fac_{tag}.zip")
    with _zf.ZipFile(pi, "w") as z: z.writestr("49_Industry_Portfolios_Daily.CSV", "\n".join(ind))
    with _zf.ZipFile(pf, "w") as z: z.writestr("F-F_Research_Data_Factors_daily.CSV", "\n".join(fac))
    return pi, pf


_FF_CURRENT = _ff_zips(_ff_rows(dt.date(2019, 1, 1), dt.date(2026, 8, 28)), "cur")
_FF_JUN2024 = _ff_zips(_ff_rows(dt.date(2019, 1, 1), dt.date(2024, 6, 28)), "jun24")   # the box that
_FF_BOX = list(_FF_CURRENT)                                          # last fetched in June 2024
_FF_ASKED = []


def _ff_get_path(url, name, expect=None):
    _FF_ASKED.append(name)
    return _FF_BOX[0] if "49_Industry" in url else _FF_BOX[1]


M._get_path = _ff_get_path
_FF_ASKED.clear()
bT0, err = call(lambda: M.ff_industry_beta("Softw", 5, "2024-06-30"))
ok(err is None and bT0 is not None and bT0["end"] == "20240628"
   and abs(bT0["value_weighted"]["beta"] - 0.802) < 0.02 and bT0["value_weighted"]["n"] == 1306,
   "P10.14 ff_industry_beta(name, years, as_of) ends its window AT T0 — 20240628, VW beta ~0.802 on "
   "n=1306. It took NO as_of at all: `stop = end or max(vw_d)` bounded the regression at the last "
   "date in whatever Kenneth French zip was on the box, so a backtest at T0 regressed the industry "
   "beta over data running PAST ITS OWN AS-OF DATE, in the second leg sources.COMPOSITES composes "
   "beta_industry from", f"{err!r} {bT0 and (bT0['end'], round(bT0['value_weighted']['beta'], 4), bT0['value_weighted']['n'])}")
bNOW, err = call(lambda: M.ff_industry_beta("Softw", 5, "2026-08-28"))
ok(err is None and bNOW is not None and bNOW["end"] == "20260828"
   and abs(bNOW["value_weighted"]["beta"] - 1.146) < 0.03 and bNOW["value_weighted"]["n"] == 1305,
   "P10.14 and the SAME zip at as_of 2026-08-28 gives 20260828 / ~1.146 on n=1305 — which is what "
   "the old documented call ff_industry_beta('Softw', 5) returned FOR A 2024 BACKTEST: 0.344 of "
   "beta, in a rulebook whose own materiality threshold at valuation.md:345 is 0.03",
   f"{err!r} {bNOW and (bNOW['end'], round(bNOW['value_weighted']['beta'], 4), bNOW['value_weighted']['n'])}")
ok(err is None and bT0 is not None and bNOW is not None
   and abs(bNOW["value_weighted"]["beta"] - bT0["value_weighted"]["beta"]) > 0.30,
   "P10.14 the two as-ofs are 0.30+ of beta apart — the regime change at 2024-07-01 is exactly the "
   "future the unanchored window was reading",
   f"{bT0 and round(bT0['value_weighted']['beta'], 4)} {bNOW and round(bNOW['value_weighted']['beta'], 4)}")
_ffmiss = call(lambda: M.ff_industry_beta("Softw", 5))[1]
ok(isinstance(_ffmiss, ValueError) and getattr(_ffmiss, "code", None) == "macro.ff_as_of_missing",
   "P10.14 the old documented call ff_industry_beta('Softw', 5) RAISES a CODED refusal naming as_of "
   "— it used to return a beta measured past the caller's own as-of date, and an unclassified raise "
   "cannot be routed by interventions.Handler",
   f"{type(_ffmiss).__name__ if _ffmiss else None}: {getattr(_ffmiss, 'code', None)!r}")
ok(_FF_ASKED[:2] == ["ff49_202406.zip", "ff_factors_202406.zip"],
   "P10.14 SECOND LIMB: the two zips are cached KEYED BY THE AS-OF MONTH, as the sibling "
   "treasury_series keys ust_{month}.xml — they were cached as ff49.zip / ff_factors.zip, keyed by "
   "NOTHING and validated on the PK magic alone, so max(vw_d) was a function of when this box last "
   "fetched and the same call at the same as_of returned two betas on two boxes", f"{_FF_ASKED[:4]}")
_FF_BOX[0], _FF_BOX[1] = _FF_JUN2024                    # a box whose French zips date from Jun-2024
bBOX, err = call(lambda: M.ff_industry_beta("Softw", 5, "2024-06-30"))
ok(err is None and bBOX is not None and bT0 is not None
   and bBOX["end"] == bT0["end"] and bBOX["value_weighted"] == bT0["value_weighted"],
   "P10.14 and a box holding the Jun-2024 zip returns the IDENTICAL beta at the same as_of as a box "
   "holding the current one — that is the whole determinism claim, and it is what the date-less "
   "cache could not make", f"{err!r} {bBOX and (bBOX['end'], round(bBOX['value_weighted']['beta'], 4))}")
_ffstale = call(lambda: M.ff_industry_beta("Softw", 5, "2026-08-28"))[1]
ok(isinstance(_ffstale, RuntimeError)
   and getattr(_ffstale, "code", None) == "macro.ff_zip_stale_for_as_of",
   "P10.14 and that same stale zip asked for a 2026 as_of RAISES rather than regressing a window "
   "that ends two years early while reading as one that ends at as_of — a window truncated by the "
   "CACHE reads exactly like one truncated by the market (P8.72's standard, at the second leg)",
   f"{type(_ffstale).__name__ if _ffstale else None}: {getattr(_ffstale, 'code', None)!r}")
_FF_BOX[0], _FF_BOX[1] = _FF_CURRENT


# ---------------------------------------------------------------- P10.15 / P10.16 · sched13
print("\n-- P10.15 · sched13 was the fourth windowed EDGAR function and the only one with no as_of")
def _sc13(name, pct, shares, event, purpose):
    return ('<?xml version="1.0"?><edgarSubmission><formData><coverPageHeader>'
            f"<reportingPersonName>{name}</reportingPersonName>"
            f"<percentOfClass>{pct}</percentOfClass><aggregateAmountOwned>{shares}</aggregateAmountOwned>"
            f"<eventDateRequiringFilingOfThisStatement>{event}</eventDateRequiringFilingOfThisStatement>"
            f"<purposeOfTransaction>{purpose}</purposeOfTransaction>"
            "</coverPageHeader></formData></edgarSubmission>")


FIX["9001-26-0001_sc13.xml"] = _sc13("BLUEBIRD PARTNERS LP", "4.9", "9000000", "2026-02-28",
                                     "Held for investment. PASSIVE; the Reporting Person has no plans or proposals.")
FIX["9001-26-0002_sc13.xml"] = _sc13("BLUEBIRD PARTNERS LP", "11.4", "21000000", "2026-06-15",
                                     "The Reporting Person intends to seek BOARD REPRESENTATION and a sale of the company.")
FILES["9001-26-0001"] = ["9001-26-0001-index.htm", "sc13.xml"]
FILES["9001-26-0002"] = ["9001-26-0002-index.htm", "sc13.xml"]
# ASCENDING, which is what the EARLY RETURN in submissions() hands back untouched: `recent` already
# reaches past `since`, so no shard walk and no reverse sort. This is the payload P9.24 installed to
# break the same assumption at the sibling site.
_SC_ASC = dict(
    form=["SC 13D/A", "SC 13D/A"],
    filingDate=["2026-03-02", "2026-06-20"],
    accessionNumber=["9001-26-0001", "9001-26-0002"],
    primaryDocument=["sc13.xml", "sc13.xml"],
    reportDate=["2026-03-02", "2026-06-20"],
    items=["", ""])
_SC_DESC = {k: list(reversed(v)) for k, v in _SC_ASC.items()}
_use_sub(_SC_ASC)
raises(lambda: E.sched13(FIXCIK, "2026-03-02"), TypeError,
       "P10.15 sched13(cik, since) RAISES with no as_of — form4s, mar_article19 and mar_governance "
       "all run their window through _window(), and sched13 filtered on `s['date'] >= since` and "
       "NOTHING ELSE: no upper bound at all, so the one source data-sources.md:317 pins for 13D/13G "
       "holders and sources.py:479 pins for activism was not even CAPABLE of being fenced at T0")
s13, err = call(lambda: E.sched13(FIXCIK, "2026-03-02", "2026-04-01"))
ok(err is None and len(s13 or []) == 1 and s13[0]["filed"] == "2026-03-02"
   and s13[0]["pct"] == ["4.9"] and s13[0]["shares"] == ["9000000"] and "PASSIVE" in s13[0]["purpose"],
   "P10.15 at T0=2026-04-01 the record is the 4.9% PASSIVE stake — it returned the 2026-06-20 "
   "filing, 11.4%, 21,000,000 shares and 'intends to seek BOARD REPRESENTATION': an activist stake "
   "that did not exist until eleven weeks AFTER the run's own as-of date, with no argument "
   "available to exclude it",
   f"{err!r} {[(r['filed'], r['pct'], r['purpose'][:40]) for r in (s13 or [])]}")
ok(err is None and [r["filed"] for r in (s13 or []) if r["filed"] > "2026-04-01"] == [],
   "P10.15 and the post-T0 leak list is EMPTY where it used to be ['2026-06-20']",
   f"{[r['filed'] for r in (s13 or [])]}")
_asc, err = call(lambda: E.sched13(FIXCIK, "2026-03-02", "2026-06-30"))
_use_sub(_SC_DESC)
_desc, err2 = call(lambda: E.sched13(FIXCIK, "2026-03-02", "2026-06-30"))
ok(err is None and err2 is None and len(_asc or []) == 1 and _asc == _desc
   and _asc[0]["filed"] == "2026-06-20" and _asc[0]["pct"] == ["11.4"]
   and "BOARD REPRESENTATION" in _asc[0]["purpose"],
   "P10.16 the latest-per-filer reduction TAKES A MAX — `if k not in seen: seen[k] = s` is 'latest' "
   "only if submissions() returns newest-first, which only the shard path guarantees. On one "
   "payload with the early return taken and ONLY the row order differing, ascending gave SC 13D/A "
   "2026-03-02, 4.9%, 9,000,000 shares, 'Held for investment. PASSIVE' and the same payload "
   "reversed gave 2026-06-20, 11.4%, 21,000,000 shares, 'BOARD REPRESENTATION': the activism record "
   "read passive or activist according to EDGAR's array order. P9.24 fixed this at the sibling site "
   "and left this one",
   f"{err!r} {err2!r} ASC={[(r['filed'], r['pct']) for r in (_asc or [])]} "
   f"DESC={[(r['filed'], r['pct']) for r in (_desc or [])]}")
FIX["sub_320193.json"] = _SUB_SAVE


# ---------------------------------------------------------------- P10.17 · which exhibit is the anchor
print("\n-- P10.17 · the year-1 guidance anchor was chosen by list position, twice over")
_GUID = "<html><body><p>FY2026 guidance: EPS $4.10-$4.20</p></body></html>"
_SLID = "<html><body><p>Supplemental slides. No guidance in this exhibit</p></body></html>"
FIX["9002-26-0001_ex99-1.htm"] = _GUID
FIX["9002-26-0001_ex99-2.htm"] = _SLID
FILES["9002-26-0001"] = ["ex99-1.htm", "ex99-2.htm"]
_x1 = call(lambda: E.exhibit_text(FIXCIK, "9002-26-0001"))
FILES["9002-26-0001"] = ["ex99-2.htm", "ex99-1.htm"]
_x2 = call(lambda: E.exhibit_text(FIXCIK, "9002-26-0001"))
ok(isinstance(_x1[1], RuntimeError) and isinstance(_x2[1], RuntimeError)
   and "TIED" in str(_x1[1]) and str(_x1[1]) == str(_x2[1]),
   "P10.17 the ex99-1.htm / ex99-2.htm pair TIES on exhibit_text's sort key (both carry '99', both "
   "length 10) and the tie is REFUSED in the same words whichever order the index route served — "
   "the sort fell through to insertion order, so ['ex99-1.htm','ex99-2.htm'] read 'FY2026 guidance: "
   "EPS $4.10-$4.20' and ['ex99-2.htm','ex99-1.htm'] read 'Supplemental slides. No guidance in this "
   "exhibit' off the same accession",
   f"{str(_x1[0])[:60]!r}/{type(_x1[1]).__name__ if _x1[1] else None} "
   f"{str(_x2[0])[:60]!r}/{type(_x2[1]).__name__ if _x2[1] else None}")
_x3, err = call(lambda: E.exhibit_text(FIXCIK, "9002-26-0001", r"ex[-_]?99[-_]?1"))
ok(err is None and "FY2026 guidance: EPS $4.10-$4.20" in (_x3 or ""),
   "P10.17 (control) a caller who NAMES the exhibit in the pattern still gets it, from the same "
   "list, in the same order — rule 221: the search SELECTS, the document VERIFIES",
   f"{err!r} {str(_x3)[:80]!r}")
_use_sub(dict(form=["8-K"], filingDate=["2026-07-15"], accessionNumber=["9002-26-0001"],
              primaryDocument=["a8k.htm"], reportDate=["2026-07-15"], items=["2.02,9.01"]))
_l17 = call(lambda: E.latest_results_8k(FIXCIK, "2026-07-01", "2026-07-31"))
ok(isinstance(_l17[1], RuntimeError) and "TIED" in str(_l17[1]) and "year-1 guidance anchor" in str(_l17[1]),
   "P10.17 and THE FUNCTION THAT LOCATES THE YEAR-1 GUIDANCE ANCHOR refuses the same tie — it "
   "returned files[0] of an UNSORTED filter, so it did not even apply the ranking its sibling "
   "applies, and P4.20's whole point is that this is the anchor",
   f"{_l17[0]!r} {type(_l17[1]).__name__ if _l17[1] else None}: {str(_l17[1])[:120]}")
FIX["sub_320193.json"] = _SUB_SAVE
# The ORDER limb, driven through the REAL filing_files: one accession, the two index routes.
_IDXJSON = json.dumps(dict(directory=dict(item=[dict(name="9002-26-0001-index.htm"),
                                                dict(name="ex99-2.htm"), dict(name="ex99-1.htm")])))
_ONLYWRAP = json.dumps(dict(directory=dict(item=[dict(name="9002-26-0001-index.htm")])))
_ACCDIR17 = "/Archives/edgar/data/320193/" + "9002-26-0001".replace("-", "")
_IDXHTM = (f'<html><a href="{_ACCDIR17}/ex99-2.htm">EX-99.2</a>'
           f'<a href="{_ACCDIR17}/ex99-1.htm">EX-99.1</a></html>')
_json_body = [_IDXJSON]


def _idx_get(url, name=None, expect=None):
    p = os.path.join(TMP, "p1017.json" if url.endswith(".json") else "p1017.htm")
    open(p, "w", encoding="utf-8").write(_json_body[0] if url.endswith(".json") else _IDXHTM)
    return p


_save_eget, E._get = E._get, _idx_get
_route_json = call(lambda: _REAL_FILING_FILES(FIXCIK, "9002-26-0001"))
_json_body[0] = _ONLYWRAP                       # index.json LAGS (the v32 case, BSX, confirmed twice)
_route_htm = call(lambda: _REAL_FILING_FILES(FIXCIK, "9002-26-0001"))
E._get = _save_eget
_ex_json = [n for n in (_route_json[0] or []) if n.startswith("ex99")]
_ex_htm = [n for n in (_route_htm[0] or []) if n.startswith("ex99")]
ok(_route_json[1] is None and _route_htm[1] is None and _ex_json == _ex_htm
   and _ex_json == ["ex99-1.htm", "ex99-2.htm"],
   "P10.17 ORDER LIMB: one accession, the two index routes, ONE order — the index.json route "
   "preserved EDGAR's array order ['ex99-2.htm','ex99-1.htm'] while the -index.htm fallback "
   "returned sorted({...}), so the same filing came back in two orders according to whether "
   "index.json had lagged, and the tied exhibit choice fell straight through to it",
   f"json={_route_json!r} htm={_route_htm!r}")


# ---------------------------------------------------------------- P10.18 · the receipt keyed by nothing
print("\n-- P10.18 · the blind-exclusion receipt was ONE module global for every subject")
def _sawtooth(n_dips, deepest, start):
    """`n_dips` completed episodes, each shallower than the 20% floor, the first `deepest`."""
    px = [100.0] * 80                                   # enough history for a measurable sigma3
    for i in range(n_dips):
        d = deepest if i == 0 else 0.06 + 0.002 * i
        px += [100.0 * (1 - d)] * 3 + [100.0] * 5
    return _weekdays(start, len(px)), px


AD, AP = _sawtooth(18, 0.1284, dt.date(2019, 1, 2))
CD, CP = _sawtooth(30, 0.0900, dt.date(2019, 2, 4))
_ea, erra = call(lambda: DD.episodes(AD, AP, segment_share_at=_seg_all))
_xa, errxa = call(lambda: DD.exclusions(AD, AP))
ok(erra is None and errxa is None and len(_xa or []) == 18
   and abs(min(b["depth"] for b in _xa) + 0.1284) < 1e-9,
   "P10.18 subject A's blind-exclusion receipt is 18 episodes, deepest -0.1284",
   # the deepest is read only where there IS one: an EMPTY receipt is a failed assertion here, not
   # a min() over an empty sequence that aborts the file and prints no count (the _covers78 rule).
   f"{erra!r} {errxa!r} {None if not _xa else (len(_xa), round(min(b['depth'] for b in _xa), 4))}")
_ec, errc = call(lambda: DD.episodes(CD, CP, segment_share_at=_seg_all))
_xc, errxc = call(lambda: DD.exclusions(CD, CP))
_xa2, errxa2 = call(lambda: DD.exclusions(AD, AP))
ok(errc is None and errxc is None and errxa2 is None and len(_xc or []) == 30 and len(_xa2 or []) == 18,
   "P10.18 subject C records 30 and A STILL reads 18 — LAST_EXCLUSIONS was a bare module global "
   "overwritten by every episodes() call, so re-reading A's receipt as a caller writing A's memo "
   "would returned C's 30. SKILL.md's description explicitly covers 'any request ranking two or "
   "more stocks', so two subjects in one process is a designed-for case",
   f"{errc!r} {errxc!r} {errxa2!r} C={len(_xc or [])} A={len(_xa2 or [])}")
CBD, CBP = list(CD), [100.0 - 0.02 * i for i in range(len(CD))]      # a benchmark that SPANS C
_ecb, errcb = call(lambda: DD.episodes(CD, CP, CBD, CBP, bench_bar=0.05, segment_share_at=_seg_all))
_xcb, errxcb = call(lambda: DD.exclusions(CD, CP))
_xa3, errxa3 = call(lambda: DD.exclusions(AD, AP))
ok(errcb is None and errxcb is None and errxa3 is None and _xcb == [] and len(_xa3 or []) == 18,
   "P10.18 THE DANGEROUS DIRECTION: C analysed WITH a benchmark has nothing blind, and A's memo "
   "then read drawdowns.exclusions() -> [] — a CLEAN RECEIPT FOR AN UNCLEAN RUN, asserting 'no "
   "episode was undecided' for a run that had 18. That is exactly what P9.10's third limb was built "
   "to make impossible, and px_receipt (which this docstring cites) is keyed (symbol, years, field) "
   "for the same reason",
   f"{errcb!r} {errxcb!r} {errxa3!r} C={_xcb!r} A={len(_xa3 or [])}")
_amb = call(lambda: DD.exclusions())[1]
ok(isinstance(_amb, RuntimeError) and getattr(_amb, "code", None) == "drawdowns.exclusion_receipt_ambiguous",
   "P10.18 an UNKEYED read with more than one run on record is a coded refusal, not the last run's "
   "receipt — naming the series is how the caller says whose memo this is",
   f"{type(_amb).__name__ if _amb else None}: {getattr(_amb, 'code', None)!r}")
_unrun = call(lambda: DD.exclusions(AD, list(AP[:-1]) + [AP[-1] + 1.0]))[1]
ok(isinstance(_unrun, RuntimeError) and getattr(_unrun, "code", None) == "drawdowns.no_exclusion_receipt",
   "P10.18 and a series episodes() never ran on is an ABSENT receipt, distinguishable from an empty "
   "one — public_px.px_receipt's standard, which this function's own docstring already cited",
   f"{type(_unrun).__name__ if _unrun else None}: {getattr(_unrun, 'code', None)!r}")


# ================================================================ v69 · THE SOURCING CATALOGUE
# P11.21-P11.31, the prose half. These read the SHIPPED corpus — `references/data-sources.md`,
# `requisition-manual.md`, `backtesting.md`, `evidence.md` — and check it against the registry
# and the engine the rest of this file already exercises. They live here because the defects are
# data-layer defects: a phase, a provider, a budget and a disposition, each measured against
# `sources.py` rather than argued from the prose.
#
# WHY A CHECK ON PROSE BELONGS IN A SUITE. Rule 220 is enforced in code for the REGISTRY and
# nowhere for the CATALOGUE, and the catalogue is the file a run reads first and in full at
# Phase 0 — which is how six pinned fields kept a second provider through v66 (P9.52) and how
# four more kept one through v68 (P11.27). C9 audits the registry and reads no prose; C13 asks
# whether a pinned field's phase agrees with the rulebook in one direction only. Nothing asked
# the catalogue whether it still instructs the act the registry forbids.
sys.path.insert(0, HERE)
import sources as SRC                                            # noqa: E402
import f1_engine as FE                                           # noqa: E402

_REFS = os.path.join(os.path.dirname(HERE), "references")
def _ref(name):
    """No default and no fallback: a missing catalogue is a FETCH THAT DID NOT HAPPEN, and a
    corpus test that silently reads '' passes everything (C0's whole subject)."""
    with open(os.path.join(_REFS, name), encoding="utf-8") as fh:
        text = fh.read()
    if len(text) < 2000:
        raise RuntimeError(f"references/{name} is {len(text)} chars — that is not the shipped "
                           f"catalogue, and every assertion below would be vacuous against it.")
    return text

DS = _ref("data-sources.md")
RM = _ref("requisition-manual.md")
BT = _ref("backtesting.md")
EVID = _ref("evidence.md")

# C1's own excuse, reproduced rather than reinvented: an occurrence of a struck phrase is
# EXCUSED only where a supersession marker sits within 200 characters of it. 200 is
# consistency.py's measured window (P9.40 narrowed it from the whole line, which in this corpus
# is a paragraph). Written this way, the correction note that QUOTES the defect cannot make its
# own test pass — the quote is excused, a live restatement anywhere else is not.
_MARKERS = ("superseded", "SUPERSEDED", "corrected v", "DELETED", "struck v", "ROW DELETED")
def not_live(text, phrase, name):
    hits, i = [], text.find(phrase)
    while i >= 0:
        w = text[max(0, i - 200):i + len(phrase) + 200]
        if not any(m in w for m in _MARKERS):
            hits.append(i)
        i = text.find(phrase, i + 1)
    ok(not hits, name, f"LIVE at offset(s) {hits[:3]}: {phrase[:70]!r}")

def absent(text, phrase, name):
    ok(phrase not in text, name, f"still present: {phrase[:70]!r}")

def present(text, phrase, name):
    ok(phrase in text, name, f"missing: {phrase[:70]!r}")


# -- P11.21 · the same series carried two phases, and the Phase-0 envelope test consumes it first
ok(SRC.REGISTRY["price_history_10y"][2] == "pre_lock"
   and SRC.REGISTRY["envelope_close"][2] == "pre_lock"
   and len(SRC.plan(["price_history_10y", "envelope_close"], "pre_lock")["by_provider"]
           ["stockanalysis"]) == 2,
   "P11.21 the registry pins price_history_10y and envelope_close PRE-LOCK and plan() accepts "
   "them at that phase — this is the reading the catalogue now matches",
   f"{SRC.REGISTRY['price_history_10y'][2]} / {SRC.REGISTRY['envelope_close'][2]}")
not_live(DS, "post-lock-tagged files (price history",
         "P11.21 rule 182 no longer tags the price-history FILE post-lock — it fences the "
         "NARRATIVE and the LEVEL, which is what the price-blind wall is for; the file itself is "
         "read pre-lock and truncated, or rule 3b's Phase-0 envelope test cannot run at all")
not_live(DS, "| post-lock | **E**'s bear reconciliation",
         "P11.21 §3 row 12's Phase cell no longer reads a bare 'post-lock' against a registry "
         "that pins the series pre_lock — the phase disagreement P2.2 and P5.11 record for "
         "short_interest, at the one file a Phase-0 run reads in full")
present(DS, "`sources.truncate_series(dates, values, at=as_of)`",
        "P11.21 …and the cell names the truncation that makes the pre-lock read admissible, with "
        "the argument that carries the as-of date (P10.39's form)")
present(DS, "the price-history NARRATIVE and every price LEVEL read off the series",
        "P11.21 rule 182 names the object it fences")
present(DS, "OPEN and registered as P11.20, and it is not answered here",
        "P11.21 …and the correction is bounded to the PHASE: whether the pinned public series is "
        "a substitute route for row 12's 'Pause and ask' is a separate question, left open and "
        "named rather than answered by a neighbouring edit")

# -- P11.22 · a scope preset that cannot complete
_adq = call(lambda: FE.adequacy(bear_iv=78.0, floor=60.0, analogue=None, mib=65.0, price=100.0))[1]
ok(isinstance(_adq, ValueError) and "not a finite number" in str(_adq),
   "P11.22 f1_engine.adequacy() with no drawdown analogue RAISES — row 12 withheld is a "
   "run-stop at rule 209, not a degradation, so a preset that marks it optional cannot complete",
   f"{type(_adq).__name__ if _adq else None}: {str(_adq)[:80]}")
not_live(RM, "12 optional in F1-only ONLY",
         "P11.22 the F1-only preset no longer marks a CORE file optional")
absent(RM, "| 5–6 |", "P11.22 …and its file count no longer reads '5–6' for a seven-row set")
present(RM, "Rows **1, 3, 4, 8, 9, 12, 13**",
        "P11.22 the preset names the seven rows data-sources.md §3 tags CORE")
absent(RM, "the judgement call in F1-only, and is REQUIRED",
       "P11.22 …and row 12 is no longer 'the judgement call in F1-only' five lines below the "
       "paragraph that says withholding it STOPS the run")

# -- P11.23 · the denominator of every return, named to three providers
ok(SRC.REGISTRY["current_close"][1] == "POLYGON_GET_PREVIOUS_CLOSE"
   and all("GLOBAL_QUOTE" not in v[1] for v in SRC.REGISTRY.values()),
   "P11.23 current_close pins to POLYGON_GET_PREVIOUS_CLOSE and GLOBAL_QUOTE is not in the "
   "registry at all — v45 retired it, so §9's route-(c) row was spending quota on a call the "
   "budget cannot account for",
   f"{SRC.REGISTRY['current_close'][1]}")
not_live(DS, "(first source); Capital IQ profile",
         "P11.23 §9 no longer names the current price as an ORDERED first/second pair — the "
         "failover shape rule 220 exists to forbid, and the field is the denominator of every "
         "return in the memo")
not_live(DS, "`GLOBAL_QUOTE` or the feed's latest close",
         "P11.23 …and route (c)'s own row no longer routes it through a retired call OR a second "
         "feed chosen at runtime")
present(DS, "**`sources.failed('current_close')` — STOP and report the raise code.**",
        "P11.23 the Fallback cell is the coded raise, not 'none needed'")
present(DS, "Whether Capital IQ can be a pinned provider at all is a separate question, OPEN and "
            "registered as **P11.18**",
        "P11.23 …and the Capital IQ pin is left OPEN and named, not quietly decided by this row")

# -- P11.24 · the Alpha Vantage budget charged a call to a zero-cost field
_bud = SRC.route_c_budget()
_spend = sorted(i["field"] for i in _bud["alpha_vantage_line_items"])
_free = sorted(i["field"] for i in _bud["alpha_vantage_free_riders"])
ok(_bud["alpha_vantage_calls"] == 3
   and _spend == ["consensus_estimates", "earnings_surprise", "splits"]
   and _free == ["estimate_revisions", "report_calendar"]
   and sum(i["alpha_vantage_cost"] for i in _bud["alpha_vantage_line_items"])
       == _bud["alpha_vantage_calls"]
   and SRC.REGISTRY["beta_own"][0] == "stockanalysis" and SRC.REGISTRY["beta_own"][3] == 0
   and all("COMPANY_OVERVIEW" not in v[1] for v in SRC.REGISTRY.values()),
   "P11.24 measured: three fields charge Alpha Vantage (EARNINGS_ESTIMATES, EARNINGS, SPLITS), "
   "beta_own is pinned to stockanalysis at zero, and COMPANY_OVERVIEW is not in the registry — "
   "the three facts the budget table contradicted",
   f"{_bud['alpha_vantage_calls']} {_spend} {SRC.REGISTRY['beta_own'][:2]}")
not_live(DS, "**Every run — the subject's own company beta** | **1**",
         "P11.24 the budget no longer charges a call to a field pinned to a zero-cost provider")
absent(DS, "**post-lock `COMPANY_OVERVIEW` corroboration** of rule 202",
       "P11.24 …and no longer names a call the registry does not carry as a spender")
present(DS, "**`alpha_vantage_line_items`**, one `(field, provider, endpoint, cost)` per charged "
            "call",
        "P11.24 …and the table names the published rows, so a leg can reconcile its own receipt "
        "line by line instead of against a total")
present(DS, "`sources.route_c_budget()` is the authority for every digit in the table below",
        "P11.24 the table is DERIVED from the function that computes it, not maintained by hand "
        "— a hand-kept restatement of a registry column goes stale on the release that moves a pin")
present(DS, "`earnings_surprise` (`EARNINGS`), `splits` (`SPLITS`)",
        "P11.24 …and the two spenders named in no prose budget anywhere are named now")
present(DS, "registered as P7.4, and is deliberately not closed here",
        "P11.24 …and the ceiling-against-measured gap stays OPEN and attributed, not resolved "
        "as a side effect of this edit")

# -- P11.25 · the runtime reroute P9.55 corrected, at its source
not_live(DS, "reroute to Capital IQ classic",
         "P11.25 §5 no longer instructs a runtime reroute to a second terminal when the FactSet "
         "pane is empty — the act memo.md's v67 correction struck, at the site that taught it")
present(DS, "**`sources.failed('capital_structure')` — report the raise code and STOP.**",
        "P11.25 the disposition is the coded raise")
_cs = call(lambda: SRC.failed("capital_structure"))[1]
ok(getattr(_cs, "code", None) == "sources.provider_failed"
   and SRC.pin_for_route("capital_structure", "c")["provider"] == "edgar"
   and SRC.pin_for_route("capital_structure", "a")["provider"] == "factset_pw",
   "P11.25 capital_structure is PINNED on every route and failed() raises provider_failed — it "
   "raised unpinned_field when this defect was raised, telling the operator the field does not "
   "exist rather than that its provider failed",
   f"{getattr(_cs, 'code', None)!r}")
present(DS, "as a ROUTE OVERRIDE DECLARED BEFORE THE RUN in `sources.ROUTE_A_OVERRIDES`",
        "P11.25 …and the prose names the terminal route as a DECLARED override, which is the one "
        "thing the deleted reroute sentence was not: written in the registry, in a release, the "
        "same for every run on that route")
present(DS, "OPEN and registered as P11.18, and nothing here answers it",
        "P11.25 …while whether Capital IQ can be a provider at all is left to the owner rather "
        "than swapped for another guess")

# -- P11.26 · a mandatory printed row of the Ke build-up with no registry row on any route
_crp = call(lambda: SRC.failed("country_risk_premium"))[1]
ok(SRC.REGISTRY["country_risk_premium"][0] == "damodaran"
   and "ctryprem.html" in SRC.REGISTRY["country_risk_premium"][1]
   and SRC.REGISTRY["country_risk_premium"][2] == "pre_lock"
   and getattr(_crp, "code", None) == "sources.provider_failed",
   "P11.26 country_risk_premium is pinned to damodaran/ctryprem.html pre-lock and fails the same "
   "way erp and beta_industry do — the three addends of one build-up on one publisher",
   f"{SRC.REGISTRY['country_risk_premium'][:3]} {getattr(_crp, 'code', None)!r}")
present(DS, "`sources.failed('country_risk_premium')` — STOP and report the raise.",
        "P11.26 §3 row 11's disposition names the third addend, which had no provider, no phase "
        "and no failure disposition at all")
not_live(DS, "`datafile/ctryprem.html` where the country leg is non-zero",
         "P11.26 …and the page is no longer fetched conditionally: the premium is "
         "revenue-weighted, so a zero is a COMPUTED zero printed with its weights, not the "
         "absent number one leg read while the other built a weighted one")
present(DS, "The vintage question these three share on a backtest is a different one and is "
            "still OPEN: register row **P10.22**, reserved to the owner.",
        "P11.26 …and the archived-vintage question stays with P10.22 rather than being answered "
        "by the pin")

# -- P11.27 · four more sites prescribing a second route for a pinned field
for _f in ("guidance_history", "report_calendar", "transcript"):
    _pins = [SRC.pin_for_route(_f, r)["provider"] for r in ("a", "b", "c")]
    ok(all(_pins), f"P11.27 {_f} is PINNED on every route ({'/'.join(_pins)}) — so an "
                   f"If-unavailable cell naming a second route is the prohibited act, not a "
                   f"fallback", str(_pins))
absent(DS, "Paired retrieval over **rule 197's",
       "P11.27 row 4's If-unavailable cell no longer rebuilds a pinned guidance record by a "
       "second retrieval")
not_live(DS, "Compute EV manually; find the date separately",
         "P11.27 row 9's no longer tells a leg to find the score-expiry date 'separately'")
not_live(DS, "the documented fallbacks stand",
         "P11.27 §12a's credit-exhaustion clause no longer reinstates the transcript failover "
         "chain §3 row 13 struck in v67")
not_live(DS, "or from a certified public route (§9) — that route is taken and named in one line "
             "instead",
         "P11.27 §6's conformance-mismatch clause no longer answers a MISMATCH by switching "
         "route — the trigger is a pinned provider answering wrongly, which is the one case "
         "rule 220 refuses to let a run route around")
not_live(RM, "or pulled from a certified public route (EDGAR, treasury.gov, Damodaran — §9), "
             "that route is taken",
         "P11.27 …and the manual's restatement of that clause goes with it")
for _p in ("**`sources.failed('guidance_history')` — STOP and report the raise code.**",
           "**`sources.failed('report_calendar')` — STOP and report the raise code.**",
           "**`sources.failed('transcript')` — report the raise code and stop.**"):
    present(DS, _p, f"P11.27 the disposition at that site is the coded raise: {_p[:46]}")
present(DS, "**A MISMATCH NEVER CHANGES ROUTE.**",
        "P11.27 …and §6 states the rule the four sites broke")
present(DS, "OPEN and registered as P11.19, and is not answered here",
        "P11.27 …while WHICH provider guidance_history pins to is left OPEN and named")

# -- P11.28 · the file that says it never restates a value restated §3's Feeds column
absent(RM, "| Feeds |",
       "P11.28 the requisition manual no longer carries a Feeds column — a restatement of "
       "data-sources.md §3 in the file whose own opening paragraph says it never restates a value")
absent(RM, "| **F5**, **F1**'s warranted multiple · CORE |",
       "P11.28 …so the index F5, which has no referent since v33, is gone with it")
absent(RM, "| **R** — the +10% base rate",
       "P11.28 …and so is the +10% base rate the dissolved factor R carried, which §3 says is "
       "NOT scored anywhere (v30) — two different memos out of one requisition")
present(RM, "The column is DELETED rather than corrected",
        "P11.28 …and the deletion is marked at the site, with the drift it produced")
_rows = [l for l in RM.split("\n") if l.startswith("| **") and l.rstrip().endswith("|")]
ok(len(_rows) >= 11 and all(r.count("|") == 6 for r in _rows[:11]),
   "P11.28 every navigation row is five cells — §3 row · report · slug · click path · settings",
   f"{len(_rows)} rows, widths {sorted({r.count('|') for r in _rows})}")

# -- P11.29 · the calibration section's only worked diagnosis, under a dissolved weight vector
ok(abs(0.10 * (9.0 + 8.0 + 7.4) - 2.44) < 1e-12
   and abs(K.W_E - 0.70) < 1e-12 and abs(K.W_Q - 0.30) < 1e-12
   and abs(0.70 * ((4.21 - 2.44) / 0.50) + 0.30 * 9.0 - 5.178) < 1e-9,
   "P11.29 measured: 2.44 reproduces under the v3 vector (0.10 each) and under no live one — "
   "the live weights are W_E 0.70 / W_Q 0.30, and the same run scores 5.178, which crosses the "
   "4.0–5.0 / 5.0–6.0 band edge",
   f"{K.W_E}/{K.W_Q}")
absent(BT, "together contributing 2.44 of 4.21 and correctly identifying",
       "P11.29 the worked diagnosis no longer states the contribution with no weight version — "
       "a stale vector inside the CALIBRATION PROTOCOL is how a dissolved factor gets a weight "
       "fitted back onto it, which is P8.70's own argument one section above")
present(BT, "UNDER THE v3 FIVE-FACTOR WEIGHT VECTOR THIS RUN WAS SCORED ON",
        "P11.29 …it is stamped with the vector it reproduces under, the way evidence.md stamps "
        "the weight history")
present(BT, "**5.178**", "P11.29 …and the live-vector recomputation is printed beside it")
present(BT, "Both figures are v3-vector scores",
        "P11.29 …and the 4.21 → 5.41 conclusion fifty lines on carries the same stamp")
present(EVID, "Current weights are v6: `0.70E + 0.30Q`",
        "P11.29 …against evidence.md's weight-version ledger, which is the record the stamp cites")

# -- P11.30 · backtest reroutes with no route to be declared on
_br = call(lambda: SRC.pin_for_route("public_ownership", "backtest"))[1]
ok(_br is not None and getattr(_br, "code", None) == "sources.bad_route",
   "P11.30 pin_for_route(..., 'backtest') RAISES bad_route — the function accepts a, b and c, "
   "so there is no backtest route for an override to be declared under",
   f"{type(_br).__name__ if _br else None}: {getattr(_br, 'code', None)!r}")
present(BT, "**OPEN, REGISTERED, AND NOT DECIDED HERE — four of those reroutes have no route to "
            "be declared on (P11.30, v69).**",
        "P11.30 §3's four reroutes are stated as an open position, not as live instruction")
present(BT, "RESERVED TO THE OWNER and is written down here so that P10.22's decision covers all "
            "five sites rather than leaving four behind",
        "P11.30 …and they are attached to P10.22 rather than left behind by it")
present(BT, "reports the position and picks no provider",
        "P11.30 …and until that decision a backtest refuses rather than substituting")
_i38, _i30 = BT.find("key developments → the dated feed"), BT.find("P11.30, v69")
ok(0 < _i38 < _i30 < _i38 + 1200,
   "P11.30 the note sits AT the paragraph it qualifies — P8.69's one-site-attestation lesson: a "
   "correction a reader meets 300 lines away is not a correction of this instruction",
   f"reroute at {_i38}, note at {_i30}")

# -- P11.31 · the one enumeration a run prints on every single execution
not_live(DS, "Print four lines before the requisition",
         "P11.31 §1's topology block is five lines, and the Firecrawl line §12a has mandated "
         "since v35 is a member of it")
not_live(DS, "Topology, four lines",
         "P11.31 …and route (c)'s block no longer says four and then names five")
present(DS, "Print **five** lines before the requisition",
        "P11.31 §1 states the count it enumerates")
present(DS, "**Topology, five lines, printed before the requisition exactly as §1 requires",
        "P11.31 …and §11 states the same count")
_top = DS[DS.find("Print **five** lines before the requisition"):]
_top = _top[:_top.find("\n")]
ok(_top.count(" · ") == 4 and "`Firecrawl: n credits this run`" in _top,
   "P11.31 …and the §1 block enumerates exactly five members, the fifth being the Firecrawl "
   "line — the receipt the owner reads to see the spend BEFORE it is spent",
   f"{_top.count(' · ') + 1} members")
_rc = DS[DS.find("**Topology, five lines"):]
_rc = _rc[:_rc.find("\n")]
ok(_rc.count(" · ") == 4 and "`Firecrawl: n credits this run`" in _rc,
   "P11.31 …and route (c)'s block enumerates five, with Firecrawl a member rather than a "
   "parenthetical beside the fourth",
   f"{_rc.count(' · ') + 1} members")


# ================================================================ v69 · P11.50 / P11.51
# The two drawdown-engine rows of this pass, lens L4. Both were reproduced against the stashed
# v68 `scripts/drawdowns.py` before a line was changed, and every assertion below FAILS there.

# ---------------------------------------------------------------- P11.50 · research.md:17(c)
print("\n-- P11.50 · research.md:17 is THREE limbs; the segment gate is stated or the pool is not built")
def _segseries():
    """Three episodes — -48.64%, -25.00%, -22.00% — the shape the register measured. The first is
    the one a segment gate removes, and it is the one rule 210's analogue reads."""
    p = [100.0]
    for i in range(400): p.append(100.0 + 20 * i / 400 + (0.6 if i % 2 else -0.6))
    p[-1] = 120.0
    for i in range(60): p.append(120.0 * (1 - 0.4845 * (i + 1) / 60))
    for i in range(120): p.append(p[-1] + (125.0 - p[-1]) * (i + 1) / 120)
    p[-1] = 125.0
    for i in range(60): p.append(125.0 * (1 - 0.25 * (i + 1) / 60))
    for i in range(150): p.append(p[-1] + (130.0 - p[-1]) * (i + 1) / 150)
    p[-1] = 130.0
    for i in range(60): p.append(130.0 * (1 - 0.22 * (i + 1) / 60))
    for i in range(200): p.append(p[-1] + (135.0 - p[-1]) * (i + 1) / 200)
    return _weekdays(dt.date(2018, 1, 1), len(p)), p
XD, XP = _segseries()
_x0 = call(lambda: DD.episodes(XD, XP, company_leg_only=True))
ok(isinstance(_x0[1], RuntimeError)
   and getattr(_x0[1], "code", None) == "drawdowns.segment_share_unstated"
   and "17(c)" in str(_x0[1]),
   "P11.50 the segment gate is STATED or the pool is not built — episodes() took no segment "
   "argument at all, so research.md:17(c) ('the company's current dominant segment was >=50% of "
   "revenue at the episode date') was a limb of the rule the mandated engine did not take, and "
   "SKILL.md:472 records that the two WDC legs have already read that gate two ways. This is the "
   "bench_bar refusal of P9.18 applied to P9.18's own precedent: a revenue split is no more "
   "derivable from a price series than index membership is",
   f"{_x0[0]!r} {type(_x0[1]).__name__ if _x0[1] else None}: {getattr(_x0[1], 'code', None)!r}")
xall, err = call(lambda: DD.episodes(XD, XP, company_leg_only=True, segment_share_at=_seg_all))
ok(err is None and len(xall or []) == 3
   and all(e["segment_leg"] is True and e["segment_share"] == 1.0
           and e["segment_date"] == e["peak_date"] and e["segment_basis"] for e in xall),
   "P11.50 every returned row RECORDS the share, the verdict and the date the gate was read at — "
   "nothing on a row recorded any of the three, so the gate was not merely unapplied but "
   "UNEXPRESSIBLE: a leg applying (c) by hand and a leg calling this engine built different pools "
   "from identical prices and could not compare what they had done",
   f"{err!r} {[(e['segment_share'], e['segment_leg'], e['segment_date']) for e in (xall or [])]}")
_cut = (xall or [dict(peak_date=None)])[0]["peak_date"]
def _seg_after(d):
    """The current dominant segment reached 50% only AFTER the first episode — the WDC shape."""
    return 0.30 if d <= _cut else 0.90
xg, err = call(lambda: DD.episodes(XD, XP, company_leg_only=True, segment_share_at=_seg_after))
_worst_all = min((e["depth"] for e in (xall or [])), default=None)
_worst_gated = min((e["depth"] for e in (xg or [])), default=None)
ok(err is None and len(xg or []) == 2 and _worst_all is not None and _worst_gated is not None
   and abs(_worst_all + 0.4864) < 5e-4 and abs(_worst_gated + 0.2500) < 5e-4,
   "P11.50 the gate MOVES rule 210's analogue: ungated the worst episode is -48.64%, gated it is "
   "-25.00% — on a trailing two-year high of $100 that is a bear reference of $51.36 against "
   "$75.00, 46.0% apart, inside the 60%-weight hold leg",
   f"{err!r} all={_worst_all} gated={_worst_gated}")
ok(err is None and _worst_all is not None and _worst_gated is not None
   and abs(100.0 * (1 + _worst_all) - 51.36) < 0.05
   and abs(100.0 * (1 + _worst_gated) - 75.00) < 0.05,
   "P11.50 …and that is the published number: $51.36 vs $75.00 from the same prices and the same "
   "two-year high, decided by a limb the engine could not express",
   f"{None if _worst_all is None else round(100 * (1 + _worst_all), 2)} vs "
   f"{None if _worst_gated is None else round(100 * (1 + _worst_gated), 2)}")
_xx, err2 = call(lambda: DD.segment_exclusions(XD, XP))
ok(err2 is None and len(_xx or []) == 1 and _xx[0]["peak_date"] == _cut
   and _xx[0]["segment_leg"] is False and abs(_xx[0]["segment_share"] - 0.30) < 1e-12
   and "17(c)" in _xx[0]["why"],
   "P11.50 and what the gate removed is a RECEIPT keyed by the series, not a silent deletion — "
   "P9.10's third-limb standard, applied to the other exclusion in the same loop",
   f"{err2!r} {None if _xx is None else [(b['peak_date'], b['segment_share']) for b in _xx]}")
_absent = call(lambda: DD.segment_exclusions(XD, list(XP[:-1]) + [XP[-1] + 1.0]))[1]
ok(isinstance(_absent, RuntimeError)
   and getattr(_absent, "code", None) == "drawdowns.no_segment_receipt",
   "P11.50 a series episodes() never ran on is an ABSENT segment receipt, not an empty one — "
   "public_px.px_receipt's standard, the same one P10.18 keyed the blind receipt to",
   f"{type(_absent).__name__ if _absent else None}: {getattr(_absent, 'code', None)!r}")
xd2, err = call(lambda: DD.episodes(XD, XP, company_leg_only=True,
                                    segment_dates=[e["peak_date"] for e in (xg or [])]))
ok(err is None and [e["peak_date"] for e in (xd2 or [])] == [e["peak_date"] for e in (xg or [])]
   and all(e["segment_share"] is None and e["segment_leg"] is True for e in (xd2 or []))
   and len(xd2 or []) == 2,
   "P11.50 the ADMISSIBLE-DATES route states the same fact and builds the same pool — a caller "
   "who dates 'the episode date' differently from this module's peak states the verdict instead "
   "of the share, and `segment_share` is None there rather than 0.0, which would be the measured "
   "claim 'the segment was nothing' (the P4.17 / P8.73 / P9.10 class)",
   f"{err!r} {[(e['peak_date'], e['segment_share'], e['segment_basis']) for e in (xd2 or [])]}")
_unk = call(lambda: DD.episodes(XD, XP, company_leg_only=True, segment_share_at=lambda d: None))[1]
ok(isinstance(_unk, RuntimeError)
   and getattr(_unk, "code", None) == "drawdowns.segment_share_unknown",
   "P11.50 a share nobody knows at an episode that would be PUBLISHED is a coded refusal, never a "
   "pass and never a fail — an unmeasured limb is not a measured one, which is the standing rule "
   "of every other limb in this module",
   f"{type(_unk).__name__ if _unk else None}: {getattr(_unk, 'code', None)!r}")
_pct = call(lambda: DD.episodes(XD, XP, company_leg_only=True, segment_share_at=lambda d: 62))[1]
ok(isinstance(_pct, RuntimeError)
   and getattr(_pct, "code", None) == "drawdowns.segment_share_unusable",
   "P11.50 62 is not 0.62 — a percentage handed in where a fraction is compared against 50% "
   "would clear the gate for every episode ever, so it is refused by name",
   f"{type(_pct).__name__ if _pct else None}: {getattr(_pct, 'code', None)!r}")
_empty = call(lambda: DD.episodes(XD, XP, company_leg_only=True, segment_dates=[]))[1]
ok(isinstance(_empty, RuntimeError)
   and getattr(_empty, "code", None) == "drawdowns.segment_dates_empty",
   "P11.50 an EMPTY admissible-date set is refused — it silently empties the pool, and a pool "
   "emptied by a lookup that returned nothing is indistinguishable from an issuer whose segment "
   "never cleared 50%",
   f"{type(_empty).__name__ if _empty else None}: {getattr(_empty, 'code', None)!r}")
_both = call(lambda: DD.episodes(XD, XP, company_leg_only=True, segment_share_at=_seg_all,
                                 segment_dates=[XD[0]]))[1]
ok(isinstance(_both, RuntimeError)
   and getattr(_both, "code", None) == "drawdowns.segment_input_ambiguous",
   "P11.50 and stating the gate TWICE is refused too — two sources of truth for one gate is rule "
   "220's defect, and a router needs the two refusals to carry different codes",
   f"{type(_both).__name__ if _both else None}: {getattr(_both, 'code', None)!r}")
_xt, err = call(lambda: DD.episode_table(xg))
ok(err is None and "Segment @ peak (17c)" in (_xt or "") and "≥ 50%" in (_xt or ""),
   "P11.50 the printed table NAMES the gate's verdict — the pool a reader sees is the pool the "
   "gate left, and nothing on the page used to say the gate had run at all",
   f"{err!r} {(_xt or '')[:120]}")
_ungated = dict((xg or [{}])[0]) if xg else {}
_ungated.pop("segment_leg", None)
_bad = call(lambda: DD.episode_table([_ungated]))[1]
ok(isinstance(_bad, RuntimeError) and getattr(_bad, "code", None) == "drawdowns.segment_verdict_absent",
   "P11.50 and a row carrying NO segment verdict is refused rather than printed with a blank "
   "cell — a blank in this table means 'did not fire', and an ungated row is not that",
   f"{type(_bad).__name__ if _bad else None}: {getattr(_bad, 'code', None)!r}")
# The three sentences that STATED the undercount. Comments are stripped first: this file's own
# rationale notes quote the old wording, and a checker that cannot tell an instruction from a
# description of one is C13's v60 mistake (test_crossrules:181 says so in those words).
def _decommented(path):
    import tokenize, io
    src = open(path, encoding="utf-8").read()
    out, last = [], (1, 0)
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT: continue
        out.append(tok.string if tok.start == last else "\n" + tok.string)
        last = tok.end
    return "".join(out)
_DDSRC = _decommented(os.path.join(SCRIPTS, "drawdowns.py"))
ok("two triggers" not in _DDSRC.lower(),
   "P11.50 the module no longer TELLS its reader the pool has two triggers — it said so three "
   "times, in episodes()'s docstring, in the market-leg raise and in the CLI's no-benchmark "
   "notice, while research.md:17 has three limbs",
   [l for l in _DDSRC.splitlines() if "two triggers" in l.lower()][:3])
ok(_DDSRC.count("THREE limbs") >= 3,
   "P11.50 …and all three sites say THREE limbs — two alternative TRIGGERS and (c)'s GATE over "
   "both — so a leg reading the code's own text builds research.md:17's pool and not a subset",
   f"{_DDSRC.count('THREE limbs')} sites")


# ---------------------------------------------------------------- P11.51 · the 3-yr window fits or it is nan
print("\n-- P11.51 · a σ labelled 3-year is measured over three years, or it is not measured")
def _two_loads():
    """One price path; two loads of it differing ONLY in how much PRIOR history they carry.
    560 weekdays of a quiet ramp, then 315 of a ~46% σ stretch, then a -25.00% episode."""
    _QUIET, _VOL, _AMP, _DRIFT = 560, 315, 0.0295, 1e-4
    p = [80.0 + 20.0 * i / _QUIET for i in range(_QUIET)]
    base = p[-1]
    for i in range(_VOL):
        p.append(base * (1 + _DRIFT * i) * ((1 + _AMP) if i % 2 == 0 else 1.0))
    peak = p[-1]
    for i in range(60): p.append(peak * (1 - 0.25 * (i + 1) / 60))
    p += [p[-1]] * 120
    d = _weekdays(dt.date(2015, 1, 1), len(p))
    return d, p, _QUIET
TD, TP, _cutq = _two_loads()
UD, UP = TD[_cutq:], TP[_cutq:]                    # the SHORT load: the same prices, less history
_tpk = TD[TP.index(max(TP))]
_dens = []
for _d, _p in ((TD, TP), (UD, UP)):
    _yrs = (_d[-1] - _d[0]).days / 365.25
    _dens.append(len(_d) / (_yrs * K.TRADING_DAYS_PER_YEAR))
ok(TP[_cutq:] == UP and TD[_cutq:] == UD
   and all(K.DENSITY_LO <= x <= K.DENSITY_HI for x in _dens),
   "P11.51 (control) the two loads carry IDENTICAL prices over the overlap and both pass the "
   "P9.13 density receipt — neither is a gappy export, so anything that differs between them "
   "differs because of the amount of prior history and nothing else",
   f"density {[round(x, 3) for x in _dens]}")
_slong, _sshort = DD._sigma3(TD, TP, _tpk), DD._sigma3(UD, UP, _tpk)
ok(_slong == _slong and _sshort != _sshort,
   "P11.51 σ3y is a number where the 1095-day window FITS and nan where the load begins inside "
   "it — `bisect` CLAMPED the window to the start of the series and returned a number whenever "
   "60 returns existed, so at this peak the short load reported σ 46.1% against the long load's "
   "29.3% ON THE SAME PRICES, both printed under episode_table's own 'σ3y@peak / bar' heading",
   f"long={_slong} short={_sshort}")
_edge_in = DD._sigma3(TD, TP, TD[0] + dt.timedelta(days=1095))
_edge_out = DD._sigma3(TD, TP, TD[0] + dt.timedelta(days=1094))
ok(_edge_in == _edge_in and _edge_out != _edge_out,
   "P11.51 (control) the window that EXACTLY fits is still measured — the fix is a window test, "
   "not a widened rule, exactly as P8.76's -19.5% control is for the band",
   f"1095d={_edge_in} 1094d={_edge_out}")
tl, errl = call(lambda: DD.episodes(TD, TP, company_leg_only=True, segment_share_at=_seg_all))
ts, errs = call(lambda: DD.episodes(UD, UP, company_leg_only=True, segment_share_at=_seg_all))
_dl = [round(e["depth"], 6) for e in (tl or [])]
_ds = [round(e["depth"], 6) for e in (ts or [])]
ok(errl is None and errs is None and _dl == [-0.25] and _ds == [-0.25],
   "P11.51 THE SAME EPISODE, TWO LOADS, ONE VERDICT: a -25.00% drawdown was IN the pool on a "
   "4.0-year load (σ 29.3%, bar 22.0%) and ABSENT from the pool on a 1.9-year load of the same "
   "prices (σ 46.1%, bar 34.6%) — pool membership turning on how much history was loaded rather "
   "than on the prices, and rule 210's analogue and rule 40c's trough both read that pool",
   f"{errl!r} {errs!r} long={_dl} short={_ds}")
ok(errl is None and errs is None and len(tl or []) == 1 and len(ts or []) == 1
   and tl[0]["bar"] is not None and tl[0]["company_leg"] is True
   and ts[0]["bar"] is None and ts[0]["company_leg"] is None,
   "P11.51 …and the short load says so: the episode is admitted on the floor it DOES clear with "
   "bar and company_leg None, P8.73's existing unmeasurable-σ path, rather than published under a "
   "bar computed from a window that never reached three years",
   f"long={(None if not tl else (tl[0]['bar'], tl[0]['company_leg']))} "
   f"short={(None if not ts else (ts[0]['bar'], ts[0]['company_leg']))}")
_tt, err = call(lambda: DD.episode_table(ts))
ok(err is None and "n/a (σ unmeasurable)" in (_tt or ""),
   "P11.51 and the table prints 'n/a (σ unmeasurable)' where it used to print a 3-year label over "
   "a ten-month measurement — the reader-facing half, exactly as P4.21 refused to print a 14-month "
   "return in the 3y cell",
   f"{err!r} {(_tt or '')[-200:]}")
ok("A window that does not fit is not a short window" in (DD.return_windows.__doc__ or "")
   and "does not FIT is nan now" in (DD._sigma3.__doc__ or ""),
   "P11.51 the doctrine this file already stated twice — P4.21 at return_windows and P9.11 at "
   "_bench_move — is now stated at _sigma3, which was the one window function that did not "
   "follow it", (DD._sigma3.__doc__ or "")[-120:])


# ---------------------------------------------------------------- P11.78 · the escape that proved nothing
print("\n-- v71 / P11.78 + v74 / P11.79 · completeness is decided from the FILE, never from its mtime")
# P11.78 (v71) found that a file `_download` had just written was vouching for itself by its own
# mtime — os.replace() stamps NOW — and disarmed the limb at treasury_series' post-re-fetch
# `still` site with a parameter. THAT WAS HALF A FIX AND THE OTHER HALF WAS WORSE. The write
# PERSISTS, so the stamp it left was read by the NEXT run at the FIRST site, where the limb was
# still armed, and there a short payload was served with NO re-fetch and NO raise at all — the
# raise's own remediation text, "re-run after it does", being what triggered it (P11.79).
# v74 deletes the limb and the parameter. THE OWNER'S PRINCIPLE, not a judgement made here: a
# filesystem mtime is not evidence about a file's contents, and any repair that leaves mtime in
# the completeness decision is rejected. Where a spurious raise and a silent wrong rate conflict,
# the raise wins — a raise is REPORTED (217b) and a wrong risk-free rate is not.
_U78 = tempfile.mkdtemp(prefix="test_ust78_")
_P78 = os.path.join(_U78, "ust_202608.xml")
_SHORT78 = _ust([("2026-08-03", 4.10), ("2026-08-04", 4.21)])          # stops 24 days before as_of
_FULL78 = _ust([("2026-08-03", 4.10), ("2026-08-04", 4.21), ("2026-08-27", 4.99)])
_A78 = M._as_of_date("2026-08-28", "t")

def _covers78(**kw):
    """_month_file_covers, with a REJECTED parameter reported as a FAILED CHECK, not a crash.
    v71's signature took `mtime_is_evidence`; v74's does not, and a TypeError out of here would
    abort the suite mid-file and print no count — which is not evidence in either direction.
    Same doctrine as test_regression's `_before`: a missing token is a failed assertion."""
    try:
        return M._month_file_covers(_P78, _A78, "202608", **kw)
    except TypeError as e:
        return f"PARAMETER REJECTED: {e}"

# THE CLOCK IS PINNED BY THE FIXTURE, NOT BY THE BOX — every mtime below is set explicitly, so
# these assertions say the same thing on any date. Under v71 that mattered; under v74 the point
# is that it CANNOT matter, which is what the sweep asserts.
open(_P78, "w", encoding="utf-8").write(_SHORT78)
_verdicts78 = {}
for _st in ("2026-08-05", "2026-08-31", "2026-09-01", "2026-09-02", "2027-01-01"):
    os.utime(_P78, (dt.datetime.fromisoformat(_st).timestamp(),) * 2)
    _verdicts78[_st] = _covers78()
ok(all(v is not None and not str(v).startswith("PARAMETER REJECTED") for v in _verdicts78.values()),
   "P11.78 a just-re-fetched file may not use its own mtime as evidence of completeness — a "
   "payload stopping 2026-08-04 against a deadline of 2026-08-24 is SHORT at every one of five "
   "mtimes spanning mid-month, month end, the day after, and four months later",
   " | ".join(f"{k}: {'SHORT' if v else 'served'}" for k, v in _verdicts78.items()))

open(_P78, "w", encoding="utf-8").write(_FULL78)
_full78 = {}
for _st in ("2026-08-05", "2026-09-02"):
    os.utime(_P78, (dt.datetime.fromisoformat(_st).timestamp(),) * 2)
    _full78[_st] = _covers78()
ok(all(v is None for v in _full78.values()),
   "P11.79 and a COMPLETE file is served at every mtime too — the verdict is a function of the "
   "bytes alone, so the same file cannot be complete on one run and short on the next because "
   "something touched the inode",
   " | ".join(f"{k}: {'SHORT' if v else 'complete'}" for k, v in _full78.items()))

# THE PARAMETER IS GONE, NOT DEFAULTED. A `mtime_is_evidence` that still existed and defaulted to
# False would leave the decision reachable by any caller that passed True — a deleted limb with a
# door left in it, which is the shape C11 exists to catch.
open(_P78, "w", encoding="utf-8").write(_SHORT78)
os.utime(_P78, (dt.datetime(2026, 9, 2).timestamp(),) * 2)
ok(str(_covers78(mtime_is_evidence=True)).startswith("PARAMETER REJECTED"),
   "P11.79 and the parameter is REMOVED rather than defaulted — a caller cannot re-arm the limb, "
   "because there is no limb and no argument that reaches one",
   repr(_covers78(mtime_is_evidence=True))[:140])

# THE SOURCE, because a limb can come back. CODE, not comments: this file and macro.py both
# EXPLAIN the deleted limb at length, and a substring test over raw source would read the
# explanation as the deed — the same defect as matching the automerge trailer anywhere in a
# message instead of as a whole line.
def _code74(fn):
    """The function's EXECUTABLE body: no comments, no docstring. Parsed and unparsed rather
    than filtered by line, because the first cut of this dropped `#` lines and `\"\"\"` delimiters
    and left the docstring PROSE in — and both this file and macro.py explain the deleted limb
    at length there, so the check read the explanation as the deed and failed on its own
    apparatus. ast.unparse gives the statements and nothing else."""
    node = ast.parse(textwrap.dedent(inspect.getsource(fn))).body[0]
    if (node.body and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)):
        node.body = node.body[1:]                      # the docstring is not code
    return ast.unparse(node)
_cov74 = _code74(M._month_file_covers)
_ser74 = _code74(M.treasury_series)
ok("getmtime" not in _cov74 and "mtime" not in _cov74,
   "P11.79 _month_file_covers reads no mtime anywhere in its executable body — completeness is "
   "decided from what the file contains, which is the only thing that is the same on the run "
   "that wrote it and on every run after", _cov74[-200:])
ok("mtime_is_evidence" not in _ser74,
   "P11.79 and treasury_series passes no mtime flag at either call site — v71 disarmed the limb "
   "at the post-re-fetch `still` site only, which left it armed at the cache gate above, where "
   "the NEXT run read the stamp this one left", _ser74[-200:])

# THE WHOLE-PIPELINE REPRODUCTION, three runs, the one P11.79 was registered from. Before v74:
# run 1 raised and runs 2 and 3 returned ('2026-08-04', 4.21) with the fetch count still at one.
_U79 = tempfile.mkdtemp(prefix="test_ust79_")
_P79 = os.path.join(_U79, "ust_202608.xml")
os.environ["SEC_CACHE"] = _U79
importlib.reload(M)
class _Curl79:
    """A feed that comes back STILL SHORT, and counts how often it is asked."""
    CalledProcessError = subprocess.CalledProcessError
    fetches = 0
    @staticmethod
    def run(cmd, **kw):
        _Curl79.fetches += 1
        open(cmd[cmd.index("-o") + 1], "w", encoding="utf-8").write(_SHORT78)
        return subprocess.CompletedProcess(cmd, 0)
M.subprocess = _Curl79
open(_P79, "w", encoding="utf-8").write(_SHORT78)
os.utime(_P79, (dt.datetime(2026, 8, 5).timestamp(),) * 2)      # cached mid-month by an earlier run
_runs79 = []
for _r in (1, 2, 3):
    _b = _Curl79.fetches
    _v, _e = call(lambda: M.treasury_10y("2026-08-28"))
    _runs79.append((_v, _e, _Curl79.fetches - _b))
ok(all(v is None and isinstance(e, RuntimeError)
       and getattr(e, "code", None) == "macro.treasury_cache_stale" and f == 1
       for v, e, f in _runs79),
   "P11.79 no run returns an incomplete month silently — each of three consecutive runs re-fetches "
   "and RAISES macro.treasury_cache_stale. Runs 2 and 3 are the defect: _download's write "
   "persists, so the stamp it left was read by the next run as proof the month was final, and the "
   "raise's own 'RE-RUN AFTER IT DOES' was the instruction that triggered the silent serve",
   " | ".join(f"run {i+1}: {'RAISED ' + str(getattr(e, 'code', None)) if e else repr(v)} fetches+{f}"
              for i, (v, e, f) in enumerate(_runs79)))
M.subprocess = _real_sub
os.environ["SEC_CACHE"] = TMP
importlib.reload(M)


# ---------------------------------------------------------------- P11.120 · the COLD cache is gated
print("\n-- v78 / P11.120 · the coverage verdict is taken from the bytes SERVED, cache or no cache")
# Every repair of this gate so far — P8.72, P9.9, P11.78, P11.79 — worked on the CACHED path, and
# every fixture for it (including the three blocks above) writes the short payload to disk BEFORE
# the first call. The verdict was computed only where a readable cached payload existed, so with an
# empty cache directory the whole re-fetch-and-re-test block was skipped and the download was
# served straight out with no coverage test of any kind. The default cache root is a temp
# directory, so in a fresh container EVERY run is run 1. The state is constructed here: nothing is
# written to the cache dir, the same short body is served, and the same three runs are made.
_U120 = tempfile.mkdtemp(prefix="test_ust120_")
os.environ["SEC_CACHE"] = _U120
importlib.reload(M)
_SHORT120 = _ust([("2026-08-03", 4.10), ("2026-08-04", 4.21)])         # stops 24 days before as_of
_FULL120 = _ust([("2026-08-03", 4.10), ("2026-08-04", 4.21), ("2026-08-27", 4.99)])

class _Curl120:
    """A feed that comes back short, and counts how often it is asked. No process is spawned."""
    CalledProcessError = subprocess.CalledProcessError
    body, fetches = _SHORT120, 0
    @staticmethod
    def run(cmd, **kw):
        _Curl120.fetches += 1
        open(cmd[cmd.index("-o") + 1], "w", encoding="utf-8").write(_Curl120.body)
        return subprocess.CompletedProcess(cmd, 0)
M.subprocess = _Curl120
ok(not os.path.exists(os.path.join(_U120, "ust_202608.xml")),
   "P11.120 (control) the cache directory is EMPTY before the first call — this is the state no "
   "fixture in the corpus had constructed, and it is the state every run in a fresh container is in",
   os.listdir(_U120))
_runs120 = []
for _r in (1, 2, 3):
    _b = _Curl120.fetches
    _v120, _e120 = call(lambda: M.treasury_10y("2026-08-28"))
    _runs120.append((_v120, _e120, _Curl120.fetches - _b))
ok(_runs120[0][0] is None and isinstance(_runs120[0][1], RuntimeError)
   and getattr(_runs120[0][1], "code", None) == "macro.treasury_cache_stale",
   "P11.120 THE FIRST RUN ON A FRESH BOX RAISES: a payload fetched by this call and short for its "
   "as_of is refused exactly as a cached one is. It returned ('2026-08-04', 4.21) for an as_of of "
   "2026-08-28 — a print 24 days before as_of, up to 79bp of risk-free rate into Ke and every DCF — "
   "because the verdict was computed only where a cache already existed",
   f"{_runs120[0][0]!r} {type(_runs120[0][1]).__name__ if _runs120[0][1] else None}: {str(_runs120[0][1])[:140]}")
ok(all(v is None and getattr(e, "code", None) == "macro.treasury_cache_stale" for v, e, _f in _runs120),
   "P11.120 and all three runs return the SAME verdict on the same bytes and the same as_of — the "
   "defect was that run 1 served and runs 2 and 3 raised, one payload with two verdicts decided by "
   "whether the box happened to hold a cache",
   " | ".join(f"run {i+1}: {'RAISED ' + str(getattr(e, 'code', None)) if e else repr(v)}"
              for i, (v, e, _f) in enumerate(_runs120)))
ok(_runs120[0][2] == 1,
   "P11.120 and the cold run fetches ONCE, not twice — there was no cached copy to re-fetch over, "
   "so a second download of the same bytes would prove nothing and the refusal is immediate",
   f"fetches on run 1: {_runs120[0][2]}")
# THE CONTROL, on the same cold state: the gate is a coverage test, not a blanket refusal of a
# fetched payload. A cold box whose fetch comes back COMPLETE is served, in one fetch.
_U120b = tempfile.mkdtemp(prefix="test_ust120b_")
os.environ["SEC_CACHE"] = _U120b
importlib.reload(M)
M.subprocess = _Curl120
_Curl120.body = _FULL120
_b120 = _Curl120.fetches
_v120b, _err = call(lambda: M.treasury_10y("2026-08-28"))
ok(_err is None and _v120b == ("2026-08-27", 4.99) and _Curl120.fetches - _b120 == 1,
   "P11.120 (control) a COLD box whose fetch comes back complete is served on the first run in one "
   "fetch — the gate reads the coverage of the bytes, so it cannot turn a fresh container into a "
   "box that can never build a risk-free rate",
   f"{_v120b!r} {_err!r} fetches+{_Curl120.fetches - _b120}")
# THE VERDICT IS PROVENANCE-FREE BY CONSTRUCTION, not by a second copy of the rule: one function
# takes the bytes and both routes ask it. _month_file_covers is the file-shaped caller of it, which
# is why the P11.78/P11.79 assertions above still drive it by path.
_A120 = M._as_of_date("2026-08-28", "t")
def _covers120(text):
    """The bytes-shaped coverage test, with a MISSING function reported as a failed check rather
    than an AttributeError that aborts the file and prints no count — the same doctrine as
    _covers78 above, where a rejected parameter is a failed assertion and not a crash."""
    fn = getattr(M, "_payload_covers", None)
    return "FUNCTION ABSENT" if fn is None else fn(text, _A120, "202608")
ok(_covers120(_SHORT120) is not None and _covers120(_FULL120) is None,
   "P11.120 the coverage test is answerable about a DOCUMENT, with no path and no filesystem "
   "anywhere in it — it was reachable only through a path, and treasury_series only ever handed it "
   "a path that already held a cached payload",
   f"{_covers120(_SHORT120)!r} / {_covers120(_FULL120)!r}")
_ser120 = _code74(M.treasury_series)
ok("_month_file_covers" not in _ser120,
   "P11.120 and treasury_series decides from the payload it is about to parse, never from a file "
   "it may or may not find: the gate read `_month_file_covers(p, a, month) if _payload_ok(p, "
   "expect) else None`, and the else-branch of that conditional was the cold path serving "
   "untested bytes", _ser120[:200])
M.subprocess = _real_sub
os.environ["SEC_CACHE"] = TMP
importlib.reload(M)


# ---------------------------------------------------------------- P11.121 · who filed, not who sent
print("\n-- v78 / P11.121 · sched13's latest-per-filer key was the EDGAR transmitting agent")
# The P10.15/P10.16 fixture above uses two accessions under ONE prefix and ONE reporting person and
# asserts a length of one against a payload that has only one filer, so the collision was
# unconstructed. It is constructed here: THREE filings, TWO reporting persons, and a prefix SHARED
# by two different holders — the shape the repo's own harvest fixtures show is ordinary (5 of 11
# prefixes differ from the filing entity's CIK, and one prefix is shared by three subjects).
FIX["9100-26-0001_sc13.xml"] = _sc13("GREENFIELD CAPITAL LLC", "9.8", "19000000", "2026-05-04",
                                     "The Reporting Person intends to seek BOARD REPRESENTATION and a sale of the company.")
FIX["9100-26-0002_sc13.xml"] = _sc13("NORTHSTAR INDEX FUNDS", "6.1", "12000000", "2026-05-29",
                                     "Held for investment in the ordinary course. PASSIVE.")
FIX["9200-26-0001_sc13.xml"] = _sc13("GREENFIELD CAPITAL LLC", "4.4", "8000000", "2026-01-30",
                                     "Held for investment. PASSIVE; no plans or proposals.")
FIX["9200-26-0002_sc13.xml"] = ('<?xml version="1.0"?><edgarSubmission><formData><coverPageHeader>'
                                "<percentOfClass>7.7</percentOfClass>"
                                "<aggregateAmountOwned>15000000</aggregateAmountOwned>"
                                "</coverPageHeader></formData></edgarSubmission>")   # states NO reporting person
for _a in ("9100-26-0001", "9100-26-0002", "9200-26-0001", "9200-26-0002"):
    FILES[_a] = [f"{_a}-index.htm", "sc13.xml"]
# 9100-26-0001 and 9100-26-0002 went out through ONE agent and are TWO different holders; the
# activist is the earlier of the two. 9200-26-0001 is the SAME holder as 9100-26-0001, filing
# earlier through a DIFFERENT agent — so the two keys disagree in both directions at once.
_SC121 = dict(
    form=["SC 13D/A", "SC 13G/A", "SC 13G"],
    filingDate=["2026-05-10", "2026-06-01", "2026-02-03"],
    accessionNumber=["9100-26-0001", "9100-26-0002", "9200-26-0001"],
    primaryDocument=["sc13.xml", "sc13.xml", "sc13.xml"],
    reportDate=["2026-05-10", "2026-06-01", "2026-02-03"],
    items=["", "", ""])
_use_sub(_SC121)
_s121, _e121 = call(lambda: E.sched13(FIXCIK, "2026-01-01", "2026-06-30"))
_act121 = [r for r in (_s121 or []) if "BOARD REPRESENTATION" in r.get("purpose", "")]
ok(_e121 is None and len(_act121) == 1 and _act121[0]["pct"] == ["9.8"]
   and _act121[0]["shares"] == ["19000000"],
   "P11.121 THE ACTIVIST IS IN THE RECORD: the reduction keyed on `acc.split('-')[0]`, the EDGAR "
   "TRANSMITTING AGENT, so a 13D/A at 9.8% and 19,000,000 shares stating an intent to seek board "
   "representation and a sale of the company was deleted — with no raise and no receipt — because "
   "it was transmitted through the same agent as a later PASSIVE 13G/A from a DIFFERENT holder, "
   "whose date and accession sorted higher. This is the sole pinned source for activism",
   f"{_e121!r} {[(r['filed'], r['pct'], r['purpose'][:30]) for r in (_s121 or [])]}")
_gf121 = [r for r in (_s121 or []) if "GREENFIELD" in " ".join(r.get("names", []))]
ok(_e121 is None and len(_gf121) == 1 and _gf121[0]["filed"] == "2026-05-10"
   and _gf121[0]["pct"] == ["9.8"],
   "P11.121 and the SAME holder filing through two different agents is ONE key, reduced to its "
   "latest: the prefix key published GREENFIELD's superseded 4.4% January 13G as its current "
   "stake, because that one went out through another agent. Two filers merged and one filer split, "
   "off the same key, on one payload",
   f"{[(r['filed'], r['pct']) for r in _gf121]}")
# keys are read only where present: a row that carries none is a FAILED CHECK here, never a
# KeyError that aborts the file and prints no count (the _covers78 doctrine, one screen up).
_keys121 = sorted(r["filer_key"] for r in (_s121 or []) if "filer_key" in r)
ok(_e121 is None and len(_s121 or []) == 2
   and _keys121 == ["GREENFIELD CAPITAL LLC", "NORTHSTAR INDEX FUNDS"]
   and all("filer_cik" not in r for r in (_s121 or [])),
   "P11.121 the key is published as what it IS — the reporting person the document declares — and "
   "the field asserting a CIK it did not hold is withdrawn: `filer_cik` carried the transmitting "
   "prefix under a docstring reading 'per filer CIK'. The accession is still on the row",
   f"keys={_keys121!r} fields={[sorted(r) for r in (_s121 or [])]}")
_SC121B = dict(_SC121, form=["SC 13D/A"], filingDate=["2026-05-10"],
               accessionNumber=["9200-26-0002"], primaryDocument=["sc13.xml"],
               reportDate=["2026-05-10"], items=[""])
_use_sub(_SC121B)
_s121b, _e121b = call(lambda: E.sched13(FIXCIK, "2026-01-01", "2026-06-30"))
ok(_s121b is None and isinstance(_e121b, RuntimeError) and "NO FILER IDENTITY" in str(_e121b),
   "P11.121 and a schedule that states no reporting person RAISES rather than being keyed on the "
   "prefix — the fallback to the transmitting agent IS the defect, so a filing whose identity "
   "cannot be read is reported (217b), not grouped under a name it never gave",
   f"{_s121b!r} {type(_e121b).__name__ if _e121b else None}: {str(_e121b)[:140]}")
FIX["sub_320193.json"] = _SUB_SAVE


# ---------------------------------------------------------------- P11.122 · the two silent []s
print("\n-- v78 / P11.122 · rfiles and rfile_rows returned [] on a payload that matched nothing")
# Both are PINNED providers — discrete quarterly cash flow comes by YTD subtraction from these
# renders (data-sources.md:75) and the IFRS capex fallback is required to NAME the route it used
# (data-sources.md:510) — and both carried ZERO assertions across all eleven suites, which is how a
# silent [] survived in the one file whose own doctrine, one screen above them, reads "index first,
# the regex as fallback, and RAISE on empty. Never return [] quietly."
def _fsum(reports):
    """A FilingSummary.xml. `reports` = [(HtmlFileName, LongName)]."""
    return ('<?xml version="1.0"?><FilingSummary><MyReports>' + "".join(
        f"<Report><HtmlFileName>{h}</HtmlFileName><LongName>{n}</LongName></Report>" for h, n in reports)
        + "</MyReports></FilingSummary>")

FIX["fs_9300-26-0001.xml"] = _fsum([("R2.htm", "0000002 - Statement - CONSOLIDATED BALANCE SHEETS"),
                                    ("R7.htm", "0000007 - Statement - CONSOLIDATED STATEMENTS OF CASH FLOWS")])
FIX["fs_9300-26-0002.xml"] = _fsum([])                       # landed clean, names nothing
FIX["9300-26-0001_R7.htm"] = ("<html><body><table>"
                              "<tr><th>CASH FLOWS</th><th>Six Months Ended</th></tr>"
                              "<tr><td>Net cash provided by operating activities</td><td>1,234</td></tr>"
                              "</table></body></html>")
FIX["9300-26-0001_R9.htm"] = ("<html><body><table>"
                              "<tr><td>Definition: the entity's policy for ...</td></tr>"
                              "</table></body></html>")      # a named R-file with no data row
_rf, _erf = call(lambda: E.rfiles(FIXCIK, "9300-26-0001", r"CASH FLOWS$"))
ok(_erf is None and _rf == [("R7.htm", "0000007 - Statement - CONSOLIDATED STATEMENTS OF CASH FLOWS")],
   "P11.122 (control) a pattern that MATCHES still returns exactly its report — the repair is a "
   "raise on empty, not a change to what a match means", f"{_rf!r} {_erf!r}")
_rf2, _erf2 = call(lambda: E.rfiles(FIXCIK, "9300-26-0001", r"SEGMENT REPORTING"))
ok(_rf2 is None and isinstance(_erf2, RuntimeError)
   and "none of its 2 named reports matched" in str(_erf2) and "SEGMENT REPORTING" in str(_erf2),
   "P11.122 a FilingSummary that landed clean and matched NOTHING raises and names the pattern and "
   "the reports it saw — it returned [], which is indistinguishable from an empty render, into the "
   "IFRS capex fallback route that is required to name the route it used",
   f"{_rf2!r} {type(_erf2).__name__ if _erf2 else None}: {str(_erf2)[:140]}")
_rf3, _erf3 = call(lambda: E.rfiles(FIXCIK, "9300-26-0002", r"CASH FLOWS$"))
ok(_rf3 is None and isinstance(_erf3, RuntimeError) and "NO <Report>" in str(_erf3),
   "P11.122 and a summary carrying no named report at all is a DIFFERENT message from a pattern "
   "miss — the document versus the caller, as damodaran_betas already separates its vintage miss "
   "from its industry miss", f"{_rf3!r} {str(_erf3)[:140]}")
_rr, _err = call(lambda: E.rfile_rows(FIXCIK, "9300-26-0001", "R7.htm"))
ok(_err is None and _rr and _rr[0] == ["CASH FLOWS", "Six Months Ended"]
   and _rr[1] == ["Net cash provided by operating activities", "1,234"],
   "P11.122 (control) a render with data rows returns them unchanged", f"{_rr!r} {_err!r}")
_rr2, _err2 = call(lambda: E.rfile_rows(FIXCIK, "9300-26-0001", "R9.htm"))
ok(_rr2 is None and isinstance(_err2, RuntimeError) and "NO data row" in str(_err2)
   and "<tr> block(s) seen" in str(_err2),
   "P11.122 and a NAMED R-file that renders no data row raises, counting the <tr> blocks it saw — "
   "it returned [] into the YTD subtraction that builds discrete quarterly cash flow, where an "
   "empty list reads as a quarter with no data rather than as a render nobody could parse",
   f"{_rr2!r} {type(_err2).__name__ if _err2 else None}: {str(_err2)[:140]}")


# ---------------------------------------------------------------- P11.123 · the JOINT Form 4
print("\n-- v78 / P11.123 · a joint Form 4 stamped the first reporting owner on every transaction")
# Every Form 4 fixture in the corpus (_f4 above, and every use of it) builds a document with ONE
# reporting-owner block, so the joint shape — a director and their family trust, two co-filing
# funds, an officer and their LLC, all ordinary — was unconstructed, and the suite asserted the
# distinct counts against a one-owner payload. It is constructed here.
def _f4_joint(owners, txs):
    """A Form 4 declaring SEVERAL <reportingOwner> blocks. `txs` = [(code, shares)]."""
    body = "".join(
        "<nonDerivativeTransaction>"
        f"<transactionDate><value>2026-05-1{i}</value></transactionDate>"
        f"<transactionCoding><transactionFormType>4</transactionFormType>"
        f"<transactionCode>{c}</transactionCode><aff10b5One>0</aff10b5One></transactionCoding>"
        f"<transactionAmounts><transactionShares><value>{sh}</value></transactionShares>"
        "<transactionPricePerShare><value>10.00</value></transactionPricePerShare>"
        "<transactionAcquiredDisposedCode><value>D</value></transactionAcquiredDisposedCode>"
        "</transactionAmounts><postTransactionAmounts>"
        "<sharesOwnedFollowingTransaction><value>5000</value></sharesOwnedFollowingTransaction>"
        "</postTransactionAmounts><ownershipNature>"
        "<directOrIndirectOwnership><value>D</value></directOrIndirectOwnership></ownershipNature>"
        "</nonDerivativeTransaction>" for i, (c, sh) in enumerate(txs))
    own = "".join(f"<reportingOwner><reportingOwnerId><rptOwnerName>{o}</rptOwnerName></reportingOwnerId>"
                  "<reportingOwnerRelationship><officerTitle>EVP</officerTitle>"
                  "</reportingOwnerRelationship></reportingOwner>" for o in owners)
    return ('<?xml version="1.0"?><ownershipDocument>' + own +
            "<nonDerivativeTable>" + body + "</nonDerivativeTable><footnotes></footnotes></ownershipDocument>")

_OWN123 = ["MERIDIAN GAIL A", "MERIDIAN FAMILY TRUST"]
FIX["9400-26-0001_f4.xml"] = _f4_joint(_OWN123, [("S", 4000), ("S", 6000)])
FILES["9400-26-0001"] = ["9400-26-0001-index.htm", "f4.xml"]
_use_sub(dict(form=["4"], filingDate=["2026-06-12"], accessionNumber=["9400-26-0001"],
              primaryDocument=["f4.xml"], reportDate=["2026-06-11"], items=[""]))
_t123, _e123 = call(lambda: E.form4s(FIXCIK, "2026-06-01", "2026-06-30"))
_owners123 = [r["owners"] for r in (_t123 or []) if "owners" in r]
ok(_e123 is None and len(_t123 or []) == 2 and _owners123 == [_OWN123, _OWN123],
   "P11.123 EVERY ROW CARRIES THE FULL DECLARED POPULATION: the owner was ONE re.search and the "
   "first name was stamped on every transaction while the other reporting owners were discarded, "
   "so on a two-owner filing both transactions came back under the first owner and the second "
   "owner appeared NOWHERE in the return",
   f"{_e123!r} {[(r.get('owner'), sorted(r)) for r in (_t123 or [])]}")
_seen123 = {n for r in (_t123 or []) if "owners" in r for n in r["owners"]}
ok("MERIDIAN FAMILY TRUST" in _seen123,
   "P11.123 and the second reporting person is IN the return — the trust on a director-and-trust "
   "filing was invisible to every downstream reader, which is the P4.25 harm (understating the "
   "scored distinct counts) at the sibling case P4.25 did not touch: P4.25 covers the pattern "
   "MISSING and collapsing to '?', this is the pattern MATCHING and the rest being discarded",
   f"{sorted(_seen123)}")
_sum123, _es123 = call(lambda: E.form4_summary(_t123 or []))
# read only where present: a summary that states none of this is a FAILED CHECK, never a KeyError
# that aborts the file and prints no count (the _covers78 doctrine again).
_pop123 = {k: _sum123[k] for k in ("declared_persons", "reporting_persons", "joint_filings")
           if isinstance(_sum123, dict) and k in _sum123}
ok(_es123 is None and _pop123 == dict(declared_persons=2, reporting_persons=sorted(_OWN123),
                                      joint_filings=["9400-26-0001"]),
   "P11.123 and the summary STATES the declared population and the filings it came from, so a "
   "reader can compare the counts against the filings — the summary read one distinct seller "
   "where the document declares two reporting persons, with nothing on the page saying so",
   f"{_es123!r} {_pop123!r}")
ok(_es123 is None and _sum123 is not None and _sum123["distinct_sellers"] == 1
   and _sum123["sellers"] == ["MERIDIAN GAIL A"],
   "P11.123 and the COUNTING RULE DOES NOT MOVE: whether a director and their own trust are one "
   "seller or two is a rulebook question reserved to the owner, so distinct_sellers still counts "
   "the first declared reporting person per transaction. The population is made visible; the rule "
   "over it is not decided here", f"{_sum123 and (_sum123['distinct_sellers'], _sum123['sellers'])}")
FIX["sub_320193.json"] = _SUB_SAVE


print(f"\n  test_datalayer: {P}/{P+F}")
sys.exit(1 if F else 0)
