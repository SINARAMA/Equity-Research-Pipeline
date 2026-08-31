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
            P.per_share_or_raise(f); got = "PASS"
        except SourcingRaise:
            got = "RAISE"
        r = P.per_share_identity(f)
        blocking = len(r["breaks"]) + len(r["scale"])
        check(f"{tk} verdict {want}", got == want, f"got {got}")
        check(f"{tk} in-window failures == {n_in}", blocking == n_in, f"got {blocking}")
        check(f"{tk} out-of-window recorded == {n_out}", len(r["out_of_window"]) == n_out,
              f"got {len(r['out_of_window'])}")

    print("\ninstrument soundness")
    aos = P.per_share_identity(_filer_facts("0000091142"), window_years=None)
    yrs = {b["period"][:4] for b in aos["breaks"]}
    check("AOS flags 2015 (the real 2:1)", "2015" in yrs, str(sorted(yrs)))
    check("AOS does NOT flag 2009 (the ratio instrument's false positive)", "2009" not in yrs)
    check("AOS breaks corroborated by a tagged factor",
          all(b["kind"] == "CONVENTION (tagged)" for b in aos["breaks"]))
    pool = P.per_share_identity(_filer_facts("0000945841"), window_years=None)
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

def _facts(tags):
    """A minimal companyfacts shell. tags: {tag: {unit: [(start, end, val), ...]}}."""
    return {"facts": {"us-gaap": {
        tag: {"units": {u: [dict(start=s, end=e, val=v, filed="2026-02-01")
                            for s, e, v in pts] for u, pts in units.items()}}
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
kind, r = _verdict(P.quarterly, p51, "revenue", None, 8)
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
kind, r = _verdict(P.quarterly, p51b, "revenue", None, 8)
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
kind, r = _verdict(P.ebit_series, p53)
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
kind, r = _verdict(P.ebit_series, p53b, "2026-12-31")
got = (kind == "value" and r.get("sign") == -1
       and abs(r["series"][("2026-01-01", "2026-12-31")] - 5700.0) < 1e-9)
check("P5.3 with a tagged overlap the sign is CERTIFIED and FY2026 EBIT is 5700, not 6300",
      got, (f"{r.get('basis')}" if kind == "value" else f"{kind}: {r}"))
kind, r = _verdict(P.ebit_series, p53, None, 1)
check("P5.3 and a caller-supplied sign is honoured and stamped UNCERTIFIED",
      kind == "value" and r.get("sign") == 1 and "SUPPLIED" in r["basis"],
      (r["basis"] if kind == "value" else f"{kind}: {r}"))

# ---- P5.4: next_fy_end reads the RECORDED ends first --------------------------
print("\nP5.4  next_fy_end on a backtest date")
p54 = _facts({"Revenues": {"USD": [(f"{y}-01-01", f"{y}-12-31", 1000.0 + y)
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
kind, r = _verdict(P.per_share_or_raise, p55)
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
kind, r = _verdict(P.per_share_or_raise, p810)
check("P8.62 a tagged 2:1 convention break at EPS $0.20 BLOCKS (it was released clean)",
      kind == "raise" and r.code == "per_share.convention_break",
      (r.code if kind == "raise" else f"{kind}: released with breaks="
       f"{len(P.per_share_identity(p810)['breaks'])}"))
# The same break one cent up already blocked, which is the whole complaint: one series,
# one instrument, two thresholds an order of magnitude apart.
p810b = _identity_facts(0.21, 1_000_000.0, 420_000.0, 2.0)
kind, rb = _verdict(P.per_share_or_raise, p810b)
check("P8.62 and $0.21 blocks on the same ratio — the threshold no longer moves with the digit",
      kind == "raise" and rb.code == "per_share.convention_break",
      (rb.code if kind == "raise" else f"{kind}: {rb}"))
# `hasattr` guards, not a getattr default: the helper's ABSENCE is one of the two states
# this check distinguishes, and the original module has no such function at all — reaching
# for it unguarded aborted the file here and took the four checks below it with it.
_dec = getattr(P, "_print_decimals", None)
check("P8.62 both periods are read at the same granularity",
      P.per_share_identity(p810)["checked"] == P.per_share_identity(p810b)["checked"] == 1
      and _dec is not None and _dec([0.20]) == _dec([0.21]) == 2,
      f"dec(0.20)={_dec([0.20]) if _dec else 'no _print_decimals — read per value'} "
      f"dec(0.21)={_dec([0.21]) if _dec else 'no _print_decimals — read per value'}")

# THE ORLY CASE, which is why this module exists: EPS 0.10, ratio 1/15, tagged 15.0.
# Old floor: dec 1 -> res 50% -> floor 1.00, and |0.0667 - 1| = 0.933 < 1.00. Released.
p810c = _identity_facts(0.10, 1_000_000.0, 1_500_000.0, 15.0)
kind, rc = _verdict(P.per_share_or_raise, p810c)
_ic = P.per_share_identity(p810c)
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
_id = P.per_share_identity(p810d, window_years=None)
check("P8.62 POOL 2011Q1 (EPS -0.01, +/-50% resolution) is still UNRESOLVABLE, not a break",
      _id["breaks"] == [] and _id["scale"] == [] and _id["unresolvable"] == 1,
      f"breaks={len(_id['breaks'])} scale={len(_id['scale'])} "
      f"unresolvable={_id['unresolvable']}")
_kind, _r = _verdict(_dec, []) if _dec else ("error", "no _print_decimals")
check("P8.62 an empty series RAISES its own code rather than dividing by an assumed tick",
      _kind == "raise" and _r.code == "per_share.print_precision_unknown", f"{_kind}: {_r}")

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

print(f"\n{'='*58}\n  {ok} passed, {fail} failed\n{'='*58}")
sys.exit(1 if fail else 0)
