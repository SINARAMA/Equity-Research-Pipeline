"""Fixtures for primitives.per_share_identity() and the escalation it now gates.

THE EXPECTED VERDICTS ARE NOT OBVIOUS AND TWO OF THEM CHANGED WHEN THE CHECK WAS SCOPED.
Recorded here so the reasoning survives:

  FAST  RAISE  2018Q1 ratio 0.4955 against a tagged 2.0 -- EPS restated through the 2019
               split, shares left as filed. INSIDE the 10-year window, so it blocks.
  AOS   PASS   Its two real breaks are 2015Q1/Q2, eleven years back. Rule 40c reads EPS
               over FIVE years and the margin history reads EBIT, not EPS -- nothing
               consumes 2015 EPS. Recorded in `out_of_window`, never silently dropped.
               NOTE this is the name the DELETED ratio instrument false-positived on, for
               its 2009 earnings collapse. The identity ignores 2009 entirely.
  POOL  PASS   Tags 2009 share counts in THOUSANDS -- a genuine issuer units defect, but
               seventeen years back. Also recorded out-of-window. POOL has no tagged
               split at all, which is why the check must run on EVERY filer: a split-
               gated version would never see it.
  ODFL  PASS   Was escalating under the blanket rule; the identity holds across 95
               periods, so it RELEASES. This is the promotion the gate was blocking.
  CAT   PASS   The gate's zero-event control (2009 earnings collapse, no split).
  LIN   PASS   The gate's zero-event control (2018 Praxair merger, no split).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# v63 / P7.9: was "/home/claude/v37/scripts", a path from a reclaimed cloud session.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import primitives as P, xbrl
from primitives import SourcingRaise

# ---- THE TWO AS-OF DATES THIS SUITE READS BEHIND (v68 / P10.9, P10.11, P10.21) ----------
# Every data function in `primitives` now takes a REQUIRED as-of date and cuts its facts on
# `filed`, so this file has to state which wall each block is standing behind. It used to
# state none at all: it ran the whole chain over all seven filers on the FULL payload and
# asserted break/scale/applied counts that were only ever true there. The register's own words
# on that -- it "carries 'P5.4 next_fy_end on a backtest date' at :237-243, so the file knows
# how to write an as-of check; it was written for the one function that has the parameter and
# never asked why its neighbours do not".
#
#   FIX_AS_OF  the date the seven fixtures were RECORDED at (`_provenance.fetched_utc`, and
#              every fact in all seven is filed on or before it). Reading the live filers
#              behind this wall is what keeps the six verdicts above unchanged: the point is
#              that the as-of date is now STATED, not that the answers move.
#   SYN_AS_OF  past the end of every synthetic fixture below, whose facts are stamped
#              filed=2026-02-01 and whose periods run to 2026-12-31. Same reason.
#
# The blocks that pin the DEFECT pass an earlier date on purpose; they say so where they do.
FIX_AS_OF = "2026-08-31"
SYN_AS_OF = "2027-06-30"

CASES = [("FAST", "0000815556", "RAISE", 1, 0), ("AOS",  "0000091142", "PASS", 0, 2),
         ("POOL", "0000945841", "PASS",  0, 2), ("ODFL", "0000878927", "PASS", 0, 0),
         ("ORLY", "0000898173", "PASS",  0, 0), ("CAT",  "0000018230", "PASS", 0, 0),
         ("LIN",  "0001707925", "PASS",  0, 0)]

ok = fail = 0
def check(name, cond, detail=""):
    global ok, fail
    print(f"  {'PASS' if cond else 'FAIL'}  {name}" + (f"   {detail}" if detail else ""))
    ok, fail = ok + bool(cond), fail + (not cond)

# v65 / P8.1: THIS SUITE MAKES NO NETWORK CALL. It used to open with SEVEN LIVE
# `data.sec.gov` fetches -- `xbrl.companyfacts` has no cache, and no fixture had ever existed in
# git -- so one denied CONNECT raised a bare urllib error at the first statement and the whole
# file died, taking the SIXTEEN OFFLINE CHECKS BELOW with it: the attestation for P5.1, P5.3,
# P5.4, P5.5, P5.14, P4.3 and P7.9. `scripts/release.sh` runs this suite, so the gate's verdict
# depended on a third party's uptime and NO OFFLINE OPERATOR COULD BUILD THE PACKAGE AT ALL --
# against lens L8's own contract that the chain runs "with no network and no terminal".
#
# v64 got half-way twice and neither half closed it. One leg moved the live block last and made
# its failure classified, which recovered the sixteen checks and still blocked the build. The
# other made it SKIP, which unblocked the build by not running the evidence. Both were arguing
# about what to do when the payloads are missing. THE FIX IS TO STOP THEM BEING MISSING.
#
# `harvest/companyfacts/` now carries all seven, TRIMMED to the concepts primitives actually
# reads with superseded restatements dropped -- 22.1 MB of raw documents down to 329 KB, every
# value verbatim, full-vs-trimmed equivalence proven over every object this file reads. The
# network path lives in `harvest/refresh_companyfacts.py` and NOWHERE ELSE, so a refresh is a
# deliberate act with a command behind it. That is the P4.22 lesson: a fetch layer that quietly
# served whatever it last got is the defect, so the preference is explicit and one-directional.
#
# A MISSING OR INCOMPLETE FIXTURE IS A FAILURE, NEVER A SKIP. Nothing here degrades quietly: the
# check below fails, the suite exits non-zero and the build stops, which is right -- the evidence
# really would be missing, and a suite that reports green while skipping is the pattern this
# project has now found three times (P8.1, P8.47, P8.81).
FIXTURES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "harvest", "companyfacts")


REFRESH_ENV = "STOCK_ANALYSIS_REFRESH_FIXTURES"


def _filer_facts(cik):
    """The committed fixture for `cik`. NO NETWORK on this path, ever.

    The one way to reach data.sec.gov from here is to set STOCK_ANALYSIS_REFRESH_FIXTURES=1,
    which exists so a refresh can be verified in place before it is committed. It is opt-in,
    it is loud, and it is not what CI or `release.sh` do.
    """
    p = os.path.join(FIXTURES, f"CIK{int(cik):010d}.json")
    if os.environ.get(REFRESH_ENV) == "1":
        print(f"    [{REFRESH_ENV}=1] fetching CIK{int(cik):010d} LIVE, not reading the fixture")
        return xbrl.companyfacts(cik)
    if not os.path.exists(p):
        raise RuntimeError(
            f"missing fixture {p}. This suite reads committed evidence and does NOT fetch: "
            f"record it with `python3 harvest/refresh_companyfacts.py`, which is the only "
            f"thing in the repository that uses the network. It may not be synthesised — the "
            f"expected verdicts are facts about real filings (v65 / P8.1).")
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def _fixture_coverage():
    """Every concept `primitives` reads must be PRESENT in the fixtures that carry it.

    Derived from primitives' own constants, never re-typed: a tag added there and not recorded
    into the fixtures would otherwise be silently absent, and an absent tag reads as "this filer
    does not report it" rather than as a hole in the evidence. That is P8.6's hand-written list
    and P8.55's hand-maintained unit words, one layer down. Returns (missing, present).
    """
    need = set(P.SPLIT_TAGS) | set(P._SHARES_D) | set(P._NETINC) | {"EarningsPerShareDiluted"}
    seen = set()
    for _, cik, *_ in CASES:
        f = _filer_facts(cik)
        for tags in f.get("facts", {}).values():
            seen |= set(tags)
    # A fallback tag no filer here reports is legitimately absent; what must hold is that the
    # PRIMARY reader of each family found something in every fixture.
    primary = {P._SHARES_D[0], P._NETINC[0], "EarningsPerShareDiluted"}
    return sorted(primary - seen), sorted(seen & need)


def live_filer_checks():
    print("\nper_share_or_raise, gated on the accounting identity")
    for tk, cik, want, n_in, n_out in CASES:
        f = _filer_facts(cik)
        try:
            P.per_share_or_raise(f, as_of=FIX_AS_OF); got = "PASS"
        except SourcingRaise:
            got = "RAISE"
        r = P.per_share_identity(f, as_of=FIX_AS_OF)
        blocking = len(r["breaks"]) + len(r["scale"])
        check(f"{tk} verdict {want}", got == want, f"got {got}")
        check(f"{tk} in-window failures == {n_in}", blocking == n_in, f"got {blocking}")
        check(f"{tk} out-of-window recorded == {n_out}", len(r["out_of_window"]) == n_out,
              f"got {len(r['out_of_window'])}")

    print("\ninstrument soundness")
    aos = P.per_share_identity(_filer_facts("0000091142"), window_years=None,
                               as_of=FIX_AS_OF)
    yrs = {b["period"][:4] for b in aos["breaks"]}
    check("AOS flags 2015 (the real 2:1)", "2015" in yrs, str(sorted(yrs)))
    check("AOS does NOT flag 2009 (the ratio instrument's false positive)", "2009" not in yrs)
    check("AOS breaks corroborated by a tagged factor",
          all(b["kind"] == "CONVENTION (tagged)" for b in aos["breaks"]))
    pool = P.per_share_identity(_filer_facts("0000945841"), window_years=None,
                                as_of=FIX_AS_OF)
    check("POOL's units defect classified SCALE, not CONVENTION",
          all(b["kind"] == "SCALE" for b in pool["breaks"] + pool["scale"]) or
          all(b["kind"] == "SCALE" for b in pool["scale"]))
    check("POOL has no tagged split (so a split-gated check would miss it)",
          pool["tagged_factors"] == [])


# =============================================================================
# The primitives-layer defects. Every fixture below is a SYNTHETIC companyfacts
# shell rather than a live filer: each defect is a shape, not a name, and pinning
# the shape is what stops it coming back under a ticker nobody has fetched yet.
# =============================================================================

def _facts(tags, filed="2026-02-01"):
    """A minimal companyfacts shell. tags: {tag: {unit: [(start, end, val[, filed]), ...]}}.

    A point may carry a FOURTH element, its own filing date. Every point used to be stamped
    with one date, which made the whole shell unusable for an as-of check: a fixture in which
    ten fiscal years were all filed on the same day cannot distinguish a filing the analyst
    could read from one that did not exist yet, and that distinction is the whole of P10.11
    and P10.21."""
    def _pt(p):
        return dict(start=p[0], end=p[1], val=p[2], filed=(p[3] if len(p) > 3 else filed))
    return {"facts": {"us-gaap": {
        tag: {"units": {u: [_pt(p) for p in pts] for u, pts in units.items()}}
        for tag, units in tags.items()}}}


def _verdict(fn, *a, **kw):
    """Run `fn` and report (ok_flag_payload, detail) without letting a raw TypeError
    abort the suite — the point of several of these fixtures is that the ORIGINAL code
    threw an unclassified exception where a SourcingRaise belongs."""
    try:
        return ("value", fn(*a, **kw))
    except SourcingRaise as e:
        return ("raise", e)
    except Exception as e:                       # noqa: BLE001 — the defect itself
        return ("error", e)


# ---- P5.1: one entry per quarter END DATE ------------------------------------
# Two rows describe the SAME quarter under keys that differ only in their START, so
# stitch()'s exact-key variant test never sees them as shared and the contiguity gate
# reads the duplicated end as a 0-day gap. The 8-quarter tail then carried 7 distinct
# ends and sum(tail[-4:]) covered three quarters at full value.
print("\nP5.1  the quarter tail carries one entry per END DATE")
_REV = "RevenueFromContractWithCustomerExcludingAssessedTax"
_OLD = "SalesRevenueNet"
_QTRS = [("2025-01-01", "2025-03-31", 100.0), ("2025-04-01", "2025-06-30", 110.0),
         ("2025-07-01", "2025-09-30", 120.0), ("2025-10-01", "2025-12-31", 130.0),
         ("2026-01-01", "2026-03-31", 140.0), ("2026-04-01", "2026-06-30", 150.0),
         ("2026-07-01", "2026-09-30", 160.0), ("2026-10-01", "2026-12-31", 170.0)]
# a 9M year-to-date whose end falls one day short, so the Q4 derived from FY minus 9M
# starts 2026-09-30 where the TAGGED Q4 starts 2026-10-01: the same quarter, two keys.
_YTD = [("2026-01-01", "2026-09-29", 450.0), ("2026-01-01", "2026-12-31", 620.0)]
p51 = _facts({_REV: {"USD": _QTRS + _YTD}})
kind, r = _verdict(P.quarterly, p51, "revenue", None, 8, as_of=SYN_AS_OF)
if kind == "value":
    ends = [e for _, e in r["tail"]]
    got = len(set(ends)) == 8 and abs(sum(r["quarters"][k] for k in r["tail"][-4:]) - 620.0) < 1e-9
    detail = (f"{len(set(ends))} distinct ends in 8, TTM "
              f"{sum(r['quarters'][k] for k in r['tail'][-4:]):.1f} vs tagged FY 620.0")
else:
    got, detail = False, f"{kind}: {r}"
check("P5.1 8 quarters means 8 DISTINCT ends, and the TTM equals the tagged FY", got, detail)
check("P5.1 and the collapse is recorded, not silent",
      kind == "value" and list(r.get("collapsed_ends") or {}) == ["2026-12-31"],
      str(r.get("collapsed_ends") if kind == "value" else r))

# Two TAGGED generations ending the same day: nothing here may choose between them.
p51b = _facts({_REV: {"USD": _QTRS + _YTD},
               _OLD: {"USD": [("2026-10-02", "2026-12-31", 171.0)]}})
kind, r = _verdict(P.quarterly, p51b, "revenue", None, 8, as_of=SYN_AS_OF)
check("P5.1 two TAGGED quarters ending the same day RAISE quarters.duplicate_end",
      kind == "raise" and r.code == "quarters.duplicate_end",
      r.code if kind == "raise" else f"{kind}: no raise")

# ---- P5.3: a NET interest tag's sign is applied or the branch refuses ---------
# `_INTEREST_NET` only ever set the label: the arithmetic stayed `pretax + interest`, so
# pretax 6000 against +300 of NET interest returned 6300 where the answer is 5700.
print("\nP5.3  the derived-EBIT net-interest branch")
_PT = "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
_NI = "InterestIncomeExpenseNonoperatingNet"
_YRS = [(f"{y}-01-01", f"{y}-12-31") for y in range(2018, 2027)]
p53 = _facts({_PT: {"USD": [(s, e, 6000.0) for s, e in _YRS]},
              _NI: {"USD": [(s, e, 300.0) for s, e in _YRS]}})
kind, r = _verdict(P.ebit_series, p53, as_of=SYN_AS_OF)
check("P5.3 an uncertifiable NET sign RAISES instead of publishing pretax + net interest",
      kind == "raise" and r.code == "ebit.net_interest_sign_unverified",
      (r.code if kind == "raise" else
       f"{kind}: EBIT {list(r['series'].values())[0] if kind == 'value' else r} "
       f"basis {r.get('basis') if kind == 'value' else ''}"))

# The PPG shape: the annual operating-income tag was discontinued in 2022, so the ebit
# series is stale and the derivation runs — but five tagged years remain to certify against.
p53b = _facts({_PT: {"USD": [(s, e, 6000.0) for s, e in _YRS]},
               _NI: {"USD": [(s, e, 300.0) for s, e in _YRS]},
               "OperatingIncomeLoss": {"USD": [(s, e, 5700.0) for s, e in _YRS[:5]]}})
kind, r = _verdict(P.ebit_series, p53b, "2026-12-31", as_of=SYN_AS_OF)
got = (kind == "value" and r.get("sign") == -1
       and abs(r["series"][("2026-01-01", "2026-12-31")] - 5700.0) < 1e-9)
check("P5.3 with a tagged overlap the sign is CERTIFIED and FY2026 EBIT is 5700, not 6300",
      got, (f"{r.get('basis')}" if kind == "value" else f"{kind}: {r}"))
kind, r = _verdict(P.ebit_series, p53, None, 1, as_of=SYN_AS_OF)
check("P5.3 and a caller-supplied sign is honoured and stamped UNCERTIFIED",
      kind == "value" and r.get("sign") == 1 and "SUPPLIED" in r["basis"],
      (r["basis"] if kind == "value" else f"{kind}: {r}"))

# ---- P5.4: next_fy_end reads the RECORDED ends first --------------------------
print("\nP5.4  next_fy_end on a backtest date")
# THE FOURTH ELEMENT IS THE FILING DATE, AND IT IS NEW (P10.11). Every year here used to be
# stamped filed=2026-02-01, i.e. a filer who filed ten fiscal years on one day in 2026 — under
# which no as-of check on this fixture means anything, because a 2021 backtest sees either all
# ten years or none. Each year is filed six weeks after it ends, which is what a 10-K deadline
# actually looks like, and it is what makes the two P4.3/P5.4 dates below distinguishable.
p54 = _facts({"Revenues": {"USD": [(f"{y}-01-01", f"{y}-12-31", 1000.0 + y, f"{y + 1}-02-14")
                                   for y in range(2016, 2026)]}})
kind, r = _verdict(P.next_fy_end, p54, "2021-03-01")
check("P5.4 as of 2021-03-01 the next FY end is 2021-12-31, not the latest filed 2025-12-31",
      kind == "value" and r == "2021-12-31", str(r))
kind, r = _verdict(P.next_fy_end, p54, "2026-03-01")
check("P5.4 and past the last recorded end it still projects forward",
      kind == "value" and r == "2026-12-31", str(r))

# ---- P5.5: the identity raise is not swallowed --------------------------------
# `except SourcingRaise: ident = None` then `ident["breaks"]` — a TypeError with no .code
# on any filer with EPS facts but no share count, no net income and no tagged split.
print("\nP5.5  per_share_or_raise when the identity has no inputs")
p55 = _facts({"EarningsPerShareDiluted": {"USD/shares": [
    (f"{y}-01-01", f"{y}-12-31", 2.0 + 0.1 * (y - 2020)) for y in range(2020, 2026)]}})
kind, r = _verdict(P.per_share_or_raise, p55, as_of=SYN_AS_OF)
check("P5.5 a filer with no share count and no net income raises "
      "per_share.identity_no_inputs, not TypeError",
      kind == "raise" and r.code == "per_share.identity_no_inputs",
      (r.code if kind == "raise" else f"{kind}: {type(r).__name__}: {r}"))

# ---- P5.14: the two latent no-ops --------------------------------------------
print("\nP5.14  the latent pair (a returned exception, and a bare None)")
kind, r = _verdict(P.annual_tag_discontinued, {}, "ebit")
check("P5.14 annual_tag_discontinued RAISES its SourcingRaise instead of returning it",
      kind == "raise" and r.code == "annual.tag_discontinued",
      (r.code if kind == "raise" else f"{kind}: returned {type(r).__name__}"))
kind, r = _verdict(P.implied_pe_sanity, 100.0, [-1.0, -1.0, -1.0, -1.0])
check("P5.14 a loss-maker gets a verdict with applicable=False, never a bare None",
      kind == "value" and isinstance(r, dict) and r.get("applicable") is False
      and r.get("pe") is None, f"{kind}: {r}")
kind, r = _verdict(P.implied_pe_sanity, 100.0, [1.0, 1.0, 1.0])
check("P5.14 and fewer than four quarters is a MISSING INPUT that raises",
      kind == "raise" and r.code == "per_share.implied_pe_insufficient_quarters",
      (r.code if kind == "raise" else f"{kind}: {r}"))

# ---- P4.3 (primitives half): as_of is required, never the wall clock -----------
print("\nP4.3  latest_reported_period took no as_of and filtered on today()")
kind, r = _verdict(P.latest_reported_period, p54, "2021-06-30")
check("P4.3 as of 2021-06-30 the latest reported period is 2020-12-31, not 2025-12-31",
      kind == "value" and r == "2020-12-31", f"{kind}: {r}")
kind, r = _verdict(P.latest_reported_period, p54, None)
check("P4.3 a None as-of raises asof.required rather than becoming today",
      kind == "raise" and r.code == "asof.required",
      (r.code if kind == "raise" else f"{kind}: {r}"))
kind, r = _verdict(P.next_fy_end, p54, None)
check("P4.3 and next_fy_end refuses a None as-of on the same terms",
      kind == "raise" and r.code == "asof.required",
      (r.code if kind == "raise" else f"{kind}: {r}"))



# ---------------------------------------------------------------------------
# From the SECOND LEG of pass 5 (PR #2): the per-share rounding guard read its
# granularity off str(float), which cannot carry a trailing zero.
# ---------------------------------------------------------------------------
# ---- P8.62: the rounding guard reads the SERIES, not one float ----------------
# `dec = len(str(e).split(".")[1])` per value, and a float cannot carry a trailing zero:
# $0.20 printed '0.2' -> dec 1 -> res 25% -> floor max(0.05, 0.50) = 0.50, so a ratio of
# exactly 0.500 fell through `continue` and released. The same quarter at $0.21 got floor
# 0.05 and blocked. Ten-fold, on the last digit of the value, inside one series.
print("\nP8.62  the EPS rounding guard's granularity is a property of the TAG")
_EPS, _SH = "EarningsPerShareDiluted", "WeightedAverageNumberOfDilutedSharesOutstanding"
_NIT, _SPL = "NetIncomeLoss", "StockholdersEquityNoteStockSplitConversionRatio1"


def _identity_facts(eps, shares, net, factor, per=("2026-01-01", "2026-12-31")):
    """One period whose EPS x shares / net income is a chosen ratio, plus a TAGGED factor.
    Synthetic by requirement: data.sec.gov is unreachable here and every live case above
    SKIPs, so the shape — not a ticker — is what this pins."""
    s, e = per
    return _facts({_EPS: {"USD/shares": [(s, e, eps)]},
                   _SH:  {"shares":     [(s, e, shares)]},
                   _NIT: {"USD":        [(s, e, net)]},
                   _SPL: {"pure":       [(s, e, factor)]}})


# EPS 0.20, ratio exactly 0.500, tagged 2.0 — the residual IS the tagged factor.
p810 = _identity_facts(0.20, 1_000_000.0, 400_000.0, 2.0)
kind, r = _verdict(P.per_share_or_raise, p810, as_of=SYN_AS_OF)
check("P8.62 a tagged 2:1 convention break at EPS $0.20 BLOCKS (it was released clean)",
      kind == "raise" and r.code == "per_share.convention_break",
      (r.code if kind == "raise" else f"{kind}: released with breaks="
       f"{len(P.per_share_identity(p810, as_of=SYN_AS_OF)['breaks'])}"))
# The same break one cent up already blocked, which is the whole complaint: one series,
# one instrument, two thresholds an order of magnitude apart.
p810b = _identity_facts(0.21, 1_000_000.0, 420_000.0, 2.0)
kind, rb = _verdict(P.per_share_or_raise, p810b, as_of=SYN_AS_OF)
check("P8.62 and $0.21 blocks on the same ratio — the threshold no longer moves with the digit",
      kind == "raise" and rb.code == "per_share.convention_break",
      (rb.code if kind == "raise" else f"{kind}: {rb}"))
# `hasattr` guards, not a getattr default: the helper's ABSENCE is one of the two states
# this check distinguishes, and the original module has no such function at all — reaching
# for it unguarded aborted the file here and took the four checks below it with it.
_dec = getattr(P, "_print_decimals", None)
check("P8.62 both periods are read at the same granularity",
      P.per_share_identity(p810, as_of=SYN_AS_OF)["checked"]
      == P.per_share_identity(p810b, as_of=SYN_AS_OF)["checked"] == 1
      and _dec is not None and _dec([0.20]) == _dec([0.21]) == 2,
      f"dec(0.20)={_dec([0.20]) if _dec else 'no _print_decimals — read per value'} "
      f"dec(0.21)={_dec([0.21]) if _dec else 'no _print_decimals — read per value'}")

# THE ORLY CASE, which is why this module exists: EPS 0.10, ratio 1/15, tagged 15.0.
# Old floor: dec 1 -> res 50% -> floor 1.00, and |0.0667 - 1| = 0.933 < 1.00. Released.
p810c = _identity_facts(0.10, 1_000_000.0, 1_500_000.0, 15.0)
kind, rc = _verdict(P.per_share_or_raise, p810c, as_of=SYN_AS_OF)
_ic = P.per_share_identity(p810c, as_of=SYN_AS_OF)
check("P8.62 a TAGGED 15:1 break at EPS $0.10 BLOCKS — the ORLY 15x error, released clean",
      kind == "raise" and rc.code == "per_share.convention_break"
      and abs(_ic["worst"] - 15.0) < 1e-6,
      (f"{rc.code} implied {_ic['worst']}" if kind == "raise" else f"{kind}: breaks="
       f"{len(_ic['breaks'])} unresolvable={_ic['unresolvable']}"))

# AND THE DOCSTRING'S OWN WORKED EXAMPLE MUST NOT MOVE. POOL 2011Q1: EPS -0.01 against net
# income -638k on ~48.7m shares, true EPS about -0.0131. A two-decimal print carries +/-50%
# resolution, the floor is 1.00, and the period is UNRESOLVABLE under both readings — the
# guard is not being tightened into a false positive on the control that motivated it.
p810d = _identity_facts(-0.01, 48_700_000.0, -638_000.0, 2.0, ("2011-01-01", "2011-03-31"))
_id = P.per_share_identity(p810d, window_years=None, as_of=SYN_AS_OF)
check("P8.62 POOL 2011Q1 (EPS -0.01, +/-50% resolution) is still UNRESOLVABLE, not a break",
      _id["breaks"] == [] and _id["scale"] == [] and _id["unresolvable"] == 1,
      f"breaks={len(_id['breaks'])} scale={len(_id['scale'])} "
      f"unresolvable={_id['unresolvable']}")
_kind, _r = _verdict(_dec, []) if _dec else ("error", "no _print_decimals")
check("P8.62 an empty series RAISES its own code rather than dividing by an assumed tick",
      _kind == "raise" and _r.code == "per_share.print_precision_unknown", f"{_kind}: {_r}")

# =============================================================================
# v66 / PASS 6, LENS L2 — failure modes and silent defaults. Every block below
# separates "the check could not run" from "the check passed": in each one the
# ORIGINAL returned a clean receipt for an input it had not read.
# =============================================================================

# ---- P9.28: the identity may not return CLEAN after checking ZERO periods ----
# `periods = sorted(set(eps) & set(sh) & set(ni))` with `worst = max(..., default=1.0)`:
# an EMPTY intersection left the loop unentered, so checked=0, breaks=[], scale=[] came
# back exactly as they do for ODFL, where the identity holds across 95 periods.
print("\nP9.28  per_share_identity RAISES when it checked zero periods")


def _shift_starts(facts, tag, days=1):
    """The same filer with one tag's period STARTS moved by `days`. This is the shape the
    module's own stitch() note documents as surviving into a series — a restated period
    start that differs by a day — and it is enough to empty the identity's intersection."""
    import copy, datetime as _dt2
    f = copy.deepcopy(facts)
    for tags in f["facts"].values():
        for _u, pts in tags.get(tag, {"units": {}})["units"].items():
            for x in pts:
                if x.get("start"):
                    x["start"] = (_dt2.date.fromisoformat(x["start"])
                                  + _dt2.timedelta(days=days)).isoformat()
    return f


_orly = _filer_facts("0000898173")
_orly_shift = _shift_starts(_orly, _EPS)
kind, r = _verdict(P.per_share_identity, _orly_shift, as_of=FIX_AS_OF)
check("P9.28 an EMPTY period intersection RAISES per_share.identity_no_coverage",
      kind == "raise" and r.code == "per_share.identity_no_coverage",
      (r.code if kind == "raise" else
       f"{kind}: released with checked={r['checked']} breaks={len(r['breaks'])} "
       f"worst={r['worst']} — indistinguishable from an identity that held"))
kind, r = _verdict(P.per_share_or_raise, _orly_shift, as_of=FIX_AS_OF)
check("P9.28 and per_share_or_raise REFUSES the series rather than releasing it",
      kind == "raise" and r.code == "per_share.identity_no_coverage",
      (r.code if kind == "raise" else f"{kind}: RELEASED an unverified per-share series"))
# The intersection is non-empty but every period is zeroed, so the loop runs and tests
# nothing: same receipt, same refusal.
kind, r = _verdict(P.per_share_identity, _identity_facts(0.0, 0.0, 0.0, 2.0),
                   as_of=SYN_AS_OF)
check("P9.28 a period set the loop skips entirely is also no coverage, not a pass",
      kind == "raise" and r.code == "per_share.identity_no_coverage",
      (r.code if kind == "raise" else f"{kind}: checked={r['checked']} breaks={r['breaks']}"))
# ...and the gate is not simply always firing: the shipped ORLY runs and is released.
check("P9.28 the shipped ORLY fixture still runs the identity over real periods",
      P.per_share_identity(_orly, as_of=FIX_AS_OF)["checked"] > 0,
      f"checked={P.per_share_identity(_orly, as_of=FIX_AS_OF)['checked']}")

# ---- P9.30: two disagreeing derivations of one quarter --------------------------
# `elif k not in derived: derived[k] = val` — the first derivation serialised won, the
# second was dropped, and `mismatches` (which only ever compares a derived quarter to a
# TAGGED one) stayed empty. quarterly()'s P5.1 duplicate-END collapse cannot see it
# because there is only ONE key.
print("\nP9.30  two disagreeing derivations of one quarter may not be decided by fact order")
# Two generations whose period STARTS differ by one day both reach 9M and FY, so the Q4
# residual is derivable twice under the IDENTICAL (2026-10-01, 2026-12-31) key: 1000-750
# and 1000-700.
_p930 = {("2026-01-01", "2026-09-30"): 750.0, ("2026-01-01", "2026-12-31"): 1000.0,
         ("2025-12-31", "2026-09-30"): 700.0, ("2025-12-31", "2026-12-31"): 1000.0}
kind, r = _verdict(P.derive_quarters, _p930)
check("P9.30 a quarter derivable two ways with different answers RAISES "
      "quarters.derivation_ambiguous",
      kind == "raise" and r.code == "quarters.derivation_ambiguous",
      (r.code if kind == "raise" else
       f"{kind}: kept {r['quarters'].get(('2026-10-01', '2026-12-31'))} of [250.0, 300.0] "
       f"with mismatches {r['mismatches']} — first writer wins by fact order"))
# and two derivations that AGREE are still one quarter, not a stop.
_p930b = {("2026-01-01", "2026-09-30"): 750.0, ("2026-01-01", "2026-12-31"): 1000.0,
          ("2025-12-31", "2026-09-30"): 750.0, ("2025-12-31", "2026-12-31"): 1000.0}
kind, r = _verdict(P.derive_quarters, _p930b)
check("P9.30 and two AGREEING derivations still produce the quarter",
      kind == "value" and abs(r["quarters"][("2026-10-01", "2026-12-31")] - 250.0) < 1e-9,
      f"{kind}: {r if kind != 'value' else r['quarters'].get(('2026-10-01', '2026-12-31'))}")

# ---- P9.31: the C13 staleness gate is not opt-in ---------------------------------
# `if latest_period and ...` against a parameter defaulting to None. fiscal_calendar ->
# annual() has no parameter to pass one through at all, so next_fy_end — rule 207b's
# straddle argument — was built off whatever the series happened to end on.
print("\nP9.31  the C13 staleness gate runs when the caller passes no latest_period")
p931 = _facts({"Revenues": {"USD": [(f"{y}-01-01", f"{y}-12-31", 1000.0)
                                    for y in range(2010, 2017)]},
               _NIT: {"USD": [(f"{y}-01-01", f"{y}-12-31", 90.0)
                              for y in range(2010, 2027)]}})
kind, r = _verdict(P.annual, p931, "revenue", as_of=SYN_AS_OF)
check("P9.31 a revenue series stopping 2016-12-31 on a filer reporting through 2026-12-31 "
      "raises tag.series_stale with NO latest_period supplied",
      kind == "raise" and r.code == "tag.series_stale",
      (r.code if kind == "raise" else
       f"{kind}: returned {len(r['fy'])} fiscal years ending {max(k[1] for k in r['fy'])}"))
kind, r = _verdict(P.quarterly, p931, "revenue", as_of=SYN_AS_OF)
check("P9.31 and quarterly() gates on the same derived date",
      kind == "raise" and r.code == "tag.series_stale",
      (r.code if kind == "raise" else f"{kind}: {r}"))
kind, r = _verdict(P.next_fy_end, p931, "2026-08-30")
check("P9.31 and next_fy_end no longer projects 207b's straddle off a dead calendar",
      kind == "raise" and r.code == "tag.series_stale",
      (r.code if kind == "raise" else f"{kind}: projected {r} from a series ending 2016"))
# The gate is derived, not assumed: a current series passes and says which date it used.
kind, r = _verdict(P.stitched_or_raise, p54, "revenue", as_of=SYN_AS_OF)
check("P9.31 a current series still passes, and the receipt says where the date came from",
      # `.get`, not `[...]`: the ORIGINAL receipt has neither key — that ABSENCE is half of
      # what this check is about — and a KeyError here would abort the file and take every
      # block below it with it, which is the P8.1 pattern this suite exists not to repeat.
      kind == "value" and r.get("latest_period") == "2025-12-31"
      and "derived" in (r.get("staleness_basis") or ""),
      f"{kind}: {r.get('staleness_basis', 'no staleness_basis in the receipt') if kind == 'value' else r}")

# ---- P9.32: stitch may not pick a unit by dict order ------------------------------
# `unit = prefer_unit if prefer_unit in units else next(iter(units))`, and every caller in
# the package passes prefer_unit=None.
print("\nP9.32  stitch refuses a unit it picked by dict order")
_orly_eps_units = [t[_EPS]["units"] for t in _orly["facts"].values() if _EPS in t][0]
check("P9.32 the shipped ORLY fixture really does carry two units on one tag",
      sorted((u, len(v)) for u, v in _orly_eps_units.items()) == [("USD/shares", 121),
                                                                 ("pure", 2)],
      str({u: len(v) for u, v in _orly_eps_units.items()}))
# The units object is ORLY's own, verbatim; it is attached to a tag stitch actually reads
# because no concept in xbrl.CONCEPTS resolves EarningsPerShareDiluted. The defect is the
# SHAPE — one tag, two units, no caller preference — not the tag name.
p932 = {"facts": {"us-gaap": {P._SHARES_D[0]: {"units": _orly_eps_units}}}}
kind, r = _verdict(P.stitch, p932, "shares", as_of=FIX_AS_OF)
check("P9.32 one tag carrying two units RAISES tag.unit_ambiguous instead of taking the "
      "first key the SEC serialised",
      kind == "raise" and r.code == "tag.unit_ambiguous",
      (r.code if kind == "raise" else
       f"{kind}: unit={r['unit']} kept {len(r['series'])} of 123 facts, rejected={r['rejected']}"))
kind, r = _verdict(P.stitch, p932, "shares", "USD/shares", as_of=FIX_AS_OF)
check("P9.32 and a caller that NAMES the unit still gets its 121 facts",
      kind == "value" and r["unit"] == "USD/shares" and len(r["series"]) == 121,
      f"{kind}: {len(r['series']) if kind == 'value' else r} facts")
# The cross-unit blend: two generations disjoint in time never share a period, so the
# variant test cannot see the unit change and the merge came back under one label.
p932b = _facts({_REV: {"USD": [(f"{y}-01-01", f"{y}-12-31", 1150.0) for y in range(2020, 2027)]},
                _OLD: {"EUR": [(f"{y}-01-01", f"{y}-12-31", 1000.0) for y in range(2013, 2020)]}})
kind, r = _verdict(P.stitch, p932b, "revenue", as_of=SYN_AS_OF)
check("P9.32 two generations in DIFFERENT units are refused, not merged under one label",
      kind == "raise" and r.code == "tag.unit_conflict",
      (r.code if kind == "raise" else
       f"{kind}: unit label {r['unit']!r} over values {sorted(set(r['series'].values()))}"))

# ---- P9.33: a transport failure is not a verdict about the document ---------------
# `except Exception as e: tried.append(...); continue`, and `tried` is DISCARDED on the
# success path — so a 403 on the EX-99.1 returned the 8-K cover body as the press release
# with nothing in the record saying the exhibit had never been read.
print("\nP9.33  a transport failure on the top-ranked exhibit is not a verdict about the document")
import tempfile as _tf
_p933dir = _tf.mkdtemp(prefix="p933_")
_RELEASE = ("<html>ACME Corp Reports Second Quarter Results. Net sales were $1,234.5 "
            "million for the quarter ended June 30, 2026. Diluted earnings per share "
            "were $1.23 for the second quarter of fiscal 2026. " * 40 + "</html>")
_COVER = "<html>Item 2.02 Results of Operations. See Exhibit 99.1.</html>"
_p8k = os.path.join(_p933dir, "x-8k.htm"); open(_p8k, "w").write(_RELEASE)
_p991 = os.path.join(_p933dir, "ex99-1.htm"); open(_p991, "w").write(_COVER)
_P933_DOCS = [dict(seq=1, desc="Press release", filename="ex99-1.htm", type="EX-99.1", size="1"),
              dict(seq=2, desc="Form 8-K", filename="x-8k.htm", type="8-K", size="2")]


def _p933_run(fail_991):
    """results_exhibit against a filing whose EX-99.1 either 403s or reads as a cover page.
    No network: every fetch is answered from a temporary directory."""
    _fd, _get, _h2t = P.filing_documents, P.edgar._get, P.edgar._html_to_text
    P.filing_documents = lambda cik, acc: [dict(d) for d in _P933_DOCS]
    def _fake_get(url, name=None, **kw):
        if url.endswith("ex99-1.htm"):
            if fail_991:
                raise OSError("HTTP Error 403: Forbidden")
            return _p991
        return _p8k
    P.edgar._get, P.edgar._html_to_text = _fake_get, (lambda h: h)
    try:
        return _verdict(P.results_exhibit, "0000898173", "0000898173-26-000001")
    finally:
        P.filing_documents, P.edgar._get, P.edgar._html_to_text = _fd, _get, _h2t


kind, r = _p933_run(fail_991=True)
check("P9.33 a 403 on the EX-99.1 RAISES exhibit.fetch_failed instead of returning the "
      "8-K cover body as the press release",
      kind == "raise" and r.code == "exhibit.fetch_failed",
      (r.code if kind == "raise" else
       f"{kind}: returned {r.get('filename')} declared {r.get('type')} — keys "
       f"{sorted(r)} (the 403 is nowhere in the record)"))
kind, r = _p933_run(fail_991=False)
check("P9.33 and on the success path `tried` rides out with the result, naming what was "
      "rejected and why",
      kind == "value" and r["filename"] == "x-8k.htm"
      and [t[1] for t in r.get("tried", [])] == ["ex99-1.htm", "x-8k.htm"],
      f"{kind}: keys {sorted(r) if kind == 'value' else r}")
import shutil as _sh
_sh.rmtree(_p933dir, ignore_errors=True)      # the suite leaves nothing behind it

# ---- P9.37: the stitch receipt's conflicts field --------------------------------
print("\nP9.37  the stitch receipt's conflicts field is counted, not hard-wired to 0")
# Ten shared periods, one of which disagrees — 10%, inside the 20% the variant test admits,
# so the generation is STITCHED and the earlier value silently wins on that period.
_share = [(f"{y}-01-01", f"{y}-12-31", 1000.0) for y in range(2016, 2026)]
_share_b = [(s, e, (v if e != "2020-12-31" else 1500.0)) for s, e, v in _share]
p937 = _facts({_REV: {"USD": _share}, _OLD: {"USD": _share_b}})
kind, r = _verdict(P.stitch, p937, "revenue", as_of=SYN_AS_OF)
check("P9.37 a generation disagreeing on 1 of 10 shared periods is reported as 1 conflict",
      kind == "value" and r["overlaps"] == 10 and r["agreed"] == 9 and r["conflicts"] == 1,
      (f"overlaps {r['overlaps']} agreed {r['agreed']} conflicts {r['conflicts']} "
       f"rejected {r['rejected']}" if kind == "value" else f"{kind}: {r}"))
check("P9.37 and the conflicting period is NAMED, not just counted",
      # `.get` again: the ORIGINAL receipt has no such key at all, and an abort here would
      # take the P9.38 block below with it.
      kind == "value" and any(k == ("2020-01-01", "2020-12-31")
                              for _t, k, _a, _b in (r.get("conflict_periods") or [])),
      str(r.get("conflict_periods", "no conflict_periods in the receipt"))
      if kind == "value" else f"{kind}: {r}")
kind, r = _verdict(P.stitch, _facts({_REV: {"USD": _share}, _OLD: {"USD": _share}}),
                   "revenue", as_of=SYN_AS_OF)
check("P9.37 and two generations that agree everywhere still report 0 conflicts",
      kind == "value" and r["overlaps"] == 10 and r["conflicts"] == 0,
      f"{kind}: {r['conflicts'] if kind == 'value' else r}")

# ---- P9.38: split normalisation may not be silently disabled --------------------
# `x.get("filed", "")` plus `if fl and first_filed and fl < first_filed`: an empty `filed`
# on either side made the factor 1.0 for every period, `applied` came back empty, and the
# record reported normalized: False — the same answer as a filer that never split.
print("\nP9.38  split normalisation may not be silently disabled by a missing filed date")
_fast = _filer_facts("0000815556")
_shipped = P.per_share_normalized(_fast, as_of=FIX_AS_OF)
check("P9.38 the shipped FAST fixture normalizes: three tagged 2:1 splits, periods rescaled",
      _shipped["normalized"] is True and len(_shipped["applied"]) > 0
      and _shipped["factors"] == [2.0],
      f"normalized={_shipped['normalized']} applied={len(_shipped['applied'])} "
      f"factors={_shipped['factors']}")


def _strip_filed(facts, tags):
    import copy
    f = copy.deepcopy(facts)
    for ts in f["facts"].values():
        for t in tags:
            for _u, pts in ts.get(t, {"units": {}})["units"].items():
                for x in pts:
                    x.pop("filed", None)
    return f


_fast_undated = _strip_filed(_fast, P.SPLIT_TAGS)
kind, r = _verdict(P.per_share_normalized, _fast_undated, as_of=FIX_AS_OF)
check("P9.38 an undated split fact RAISES per_share.fact_undated instead of turning the "
      "whole normalisation into a no-op stamped normalized: False",
      kind == "raise" and r.code == "per_share.fact_undated",
      (r.code if kind == "raise" else
       f"{kind}: normalized={r['normalized']} applied={len(r['applied'])} — "
       f"{len(_shipped['applied'])} periods were rescaled with the dates present"))
kind, r = _verdict(P.per_share_or_raise, _strip_filed(_fast, [_EPS]), as_of=FIX_AS_OF)
check("P9.38 and an undated per-share fact names ITS OWN defect (per_share.fact_undated), "
      "not the convention_break the silent no-op is misdiagnosed as",
      kind == "raise" and r.code == "per_share.fact_undated",
      (r.code if kind == "raise" else f"{kind}: {type(r).__name__}"))


print("\n-- v63 / P7.9: no runtime module may reach for a reclaimed session's absolute path")
import glob as _g, re as _re
_bad = []
# The register and the suites DESCRIBE the defect, so they legitimately contain the string.
# A checker that cannot tell an instruction from a description of one is the same mistake C13
# made on its first run (v60), so this scans LIVE MODULES only.
_SKIP = ("defects.py",)
for _f in [f for f in _g.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "*.py"))
           if not os.path.basename(f).startswith("test_")
           and os.path.basename(f) not in _SKIP] + \
          _g.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "*.py")) + \
          _g.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "harvest", "*.py")):
    for _i, _l in enumerate(open(_f, encoding="utf-8").read().split("\n"), 1):
        if "/home/claude" in _l and not _l.strip().startswith("#") and "not in" not in _l:
            _bad.append(f"{os.path.basename(_f)}:{_i}")
check("P7.9  no live code reaches for /home/claude — primitives.py fell back to "
      "'/home/claude/v37/scripts', a path inside a cloud session reclaimed months ago, so on "
      "any other machine the import failed naming a directory nobody has seen",
      not _bad, str(_bad))

# v65 / P8.1: the live-filer block reads the committed fixtures and runs unconditionally. It
# used to sit inside a try/except that CLASSIFIED a network failure; there is no network call
# left to fail, so an exception here is a real defect and is allowed to abort the file loudly
# rather than be turned into one failed check that reads like a known condition.
_missing, _present = _fixture_coverage()
check("every concept primitives reads is present in the fixtures",
      not _missing,
      f"absent from all seven fixtures: {_missing}" if _missing else f"{len(_present)} concepts")
for _tk, _cik, *_ in CASES:
    _pv = _filer_facts(_cik).get("_provenance", {})
    check(f"{_tk} fixture carries provenance (source URL + fetch date)",
          bool(_pv.get("source_url")) and bool(_pv.get("fetched_utc")),
          f"{_pv.get('fetched_utc', '(no date)')}  {_pv.get('source_url', '(no url)')}")
live_filer_checks()


# v67 / P9.70: `raise SourcingRaise(f"no {tag} facts", ...)` carried NO code, in a module where
# every other raise carries one, so interventions.Handler could only log it as 'unclassified' —
# and per P9.46 an unclassified raise then DEFAULTS to the promotable class. Found while fixing
# P9.38, one line from the split-normalisation guard, and it is the P9.34 species in the sibling
# module: the two entry points that answer "this filer has no per-share facts at all" were the
# two the classification pass missed.
def _p9_70():
    try:
        P.per_share_normalized({"facts": {"us-gaap": {}}}, as_of=SYN_AS_OF)
    except SourcingRaise as e:
        return getattr(e, "code", None) == "per_share.no_facts"
    return False
check("P9.70  a filer with no per-share facts raises a CODED refusal — it was a bare "
      "SourcingRaise carrying no .code, which interventions.Handler logs as 'unclassified', "
      "and an unclassified raise defaults to the class that PERMITS promotion (P9.46)",
      _p9_70())

# =============================================================================
# v68 / PASS 7, LENS L3 — DETERMINISM AND THE AS-OF WALL. Every block below runs the
# SAME payload at MORE THAN ONE as-of date and asserts that the answers differ. That
# is the whole content of the lens, and it is what this file could not do before: it
# ran the chain over all seven filers on the FULL payload and asserted break/scale/
# applied counts that were only ever true there.
# =============================================================================

# ---- P10.11: the wall is the FILED date, not the period END ----------------------
# `x["end"] <= cutoff` in the function whose docstring says "most recent REPORTED period
# end AS OF as_of". A period end on or before the as-of date says nothing about whether the
# filer had FILED it, and the 10-Q deadline alone is 40-45 days.
print("\nP10.11  latest_reported_period filtered on the period END, never the FILED date")
_cat = _filer_facts("0000018230")
_cat_ends = [(x["end"], x["filed"]) for tags in _cat["facts"].values() for t in tags.values()
             for pts in t["units"].values() for x in pts if x.get("end")]
check("P10.11 the CAT fixture really does carry 2024-03-31 facts, none filed before 2025-05-07 "
      "— the period EXISTS, it had just not been filed",
      min(f for e, f in _cat_ends if e == "2024-03-31") == "2025-05-07",
      min(f for e, f in _cat_ends if e == "2024-03-31"))
kind, r = _verdict(P.latest_reported_period, _cat, "2024-04-15")
check("P10.11 CAT as of 2024-04-15 reports 2022-09-30 — the latest end the filer had FILED — "
      "and not 2024-03-31, whose earliest filing is thirteen months later",
      kind == "value" and r == "2022-09-30", f"{kind}: {r}")
# A SECOND as-of date, because a gate that always fires is not a gate: behind the wall the
# fixtures were recorded at, the whole payload is admissible and the answer is the last end.
kind, r = _verdict(P.latest_reported_period, _cat, FIX_AS_OF)
check("P10.11 and at the fixtures' own as-of date the answer is still 2026-06-30",
      kind == "value" and r == "2026-06-30", f"{kind}: {r}")
# The shape, not the ticker: one filer, one 10-K, T0 ten days before it lands.
p1011 = _facts({"Revenues": {"USD": [
    ("2021-01-01", "2021-12-31", 900.0, "2022-02-20"),
    ("2022-01-01", "2022-12-31", 1000.0, "2023-02-20")]}})
kind, r = _verdict(P.latest_reported_period, p1011, "2023-02-10")
check("P10.11 a 10-K filed 2023-02-20 is not reported on 2023-02-10 — the answer is "
      "2021-12-31, not the 2022-12-31 the period end alone admitted",
      kind == "value" and r == "2021-12-31", f"{kind}: {r}")
kind, r = _verdict(P.latest_reported_period, p1011, "2023-03-01")
check("P10.11 and ten days the other side of the filing it IS reported",
      kind == "value" and r == "2022-12-31", f"{kind}: {r}")
kind, r = _verdict(P.latest_reported_period, p1011, "2021-06-30")
check("P10.11 an as-of date before the filer's first FILING raises filer.no_dated_facts "
      "rather than returning a period nobody had filed",
      kind == "raise" and r.code == "filer.no_dated_facts",
      (r.code if kind == "raise" else f"{kind}: {r}"))

# ---- P10.21 (code limb): 217b's route reads AS FILED, behind a filed-date wall ----
# `pts[(start, end)] = x["val"]` over every fact, no filed filter, no as-of, last write wins.
# The only as-of control on primitives.quarterly / primitives.stitched_or_raise was
# `latest_period` — a PERIOD-END bound, which is the basis references/backtesting.md:14
# forbids in as many words.
print("\nP10.21  stitch took the restatement, and took filings that post-dated T0")
_P1021 = [(f"{y}-01-01", f"{y}-12-31", 1000.0 - 100.0 * (2022 - y), f"{y + 1}-02-20")
          for y in range(2018, 2023)]                     # FY2022 as filed = 1000.0 (2023-02-20)
_RESTATE = ("2022-01-01", "2022-12-31", 1200.0, "2024-02-20")     # the same year, a year later
p1021 = _facts({"Revenues": {"USD": _P1021 + [_RESTATE]}})
_FY22 = ("2022-01-01", "2022-12-31")
kind, r = _verdict(P.stitch, p1021, "revenue", as_of="2023-06-30")
check("P10.21 at an as-of AFTER the 10-K and BEFORE the restatement, FY2022 revenue is the "
      "AS-FILED 1000.0 — the restatement filed 2024-02-20 used to win by serialisation order",
      kind == "value" and r["series"][_FY22] == 1000.0,
      f"{kind}: {r['series'][_FY22] if kind == 'value' else r}")
kind, r = _verdict(P.stitch, p1021, "revenue", as_of="2024-06-30")
check("P10.21 and once the restatement HAS been filed it is the number, 1200.0 — the wall "
      "moves with the as-of date, it does not pin the original forever",
      kind == "value" and r["series"][_FY22] == 1200.0,
      f"{kind}: {r['series'][_FY22] if kind == 'value' else r}")
kind, r = _verdict(P.stitch, p1021, "revenue", as_of="2023-02-10")
check("P10.21 at T0 2023-02-10 the FY2022 10-K has not landed, so the year is absent and the "
      "series ends 2021-12-31 — a backtest was being handed that 10-K's whole year",
      kind == "value" and _FY22 not in r["series"] and r["latest_end"] == "2021-12-31",
      f"{kind}: latest_end {r['latest_end'] if kind == 'value' else r}")
kind, r = _verdict(P.stitched_or_raise, p1021, "revenue", None, None, as_of="2023-02-10")
check("P10.21 and 217b's named route carries the wall it read behind in the receipt",
      kind == "value" and r.get("as_of") == "2023-02-10" and r["series"][
          ("2021-01-01", "2021-12-31")] == 900.0,
      f"{kind}: {r.get('as_of') if kind == 'value' else r}")
# THE ELEVEN FUNCTIONS THAT TOOK NO as_of AT ALL. Two of thirteen data functions took one;
# the eleven that did not include the whole per-share chain and the whole 217b route. A
# missing as-of is a MISSING INPUT and it raises with the code interventions.Handler groups
# on — it may not quietly mean "the entire payload".
_NEEDS_ASOF = [("stitch", lambda: P.stitch(p1021, "revenue")),
               ("stitched_or_raise", lambda: P.stitched_or_raise(p1021, "revenue")),
               ("quarterly", lambda: P.quarterly(p1021, "revenue")),
               ("annual", lambda: P.annual(p1021, "revenue")),
               ("filer_latest_period", lambda: P.filer_latest_period(p1021, None)),
               ("ebit_series", lambda: P.ebit_series(p1021)),
               ("fiscal_calendar", lambda: P.fiscal_calendar(p1021)),
               ("split_events", lambda: P.split_events(_fast)),
               ("per_share", lambda: P.per_share(_fast)),
               ("per_share_normalized", lambda: P.per_share_normalized(_fast)),
               ("per_share_convention_check", lambda: P.per_share_convention_check(_fast)),
               ("per_share_identity", lambda: P.per_share_identity(_fast)),
               ("per_share_or_raise", lambda: P.per_share_or_raise(_fast))]
_no_asof = []
for _nm, _fn in _NEEDS_ASOF:
    _k, _e = _verdict(_fn)
    if not (_k == "raise" and getattr(_e, "code", None) == "asof.required"):
        _no_asof.append(f"{_nm}:{_k}:{getattr(_e, 'code', type(_e).__name__)}")
check("P10.21 every data function in primitives refuses a missing as-of with asof.required — "
      "eleven of the thirteen took no as-of date at all and silently read the whole payload",
      not _no_asof, f"still answering without one: {_no_asof}")

# ---- P10.9: the per-share path, rule 40c's denominator, took no as-of at all -------
# The lattice was anchored on the payload's NEWEST filing rather than on the analysis date,
# so the series came back in a split convention that did not exist at the as-of date.
print("\nP10.9  the per-share chain resolved every period to the payload's latest filing")
check("P10.9 the FAST fixture's three tagged 2:1 splits are first filed 2012-04-20, "
      "2019-07-16 and 2025-07-17",
      [f for _e, _f, f in P.split_events(_fast, as_of=FIX_AS_OF)]
      == ["2012-04-20", "2019-07-16", "2025-07-17"],
      str(P.split_events(_fast, as_of=FIX_AS_OF)))
check("P10.9 as of 2025-03-01 only TWO of them had been disclosed — a split first filed "
      "2025-07-17 is not a split that had happened",
      len(P.split_events(_fast, as_of="2025-03-01")) == 2,
      str(P.split_events(_fast, as_of="2025-03-01")))
_f22 = ("2022-01-01", "2022-12-31")
_fast_late = P.per_share_normalized(_fast, as_of=FIX_AS_OF)["annual"][_f22]
_fast_early = P.per_share_normalized(_fast, as_of="2025-03-01")["annual"][_f22]
check("P10.9 FAST FY2022 EPS is 1.89 as of 2025-03-01 — the number on file, filed 2025-02-06 — "
      "where the unfiltered lattice returned 0.945, exactly half, on every date including 2021",
      abs(_fast_early - 1.89) < 1e-9 and abs(_fast_late - 0.945) < 1e-9,
      f"as of 2025-03-01 {_fast_early}, at the fixtures' own date {_fast_late}")
# ORLY IS THE 15x VERSION, and it is the error this module's header says it exists to
# eliminate, arrived at from the other side.
_o19, _o20 = ("2019-01-01", "2019-12-31"), ("2020-01-01", "2020-12-31")
_orly_late = P.per_share_normalized(_orly, as_of=FIX_AS_OF)["annual"]
_orly_early = P.per_share_normalized(_orly, as_of="2024-06-30")["annual"]
check("P10.9 ORLY FY2020 EPS is 23.53 and FY2019 is 17.88 as of 2024-06-30, against the "
      "1.5687 and 1.1920 the June-2025 15:1 convention imposed on the whole history",
      abs(_orly_early[_o20] - 23.53) < 1e-9 and abs(_orly_early[_o19] - 17.88) < 1e-9
      and abs(_orly_late[_o20] - 1.5686666666666667) < 1e-9
      and abs(_orly_late[_o19] - 1.192) < 1e-9,
      f"2024-06-30 FY2020 {_orly_early[_o20]} FY2019 {_orly_early[_o19]}; "
      f"{FIX_AS_OF} FY2020 {_orly_late[_o20]} FY2019 {_orly_late[_o19]}")
check("P10.9 and that is a trailing P/E of 23.8 against 357 on a 2021 price of ~560 — rule "
      "40c divides a split-ADJUSTED price by this series to set the bear exit floor",
      abs(560.0 / _orly_early[_o20] - 23.8) < 0.05
      and abs(560.0 / _orly_late[_o20] - 357.0) < 0.5,
      f"{560.0 / _orly_early[_o20]:.1f} vs {560.0 / _orly_late[_o20]:.1f}")
# A THIRD as-of date, and the strictest one: the trimmed fixture keeps only the latest-filed
# fact per period, so FY2020's single ORLY row is filed 2023-02-28 and on 2021-06-30 the
# filer had reported no FY2020 EPS this payload can see. An absent period is the right
# answer; a period rescaled through a split disclosed four years later is not.
_orly_2021 = P.per_share_normalized(_orly, as_of="2021-06-30")["annual"]
check("P10.9 as of 2021-06-30 FY2020 is ABSENT from the ORLY series, not present at 1.5687",
      _o20 not in _orly_2021 and max(k[1] for k in _orly_2021) < "2021-01-01",
      f"latest annual period {max(k[1] for k in _orly_2021)}")
kind, r = _verdict(P.per_share_or_raise, _fast, as_of=None)
check("P10.9 and rule 40c's denominator refuses a missing as-of with asof.required rather "
      "than reading the whole payload",
      kind == "raise" and r.code == "asof.required",
      (r.code if kind == "raise" else f"{kind}: {r}"))

# ---- P10.12: the modal fiscal-year gap may not be decided by set layout -----------
# `modal = max(set(gaps), key=gaps.count)` — max() over a SET returns the first element of
# the set's iteration order at the maximum, so a tie is broken by hash layout. The same
# max-over-a-set reduction as P10.10 in consensus.py, in the projection step next_fy_end
# uses for a 52/53-week filer.
print("\nP10.12  a tied modal fiscal-year gap is a refusal, not a set-layout coin toss")
# The register's own calendar: three annual ends straddling ONE 53-week year. Three ends is
# TWO gaps, which is all fiscal_calendar requires, so the tie is GUARANTEED for this shape.
_5253 = [("2019-12-29", "2020-12-26", 1000.0, "2021-02-10"),
         ("2020-12-27", "2021-12-25", 1100.0, "2022-02-10"),
         ("2021-12-26", "2022-12-31", 1200.0, "2023-02-10")]
p1012 = _facts({"Revenues": {"USD": _5253}})
_gaps = [364, 371]
check("P10.12 the fixture's ends really do give the tie [364, 371], and list(set(...)) puts "
      "371 first — which is how the original picked it",
      list(set(_gaps)) == [371, 364], str(list(set(_gaps))))
kind, r = _verdict(P.fiscal_calendar, p1012, "revenue", as_of="2023-06-30")
check("P10.12 a 52/53-week filer whose window straddles one 53-week year RAISES "
      "calendar.modal_gap_tied instead of publishing a modal gap of 371",
      kind == "raise" and r.code == "calendar.modal_gap_tied" and "364" in r.reason
      and "371" in r.reason,
      (f"{r.code}: {r.reason[:90]}" if kind == "raise"
       else f"{kind}: modal_gap {r.get('modal_gap')} weeks_52_53 {r.get('weeks_52_53')}"))
kind, r = _verdict(P.next_fy_end, p1012, "2023-06-30")
check("P10.12 and 207b's NTM straddle argument refuses with it — 371 projects 2024-01-06 "
      "and 364 projects 2023-12-30, seven days apart, decided by nothing in the data",
      kind == "raise" and r.code == "calendar.modal_gap_tied",
      (r.code if kind == "raise" else f"{kind}: projected {r}"))
# NOT ALWAYS FIRING: an untied calendar still resolves, and at two different as-of dates.
kind, r = _verdict(P.next_fy_end, p54, "2021-03-01")
check("P10.12 an UNTIED calendar is unaffected — p54 still answers 2021-12-31 on a backtest "
      "date and the modal gap is a measurement, not a tie-break",
      kind == "value" and r == "2021-12-31", f"{kind}: {r}")
check("P10.12 and its modal gap is 365 with no tie to break",
      P.fiscal_calendar(p54, as_of=SYN_AS_OF)["modal_gap"] == 365,
      str(P.fiscal_calendar(p54, as_of=SYN_AS_OF)["modal_gap"]))


# ---- P11.2 / P11.4 / P11.6: scripts/valuation_model.py, pass 8 lens L4 ------------
# Three rows of a different kind from the six verdicts at the top of this file: they are
# identities between what `valuation_model.py` CLAIMS about itself -- its own docstring, its
# own rule citations -- and what it does. They live here because pass 8 gave this suite to
# the fixer who owns that module, and because C14 fails the build on a row marked FIXED whose
# named test does not exist. Each block states which check is the DISCRIMINATOR (it fails
# against the pre-fix module) and which are CONTROLS (they hold on both sides and are here to
# price the defect or to keep the fix from moving a number it must not move).
import io, re, tokenize, inspect
import valuation_model as VM

_VM_SRC = inspect.getsource(VM)


def _code_only(src):
    """`src` with every COMMENT and STRING token removed.

    A checker that greps raw source cannot tell an instruction from a description of a defect:
    the comments this fix landed quote the defect verbatim, so a raw `"x * 0.55" not in src`
    would match the sentence explaining that the literal is gone and report the defect as live.
    `pipeline/consistency.py:165` records the same mistake being made on C13's own comment.
    Tokenising and dropping COMMENT/STRING is the check reading CODE, which is the claim.
    """
    return " ".join(tok.string for tok in tokenize.generate_tokens(io.StringIO(src).readline)
                    if tok.type not in (tokenize.COMMENT, tokenize.STRING))


_VM_CODE = _code_only(_VM_SRC)


def _valueerror(fn):
    """Return the ValueError `fn` raised, or None. Nothing else is caught: a TypeError or an
    AttributeError here would mean the call did not reach the guard being measured, and
    absorbing it would turn a broken fixture into a passing check."""
    try:
        fn()
    except ValueError as e:
        return e
    return None


print("\nP11.2  Inputs.tax is a per-name derivation and no longer defaults to 0.21")
# 218z row 6 (SKILL.md:367) pins the marginal rate to "the issuer's guided ETR midpoint where
# guided, else statutory federal + weighted state; never the realised cash rate", and
# valuation_model.py:10 certifies the module carries "NO ticker-specific constants anywhere".
# `tax: float = 0.21` was both: a jurisdiction constant, and only the federal HALF of the
# stated construction. epv_floor() -- the other certified constructor of the same object --
# has always required `tax` positionally, which is the asymmetry that named this row.
_p112 = _valueerror(lambda: VM.Inputs(r=0.09, g=0.02, shares=100.0))
check("P11.2 Inputs() built with no `tax` RAISES and names the missing keyword — it used to "
      "build clean at the US federal statutory rate (THE DISCRIMINATOR)",
      _p112 is not None and "tax" in str(_p112) and "0.21" in str(_p112),
      (str(_p112)[:80] if _p112 else "no raise: built at the default"))
check("P11.2 and the dataclass default is the None sentinel, the same shape Scenario.term_opm "
      "took at v64/P8.39 one dataclass down",
      VM.Inputs.__dataclass_fields__["tax"].default is None,
      repr(VM.Inputs.__dataclass_fields__["tax"].default))
# CONTROL, and the price of the row. Both cells state `tax`, so both are legal on either side
# of the fix; what they measure is what the silent default was worth. 0.255 is 218z row 6's
# own construction on a mid-tax state (federal 21.0 + a 4.5pp weighted state leg); 0.21 is the
# federal leg alone, which is what the constructor used to supply when the caller said nothing.
_SC112 = VM.Scenario(rev0=1000.0, growth=[0.05] * 5, opm=[0.12] * 5, capex=[0.05] * 5,
                     da=[0.04] * 5, capex_pct=True, da_pct=True, term_opm=0.12)
_FED = VM.Inputs(r=0.09, g=0.02, shares=100.0, tax=0.21)
_FULL = VM.Inputs(r=0.09, g=0.02, shares=100.0, tax=0.255)
# The EPV pair is the register's own fixture and it carries the register's own share count
# (1000 against the DCF fixture's 100), so the two published numbers reproduce as published.
_epv_fed = VM.epv(VM.Inputs(r=0.09, g=0.02, shares=1000.0, tax=0.21),
                  {"normalized EBIT": 4000.0}, wacc=0.075)["ps"]
_epv_full = VM.epv(VM.Inputs(r=0.09, g=0.02, shares=1000.0, tax=0.255),
                   {"normalized EBIT": 4000.0}, wacc=0.075)["ps"]
check("P11.2 control · EPV per-share 42.1333 at the old default against 39.7333 at 218z row "
      "6's construction — 6.04%, on rule 209's structural-floor reference (the register's own "
      "measured pair, reproduced here)",
      abs(_epv_fed - 42.1333) < 5e-4 and abs(_epv_full - 39.7333) < 5e-4
      and abs(_epv_fed / _epv_full - 1 - 0.0604) < 5e-4,
      f"{_epv_fed:.4f} -> {_epv_full:.4f}, {_epv_fed / _epv_full - 1:+.2%}")
_dcf_fed = VM.dcf(_FED, _SC112)["ps"]
_dcf_full = VM.dcf(_FULL, _SC112)["ps"]
check("P11.2 control · and DCF per-share 12.7075 against 11.9582 on the same two rates, 6.27% "
      "of value decided by a keyword the caller never had to type (the register's DCF pair, "
      "13.3441 -> 12.5585, is the same 6.26% on a fixture it does not print)",
      abs(_dcf_fed - 12.7075) < 5e-4 and abs(_dcf_full - 11.9582) < 5e-4,
      f"{_dcf_fed:.4f} -> {_dcf_full:.4f}, {_dcf_fed / _dcf_full - 1:+.2%}")
# NOT ALWAYS FIRING: a genuinely untaxed name STATES 0.0 and is built, and a percent is still
# refused by the P8.6 unit guard rather than by the new sentinel.
check("P11.2 a zero-tax name states 0.0 and builds — the sentinel refuses SILENCE, not a rate",
      VM.Inputs(r=0.09, g=0.02, shares=100.0, tax=0.0).tax == 0.0, "tax=0.0 accepted")
check("P11.2 and a PERCENT tax still raises on the unit, not on the sentinel (P8.6's guard is "
      "unmoved, and the two messages are distinguishable)",
      "DECIMAL" in str(_valueerror(lambda: VM.Inputs(r=0.09, g=0.02, shares=100.0, tax=25.5))),
      str(_valueerror(lambda: VM.Inputs(r=0.09, g=0.02, shares=100.0, tax=25.5)))[:60])

print("\nP11.4  rule 212's draw scale is DECLARED — the value is unchanged at 0.55")
# valuation.md:146 constrains the CLIP ("drawn continuously between the locked bear and bull
# rails (clipped -- tails beyond the rails are not modeled)") and says nothing anywhere in the
# corpus about the SCALE. The scale was the bare literal `x * 0.55` inside mc()'s draws(),
# which fixes the rails at +/-1.82 sigma and sets the whole dispersion of a MANDATORY table.
# The value is the owner's; the defect was that it was undeclared, so that is all that moved.
check("P11.4 valuation_model declares MC_DRAW_SCALE at module level (THE DISCRIMINATOR — "
      "there was no such name, the number lived in a lambda body)",
      getattr(VM, "MC_DRAW_SCALE", None) is not None, repr(getattr(VM, "MC_DRAW_SCALE", None)))
# getattr with a default is a PRESENCE PROBE here, not a fallback: the check below asserts the
# name exists and equals 0.55, so an absent name FAILS it. It is written this way so the
# pre-fix module, which has no such name, produces a countable FAIL instead of an
# AttributeError that would end this file before the P11.5 and P11.6 blocks ran.
_scale = getattr(VM, "MC_DRAW_SCALE", None)
check("P11.4 and it is UNCHANGED at 0.55, which puts the rails at 1/0.55 = 1.82 sigma — "
      "declaring the number is the fix; changing it is reserved to the owner",
      _scale == 0.55 and abs(1.0 / _scale - 1.818) < 5e-4,
      f"{_scale} -> +/-{1.0 / _scale:.3f} sigma" if _scale else "no MC_DRAW_SCALE")
check("P11.4 the draw body reads the NAME and no longer carries the literal (checked against "
      "the source with comments and strings stripped, so the comment that quotes the old line "
      "cannot satisfy it)",
      "x * MC_DRAW_SCALE" in _VM_CODE and "x * 0.55" not in _VM_CODE,
      "code-only source")
_MKS = lambda g, m: VM.Scenario(rev0=1000.0, growth=[g] * 5, opm=[m] * 5, capex=[0.05] * 5,
                                da=[0.04] * 5, capex_pct=True, da_pct=True, term_opm=m)
_SCEN114 = {"base": _MKS(0.05, 0.12), "bear": _MKS(0.01, 0.09), "bull": _MKS(0.09, 0.15)}


def _q114(scale):
    """mc() at a stated draw scale.

    The constant is restored in a finally: a test that leaves a module-level dispersion
    parameter monkeypatched hands every later check a different distribution, which is the
    kind of cross-check contamination this suite exists to catch. The absent-attribute branch
    is not a fallback -- it is what makes the PRE-FIX module measurable, where the name did
    not exist at all and a bare `VM.MC_DRAW_SCALE` would raise AttributeError at import-time
    module scope and take the rest of this file's checks with it. On that side the assignment
    changes nothing, the quantiles come back identical at all three scales, and the
    load-bearing check below FAILS, which is the reading that is wanted.
    """
    _had = hasattr(VM, "MC_DRAW_SCALE")
    _keep = VM.MC_DRAW_SCALE if _had else None
    try:
        VM.MC_DRAW_SCALE = scale
        o = VM.mc(_FED, _SCEN114, n=4000, seed=7, locked_base=12.7075,
                  single_method_reason="P11.4 fixture: DCF cell only, by construction")
    finally:
        if _had:
            VM.MC_DRAW_SCALE = _keep
        else:
            del VM.MC_DRAW_SCALE
    return o


_q55, _q40, _q100 = _q114(0.55), _q114(0.40), _q114(1.00)
check("P11.4 the name is LOAD-BEARING, not decorative: at 0.40 p5 9.5784 -> 10.2673 (+7.2%) "
      "and p95 16.2517 -> 15.3362 (-5.6%); at 1.00 p5 -> 8.4509 (-11.8%) and p95 -> 18.0604 "
      "(+11.1%) — the tails are the only thing rule 212's table exists to say",
      abs(_q55["p5"] - 9.5784) < 5e-4 and abs(_q40["p5"] - 10.2673) < 5e-4
      and abs(_q100["p5"] - 8.4509) < 5e-4 and abs(_q55["p95"] - 16.2517) < 5e-4
      and abs(_q40["p95"] - 15.3362) < 5e-4 and abs(_q100["p95"] - 18.0604) < 5e-4,
      f"p5 {_q40['p5']:.4f}/{_q55['p5']:.4f}/{_q100['p5']:.4f}")
check("P11.4 and the MEDIAN is stable across all three (12.73 within 0.02), which is why the "
      "mandatory mismatch_line does not move and why this row was a declaration defect and "
      "not a wrong number",
      max(abs(q["p50"] - 12.7283) for q in (_q55, _q40, _q100)) < 0.02
      and "BASIS MISMATCH (rule 212)" in _q55["mismatch_line"],
      f"p50 {_q40['p50']:.4f}/{_q55['p50']:.4f}/{_q100['p50']:.4f}")

print("\nP11.5  the rule-128 band half-width is imported, not restated as a digit")
# One site of a wider row, and the only one inside this module: constants.py's own header
# ("a numeric constant that appears in BOTH a prose rule and a script is declared HERE, once
# ... Neither restates the digits") was broken by `band=0.15` in this signature. The name is
# declared by the leg that owns constants.py; this checks that valuation_model IMPORTS it and
# that the imported value is the same object the rulebook's other consumers read.
import constants as _K
check("P11.5 beta_band's default is the imported BETA_BAND_HALF and not the digit — checked "
      "on the code-only source, so the comment recording the old line cannot satisfy it",
      "band = BETA_BAND_HALF" in _VM_CODE and "band = 0.15" not in _VM_CODE,
      "code-only source")
check("P11.5 and the VALUE is unchanged at 0.15, one object shared with constants.py — the "
      "row is about five restatements of one number, not about the number",
      getattr(VM, "BETA_BAND_HALF", None) == _K.BETA_BAND_HALF == 0.15
      and inspect.signature(VM.beta_band).parameters["band"].default == 0.15,
      f"{getattr(VM, 'BETA_BAND_HALF', None)} vs constants {_K.BETA_BAND_HALF}")

print("\nP11.6  the exit plan cites the rule that governs it, not the rule of the same number")
# The only 223 in the shipped rulebook is the price-blind wall. 223 was a DESIGN-PROPOSAL
# number for the exit plan (CHANGELOG.md:1357, rule 83, "[223 design A]") and v60 then minted
# rule 223 for the wall, so a leg checking this machinery against its stated rule landed on an
# unrelated rule. Both citations are checked at their own site: the section header is a
# comment (read from the raw source) and the authority line is a docstring (read from
# __doc__), so neither can be satisfied by the other's text.
_ANCHOR = "Exit plan — printed on every BUY."
_hdr = re.search(r"^#\s*-+\s*exit plan \((?P<cite>[^)]*)\)\s*$", _VM_SRC, re.M)
check("P11.6 the exit-plan section header cites SKILL.md:1088 and no longer cites 'rule 223' "
      "(THE DISCRIMINATOR, site one — it read 'exit plan (rule 223, design A)')",
      _hdr is not None and _hdr.group("cite").startswith("SKILL.md:1088")
      and _ANCHOR in _hdr.group("cite") and "223" not in _hdr.group("cite"),
      (_hdr.group("cite") if _hdr else "no exit-plan section header found"))
_doc0 = (VM.exit_targets.__doc__ or "").splitlines()[0]
check("P11.6 and exit_targets()'s authority line cites it too, with no rule number on it "
      "(THE DISCRIMINATOR, site two — it read 'Rule 223 (design A), re-weighted v33')",
      "SKILL.md:1088" in _doc0 and _ANCHOR in _doc0 and "223" not in _doc0, _doc0[:80])
check("P11.6 the provenance is KEPT, and as what it is: a proposal number, named with the "
      "CHANGELOG entry that carries it",
      "proposal 223" in (VM.exit_targets.__doc__ or "")
      and "CHANGELOG rule 83" in (VM.exit_targets.__doc__ or ""), "provenance retained")
_SKILL_LINES = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "SKILL.md"), encoding="utf-8").read().splitlines()
_223 = [(n + 1, ln) for n, ln in enumerate(_SKILL_LINES) if re.search(r"\*\*223[ .(]", ln)]
check("P11.6 control · the shipped rulebook's ONLY numbered 223 is the price-blind wall, which "
      "is what made the old citation point at an unrelated rule",
      len(_223) == 1 and "PRICE-BLIND WALL" in _223[0][1].upper(),
      f"SKILL.md:{_223[0][0]}" if _223 else "no numbered 223 in SKILL.md")
# The exit plan's live text is asserted to EXIST exactly once; its line number is PRINTED and
# not asserted, and the reason is stated so nobody strengthens this by accident. Nothing else
# in scripts/ or pipeline/ verifies a SKILL.md line citation -- there are thirty-odd of them --
# and an equality here would turn any unrelated markdown edit anywhere above line 1088 into a
# red suite, i.e. a tripwire on the corpus rather than a check on this module. 1088 was
# verified by grep against the shipped SKILL.md when the citation was written; the detail
# below prints the number found now, so a drift is VISIBLE in the run log even though it does
# not fail the build.
_exit_ln = [n + 1 for n, ln in enumerate(_SKILL_LINES) if ln.startswith("**" + _ANCHOR + "**")]
check("P11.6 the paragraph both citations name by its OPENING WORDS is present in SKILL.md "
      "exactly once — the line number is a snapshot (this paragraph moved two lines during "
      "the pass that wrote the citation), the words are what resolves it",
      len(_exit_ln) == 1,
      f"cited :1088, currently SKILL.md:{_exit_ln[0]}" if _exit_ln
      else "exit-plan paragraph not found")


# =============================================================================
# PASS 17 (v78) · five rows against pipeline/primitives.py. Every check below was
# measured against the stashed original first: each one FAILS there and PASSES
# here, which is the only reading that makes a fix a repair rather than a claim.
# =============================================================================

# ---- P11.125: one unit, read by all four readers of the per-share series ----------
# per_share() filtered on ONE unit while per_share_normalized, per_share_convention_check
# and per_share_or_raise's backstop each looped over `tags[tag]["units"].items()` and merged
# every unit into one latest-filed-wins dict — so the PUBLISHED series could carry a period
# the identity gate, which reads the single-unit view, structurally could not see.
print("\nP11.125  the published per-share series and the identity gate read ONE unit")
_P125_AS_OF = "2011-01-01"          # the as-of date at which ORLY's second unit is in scope
_o_units = [t[_EPS]["units"] for t in _orly["facts"].values() if _EPS in t][0]
check("P11.125 control · the shipped ORLY fixture really does carry diluted EPS in two units, "
      "2 points in one and 121 in the other",
      sorted((u, len(v)) for u, v in _o_units.items()) == [("USD/shares", 121), ("pure", 2)],
      str({u: len(v) for u, v in _o_units.items()}))
_ps125 = P.per_share(_orly, as_of=_P125_AS_OF)
_k125, _n125 = _verdict(P.per_share_normalized, _orly, as_of=_P125_AS_OF)
check("P11.125 the PUBLISHED series carries exactly the periods the identity gate reads — it "
      "published 3 against the gate's 2, the extra period 2010-01-01..2010-06-30 arriving at "
      "1.4 from the second unit",
      _k125 == "value" and len(_ps125) == 2 and set(_n125["series"]) == set(_ps125),
      (f"published {len(_n125['series'])} vs per_share {len(_ps125)}, extra "
       f"{sorted(set(_n125['series']) - set(_ps125))}" if _k125 == "value" else f"{_k125}: {_n125}"))
_k125c, _c125 = _verdict(P.per_share_convention_check, _orly, as_of=_P125_AS_OF)
check("P11.125 the convention report counts the same 2 periods, not 3 — two units that "
      "disagree ARE two conventions, which is this function's whole subject",
      _k125c == "value" and _c125["periods_checked"] == 2
      and _c125.get("unit_read") == "USD/shares",
      (f"periods_checked {_c125['periods_checked']}, unit_read "
       f"{_c125.get('unit_read', 'no unit_read in the receipt')}"
       if _k125c == "value" else f"{_k125c}: {_c125}"))
_k125r, _r125 = _verdict(P.per_share_or_raise, _orly, as_of=_P125_AS_OF)
check("P11.125 and per_share_or_raise releases only what the identity gate verified (it "
      "released 3 periods having verified 2, without raising)",
      _k125r == "value" and len(_r125["series"]) == 2,
      (f"released {len(_r125['series'])} period(s)" if _k125r == "value" else f"{_k125r}: {_r125}"))
# The SHAPE, not the ticker: a tag carrying two units and neither of them the one asked for is
# the question only the caller can answer, and P9.32 made stitch refuse exactly this.
_p125b = _facts({_EPS: {"pure":      [("2025-01-01", "2025-12-31", 2.0)],
                        "USD/share": [("2025-01-01", "2025-12-31", 30.0)]}})
kind, r = _verdict(P.per_share_normalized, _p125b, as_of=SYN_AS_OF)
check("P11.125 a per-share tag carrying two units, neither of them the one asked for, RAISES "
      "tag.unit_ambiguous instead of merging them into one series",
      kind == "raise" and r.code == "tag.unit_ambiguous",
      (r.code if kind == "raise" else
       f"{kind}: merged to {sorted(r['series'].values()) if kind == 'value' else r}"))
kind, r = _verdict(P.per_share_normalized, _p125b, _EPS, "pure", as_of=SYN_AS_OF)
check("P11.125 and a caller that NAMES the unit gets that unit's series — the parameter "
      "per_share has always had, now on the reader that publishes",
      kind == "value" and sorted(r["series"].values()) == [2.0],
      (f"{sorted(r['series'].values())}" if kind == "value" else f"{kind}: {r}"))

# ---- P11.128: the same-day restatement refusal, decided by the lattice not the array ----
# The raise stood INSIDE the walk and compared against `out[k]`, the latest filing SEEN SO
# FAR, so an ambiguous pair a later filing supersedes raised anyway when it happened to be
# serialised first. Identical payload content, opposite verdicts, decided by array order.
print("\nP11.128  a same-day restatement pair a later filing supersedes is superseded")
_P128 = ("2022-01-01", "2022-12-31")
_amb_a = (_P128[0], _P128[1], 1000.0, "2023-02-10")
_amb_b = (_P128[0], _P128[1], 1100.0, "2023-02-10")   # same day, disagreeing
_later = (_P128[0], _P128[1], 1200.0, "2026-02-10")   # the filing that supersedes both
_early = (_P128[0], _P128[1], 900.0, "2020-02-10")


def _p128(order):
    """stitch over ONE period whose facts are presented in a stated order.
    No fixture in the corpus permutes fact order, which is why nothing caught this."""
    return _verdict(P.stitch, _facts({_REV: {"USD": list(order)}}), "revenue", as_of=SYN_AS_OF)


_k1, _r1 = _p128([_amb_a, _amb_b, _later])
_k2, _r2 = _p128([_amb_a, _later, _amb_b])
check("P11.128 both serialisation orders return the superseding 1200.0 — presenting the "
      "ambiguous pair first used to RAISE asof.restatement_ambiguous and refuse the filer's "
      "whole series for nothing present in the data",
      _k1 == "value" and _k2 == "value" and _r1["series"][_P128] == 1200.0
      and _r2["series"][_P128] == 1200.0,
      f"pair-first {_k1}:{_r1['series'][_P128] if _k1 == 'value' else _r1.code} · "
      f"pair-split {_k2}:{_r2['series'][_P128] if _k2 == 'value' else _r2.code}")
for _order, _lbl in (([_amb_a, _amb_b, _early], "pair serialised first"),
                     ([_early, _amb_a, _amb_b], "pair serialised last")):
    kind, r = _p128(_order)
    check(f"P11.128 and a same-day disagreement standing at the TOP of the lattice still "
          f"RAISES, {_lbl} — the refusal is kept, its trigger is the maximum filed date",
          kind == "raise" and r.code == "asof.restatement_ambiguous",
          (r.code if kind == "raise" else f"{kind}: {r['series'][_P128] if kind == 'value' else r}"))

# ---- P11.129: ebit_series answers only the raises the derivation is defined for ----
# `except SourcingRaise` with no code test answered EVERY refusal with the pretax+interest
# bridge, the gross branch never certified against a tagged operating result even where one
# was in the payload, and the derived series ran no staleness gate at all.
print("\nP11.129  the derived EBIT bridge is gated on the code, on certification and on staleness")
_OI, _IE = "OperatingIncomeLoss", "InterestExpense"
_Y129 = [(f"{y}-01-01", f"{y}-12-31") for y in range(2018, 2027)]
_BRIDGE = {_PT: {"USD": [(s, e, 1000.0) for s, e in _Y129]},
           _IE: {"USD": [(s, e, 140.0) for s, e in _Y129]}}       # bridges to 1140.0
p129a = _facts(dict(_BRIDGE, **{_OI: {"USD":        [(s, e, 1540.0) for s, e in _Y129],
                                      "USD/shares": [(s, e, 3.1) for s, e in _Y129]}}))
kind, r = _verdict(P.ebit_series, p129a, "2026-12-31", as_of=SYN_AS_OF)
check("P11.129 a tag.unit_ambiguous from the reported branch is REPORTED, not answered with "
      "the bridge — the reported operating income is 1540.0 and it published 1140.0, -26.0%, "
      "certification not performed",
      kind == "raise" and r.code == "tag.unit_ambiguous",
      (r.code if kind == "raise" else
       f"{kind}: {r['series'][_Y129[-1]] if kind == 'value' else r} basis "
       f"{r.get('basis') if kind == 'value' else ''}"))
# The PPG shape: the annual tag was discontinued in 2022, so the reported branch fails on
# staleness and the derivation runs — with five tagged years sitting there to certify against.
p129b = _facts(dict(_BRIDGE, **{_OI: {"USD": [(s, e, 1540.0) for s, e in _Y129[:5]]}}))
kind, r = _verdict(P.ebit_series, p129b, "2026-12-31", as_of=SYN_AS_OF)
check("P11.129 the GROSS bridge is certified against the issuer's own tagged operating result "
      "wherever one exists, and a 26.0% miss REFUSES with a code (it was published)",
      kind == "raise" and r.code == "ebit.gross_bridge_uncertified",
      (r.code if kind == "raise" else
       f"{kind}: published {r['series'][_Y129[-1]] if kind == 'value' else r} against a "
       f"tagged 1540.0, basis {r.get('basis') if kind == 'value' else ''}"))
p129c = _facts(dict(_BRIDGE, **{_OI: {"USD": [(s, e, 1140.0) for s, e in _Y129[:5]]}}))
kind, r = _verdict(P.ebit_series, p129c, "2026-12-31", as_of=SYN_AS_OF)
check("P11.129 a bridge that DOES reproduce the tagged years is returned, stamped CERTIFIED "
      "with the overlap it was certified on — it used to be stamped neither way",
      kind == "value" and r["series"][_Y129[-1]] == 1140.0 and "CERTIFIED" in r["basis"]
      and r.get("certified", {}).get("overlap") == 5,
      (r["basis"] if kind == "value" else f"{kind}: {r}"))
# Limb two: the derivation stops in 2018 and the filer's own facts run to 2026.
p129d = _facts({_PT: {"USD": [(s, e, 1000.0) for s, e in _Y129[:1]]},
                _IE: {"USD": [(s, e, 140.0) for s, e in _Y129[:1]]},
                _REV: {"USD": [(s, e, 9000.0) for s, e in _Y129]}})
kind, r = _verdict(P.ebit_series, p129d, as_of=SYN_AS_OF)
check("P11.129 a DERIVED series stopping eight years before the filer's own latest reported "
      "period raises tag.series_stale — the gate the reported branch has always run",
      kind == "raise" and r.code == "tag.series_stale",
      (r.code if kind == "raise" else
       f"{kind}: series ends {max(e for _, e in r['series']) if kind == 'value' else r} "
       f"against a filer latest of 2026-12-31, no raise"))

# ---- P11.131: check_entity refuses a payload that is not a submissions payload ----
# `subs["filings"]["recent"]["form"]` with no shape guard: a vendor rate-limit note came out
# as a bare KeyError with a `.code` of None, which interventions.Handler cannot route.
print("\nP11.131  check_entity asks whether the submissions payload IS one")


def _subs(forms, dates):
    return {"name": "ACME Corp", "filings": {"recent": {"form": forms, "filingDate": dates}}}


kind, r = _verdict(P.check_entity, "0000898173", _subs(["10-K", "8-K"],
                                                       ["2026-02-14", "2026-04-01"]))
check("P11.131 control · a normal submissions payload still returns its record",
      kind == "value" and r["first_filing"] == "2026-02-14" and r["name"] == "ACME Corp",
      f"{kind}: {r}")
kind, r = _verdict(P.check_entity, "0002115436", _subs(["8-K12B"], ["2026-07-01"]))
check("P11.131 control · the successor-registrant case still raises filer.successor_registrant",
      kind == "raise" and r.code == "filer.successor_registrant",
      (r.code if kind == "raise" else f"{kind}: {r}"))
kind, r = _verdict(P.check_entity, "0000898173", _subs(["8-K"], ["2026-07-01"]))
check("P11.131 control · a filer with no annual report still raises filer.no_annual_report",
      kind == "raise" and r.code == "filer.no_annual_report",
      (r.code if kind == "raise" else f"{kind}: {r}"))
_RATE_LIMIT = {"note": "Your request originates from an undeclared automated tool. Please "
                       "declare your traffic by updating your user agent."}
for _bad, _lbl in ((_RATE_LIMIT, "a vendor rate-limit note"),
                   ("<html>403 Forbidden</html>", "an error page that is a STRING"),
                   ({"filings": {"recent": {}}}, "a payload whose columns are absent")):
    kind, r = _verdict(P.check_entity, "0000898173", _bad)
    check(f"P11.131 {_lbl} raises a CODED filer.submissions_unreadable — it escaped as a bare "
          f"exception with a .code of None, which routes to the class that PERMITS promotion",
          kind == "raise" and r.code == "filer.submissions_unreadable",
          f"{kind}: {type(r).__name__} code={getattr(r, 'code', None)}")

# ---- P11.132: the index fetch is coded like the exhibit fetch one screen below ----
# The exhibit fetch is wrapped and codes exhibit.fetch_failed; the index fetch one line
# earlier was not wrapped at all, so with the network blocked the FIRST thing that failed
# raised a bare RuntimeError with a .code of None.
print("\nP11.132  both transport boundaries in the exhibit path are classifiable")


def _p1132(fn):
    """`fn` against a blocked network: edgar._get raises the RuntimeError it really raises."""
    _get = P.edgar._get

    def _blocked(url, name=None, **kw):
        raise RuntimeError(f"edgar: FETCH FAILED for {url} (URLError: <urlopen error "
                           f"[Errno -3] Temporary failure in name resolution>). Nothing was "
                           f"written to the cache.")

    P.edgar._get = _blocked
    try:
        return _verdict(fn, "0000898173", "0000898173-26-000001")
    finally:
        P.edgar._get = _get


kind, r = _p1132(P.filing_documents)
check("P11.132 the filing-index fetch raises a CODED exhibit.index_fetch_failed offline, "
      "where it raised a bare RuntimeError carrying no .code at all",
      kind == "raise" and r.code == "exhibit.index_fetch_failed",
      f"{kind}: {type(r).__name__} code={getattr(r, 'code', None)}")
kind, r = _p1132(P.results_exhibit)
check("P11.132 and results_exhibit, which reaches every exhibit THROUGH that call, carries "
      "the same code out — its own fetch handler one screen below always coded its half",
      kind == "raise" and r.code == "exhibit.index_fetch_failed",
      f"{kind}: {type(r).__name__} code={getattr(r, 'code', None)}")

print(f"\n{'='*58}\n  {ok} passed, {fail} failed\n{'='*58}")
sys.exit(1 if fail else 0)
